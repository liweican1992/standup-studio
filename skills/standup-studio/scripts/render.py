"""Build a short stand-up show from timed cues and private local recordings."""

from __future__ import annotations

import argparse
import bisect
import json
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import stage

SR = 48000
FPS = 24
SPF = SR // FPS


def need(test, msg):
    if not test:
        raise ValueError(msg)


def keys(obj, allowed, loc):
    need(isinstance(obj, dict), f"{loc}: expected object")
    unexpected = set(obj) - set(allowed.split())
    need(not unexpected, f"{loc}: unknown fields {sorted(unexpected)}")


def string(value, loc, limit=80):
    need(
        isinstance(value, str)
        and value.strip()
        and value.isprintable()
        and len(value) <= limit,
        f"{loc}: expected 1–{limit} printable characters",
    )
    return value.strip()


def num(v, name, minimum=0, maximum=3600):
    need(
        type(v) in (int, float) and minimum <= v <= maximum,
        f"{name}: expected a number in [{minimum}, {maximum}]",
    )
    return v


def seconds(n):
    return round(n / SR, 6)


def samples(t):
    return round(t * SR)


def run(args):
    p = subprocess.run(args, capture_output=True, check=False)
    if p.returncode:
        raise ValueError(p.stderr.decode(errors="replace")[-2000:])
    return p.stdout


def decode(base, filename):
    p = (base / string(filename, "audio filename", 512)).resolve()
    need(
        p.is_relative_to(base) and p.is_file(),
        f"Missing or external audio: {filename}. Keep audio under the manifest directory.",
    )
    need(
        p.suffix.lower() in [".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aiff"],
        f"Unsupported audio: {p.name}",
    )
    data = run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-protocol_whitelist",
            "file",
            "-format_whitelist",
            "wav,mp3,mov,flac,ogg,aiff",
            "-i",
            str(p),
            "-t",
            "601",
            "-map",
            "0:a:0",
            "-ar",
            str(SR),
            "-ac",
            "1",
            "-f",
            "f32le",
            "pipe:1",
        ]
    )
    a = np.frombuffer(data, dtype="<f4")
    need(
        SR * 0.05 <= len(a) <= 600 * SR and np.isfinite(a).all(),
        f"Invalid length or samples: {p.name}",
    )
    need(abs(a).max() > 0.001, f"Silent recording: {p.name}")
    return a


def level(x):
    """A 10 ms envelope for mouth movement. Effects must never drive the mouth."""
    padded = np.pad(x, (0, -len(x) % 480))
    return np.sqrt(np.mean(padded.reshape(-1, 480) ** 2, axis=1))


def build(doc, base, preview):
    keys(doc, "title beats", "show")
    title = string(doc.get("title"), "title", 30)
    beats = doc.get("beats")
    need(isinstance(beats, list) and beats, "Supply at least one beat")
    total = 0
    pieces = []
    effects = []
    chapters = []
    timeline = []
    warnings = []
    for n, b in enumerate(beats, 1):
        tag = f"beat {n}"
        keys(b, "audio duration pause chapter cues effects", tag)
        if b.get("chapter") is not None:
            chapters.append([total, string(b["chapter"], tag + " chapter", 48)])
        if preview and "audio" not in b:
            a = np.zeros(
                samples(num(b.get("duration"), tag + " duration", 0.2, 600)), np.float32
            )
        else:
            need(
                "audio" in b,
                f"{tag} needs audio. For a silent rehearsal supply duration and --preview.",
            )
            a = decode(base, b["audio"])
            if "duration" in b:
                num(b["duration"], tag + " duration", 0.2, 600)
                warnings.append(f"{tag}: ignored planned duration, using recording")
        length = len(a)
        pause = samples(num(b.get("pause", 0.35), tag + " pause", 0, 30))
        need(
            total + length + pause <= SR * 1800,
            "Split shows longer than 30 minutes into reels",
        )
        cues = b.get("cues")
        need(isinstance(cues, list) and cues, tag + " needs cues")
        prev = -1
        for j, u in enumerate(cues):
            loc = f"{tag}, cue {j + 1}"
            keys(u, "at text mood pose stamp card", loc)
            start = samples(num(u.get("at"), loc + " at"))
            need(
                prev < start < length and (j > 0 or start == 0),
                loc + ": start at zero, increase strictly and stay within audio",
            )
            if j:
                need(start - prev >= SPF, loc + ": cues must last at least one frame")
                timeline[-1]["end"] = seconds(total + start)
            prev = start
            string(u.get("text"), loc)
            need(
                u.get("mood", "talk") in stage.MOODS
                and u.get("pose", "rest") in stage.POSES,
                loc + ": invalid mood or pose",
            )
            need(not ("stamp" in u and "card" in u), loc + ": choose stamp or card")
            for key in ["stamp", "card"]:
                if key in u:
                    string(u[key], loc + " " + key, 30)
            timeline.append(
                dict(
                    u,
                    at=seconds(total + start),
                    end=seconds(total + length + min(pause, samples(0.35))),
                )
            )
        need(length - prev >= SPF, tag + ": final cue too short")
        effects_list = b.get("effects", [])
        need(isinstance(effects_list, list), tag + " effects must be a list")
        for fx in effects_list:
            keys(fx, "audio at gain_db audience", tag + " effect")
            at = samples(num(fx.get("at"), tag + " effect time"))
            sound = decode(base, fx.get("audio"))
            need(
                at + len(sound) <= length + pause,
                tag + ": effect exceeds beat. Extend pause or trim the effect.",
            )
            audience = fx.get("audience", True)
            need(type(audience) is bool, tag + " audience must be boolean")
            effects.append(
                (
                    total + at,
                    sound,
                    num(fx.get("gain_db", -12), "gain_db", -60, 0),
                    audience,
                )
            )
        pieces.extend([a, np.zeros(pause, np.float32)])
        total += length + pause
    if chapters and chapters[0][0] != 0:
        chapters.insert(0, [0, title])
    dry = np.concatenate(pieces)
    env = level(dry)
    active = env[env > 0.001]
    mouth = np.clip(
        (env - 0.002) / max(0.01, np.percentile(active, 90) if len(active) else 0.05),
        0,
        1,
    )
    mouth = np.convolve(mouth, [0.12, 0.22, 0.32, 0.22, 0.12], mode="same")
    mix = dry.copy()
    crowd = np.zeros_like(env)
    for at, sound, gain, audience in effects:
        idx = at // 480
        duck = np.repeat(
            1 - 0.67 * np.minimum(1, mouth[idx : idx + len(sound) // 480 + 2] * 3), 480
        )[: len(sound)]
        mix[at : at + len(sound)] += sound * duck * (10 ** (gain / 20))
        if audience:
            energy = level(sound)
            overlap = (mouth[idx : idx + len(energy)] > 0.21) & (
                energy > 0.1 * energy.max()
            )
            if overlap.sum() >= 8:
                warnings.append(
                    f"Audience overlaps speech near {seconds(at):.2f}s. Listen for masked syllables."
                )
            crowd[idx : idx + len(energy)] = np.maximum(
                crowd[idx : idx + len(energy)],
                np.clip(energy / max(0.001, np.percentile(energy, 90)), 0, 1),
            )
    if preview:
        mix.fill(0)
    peak = abs(mix).max()
    if peak > 0.88:
        mix *= 0.88 / peak
    if 0 < peak < 0.08 and not preview:
        warnings.append("Quiet voice mix. Check gain before delivery.")
    for i, row in enumerate(timeline):
        if row["end"] - row["at"] < 0.42:
            warnings.append(f"Cue {i + 1} flashes by. Check readability.")
    return (
        {
            "title": title,
            "preview": preview,
            "cues": timeline,
            "chapters": [[seconds(at), s] for at, s in chapters],
            "seconds": seconds(total),
            "warnings": warnings,
        },
        mix,
        mouth,
        crowd,
    )


def clock(t):
    ms = round(t * 1000)
    return (
        f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    )


def write_sidecars(path, plan):
    subs = []
    meta = [";FFMETADATA1"]
    for i, u in enumerate(plan["cues"], 1):
        subs.append(f"{i}\n{clock(u['at'])} --> {clock(u['end'])}\n{u['text']}\n\n")
    chapters = plan["chapters"]
    for i, (start, title) in enumerate(chapters):
        end = chapters[i + 1][0] if i + 1 < len(chapters) else plan["seconds"]
        escaped = "".join(("\\" if ch in "\\;#=" else "") + ch for ch in title)
        meta.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={round(1000 * start)}",
                f"END={round(1000 * end)}",
                "title=" + escaped,
            ]
        )
    (path / "captions.srt").write_text("".join(subs), encoding="utf-8")
    (path / "plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (path / "chapters.txt").write_text("\n".join(meta) + "\n", encoding="utf-8")


def encode(path, plan, mix, mouth, crowd):
    name = "rehearsal.mp4" if plan["preview"] else "show.mp4"
    output = path / name
    count = math.ceil(len(mix) / SPF)
    mix = np.pad(mix, (0, count * SPF - len(mix)))
    audio = path / "mix.pcm"
    mix.astype("<f4", copy=False).tofile(audio)
    bg = stage.stage(), stage.stage(plan["title"])
    rows = plan["cues"]
    times = [u["at"] for u in rows]
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgba",
        "-video_size",
        "720x1280",
        "-framerate",
        str(FPS),
        "-i",
        "pipe:0",
        "-f",
        "f32le",
        "-ar",
        str(SR),
        "-ac",
        "1",
        "-i",
        str(audio),
        "-f",
        "ffmetadata",
        "-i",
        str(path / "chapters.txt"),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map_chapters",
        "2",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "veryfast",
        "-crf",
        "21",
        "-c:a",
        "aac",
        "-b:a",
        "144k",
        "-movflags",
        "+faststart",
        str(output),
    ]
    animate_silent = plan["preview"] and not mouth.any()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as writer:
        try:
            for frame in range(count):
                t = frame / FPS
                idx = bisect.bisect_right(times, t) - 1
                row = rows[idx]
                k = min(int(t * 100), len(mouth) - 1)
                v = mouth[k]
                if animate_silent and t < row["end"]:
                    v = 0.36 + 0.31 * math.sin(t * 24)
                stage.render(bg, t, row, idx, v, crowd[k])
                if plan["preview"]:
                    stage.txt("无声预演", 360, 1190, 29, stage.lamp)
                writer.stdin.write(
                    stage.sf.toarray(
                        colorType=stage.sk.ColorType.kRGBA_8888_ColorType
                    ).tobytes()
                )
        finally:
            writer.stdin.close()
        need(writer.wait() == 0, "Encoder failed")
    audio.unlink()
    (path / "chapters.txt").unlink()
    stats = json.loads(
        run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_chapters",
                "-of",
                "json",
                str(output),
            ]
        )
    )
    v = next(x for x in stats["streams"] if x["codec_type"] == "video")
    a = next(x for x in stats["streams"] if x["codec_type"] == "audio")
    need(
        v["codec_name"] == "h264"
        and (v["width"], v["height"]) == (720, 1280)
        and int(v["nb_frames"]) == count,
        "Video stream mismatch",
    )
    need(
        a["codec_name"] == "aac"
        and a["sample_rate"] == str(SR)
        and abs(float(a["duration"]) - count / FPS) < 0.05,
        "Audio stream mismatch",
    )
    need(len(stats["chapters"]) == len(plan["chapters"]), "Chapter count mismatch")
    for i, chapter in enumerate(stats["chapters"]):
        start, title = plan["chapters"][i]
        end = (
            plan["chapters"][i + 1][0]
            if i + 1 < len(plan["chapters"])
            else plan["seconds"]
        )
        need(
            chapter["tags"]["title"] == title
            and abs(float(chapter["start_time"]) - start) < 0.003
            and abs(float(chapter["end_time"]) - end) < 0.05,
            f"Chapter {i + 1} time or title mismatch",
        )
    run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(output),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-f",
            "null",
            "-",
        ]
    )
    return name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument(
        "--out", type=Path, help="Fresh directory for MP4, SRT and plan"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate inputs and cue layout without rendering",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Silent rehearsal using planned durations or actual files",
    )
    parser.add_argument(
        "--font", type=Path, help="Local TTF/OTF, first face for collections"
    )
    args = parser.parse_args()
    if not args.check and args.out is None:
        parser.error("Provide --out DIR or --check")
    try:
        for exe in ["ffmpeg", "ffprobe"]:
            need(shutil.which(exe), exe + " is required")
        manifest = args.manifest.resolve()
        doc = json.loads(manifest.read_text(encoding="utf-8-sig"))
        plan, mix, mouth, crowd = build(doc, manifest.parent, args.preview)
        chars = (
            plan["title"]
            + "MIC STANDUP / STUDIO"
            + ("无声预演" if args.preview else "")
        )
        chars += "".join(
            item.get(key, "")
            for item in plan["cues"]
            for key in ["text", "card", "stamp"]
        )
        plan["font"] = stage.configure(chars, args.font)
        stage.check_layout(plan["title"], plan["cues"])
        print(f"{plan['seconds']:.2f}s, {len(plan['cues'])} cues, {plan['font']}")
        for warning in plan["warnings"]:
            print("Warning:", warning)
        if args.check:
            return
        out = args.out.absolute()
        need(not os.path.lexists(out), f"{out} exists. Choose a new output directory.")
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            work = Path(tmp) / "render"
            work.mkdir(mode=0o700)
            write_sidecars(work, plan)
            name = encode(work, plan, mix, mouth, crowd)
            out.mkdir(mode=0o700)
            for f in work.iterdir():
                f.rename(out / f.name)
            print(out / name)
    except (ValueError, OSError, RuntimeError, OverflowError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
