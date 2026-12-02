# Video Inpainting / Object-Removal Models as the "Eraser" Backend for Burned-in Subtitle Removal (state as of 2026-12-02)

Research method note: desk research only, run on 2026-12-02. arxiv.org, huggingface.co, fal.ai and studio.aifilms.ai could **not** be fetched from this session (DNS blocked). For those sources the notes rely on search-engine snippets and summaries of the pages, not the full text. GitHub pages were fetched directly. Figures marked "(snippet)" come from search excerpts of the cited page and should be checked against the PDF before anyone quotes them externally. The prototype baseline is **Wan2.1 VACE 14B via fal.ai (mask-based)** plus **Seedance 2.0 reference-to-video**.

---

## 1. Flow/transformer-based (non-diffusion) video inpainters and per-frame image models (LaMa, MAT): quality, speed, and why per-frame inpainting flickers

### Takeaway
ProPainter (ICCV 2023, older model) is still the strongest non-generative baseline, and in the 2026 subtitle-specific benchmark (MFVSR) it has the **best preservation outside the mask and the best temporal consistency**. Its weaknesses are that it reconstructs the subtitle region less sharply than diffusion models and its license is non-commercial. STTN, FuseFormer, E2FGVI and FGT (2020–2022) are superseded. Per-frame image inpainters such as LaMa give good still frames but flicker because they have no temporal context.

### Cited Findings
- **ProPainter (older, ICCV 2023).** It reports a PSNR gain of 1.46 dB over prior methods "while maintaining appealing efficiency". The paper says FuseFormer and FGT cannot run 480p video on a 32 GB GPU because of memory, and that E2FGVI's downsampled flow field "limit[s] the precision of spatial warping" — [ProPainter paper (snippet)](https://arxiv.org/pdf/2309.03897); [ProPainter supplemental](https://openaccess.thecvf.com/content/ICCV2023/supplemental/Zhou_ProPainter_Improving_Propagation_ICCV_2023_supplemental.pdf)
- **480p DAVIS (ProPainter supplemental, Table 1, V100 32 GB).** STTN scored ≈30.72 PSNR, 0.9534 SSIM and 0.055 VFID at 0.262 s/frame. E2FGVI scored ≈32.98 PSNR, 0.9693 SSIM and 0.041 VFID at 0.332 s/frame. The ProPainter row did not appear in the snippet. Only STTN and E2FGVI were run at 480p because "other methods require memory demands exceeding 32G (TSAM, FuseFormer, FGT)" — [ProPainter supplemental (snippet)](https://openaccess.thecvf.com/content/ICCV2023/supplemental/Zhou_ProPainter_Improving_Propagation_ICCV_2023_supplemental.pdf)
- **E2FGVI (older, CVPR 2022) self-reported.** FuseFormer: 36.6M params, PSNR/SSIM 31.74/0.9662. E2FGVI: 41.8M params, 32.35/0.9688 — [E2FGVI CVPR 2022](https://openaccess.thecvf.com/content/CVPR2022/papers/Li_Towards_an_End-to-End_Framework_for_Flow-Guided_Video_Inpainting_CVPR_2022_paper.pdf)
- **ProPainter VRAM by resolution (README, fp32/fp16 GB).** 1280×720: 28/19 at 50-frame sub-video and OOM/25 at 80 frames. 720×480: 11/7 at 50 and 13/8 at 80. 640×480: 10/6 and 12/7. 320×240: 3/2 and 4/3. `--subvideo_length` (default 80) "decouples GPU memory costs and video length". Other memory knobs: `--neighbor_length`, `--ref_stride`, `--resize_ratio`, `--fp16` — [ProPainter GitHub](https://github.com/sczhou/ProPainter)
- **ProPainter is still maintained.** The latest update (2026-10-27) adds SAM 2.1 interactive segmentation to its HF demo — [ProPainter GitHub](https://github.com/sczhou/ProPainter)
- **ProPainter license.** NTU S-Lab License 1.0, non-commercial only. Commercial use requires the author's permission — [ProPainter GitHub](https://github.com/sczhou/ProPainter)
- **Open-source subtitle remover (YaoFANGUK/video-subtitle-remover) modes.** STTN is "good for live-action videos and fast", and can skip subtitle detection. LaMa is "best for images and effective for animated videos", moderate speed, and cannot skip detection. ProPainter "consumes a significant amount of VRAM, slower… works better for videos with very intense movement" — [video-subtitle-remover README](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)
- **Why per-frame inpainting flickers.** Many tools "look fine frame-by-frame, but start to flicker once played back — mostly due to per-frame processing". Each frame's hole is hallucinated independently, so textures and colours change from frame to frame. This is a secondary blog source — [DEV Community](https://dev.to/ryan-w-ai_99a0c6efbd56/why-video-inpainting-looks-fine-until-you-hit-play-e5c)
- **ProPainter in MFVSR (2026 subtitle benchmark, Audit300).** Subtitle-region LPIPS 0.364 (worse than DiffuEraser at 0.269 and MiniMax at 0.321). Outside-mask LPIPS **0.050, best of all methods**. 100% coverage, meaning it produced output on every video. The paper credits ProPainter with the best "Outside preservation and temporal consistency" — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR); [MFVSR paper (snippet)](https://arxiv.org/html/2610.18461)
- **MiniMax-Remover paper on temporal consistency.** It claims "superior temporal consistency, clearly ahead of VACE and even ahead of ProPainter". ProPainter is the temporal-consistency reference that diffusion papers measure themselves against — [MiniMax-Remover paper (snippet)](https://arxiv.org/pdf/2505.24873)

### Inferences
- Subtitle bands are thin, mostly static masks over moving backgrounds, so most of the hidden pixels are visible in other frames. Flow-propagation methods (ProPainter, E2FGVI) suit this case: they copy real pixels rather than hallucinate them. This explains ProPainter's strong outside-mask and temporal scores in MFVSR.
- ProPainter's weak case is a static shot with a static subtitle. No frame ever shows the background, so its transformer has to hallucinate, which gives blur. Diffusion models (DiffuEraser, MiniMax) do better there, which matches their better subtitle-LPIPS.
- LaMa or MAT per frame is only acceptable for still or near-static shots or animation. Even then it needs temporal smoothing. It is not a recommended primary backend for TV episodes.
- STTN, FuseFormer, FGT and E2FGVI are mainly of historical interest in late 2026. STTN survives only as a "fast mode" in open-source tools.

### Gaps
- The full ProPainter main-paper Table 1 (PSNR/SSIM/VFID/E_warp on YouTube-VOS and DAVIS at 432×240) could not be retrieved because arXiv was blocked.
- No source found for the LaMa, MAT, STTN, FuseFormer or E2FGVI licenses (a search for E2FGVI CC BY-NC returned only generic CC pages). Check each repo's LICENSE directly. From background knowledge, LaMa is Apache-2.0 and E2FGVI is CC BY-NC 4.0, but neither was verified here.
- No measured ProPainter speed per frame at 720p/1080p was found in the README.

---

## 2. Diffusion and generative video models for masked inpainting and object removal (2024–2026)

### Takeaway
The 2025 generation of open models (DiffuEraser, MiniMax-Remover, ROSE, VACE, VideoPainter, FloED, EraserDiT, OmnimatteZero) has been joined in 2026 by many new removal papers: VOID (Netflix), EffectErase, BridgeRemoval, D2DF, TripleFlow, H3Remover and others. There are also **subtitle- or overlay-specific** models: CLEAR, SEDiT, DeOverlay and Hint-Not-Hole. Of the newer models, **MiniMax-Remover** is the fastest and lightest mask-based diffusion remover. **DiffuEraser** is the best at reconstructing the glyph region in the subtitle benchmark. VACE 14B is a general editing model, heavy and slow, and is reported to be less temporally consistent than dedicated removers.

### Cited Findings
**2025 diffusion removers (mature, weights released)**
- **DiffuEraser (Alibaba, Jan 2025, tech report arXiv 2501.10018).** Built on SD1.5 with a BrushNet-style branch and AnimateDiff-style temporal attention. It **uses ProPainter as a prior model**, which needs ProPainter.pth, RAFT and flow-completion weights. Apache-2.0 code, but "Users must comply with Propainter's license", and ProPainter can be swapped for another prior. Measured on an L20 for 250 frames (~10 s): 1280×720 → 33 GB, 314 s; 960×540 → 20 GB, 175 s; 640×360 → 12 GB, 92 s. Limitations: mask and video must share the frame rate, and only mp4 input is accepted — [DiffuEraser GitHub](https://github.com/lixiaowen-xw/DiffuEraser)
- **MiniMax-Remover (NeurIPS 2025, arXiv 2505.24873).** A simplified DiT built on the Wan VAE and transformer. Removal takes **6 sampling steps with no CFG**. The minimal example runs 832×480 with 81 frames in fp16 — [MiniMax-Remover GitHub](https://github.com/zibojia/MiniMax-Remover); [NeurIPS 2025 poster](https://neurips.cc/virtual/2025/poster/119273)
  - Self-reported DAVIS (90 videos): SSIM 0.9847, PSNR 36.66, beating prior baselines. Its efficiency table (33 frames, 360p, A800) compares ProPainter, VideoComposer, COCOCO, FloED, DiffuEraser, VideoPainter and VACE. The arXiv v1 and published versions list different step counts for baselines; for example, DiffuEraser has 70 steps in v1 and 3 in the published version — [MiniMax-Remover paper (snippet)](https://arxiv.org/pdf/2505.24873)
  - Third-party measurement (DeOverlay paper): ≈0.38 s/frame and ≈10.8 GiB peak, against DiffuEraser at ≈1.17 s/frame and ≈24 GiB — [DeOverlay (snippet)](https://arxiv.org/pdf/2610.26081)
  - **License unclear.** The GitHub repo shows no LICENSE file. A third-party repackage says the weights carry non-commercial terms, and a comparison guide calls them "Open Weights / Research". A ComfyUI wrapper exists under GPL-3 (wrapper code only) — [MiniMax-Remover GitHub](https://github.com/zibojia/MiniMax-Remover); [ComfyUI-MiniMax-Remover](https://comfy.icu/extension/1038lab__ComfyUI-MiniMax-Remover)
- **ROSE (Kunbyte-AI, NeurIPS 2025, arXiv 2508.18633).** Fine-tuned from **Wan2.1-Fun-1.3B-InP**, training only the transformer. Default 480×720, with frame counts of 16n+1. It is aimed at removing side effects (shadow, reflection, light source, translucency, mirror). Repo license is Apache-2.0. No speed or VRAM figures are published — [ROSE GitHub](https://github.com/Kunbyte-AI/ROSE)
- **VideoPainter (arXiv 2503.05639).** Dual-branch design with a lightweight context encoder on a pre-trained DiT, aimed at "any-length" inpainting and editing — [VideoPainter](https://arxiv.org/html/2503.05639v2)
- **FloED (arXiv 2412.00857).** Optical-flow-guided efficient diffusion, with a flow branch that restores corrupted flow — [FloED](https://ar5iv.labs.arxiv.org/html/2412.00857)
- **EraserDiT (arXiv 2506.12853, Jun 2025).** DiT-based video inpainting for object removal, titled "Fast Video Inpainting" — [EraserDiT](https://arxiv.org/html/2506.12853v2)
- **OmnimatteZero (arXiv 2503.18033).** Training-free omnimatte built on pre-trained video diffusion models — [OmnimatteZero](https://arxiv.org/pdf/2503.18033)

**VACE family (the prototype's current backend)**
- **Wan2.1-VACE-14B.** Apache-2.0, and ComfyUI docs say it is usable commercially. The HF card says it supports 480P and 720P. The fal endpoint defaults to 81 frames (range 17–241). Community timing is ~40 min on an RTX 4090 for 720×1280 with 81 frames. VRAM estimates range from 24 GB (offload or quantized) to ≥48 GB "for stable operation" to 80 GB (multi-GPU), and the fp16 14B checkpoint is ~32 GB — [ComfyUI VACE docs](https://docs.comfy.org/tutorials/video/wan/vace); [Wan2.1-VACE-14B HF card](https://huggingface.co/Wan-AI/Wan2.1-VACE-14B); [Runpod blog](https://www.runpod.io/blog/the-dos-and-donts-of-vace); [banodoco KB](https://nathanshipley.github.io/banodoco-kb/kb/wan/index.html)
- **Wan2.2 VACE-Fun A14B (Alibaba PAI).** MoE with high-noise and low-noise 14B experts. ComfyUI repackages it in bf16 and fp8_scaled. The README mirror says Apache-2.0; ComfyUI says Wan2.2 Fun Inp is Apache-2.0 and commercially usable. The related Wan2.2 Fun Inp fp8 runs on a 24 GB 4090D at 640×640 with 81 frames at 83% VRAM, taking about 520 s per generation. GGUF quantizations exist (Kijai) — [Comfy-Org Wan 2.2 repackaged](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged); [ComfyUI Wan2.2 Fun Inp docs](https://docs.comfy.org/tutorials/video/wan/wan2-2-fun-inp); [Kijai GGUF](https://huggingface.co/Kijai/WanVideo_comfy_GGUF)

**2026 general object-removal releases**
- **VOID (Netflix, arXiv 2604.02296, ECCV 2026).** Built on CogVideoX-Fun-V1.5-5b-InP with "quadmask" conditioning. A VLM finds regions affected by the removed object, such as physics after removal. Weights are Apache-2.0 on HF. Needs **40 GB+ VRAM (A100)** — [Netflix void-model GitHub](https://github.com/Netflix/void-model); [The Decoder](https://the-decoder.com/netflix-open-sources-void-an-ai-framework-that-erases-video-objects-and-rewrites-the-physics-they-left-behind/); [The Register](https://www.theregister.com/2026/04/03/netflix_video_ai)
- Other 2026 arXiv removal papers, mostly focused on effects such as shadows, reflections and interactions: **EffectErase** (2603.19224, joint removal and insertion), **BridgeRemoval** (2601.12066, stochastic-bridge video-to-video translation), **From Understanding to Erasing** (2604.01693, DINOv2-distilled object-effect relations), **D2DF** (2607.14976, one-step removal via privileged distillation), **EffectLearner** (2608.05565), **TripleFlow** (2609.39157, training-free), **UniVOE** (2610.31641), **H3Remover** (2611.24633, RL without paired data), **From Ideal to Real** (2603.09283) — [search results listing](https://arxiv.org/abs/2611.24633); [D2DF](https://arxiv.org/pdf/2607.14976); [BridgeRemoval](https://arxiv.org/abs/2601.12066)

**2026 subtitle- and overlay-specific models (most relevant to this project)**
- **CLEAR (arXiv 2603.21901).** Mask-free ("blind") end-to-end video subtitle removal. In MFVSR it is the weakest: subtitle LPIPS 0.621, outside LPIPS 0.221, 85.4% coverage — [CLEAR](https://arxiv.org/pdf/2603.21901); [MFVSR GitHub](https://github.com/hxyiiii/MFVSR)
- **SEDiT (Baidu, arXiv 2605.14894, May 2026).** Mask-free subtitle erasure using a **one-step** rectified-flow DiT, with no OCR stage. Reported to handle **native 1440p video of unlimited length** through chunk-wise streaming, with clean-first-frame-latent conditioning for long-term consistency. Introduces VSR-Bench-400, on which it calls MiniMax-Remover the best mask-based baseline. All numbers are self-reported — [SEDiT (snippet)](https://huggingface.co/papers/2605.14894.md); [SEDiT arXiv](https://arxiv.org/pdf/2605.14894)
- **DeOverlay (arXiv 2610.26081, Oct 2026).** Flow matching starts from the *source* (overlaid) latent rather than from noise, with visibility-normalized temporal aggregation. Introduces DVTE-Bench (1,631 paired videos, 8 text-overlay categories). Claims −58.3% Mask LPIPS and −70.3% Mask VFID against the strongest of four baselines (MiniMax-Remover, DiffuEraser among them). Weights and license were not found — [DeOverlay (snippet)](https://arxiv.org/abs/2610.26081)
- **Hint, Not Hole (arXiv 2611.13711, Nov 2026).** Treats the detector's mask as a *hint* rather than a hole. The model sees the overlaid frame, may edit slightly outside the box and may copy background inside it, so coarse boxes are enough. Targets the completeness-versus-faithfulness trade-off of mask-as-hole methods — [Hint, Not Hole (snippet)](https://arxiv.org/pdf/2611.13711)

### Inferences
- For subtitles specifically, the 2026 trend has moved from "generic object remover + OCR mask" toward source-anchored, one-step, overlay-aware models (SEDiT, DeOverlay, Hint-Not-Hole). These start from the subtitled frame, which reduces hallucination and colour drift. They are the most relevant newcomers, but code and weight availability and licenses for them were not confirmed.
- Effect-aware removers (ROSE, VOID, EffectErase and similar) solve a problem subtitles do not have: subtitles cast no shadows and have no physics. That extra capability brings cost (VOID needs 40 GB+) without benefit, and may add risk of editing outside the mask.
- VACE 14B is a general "all-in-one" editor. Against dedicated removers it is slower (multi-step, 14B) and, per MiniMax-Remover's paper, less temporally consistent. Its advantages are an Apache-2.0 license and wide hosted availability.
- Seedance 2.0 reference-to-video is a generative model, not a masked inpainter. It regenerates the whole frame and so cannot guarantee pixel-exact preservation outside the subtitle band. This is an inference; no benchmark of Seedance for inpainting was found.

### Gaps
- No public weights or license confirmed for SEDiT, DeOverlay, Hint-Not-Hole, D2DF or EffectErase. arXiv and project pages could not be fetched.
- No independent info found on Gen-Omnimatte, AVID, CoCoCo or FloED weights and licenses. CoCoCo and FloED appear only as baselines in MiniMax-Remover's table.
- No benchmark directly comparing VACE 14B on subtitle masks was found. VACE is absent from the MFVSR method set.

---

## 3. Benchmarks (PSNR/SSIM/VFID/LPIPS/warping error, user studies) and which models suit thin, static subtitle masks versus large object masks

### Takeaway
No single neutral benchmark ranks everything. The only subtitle-specific benchmark found, **MFVSR (Oct 2026)**, shows **no single winner**. DiffuEraser best reconstructs the glyph area; ProPainter best preserves everything outside the mask and is the most temporally stable; MiniMax-Remover has a lower median but a worse tail than ProPainter. On object-removal benchmarks, ROSE and MiniMax-Remover lead in different tables.

### Cited Findings
- **MFVSR (arXiv 2610.18461).** 3,000 paired videos (Real-HQ, Real-LQ, AI-generated), 16 languages, 24 subtitle configurations (layout, temporal behaviour, style, mono- and bilingual), glyph masks and per-frame boxes. Tracks Lite3000 and Audit300 — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR)
- **MFVSR Audit300 snapshot:**

  | Method | Setting | Subtitle LPIPS ↓ | Outside LPIPS ↓ | Coverage % ↑ |
  |---|---|---|---|---|
  | CLEAR | Blind | 0.621 | 0.221 | 85.4 |
  | ProPainter | Mask | 0.364 | **0.050** | 100.0 |
  | DiffuEraser | Mask | 0.269 | 0.062 | 99.9 |
  | MiniMax-Remover | Mask | 0.321 | 0.086 | 99.4 |
  | OmnimatteZero | Mask | 0.369 | 0.131 | 98.5 |
  | EffectErase | Mask | **0.251** | 0.120 | 43.1 (verified subset only) |

  — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR)
- **MFVSR conclusions.** DiffuEraser → glyph-core reconstruction. ProPainter → outside preservation and temporal consistency. MiniMax-Remover → best outside TWE-X (temporal warping error). MiniMax has a lower *median* subtitle LPIPS but a worse *tail* than ProPainter, which a mean hides — [MFVSR (snippet)](https://arxiv.org/html/2610.18461)
- **ROSE-Bench (in "From Understanding to Erasing", arXiv 2604.01693).** PSNR: ROSE 31.13, MiniMax-Remover 26.68, DiffuEraser 25.04. ROSE also has the highest SSIM. MiniMax is the fastest of the three; DiffuEraser and ROSE are much slower — [From Understanding to Erasing (snippet)](https://arxiv.org/html/2604.01693)
- **Recoverability-aware DAVIS evaluation (arXiv 2611.01578).** On whole-hole LPIPS, MiniMax-Remover ranks first and ROSE second. Both lose ground on pixels that are *recoverable* from nearby frames, and ROSE drops the most. The authors argue that whole-hole LPIPS hides failure to copy truly visible background — [Recoverability-Aware Evaluation (snippet)](https://arxiv.org/html/2611.01578)
- **VOID user and VLM-judge study.** Gemini-3 Pro scored MiniMax-Remover and ROSE close together, while GPT-5.2 favoured ROSE. VLM-judge rankings are unstable — [VOID (snippet)](https://arxiv.org/html/2604.02296.pdf)
- **VOR-Bench (arXiv 2609.16878).** A human-perception-driven benchmark for video object removal exists; its results were not retrieved — [VOR-Bench](https://arxiv.org/html/2609.16878)
- **MiniMax-Remover self-report.** DAVIS PSNR 36.66 and SSIM 0.9847, with better temporal consistency than VACE and ProPainter — [MiniMax-Remover (snippet)](https://arxiv.org/pdf/2505.24873)

### Inferences
- For thin, mostly static subtitle bands over moving footage (the common TV case), the background is usually recoverable from other frames. Propagation-strong methods (ProPainter, and DiffuEraser, which uses a ProPainter prior) and source-anchored methods (DeOverlay, Hint-Not-Hole) should beat pure generative removers on faithfulness. The recoverability paper supports this.
- For static shots or bilingual and large subtitle blocks over textured regions, diffusion models (DiffuEraser, MiniMax-Remover) produce sharper fills than ProPainter's blur.
- A practical hybrid follows from this evidence: ProPainter-style propagation first, then a diffusion refinement for unrecoverable pixels. That is essentially DiffuEraser's design, and DiffuEraser ranks best on subtitle LPIPS while staying near ProPainter on outside LPIPS.
- Mask dilation matters. MFVSR measures outside-region damage separately, and generative models (MiniMax 0.086, OmnimatteZero 0.131) alter surrounding pixels more than ProPainter (0.050). For VACE, compositing the output back only inside a dilated mask is advisable. This is an inference; VACE was not measured.

### Gaps
- No PSNR, SSIM or VFID numbers per method from MFVSR's detailed tables (docs/results.md was not fetched). No DVTE-Bench (DeOverlay) per-method table or VSR-Bench-400 (SEDiT) table was retrieved.
- No benchmark including Wan VACE 14B or Wan2.2 VACE-Fun on subtitle masks was found.

---

## 4. Known weaknesses: hallucination, colour shift, blur, clip-boundary flicker, long-video handling, resolution limits, maximum frames

### Takeaway
Diffusion removers are trained at roughly 480p (480×720 or 832×480) on short clips of about 81 frames. Full episodes therefore need chunking, which introduces boundary flicker and drift unless overlapping windows or first-frame and latent anchoring are used. ProPainter blurs on non-recoverable regions but is stable, and its sub-video mechanism is built in.

### Cited Findings
- **Resolution and frame limits.** ROSE defaults to 480×720 with 16n+1 frames — [ROSE](https://github.com/Kunbyte-AI/ROSE). MiniMax-Remover's example uses 832×480 with 81 frames — [MiniMax-Remover](https://github.com/zibojia/MiniMax-Remover). VACE 14B supports 480P/720P, and fal allows 17–241 frames with a default of 81 — [HF card](https://huggingface.co/Wan-AI/Wan2.1-VACE-14B); [fal llms.txt](https://fal.ai/models/fal-ai/wan-vace-14b/llms.txt)
- **ProPainter long video.** `--subvideo_length` (default 80) splits processing and decouples memory from video length. At 720p it needs fp16 or OOMs at 80 frames in fp32 — [ProPainter GitHub](https://github.com/sczhou/ProPainter)
- **DiffuEraser long video.** It expands the temporal receptive field of the prior and of DiffuEraser, and uses "temporal smoothing of video diffusion models" for long sequences. No maximum length is documented — [DiffuEraser GitHub](https://github.com/lixiaowen-xw/DiffuEraser)
- **SEDiT.** Chunk-wise streaming with clean first-frame latent conditioning is used specifically to keep long-term temporal consistency, which implies naive chunking drifts. It is claimed to handle unlimited length at 1440p — [SEDiT (snippet)](https://huggingface.co/papers/2605.14894.md)
- **Mask-as-hole trade-off.** Mask-based removal trades completeness (a residual glyph halo if the mask is tight) against faithfulness (needless hallucination if the mask is loose) — [Hint, Not Hole (snippet)](https://arxiv.org/pdf/2611.13711)
- **Tail failures.** MiniMax-Remover has worse tail behaviour than ProPainter on subtitles, meaning occasional bad failures — [MFVSR (snippet)](https://arxiv.org/html/2610.18461)
- **Hallucination and recoverable pixels.** Generative removers (ROSE most) under-use background that is actually visible in neighbouring frames — [Recoverability-Aware Evaluation (snippet)](https://arxiv.org/html/2611.01578)
- **Coverage failures.** EffectErase produced valid output on only 43.1% of MFVSR Audit300, and CLEAR on 85.4% — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR)

### Inferences
- Running VACE 14B on 81-frame chunks (~5 s at 16 fps) across a 22-minute episode means roughly 260+ chunk boundaries. Each one risks visible jumps in texture or colour unless chunks overlap and are cross-faded, or are anchored with the last frame of the previous chunk as a reference.
- Running diffusion models at 480p and upscaling for 1080p delivery makes the inpainted band softer than the rest of the frame. Compositing only the masked band back onto the original full-resolution frame limits this to the subtitle region.

### Gaps
- No quantitative study found of VACE or Wan colour shift or chunk-boundary flicker specifically. Community reports were not retrievable in the time available.

---

## 5. Speed, hardware, quantized and distilled versions

### Takeaway
By speed: MiniMax-Remover (~0.38 s/frame, ~11 GB) is fastest among diffusion removers. DiffuEraser is ~1.2 s/frame and 20–33 GB. ProPainter is cheap at 480p but needs ~19–25 GB fp16 at 720p. VACE 14B is far slower (~40 min per 81 frames at 720p on a 4090, ≈30 s/frame). One-step models (SEDiT, D2DF) are the 2026 direction for throughput.

### Cited Findings
- **MiniMax-Remover.** ≈0.38 s/frame and ≈10.8 GiB peak, against DiffuEraser at ≈1.17 s/frame and ≈24 GiB (DeOverlay's measurement setup) — [DeOverlay (snippet)](https://arxiv.org/pdf/2610.26081). Six steps, no CFG — [MiniMax-Remover](https://github.com/zibojia/MiniMax-Remover)
- **DiffuEraser on L20, 250 frames.** 720p: 314 s (≈1.26 s/frame), 33 GB. 540p: 175 s, 20 GB. 360p: 92 s, 12 GB — [DiffuEraser GitHub](https://github.com/lixiaowen-xw/DiffuEraser)
- **ProPainter.** 720p fp16: 19 GB (50-frame chunks) or 25 GB (80-frame chunks) — [ProPainter GitHub](https://github.com/sczhou/ProPainter). Older 480p numbers: STTN 0.262 s/frame and E2FGVI 0.332 s/frame on a V100 — [ProPainter supplemental](https://openaccess.thecvf.com/content/ICCV2023/supplemental/Zhou_ProPainter_Improving_Propagation_ICCV_2023_supplemental.pdf)
- **VACE 14B.** ~40 min on a 4090 for 81 frames at 720×1280. VRAM 24 GB (offload or fp8) to ≥48 GB — [ComfyUI VACE docs](https://docs.comfy.org/tutorials/video/wan/vace); [Runpod](https://www.runpod.io/blog/the-dos-and-donts-of-vace)
- **Wan2.2 Fun Inp 14B fp8.** ~520 s on a 24 GB 4090D for 640×640 with 81 frames. fp8_scaled and GGUF quants exist for Wan2.2 VACE-Fun — [ComfyUI docs](https://docs.comfy.org/tutorials/video/wan/wan2-2-fun-inp); [Comfy-Org repackaged](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged); [Kijai GGUF](https://huggingface.co/Kijai/WanVideo_comfy_GGUF)
- **VOID.** 40 GB+ VRAM (A100) — [Netflix void-model](https://github.com/Netflix/void-model)
- **One-step models.** D2DF distils a multi-step teacher into a 1-step student for removal — [D2DF](https://arxiv.org/pdf/2607.14976). SEDiT is one-step and streaming — [SEDiT](https://huggingface.co/papers/2605.14894.md)

### Inferences
- Rough episode throughput for 22 min at 24 fps ≈ 31,700 frames, extrapolated from the per-frame figures above:
  - MiniMax-Remover ≈ 3.3 GPU-hours.
  - DiffuEraser at 720p ≈ 11 GPU-hours.
  - VACE 14B at 720p on a 4090 ≈ 260 GPU-hours.

  These are order-of-magnitude extrapolations from the cited per-frame numbers, not measurements.
- Cropping to the subtitle band plus margin (for example, a 1280×256 strip) instead of the full frame can cut cost several-fold for all of these models, but it removes global context. This is untested here.

### Gaps
- No measured speed found for ROSE, VideoPainter, EraserDiT, SEDiT or DeOverlay. No ProPainter s/frame at 720p in the README. No official distilled or lightning version of VACE for inpainting was confirmed.

---

## 6. Licensing for commercial use and weight availability

### Takeaway
The commercially cleanest open options are **Wan2.1 VACE / Wan2.2 VACE-Fun (Apache-2.0)**, **ROSE (Apache-2.0 repo, on Wan2.1-Fun base)** and **Netflix VOID (Apache-2.0 weights)**. **ProPainter is non-commercial (S-Lab)**, which also encumbers **DiffuEraser** as shipped, because it requires ProPainter as its prior. **MiniMax-Remover's weight license is unclear**, and some sources say non-commercial.

### Cited Findings
- **ProPainter.** NTU S-Lab License 1.0, non-commercial. Commercial use needs the author's permission — [ProPainter GitHub](https://github.com/sczhou/ProPainter)
- **DiffuEraser.** Apache-2.0, but "Users must comply with Propainter's license"; the prior can be replaced — [DiffuEraser GitHub](https://github.com/lixiaowen-xw/DiffuEraser)
- **MiniMax-Remover.** No LICENSE file in the repo. A third-party repackage claims non-commercial terms for the weights — [MiniMax-Remover GitHub](https://github.com/zibojia/MiniMax-Remover); [search summary](https://worker-huggingface.ww6410.workers.dev/AEmotionStudio/minimax-remover)
- **ROSE.** Apache-2.0 repo. The base model Wan2.1-Fun-1.3B-InP is a separate download — [ROSE GitHub](https://github.com/Kunbyte-AI/ROSE)
- **Wan2.1 VACE 14B.** Apache-2.0, commercial use allowed per ComfyUI docs — [ComfyUI VACE docs](https://docs.comfy.org/tutorials/video/wan/vace); [Vast.ai](https://vast.ai/model/wan-2.1-vace-14b)
- **Wan2.2 VACE-Fun / Fun Inp.** Apache-2.0 per the README mirror and ComfyUI docs — [ComfyUI Wan2.2 Fun Inp](https://docs.comfy.org/tutorials/video/wan/wan2-2-fun-inp); [HF mirror](https://huggingface.co/qqceqqq/wan2.2-vace-fun-a14b)
- **VOID.** Apache-2.0 weights. The base CogVideoX-Fun-V1.5-5b-InP license was not verified — [The Decoder](https://the-decoder.com/netflix-open-sources-void-an-ai-framework-that-erases-video-objects-and-rewrites-the-physics-they-left-behind/); [HF netflix/void-model](https://huggingface.co/netflix/void-model)
- **MFVSR.** Code license "pending"; the dataset has its own terms on HF — [MFVSR GitHub](https://github.com/hxyiiii/MFVSR)

### Inferences
- For a commercial product, the safe self-hosted shortlist is Wan VACE / VACE-Fun, ROSE and VOID. DiffuEraser is usable only if ProPainter is swapped for a commercially licensed prior, or a ProPainter licence is obtained.
- Hosted-API use still inherits model-license questions. fal hosting a model does not by itself grant commercial rights if the upstream weights are non-commercial. This is an inference; check fal's terms per model.

### Gaps
- Licenses for LaMa, MAT, E2FGVI, STTN, FuseFormer, VideoPainter, FloED, EraserDiT, OmnimatteZero, SEDiT and DeOverlay were not verified (arXiv and HF blocked).
- The CogVideoX-Fun-V1.5-5b base license for VOID was not checked.

---

## 7. Hosted APIs (fal.ai, Replicate, etc.) and approximate pricing

### Takeaway
fal hosts Wan VACE 14B inpainting at about **$0.08 per video-second at 720p**, billed at 16 fps; Wan2.2 VACE-Fun A14B inpainting at **$0.10/s**; and Netflix **VOID video inpainting at ~$0.05 per video**. MiniMax-Remover exists on Replicate only as community deployments. No hosted ProPainter, DiffuEraser or subtitle-specific models were confirmed on fal.

### Cited Findings
- **fal Wan VACE 14B.** About $0.08/s at 720p, $0.06/s at 580p and $0.04/s at 480p. "Video seconds are calculated at 16 frames per second" — [fal Wan VACE 14B page (snippet)](https://fal.ai/models/fal-ai/wan-vace-14b/outpainting)
- **LiteLLM fal price table (Nov 2026).** Wan VACE 14B Inpainting $0.08/s. Wan 2.2 VACE Fun A14B Inpainting $0.10/s — [LiteLLM fal pricing](https://models.litellm.ai/providers/fal_ai)
- **Conflicting figure.** A third-party page lists the older `fal-ai/wan-vace` at "$0.20 per video". This is unverified and conflicts with the above — [search summary](https://fal.ai/models/fal-ai/wan-vace)
- **fal VOID video inpainting.** $0.05 per video, ~$0.10 with Pass2, plus $0.05 for SAM3 quad-mask generation — [fal VOID page (snippet)](https://fal.ai/models/fal-ai/void-video-inpainting)
- **Replicate.** Community MiniMax-Remover deployments exist (e.g. `jkukul/minimax-remover`, `ayushunleashed/minimax-remover`); no price was retrieved — [Replicate jkukul](https://replicate.com/jkukul/minimax-remover/versions/a4a4e634a039dd4821b254ba11c61b095b2d3c9b3618c2c718732cc96d0d899c/api); [Replicate ayushunleashed](https://replicate.com/ayushunleashed/minimax-remover/versions/f486e4c1469ce3d5042ad74ab06b16138ae228ddb49b54ce050a14cb2f1beb58/api)
- **DiffuEraser.** A ModelScope online demo exists (2025-04-08) — [DiffuEraser GitHub](https://github.com/lixiaowen-xw/DiffuEraser)

### Inferences
- Episode cost on fal VACE 14B at 720p: a 22-minute (1,320 s) episode at 24 fps is 31,680 frames, or 1,980 "fal seconds" at 16 fps, ≈ **$160 per episode**. If fal bills by output duration instead, ≈ $106. A 480p run is about half. This is an extrapolation, so verify the billing unit.
- Wan2.2 VACE-Fun on fal would cost ≈ $130–200 per episode on the same arithmetic.
- VOID's per-video price looks cheap, but the per-video clip-length limit is unknown. If clips are short, an episode needs hundreds of calls.
- Self-hosting MiniMax-Remover (~3 GPU-hours per episode, from section 5) on a rented ~$1–2/h GPU would cost single-digit dollars per episode. That is far below VACE on fal, but its license must be resolved first. The GPU price is an assumption, not sourced.

### Gaps
- fal's per-request limits (max duration and resolution) for the VOID and VACE inpainting endpoints were not verified, because fal.ai pages were not fetchable.
- No Replicate pricing or hardware tier for MiniMax-Remover. No hosted API found for ProPainter, DiffuEraser (other than ModelScope), ROSE, SEDiT or DeOverlay.
- No public API pricing comparison for Seedance 2.0 used as an inpainter.

---

## Summary comparison table (synthesized from the cited findings above; "?" = not found)

| Model | Era | Type | Best at (for subtitles) | Native res / frames | Speed / VRAM | License (commercial?) | Hosted |
|---|---|---|---|---|---|---|---|
| STTN / FuseFormer / E2FGVI / FGT | 2020–22 (older) | Transformer / flow | Fast legacy, superseded | 432×240–480p | STTN 0.26 s/f, E2FGVI 0.33 s/f @480p V100 | ? (not verified) | in video-subtitle-remover |
| LaMa / MAT | 2021–22 (older) | Per-frame image | Stills / animation; flickers | image | moderate | ? | many |
| ProPainter | 2023 (older) | Flow propagation + transformer | Best outside preservation and temporal stability (MFVSR) | any; subvideo 80 | 720p fp16 19–25 GB | S-Lab **non-commercial** | HF demo |
| DiffuEraser | Jan 2025 | SD1.5 + BrushNet + ProPainter prior | Best glyph-region reconstruction among fully covering methods (MFVSR) | up to 720p tested | 720p: 1.26 s/f, 33 GB | Apache-2.0 but **ProPainter prior non-commercial** | ModelScope demo |
| MiniMax-Remover | NeurIPS 2025 | Wan-based DiT, 6 steps, no CFG | Fastest diffusion remover; best TWE-X; worse tail | 832×480, 81 f | ~0.38 s/f, ~11 GB | **Unclear** (possibly non-commercial) | Replicate (community) |
| ROSE | NeurIPS 2025 | Wan2.1-Fun-1.3B-InP fine-tune | Side effects (shadows); top PSNR on ROSE-Bench | 480×720, 16n+1 | ? | Apache-2.0 | ? |
| Wan2.1 VACE 14B (current) | 2025 | General editing DiT | Flexible; Apache | 480p/720p; 17–241 f on fal | ~40 min / 81 f @720p 4090; 24–48+ GB | Apache-2.0 | fal $0.08/s @720p |
| Wan2.2 VACE-Fun A14B | 2025 | MoE 2×14B | Successor to VACE; fp8/GGUF | 81 f typical | 24 GB fp8 workable (Fun Inp: ~520 s @640², 81 f) | Apache-2.0 | fal $0.10/s |
| VOID (Netflix) | 2026, ECCV | CogVideoX-Fun 5B + VLM quadmask | Physics-aware removal (overkill for subtitles) | ? | 40 GB+ | Apache-2.0 weights | fal ~$0.05/video |
| SEDiT (Baidu) | May 2026 | Mask-free one-step DiT | Subtitle-specific, 1440p, unlimited length (claimed) | 1440p streaming | one-step | ? | ? |
| DeOverlay | Oct 2026 | Source-anchored flow matching | Overlay-specific; −58% Mask LPIPS vs best baseline (claimed) | ? | ? | ? | ? |
| Hint, Not Hole | Nov 2026 | Mask-as-hint overlay removal | Robust to coarse boxes | ? | ? | ? | ? |
| CLEAR | Mar 2026 | Mask-free | Weakest in MFVSR | ? | ? | ? | ? |
