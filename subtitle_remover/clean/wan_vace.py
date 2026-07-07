"""Wan VACE 14B mask-based video inpainting provider (via fal.ai).

`fal-ai/wan-vace-14b/inpainting` takes a source video + a mask video and
regenerates only the masked region — a strong fit for subtitle removal
because the mask guarantees the rest of the frame is untouched by the
model (we additionally composite, so preservation is double-guaranteed).

Pricing (2026): $0.04/s at 480p, $0.06/s at 580p, $0.08/s at 720p —
roughly 3-4x cheaper than Seedance.

Environment: FAL_KEY must be set.
"""

from __future__ import annotations

from pathlib import Path

from .base import CleanRequest, CleaningProvider, ProviderError

VACE_PROMPT = (
    "Clean background, no text, no subtitles, no captions. The scene "
    "continues naturally behind where the text was."
)


class WanVaceProvider(CleaningProvider):
    name = "wan-vace"
    max_clip_seconds = 10.0
    max_width = 1280
    max_height = 720
    needs_mask = True

    def __init__(self, resolution: str = "720p"):
        self.model = "fal-ai/wan-vace-14b/inpainting"
        self.resolution = resolution

    def clean(self, request: CleanRequest) -> Path:
        import fal_client

        if request.mask_video is None:
            raise ProviderError("wan-vace requires a mask video")

        clip_url = fal_client.upload_file(str(request.clip))
        mask_url = fal_client.upload_file(str(request.mask_video))
        try:
            result = fal_client.subscribe(
                self.model,
                arguments={
                    "prompt": VACE_PROMPT,
                    "video_url": clip_url,
                    "mask_url": mask_url,
                    "resolution": self.resolution,
                },
            )
        except Exception as exc:  # noqa: BLE001
            raise ProviderError(f"wan-vace request failed: {exc}") from exc

        video_url = (result or {}).get("video", {}).get("url")
        if not video_url:
            raise ProviderError(f"wan-vace returned no video: {result}")
        out = request.workdir / "cleaned_raw.mp4"
        from .seedance import _download

        _download(video_url, out)
        return out
