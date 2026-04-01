"""
services/recognition_service.py

FaceTrack's core recognition engine.

Responsibilities
────────────────
1. Encode reference images into 128-D face embeddings (one-time per person).
2. Compare a live webcam frame against all known embeddings.
3. Return the best match (name + confidence) or "Unknown".

Design decisions
────────────────
- Embeddings are cached in memory so we don't re-encode on every frame.
- The cache is invalidated / refreshed whenever a new person is registered.
- All heavy work happens in this service; routers stay thin.
"""

import os
import logging
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import face_recognition

from core.config import settings

logger = logging.getLogger(__name__)


class RecognitionService:
    """
    Manages face encodings and runs real-time recognition.

    Usage
    -----
        svc = RecognitionService()
        svc.load_known_faces()          # call once, or after adding a new person
        result = svc.recognize_frame(bgr_frame)
    """

    def __init__(self):
        self._known_encodings: list[np.ndarray] = []
        self._known_names: list[str] = []
        self._images_dir = Path(settings.TRAINING_IMAGES_DIR)
        self._images_dir.mkdir(parents=True, exist_ok=True)

    # ── Public API ────────────────────────────────────────────────────────

    def load_known_faces(self) -> int:
        """
        Scan the training-images directory, encode every face found,
        and cache the results.  Returns the number of identities loaded.
        """
        self._known_encodings.clear()
        self._known_names.clear()

        image_paths = list(self._images_dir.glob("*.[pjJP][nNpP][gGgG]"))  # png / jpg / JPG

        for img_path in image_paths:
            person_name = img_path.stem          # filename (without extension) = person ID
            bgr = cv2.imread(str(img_path))
            if bgr is None:
                logger.warning("Could not read image: %s – skipping.", img_path)
                continue

            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            encodings = face_recognition.face_encodings(rgb)

            if not encodings:
                logger.warning("No face detected in %s – skipping.", img_path.name)
                continue

            # Use the first (and hopefully only) face in the reference image
            self._known_encodings.append(encodings[0])
            self._known_names.append(person_name)

        logger.info("Loaded %d face(s) from %s", len(self._known_names), self._images_dir)
        return len(self._known_names)

    def recognize_frame(self, bgr_frame: np.ndarray) -> list[dict]:
        """
        Detect and identify all faces in a single BGR frame.

        Returns a list of dicts:
            {
                "name":       str,    # person_id or "Unknown"
                "confidence": float,  # 0.0–1.0  (1 = perfect match)
                "box":        tuple,  # (top, right, bottom, left) in original scale
            }
        """
        if not self._known_encodings:
            logger.warning("No known faces loaded – call load_known_faces() first.")
            return []

        # Downscale for speed (quarter resolution), then detect
        small = cv2.resize(bgr_frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        results = []
        for encoding, location in zip(face_encodings, face_locations):
            name, confidence = self._match(encoding)

            # Scale box back to original resolution
            top, right, bottom, left = [coord * 4 for coord in location]

            results.append(
                {"name": name, "confidence": round(confidence, 3), "box": (top, right, bottom, left)}
            )

        return results

    def register_face(self, person_id: str, bgr_frame: np.ndarray) -> bool:
        """
        Save a face image for *person_id* and refresh the in-memory cache.
        Returns True on success, False if no face was detected in the frame.
        """
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        if not face_recognition.face_encodings(rgb):
            logger.warning("No face detected in registration frame for %s.", person_id)
            return False

        save_path = self._images_dir / f"{person_id}.png"
        cv2.imwrite(str(save_path), bgr_frame)
        logger.info("Saved reference image for %s → %s", person_id, save_path)

        # Refresh cache so the new person is immediately recognisable
        self.load_known_faces()
        return True

    def delete_face(self, person_id: str) -> bool:
        """Remove a person's reference image and refresh cache."""
        img_path = self._images_dir / f"{person_id}.png"
        if img_path.exists():
            img_path.unlink()
            self.load_known_faces()
            return True
        return False

    # ── Internal helpers ──────────────────────────────────────────────────

    def _match(self, encoding: np.ndarray) -> tuple[str, float]:
        """
        Compare *encoding* against all known faces.
        Returns (name, confidence) where confidence = 1 - face_distance.
        """
        distances = face_recognition.face_distance(self._known_encodings, encoding)
        best_idx = int(np.argmin(distances))
        best_dist = float(distances[best_idx])

        if best_dist < settings.RECOGNITION_THRESHOLD:
            name = self._known_names[best_idx]
            confidence = 1.0 - best_dist
        else:
            name = "Unknown"
            confidence = 0.0

        return name, confidence


# Module-level singleton – import this in routers / services
recognition_service = RecognitionService()
