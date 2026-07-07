from subtitle_remover.detect import TimingConfig, detect_events, refine_events
from subtitle_remover.probe import probe

from conftest import SUBTITLES


def test_detects_both_events_with_accurate_timing(test_video):
    info = probe(test_video)
    cfg = TimingConfig()
    raw = detect_events(str(test_video), cfg)
    events = refine_events(raw, cfg, info.width, info.height)

    assert len(events) == len(SUBTITLES), \
        f"expected {len(SUBTITLES)} events, got " \
        f"{[(e.start, e.end) for e in events]}"

    for ev, (start, end, _) in zip(events, SUBTITLES):
        assert abs(ev.start - start) < 0.3, (ev.start, start)
        assert abs(ev.end - end) < 0.3, (ev.end, end)


def test_boxes_cover_subtitle_area(test_video):
    info = probe(test_video)
    cfg = TimingConfig()
    raw = detect_events(str(test_video), cfg)
    events = refine_events(raw, cfg, info.width, info.height)

    for ev in events:
        # Subtitles are drawn at y = h-40 with fontsize 24.
        assert ev.box.y1 < info.height - 40
        assert ev.box.y2 > info.height - 40 + 10
        # Horizontally centered text: box must straddle the center.
        assert ev.box.x1 < info.width / 2 < ev.box.x2


def test_no_events_on_clean_band(test_video):
    # Scan a mid-frame band with no burned-in text (the top band is NOT
    # usable here: testsrc2 renders a real timecode there, which the
    # detector correctly reports as text). The mid band only sees moving
    # test-pattern content, which temporal stability must suppress.
    cfg = TimingConfig(band_top=0.35, band_bottom=0.55)
    raw = detect_events(str(test_video), cfg)
    assert raw == [], [(r.start, r.end, r.peak_ratio) for r in raw]
