# Subtitle detection and mask generation for burned-in subtitle removal (as of 2026-12-02)

Method note: desk research only. In this session WebFetch could not reach arxiv.org or huggingface.co (DNS blocked by the session's network allowlist). Claims about arXiv papers and Hugging Face model cards below therefore come from search-engine snippets and GitHub pages, not full-text reads; treat numbers attributed to them as "as reported in abstract/snippet". GitHub was reachable and fetched directly.

Context: the user's prototype (`subtitle_remover/detect/timing.py`, `boxes.py`) uses a classical text-pixel filter (bright text near dark outline, via dilation), a temporal stability window (pixels must persist over N samples, default 3, with back-dating), hysteresis on text-pixel ratio (separate on/off thresholds), sampling every `sample_stride` frames, and emits one static, generously dilated box mask per subtitle event (with extra padding on QA retry).

## Q1. Scene-text detectors (PaddleOCR, DBNet, CRAFT, EAST, Surya, docTR, EasyOCR, newer models): accuracy, speed, multilingual, license

### Takeaway
PaddleOCR's DB-family detectors are the de-facto standard in subtitle tools and the newest generation (PP-OCRv5 Jun 2025, PP-OCRv6 Jun 2026) has strong published accuracy/speed numbers; the mobile detector runs at ~6–11 ms/image on a T4. Multilingual claims are mostly about recognition, not detection; Hebrew support for detection is not explicitly documented anywhere I found, and Arabic is not in the PP-OCRv6 unified model. For removal (detection only, no recognition), a script-agnostic detector is fine, but license and Hebrew/RTL coverage must be checked empirically.

### Cited Findings
- PaddleOCR official text-detection table (Tesla T4 GPU, Xeon Gold 6271C, 8 threads; times exclude pre/post-processing; eval set 2,677 images of Chinese/Traditional Chinese/English/Japanese street, web, document, handwriting, blur, rotation): — [PaddleOCR text_detection docs](https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/module_usage/text_detection.en.md)
  - PP-OCRv5_server_det: Hmean 83.8%, GPU 89.55 / 70.19 ms (standard / high-perf), CPU 383 ms, 84.3 MB
  - PP-OCRv5_mobile_det: Hmean 79.0%, GPU 10.67 / 6.36 ms, CPU 57.8 / 28.2 ms, 4.7 MB
  - PP-OCRv4_server_det: Hmean 69.2%, GPU 127.8 / 98.9 ms, CPU 586 / 490 ms, 109 MB
  - PP-OCRv4_mobile_det: Hmean 63.8%, GPU 9.87 / 4.17 ms, CPU 56.6 / 20.8 ms, 4.7 MB
  - PP-OCRv6_medium/small/tiny_det: Hmean 86.2 / 84.1 / 80.6% (59.4 / 9.6 / 1.9 MB), but measured on an internal multi-scenario set, explicitly "not directly comparable" with v4/v5 numbers; no timings published in the table.
- PP-OCRv6 shipped with PaddleOCR 3.7.0 on 2026-06-11; tiers tiny (1.5M params) / small (7.7M) / medium (34.5M); medium reported +4.6 pts detection Hmean over PP-OCRv5_server (in-house benchmark); single unified recognition model for 50 languages (Chinese, English, Japanese, 46 Latin-script). — [PaddleOCR PP-OCRv6 docs](https://www.paddleocr.ai/v3.7.0/en/version3.x/algorithm/PP-OCRv6/PP-OCRv6.html); [HF model card PP-OCRv6_medium_det](https://huggingface.co/PaddlePaddle/PP-OCRv6_medium_det)
- A HF community discussion notes Arabic is not in the PP-OCRv6 unified model and still relies on the PP-OCRv5 Arabic group (user statement, not official). — [HF discussion](https://huggingface.co/PaddlePaddle/PP-OCRv6_medium_rec/discussions/2)
- PP-OCRv5 detection improves on v4 via architecture, distillation and data augmentation (incl. "text line-based multilingual strategies"), keeps PFHead and DSR; the unified recognition model covers Simplified/Traditional Chinese, Pinyin, English, Japanese; mobile variant ~5M params. — [PaddleOCR 3.0 Technical Report, arXiv 2507.05595](https://arxiv.org/abs/2507.05595); [HF blog](https://huggingface.co/blog/baidu/ppocrv5). InfoQ notes community questions about its multilingual scope — [InfoQ](https://www.infoq.com/news/2025/09/baidu-pp-ocrv5)
- No source found that reports detection accuracy per script (Hebrew, Arabic) for PP-OCR detectors. — [search result summary of above sources]
- Surya: line-level text detection "works with any language"; 90+ OCR languages; vendor-reported ~5 pages/s on RTX 5090 for its 650M model. License: code under GPL-3.0 per third-party comparisons; official README says model weights are under a modified AI Pubs Open Rail-M license (free for research, personal use, startups under $5M funding/revenue), commercial use otherwise requires a paid license. Sources conflict in detail — verify current LICENSE. — [Surya README (datalab-to)](https://raw.githubusercontent.com/datalab-to/surya/HEAD/README.md); [LlamaIndex OCR comparison](https://www.llamaindex.ai/blog/best-ocr-libraries-for-developers); [Roboflow](https://playground.roboflow.com/models/mindee/surya)
- docTR: two-stage pipeline with DBNet and LinkNet detectors, TF or PyTorch backends, Apache-2.0; EasyOCR: 80+ languages, Apache-2.0, "fastest route to a prototype"; Surya speed listed as a weak point. — [LlamaIndex](https://www.llamaindex.ai/blog/best-ocr-libraries-for-developers); [Roboflow docTR vs Surya](https://playground.roboflow.com/models/compare/doctr-vs-surya)
- video-subtitle-remover (YaoFANGUK, Apache-2.0) names PP-OCRv4-Server as its model and states its detection accuracy on Apple Silicon "seems suboptimal". — [VSR README_en](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)
- Florence-2 (230M base / 770M large) does OCR-with-region and grounding; a WACV 2026 workshop paper shows a fine-tuned Florence-2 text-grounding model localizing stylized text where OCR+LLM baselines failed, with multilingual fine-tuning incl. Japanese, Chinese, Korean, Arabic, Indic scripts (qualitative only). — [WACVW 2026 supplemental](https://openaccess.thecvf.com/content/WACV2026W/WVAQ/supplemental/Samarth_Reason_Then_Ground_WACVW_2026_supplemental.pdf)
- Qwen3-VL technical report: >70% accuracy on 32 of 39 supported languages on its own multilingual OCR test set; GutenOCR (fine-tuned from Qwen2.5-VL) gives line/paragraph boxes and "where is x?" grounding, document-focused. — [Qwen3-VL Tech Report, arXiv 2511.21631](https://arxiv.org/pdf/2511.21631); [GutenOCR, arXiv 2601.14490](https://arxiv.org/html/2601.14490v2)

### Inferences
- For mask generation only detection matters, not recognition; DB-style segmentation detectors output a probability map that is effectively a coarse text-region mask, and DB detectors are generally script-agnostic in practice. Hebrew is not in any PaddleOCR language list I found, so Hebrew detection quality must be validated on the user's own clips (detectors often still fire on unseen scripts because subtitles are high-contrast horizontal lines, but this is unverified).
- Per published T4 numbers, PP-OCRv5_mobile_det at ~6–11 ms/frame implies roughly 90–150 detector frames/s on a T4 excluding pre/post-processing; the server model ~11–14 frames/s. Applied only to a subtitle band (e.g. bottom 25% of a 1080p frame) and on a sampled subset of frames, detection cost is minor compared to video inpainting.
- VLMs (Qwen3-VL, Florence-2) are far too slow to run per frame at video rate and their box precision is not benchmarked on subtitles; they are better suited as an occasional verifier/classifier (e.g., "is this burned-in subtitle vs. scene text/logo?") or for one-off region localization, not mask production.
- Licensing: PaddleOCR/docTR/EasyOCR are Apache-2.0-class; Surya weights carry a revenue-gated license — relevant if the tool is commercial.

### Gaps
- Could not find current benchmark numbers for DBNet++, CRAFT, EAST, FAST, TextSnake, or MMOCR models in this session (MMOCR appears effectively unmaintained but I did not confirm); no 2026 head-to-head of detectors on subtitle data.
- PaddleOCR repository license not confirmed on the fetched page (widely known to be Apache-2.0, but not verified here).
- No per-script detection accuracy for Hebrew/Arabic found for any detector.
- 1080p end-to-end throughput (including resize/post-processing) not found; T4 numbers are for the model's default input size.

## Q2. Video-specific approaches: video text spotting/tracking, SAM 2/SAM 3 propagation, VLM grounding, and mask-free removal

### Takeaway
Academic video text spotting (TransDETR → GoMatching/GoMatching++) targets scene text tracking and recognition, not subtitle masks, and is overkill for subtitles. SAM 3 (Nov 2025) / SAM 3.1 (Mar 2026) add text-prompted concept segmentation and tracking, but are designed for noun-phrase objects and are not shown to work on thin text strokes. The bigger 2026 shift is on the removal side: several papers argue for mask-free or "hint-not-hole" subtitle removal, which reduces the dependence on pixel-perfect masks.

### Cited Findings
- GoMatching (NeurIPS 2024) turns an off-the-shelf image text spotter into a video spotter by training a tracking head; SOTA on ICDAR15-video, DSText, BOVText, ArTVideo. GoMatching++ (arXiv May 2025) beats TransDETR by +13.55% MOTA (tracking) and +11.08% MOTA (spotting); on DSText it slightly trails ensemble-based leaderboard methods. Authors identify recognition as TransDETR's bottleneck. — [GoMatching++, arXiv 2505.22228](https://arxiv.org/html/2505.22228v2); [GoMatching NeurIPS 2024](https://papers.neurips.cc/paper_files/paper/2024/file/2d66a70c770de7835678f1c1e65fe5e1-Paper-Conference.pdf)
- SAM 3 (Meta, Nov 2025; ICLR 2026): promptable concept segmentation from short noun phrases and/or exemplars, detects and tracks all instances; claims 2x over existing systems on SA-Co (image and video); video latency scales with number of objects, near real-time for ~5 concurrent objects; does not support complex text queries or referring expressions; benefits from fine-tuning for niche domains. SAM 3.1 (Mar 2026) adds object multiplexing (up to 16 objects per forward pass). — [SAM 3 paper arXiv 2511.16719](https://arxiv.org/abs/2511.16719v1); [Meta SAM 3 blog](https://ai.meta.com/blog/segment-anything-model-3); [ICLR 2026 poster](https://iclr.cc/virtual/2026/poster/10007181)
- MFVSR benchmark (arXiv 2610.18461, Oct 2026; Huang, He, Tang, Yin, Wang, Hu): 3,000 paired videos (Real-HQ, Real-LQ, AI-generated equally) + 953 in-the-wild; 16 languages; 24 subtitle configurations across layout, temporal behavior, visual style, mono/bilingual; each video has clean target, glyph masks, and frame-level bboxes. Mask-guided methods were fed masks derived from the bbox annotations (glyph masks used only for evaluation). Audit300 results (Subtitle-region LPIPS / outside-region LPIPS / coverage): CLEAR (blind) 0.621 / 0.221 / 85.4%; ProPainter 0.364 / 0.050 / 100%; DiffuEraser 0.269 / 0.062 / 99.9%; MiniMax-Remover 0.321 / 0.086 / 99.4%; OmnimatteZero 0.369 / 0.131 / 98.5%; EffectErase 0.251 / 0.120 / 43.1%. Code license "pending". — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR); [arXiv abstract](https://arxiv.org/abs/2610.18461); [HF dataset siiian/MFVSR](https://huggingface.co/datasets/siiian/MFVSR)
- "Hint, Not Hole: Localization-Robust Video Overlay Removal" (arXiv 2611.13711, Nov 2026): argues hole-filling erasers preserve the input outside the mask by design, so mask misses leave residue; proposes treating the localizer's output as a hint, letting the model edit outside it and copy background inside it; suggests a coarse box per text block may suffice. (Snippet-level only.) — [arXiv 2611.13711](https://arxiv.org/pdf/2611.13711)
- DeOverlay (arXiv 2610.26081): DVTE-Bench, 1,631 paired videos over eight text-overlay categories, source-anchored flow method. — [arXiv 2610.26081](https://arxiv.org/pdf/2610.26081)
- SEDiT (arXiv 2605.14894, 2026): mask-free one-step diffusion transformer for video subtitle erasure, conditions on clean first-frame latent, long videos in chunks with one-frame overlap. — [SEDiT project page](https://zheng222.github.io/SEDiT_project/); [arXiv 2605.14894](https://arxiv.org/html/2605.14894v1)
- CLEAR (arXiv 2603.21901, 2026): mask-free subtitle removal from subtitled video only; notes semi-transparent fonts, gradients, anti-aliasing complicate temporally consistent inpainting. — [arXiv 2603.21901](https://arxiv.org/pdf/2603.21901)
- Florence-2 / Qwen3-VL grounding: no subtitle-specific box-accuracy benchmark found (see Q1). — [WACVW 2026 supplemental](https://openaccess.thecvf.com/content/WACV2026W/WVAQ/supplemental/Samarth_Reason_Then_Ground_WACVW_2026_supplemental.pdf)

### Inferences
- In MFVSR, the best mask-guided methods were driven by bbox-derived masks, not glyph masks, and the blind (mask-free) CLEAR was clearly worse on both subtitle and outside regions. This suggests that as of late 2026, a good box-level mask + a strong mask-guided video inpainter (DiffuEraser/ProPainter) still beats mask-free removal on that benchmark — supporting the user's "box mask per event" design rather than requiring stroke-level masks.
- Subtitles are static in position for the duration of an event, so general video trackers (SAM 2/3, GoMatching) add little for the common case; their value is limited to moving/animated text (scrolling credits, kinetic typography). The user's "one static mask per event" assumption matches the dominant case.
- SAM 3 could plausibly be prompted with "text"/"subtitle" or seeded with a detector box and used to propagate; given it targets objects and noun phrases, thin anti-aliased glyphs are a likely weak spot (unverified — no source tests it on subtitles).
- "Hint, not hole" style models, if they mature, would reduce the penalty of under-dilated masks; worth tracking but code/weights availability is unconfirmed.

### Gaps
- MFVSR's full results by subtitle configuration (e.g. fades, karaoke, boxed), and any reported detection/localization baseline, could not be read (arXiv blocked; README has no detection results).
- No source tested SAM 2 or SAM 3 on subtitle glyph segmentation or propagation.
- Code/weights availability and licenses for SEDiT, CLEAR, Hint-Not-Hole, DeOverlay not verified.

## Q3. Pixel-level text (stroke) segmentation vs. bounding boxes; mask tightness/dilation effects

### Takeaway
Stroke-level segmentation is mature (Hi-SAM ~85–89% fgIoU on standard sets) but evidence from the 2026 subtitle-removal benchmark and tools suggests box/dilated masks are what mask-guided video inpainters actually get fed; dilation is a trade-off between residue (outline, shadow, anti-aliasing halos) and damage to surrounding content.

### Cited Findings
- Hi-SAM (IEEE TPAMI, accepted 2024-11-08; Ye et al., incl. Bo Du, Dacheng Tao): SAM fine-tuned (parameter-efficient) into a text stroke segmentation model (SAM-TS); hierarchical decoder gives word, line, paragraph masks from stroke points. Reported 84.86% fgIoU on Total-Text and 88.96% on TextSeg for stroke segmentation; repo lists 79.27 fgIoU on HierText for SAM-TS (paper vs repo numbers differ). Weights and demos public. — [Hi-SAM GitHub](https://github.com/ymy-k/Hi-SAM); [arXiv 2401.17904](https://arxiv.org/html/2401.17904v2)
- MFVSR provides glyph masks but feeds mask-guided methods bbox-derived masks; glyph masks are reserved for evaluation. — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR)
- MSU Subtitle Remover manual: lower dilation leaves some subtitle pixels behind; higher dilation erases neighbouring non-subtitle pixels; a stricter detection threshold marks fewer pixels. — [MSU userguide](https://compression.ru/video/subtitles_removal/userguide_en.html)
- Video Subtitle Remover Pro (third-party fork of VSR) exposes `--mask-dilate` (default 8 px), mask feather (default 4 px, soft alpha blending at boundary), a "Review mask" step, and `--frame-skip` to reuse a mask across frames. — [VideoSubtitleRemover Pro page](https://sysadmindoc.github.io/projects/VideoSubtitleRemover/)
- CLEAR notes semi-transparent fonts, gradient effects and anti-aliasing complicate removal. — [arXiv 2603.21901](https://arxiv.org/pdf/2603.21901)
- Hint-Not-Hole argues hole-filling erasers cannot fix pixels outside the mask, so any under-coverage becomes residue. — [arXiv 2611.13711](https://arxiv.org/pdf/2611.13711)

### Inferences
- For subtitles, the stroke mask alone is too tight: outlines, drop-shadows, and anti-aliased halos lie outside the glyph fill. A practical recipe is stroke/text-pixel mask → dilate by roughly the outline+shadow width → optionally union into a per-line box. The user's classical filter (bright text adjacent to dark outline) already captures fill+outline; ML stroke segmentation (Hi-SAM) would mostly help on low-contrast or unusual-color subtitles, at considerable compute cost (SAM ViT backbone per frame).
- Tighter masks preserve more background (helps flow-based inpainters like ProPainter, which propagate real pixels from other frames) but risk residue; since mask-guided inpainters cannot repair outside the mask, erring toward over-dilation is safer for residue, and a feathered composite back onto the original reduces visible seams.

### Gaps
- No quantitative study found measuring removal quality as a function of mask dilation for video inpainters.
- TexRNet and other dedicated text segmentation models not researched in this session (no current data found).

## Q4. Temporal stability and timing: how tools derive in/out timing; fades, karaoke, overlapping lines, styled/boxed subtitles, moving/bright backgrounds

### Takeaway
Established extractors (VideoSubFinder, video-subtitle-extractor, RapidVideOCR) use a user-defined subtitle band plus change detection between frames to produce key frames with timecodes, then OCR/dedup. Their internals are poorly documented; known failure modes include consecutive lines of similar size/position being merged and dependence on high-quality white bordered text. The user's hysteresis + stability approach is in the same family.

### Cited Findings
- VideoSubFinder detects frames with burned-in text and records positions/timings, outputs cleaned text images with timecodes that are OCR'd in a second stage. Known limitation: when a line is followed by a line of similar position and size, the second line is not recognized; best results with white subtitles with border and good picture quality; manual correction usually needed. — [VideoHelp](https://www.videohelp.com/software/VideoSubFinder); [VideoHelp reviews](https://www.videohelp.com/software/VideoSubFinder/reviews); [Softpedia](https://www.softpedia.com/get/Multimedia/Video/Other-VIDEO-Tools/VideoSubFinder.shtml)
- RapidVideOCR uses VideoSubFinder as key-frame extractor: video → subtitle key frames → OCR → SRT/TXT. — [RapidVideOCR](https://github.com/SWHL/RapidVideOCR)
- video-subtitle-extractor (YaoFANGUK, Apache-2.0): uses VideoSubFinder for detection in Fast/Auto modes and its own frame-by-frame GPU detection in Precise mode ("very slow"); user sets subtitle area in the GUI (batch requires same resolution and area); removes duplicate lines; 87 recognition languages incl. Arabic; Fast uses mini OCR model, Auto uses large model on GPU. — [video-subtitle-extractor](https://github.com/YaoFANGUK/video-subtitle-extractor)
- video-subtitle-remover: `--subtitle-area-coords YMIN YMAX XMIN XMAX` (repeatable); with no area, removes text across the whole frame; `STTN_SKIP_DETECTION=True` greatly speeds up but "may cause missed subtitles or damage to frames without subtitles". — [VSR README_en](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)
- MFVSR's 24 configurations explicitly vary "temporal behavior" and "visual style" and include e.g. a shadowed bilingual case; the README does not enumerate fades/karaoke/boxed variants. — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR)

### Inferences
- Where ML would improve on the user's classical approach:
  1. Line-change detection within an event: the user's hysteresis on pixel count will not split two consecutive lines of similar size (same failure as VideoSubFinder). Comparing the per-sample text mask (IoU/XOR between consecutive samples) or a detector's box set would catch line swaps.
  2. Non-white/low-contrast/boxed subtitles: a DB-style detector is color-agnostic and handles boxed (opaque background) subtitles, coloured text, and text without outline, which a brightness+dark-outline filter can miss.
  3. Bright/moving backgrounds: detectors use learned shape cues, reducing false positives from bright textured background that passes the stability test briefly; the user's stability window already suppresses moving content.
  4. Scene text/logos: static logos and signage pass a temporal-stability test; a restriction to the subtitle band, or a VLM/classifier check, is needed either way.
- Where the classical approach is likely as good or better: static white-with-outline subtitles in a fixed band — it is fast, precise at pixel level (captures fill+outline), and timing via hysteresis is reliable.
- Fades: hysteresis on/off thresholds will clip fade-in/out frames where text is partly transparent; padding event start/end by a few frames (or extending until pixel count returns to baseline) is a common remedy (unverified heuristic, no source found).
- Karaoke (color change while static): a brightness filter may flicker as fill color changes; since position is static, the union mask over the event is robust — the user's per-event union design already handles this.
- A hybrid is the most plausible upgrade: keep classical timing + union mask, and add a cheap DB detector (PP-OCRv5/v6 mobile) on sampled frames within the band to (a) confirm text presence, (b) split events on box-set change, (c) catch non-white/boxed styles, (d) provide box masks to union with the classical pixel mask.

### Gaps
- VideoSubFinder's actual algorithm (thresholds, frame differencing) is not documented in any source reached; would require reading source on SourceForge.
- No source found that specifically documents handling of fades, karaoke, or overlapping/stacked lines in these tools.

## Q5. Speed considerations: frame sampling, GPU vs CPU throughput at 1080p

### Takeaway
Detector cost is small relative to video inpainting: on a T4, PP-OCRv5 mobile det is ~6–11 ms/image and server det ~70–90 ms; CPU (8 threads) ~28–58 ms (mobile) and ~383 ms (server). Restricting to the subtitle band and sampling a few frames per second makes detection cheap even on CPU.

### Cited Findings
- T4 / Xeon timings for PP-OCRv4/v5 det models as listed in Q1 (model-only, default input size, excl. pre/post-processing). — [PaddleOCR text_detection docs](https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/module_usage/text_detection.en.md)
- VSE "Precise" mode runs detection on every frame on GPU and is labelled very slow; fast modes use VideoSubFinder key frames. — [video-subtitle-extractor](https://github.com/YaoFANGUK/video-subtitle-extractor)
- VSR Pro's `--frame-skip` reuses a mask across frames for speed. — [VideoSubtitleRemover Pro](https://sysadmindoc.github.io/projects/VideoSubtitleRemover/)
- SAM 3 video latency scales with object count; near real-time for ~5 objects. — [Meta SAM 3 blog](https://ai.meta.com/blog/segment-anything-model-3)
- Surya: ~5 pages/s on RTX 5090 (vendor figure, full OCR). — [Surya README](https://raw.githubusercontent.com/datalab-to/surya/HEAD/README.md)

### Inferences
- Sampling at ~4–6 samples/s (stride 4–6 at 24–30 fps) for detection, then refining event boundaries frame-by-frame only near transitions, gives frame-accurate timing at a fraction of per-frame cost; this is a common pattern (no specific source found).
- At 1080p, cropping the bottom band (e.g., 1920×270) and resizing to the detector's native size keeps per-sample cost near the published numbers.

### Gaps
- No published 1080p end-to-end throughput for any detector, and no consumer-GPU (RTX 30/40/50) numbers for PP-OCR det found.

## Q6. Scene-text-removal (STR) image models: usable for video?

### Takeaway
Image STR models (EraseNet, CTRNet, ViTEraser) have public code but no video/temporal component; frame-by-frame use would flicker. The 2026 research frontier for subtitles is video-native (SEDiT, CLEAR, DeOverlay, Hint-Not-Hole), and benchmarked mask-guided video inpainters (DiffuEraser, ProPainter) outperform blind removal on MFVSR.

### Cited Findings
- ViTEraser (AAAI 2024) code: github.com/shannanyinxiang/ViTEraser; CTRNet code: github.com/lcy0604/CTRNet; EraseNet: github.com/lcy0604/EraseNet (official repo license not shown; a Gitee mirror lists MIT, unverified). No source found applying them to video. — [ViTEraser AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/28245); [ViTEraser arXiv 2306.12106](https://arxiv.org/abs/2306.12106v2); [CTRNet arXiv 2207.10273](https://ar5iv.labs.arxiv.org/html/2207.10273); [EraseNet Gitee mirror](https://gitee.com/jasonlaucn/EraseNet)
- MFVSR Audit300: DiffuEraser best-balanced mask-guided method; ProPainter best preservation (outside LPIPS 0.050); blind CLEAR worst. — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR)
- SEDiT handles temporal consistency via first-frame clean latent and chunk overlap. — [SEDiT project](https://zheng222.github.io/SEDiT_project/)

### Inferences
- Image STR models can still serve as a source of an implicit text mask (they predict text regions) or for single-keyframe cleanup feeding a propagation-based video inpainter, but they are not a substitute for video inpainting.

### Gaps
- Licenses for ViTEraser/CTRNet official repos not confirmed; no evaluation of image STR on video subtitles found.
