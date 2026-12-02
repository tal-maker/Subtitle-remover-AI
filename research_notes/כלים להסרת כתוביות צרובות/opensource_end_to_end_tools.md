# Open-source end-to-end tools for removing burned-in subtitles from video (state as of 2026-12-02)

Scope: ready-made applications and pipelines only, not the underlying inpainting models. GitHub star counts, push dates and licenses come from the GitHub search API, queried 2026-12-02.

Research limits: this session's network blocked huggingface.co, comfy.org, cloud.tencent.com and gitcode.csdn.net. Hugging Face Spaces, the ComfyUI hub page, and Chinese write-ups were therefore seen only through search snippets. I found no Reddit or Hacker News threads with first-hand quality reports on these tools: searches returned vendor pages only. Bilibili and Zhihu were not reachable.

## 1. Which projects exist, and which are actively maintained?

### Takeaway
One project dominates: YaoFANGUK/video-subtitle-remover (VSR), with about 14k stars and Apache-2.0 code. Its last code release was v1.4.0 on 2026-04-09, and it has had no code commits since April 2026. Nearly every other "subtitle remover" on GitHub is a VSR fork or wrapper, or an orchestrator around STTN, LaMa or ProPainter. A few are newer and more engineered: SysAdminDoc/VideoSubtitleRemover ("VSR Pro"), KKenny0/videowipe and sting11k/erasedub. The biggest newer repo, xuliang2024/video-watermark-remover "CleanFrame", is open-source UI and orchestration only: its actual inpainting is a paid ByteDance Volcengine cloud API.

### Cited Findings

**YaoFANGUK/video-subtitle-remover (VSR): the reference tool**
- 14,003 stars. Apache-2.0. Description: "AI-based tool for removing hard-coded subtitles and text-like watermarks from videos or Pictures", running locally with no third-party API. [GitHub search API](https://github.com/YaoFANGUK/video-subtitle-remover)
- Recent commits: April 8–11, 2026 brought detection-algorithm optimization, multilingual translation support, a fix for a LAMA-mode deadlock at 100%, a progress-bar crash fix, and a subtitle-extraction feature. The most recent commit is a README-only update on 2026-06-30. [GitHub commits](https://github.com/YaoFANGUK/video-subtitle-remover/commits/main)
- Releases:
  - v1.4.0 ("Latest", 09 Apr; the commit history places it in 2026): per-task subtitle areas, OCR switched to PP-OCRv5, a save-path setting, batch image watermark removal, Python 3.13 support, and Apple M-series support.
  - v1.1.0: added the STTN algorithm.
  - v1.0.0: first Windows GPU executable.
  - [Releases](https://github.com/YaoFANGUK/video-subtitle-remover/releases)
- 188 open issues. Recent ones (Jun–Nov 2026) are mostly GPU acceleration not working (#240, #242, #253), "slow, and useless on dynamic watermarks" (#259), text with shadow effects not fully removed (#255), "no difference before/after" (#243), STTN output not playing in Chrome (#256), and requests for a headless CLI or server (#246), a CLI from the GUI (#244), a Gradio web UI (#239) and ROCm support (#237). [Issues](https://github.com/YaoFANGUK/video-subtitle-remover/issues)
- An unofficial repack, "Video Subtitle Remover v1.4.0 with CUDA/GPU restored: portable embedded-Python build for Windows + NVIDIA", exists. This suggests the official GPU builds were broken for some users. [wpp666/VideoSubtitleRemover140mix](https://github.com/wpp666/VideoSubtitleRemover140mix)
- Distribution: prebuilt Windows 7z packages for CPU, DirectML, CUDA 11.8, CUDA 12.6 and CUDA 12.8 (Python 3.12, Paddle 3.0.0, Torch 2.7.0), plus Docker images `eritpchy/video-subtitle-remover:1.4.0-{cuda11.8,cuda12.6,cuda12.8,directml,cpu}`, plus a source install. [README_en](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)
- It has many low-star forks and spin-offs (dozens on GitHub with 0–9 stars, e.g. YerongLi "with crop", sueun-dev/video-text-eraser "Apple Silicon native refactored fork", StevenQii408/Watermark_Remove, gass88wei/subzero "video-subtitle-remover-gpu"). [GitHub search](https://github.com/search?q=video-subtitle-remover)
- A Hugging Face Space mirror of VSR exists. [paulpang/video-subtitle-remover Space](https://huggingface.co/spaces/paulpang/video-subtitle-remover/blob/21f6b04281ccaeec2a2f58b58bf12c4bd116cc25/README_en.md)

**xaiojie/video-subtitle-remover: VSR fork with a headless server**
- Same algorithms as VSR. Adds:
  - a browser web UI
  - headless config for Linux GPU servers without Qt
  - a task queue that runs each task in its own subprocess, with progress and cancel
  - an `nvidia-smi` GPU panel
  - multi-region selection and comparison playback

  0 stars. [xaiojie fork](https://github.com/xaiojie/video-subtitle-remover)

**SysAdminDoc/VideoSubtitleRemover ("VSR Pro"): heavily extended fork**
- 120 stars. MIT. Last push 2026-11-30. Version badge v3.42.0. Windows-only builds: a CPU build (99 MB installer) and an NVIDIA build (a 2.1 GB ZIP split in two parts). "Builds on YaoFANGUK/video-subtitle-remover". [README](https://github.com/SysAdminDoc/VideoSubtitleRemover)
- Features:
  - batch folder queue with pause/resume checkpointing
  - CLI with presets and JSON track plans (`--plan-out` / `--plan-in`)
  - mask review and correction
  - mask import/export
  - FFV1 lossless intermediate
  - variable-frame-rate (VFR) timing preservation
  - multi-track audio passthrough
  - a PSNR/SSIM/VMAF self-test
  - "Karaoke grouping"
  - a chyron-vs-subtitle filter
  - fade-aware masks
  - an optional "clean plate / donor video" path

  [README](https://github.com/SysAdminDoc/VideoSubtitleRemover)
- Observation, not sourced: the release cadence (v3.42) and the very long feature list suggest the project is largely AI-assisted and maintained by one person. Treat its claims as unverified.

**KKenny0/videowipe**
- 76 stars. **GPL-3.0**. Created 2025-07-24, last push 2026-11-29, v0.12.0. Install is from source only (not on PyPI). It offers a CLI, Docker, a local web UI and a Python SDK.
- Pipeline: detect → group text into tracks → a reviewable "WipePlan" (remove or keep each track) → STTN by default, with optional ProPainter "or any external inpainting command".
- It positions itself against VSR: "Use VideoWipe when you need to see the detection before it erases, run it headless".
- The maintainers admit "Pixel-perfect reconstruction across arbitrary videos remains unverified."

[README](https://github.com/KKenny0/videowipe)

**sting11k/erasedub**
- 13 stars. Apache-2.0. Last push 2026-11-30. A translation and dubbing pipeline with hardsub erasure included.
- Erasers: STTN by default; opt-in ProPainter (flagged non-commercial); LaMa for CPU or Apple MPS.
- Detection uses RapidOCR with PaddleOCR models.
- It can offload erasure to Modal cloud GPUs.

[README](https://github.com/sting11k/erasedub)

**xuliang2024/video-watermark-remover ("净影 CleanFrame")**
- 617 stars. Apache-2.0. Last push 2026-11-30. A FastAPI and React batch workstation aimed at short-drama localization (whole seasons of 80–120 episodes).
- The inpainting itself runs on the Volcengine LAS cloud operator `las_video_inpaint_pro v1`. You must bring your own Volcengine LAS/TOS credentials, and the hosted SaaS is erasevid.com.
- Pricing:

  | Tier | Price |
  |---|---|
  | Lite, standard subtitle detection | ¥0.50/min |
  | Pro, standard detection | ¥1.50/min |
  | Pro "precise" (VLM-based localization) | ¥3.00/min |

- Other features: up to 4K and 3 hours per file, a scheduler with 10 concurrent jobs, region templates on a normalized 1000×1000 canvas with per-box time ranges, and a "subtitle_protect" mode.

[README](https://github.com/xuliang2024/video-watermark-remover)

**ComfyUI nodes and workflows**
- allenflux/ComfyUI-Video-Subtitle-Remover: 0 stars, created 2026-11-07, Apache-2.0. It ports VSR's LaMa, STTN and OpenCV into the nodes `VSR Remove Subtitles` (auto-detects in the bottom quarter of the frame by default) and `VSR Remove Watermark`. Weights come from a separate models repo. [README](https://github.com/allenflux/ComfyUI-Video-Subtitle-Remover)
- Hejunlong27/VidPure: 1 star. An orchestrator (CLI, web UI and ComfyUI nodes) chaining IOPaint-LaMa per-frame removal with ffmpeg delogo/blur/crop fast paths, Real-ESRGAN upscaling and whisper re-subtitling. Batches are capped at 60 videos of 90 s or less (adjustable), which makes it short-video oriented. [README](https://github.com/Hejunlong27/VidPure)
- ComfyUI hub workflow "Remove Subtitles from Video – LTX 2.3 LoRA": uses an IC-LoRA file `ltx2.3-ic-subtitles-remove-general.safetensors` at strength 1.2 with a "remove subtitles and text occlusions" prompt. This is a mask-free generative approach. [comfy.org hub](https://comfy.org/hub/workflows/remove-subtitles-from-video-ltx-2-3-lora-1785e38f230a/) (seen via search snippet only; page not fetchable from this session)
- Zarxrax/removetext is an LTX LoRA that targets credits and text overlays in anime. Its author says it "generalizes to live-action content quite well". [HF](https://huggingface.co/Zarxrax/removetext) (search snippet only)
- Community RunningHub workflows:
  - Florence2/BiRefNet masks → Wan MiniMax-Remover, 81-frame default. Removing watermark and subtitles together "may remove the entire frame", so do separate passes. [RunningHub](https://www.runninghub.ai/post/1949690862814023681)
  - DiffuEraser subtitle/watermark workflow. [RunningHub](https://www.runninghub.ai/post/1904921330204987393)
  - Both seen via search snippets.

**Research-grade, subtitle-specific**
- silent-commit/CLEAR:
  - 30 stars, Apache-2.0, ICML 2026 Oral.
  - Mask-free, end-to-end subtitle removal using a LoRA (rank 64) on Wan2.1-Fun-1.3B-Control, with an 81-frame sliding window. A CogVideoX variant was added 2026-04.
  - Trained only on Chinese subtitles; claims zero-shot transfer to English, Japanese, Arabic and others.
  - Self-reported 4.86 s/frame.

  [README](https://github.com/silent-commit/CLEAR)
- hxyiiii/MFVSR: a benchmark with 3,000 paired videos, 16 languages and 24 subtitle configurations; paper arXiv 2610.18461. [README](https://github.com/hxyiiii/MFVSR)
- Rats20/EraseSubtitles: 35 stars, "Multilingual Subtitle Text Detection and Removal using Video Inpainting", last push 2022-12. **Abandoned.** [GitHub](https://github.com/Rats20/EraseSubtitles)

**Small and niche (0–2 stars, mostly 2026)**
- nutuzar/nErase: GPL-3.0, VapourSynth blur/remove. [GitHub](https://github.com/nutuzar/nErase)
- cunzai97/subswap: OCR cue tracking → LaMa plus motion-compensated temporal fill → LLM translation. [GitHub](https://github.com/cunzai97/subswap)
- C-Hipple/remove-hardsubs: a Claude Code skill doing per-glyph LaMa. [GitHub](https://github.com/C-Hipple/remove-hardsubs)
- linkic0/remove-subtitle: a ProPainter skill. [GitHub](https://github.com/linkic0/remove-subtitle)
- haoqiny/Subtitle-removal: E2FGVI. [GitHub](https://github.com/haoqiny/Subtitle-removal)
- guochaopeng110-maker/EraseVideoSubtitle: a Next.js front-end for Volcengine MediaKit subtitle erasure (cloud). [GitHub](https://github.com/guochaopeng110-maker/EraseVideoSubtitle)
- Related watermark tools: D-Ogi/WatermarkRemover-AI (2,191 stars, MIT, Florence-2 + LaMa, images and video) and david419kr/lama-cleaner-video-gui (76 stars) are logo/watermark-oriented, not subtitle-specific. [GitHub search](https://github.com/D-Ogi/WatermarkRemover-AI)

### Inferences
- The open-source ecosystem has no serious second-generation subtitle remover with community traction. VSR is the only mature, widely used project, and it is in maintenance mode: one release in 2026 (April), README-only activity since, and growing unanswered GPU-build issues.
- The 2026 forks (VSR Pro, videowipe, erasedub) add the production features a TV-episode pipeline needs: track review, batch, CLI, VFR/audio fidelity. They still sit on the same 2020–2023 inpainting backends (STTN, LaMa, ProPainter).
- The newest quality direction is generative and diffusion-based: CLEAR on Wan2.1, an LTX-2.3 IC-LoRA, and Wan MiniMax-Remover or DiffuEraser in ComfyUI. This conceptually matches the user's Seedance / Wan VACE prototype. These exist only as research code or ComfyUI workflows, not as batch-ready tools.

### Gaps
- Hugging Face Spaces could not be enumerated: the host was blocked. Gitee, Bilibili and Zhihu could not be searched directly.
- Exact open, closed and total issue counts for forks, and VSR's closed-issue count, were not obtained.
- The author and license of the LTX-2.3 subtitle IC-LoRA could not be verified, because comfy.org and Hugging Face were blocked.

## 2. Detection method and inpainting backends per tool; speed vs. quality modes

### Takeaway
Almost everything uses PaddleOCR or RapidOCR (PP-OCRv4/v5/v6 text detection) to build masks, then one of four backends:
- STTN: fast, temporal, default in almost every tool
- LaMa: per-frame, prone to flicker
- ProPainter: best for motion, very heavy on VRAM, non-commercial weights
- OpenCV: classical, fast, low quality

STTN with "skip detection" (a fixed region box) is the speed mode. ProPainter is the quality mode for motion.

### Cited Findings
- **VSR modes:**
  - CLI `--inpaint-mode {sttn-auto, sttn-det, lama, propainter, opencv}`, default `sttn-auto`. Multiple `--subtitle-area-coords` boxes are allowed. [README_en](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)
  - The detection default in config is `SubtitleDetectMode.PP_OCRv5_SERVER`, with a PP_OCRv5_MOBILE option. [config.py](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/backend/config.py)
  - The README warns that PP-OCRv4-Server detection accuracy "seems suboptimal" on Apple Silicon. [README_en](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)
- **VSR's own guidance:**
  - STTN: "Good for live-action videos and fast in speed, capable of skipping subtitle detection".
  - LAMA: "Best for images and effective for animated videos, moderate speed, unable to skip subtitle detection".
  - PROPAINTER: "Consumes a significant amount of VRAM, slower in speed, works better for videos with very intense movement".
  - Tuning knobs: `STTN_NEIGHBOR_STRIDE` and `STTN_REFERENCE_LENGTH` (default 10, larger is better but uses more memory), `STTN_MAX_LOAD_NUM` (30), `LAMA_SUPER_FAST`.

  [README_en](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)
- **Skip-detection trade-off:** `STTN_SKIP_DETECTION = True` "greatly increase[s] the removal speed" but "may cause missed subtitles or damage to frames without subtitles". [README_en](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)
- **ProPainter in VSR:** VSR ships `propainter_inpaint.py` and a `video/` ProPainter package in `backend/inpaint/`. No S-Lab license file is visible in that directory. [backend/inpaint tree](https://github.com/YaoFANGUK/video-subtitle-remover/tree/main/backend/inpaint)
- **VSR Pro (SysAdminDoc) detection:**
  - Engines: RapidOCR PP-OCRv6 (with PP-OCRv5 fallback) via OpenCV DNN, ONNX Runtime or OpenVINO, then PaddleOCR, then Surya (GPL, opt-in), then a threshold fallback.
  - "52 selectable OCR language codes".
  - Selected-language masks (remove only OCR boxes in the chosen script).
  - Karaoke per-syllable grouping.
  - Fade-aware mask hold.
  - pHash skipping that reuses masks on near-identical frames.
  - Optional SAM, MatAnyone 2 or CoTracker3 mask refinement.

  [README](https://github.com/SysAdminDoc/VideoSubtitleRemover)
- **VSR Pro backends:**

  | Mode | Engine | Role |
  |---|---|---|
  | STTN | "Temporal Background Exposure" (TBE): copies real background from frames where the subtitle is absent | Default, fastest |
  | LAMA | ONNX | Per-frame neural fill |
  | "ProPainter" | TBE + LaMa hybrid | Explicitly **not** the ICCV 2023 ProPainter weights, to stay MIT |
  | Auto | — | Scene-cut-aware routing |

  Opt-in research adapters: Wan2.1-VACE-1.3B, VideoPainter, FloED, MI-GAN.

  [README](https://github.com/SysAdminDoc/VideoSubtitleRemover)
- **videowipe:** samples frames (e.g. 50 in "balanced" mode), groups text detections into tracks typed subtitle, watermark, logo or timestamp, inpaints with STTN by default, and supports optional ProPainter or an external command. [README](https://github.com/KKenny0/videowipe)
- **erasedub:** RapidOCR detection; STTN by default; ProPainter opt-in; LaMa for CPU, "per-frame: prone to flicker, flattens repeating patterned backgrounds". [README](https://github.com/sting11k/erasedub)
- **CleanFrame:** three localization strategies:
  - `precise`: a vision-LLM localizes semi-transparent logos, floating watermarks and art fonts
  - `standard_*`: OCR-like standard detection
  - `fixed_bboxes`: manual boxes with time ranges

  Erasure targets include bottom subtitles, scrolling tickers and episode-info cards. [README](https://github.com/xuliang2024/video-watermark-remover)
- **CLEAR:** no external detector or mask at inference ("mask-free"); diffusion with 5 steps; a sliding window of 81 frames. [README](https://github.com/silent-commit/CLEAR)

### Inferences
- In every local tool the speed/quality knob is the same three-way choice:
  - STTN with a fixed region: fast, good on static or slow scenes
  - LaMa: per-frame, sharp but flickers
  - ProPainter: temporal flow propagation, best on motion, slow and memory-hungry
- None of the mature local tools uses a modern video-diffusion backend by default. Only VSR Pro (opt-in VACE 1.3B), the ComfyUI workflows and CLEAR do. The user's cloud Seedance / Wan VACE approach is a generation ahead of what these packaged tools ship.

### Gaps
- The license of the STTN weights (researchmm/STTN) used by VSR was not verified.
- Whether VSR's bundled ProPainter weights are the original S-Lab ones is very likely (the code is the upstream package), but there is no explicit statement in VSR's README.

## 3. Real-world quality: artifacts and failure cases

### Takeaway
User reports and the projects' own docs agree:
- Results are good on static or slowly moving backgrounds.
- Results degrade with motion behind the text (people walking through the subtitle band), fades, shadowed or outlined styled text, semi-transparent or moving overlays, and patterned backgrounds.
- Per-frame LaMa flickers.

An independent 2026 benchmark (MFVSR) finds mask-guided diffusion removers such as DiffuEraser beat ProPainter on restoring the subtitle region, while ProPainter best preserves everything outside it. A blind (mask-free) model, CLEAR, scores far worse on MFVSR than its own paper claims.

### Cited Findings
- **VSR issues:**
  - "带有BBI阴影效果的文字无法完全移除" (text with shadow effects cannot be fully removed) (#255)
  - "慢，而且对于动态水印没什么作用" (slow, and does little against dynamic watermarks) (#259)
  - "为什么我处理前后没区别？" (no difference before/after) (#243)
  - moving or dynamic watermark questions (#236, #247)
  - a Doubao watermark that scales and blurs is handled poorly (#232)

  [VSR issues](https://github.com/YaoFANGUK/video-subtitle-remover/issues)
- A Chinese tool round-up (2026, seen via search snippet) says VSR repairs static backgrounds well. It says dynamic scenes, where a person passes through the subtitle area, produce artifacts, and that fade-in/fade-out subtitles are detected inaccurately. [gitcode/CSDN round-up](https://gitcode.csdn.net/69b76e5b0a2f6a37c597c47a.html) (not fetchable; snippet only, moderate reliability)
- erasedub on LaMa: "per-frame: prone to flicker, flattens repeating patterned backgrounds". [erasedub README](https://github.com/sting11k/erasedub)
- VSR Pro on STTN/TBE: it works "because hard-coded subtitles are sparse in time, and the pixels behind them are revealed whenever the text changes or disappears". On its benchmark clip with captions in a fixed band, "only 3.6% of the masked pixels ever show up uncovered" in other frames. Where nothing is revealed, temporal copying cannot help and it falls back to LaMa. [VSR Pro README](https://github.com/SysAdminDoc/VideoSubtitleRemover)
- VSR Pro's feature list targets known artifacts: Gaussian alpha feathering "with no visible cut lines" (halos/seams), fade-aware masks (residual faint text), karaoke grouping (highlight leakage), a semi-transparent overlay solver, and residual/flicker review tools. [VSR Pro README](https://github.com/SysAdminDoc/VideoSubtitleRemover)
- RunningHub workflow note: targeting watermark and subtitles together in Wan MiniMax-Remover "may remove the entire frame", so process them in separate passes. [RunningHub](https://www.runninghub.ai/post/1949690862814023681) (snippet)
- **MFVSR benchmark** (Audit300, 300 videos, 16 languages; lower is better):

  | Method | Type | Subtitle-region LPIPS | Outside-region LPIPS | Coverage |
  |---|---|---|---|---|
  | EffectErase | mask-guided | 0.251 | 0.120 | only 43.1% |
  | DiffuEraser | mask-guided | 0.269 | 0.062 | — |
  | MiniMax-Remover | mask-guided | 0.321 | 0.086 | — |
  | ProPainter | mask-guided | 0.364 | 0.050 (best) | — |
  | OmnimatteZero | mask-guided | 0.369 | 0.131 | — |
  | CLEAR | blind | 0.621 | 0.221 | 85.4% joint coverage |

  STTN, LaMa and the VSR app itself were not in the snapshot. [MFVSR README](https://github.com/hxyiiii/MFVSR)
- CLEAR's own results on its Chinese test set: PSNR 26.80, SSIM 0.894, "+6.77 dB PSNR and −74.7% VFID over best baselines". These claims are contradicted in magnitude by the independent MFVSR blind-track result above. [CLEAR README](https://github.com/silent-commit/CLEAR); [MFVSR](https://github.com/hxyiiii/MFVSR)
- videowipe's maintainers state "Pixel-perfect reconstruction across arbitrary videos remains unverified" and "A good trial does not guarantee a good full video." [videowipe README](https://github.com/KKenny0/videowipe)

### Inferences
- For TV episodes, the hard cases are dialogue over faces and moving people, camera pans, styled or outlined subtitles with shadows, and two-line subtitles.
- STTN and TBE give near-perfect results when the background behind the subtitle is revealed elsewhere in time (static shots, subtitle gaps).
- Otherwise every local tool falls back to a 2D fill (LaMa) or flow propagation (ProPainter). These give the classic smear or blur patch plus frame-to-frame shimmer.
- Generative video inpainting (DiffuEraser, MiniMax-Remover, Wan VACE, Seedance) is better at hallucinating plausible texture. It can change content outside the mask, which is why ProPainter beats them on outside-region LPIPS.
- Compositing the generated pixels back only inside a feathered mask, as VSR Pro does, is the standard mitigation. The user's prototype should do this too if it doesn't already.

### Gaps
- No YouTube comparison videos or Reddit threads with first-hand VSR quality reports were found.
- No reported results specific to Hebrew or other right-to-left scripts were found. PaddleOCR and RapidOCR detection is largely script-agnostic, but this is unverified.
- Long-video behavior was not covered by any source, e.g. memory growth or drift over 45-minute episodes.

## 4. Speed, VRAM and CPU feasibility

### Takeaway
STTN on a GPU with a fixed region reaches about 25–30 fps at 720p on an A100, close to real time for 24–30 fps content. With OCR detection enabled, especially on CPU, throughput drops to a few fps, and OCR becomes the bottleneck. ProPainter is about 10–20× slower than STTN and needs 19–25 GB VRAM at 720p with default batch sizes. CPU-only works but runs at about 1–2 fps (720p).

### Cited Findings
- **xaiojie VSR fork benchmark** (NVIDIA A100-SXM4-80GB, torch 2.6 + cu124, PaddleOCR on CPU):

  | Clip | Mode | Time | Throughput |
  |---|---|---|---|
  | 1280×720, 60 s, 1,800 frames | STTN auto | 66 s | about 27 fps |
  | 1280×720, 60 s | LaMa | 581 s | about 450 s of it was CPU OCR |
  | 1280×720, 12 s | ProPainter | 151 s | about 19 min per 60 s extrapolated |
  | 852×480, 21 s | LaMa | 165 s | detection at 3.7 fps |

  "Main slowdown is usually subtitle detection (OCR), not the GPU." [xaiojie fork](https://github.com/xaiojie/video-subtitle-remover)
- **VSR ProPainter VRAM** (comment in config): 1280×720 with MaxLoadNum 80 needs 25 GB, and with 50 needs 19 GB. 720×480 with 80 needs 8 GB, and with 50 needs 7 GB. Default MaxLoadNum is 70. [config.py](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/backend/config.py)
- **VSR Pro measured benchmark** (synthetic 1280×720, 12 s, 24 fps, four changing captions, auto detection on):
  - CPU: 1.33–1.38 fps, 3.5 GB RAM
  - NVIDIA CUDA 13: 2.13–2.16 fps, about 400 MB extra VRAM
  - "The default cleanup is still CPU work in both builds."
  - Recommended VRAM: 6 GB or more (RTX 2060 or better).

  [VSR Pro README](https://github.com/SysAdminDoc/VideoSubtitleRemover)
- A CSDN blog claims a 3-minute 1080p clip with STTN and skip-detection takes about 45 s on an RTX 4090 and about 85 s on an RTX 3060. It is a "gitblog_" auto-generated SEO post with no methodology: **low reliability**. [CSDN (via search snippet)](https://blog.csdn.net/gitblog_00123/article/details/154161349)
- CLEAR (diffusion, Wan2.1 1.3B): 4.86 s/frame. A 22-minute episode at 24 fps (about 31,700 frames) would take about 43 GPU-hours at that rate. GPU not stated. [CLEAR README](https://github.com/silent-commit/CLEAR)
- **CPU feasibility:** VSR ships CPU and DirectML builds. erasedub says STTN and ProPainter need an NVIDIA GPU and offers LaMa on CPU or MPS, or Modal cloud GPUs. [VSR README_en](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md); [erasedub](https://github.com/sting11k/erasedub)
- **Cloud cost reference:** CleanFrame/Volcengine LAS costs ¥0.50–3.00 per minute of video. [CleanFrame README](https://github.com/xuliang2024/video-watermark-remover)

### Inferences
- **Rough cost for a 45-minute 1080p episode on one modern GPU:**

  | Mode | Approximate time | Basis |
  |---|---|---|
  | STTN, fixed region | about 30–60 min | extrapolated from the A100 720p figure, scaled up for 1080p |
  | ProPainter | many hours | — |
  | Diffusion at CLEAR-like speed | tens of GPU-hours | unless it runs only on frames that contain subtitles, which local tools do via detection |

- Restricting inpainting to frames and regions that actually contain subtitles, as the user's stable-mask detector presumably does, is the largest speed lever for both local and cloud backends.

### Gaps
- No credible, reproducible STTN or ProPainter benchmarks on consumer GPUs (3090, 4090) at 1080p were found.
- No VRAM figures for STTN at 1080p were found.

## 5. Maturity, licensing, batch/CLI support

### Takeaway
For a commercial production pipeline:
- VSR's code is Apache-2.0, but its ProPainter mode pulls in a non-commercial S-Lab license.
- VSR Pro (MIT) deliberately avoids the real ProPainter.
- videowipe is GPL-3.0 (copyleft, which matters if forked into a distributed product).
- erasedub is Apache-2.0 with ProPainter opt-in.

Batch processing and a headless CLI are weak in upstream VSR (open feature requests) but present in VSR Pro, videowipe, erasedub and the xaiojie fork.

### Cited Findings

| Project | Stars | License | Last push | Interface | Batch | Status |
|---|---|---|---|---|---|---|
| YaoFANGUK/video-subtitle-remover | 14,003 | Apache-2.0 (code) | Code 2026-04-11; README 2026-06-30 | GUI (PySide/Qt), basic CLI `backend/main.py`, Docker | Multi-image batch; video batch limited | Maintained slowly; 188 open issues |
| SysAdminDoc/VideoSubtitleRemover | 120 | MIT | 2026-11-30 | Windows GUI + CLI with presets | Yes (folder queue, checkpoint resume) | Very active, single maintainer |
| KKenny0/videowipe | 76 | GPL-3.0 | 2026-11-29 | CLI, web UI, Docker, Python SDK | Yes ("reuse one engine across many videos") | Active, v0.12.0 |
| sting11k/erasedub | 13 | Apache-2.0 | 2026-11-30 | CLI + web UI | Per-video CLI | Active, young |
| xuliang2024/video-watermark-remover | 617 | Apache-2.0 (UI only) | 2026-11-30 | Web workstation + API | Yes (10 concurrent jobs, season templates) | Active; **requires paid Volcengine cloud** |
| allenflux/ComfyUI-Video-Subtitle-Remover | 0 | Apache-2.0 | 2026-11-09 | ComfyUI nodes | Via ComfyUI | Brand new |
| Hejunlong27/VidPure | 1 | Apache-2.0 | 2026-10-17 | CLI, web UI, ComfyUI | 60 videos of 90 s or less per batch | New |
| silent-commit/CLEAR | 30 | Apache-2.0 (code; built on Wan2.1, Apache-2.0) | 2026-05-25 | Research scripts | No | Research |
| Rats20/EraseSubtitles | 35 | None stated | 2022-12-04 | Research | No | Abandoned |

Sources: GitHub search API; [VSR](https://github.com/YaoFANGUK/video-subtitle-remover); [VSR Pro](https://github.com/SysAdminDoc/VideoSubtitleRemover); [videowipe](https://github.com/KKenny0/videowipe); [erasedub](https://github.com/sting11k/erasedub); [CleanFrame](https://github.com/xuliang2024/video-watermark-remover); [ComfyUI node](https://github.com/allenflux/ComfyUI-Video-Subtitle-Remover); [VidPure](https://github.com/Hejunlong27/VidPure); [CLEAR](https://github.com/silent-commit/CLEAR); [EraseSubtitles](https://github.com/Rats20/EraseSubtitles)

- erasedub: "ProPainter (S-Lab License 1.0) must not be used commercially. It is opt-in only … never shipped with EraseDub". [erasedub README](https://github.com/sting11k/erasedub)
- VSR Pro: its ProPainter mode "is **not** the ICCV 2023 ProPainter model or weights (which carry a non-commercial NTU S-Lab license). This implementation uses only MIT-licensed code." Its opt-in VideoPainter adapter carries "research/non-commercial and CogVideoX license terms", and its MatAnyone 2 adapter carries the NTU S-Lab License 1.0. [VSR Pro README](https://github.com/SysAdminDoc/VideoSubtitleRemover)
- VSR issues request headless or server operation (#246) and generating CLI commands from GUI settings (#244). This indicates upstream automation is weak. [VSR issues](https://github.com/YaoFANGUK/video-subtitle-remover/issues)

### Inferences
- **Adopt vs. fork vs. build, for TV-episode batch work where quality matters most:**
  - Adopting VSR as-is is a poor fit: GUI-centric, slow maintenance, GPU-build problems, quality limited by STTN/LaMa, and ProPainter mode non-commercial.
  - The most reusable open-source pieces are the detection, track and review layers: VSR Pro's track plans, fade-aware masks and karaoke grouping, and videowipe's WipePlan. The STTN/TBE "copy real background from other frames" step is a cheap first pass before any generative fill.
- **Plausible hybrid**, which is the user's current design plus a local pre-pass:
  - OCR/stable-mask detection
  - temporal background exposure or STTN for frames where the background is recoverable
  - a cloud generative fill (Seedance / Wan VACE), or local DiffuEraser / MiniMax-Remover, only for residual hard segments
  - feathered compositing inside the mask only
- **License hygiene:** avoid ProPainter weights, MatAnyone and VideoPainter in a commercial product. LaMa (Apache-2.0) and Wan2.1 / VACE (Apache-2.0) are safer; verify each before use.
- **Compared with the user's cloud approach:** no open-source end-to-end tool currently matches a modern video-diffusion fill out of the box. The open-source advantages are cost (local GPU or ¥0.5–3 per minute cloud), speed for easy shots, and pixel fidelity outside the mask.

### Gaps
- The exact license of the STTN weights shipped by VSR, VSR Pro and videowipe was not verified.
- Whether VSR's official Windows CUDA packages bundle ProPainter weights by default was not verified.
- The commercial-use terms for the LTX-2.3 subtitle IC-LoRA (LTX-2 has its own community license) were not verified.
