# Subtitle Remover AI

Remove hardcoded (burned-in) subtitles from video using generative video
models — end to end: detect subtitle in/out timing, erase each subtitled
span completely, rebuild the original video, and export a clean file.
Works on a single episode or a whole season directory.

```
subtitle-remover clean episode.mp4 --provider seedance -o episode_clean.mp4
subtitle-remover clean /season1/   --provider wan-vace -o /season1_clean/
```

## How it works

```
video ─► 1. DETECT   subtitle events (in/out + stable region masks)
      ─► 2. PLAN     cut the timeline into passthrough / cleaning segments
      ─► 3. CLEAN    send each dirty segment to a generative video model
      ─► 4. COMPOSITE take ONLY the masked region from the model output;
                      every other pixel stays original
      ─► 5. ASSEMBLE  concat segments, mux the original audio untouched
      ─► 6. QA        re-run detection on the result; auto-retry with a
                      wider mask if any text survived
```

### Detection: timing decoupled from OCR

Frame-by-frame OCR is a bad change detector — its output jitters even when
pixels are static, which produces flaky in/out timestamps (the classic
failure mode of PaddleOCR+ProPainter pipelines). Instead, timing comes
from cheap, stable image processing on the subtitle band:

- **text-pixel filter** — bright strokes adjacent to dark outline pixels,
  minus long straight structures, keeping only character-shaped
  connected components;
- **temporal stability** — pixels must persist across N consecutive
  frames (subtitles are static, scenery moves);
- **hysteresis + minimum duration** — separate on/off thresholds segment
  the timeline into events without flicker;
- **event splitting** — a drastic mask-shape change while "on" splits
  back-to-back subtitles.

Each event gets **one static mask** (the union of its text pixels over
time, dilated) — exactly what video inpainting models want; jittery
per-frame boxes cause flicker and halos.

### Cleaning providers

| provider | mechanism | price* | notes |
|---|---|---|---|
| `seedance` | Seedance 2.0 `reference-to-video` (fal.ai): clip passed as `@Video1` + instruction to reproduce it without subtitles | ~$0.18/s | best reconstruction quality |
| `seedance-fast` | same, fast tier | ~$0.145/s | |
| `wan-vace` | Wan VACE 14B mask-based video inpainting (fal.ai): regenerates only the masked region | $0.04–0.08/s | 3–4× cheaper, mask-guaranteed preservation |
| `local` | OpenCV Telea inpainting, offline | free | previews/tests; smears on moving backgrounds |

\* per second of *cleaned* footage — you only pay for subtitled spans,
not the whole episode. `subtitle-remover estimate` prints the cost before
you commit.

Whichever provider runs, the pipeline **composites only the masked
region** back into the original frames, so picture quality outside the
subtitle area is untouched by the model (important: generative APIs are
capped at 720p — the composite step is what keeps your 1080p/4K source
intact everywhere else).

## Install

```bash
pip install -e ".[fal]"        # fal providers (seedance / wan-vace)
export FAL_KEY=...             # from https://fal.ai/dashboard/keys
```

Requires `ffmpeg`/`ffprobe` on PATH and Python ≥ 3.10.

## Usage

```bash
# 1. Inspect: what would be cleaned, and where?
subtitle-remover detect episode.mp4            # writes episode.events.json

# 2. Price it
subtitle-remover estimate episode.mp4 --provider seedance

# 3. Clean one episode
subtitle-remover clean episode.mp4 --provider seedance -o clean.mp4

# 4. Clean a whole season (recursive, mirrors the directory tree)
subtitle-remover clean /shows/s01/ --provider wan-vace -o /shows/s01_clean/
```

Useful flags:

- `--band-top 0.68` — where the subtitle band starts (fraction of frame
  height); lower it for high-riding subs, or set `--band-top 0 --band-bottom 0.3`
  for top-positioned subtitles.
- `--workdir DIR` — work/resume directory. Interrupted runs resume from
  the last finished segment; **paid API calls are never repeated**.
- `--keep-work` — keep intermediates (masks, per-segment clips) for
  inspection.
- `--no-qa` — skip the post-clean verification pass.
- `--force` — overwrite existing outputs.

Every run writes `report.json` into the workdir: per-segment status, QA
results, and any segments that needed a retry or fell back to the
original.

## Batch behaviour

- Directory inputs are scanned recursively for `.mp4/.mkv/.mov/.avi/.webm/.m4v/.ts`.
- Each episode gets its own workdir and report; one failing episode
  doesn't stop the batch (exit code reflects failures).
- Already-produced outputs are skipped unless `--force`.

## Development

```bash
pip install -e ".[dev]"
python -m pytest tests/       # includes a full end-to-end run on a
                              # synthesized subtitled video (no API key)
```

## Architecture

```
subtitle_remover/
├── cli.py            command-line interface (detect / estimate / clean)
├── pipeline.py       per-video orchestration, resume, QA, reporting
├── probe.py          ffprobe wrapper
├── events.py         SubtitleEvent / Segment / Box data model
├── segment.py        timeline planner (merge, pad, chunk to provider limits)
├── ffmpeg_ops.py     extraction, mask rendering, composite, assembly
├── detect/
│   ├── timing.py     stage 1: per-event in/out from band image analysis
│   └── boxes.py      stage 2: stable per-event masks/boxes
└── clean/
    ├── base.py       provider interface
    ├── seedance.py   Seedance 2.0 reference-to-video (fal.ai)
    ├── wan_vace.py   Wan VACE 14B mask inpainting (fal.ai)
    └── local.py      offline OpenCV inpainting
```
