"""Stage 1 — subtitle timing detection (no OCR involved).

Frame-by-frame OCR is a bad change detector: confidence and text output
jitter even when the pixels are static, which is the classic cause of flaky
in/out timestamps. Instead we:

1. Crop every frame to the subtitle band (default: bottom 30%).
2. Build a "text pixel" mask: bright pixels adjacent to dark pixels
   (subtitle text is bright with a dark outline/shadow), minus long
   straight structures (scene edges), keeping only character-shaped
   connected components.
3. Track the text-pixel count over time with hysteresis (separate on/off
   thresholds) to segment the timeline into subtitle events.
4. Split events when the text mask changes shape drastically while staying
   "on" (subtitle A replaced by subtitle B with no gap).
5. Reject events shorter than `min_duration` (flashes, sparkles).

The per-event accumulated text mask is kept — stage 2 turns it into a
stable box/mask for inpainting.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class TimingConfig:
    band_top: float = 0.68        # subtitle band starts at this frame fraction
    band_bottom: float = 1.0
    band_left: float = 0.05
    band_right: float = 0.95
    detect_width: int = 640       # band is resized to this width for speed
    brightness_min: int = 180     # text pixels are at least this bright
    dark_max: int = 80            # ...and adjacent to pixels this dark
    outline_radius: int = 7       # "adjacent" = within this many pixels
    on_ratio: float = 0.004       # text-pixel ratio to switch ON
    off_ratio: float = 0.002      # ...and to switch OFF (hysteresis)
    min_duration: float = 0.25    # discard shorter events
    max_gap: float = 0.12         # bridge dropouts shorter than this
    change_iou: float = 0.25      # split event when mask IoU drops below
    sample_stride: int = 1        # analyze every Nth frame
    stability: int = 3            # pixels must persist over N samples


@dataclass
class RawEvent:
    """Event in band coordinates, before box refinement."""

    start: float
    end: float
    band_mask: np.ndarray         # accumulated text mask (band-resolution)
    peak_ratio: float


def text_pixel_mask(band_bgr: np.ndarray, cfg: TimingConfig) -> np.ndarray:
    """Binary mask of likely subtitle pixels in the band crop.

    Text = bright strokes with a dark outline/shadow. Long straight
    structures (scene edges, panel borders) are removed, then only
    character-shaped connected components are kept — this is what keeps
    bright scenery from reading as text.
    """
    gray = cv2.cvtColor(band_bgr, cv2.COLOR_BGR2GRAY)
    bh, bw = gray.shape
    bright = (gray >= cfg.brightness_min).astype(np.uint8)
    dark = (gray <= cfg.dark_max).astype(np.uint8)
    r = cfg.outline_radius
    near_dark = cv2.dilate(
        dark, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))
    )
    raw = bright & near_dark

    # Remove long straight structures: text has no unbroken long lines.
    vk = cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(9, int(0.35 * bh))))
    hk = cv2.getStructuringElement(cv2.MORPH_RECT, (51, 1))
    raw = raw & ~cv2.morphologyEx(raw, cv2.MORPH_OPEN, vk)
    raw = raw & ~cv2.morphologyEx(raw, cv2.MORPH_OPEN, hk)

    # Connect characters into words, then keep char/line-shaped components.
    closed = cv2.morphologyEx(
        raw, cv2.MORPH_CLOSE,
        cv2.getStructuringElement(cv2.MORPH_RECT, (9, 3)),
    )
    n, labels, stats, _ = cv2.connectedComponentsWithStats(closed, connectivity=8)
    keep = np.zeros_like(closed)
    for i in range(1, n):
        _x, _y, w, h, area = stats[i]
        if h < 4 or h > 0.6 * bh:      # not character-height
            continue
        if w > 0.95 * bw:               # full-width structure
            continue
        if area / (w * h) < 0.10:       # too sparse to be text
            continue
        keep[labels == i] = 1
    return raw * keep


def _mask_iou(a: np.ndarray, b: np.ndarray) -> float:
    inter = np.logical_and(a, b).sum()
    union = np.logical_or(a, b).sum()
    return float(inter) / float(union) if union else 1.0


def detect_events(video_path: str, cfg: TimingConfig | None = None,
                  progress: bool = False) -> list[RawEvent]:
    from collections import deque

    cfg = cfg or TimingConfig()
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    # Subtitles are static; scenery moves. Requiring pixels to persist
    # across `stability` consecutive samples suppresses moving content.
    recent: deque[np.ndarray] = deque(maxlen=max(1, cfg.stability))
    backdate = (max(1, cfg.stability) - 1) * cfg.sample_stride / fps

    events: list[RawEvent] = []
    state_on = False
    ev_start = 0.0
    ev_masks: np.ndarray | None = None
    ev_peak = 0.0
    ref_mask: np.ndarray | None = None
    last_on_t = 0.0

    frame_idx = -1
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_idx += 1
        if frame_idx % cfg.sample_stride:
            continue
        t = frame_idx / fps

        h, w = frame.shape[:2]
        band = frame[
            int(h * cfg.band_top): int(h * cfg.band_bottom),
            int(w * cfg.band_left): int(w * cfg.band_right),
        ]
        scale = cfg.detect_width / band.shape[1]
        band = cv2.resize(
            band, (cfg.detect_width, max(1, int(band.shape[0] * scale)))
        )
        frame_mask = text_pixel_mask(band, cfg)
        recent.append(frame_mask)
        if len(recent) == recent.maxlen:
            mask = recent[0]
            for m in list(recent)[1:]:
                mask = mask & m
        else:
            mask = np.zeros_like(frame_mask)
        ratio = float(mask.sum()) / mask.size

        if progress and frame_idx % 500 == 0 and total:
            print(f"\r  detect: {100 * frame_idx / total:5.1f}%", end="")

        if not state_on:
            if ratio >= cfg.on_ratio:
                state_on = True
                # The stability window sees text only after it has been on
                # screen for (stability-1) samples — credit them back.
                ev_start = max(0.0, t - backdate)
                ev_masks = mask.astype(np.uint16)
                ev_peak = ratio
                ref_mask = mask
                last_on_t = t
        else:
            if ratio >= cfg.off_ratio:
                # Still on. Detect subtitle-to-subtitle replacement.
                if ref_mask is not None and ratio >= cfg.on_ratio:
                    iou = _mask_iou(ev_masks > 0, mask > 0)
                    if iou < cfg.change_iou and (t - ev_start) >= cfg.min_duration:
                        events.append(
                            RawEvent(ev_start, t, (ev_masks > 0).astype(np.uint8), ev_peak)
                        )
                        ev_start = t
                        ev_masks = mask.astype(np.uint16)
                        ev_peak = ratio
                    else:
                        ev_masks += mask
                        ev_peak = max(ev_peak, ratio)
                else:
                    ev_masks += mask
                last_on_t = t
            elif t - last_on_t > cfg.max_gap:
                state_on = False
                if last_on_t - ev_start >= cfg.min_duration:
                    events.append(
                        RawEvent(ev_start, last_on_t + 1.0 / fps,
                                 (ev_masks > 0).astype(np.uint8), ev_peak)
                    )
                ev_masks, ref_mask = None, None

    if state_on and ev_masks is not None and last_on_t - ev_start >= cfg.min_duration:
        events.append(
            RawEvent(ev_start, last_on_t + 1.0 / fps,
                     (ev_masks > 0).astype(np.uint8), ev_peak)
        )
    cap.release()
    if progress:
        print("\r  detect: 100.0%")
    return events
