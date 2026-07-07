"""End-to-end: full pipeline on the synthetic video with the local
(OpenCV) provider — no API key needed. Asserts that the output has no
detectable subtitles left, same duration, and audio preserved."""

from pathlib import Path

from subtitle_remover.clean import get_provider
from subtitle_remover.detect import TimingConfig, detect_events
from subtitle_remover.pipeline import PipelineConfig, process_video
from subtitle_remover.probe import probe


def test_full_pipeline_local_provider(test_video, tmp_path):
    out = tmp_path / "clean.mp4"
    provider = get_provider("local")

    report = process_video(
        test_video, out, provider, workdir=tmp_path / "work",
        cfg=PipelineConfig(), verbose=False,
    )

    assert out.exists()
    assert report.events == 2
    # The two events are 1.5s apart < merge_gap, so they merge into one
    # cleaning segment.
    assert report.segments_cleaned >= 1
    assert report.qa_failures == []

    src_info = probe(test_video)
    out_info = probe(out)
    assert abs(out_info.duration - src_info.duration) < 0.5
    assert out_info.width == src_info.width
    assert out_info.height == src_info.height
    assert out_info.has_audio, "original audio must be preserved"

    # The decisive check: run detection on the OUTPUT — nothing remains.
    residual = detect_events(str(out), TimingConfig())
    assert residual == [], \
        f"subtitles remain: {[(r.start, r.end) for r in residual]}"


def test_resume_skips_existing_segments(test_video, tmp_path):
    out = tmp_path / "clean.mp4"
    workdir = tmp_path / "work"
    provider = get_provider("local")

    process_video(test_video, out, provider, workdir, verbose=False)
    seg_files = sorted((workdir / "segments").glob("seg_*.mp4"))
    mtimes = {p: p.stat().st_mtime_ns for p in seg_files}

    # Second run must reuse every existing segment (no recompute).
    process_video(test_video, out, provider, workdir, verbose=False)
    for p in seg_files:
        assert p.stat().st_mtime_ns == mtimes[p], f"{p} was recomputed"
