"""Turn plain UTF-8 Mandarin lines into an animated MP4 without a cloud account."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Fixed PowerShell code. Dialogue and paths are data, not interpolated code.
WINDOWS_SPEECH = r"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
  $v = $s.GetInstalledVoices() | Where-Object {
    $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'zh-CN'
  } | Select-Object -First 1
  if (-not $v) { throw 'No zh-CN desktop speech voice installed' }
  $s.SelectVoice($v.VoiceInfo.Name)
  $s.SetOutputToWaveFile($env:STUDIO_AUDIO)
  $s.Speak([IO.File]::ReadAllText($env:STUDIO_TEXT, [Text.Encoding]::UTF8))
} finally { $s.Dispose() }
"""


def lines(text):
    """Retain every spoken word, preferring punctuation to hard cuts."""
    result = []
    for raw in text.splitlines():
        part = " ".join(raw.split())
        if "[[" in part or "]]" in part:
            raise ValueError("Remove speech control tags from the dialogue.")
        while len(part) > 26:
            stop = next(
                (j + 1 for j in range(25, 7, -1) if part[j] in "。！？；，、,.!?; "), 24
            )
            result.append(part[:stop].strip())
            part = part[stop:].strip()
        if part:
            result.append(part)
    if not result or sum(map(len, result)) > 5000 or len(result) > 400:
        raise ValueError("Use 1–400 spoken lines, up to 5000 characters per video.")
    return result


def speak(text, root, index):
    src = root / "speech.txt"
    if sys.platform == "darwin":
        target = root / f"{index:04}.aiff"
        cmd = [
            "/usr/bin/say",
            "-v",
            "Tingting",
            "-r",
            "190",
            "-o",
            str(target),
            "-f",
            str(src),
        ]
        env = None
    elif sys.platform == "win32":
        target = root / f"{index:04}.wav"
        powershell = (
            Path(os.environ["SystemRoot"])
            / "System32/WindowsPowerShell/v1.0/powershell.exe"
        )
        cmd = [
            str(powershell),
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            WINDOWS_SPEECH,
        ]
        env = dict(os.environ, STUDIO_AUDIO=str(target), STUDIO_TEXT=str(src))
    else:
        raise RuntimeError(
            "Built-in Mandarin narration requires macOS or Windows with a zh-CN voice."
        )
    src.write_text(text, encoding="utf-8")
    try:
        p = subprocess.run(cmd, env=env, timeout=45, check=False, capture_output=True)
        if p.returncode or not target.is_file():
            raise RuntimeError(
                "No usable Mandarin desktop voice. Check the installed zh-CN voices."
            )
    finally:
        src.unlink(missing_ok=True)
    return target


def prepare(dialogue, title, root, voice):
    import render

    beats = []
    tracks = []
    system = voice != "silent"
    if system:
        try:
            with tempfile.TemporaryDirectory(dir=root) as temp:
                staging = Path(temp).resolve()
                for index, text in enumerate(dialogue, 1):
                    p = speak(text, staging, index)
                    render.decode(staging, p.name)
                    tracks.append(p.name)
                for name in tracks:
                    (staging / name).rename(root / name)
        except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
            if voice == "system":
                raise
            print(
                f"System narration unavailable ({exc}). Making a SILENT rehearsal.",
                file=sys.stderr,
            )
            system = False
    for i, text in enumerate(dialogue, 1):
        last = i == len(dialogue)
        cue = {
            "at": 0,
            "text": text,
            "mood": "punch" if last else ("angry" if text.endswith("！") else "talk"),
        }
        beat = {
            "pause": 0.85 if last else (0.5 if i == len(dialogue) - 1 else 0.2),
            "cues": [cue],
        }
        if system:
            beat["audio"] = tracks[i - 1]
        else:
            beat["duration"] = round(max(1.25, len(text) / 4.5), 2)
        beats.append(beat)
    return {"title": title, "beats": beats}, system


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "script", type=Path, help="One spoken phrase per line, no directions"
    )
    parser.add_argument("--title", default="毒舌锐评")
    parser.add_argument("--out", type=Path, required=True, help="New directory")
    parser.add_argument(
        "--voice",
        choices=("auto", "system", "silent"),
        default="auto",
        help="auto tries local Mandarin speech, then a labeled silent animation",
    )
    parser.add_argument("--font", type=Path)
    args = parser.parse_args()
    try:
        import render
    except ImportError as exc:
        parser.error(
            f"{exc}. Install {HERE.parent / 'requirements.txt'} in an isolated Python 3.12 environment."
        )
    try:
        out = args.out.absolute()
        if os.path.lexists(out):
            parser.error("Output exists. Choose a new directory.")
        dialogue = lines(args.script.read_text(encoding="utf-8-sig"))
        title = render.string(args.title, "title", 30)
        render.ffmpeg()
        render.stage.configure(
            title + "MIC STANDUP / STUDIO无声预演" + "".join(dialogue), args.font
        )
        render.stage.check_layout(title, [{"text": t} for t in dialogue])
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            source = Path(tmp).resolve() / "source"
            source.mkdir(mode=0o700)
            doc, voiced = prepare(dialogue, title, source, args.voice)
            manifest = source / "show.json"
            manifest.write_text(
                json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf8"
            )
            work = source.parent / "render"
            cmd = [
                sys.executable,
                str(HERE / "render.py"),
                str(manifest),
                "--out",
                str(work),
            ]
            if not voiced:
                cmd.append("--preview")
            if args.font:
                cmd += ["--font", str(args.font.resolve())]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
            source.rename(work / "source")
            out.mkdir(mode=0o700)
            for f in work.iterdir():
                f.rename(out / f.name)
            print(
                "Local system narration" if voiced else "SILENT rehearsal, no narration"
            )
            print(out / ("show.mp4" if voiced else "rehearsal.mp4"))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
