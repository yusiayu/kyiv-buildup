from pathlib import Path

import cv2
import numpy as np
from skimage.exposure import match_histograms

DATA = Path(__file__).resolve().parent / "data"
PIXEL_SIZE_M = 10


def load_zone(zone, folder="prepared", urban=False):
    zone_dir = DATA / folder / zone
    if not zone_dir.is_dir():
        raise FileNotFoundError(f"no folder: {zone_dir}")

    pairs = []
    for path in sorted(zone_dir.glob("*.png")):
        if path.stem.endswith("_urban") != urban:
            continue
        img = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError(f"cannot read: {path}")
        pairs.append((path.stem.removesuffix("_urban"), img))

    if not pairs:
        raise FileNotFoundError(f"no png in {zone_dir}")
    if len({img.shape for _, img in pairs}) > 1:
        raise ValueError(f"{zone}: mixed sizes")
    return pairs


def harmonize(zone, ref_year="2024"):
    ref = next((img for d, img in zone if d.startswith(str(ref_year))), None)
    if ref is None:
        raise ValueError(f"no snap for {ref_year}")
    return [(d, np.clip(match_histograms(img, ref, channel_axis=-1), 0, 255).astype(np.uint8))
            for d, img in zone]


def _clean(mask, k):
    kernel = np.ones((k, k), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    return cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)


def built_mask(bgr, k=5):
    hsv = cv2.cvtColor(cv2.medianBlur(bgr, 5), cv2.COLOR_BGR2HSV)
    grey = cv2.inRange(hsv, (0, 0, 90), (179, 60, 220))
    red1 = cv2.inRange(hsv, (0, 70, 70), (15, 255, 255))
    red2 = cv2.inRange(hsv, (165, 70, 70), (179, 255, 255))
    return _clean(grey | red1 | red2, k)


def green_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    return _clean(cv2.inRange(hsv, (32, 35, 25), (90, 255, 255)), 3)


def px_to_km2(n_pixels, pixel_size_m=PIXEL_SIZE_M):
    return n_pixels * pixel_size_m ** 2 / 1_000_000
