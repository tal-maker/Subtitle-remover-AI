"""ffprobe wrapper: extract the video properties the pipeline needs."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path


@dataclass
class VideoInfo:
    path: Path
    width: int
    height: int
    fps: float
    duration: float
    nb_frames: int
    video_codec: str
    pix_fmt: str
    has_audio: bool
    audio_codec: str | None


def probe(path: Path) -> VideoInfo:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    data = json.loads(out)

    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)

    fps = float(Fraction(video.get("avg_frame_rate") or video["r_frame_rate"]))
    duration = float(
        video.get("duration") or data["format"].get("duration") or 0.0
    )
    nb_frames = int(video.get("nb_frames") or round(duration * fps))

    return VideoInfo(
        path=path,
        width=int(video["width"]),
        height=int(video["height"]),
        fps=fps,
        duration=duration,
        nb_frames=nb_frames,
        video_codec=video["codec_name"],
        pix_fmt=video.get("pix_fmt", "yuv420p"),
        has_audio=audio is not None,
        audio_codec=audio["codec_name"] if audio else None,
    )
