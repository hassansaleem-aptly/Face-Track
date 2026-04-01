"""
tests/unit/test_recognition_service.py
Unit tests for the RecognitionService.
Run with:  pytest tests/unit/test_recognition_service.py -v
"""

import numpy as np
import pytest
from unittest.mock import patch, MagicMock

from services.recognition_service import RecognitionService


@pytest.fixture
def svc(tmp_path):
    """Return a RecognitionService pointed at a temp directory."""
    with patch("services.recognition_service.settings") as mock_cfg:
        mock_cfg.TRAINING_IMAGES_DIR = str(tmp_path)
        mock_cfg.RECOGNITION_THRESHOLD = 0.50
        service = RecognitionService()
    return service


def test_load_known_faces_empty_dir(svc):
    """Should return 0 and not crash on an empty images directory."""
    count = svc.load_known_faces()
    assert count == 0
    assert svc._known_encodings == []
    assert svc._known_names == []


def test_recognize_frame_no_faces_loaded(svc):
    """Should return empty list when no faces are loaded."""
    blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    results = svc.recognize_frame(blank_frame)
    assert results == []


def test_match_below_threshold(svc):
    """_match() should return 'Unknown' when distance exceeds threshold."""
    # Inject a fake known encoding
    fake_encoding = np.zeros(128)
    svc._known_encodings = [fake_encoding]
    svc._known_names = ["alice"]

    # Query with a very different encoding (distance will be ~1.0)
    query = np.ones(128)

    with patch("services.recognition_service.face_recognition.face_distance") as mock_dist:
        mock_dist.return_value = np.array([0.99])  # above threshold
        name, confidence = svc._match(query)

    assert name == "Unknown"
    assert confidence == 0.0


def test_match_above_threshold(svc):
    """_match() should return the correct name when distance is below threshold."""
    fake_encoding = np.zeros(128)
    svc._known_encodings = [fake_encoding]
    svc._known_names = ["hassan"]

    query = np.zeros(128)

    with patch("services.recognition_service.face_recognition.face_distance") as mock_dist:
        mock_dist.return_value = np.array([0.30])  # below threshold → match
        name, confidence = svc._match(query)

    assert name == "hassan"
    assert confidence == pytest.approx(0.70, abs=0.01)


def test_register_face_no_face_detected(svc):
    """register_face() should return False when no face is in the frame."""
    blank = np.zeros((100, 100, 3), dtype=np.uint8)

    with patch("services.recognition_service.face_recognition.face_encodings") as mock_enc:
        mock_enc.return_value = []  # no face found
        result = svc.register_face("test_person", blank)

    assert result is False
