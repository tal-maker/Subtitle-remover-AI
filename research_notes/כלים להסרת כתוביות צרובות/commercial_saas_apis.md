# Commercial / SaaS / API products for removing burned-in subtitles from video (as of 2026-12-02)

> **Method note (important for the report writer):** This session's network blocked WebFetch to almost every host (help.aliyun.com, docs.byteplus.com, tencentcloud.com, reccloud.com, aibase.com all failed DNS). **Every finding below comes from search-engine result snippets/summaries, not from reading the full pages.** Prices and limits are therefore "as shown in search snippets" and some sources conflict; conflicts are flagged inline. Treat all numbers as needing a final check on the vendor's live pricing page before budgeting.

## Which products exist, and are they subtitle-specific (auto-detect) or general object removal (manual mask)?

### Takeaway
The market splits into four groups: (1) **cloud media-processing APIs with a dedicated subtitle-erase feature that finds the text on its own** (Alibaba Cloud IMS/VIAPI, Tencent Cloud MPS "Smart Erase", Volcano Engine / BytePlus VOD "precision subtitle erasure"); (2) **subtitle-specific SaaS with an API** (GhostCut/JollyToday, plus many small "subtitle remover" sites such as EraseSub, KreadoAI, Vmake); (3) **consumer apps with a subtitle or text eraser** (HitPaw, Media.io, Vmake, Wondershare UniConverter, CapCut), which are usually watermarked or capped on the free tier and have little or no API; and (4) **general-purpose editing or generative tools that need manual masks or prompts** (After Effects Content-Aware Fill, DaVinci Resolve Object Removal, Mocha Pro, Runway Aleph and "Remove from Video", and generative video-edit models such as Seedance 2.0 and Wan VACE on fal.ai). Only groups 1 and 2 fit unattended processing of whole TV seasons.

### Cited Findings

**Group 1: cloud media-processing APIs (subtitle-specific, auto-detect)**
- **Alibaba Cloud, Visual Intelligence API (VIAPI) `EraseVideoSubtitles`:** a dedicated API ("调用EraseVideoSubtitles API擦除视频字幕"). Input limit: resolution ≤1080p. The docs say results are limited on complex decorative fonts and very thin strokes ("对复杂花体字幕和笔画过细的字幕效果有限"). Note that the VIAPI billing doc is now marked "文档停止维护" (docs no longer maintained), which suggests the capability has moved to IMS. — [Alibaba VIAPI EraseVideoSubtitles](https://help.aliyun.com/zh/viapi/developer-reference/api-t470ol); [VIAPI billing (停止维护)](https://help.aliyun.com/zh/viapi/product-overview/billing-is-introduced-9)
- **Alibaba Cloud Intelligent Media Services (IMS, 智能媒体服务), "Intelligent production":** lists "字幕擦除" (subtitle erasure) and "字幕擦除-高级版" (pro/advanced) as separate billable items. — [IMS intelligent production billing (zh)](https://help.aliyun.com/zh/ims/intelligent-production-billing); [English version](https://help.aliyun.com/en/ims/intelligent-production-billing)
- **Alibaba Cloud ApsaraVideo Media Processing (MPS):** also lists a "Caption erasure" line item under Video AI fees, priced separately (see pricing section). — [MPS video AI fees](https://www.alibabacloud.com/help/en/mps/product-overview/video-ai-fees)
- **Tencent Cloud MPS "Smart Erase":** two modes: (a) **automatic erasing**, which uses OCR to find text areas across the whole frame, and (b) **specified-area erasing** for subtitles in a fixed position, which reduces missed erasures. It has templates and an API (`DescribeSmartEraseTemplates` and related calls). VOD and MPS must both be activated. — [Tencent MPS doc 1041/73595](https://www.tencentcloud.com/document/product/1041/73595); [Smart Erase template doc 1041/72674](https://www.tencentcloud.com/document/product/1041/72674); [mirror: mps.live Smart Erase template](https://mps.live/document/72674); [DescribeSmartEraseTemplates](https://www.tencentcloud.com/document/product/1041/73665)
- Tencent also has a higher tier, **"Smart Erasing – Ultimate"**, a different and much more expensive feature (see pricing). — [Tencent prepaid resource packs](https://www.tencentcloud.com/document/product/1041/48810)
- **Volcano Engine (火山引擎) VOD / BytePlus VOD "precision subtitle erasure":** a subtitle-erasure solution built on a **DiT (diffusion transformer) model**. It supports multiple subtitle boxes and erasing within a specified time range. No price was found. The BytePlus doc exists in several languages, but its content could not be fetched. — [AIBase news (zh)](https://news.aibase.com/zh/news/20429); [BytePlus VOD precision subtitle erasure](https://docs.byteplus.com/id/docs/byteplus-vod/docs-precision-subtitle-erasure)
- A third-party tool built on Volcano Engine's video processing reportedly bills per second; no unit price was given. — [80aj.com article (zh)](https://www.80aj.com/2026/06/09/video-subtitle-remover/)

**Group 2: subtitle-specific SaaS with an API**
- **GhostCut (JollyToday):** marketed as fully automatic, with "no blur" claims that are vendor claims only. The API covers subtitle removal, translation, narration and image translation, and supports "automated batch removal of text/logos from videos". — [JollyToday subtitle removal](https://jollytoday.com/subtitle-removal/remove--subtitles); [JollyToday home](https://jollytoday.com/); [xpay.sh GhostCut listing](https://www.xpay.sh/agent-ready-index/ghostcut/)
- **EraseSub:** a web service marketed as "Any Subtitle, One Click… 50 at Once" (batch of 50 in the UI). No API or pricing was confirmed. — [erasesub.com](https://erasesub.com/)
- **Oiiyao "AI Smart Erase":** removes video subtitles and watermarks. No details were found. — [oiiyao.com](https://www.oiiyao.com/en/products/smart-erase)
- **KreadoAI Video Subtitle Remover:** the vendor's own listicle ranks itself first. This is self-published and not independent. — [KreadoAI article](https://kreadoai.com/article/top-5-video-subtitle-remover-tools-for-2025)
- **Replicate community model `hjunior29/video-text-remover`:** offers several removal methods, with "context-aware inpainting" marked as recommended. The search snippet showed no per-run price. — [Replicate](https://replicate.com/hjunior29/video-text-remover/versions/db3f091bdb180d9767ab03a4e718a29da7a8989ae44581da56dd61064e512e91/api)
- **MuAPI "video watermark remover":** marketed for Sora 2 watermarks, logos and captions. — [MuAPI comparison](https://muapi.ai/comparison/video-watermark-remover)

**Group 3: consumer apps**
- **Vmake:** has a "remove subtitles from video" tool that covers both fixed and animated subtitles, with a "Smart Pro" upsell. — [Vmake](https://vmake.ai/remove-subtitles-from-video); [gstory.ai Vmake review](https://www.gstory.ai/blog/vmake-ai-video-watermark-remover/)
- **HitPaw Watermark Remover / Video Object Remover:** online and desktop versions. Reviews say the desktop version is stronger and handles hardcoded captions through inpainting. — [unifab.ai](https://unifab.ai/resource/hitpaw-watermark-remover); [wink.ai](https://wink.ai/blog/hitpaw-video-watermark-remover-review)
- **Media.io:** has a text and watermark remover. Free output is watermarked. — [stork.ai roundup](https://www.stork.ai/blog/best-ai-watermark-removers-2026)
- **Wondershare UniConverter 18:** new "Video Eraser with precise burned-in subtitle removal" and **batch** video watermark and subtitle removal on desktop. Workflow: Video Subtitle Remover → Fixed Area → "Ultra AI" → Subtitles → preview → Remove & Export. — [UniConverter 18](https://videoconverter.wondershare.com/uniconverter-18.html); [Wondershare batch subtitle remover guide](https://videoconverter.wondershare.com/batch-tools/batch-subtitle-remover.html)
- **CapCut (international):** CapCut's own "remove subtitles" guide mainly suggests **cropping, overlays, freeze-frame cover-ups**, and only vaguely mentions "AI tools". No dedicated burned-in subtitle eraser or membership tier was confirmed. — [CapCut resource](https://www.capcut.com/resource/remove-subtitles-from-video)
- **Apowersoft / RecCloud:** RecCloud (Apowersoft's brand) publishes a "Best AI-Powered Tools Tested in 2026" subtitle-remover article, which is vendor-adjacent. The content could not be fetched, and no Apowersoft pricing was found. — [reccloud.com](https://reccloud.com/best-video-subtitle-remover-tools-2026.html)

**Group 4: general object removal or generative editing (manual mask or prompt)**
- **Adobe After Effects Content-Aware Fill:** you draw a mask around the object, then it generates a fill layer. It requires understanding alpha channels, reference frames and render settings. — [Adobe HelpX](https://helpx.adobe.com/after-effects/using/content-aware-fill.html)
- **DaVinci Resolve Object Removal:** mask the object, then "Build Clean Plate" from frames where the background is visible. Described as roughly equivalent to Adobe's Content-Aware Fill. Reportedly **Studio only (~$295 one-time)**; the free version lacks it (single source, unverified). — [PremiumBeat](https://www.premiumbeat.com/blog/davinci-resolve-object-removal-tool/); [SlashGear](https://www.slashgear.com/1746389/davinci-resolve-ai-features-explained)
- **Runway:** **Aleph 2.0** is a general prompt-driven video editor (remove or add objects, change backgrounds). The task-specific **"Remove from Video"** tool **caps input at 5 seconds** and needs the Standard plan or higher. Neither is subtitle-specific. — [Runway pricing](https://runwayml.com/pricing); [AtlasCloud on Aleph](https://www.atlascloud.ai/blog/tips/runway-aleph)
- **Wan VACE (fal.ai)**, the inpainting endpoints the user's prototype already uses: `fal-ai/wan-vace-14b/inpainting` and `fal-ai/wan-22-vace-fun-a14b/inpainting`. Mask-driven. — [fal Wan 2.2 VACE Fun inpainting](https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/inpainting); [fal Wan VACE 14B inpainting](https://fal.ai/models/fal-ai/wan-vace-14b/inpainting)
- **Seedance 2.0 (fal.ai):** reference-to-video with video input, used for editing. There are also "Seedance 2.0 Fast Video Edit" listings on other platforms (Picsart API). — [fal Seedance 2.0 R2V](https://fal.ai/models/bytedance/seedance-2.0/reference-to-video); [Picsart Seedance 2.0 Fast Video Edit](https://picsart.com/api-platform/models/seedance-2.0-fast-video-edit/pricing)

### Inferences
- For a "whole TV season" workload, the only categories with both **automatic subtitle detection** and a **real batch API** are the Chinese cloud media-processing APIs (Alibaba, Tencent, Volcano/BytePlus) and GhostCut. Consumer apps (HitPaw, Media.io, Vmake, UniConverter) are GUI-first. UniConverter has desktop batch but no confirmed API.
- Volcano Engine/BytePlus (a ByteDance company, the same group as Seedance and CapCut) using a DiT-based eraser suggests its quality could approach generative inpainting. This is an inference only; no tests were found.
- Group 4 tools are realistic only as fallbacks for hard shots, not for whole episodes. They need per-shot masks, Runway has a 5-second cap, and they are priced per second.

### Gaps
- No confirmed info on whether Topaz, Mocha Pro (Remove module), Adobe Premiere/Firefly video, Kling, Pixverse or Luma offer a text/subtitle-removal feature in late 2026. Not searched in depth because of the tool-call budget. Mocha Pro Remove is a known planar-tracking clean-plate tool, but that is from general knowledge, not sourced here.
- Jianying (剪映) "智能擦除"/去字幕 membership status: the search returned nothing.
- Volcano Engine/BytePlus max resolution, duration and price: the doc could not be fetched.

## Max resolution, max duration, output quality, free-tier watermarking

### Takeaway
Consumer free tiers are essentially previews: watermarked, capped at 720p, with short clips or credit limits. Alibaba's subtitle-erase API is limited to ≤1080p. Tencent prices tiers up to 2K and beyond. Runway's remover is limited to 5-second clips. Few hard duration limits for the cloud APIs surfaced in snippets.

### Cited Findings
- **Alibaba VIAPI EraseVideoSubtitles:** input ≤1080p; weak on decorative or very thin fonts. — [Alibaba VIAPI API doc](https://help.aliyun.com/zh/viapi/developer-reference/api-t470ol)
- **Tencent MPS Smart Erase:** billed by output short-side resolution band: 720p, 1080p (FHD) and 2K (1440p short side). A 4K row exists but was ambiguous in the extracted text. — [mps.live billing mirror](https://mps.live/document/49204)
- **HitPaw online:** free tier is preview-only with no full export, and exports carry a HitPaw watermark. **500 MB file cap, 720p max output** online. — [unifab.ai](https://unifab.ai/resource/hitpaw-watermark-remover); [Vmake's HitPaw review (competitor-written)](https://vmake.ai/blog/hitpaw-watermark-remover-review)
- **Vmake free tier:** sources conflict. One says a 50-credit signup bonus with unlimited 5-second SD previews, and full export needs paid credits. Another says 350 starter credits, then 20/day, **capped at 720p with watermark**. — [gstory.ai](https://www.gstory.ai/blog/vmake-ai-video-watermark-remover/); [stork.ai](https://www.stork.ai/blog/best-ai-watermark-removers-2026)
- **Media.io:** free output is watermarked, and credit pricing is hard to read before committing. — [stork.ai](https://www.stork.ai/blog/best-ai-watermark-removers-2026)
- **Runway "Remove from Video":** 5-second input cap. — [AtlasCloud](https://www.atlascloud.ai/blog/tips/runway-aleph)
- **Wan 2.2 VACE Fun inpainting on fal:** max listed tier is 720p (also 580p and 480p); seconds are counted at 16 fps. — [fal Wan 2.2 VACE Fun inpainting](https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/inpainting)

### Inferences
- Consumer tools at 720p are unsuitable for 1080p TV masters unless you pay. The paid desktop versions (HitPaw, UniConverter) are the realistic consumer options.
- Wan VACE's 720p ceiling and 16 fps billing basis mean the prototype probably needs crop-and-composite: inpaint only the subtitle band and paste it back over the original 1080p frame. Cloud APIs output full-resolution video directly.

### Gaps
- Max duration and file size for the Alibaba IMS, Tencent MPS and BytePlus subtitle-erase APIs: not visible in snippets.
- GhostCut resolution and duration limits: not found.

## Pricing (concrete numbers) and cost vs. the user's Seedance 2.0 / Wan VACE prototype

### Takeaway
Dedicated cloud subtitle-erase APIs cost **cents per minute** (Alibaba ≈ CNY 0.4/min ≈ US$0.06–0.08/min; GhostCut ≈ $0.06–0.16/min; Tencent ≈ $0.22–0.45/min). Generative per-second models cost **dollars per minute**: Wan VACE 720p is $6/min and Seedance 2.0 with video input is ≈$10.9/min. Per minute of output, that is roughly **10–150× more expensive**.

### Cited Findings
- **Alibaba VIAPI (legacy):** **CNY 0.40/min** pay-as-you-go, billed on **output** duration. It is asynchronous, and failed calls are not billed. Resource pack example: 5,000 points = 125 minutes (40 points/min) for CNY 50 at 2 QPS, which works out to the same CNY 0.40/min. Higher QPS requires contacting sales. — [VIAPI billing (zh)](https://help.aliyun.com/zh/viapi/product-overview/billing-is-introduced-9); [VIAPI billing (en)](https://help.aliyun.com/en/viapi/product-overview/billing-is-introduced-9)
- **Alibaba IMS intelligent production (mainland China):** 字幕擦除 **0.4** and 字幕擦除-高级版 **0.8** (CNY/min presumably). Billed per minute of successfully processed video, with partial minutes pro-rated. **International listing (snippet):** subtitle erase **US$0.056 / 0.084 / 0.084 per min** (columns appear to be Mainland / Singapore / US-West), advanced **US$0.112 / 0.167 / 0.167**. The search summary warned that the column mapping was unclear. — [IMS billing (zh)](https://help.aliyun.com/zh/ims/intelligent-production-billing); [IMS billing intl (zh)](https://www.alibabacloud.com/help/zh/ims/intelligent-production-billing)
- **Alibaba MPS "Caption erasure":** **0.073952 per minute**, currency not shown in the snippet (likely USD). — [MPS video AI fees](https://www.alibabacloud.com/help/en/mps/product-overview/video-ai-fees)
- **Tencent MPS Smart Erase (subtitle removal):** **US$0.2239/min (720p), US$0.4478/min (1080p), US$0.8955/min (2K)**. Billed on output video duration × resolution-band price. This comes from mps.live, which appears to mirror Tencent's docs; not verified on tencentcloud.com. — [mps.live billing overview](https://mps.live/document/49204)
- **Tencent billing nuance:** because the whole output is re-encoded, billing uses the **entire output video duration**, not just the begin_ms–end_ms erase window. — [Tencent MPS doc 1041/73595](https://www.tencentcloud.com/document/product/1041/73595)
- **Tencent "Smart Erasing – Ultimate":** list price **US$11.19/min** (2K). This is a different, premium feature. — [Tencent prepaid packs](https://www.tencentcloud.com/document/product/1041/48810)
- **GhostCut:** its own Notion page gives "video inpainting (text removal) ≈ **$0.16/min**, minimum $0.06", based on a 300-point package for $15. Aggregators list "$0.06/min (Basic), Pro available" and credit packages from $10 to $7,500. JollyToday advertises "as low as $0.1/min", but that figure is for localization. Some of these sources are from around May 2026. — [GhostCut Notion fee page](https://ghostcut.notion.site/Fee-for-Text-Removal-and-Video-Remover-0-06-0-16-min-GhostCut-e8846cac74094cf499a17bd775b69982); [xpay.sh pricing](https://www.xpay.sh/saas-pricing/ghostcut/); [videosdk.live listing](https://www.videosdk.live/ai-apps/jollytoday)
- **HitPaw:** sources conflict. Online monthly is $24.99 (up to 3,600 seconds), desktop perpetual $39.99, desktop monthly from $12.99. — [unifab.ai](https://unifab.ai/resource/hitpaw-watermark-remover); [choose-your-ai.com](https://choose-your-ai.com/ai-tools/hitpaw-watermark-remover/)
- **Wondershare UniConverter:** third-party listing gives yearly **US$49.99**, perpetual **US$67.99**, and 2-year **US$69.99**. AI tools (including the remover) consume **AI credits**, sold separately; some plans include bonus credits, for example 600 one-time credits on Mac. — [topai.tools](https://topai.tools/t/wondershare-uniconverter); [Mac plan tiers](https://videoconverter.wondershare.com/store/mac-individuals-plan-tiers.html)
- **DaVinci Resolve Studio:** ~$295 one-time (single source). — [SlashGear](https://www.slashgear.com/1746389/davinci-resolve-ai-features-explained)
- **Runway:** Aleph 2.0 costs **140 credits per 5 s (28 credits/s)**. The Standard plan is $12/mo (annual) with 625 credits/mo. API credits are ~$0.01 each, with a 56-credit minimum per generation, so Aleph is about **$0.28/s**. "Remove from Video" is **15 credits/s ≈ $0.15/s**. ImagineArt claims Aleph is 15 credits/s, which conflicts with Runway's page. — [Runway pricing](https://runwayml.com/pricing); [AtlasCloud](https://www.atlascloud.ai/blog/tips/runway-aleph); [ImagineArt](https://www.imagine.art/blogs/runway-aleph-overview)
- **Wan 2.2 VACE Fun inpainting (fal):** **$0.10/s at 720p, $0.075/s at 580p, $0.05/s at 480p**, counted at 16 fps. The older `fal-ai/wan-vace` endpoint is $0.20 per video. AIML API lists Wan 2.2 VACE inpainting at 360p $0.065, 540p $0.0975 and 720p $0.13, unit unclear. — [fal Wan 2.2 VACE Fun inpainting](https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/inpainting); [fal wan-vace llms.txt](https://fal.ai/models/fal-ai/wan-vace/llms.txt); [AIML API](https://aimlapi.com/models/wan-2-2-vace-fun-a14b-inpainting)
- **Seedance 2.0 reference-to-video (fal):** **720p with video input $0.1814/s**, which is 0.6× the no-video-input rate of $0.3024/s. This matches the user's ~$0.18/s. Fast tier without video input is $0.2419/s. The US variant is ~$0.222/s with video input. Seedance 2.5 with video input is ~$0.2838/s. — [fal Seedance 2.0 R2V](https://fal.ai/models/bytedance/seedance-2.0/reference-to-video/playground); [fal Seedance 2.0 Fast R2V](https://fal.ai/models/bytedance/seedance-2.0/fast/reference-to-video/llms.txt); [fal Seedance 2.5 vs 2.0](https://fal.ai/learn/devs/seedance-2-5-vs-seedance-2-0)
- **MuAPI** claims its remover costs $0.065 per generation and lists fal/Replicate at $0.085. Its own footnote says the competitor prices are *estimated*. — [MuAPI comparison](https://muapi.ai/comparison/video-watermark-remover)

### Inferences (worked cost comparison; my own arithmetic from the figures above)
Assumptions: one episode is 45 minutes (2,700 s), and one season is 10 episodes (450 minutes). CNY→USD is taken as ≈7.1 (an approximation, not sourced). The whole duration is processed. Tencent bills the full output duration, and the cloud APIs bill by output minute.

| Option | Unit price | Per 45-min episode | Per 10-ep season |
|---|---|---|---|
| Alibaba IMS/VIAPI subtitle erase | CNY 0.40/min (~$0.056/min) | ~CNY 18 ≈ $2.5 | ~CNY 180 ≈ $25 |
| Alibaba IMS advanced (高级版) | CNY 0.80/min (~$0.11–0.17/min intl) | ~$5–7.5 | ~$50–75 |
| GhostCut | $0.06–0.16/min | $2.7–7.2 | $27–72 |
| Tencent MPS Smart Erase 720p / 1080p | $0.2239 / $0.4478 per min | $10.1 / $20.2 | $101 / $202 |
| Tencent "Smart Erasing – Ultimate" 2K | $11.19/min | ~$504 | ~$5,036 |
| Wan 2.2 VACE inpaint 480p / 720p (fal) | $0.05 / $0.10 per s | $135 / $270 | $1,350 / $2,700 |
| Runway Remove from Video | ~$0.15/s, 5 s clips | ~$405 (540 clips) | ~$4,050 |
| Seedance 2.0 R2V w/ video input 720p (fal) | $0.1814/s | ~$490 | ~$4,900 |

- The prototype's costs fall if it only processes the seconds that actually contain subtitles. Dialogue subtitles typically cover a large share of runtime, though no source here gives a figure. Even at 50% coverage, Seedance would cost ~$245 per episode, roughly 100× Alibaba's dedicated API.
- A hybrid is likely cheapest: run a cheap dedicated API (Alibaba, GhostCut or Tencent) on everything, then send only the shots that fail QC to Wan VACE or Seedance. This is an inference, not tested.
- Alibaba's legacy VIAPI resource pack caps at 2 QPS. Because jobs are asynchronous, 2 QPS limits submission rate, not concurrent throughput. This is an inference; check concurrency limits.

### Gaps
- Volcano Engine/BytePlus subtitle-erasure price: not found.
- Media.io, Vmake and Apowersoft exact paid prices: not found or conflicting.
- Whether Alibaba's IMS "0.4" is CNY/min: the unit was not explicit in the IMS snippet, but it matches VIAPI's explicit CNY 0.40/min.

## API / batch availability for automating whole seasons

### Takeaway
Good API and batch options: **Alibaba Cloud** (VIAPI `EraseVideoSubtitles`; IMS/MPS jobs), **Tencent Cloud MPS** (Smart Erase templates and tasks), **Volcano Engine/BytePlus VOD**, **GhostCut API**, and the fal/Replicate generative models. GUI batch only: Wondershare UniConverter desktop, EraseSub (batch of 50 in the web UI). No API found for HitPaw, Media.io, Vmake, CapCut or Apowersoft.

### Cited Findings
- **Alibaba VIAPI EraseVideoSubtitles:** asynchronous API; failed calls are free; resource packs and QPS tiers are available. — [VIAPI billing](https://help.aliyun.com/zh/viapi/product-overview/billing-is-introduced-9); [API doc](https://help.aliyun.com/zh/viapi/developer-reference/api-t470ol)
- **Tencent MPS Smart Erase:** template-based API (`DescribeSmartEraseTemplates`, etc.); supports an erase window (begin_ms/end_ms) and fixed-area mode. — [Tencent API doc](https://www.tencentcloud.com/document/product/1041/73665); [Tencent doc 1041/73595](https://www.tencentcloud.com/document/product/1041/73595)
- **Tencent also offers "One-stop Video Translation Access"**, which may bundle subtitle erasure with translation. Its relevance was inferred from the title only. — [Tencent doc 1041/74090](https://www.tencentcloud.com/document/product/1041/74090)
- **GhostCut:** per-minute pay-as-you-go API; "automated batch removal of text/logos". — [JollyToday](https://jollytoday.com/subtitle-removal/remove--subtitles); [xpay.sh](https://www.xpay.sh/agent-ready-index/ghostcut/)
- **Wondershare UniConverter:** desktop multi-video (batch) subtitle removal; no API. — [Wondershare batch guide](https://videoconverter.wondershare.com/batch-tools/batch-subtitle-remover.html)
- **EraseSub:** "50 at Once" in the web UI. — [erasesub.com](https://erasesub.com/)
- **Runway:** has an API (credits at ~$0.01 each, 56-credit minimum per generation), but Remove from Video is capped at 5 seconds. — [AtlasCloud](https://www.atlascloud.ai/blog/tips/runway-aleph)

### Inferences
- Alibaba and Tencent international accounts require cloud signup, possibly KYC, and object-storage (OSS/COS) staging of the episodes. This is standard for those platforms, but the specifics were not confirmed here.
- The open-source **video-subtitle-remover (VSR)** (Apache-2.0, Nvidia GPU) is the self-hosted alternative. Another researcher likely covers it. — [VSR GitHub](https://github.com/YaoFANGUK/video-subtitle-remover/blob/main/README_en.md)

### Gaps
- No public SDK or quota details were confirmed for the Volcano Engine/BytePlus or GhostCut APIs, such as concurrency or max file size.

## Independent quality assessments (verified results vs. marketing)

### Takeaway
**No credible independent head-to-head benchmark of commercial subtitle removers was found.** Nearly all "best of 2026" articles are written by vendors (KreadoAI, Wondershare, Vmake, RecCloud/Apowersoft, CapCut) ranking their own product. Recurring, consistent caveats across sources: results degrade on **complex or moving backgrounds**, **dense subtitles**, and **decorative or thin fonts**; overlay- or patch-based tools leave **visible patches**. The only rigorous evaluation found is the academic **MFVSR benchmark**, which covers methods rather than commercial products, and its tables could not be read.

### Cited Findings
- KreadoAI's listicle ranks KreadoAI first ("outperformed all competitors… in our tests"). This is self-serving. It also says Unwatermark "struggles with detailed or moving backgrounds", Vmake has "limited performance on complex backgrounds", and GhostCut is "reliable for short and medium-length videos". — [KreadoAI](https://kreadoai.com/article/top-5-video-subtitle-remover-tools-for-2025)
- Wondershare's own guide names UniConverter its "Top Recommendation". This is self-serving. — [Wondershare](https://videoconverter.wondershare.com/more-tips/how-to-remove-subtitles-on-youtube.html)
- A blog claiming to benchmark 7 tools (sora2watermarkremover.net, itself a remover vendor) rates open-source **VSR Pro strongest on static subtitle areas** and says **AniEraser's overlay approach can leave visible patches** on complex backgrounds. The methodology could not be verified. — [sora2watermarkremover.net](https://sora2watermarkremover.net/blog/WM-094-AI-Video-Hardcoded-Subtitle-Removal-EN)
- Alibaba's own doc admits weak results on decorative and thin-stroke fonts, a vendor-acknowledged limitation. — [Alibaba VIAPI API doc](https://help.aliyun.com/zh/viapi/developer-reference/api-t470ol)
- A Middlebury localization course found **After Effects Content-Aware Fill gave "subpar results"** removing on-screen text (2019 version; may have improved). — [Middlebury course blog](https://sites.middlebury.edu/ttsai/category/courses/multilingual-dtp-and-a-v-localization)
- A write-up on a local, offline tool notes that the denser the subtitles and the busier the background, the harder the reconstruction. — [KongchangAI](https://kongchang.com/en/articles/local-deployment-ai-subtitle-removal-tool-free-offline-batch-erase-of-hard-subtitles-and-watermarks)
- **MFVSR: A Multi-Style and Fine-Grained Benchmark for Video Subtitle Removal**, an academic benchmark. Only the preview was available. — [deeplearn.org/arxiv](https://deeplearn.org/arxiv/846211/mfvsr:-a-multi-style-and-fine-grained-benchmark-for-video-subtitle-removal)
- Product Hunt and PeerPush host user reviews of a "Subtitle Remover" product. Content was not read. — [Product Hunt](https://www.producthunt.com/products/subtitle-remover/reviews); [PeerPush](https://peerpush.com/p/subtitle-remover)
- HitPaw "reviews" are largely written by competitors (Vmake, Wink, UniFab), so they are biased. — [Vmake's HitPaw review](https://vmake.ai/blog/hitpaw-watermark-remover-review); [wink.ai](https://wink.ai/blog/hitpaw-video-watermark-remover-review)

### Inferences
- In practice, quality has to be validated by a **bake-off on the user's own episodes**: one clip each of a static background, a moving camera, a busy texture, a face or hand crossing the subtitle band, and stylized or outlined fonts. Candidates: Alibaba standard vs. advanced (高级版), Tencent Smart Erase, GhostCut, and Volcano/BytePlus. Compare against Wan VACE and Seedance outputs.
- DiT- or diffusion-based erasers (Volcano Engine, Seedance, Wan VACE) should handle moving backgrounds better than classic propagation inpainting (STTN/LaMa-style, used in VSR and many cheap tools). Generative models risk hallucination and temporal flicker in exchange. This is an inference from model class, not from tests found here.

### Gaps
- No Reddit or YouTube independent comparison was located. Searches returned vendor pages only, and fetching was blocked.
- No measured metrics (PSNR, SSIM or user study) exist for any commercial product.

## Data privacy / content rights when uploading copyrighted episodes

### Takeaway
No subtitle-remover-specific privacy or terms analysis was found. Policies from adjacent video-AI tools range from deleting uploads immediately after processing to 30-day retention. The Chinese cloud APIs (Alibaba, Tencent, Volcano) process in their chosen region, and the international accounts allow Singapore or US regions. That needs checking against licence terms for the episodes.

### Cited Findings
- Adjacent tools' retention ranges: source deleted on completion with outputs kept ~7 days (a localization tool); VideoScribe deletes 48 h after processing; WeVideo and Narakeet keep 30 days; Zubtitle's licence ends when content is deleted. — [aivideotranslator privacy](https://aivideotranslator.pages.dev/legal/privacy); [Narakeet data security](https://www.narakeet.com/docs/data-security/); [WeVideo AI policy](https://support.wevideo.com/hc/en-us/articles/36107872563739); [Zubtitle privacy](https://zubtitle.com/privacy-policy)
- Alibaba international pricing lists Singapore and US-West regions alongside Mainland China. — [IMS billing intl](https://www.alibabacloud.com/help/zh/ims/intelligent-production-billing)

### Inferences
- Uploading copyrighted TV episodes to third-party SaaS creates (a) a **licence/contract question**: does the licence permit sending masters to subprocessors, possibly in China? and (b) a **retention/training question**. Enterprise cloud APIs (Alibaba, Tencent, BytePlus, fal) typically give clearer processing terms than consumer apps. Removing subtitles from content you do not own the rights to is itself a copyright/derivative-work issue in most jurisdictions. These are general inferences, not sourced.
- A self-hosted route (VSR, or Wan VACE on own GPUs) avoids third-party upload entirely.

### Gaps
- No actual terms were checked for GhostCut, HitPaw, Vmake, Media.io, Alibaba, Tencent or fal regarding retention, training use, or the cross-border region of processing. This should be verified before production use.
