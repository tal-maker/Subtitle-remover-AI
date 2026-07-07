"""ffmpeg operations: extraction, mask rendering, compositing, assembly.

Quality strategy
----------------
Generative video APIs are capped at 720p and re-synthesize every pixel they
touch. To keep the source quality everywhere except the subtitle area:

1. Each dirty segment is extracted losslessly and (if needed) downscaled to
   the provider's max resolution.
2. The provider returns a cleaned clip.
3. We composite: the cleaned clip is scaled back to source resolution and
   ONLY the (feathered) mask region is taken from it — every other pixel
   comes from the original segment.

The final video is assembled by concatenating passthrough and cleaned
segments re-encoded with identical parameters, then muxing the original
audio track(s) untouched.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from .events import Box
from .probe import VideoInfo

# Visually lossless intermediate encoding for segment work.
INTERMEDIATE_ARGS = [
    "-c:v", "libx264", "-preset", "slow", "-crf", "12",
    "-pix_fmt", "yuv420p",
]


def _run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffmpeg failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr[-2000:]}"
        )


def extract_segment(
    src: Path,
    start: float,
    end: float,
    out: Path,
    fps: float,
    scale_to: tuple[int, int] | None = None,
) -> None:
    """Frame-accurate extraction of [start, end) — video only, near-lossless."""
    filters = [f"fps={fps}"]
    if scale_to:
        filters.append(
            f"scale={scale_to[0]}:{scale_to[1]}:flags=lanczos"
        )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{start:.6f}", "-to", f"{end:.6f}",
        "-i", str(src),
        "-vf", ",".join(filters),
        "-an",
        *INTERMEDIATE_ARGS,
        str(out),
    ]
    _run(cmd)


def render_mask_video(
    boxes: list[Box],
    width: int,
    height: int,
    duration: float,
    fps: float,
    out: Path,
    feather: int = 0,
) -> None:
    """Render a mask video: white filled boxes on black, optionally blurred.

    A static union mask for the whole segment keeps the provider's temporal
    behaviour stable (no flickering mask edges).
    """
    draw = "".join(
        f"drawbox=x={b.x1}:y={b.y1}:w={b.width}:h={b.height}"
        f":color=white:t=fill,"
        for b in boxes
    ).rstrip(",")
    filters = draw if draw else "null"
    if feather > 0:
        filters += f",boxblur={feather}:{feather}"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi",
        "-i", f"color=c=black:s={width}x{height}:r={fps}:d={duration:.6f}",
        "-vf", filters,
        *INTERMEDIATE_ARGS,
        str(out),
    ]
    _run(cmd)


def composite_cleaned_region(
    original_seg: Path,
    cleaned_seg: Path,
    mask_video: Path,
    out: Path,
    width: int,
    height: int,
) -> None:
    """Splice provider output into the original: mask region only, feathered.

    maskedmerge: output = original*(1-mask) + cleaned*mask, per pixel.
    The cleaned clip and mask are scaled to source resolution first; the
    provider may have returned a different resolution/fps, so we normalize
    fps to the original's timebase via shortest matching.
    """
    filter_complex = (
        f"[1:v]scale={width}:{height}:flags=lanczos,format=gbrp[clean];"
        f"[2:v]scale={width}:{height},format=gray,"
        f"boxblur=6:6[mask];"
        f"[0:v]format=gbrp[orig];"
        f"[orig][clean][mask]maskedmerge,format=yuv420p[out]"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(original_seg),
        "-i", str(cleaned_seg),
        "-i", str(mask_video),
        "-filter_complex", filter_complex,
        "-map", "[out]",
        "-shortest",
        *INTERMEDIATE_ARGS,
        str(out),
    ]
    _run(cmd)


def conform_clip(
    src: Path,
    out: Path,
    width: int,
    height: int,
    fps: float,
    duration: float,
) -> None:
    """Force a provider clip to exactly match segment geometry and timing."""
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src),
        "-vf",
        f"scale={width}:{height}:flags=lanczos,fps={fps},"
        f"setpts=PTS-STARTPTS",
        "-t", f"{duration:.6f}",
        "-an",
        *INTERMEDIATE_ARGS,
        str(out),
    ]
    _run(cmd)


def assemble(
    segments: list[Path],
    src: Path,
    info: VideoInfo,
    out: Path,
    crf: int = 18,
) -> None:
    """Concat segment clips and mux the ORIGINAL audio stream(s) back in."""
    workdir = out.parent
    concat_list = workdir / "concat.txt"
    concat_list.write_text(
        "".join(f"file '{p.resolve()}'\n" for p in segments)
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-i", str(src),
        "-map", "0:v:0",
        "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
        "-pix_fmt", info.pix_fmt if info.pix_fmt.startswith("yuv420") else "yuv420p",
    ]
    if info.has_audio:
        cmd += ["-map", "1:a?", "-c:a", "copy"]
    cmd += ["-movflags", "+faststart", str(out)]
    _run(cmd)


def extract_frame(src: Path, t: float, out: Path) -> None:
    """Grab a single frame at time t as PNG (for detection/QA)."""
    _run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{t:.6f}", "-i", str(src),
        "-frames:v", "1", str(out),
    ])
