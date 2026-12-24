"""Automatic quality checks, run on every picture before it reaches the results page. A picture that fails is redrawn with
a new seed (up to `retries` times); the failed drafts go to the project's rejected/ folder, never deleted.

Each check returns None (fine) or a short reason in plain words.
"""
import numpy as np
from scipy import ndimage

from .finish import MAX_SIDE


def blank(raw):
    a = np.asarray(raw.convert('RGB')).astype(np.float32)
    return 'blank or nearly one colour' if a.std() < 10 else None


def too_big(img):
    return f'bigger than {MAX_SIDE} px' if max(img.size) > MAX_SIDE else None


def coverage(cut, low=0.02, high=0.80):
    """The cut-out object should fill some of the picture, but not all of it (= the background wasn't removed)."""
    a = np.asarray(cut)[:, :, 3] > 64
    share = a.mean()
    if share < low:
        return 'almost nothing left after the cut-out'
    if share > high:
        return 'the background was not removed (the object fills the whole picture)'
    return None


def cropped(cut, share=0.12):
    """The object runs off the edge of the picture on two or more sides = cut off."""
    a = np.asarray(cut)[:, :, 3] > 64
    sides = sum(edge.mean() > share for edge in (a[0], a[-1], a[:, 0], a[:, -1]))
    return 'cut off at the edges' if sides >= 2 else None


def several(cut, max_parts=3):
    """Many separate big pieces = a scattered group instead of one object."""
    a = np.asarray(cut)[:, :, 3] > 64
    labels, n = ndimage.label(a)
    if n < 2:
        return None
    sizes = np.sort(ndimage.sum(a, labels, range(1, n + 1)))[::-1]
    big = (sizes > sizes[0] * 0.15).sum()
    return f'{big} separate objects instead of one' if big > max_parts else None


def colour(img, avoid=None, near=60):
    """`avoid`: average colours this picture must not be close to, e.g. [[20, 31, 55]] for 'no navy' on desert tiles."""
    if not avoid:
        return None
    rgb = np.asarray(img.convert('RGB')).astype(np.float32).reshape(-1, 3)
    mean = rgb.mean(axis=0)
    for c in avoid:
        if np.linalg.norm(mean - np.array(c, dtype=np.float32)) < near:
            return f'average colour {tuple(int(v) for v in mean)} is too close to {tuple(c)}'
    return None


def run(kind, raw, finished, cut, rules=None):
    """All checks that suit this kind of picture. `rules` (from the project or the request) can switch checks off
    ({"several": false}) or tune them ({"avoid_colours": [[20,31,55]], "max_parts": 2}).
    {"animal": "raccoon"} checks the picture shows that animal (add "machine": true for vehicles with a small crew)."""
    rules = rules or {}
    found = [blank(raw), too_big(finished), colour(raw if kind == 'tile' else finished.convert('RGB'),
                                                    rules.get('avoid_colours'))]
    if cut is not None:
        if rules.get('coverage', True):
            found.append(coverage(cut))
        if rules.get('cropped', True) and kind != 'head':
            found.append(cropped(cut))
        if rules.get('several', True):
            found.append(several(cut, rules.get('max_parts', 3)))
    if rules.get('animal'):
        # "is it the right animal?" (Backyard, 2026-11-19): CLIP on the finished cut-out; see animal.py
        from . import animal
        try:
            found.append(animal.check(finished, rules['animal'], machine=bool(rules.get('machine'))))
        except Exception as e:  # a broken check must never stop the drawing
            found.append(None)
            print('animal check unavailable:', e)
    return [f for f in found if f]
