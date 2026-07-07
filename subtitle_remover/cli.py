"""Command-line interface.

    subtitle-remover detect  EPISODE.mp4                # detection only
    subtitle-remover clean   EPISODE.mp4 -o clean.mp4   # full pipeline
    subtitle-remover clean   /season1/  -o /season1_clean/   # whole set
    subtitle-remover estimate EPISODE.mp4               # cost preview
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .clean import get_provider
from .detect import TimingConfig, detect_events, refine_events
from .events import save_events
from .pipeline import PipelineConfig, process_video
from .probe import probe
from .segment import PlanConfig, plan_segments

VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v", ".ts"}

# $/second of cleaned footage, rough (fal.ai 2026 pricing).
PROVIDER_COST_PER_SEC = {
    "seedance": 0.30 * 0.6,       # video-reference multiplier
    "seedance-fast": 0.24 * 0.6,
    "wan-vace": 0.08,
    "local": 0.0,
}


def _timing_from_args(args) -> TimingConfig:
    return TimingConfig(
        band_top=args.band_top,
        band_bottom=args.band_bottom,
        min_duration=args.min_duration,
    )


def _iter_videos(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(
        p for p in path.rglob("*")
        if p.is_file() and p.suffix.lower() in VIDEO_EXTS
    )


def cmd_detect(args) -> int:
    for video in _iter_videos(Path(args.input)):
        info = probe(video)
        print(f"== {video.name} ({info.duration:.0f}s)")
        raw = detect_events(str(video), _timing_from_args(args), progress=True)
        events = refine_events(raw, _timing_from_args(args), info.width, info.height)
        out = Path(args.out) if args.out else video.with_suffix(".events.json")
        save_events(events, out)
        total = sum(e.duration for e in events)
        print(f"   {len(events)} events, {total:.1f}s subtitled -> {out}")
        for ev in events[: args.show]:
            print(f"   {ev.start:8.2f} - {ev.end:8.2f}  "
                  f"box=({ev.box.x1},{ev.box.y1},{ev.box.x2},{ev.box.y2})")
    return 0


def cmd_estimate(args) -> int:
    timing = _timing_from_args(args)
    grand = 0.0
    for video in _iter_videos(Path(args.input)):
        info = probe(video)
        raw = detect_events(str(video), timing, progress=True)
        events = refine_events(raw, timing, info.width, info.height)
        segments = plan_segments(events, info.duration, PlanConfig())
        dirty_secs = sum(s.duration for s in segments if s.needs_cleaning)
        cost = dirty_secs * PROVIDER_COST_PER_SEC.get(args.provider, 0.0)
        grand += cost
        print(f"{video.name}: {len(events)} events, "
              f"{dirty_secs:.0f}s to clean, ~${cost:.2f} ({args.provider})")
    print(f"TOTAL: ~${grand:.2f}")
    return 0


def cmd_clean(args) -> int:
    src = Path(args.input)
    videos = _iter_videos(src)
    if not videos:
        print(f"no videos found under {src}", file=sys.stderr)
        return 1

    provider = get_provider(args.provider)
    cfg = PipelineConfig(timing=_timing_from_args(args))
    cfg.qa_enabled = not args.no_qa

    batch = len(videos) > 1 or src.is_dir()
    out_root = Path(args.out) if args.out else None
    work_root = Path(args.workdir) if args.workdir else Path(".subtitle-remover-work")

    failures = 0
    for video in videos:
        if batch:
            rel = video.relative_to(src) if src.is_dir() else Path(video.name)
            out = (out_root or src / "cleaned") / rel.with_suffix(".mp4")
            workdir = work_root / rel.with_suffix("")
        else:
            out = out_root or video.with_name(video.stem + ".clean.mp4")
            if out.is_dir():
                out = out / (video.stem + ".clean.mp4")
            workdir = work_root / video.stem

        if out.exists() and not args.force:
            print(f"skip {video.name}: {out} exists (use --force)")
            continue

        print(f"\n=== {video.name} -> {out}")
        try:
            report = process_video(video, out, provider, workdir, cfg)
        except Exception as exc:  # noqa: BLE001 - keep batch going
            print(f"FAILED {video.name}: {exc}", file=sys.stderr)
            failures += 1
            continue
        status = "OK" if not report.qa_failures else \
            f"WARN qa_failures={report.qa_failures}"
        print(f"=== done: {report.segments_cleaned} segments cleaned, {status}")
        if not args.keep_work and not report.qa_failures:
            import shutil
            shutil.rmtree(workdir, ignore_errors=True)

    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="subtitle-remover",
        description="Remove hardcoded subtitles from video using generative "
                    "video models.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p):
        p.add_argument("input", help="video file or directory")
        p.add_argument("--band-top", type=float, default=0.68,
                       help="subtitle band top (fraction of height)")
        p.add_argument("--band-bottom", type=float, default=1.0)
        p.add_argument("--min-duration", type=float, default=0.25,
                       help="ignore events shorter than this (s)")

    p_detect = sub.add_parser("detect", help="detect subtitle events only")
    add_common(p_detect)
    p_detect.add_argument("-o", "--out", help="events JSON output path")
    p_detect.add_argument("--show", type=int, default=10,
                          help="print first N events")
    p_detect.set_defaults(func=cmd_detect)

    p_est = sub.add_parser("estimate", help="estimate cleaning cost")
    add_common(p_est)
    p_est.add_argument("--provider", default="seedance",
                       choices=list(PROVIDER_COST_PER_SEC))
    p_est.set_defaults(func=cmd_estimate)

    p_clean = sub.add_parser("clean", help="full pipeline: detect+clean+export")
    add_common(p_clean)
    p_clean.add_argument("-o", "--out",
                         help="output file (single video) or directory (batch)")
    p_clean.add_argument("--provider", default="seedance",
                         choices=["seedance", "seedance-fast", "wan-vace", "local"])
    p_clean.add_argument("--workdir", help="work/resume directory")
    p_clean.add_argument("--keep-work", action="store_true",
                         help="keep intermediate files")
    p_clean.add_argument("--no-qa", action="store_true",
                         help="skip post-clean verification")
    p_clean.add_argument("--force", action="store_true",
                         help="overwrite existing outputs")
    p_clean.set_defaults(func=cmd_clean)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
