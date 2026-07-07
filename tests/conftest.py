"""Shared fixture: synthesize a test video with burned-in subtitles.

The clip has moving content (a drifting gradient + moving shapes) with two
white subtitle lines burned into the bottom band at known timestamps, so
detection accuracy can be asserted against ground truth.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

FPS = 25
W, H = 640, 360
DURATION = 12.0

# Ground truth: (start, end, text)
SUBTITLES = [
    (2.0, 4.5, "Hello there, this is line one"),
    (6.0, 9.0, "And a second subtitle appears"),
]


def make_test_video(path: Path) -> None:
    sub_draws = []
    for start, end, text in SUBTITLES:
        escaped = text.replace(":", r"\:").replace("'", r"\'")
        sub_draws.append(
            f"drawtext=text='{escaped}':fontcolor=white:fontsize=24"
            f":borderw=2:bordercolor=black"
            f":x=(w-text_w)/2:y=h-40"
            f":enable='between(t,{start},{end})'"
        )
    filters = ",".join([
        "format=yuv420p",
        # moving box for non-static content
        "drawbox=x='mod(t*50,540)':y=100:w=80:h=60:color=orange:t=fill",
        *sub_draws,
    ])
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi",
        "-i", f"testsrc2=size={W}x{H}:rate={FPS}:duration={DURATION}",
        "-f", "lavfi",
        "-i", f"sine=frequency=440:duration={DURATION}",
        "-vf", filters,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-c:a", "aac", "-shortest",
        str(path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


@pytest.fixture(scope="session")
def test_video(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("video") / "subtitled.mp4"
    make_test_video(path)
    return path
