"""Audio fixtures are deterministic tones. Diction needs separate listening."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np

SKILL = Path(__file__).resolve().parents[1] / "skills" / "standup-studio"
sys.path.insert(0, str(SKILL / "scripts"))
import make_video
import render
import stage


def tone(path, seconds, freq):
    t = np.arange(round(16000 * seconds)) / 16000
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, 16000, 0, "NONE", ""))
        f.writeframes((np.sin(2 * np.pi * freq * t) * 3200).astype("<i2").tobytes())


class StageTest(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name).resolve()
        tone(self.root / "host.wav", 1, 236)
        tone(self.root / "crowd.wav", 0.25, 560)
        self.beat = {
            "audio": "host.wav",
            "chapter": "Hello",
            "cues": [
                {"at": 0, "text": "Hello"},
                {"at": 0.6, "text": "Wait!", "mood": "punch", "stamp": "DONE"},
            ],
            "pause": 0.4,
            "effects": [{"at": 1.1, "audio": "crowd.wav"}],
        }
        self.show = {
            "title": "Mic",
            "beats": [
                self.beat,
                {
                    "chapter": "Return",
                    "audio": "host.wav",
                    "cues": [{"at": 0, "text": "Again!"}],
                    "pause": 0.2,
                },
            ],
        }

    def test_dialogue_keeps_words_and_rejects_control_tags(self):
        sentence = "先问问，你到底想要什么？" * 6
        pieces = make_video.lines(sentence)
        self.assertEqual("".join(pieces), sentence)
        self.assertTrue(all(0 < len(line) <= 26 for line in pieces))
        for script in ["   ", "[[rate 300]] 改速", "字" * 5001]:
            with self.assertRaises(ValueError):
                make_video.lines(script)

    def test_missing_voice_switches_entire_cut_to_preview(self):
        parts = ["第一句。", "第二句！"]

        def fake_voice(text, root, i):
            if i == 2:
                raise RuntimeError("No Mandarin voice")
            tone(root / "0001.wav", 0.5, 420)
            return root / "0001.wav"

        folder = self.root / "new"
        folder.mkdir()
        with patch.object(make_video, "speak", fake_voice):
            doc, voiced = make_video.prepare(parts, "试音", folder, "auto")
            self.assertFalse(voiced)
            self.assertFalse(list(folder.glob("*.wav")))
            self.assertTrue(all("audio" not in b for b in doc["beats"]))
            with self.assertRaisesRegex(RuntimeError, "No Mandarin"):
                make_video.prepare(parts, "试音", folder, "system")
        plan, mix, *_ = render.build(doc, folder, True)
        self.assertEqual([x["text"] for x in plan["cues"]], parts)
        self.assertFalse(mix.any())

    def test_plain_text_to_mp4_without_path_codecs(self):
        import av

        script = self.root / "台词 甲.txt"
        script.write_text("周末别让我乱买。\n买个开箱器！", encoding="utf-8-sig")
        out = self.root / "成片 01"
        cmd = [
            sys.executable,
            str(SKILL / "scripts/make_video.py"),
            str(script),
            "--voice",
            "silent",
            "--out",
            str(out),
        ]
        env = dict(os.environ, PATH="", PYTHONUTF8="1")
        subprocess.run(cmd, check=True, env=env, cwd=self.root)
        plan = json.loads((out / "plan.json").read_text(encoding="utf8"))
        self.assertTrue(plan["preview"])
        self.assertEqual(
            [c["text"] for c in plan["cues"]], ["周末别让我乱买。", "买个开箱器！"]
        )
        self.assertFalse((out / "show.mp4").exists())
        with av.open(str(out / "rehearsal.mp4")) as f:
            frames = list(f.decode(audio=0))
            self.assertTrue(frames)
            self.assertLess(
                max(abs(frame.to_ndarray()).max() for frame in frames), 0.001
            )
        self.assertTrue((out / "source/show.json").exists())
        self.assertNotEqual(
            subprocess.run(cmd, check=False, capture_output=True, env=env).returncode, 0
        )

    def test_system_recording_to_verified_mp4(self):
        import av

        script = self.root / "speech.txt"
        script.write_text("先来一句。\n再来一句。", encoding="utf8")
        out = self.root / "结果"

        def fake_voice(text, root, i):
            target = root / f"{i:04}.wav"
            tone(target, 0.7 if i == 1 else 1, 320)
            return target

        with (
            patch.object(make_video, "speak", fake_voice),
            patch.object(sys, "argv", ["make_video", str(script), "--out", str(out)]),
        ):
            make_video.main()
        plan = json.loads((out / "plan.json").read_text(encoding="utf8"))
        self.assertFalse(plan["preview"])
        self.assertAlmostEqual(plan["cues"][1]["at"], 1.2)
        with av.open(str(out / "show.mp4")) as f:
            self.assertGreater(
                max(abs(frame.to_ndarray()).max() for frame in f.decode(audio=0)), 0.03
            )
        self.assertTrue((out / "captions.srt").is_file())

    def test_three_recordings_set_their_own_timing(self):
        sample = json.loads(
            (SKILL / "assets/first-show.json").read_text(encoding="utf-8")
        )
        for beat, duration in zip(sample["beats"], (1, 1.5, 0.75)):
            subprocess.run(
                [
                    render.ffmpeg(),
                    "-nostdin",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    f"sine=frequency=300:duration={duration}",
                    "-c:a",
                    "aac",
                    str(self.root / beat["audio"]),
                ],
                check=True,
            )
        plan, _, _, _ = render.build(sample, self.root, False)
        for cue, expected in zip(plan["cues"], (0, 1.2, 3.25)):
            self.assertAlmostEqual(cue["at"], expected, delta=0.06)
        self.assertEqual(plan["cues"][-1]["text"], "一块手表。")
        self.assertAlmostEqual(plan["seconds"], 4.9, delta=0.09)

    def test_mouth_ignores_fx(self):
        plan, sound, jaw, crowd = render.build(self.show, self.root, False)
        self.assertAlmostEqual(plan["seconds"], 2.6)
        self.assertEqual(plan["cues"][2]["at"], 1.4)
        self.assertGreater(crowd[120], 0.5)
        self.assertGreater(abs(sound[56000:61000]).max(), 0.01)
        self.assertEqual(jaw[120], 0)

    def test_reject_mistimed_cue(self):
        for t in [0, -0.1, 1, True, float("nan")]:
            self.beat["cues"][1]["at"] = t
            with self.assertRaises(ValueError):
                render.build(self.show, self.root, False)

    def test_no_overrun(self):
        self.beat["pause"] = 0.1
        with self.assertRaisesRegex(ValueError, "exceeds"):
            render.build(self.show, self.root, False)

    def test_no_path_escape(self):
        d = self.root / "nested"
        d.mkdir()
        with self.assertRaises(ValueError):
            render.decode(d, "../host.wav")

    def test_preview_is_explicit_and_silent(self):
        sample = json.loads((SKILL / "assets/demo.json").read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError, "needs audio"):
            render.build(sample, self.root, False)
        plan, a, _, _ = render.build(sample, self.root, True)
        self.assertTrue(plan["preview"])
        self.assertEqual(a.max(), 0)

    def test_dont_hide_accidental_silence(self):
        tone(self.root / "host.wav", 1, 0)
        with self.assertRaisesRegex(ValueError, "Silent"):
            render.build(self.show, self.root, False)

    def test_layout_detects_overflow(self):
        stage.configure("studio")
        with self.assertRaisesRegex(ValueError, "Split"):
            stage.check_layout("studio", [{"text": "studio " * 11}])

    def test_implicit_opener(self):
        del self.beat["chapter"]
        plan, *_ = render.build(self.show, self.root, False)
        self.assertEqual(plan["chapters"], [[0, "Mic"], [1.4, "Return"]])

    def test_early_laugh(self):
        self.beat["effects"][0]["at"] = 0.1
        plan, *_ = render.build(self.show, self.root, False)
        self.assertTrue(any("overlaps speech" in msg for msg in plan["warnings"]))

    def test_publish_local(self):
        src = self.root / "show.json"
        src.write_text(json.dumps(self.show), encoding="utf8")
        out = self.root / "v1"
        cmd = [
            sys.executable,
            str(SKILL / "scripts/render.py"),
            str(src),
            "--out",
            str(out),
        ]
        subprocess.run(cmd, check=True)
        self.assertIn("00:00:01,400", (out / "captions.srt").read_text(encoding="utf8"))
        self.assertGreater((out / "show.mp4").stat().st_size, 1000)
        subprocess.run(
            [
                sys.executable,
                str(SKILL / "scripts/listen.py"),
                str(out),
                "--out",
                str(self.root / "clips"),
                "--terms",
                "Wait",
            ],
            check=True,
        )
        self.assertEqual(
            [p.name for p in (self.root / "clips").glob("*.wav")], ["0002.wav"]
        )
        self.assertNotEqual(
            subprocess.run(cmd, capture_output=True, check=False).returncode, 0
        )


if __name__ == "__main__":
    unittest.main()
