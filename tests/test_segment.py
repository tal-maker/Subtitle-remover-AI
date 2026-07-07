from subtitle_remover.events import Box, SubtitleEvent
from subtitle_remover.segment import PlanConfig, plan_segments


BOX = Box(100, 300, 500, 340)


def ev(start, end):
    return SubtitleEvent(start=start, end=end, box=BOX)


def assert_covers_timeline(segments, duration):
    assert segments[0].start == 0.0
    assert abs(segments[-1].end - duration) < 1e-6
    for a, b in zip(segments, segments[1:]):
        assert abs(a.end - b.start) < 1e-9, "gap or overlap between segments"


def test_no_events_single_passthrough():
    segs = plan_segments([], 60.0)
    assert len(segs) == 1
    assert not segs[0].needs_cleaning
    assert_covers_timeline(segs, 60.0)


def test_basic_alternation():
    segs = plan_segments([ev(10, 12), ev(30, 33)], 60.0)
    assert_covers_timeline(segs, 60.0)
    flags = [s.needs_cleaning for s in segs]
    assert flags == [False, True, False, True, False]
    dirty = [s for s in segs if s.needs_cleaning]
    # Padding applied
    assert dirty[0].start < 10 and dirty[0].end > 12


def test_nearby_events_merged():
    cfg = PlanConfig(merge_gap=1.0, pad=0.3)
    segs = plan_segments([ev(10, 12), ev(12.5, 14)], 60.0, cfg)
    dirty = [s for s in segs if s.needs_cleaning]
    assert len(dirty) == 1
    assert dirty[0].events == [
        e for s in segs for e in s.events
    ]


def test_long_event_chunked_to_provider_limit():
    cfg = PlanConfig(max_segment=10.0)
    segs = plan_segments([ev(5, 40)], 60.0, cfg)
    assert_covers_timeline(segs, 60.0)
    dirty = [s for s in segs if s.needs_cleaning]
    assert len(dirty) >= 4
    assert all(s.duration <= 10.0 + 1e-6 for s in dirty)
    # Chunks are contiguous
    for a, b in zip(dirty, dirty[1:]):
        assert abs(a.end - b.start) < 1e-9


def test_events_at_video_edges():
    segs = plan_segments([ev(0.0, 2.0), ev(58.5, 60.0)], 60.0)
    assert_covers_timeline(segs, 60.0)
    assert segs[0].needs_cleaning
    assert segs[-1].needs_cleaning
