"""Segment planning: turn subtitle events into a full-timeline cut list.

The timeline is partitioned into alternating segments:
  - passthrough segments (no subtitles) — stream-copied from the source,
  - cleaning segments (subtitles visible) — extracted, sent to the
    cleaning provider, and spliced back.

Design constraints:
  - Generative video APIs have a max clip duration; long subtitle runs are
    split into chunks no longer than `max_segment`.
  - Events separated by less than `merge_gap` are merged into one segment
    (avoids many tiny API calls and visible seams between events).
  - Each cleaning segment is padded by `pad` seconds on both sides so the
    provider sees the subtitle appear/disappear with context, and cuts do
    not land exactly on the first/last subtitle frame.
"""

from __future__ import annotations

from dataclasses import dataclass

from .events import Segment, SubtitleEvent


@dataclass
class PlanConfig:
    merge_gap: float = 1.0      # merge events closer than this (seconds)
    pad: float = 0.3            # context padding around each dirty range
    max_segment: float = 10.0   # provider max clip duration
    min_segment: float = 0.5    # avoid degenerate sub-frame segments


def plan_segments(
    events: list[SubtitleEvent],
    duration: float,
    config: PlanConfig | None = None,
) -> list[Segment]:
    """Build an ordered, gap-free list of segments covering [0, duration]."""
    cfg = config or PlanConfig()

    if not events:
        return [Segment(0.0, duration, needs_cleaning=False, index=0)]

    events = sorted(events, key=lambda e: e.start)

    # 1. Pad and merge overlapping/nearby dirty ranges.
    dirty: list[tuple[float, float, list[SubtitleEvent]]] = []
    for ev in events:
        start = max(0.0, ev.start - cfg.pad)
        end = min(duration, ev.end + cfg.pad)
        if dirty and start - dirty[-1][1] < cfg.merge_gap:
            prev_start, prev_end, prev_events = dirty[-1]
            dirty[-1] = (prev_start, max(prev_end, end), prev_events + [ev])
        else:
            dirty.append((start, end, [ev]))

    # 2. Absorb passthrough slivers shorter than min_segment into neighbors.
    merged: list[tuple[float, float, list[SubtitleEvent]]] = []
    for rng in dirty:
        if merged and rng[0] - merged[-1][1] < cfg.min_segment:
            s, _, evs = merged[-1]
            merged[-1] = (s, rng[1], evs + rng[2])
        else:
            merged.append(rng)

    # 3. Emit alternating segments; split dirty ranges at max_segment.
    segments: list[Segment] = []
    cursor = 0.0
    for start, end, evs in merged:
        if start > cursor:
            segments.append(Segment(cursor, start, needs_cleaning=False))
        chunk_start = start
        while chunk_start < end:
            chunk_end = min(chunk_start + cfg.max_segment, end)
            # Avoid a trailing sliver shorter than min_segment.
            if end - chunk_end < cfg.min_segment:
                chunk_end = end
                if chunk_end - chunk_start > cfg.max_segment:
                    chunk_end = chunk_start + (end - chunk_start) / 2
            chunk_events = [
                e for e in evs if e.start < chunk_end and e.end > chunk_start
            ]
            segments.append(
                Segment(chunk_start, chunk_end, needs_cleaning=True,
                        events=chunk_events)
            )
            chunk_start = chunk_end
        cursor = end
    if cursor < duration:
        segments.append(Segment(cursor, duration, needs_cleaning=False))

    for i, seg in enumerate(segments):
        seg.index = i
    return segments
