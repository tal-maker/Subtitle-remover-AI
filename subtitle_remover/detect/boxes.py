"""Stage 2 — turn raw timing events into stable frame-space boxes.

One static, generously dilated mask per event (the union of text pixels
over the event's lifetime) is what video inpainting models want; per-frame
jittery boxes cause flicker and halos.
"""

from __future__ import annotations

import cv2
import numpy as np

from ..events import Box, SubtitleEvent
from .timing import RawEvent, TimingConfig


def event_boxes(
    raw: RawEvent,
    cfg: TimingConfig,
    frame_w: int,
    frame_h: int,
    pad_x: int = 24,
    pad_y: int = 14,
    min_area_frac: float = 0.00015,
) -> list[Box]:
    """Connected components of the union mask → merged line boxes, mapped
    back to full-frame pixel coordinates and dilated."""
    mask = raw.band_mask
    # Connect characters into text lines before finding components.
    line_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 5))
    lines = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, line_kernel)

    n, _, stats, _ = cv2.connectedComponentsWithStats(lines, connectivity=8)
    band_h, band_w = mask.shape

    band_px_w = frame_w * (cfg.band_right - cfg.band_left)
    band_px_h = frame_h * (cfg.band_bottom - cfg.band_top)
    sx = band_px_w / band_w
    sy = band_px_h / band_h
    ox = frame_w * cfg.band_left
    oy = frame_h * cfg.band_top

    boxes: list[Box] = []
    min_area = min_area_frac * band_w * band_h
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < min_area:
            continue
        boxes.append(
            Box(
                int(ox + x * sx), int(oy + y * sy),
                int(ox + (x + w) * sx), int(oy + (y + h) * sy),
            ).expand(pad_x, pad_y, frame_w, frame_h)
        )

    return merge_overlapping(boxes)


def merge_overlapping(boxes: list[Box]) -> list[Box]:
    """Union boxes that overlap or nearly touch (subtitle lines)."""
    merged = list(boxes)
    changed = True
    while changed:
        changed = False
        out: list[Box] = []
        for box in merged:
            for i, existing in enumerate(out):
                if _near(existing, box):
                    out[i] = existing.union(box)
                    changed = True
                    break
            else:
                out.append(box)
        merged = out
    return merged


def _near(a: Box, b: Box, gap: int = 20) -> bool:
    return not (
        a.x2 + gap < b.x1 or b.x2 + gap < a.x1
        or a.y2 + gap < b.y1 or b.y2 + gap < a.y1
    )


def refine_events(
    raw_events: list[RawEvent],
    cfg: TimingConfig,
    frame_w: int,
    frame_h: int,
) -> list[SubtitleEvent]:
    """Raw timing events → SubtitleEvents with stable frame-space boxes."""
    events: list[SubtitleEvent] = []
    for raw in raw_events:
        boxes = event_boxes(raw, cfg, frame_w, frame_h)
        if not boxes:
            continue
        box = boxes[0]
        for extra in boxes[1:]:
            box = box.union(extra)
        events.append(
            SubtitleEvent(
                start=raw.start,
                end=raw.end,
                box=box,
                confidence=min(1.0, raw.peak_ratio / 0.01),
            )
        )
    return events
