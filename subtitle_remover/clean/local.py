"""Local OpenCV inpainting provider — free, offline, no API key.

Per-frame Telea inpainting of the masked region. Quality is far below the
generative providers (no temporal reconstruction: static backgrounds look
fine, moving backgrounds smear), but it makes the whole pipeline runnable
end-to-end for tests, previews and cost-free dry runs.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from .base import CleanRequest, CleaningProvider, ProviderError


class LocalInpaintProvider(CleaningProvider):
    name = "local"
    max_clip_seconds = 60.0   # no API limit; keep segments reasonable
    max_width = 10_000        # works at native resolution
    max_height = 10_000
    needs_mask = True

    def clean(self, request: CleanRequest) -> Path:
        if request.mask_video is None:
            raise ProviderError("local provider requires a mask video")

        cap = cv2.VideoCapture(str(request.clip))
        mcap = cv2.VideoCapture(str(request.mask_video))
        if not cap.isOpened():
            raise ProviderError(f"cannot open clip {request.clip}")

        fps = cap.get(cv2.CAP_PROP_FPS) or request.fps
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        out_path = request.workdir / "cleaned_raw.mp4"
        writer = cv2.VideoWriter(
            str(out_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h)
        )

        mask_frame = None
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            mok, m = mcap.read()
            if mok:
                mask_frame = cv2.cvtColor(m, cv2.COLOR_BGR2GRAY)
                mask_frame = cv2.resize(mask_frame, (w, h))
                _, mask_frame = cv2.threshold(
                    mask_frame, 32, 255, cv2.THRESH_BINARY
                )
            if mask_frame is None:
                writer.write(frame)
                continue
            cleaned = cv2.inpaint(
                frame, mask_frame.astype(np.uint8), 7, cv2.INPAINT_TELEA
            )
            writer.write(cleaned)

        cap.release()
        mcap.release()
        writer.release()
        return out_path
