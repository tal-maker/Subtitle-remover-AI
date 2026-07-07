"""End-to-end pipeline for a single video.

    detect -> plan -> (extract -> clean -> conform -> composite) -> assemble

Every stage writes its output into the video's work directory, and every
stage is skipped on re-run if its output already exists — so an interrupted
episode resumes where it stopped, and cleaning API calls are never paid
twice.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .clean import CleanRequest, CleaningProvider, ProviderError
from .detect import TimingConfig, detect_events, refine_events
from .events import Segment, load_events, save_events
from .ffmpeg_ops import (
    assemble,
    composite_cleaned_region,
    conform_clip,
    extract_segment,
    render_mask_video,
)
from .probe import VideoInfo, probe
from .segment import PlanConfig, plan_segments


@dataclass
class PipelineConfig:
    timing: TimingConfig = field(default_factory=TimingConfig)
    plan: PlanConfig = field(default_factory=PlanConfig)
    mask_pad_x: int = 24
    mask_pad_y: int = 14
    retry_pad: int = 30          # extra mask dilation on QA retry
    qa_enabled: bool = True
    qa_max_ratio: float = 0.0025  # text-pixel ratio allowed after cleaning
    final_crf: int = 18


@dataclass
class SegmentResult:
    index: int
    start: float
    end: float
    cleaned: bool
    qa_passed: bool | None = None
    retried: bool = False
    error: str | None = None


@dataclass
class VideoReport:
    source: str
    output: str | None
    duration: float
    events: int
    segments_total: int
    segments_cleaned: int
    cleaned_seconds: float
    qa_failures: list[int] = field(default_factory=list)
    segment_results: list[SegmentResult] = field(default_factory=list)

    def to_json(self) -> str:
        from dataclasses import asdict
        return json.dumps(asdict(self), indent=2)


def _provider_scale(info: VideoInfo, provider: CleaningProvider) -> tuple[int, int] | None:
    """Downscale target for provider input, preserving aspect; None if the
    source already fits. Dimensions are forced even for codec safety."""
    if info.width <= provider.max_width and info.height <= provider.max_height:
        return None
    ratio = min(provider.max_width / info.width, provider.max_height / info.height)
    w = int(info.width * ratio) // 2 * 2
    h = int(info.height * ratio) // 2 * 2
    return (w, h)


def _qa_check(clip: Path, cfg: PipelineConfig) -> bool:
    """Re-run the text detector on a cleaned segment: no subtitle events
    should remain."""
    qa_cfg = TimingConfig(
        band_top=cfg.timing.band_top,
        band_bottom=cfg.timing.band_bottom,
        band_left=cfg.timing.band_left,
        band_right=cfg.timing.band_right,
        on_ratio=cfg.qa_max_ratio,
        off_ratio=cfg.qa_max_ratio / 2,
        min_duration=0.4,
    )
    return len(detect_events(str(clip), qa_cfg)) == 0


def process_video(
    src: Path,
    out: Path,
    provider: CleaningProvider,
    workdir: Path,
    cfg: PipelineConfig | None = None,
    verbose: bool = True,
) -> VideoReport:
    cfg = cfg or PipelineConfig()
    workdir.mkdir(parents=True, exist_ok=True)
    info = probe(src)

    def say(msg: str) -> None:
        if verbose:
            print(msg, flush=True)

    # ---- Stage 1: detection (cached) ------------------------------------
    events_path = workdir / "events.json"
    if events_path.exists():
        events = load_events(events_path)
        say(f"[detect] loaded {len(events)} cached events")
    else:
        say(f"[detect] scanning {src.name} ({info.duration:.0f}s @ {info.fps:.3g}fps)")
        raw = detect_events(str(src), cfg.timing, progress=verbose)
        events = refine_events(raw, cfg.timing, info.width, info.height)
        save_events(events, events_path)
        say(f"[detect] {len(events)} subtitle events")

    # ---- Stage 2: segment plan ------------------------------------------
    plan_cfg = PlanConfig(
        merge_gap=cfg.plan.merge_gap,
        pad=cfg.plan.pad,
        max_segment=min(cfg.plan.max_segment, provider.max_clip_seconds),
        min_segment=cfg.plan.min_segment,
    )
    segments = plan_segments(events, info.duration, plan_cfg)
    dirty = [s for s in segments if s.needs_cleaning]
    say(
        f"[plan] {len(segments)} segments, {len(dirty)} need cleaning "
        f"({sum(s.duration for s in dirty):.1f}s of {info.duration:.1f}s)"
    )

    # ---- Stage 3: per-segment processing ---------------------------------
    seg_dir = workdir / "segments"
    seg_dir.mkdir(exist_ok=True)
    scale = _provider_scale(info, provider)
    report = VideoReport(
        source=str(src), output=None, duration=info.duration,
        events=len(events), segments_total=len(segments),
        segments_cleaned=len(dirty),
        cleaned_seconds=sum(s.duration for s in dirty),
    )

    final_clips: list[Path] = []
    for seg in segments:
        final = seg_dir / f"seg_{seg.index:04d}.mp4"
        result = SegmentResult(seg.index, seg.start, seg.end, seg.needs_cleaning)
        if final.exists():
            final_clips.append(final)
            report.segment_results.append(result)
            continue

        if not seg.needs_cleaning:
            extract_segment(src, seg.start, seg.end, final, info.fps)
            final_clips.append(final)
            report.segment_results.append(result)
            continue

        say(f"[clean] segment {seg.index} "
            f"{seg.start:.2f}-{seg.end:.2f}s via {provider.name}")
        try:
            _clean_segment(src, info, seg, provider, seg_dir, final, scale, cfg, result)
        except ProviderError as exc:
            # Keep going: fall back to the original segment, record failure.
            result.error = str(exc)
            result.qa_passed = False
            report.qa_failures.append(seg.index)
            say(f"[clean] segment {seg.index} FAILED: {exc}")
            extract_segment(src, seg.start, seg.end, final, info.fps)
        final_clips.append(final)
        report.segment_results.append(result)
        if result.qa_passed is False and result.error is None:
            report.qa_failures.append(seg.index)

    # ---- Stage 4: assemble ------------------------------------------------
    say(f"[assemble] {len(final_clips)} segments -> {out.name}")
    out.parent.mkdir(parents=True, exist_ok=True)
    assemble(final_clips, src, info, out, crf=cfg.final_crf)
    report.output = str(out)
    (workdir / "report.json").write_text(report.to_json())
    return report


def _clean_segment(
    src: Path,
    info: VideoInfo,
    seg: Segment,
    provider: CleaningProvider,
    seg_dir: Path,
    final: Path,
    scale: tuple[int, int] | None,
    cfg: PipelineConfig,
    result: SegmentResult,
) -> None:
    work = seg_dir / f"seg_{seg.index:04d}_work"
    work.mkdir(exist_ok=True)

    original = work / "original.mp4"
    if not original.exists():
        extract_segment(src, seg.start, seg.end, original, info.fps)

    pw, ph = scale if scale else (info.width, info.height)
    clip_for_provider = work / "provider_input.mp4"
    if scale:
        if not clip_for_provider.exists():
            extract_segment(src, seg.start, seg.end, clip_for_provider,
                            info.fps, scale_to=scale)
    else:
        clip_for_provider = original

    boxes = [ev.box for ev in seg.events]
    if not boxes and seg.needs_cleaning:
        raise ProviderError("dirty segment without boxes")

    def build_masks(extra_pad: int) -> tuple[Path, Path]:
        sx, sy = pw / info.width, ph / info.height
        provider_boxes = [
            type(b)(
                int(b.x1 * sx), int(b.y1 * sy), int(b.x2 * sx), int(b.y2 * sy)
            ).expand(extra_pad, extra_pad, pw, ph)
            for b in boxes
        ]
        full_boxes = [
            b.expand(extra_pad, extra_pad, info.width, info.height)
            for b in boxes
        ]
        pm = work / f"mask_provider_p{extra_pad}.mp4"
        fm = work / f"mask_full_p{extra_pad}.mp4"
        if not pm.exists():
            render_mask_video(provider_boxes, pw, ph, seg.duration, info.fps, pm)
        if not fm.exists():
            render_mask_video(full_boxes, info.width, info.height,
                              seg.duration, info.fps, fm)
        return pm, fm

    attempts = [0, cfg.retry_pad] if cfg.qa_enabled else [0]
    last_error: Exception | None = None
    for attempt_idx, extra_pad in enumerate(attempts):
        provider_mask, full_mask = build_masks(extra_pad)
        request = CleanRequest(
            clip=clip_for_provider,
            mask_video=provider_mask if provider.needs_mask else None,
            boxes=boxes,
            duration=seg.duration,
            fps=info.fps,
            width=pw,
            height=ph,
            workdir=work,
        )
        try:
            raw_clean = provider.clean(request)
        except ProviderError as exc:
            last_error = exc
            continue

        conformed = work / "cleaned_conformed.mp4"
        conform_clip(raw_clean, conformed, info.width, info.height,
                     info.fps, seg.duration)
        composite_cleaned_region(
            original, conformed, full_mask, final, info.width, info.height
        )
        if not cfg.qa_enabled:
            result.qa_passed = None
            return
        if _qa_check(final, cfg):
            result.qa_passed = True
            result.retried = attempt_idx > 0
            return
        result.retried = attempt_idx > 0

    if last_error is not None and not final.exists():
        raise ProviderError(str(last_error))
    if not final.exists():
        raise ProviderError("cleaning produced no output")
    result.qa_passed = False
