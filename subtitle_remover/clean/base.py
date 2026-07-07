"""Cleaning provider interface.

A provider receives one dirty segment (video clip + mask video + boxes) and
returns a clip of the same duration with the subtitles removed. Providers
differ in mechanism (prompt-based editing vs mask-based inpainting), limits
and price — the pipeline handles chunking, scaling and compositing, so
implementations only deal with their API.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from ..events import Box


@dataclass
class CleanRequest:
    clip: Path                 # extracted dirty segment (provider-sized)
    mask_video: Path | None    # mask clip, same geometry as `clip`
    boxes: list[Box]           # subtitle boxes in `clip` coordinates
    duration: float
    fps: float
    width: int
    height: int
    workdir: Path              # scratch dir for this segment


DEFAULT_REMOVAL_PROMPT = (
    "Remove all subtitles, captions and burned-in text overlays from the "
    "video. Reconstruct the background behind the text naturally. Keep "
    "everything else in the video exactly the same: same people, same "
    "motion, same colors, same lighting, same camera movement. Do not add "
    "anything new."
)


class CleaningProvider(ABC):
    """One backend capable of removing subtitles from a short clip."""

    name: str = "base"
    max_clip_seconds: float = 10.0
    max_width: int = 1280
    max_height: int = 720
    needs_mask: bool = False

    @abstractmethod
    def clean(self, request: CleanRequest) -> Path:
        """Return path to the cleaned clip (any resolution/fps; the
        pipeline conforms and composites it afterwards)."""


class ProviderError(RuntimeError):
    pass
