"""Seedance 2.0 provider (via fal.ai).

Uses `bytedance/seedance-2.0/reference-to-video`: the dirty clip is passed
as a video reference (@Video1) with an instruction prompt to remove the
subtitles while keeping everything else identical. Seedance 2.0 edits the
referenced footage rather than generating from scratch.

Limits (fal.ai, 2026): clips up to 15 s, output 480p/720p.
Pricing: ~$0.30/s standard, ~$0.24/s fast tier; video-reference inputs get
a 0.6x multiplier.

Environment: FAL_KEY must be set.
"""

from __future__ import annotations

import math
from pathlib import Path

from .base import CleanRequest, CleaningProvider, ProviderError

SEEDANCE_PROMPT = (
    "@Video1 is the input video. Reproduce @Video1 exactly, with one "
    "change: completely remove the burned-in subtitles / caption text at "
    "the bottom of the frame, filling in the background behind them "
    "naturally. Everything else must stay identical to @Video1: the same "
    "people, faces, motion, timing, colors, lighting and camera work. "
    "Do not add any new elements, text or effects."
)


class SeedanceProvider(CleaningProvider):
    name = "seedance"
    max_clip_seconds = 15.0
    max_width = 1280
    max_height = 720
    needs_mask = False

    def __init__(self, fast: bool = False, resolution: str = "720p"):
        self.model = (
            "bytedance/seedance-2.0/fast/reference-to-video"
            if fast else "bytedance/seedance-2.0/reference-to-video"
        )
        self.resolution = resolution

    def clean(self, request: CleanRequest) -> Path:
        import fal_client  # lazy: only needed when this provider is used

        clip_url = fal_client.upload_file(str(request.clip))
        # Seedance durations are whole seconds in [4, 15].
        duration = min(15, max(4, math.ceil(request.duration)))
        try:
            result = fal_client.subscribe(
                self.model,
                arguments={
                    "prompt": SEEDANCE_PROMPT,
                    "video_urls": [clip_url],
                    "resolution": self.resolution,
                    "duration": str(duration),
                    "aspect_ratio": "auto",
                    "generate_audio": False,
                },
            )
        except Exception as exc:  # noqa: BLE001 - surface provider failures
            raise ProviderError(f"seedance request failed: {exc}") from exc

        video_url = (result or {}).get("video", {}).get("url")
        if not video_url:
            raise ProviderError(f"seedance returned no video: {result}")
        out = request.workdir / "cleaned_raw.mp4"
        _download(video_url, out)
        return out


def _download(url: str, out: Path) -> None:
    import urllib.request

    with urllib.request.urlopen(url) as resp, open(out, "wb") as fh:
        while chunk := resp.read(1 << 20):
            fh.write(chunk)
