"""Core data model: subtitle events and processing segments.

A *subtitle event* is a contiguous time range in which a burned-in subtitle
is visible, together with the (stabilized) region it occupies.

A *segment* is a slice of the source video that either needs cleaning
(contains one or more subtitle events) or can be copied through untouched.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path


@dataclass
class Box:
    """Pixel-space bounding box (inclusive left/top, exclusive right/bottom)."""

    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def width(self) -> int:
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        return self.y2 - self.y1

    def union(self, other: "Box") -> "Box":
        return Box(
            min(self.x1, other.x1),
            min(self.y1, other.y1),
            max(self.x2, other.x2),
            max(self.y2, other.y2),
        )

    def expand(self, px: int, py: int, frame_w: int, frame_h: int) -> "Box":
        """Dilate the box by (px, py) pixels, clamped to the frame."""
        return Box(
            max(0, self.x1 - px),
            max(0, self.y1 - py),
            min(frame_w, self.x2 + px),
            min(frame_h, self.y2 + py),
        )

    def iou(self, other: "Box") -> float:
        ix1, iy1 = max(self.x1, other.x1), max(self.y1, other.y1)
        ix2, iy2 = min(self.x2, other.x2), min(self.y2, other.y2)
        if ix2 <= ix1 or iy2 <= iy1:
            return 0.0
        inter = (ix2 - ix1) * (iy2 - iy1)
        union = self.width * self.height + other.width * other.height - inter
        return inter / union if union else 0.0


@dataclass
class SubtitleEvent:
    """One burned-in subtitle: visible from `start` to `end` seconds."""

    start: float
    end: float
    box: Box
    text: str = ""
    confidence: float = 1.0

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass
class Segment:
    """A processing unit of the timeline.

    `needs_cleaning` segments are sent to the inpainting/editing provider;
    the rest are stream-copied from the source.
    """

    start: float
    end: float
    needs_cleaning: bool
    events: list[SubtitleEvent] = field(default_factory=list)
    index: int = -1

    @property
    def duration(self) -> float:
        return self.end - self.start

    def union_box(self) -> Box | None:
        if not self.events:
            return None
        box = self.events[0].box
        for ev in self.events[1:]:
            box = box.union(ev.box)
        return box


def save_events(events: list[SubtitleEvent], path: Path) -> None:
    path.write_text(
        json.dumps([asdict(ev) for ev in events], indent=2, ensure_ascii=False)
    )


def load_events(path: Path) -> list[SubtitleEvent]:
    raw = json.loads(path.read_text())
    return [
        SubtitleEvent(
            start=item["start"],
            end=item["end"],
            box=Box(**item["box"]),
            text=item.get("text", ""),
            confidence=item.get("confidence", 1.0),
        )
        for item in raw
    ]
