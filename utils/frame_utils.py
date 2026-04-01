"""
utils/frame_utils.py
Helper functions for annotating OpenCV frames with recognition results.
"""

import cv2
import numpy as np


def draw_recognition_results(frame: np.ndarray, results: list[dict]) -> np.ndarray:
    """
    Draw bounding boxes and name labels on a BGR frame.

    Args:
        frame:   Original BGR frame from webcam.
        results: Output of RecognitionService.recognize_frame().

    Returns:
        Annotated frame (in-place modification + return).
    """
    for face in results:
        top, right, bottom, left = face["box"]
        name = face["name"]
        confidence = face["confidence"]

        # Green for known, red for unknown
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)

        # Bounding box
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

        # Label background
        label = f"{name}  {confidence:.0%}" if name != "Unknown" else "Unknown"
        (w, h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_DUPLEX, 0.65, 1)
        cv2.rectangle(frame, (left, bottom - h - 10), (left + w + 6, bottom), color, cv2.FILLED)

        # Label text
        cv2.putText(
            frame, label,
            (left + 3, bottom - 5),
            cv2.FONT_HERSHEY_DUPLEX, 0.65,
            (255, 255, 255), 1,
        )

    return frame


def resize_for_display(frame: np.ndarray, max_width: int = 1280) -> np.ndarray:
    """Downscale a frame for display if it exceeds max_width (preserves aspect ratio)."""
    h, w = frame.shape[:2]
    if w <= max_width:
        return frame
    scale = max_width / w
    return cv2.resize(frame, (max_width, int(h * scale)))
