"""Optional offline verification of raster QR images."""
from PIL import Image


def decode(path):
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise ValueError('Install requirements-verify.txt to enable decoding.') from exc
    with Image.open(path) as image:
        pixels = np.asarray(image.convert('RGB'))
    try:
        data, _, _ = cv2.QRCodeDetector().detectAndDecode(pixels)
    except (cv2.error, UnicodeError) as exc:
        raise ValueError('QR decoding failed.') from exc
    if not data:
        raise ValueError('No readable QR code found.')
    return data


def verify(path, expected):
    if decode(path) != expected:
        raise ValueError('Decoded payload does not match expected payload.')
