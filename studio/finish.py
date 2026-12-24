"""Finishing: turn a raw 1024 picture into a game-ready one.

kind   what happens
sprite cut out with BiRefNet, trimmed, centred in a square (object fills 86%), 256 px (512 with big=True)
head   same, but centred on the picture's middle (a turret's turning point), not on the object
tile   made seamless (blended with a half-shifted copy), 256 px, no transparency
fx     kept on black (games draw effects with additive blending), squared, 256 px
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

from .config import CUTOUT_MODEL

MAX_SIDE = 4096  # textures must never be bigger than this
FILL = 0.86
_session = None


def cutout(img):
    """Remove the background with BiRefNet inside ComfyUI, on the graphics card (comfy.cutout). Falls back to removing
    the plain edge colour if that fails. (BiRefNet on the processor, via rembg, used 6-7 GB of RAM: 2026-11-14.)"""
    import os, tempfile
    from . import comfy
    try:
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, 'in.png')
            img.convert('RGB').save(src)
            comfy.start()  # after a restart every picture may already be drawn, so nothing has started ComfyUI yet
            return comfy.cutout(src)
    except Exception as e:  # noqa: BLE001
        print('  BiRefNet failed, using the colour cut-out:', str(e)[:300], flush=True)
    rgb = np.asarray(img.convert('RGB')).astype(np.int16)
    border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    close = np.abs(rgb - np.median(border, axis=0)).max(axis=2) < 38
    labels, _ = ndimage.label(close)
    edge = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))) - {0}
    alpha = np.where(np.isin(labels, list(edge)), 0, 255).astype(np.uint8)
    out = img.convert('RGBA')
    out.putalpha(Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8)))
    return out


def square(img, size, on_middle):
    a = np.asarray(img)[:, :, 3]
    ys, xs = np.nonzero(a > 16)
    if len(xs) == 0:
        return img.resize((size, size))
    h, w = a.shape
    if on_middle:
        cx, cy = w / 2, h / 2
        half = max(abs(xs - cx).max(), abs(ys - cy).max()) + 2
    else:
        cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
        half = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2 + 2
    half /= FILL
    box = (int(cx - half), int(cy - half), int(cx + half), int(cy + half))
    canvas = Image.new('RGBA', (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    canvas.paste(img.crop(box), (0, 0))
    return canvas.resize((size, size), Image.LANCZOS)


def seamless(img, size):
    a = np.asarray(img.convert('RGB')).astype(np.float32)
    h, w, _ = a.shape
    shifted = np.roll(np.roll(a, h // 2, axis=0), w // 2, axis=1)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.maximum(np.abs(xx / (w - 1) - 0.5), np.abs(yy / (h - 1) - 0.5)) * 2
    weight = np.clip((d - 0.55) / 0.45, 0, 1)[..., None] ** 1.5
    out = a * (1 - weight) + shifted * weight
    return Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


def finish(raw_path, kind, turn=0, big=False, size=None):
    """Returns (finished picture, the cut-out before squaring or None). The cut-out is what the checks look at."""
    img = Image.open(raw_path)
    size = min(size or (512 if big else 256), MAX_SIDE)
    if kind == 'tile':
        return seamless(img, size), None
    if kind == 'scene':  # a story illustration: kept whole, longest side at most 1600 px
        out = img.convert('RGB')
        out.thumbnail((1600, 1600), Image.LANCZOS)
        return out, None
    if kind == 'fx':
        return img.convert('RGB').resize((size, size), Image.LANCZOS), None
    cut = cutout(img)
    if turn:
        cut = cut.rotate(turn, resample=Image.BICUBIC, expand=True)
    return square(cut, size, kind == 'head'), cut
