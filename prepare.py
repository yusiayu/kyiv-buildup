from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

BASE = Path(__file__).parent
MAX_CLOUD = 2.0
MAX_EMPTY = 0.5
TARGET_SIZE = {"borshchahivka": (840, 504)}


def inner_box(empty):
    top, left = 0, 0
    bottom, right = empty.shape
    while True:
        old = (top, left, bottom, right)
        if empty[top, left:right].any():
            top += 1
        if empty[bottom - 1, left:right].any():
            bottom -= 1
        if empty[top:bottom, left].any():
            left += 1
        if empty[top:bottom, right - 1].any():
            right -= 1
        if (top, left, bottom, right) == old:
            return left, top, right, bottom


def prepare_zone(zone):
    raw = BASE / "data" / "raw" / zone
    out = BASE / "data" / "prepared" / zone
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()

    paths = sorted(p for p in raw.glob("*.png") if not p.stem.endswith("_urban"))
    size = TARGET_SIZE.get(zone) or Image.open(paths[0]).size
    images = {p.stem: Image.open(p).convert("RGB").resize(size) for p in paths}

    empty = np.mean([np.array(img).max(axis=2) <= 3 for img in images.values()], axis=0) >= 0.5
    box = inner_box(empty)
    print(f"size {size}, crop box {box}")

    meta = pd.read_csv(BASE / "metadata.csv", dtype=str)
    for date, img in images.items():
        img = img.crop(box)
        arr = np.array(img)
        low, high = arr.min(axis=2), arr.max(axis=2)
        cloud = 100 * ((low >= 200) & (high - low <= 25)).mean()
        blank = 100 * (high <= 3).mean()

        reason = ""
        if cloud > MAX_CLOUD:
            reason = f"clouds {cloud:.1f}%"
        elif blank > MAX_EMPTY:
            reason = f"empty pixels {blank:.1f}%"
        status = "rejected" if reason else "kept"
        print(f"{date}: {status:8} cloud {cloud:.2f}%  empty {blank:.2f}%  {reason}")

        if status == "kept":
            img.save(out / f"{date}.png")
            urban = raw / f"{date}_urban.png"
            if urban.exists():
                Image.open(urban).convert("RGB").resize(size).crop(box).save(out / f"{date}_urban.png")

        row = ((meta["zone"] == zone) & (meta["date"] == date)
               & ~meta["layer"].fillna("").str.contains("urban", case=False))
        if not row.any():
            print(f"  {date}: no row in metadata.csv")
        meta.loc[row, ["cloud_frame_pct", "empty_frame_pct", "status", "reason"]] = [
            f"{cloud:.2f}", f"{blank:.2f}", status, reason]

    meta.to_csv(BASE / "metadata.csv", index=False)
