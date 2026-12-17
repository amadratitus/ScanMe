"""Offline verification of raster QR images."""
from PIL import Image


def require_decoder():
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise ValueError('Install requirements.txt to enable decoding.') from exc
    return cv2, np


def decode(path):
    cv2, np = require_decoder()
    with Image.open(path) as image:
        pixels = np.asarray(image.convert('L'))
    # Retry at common scanner resolutions without changing the saved image.
    candidates = [pixels]
    h, w = pixels.shape
    for target in (1200, 900, 640, 480, 320, 1600):
        ratio = target / max(h, w)
        candidates.append(cv2.resize(pixels, (max(1, round(w*ratio)), max(1, round(h*ratio))),
                                     interpolation=cv2.INTER_AREA if ratio < 1 else cv2.INTER_CUBIC))
    for candidate in candidates:
        try:
            data, _, _ = cv2.QRCodeDetector().detectAndDecode(candidate)
        except (cv2.error, UnicodeError):
            continue
        if data:
            return data
    raise ValueError('No readable QR code found. Try the classic preset or a larger image.')


def verify(path, expected):
    if decode(path) != expected:
        raise ValueError('Decoded payload does not match expected payload.')
