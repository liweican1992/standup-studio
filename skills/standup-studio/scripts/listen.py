"""Make numbered listening copies. This utility cannot judge pronunciation."""

import argparse
import csv
import json
import math
import subprocess
from pathlib import Path

from media_tools import ffmpeg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("render_dir", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--terms", nargs="+", help="Only lines containing any of these terms"
    )
    args = parser.parse_args()
    try:
        root = args.render_dir
        plan = json.loads((root / "plan.json").read_text(encoding="utf8"))
        if plan["preview"]:
            parser.error("Rehearsal is silent. Review a voiced render.")
        cues = [
            (i, c)
            for i, c in enumerate(plan["cues"], 1)
            if not args.terms or any(term in c["text"] for term in args.terms)
        ]
        if not cues:
            parser.error("No matching cue")
        args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
        with (args.out / "index.tsv").open("x", encoding="utf8", newline="") as f:
            table = csv.writer(f, delimiter="\t")
            table.writerow(["file", "start_s", "end_s", "line", "notes"])
            for i, c in cues:
                t0 = max(0, c["at"] - 0.28)
                dt = c["end"] + 0.3 - t0
                if not math.isfinite(dt) or dt <= 0:
                    parser.error("Invalid cue duration")
                path = args.out / f"{i:04d}.wav"
                subprocess.run(
                    [
                        ffmpeg(),
                        "-v",
                        "error",
                        "-nostdin",
                        "-n",
                        "-ss",
                        str(t0),
                        "-i",
                        str(root / "show.mp4"),
                        "-t",
                        str(dt),
                        "-ar",
                        "24000",
                        "-ac",
                        "1",
                        str(path),
                    ],
                    check=True,
                )
                if path.stat().st_size < 100:
                    parser.error(f"Empty listening window: {i}")
                line = c["text"]
                table.writerow(
                    [
                        path.name,
                        c["at"],
                        c["end"],
                        (
                            "'" + line
                            if line.lstrip().startswith(("=", "+", "-", "@"))
                            else line
                        ),
                        "",
                    ]
                )
        print(f"{len(cues)} listening copies in {args.out}")
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
