"""Reconocimiento facial con face_recognition (preferido) u OpenCV + hash SHA-256."""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass

import numpy as np
from PIL import Image

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None

try:
    import face_recognition
except ImportError:  # pragma: no cover
    face_recognition = None


@dataclass
class FaceScan:
    encoding: list[float] | None
    image_hash: str
    face_found: bool
    backend: str


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _to_rgb_array(image_bytes: bytes) -> np.ndarray:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return np.array(image)


def _opencv_face_crop(rgb: np.ndarray) -> np.ndarray | None:
    if cv2 is None:
        return None
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    pad = int(0.15 * w)
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(rgb.shape[1], x + w + pad), min(rgb.shape[0], y + h + pad)
    return rgb[y0:y1, x0:x1]


def analyze_image(image_bytes: bytes) -> FaceScan:
    image_hash = sha256_bytes(image_bytes)
    rgb = _to_rgb_array(image_bytes)

    if face_recognition is not None:
        encodings = face_recognition.face_encodings(rgb)
        if encodings:
            return FaceScan(
                encoding=encodings[0].tolist(),
                image_hash=image_hash,
                face_found=True,
                backend="face_recognition",
            )

    crop = _opencv_face_crop(rgb)
    if crop is not None:
        crop_bytes = cv2.imencode(".jpg", cv2.cvtColor(crop, cv2.COLOR_RGB2BGR))[1].tobytes()
        return FaceScan(
            encoding=None,
            image_hash=sha256_bytes(crop_bytes),
            face_found=True,
            backend="opencv",
        )

    return FaceScan(encoding=None, image_hash=image_hash, face_found=False, backend="none")


def encodings_match(known: list[float], unknown: list[float], tolerance: float = 0.5) -> bool:
    if face_recognition is None:
        return False
    distance = face_recognition.face_distance(
        [np.array(known, dtype=float)], np.array(unknown, dtype=float)
    )[0]
    return bool(distance <= tolerance)


def identify_user(image_bytes: bytes):
    """Devuelve (user, scan) o (None, scan)."""
    from .models import FaceImage, Profile

    scan = analyze_image(image_bytes)
    if not scan.face_found:
        return None, scan

    if scan.encoding:
        for profile in Profile.objects.exclude(face_encoding=None).select_related("user"):
            if encodings_match(profile.face_encoding, scan.encoding):
                return profile.user, scan

    exact = FaceImage.objects.filter(image_hash=scan.image_hash).select_related("user").first()
    if exact:
        return exact.user, scan

    # OpenCV fallback: coincidencia exacta de hash de recorte ya cubierta.
    # Si no hay encoding, no arriesgamos un falso positivo.
    return None, scan
