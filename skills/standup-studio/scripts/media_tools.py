"""Local codecs for installed skills, including machines without FFmpeg on PATH."""

import json
import os
import shutil
import subprocess
from functools import lru_cache


@lru_cache
def ffmpeg():
    # The wheel is isolated from other applications' FFmpeg builds.
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        binary = shutil.which("ffmpeg")
        if binary:
            return binary
        raise RuntimeError(
            "Install the skill requirements or FFmpeg with libx264 and AAC."
        ) from None


def probe(path):
    """Only inspect a freshly encoded file, never arbitrary remote input."""
    binary = shutil.which("ffprobe")
    if binary:
        p = subprocess.run(
            [
                binary,
                "-v",
                "error",
                "-show_streams",
                "-show_chapters",
                "-of",
                "json",
                os.fspath(path),
            ],
            check=False,
            capture_output=True,
        )
        if p.returncode:
            raise ValueError(p.stderr.decode(errors="replace")[-2000:])
        return json.loads(p.stdout)
    try:
        import av
    except ImportError:
        raise RuntimeError(
            "Install the skill requirements or put ffprobe on PATH."
        ) from None
    with av.open(str(path)) as container:
        v = container.streams.video[0]
        a = container.streams.audio[0]
        chapters = []
        for item in container.chapters():
            tb = item["time_base"]
            tick = tb.numerator / tb.denominator
            chapters.append(
                {
                    "tags": item["metadata"],
                    "start_time": item["start"] * tick,
                    "end_time": item["end"] * tick,
                }
            )
        return {
            "streams": [
                {
                    "codec_type": "video",
                    "codec_name": v.name,
                    "width": v.width,
                    "height": v.height,
                    "nb_frames": v.frames,
                },
                {
                    "codec_type": "audio",
                    "codec_name": a.name,
                    "sample_rate": str(a.codec_context.sample_rate),
                    "duration": float(a.time_base * a.duration),
                },
            ],
            "chapters": chapters,
        }
