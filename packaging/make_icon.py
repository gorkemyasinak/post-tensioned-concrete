"""Draw the ptconcrete program icon and write packaging/ptconcrete.ico (numpy only).

    python packaging/make_icon.py

The icon is a member in elevation with a draped tendon (anchors at the centroid, low points in
the spans, high point over the interior support). The .ico file is committed, so this script
only needs to be run when the design changes.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

import numpy as np

SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)
BLUE = np.array([37, 125, 224]) / 255
DEEP = np.array([22, 84, 168]) / 255
WHITE = np.array([1.0, 1.0, 1.0])


def _cover(dist, px):
    """Anti-aliased coverage of a shape from its signed distance (negative inside)."""
    return np.clip(0.5 - dist / px, 0.0, 1.0)


def draw(size: int) -> np.ndarray:
    """RGBA image (size x size x 4, uint8)."""
    n = size * 4                                     # supersampling
    px = 1.0 / n
    y, x = (np.mgrid[0:n, 0:n] + 0.5) * px
    # rounded square background with a vertical gradient
    r = 0.2
    qx, qy = np.abs(x - 0.5) - (0.5 - r), np.abs(y - 0.5) - (0.5 - r)
    d_bg = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    rgb = BLUE[None, None, :] * (1 - y[..., None]) + DEEP[None, None, :] * y[..., None]
    alpha = _cover(d_bg, px)

    def paint(colour, cover):
        nonlocal rgb
        rgb = rgb * (1 - cover[..., None]) + colour[None, None, :] * cover[..., None]

    # member (concrete) band
    x0, x1, top, bot = 0.13, 0.87, 0.33, 0.67
    d_band = np.maximum(np.maximum(x0 - x, x - x1), np.maximum(top - y, y - bot))
    paint(WHITE, 0.24 * _cover(d_band, px))
    # supports
    for xs, half in ((x0 + 0.02, 0.035), (0.5, 0.05), (x1 - 0.02, 0.035)):
        d_sup = np.maximum(np.abs(x - xs) - half, np.maximum(bot + 0.02 - y, y - (bot + 0.09)))
        paint(WHITE, 0.55 * _cover(d_sup, px))
    # tendon: anchors at the centroid, low points in the spans, high point over the support
    t = np.clip((x - x0) / (x1 - x0), 0.0, 1.0)
    k = 0.085                                        # drape scale
    f = np.cos(4 * np.pi * t) - 0.5 * np.cos(2 * np.pi * t) - 0.5      # 0, -1.5, +1, -1.5, 0
    slope = (-4 * np.pi * np.sin(4 * np.pi * t) + np.pi * np.sin(2 * np.pi * t)) * k / (x1 - x0)
    yc = 0.5 - 0.02 - k * f
    half = 0.034 if size >= 32 else 0.045            # thicker line on small icons
    d_tendon = np.abs(y - yc) / np.sqrt(1 + slope ** 2) - half
    d_tendon = np.maximum(d_tendon, np.maximum(x0 - x, x - x1))
    paint(WHITE, _cover(d_tendon, px))

    rgba = np.concatenate([rgb, alpha[..., None]], axis=2)
    rgba = rgba.reshape(size, 4, size, 4, 4).mean(axis=(1, 3))       # downsample
    return np.clip(np.round(rgba * 255), 0, 255).astype(np.uint8)


def png_bytes(rgba: np.ndarray) -> bytes:
    h, w, _ = rgba.shape

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + rgba[row].tobytes() for row in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def dib_bytes(rgba: np.ndarray) -> bytes:
    """32-bit icon bitmap (BGRA, bottom-up) followed by an empty AND mask."""
    h, w, _ = rgba.shape
    header = struct.pack("<IiiHHIIiiII", 40, w, 2 * h, 1, 32, 0, 0, 0, 0, 0, 0)
    pixels = rgba[::-1, :, [2, 1, 0, 3]].tobytes()
    mask = b"\x00" * (((w + 31) // 32) * 4 * h)
    return header + pixels + mask


def ico_bytes(sizes=SIZES) -> bytes:
    images = [(s, png_bytes(draw(s)) if s >= 256 else dib_bytes(draw(s))) for s in sizes]
    out = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    for s, data in images:
        out += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    return out + b"".join(data for _, data in images)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    (here / "ptconcrete.ico").write_bytes(ico_bytes())
    print(f"written {here / 'ptconcrete.ico'}")
