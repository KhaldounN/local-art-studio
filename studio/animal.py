"""The "right animal?" check (owner's request, 2026-11-19, Backyard): after the cut-out, CLIP (OpenAI, MIT licence;
the ONNX copy from huggingface.co/Xenova/clip-vit-base-patch32, in models/clip) compares the picture with short
phrases and says which fits best. A picture whose best match is not the expected animal, or that looks like a
person, fails and is redrawn like any other failed check.

Runs on the processor with onnxruntime (~0.1-0.3 s a picture); the phrases' text side is worked out once.
Use in a request: "checks": {"animal": "raccoon"} (on the request or on one item).
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(HERE, 'models', 'clip')
# what we tell apart: the four factions' animals, and the usual wrong answers the image models give
ANIMALS = ['raccoon', 'squirrel', 'cat', 'rat']
DISTRACTORS = ['human soldier', 'man', 'dog', 'mouse', 'bear', 'fox', 'rabbit', 'robot', 'vehicle']
SAME = {'rat': {'rat', 'mouse'}}  # CLIP mixes rats and mice: for a rat, "mouse" counts as right
TEMPLATE = 'a 3D render of a {} wearing armour and holding a weapon'
HUMAN_MAX = 0.35  # "human soldier" + "man" together above this = looks like a person

_vision = None
_text_emb = None
_labels = ANIMALS + DISTRACTORS


def _load():
    global _vision, _text_emb
    if _vision is not None:
        return
    import onnxruntime as ort
    from tokenizers import Tokenizer
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2  # leave the processor to the rest of the PC
    _vision = ort.InferenceSession(os.path.join(MODEL, 'vision_model_quantized.onnx'), opts, providers=['CPUExecutionProvider'])
    text = ort.InferenceSession(os.path.join(MODEL, 'text_model_quantized.onnx'), opts, providers=['CPUExecutionProvider'])
    tok = Tokenizer.from_file(os.path.join(MODEL, 'tokenizer.json'))
    tok.enable_padding(length=77, pad_id=49407)
    tok.enable_truncation(77)
    enc = tok.encode_batch([TEMPLATE.format(l) for l in _labels])
    ids = np.array([e.ids for e in enc], dtype=np.int64)
    feeds = {'input_ids': ids}
    if 'attention_mask' in [i.name for i in text.get_inputs()]:
        feeds['attention_mask'] = np.array([e.attention_mask for e in enc], dtype=np.int64)
    out = dict(zip([o.name for o in text.get_outputs()], text.run(None, feeds)))
    emb = out['text_embeds']
    _text_emb = emb / np.linalg.norm(emb, axis=1, keepdims=True)


def _pixels(img: Image.Image) -> np.ndarray:
    """CLIP's own preparation: on white, shortest side 224 (bicubic), centre crop 224, normalised."""
    if img.mode == 'RGBA':
        bg = Image.new('RGB', img.size, 'white')
        bg.paste(img, mask=img.split()[3])
        img = bg
    img = img.convert('RGB')
    w, h = img.size
    s = 224 / min(w, h)
    img = img.resize((max(224, round(w * s)), max(224, round(h * s))), Image.BICUBIC)
    w, h = img.size
    l, t = (w - 224) // 2, (h - 224) // 2
    a = np.asarray(img.crop((l, t, l + 224, t + 224)), dtype=np.float32) / 255.0
    a = (a - np.array([0.48145466, 0.4578275, 0.40821073], dtype=np.float32)) / np.array([0.26862954, 0.26130258, 0.27577711], dtype=np.float32)
    return a.transpose(2, 0, 1)[None]


def scores(img: Image.Image) -> dict:
    """How well the picture fits each phrase (they add up to 1)."""
    _load()
    out = dict(zip([o.name for o in _vision.get_outputs()], _vision.run(None, {'pixel_values': _pixels(img)})))
    e = out['image_embeds'][0]
    e = e / np.linalg.norm(e)
    logits = 100.0 * (_text_emb @ e)
    p = np.exp(logits - logits.max())
    p /= p.sum()
    return dict(zip(_labels, p.tolist()))


# Calibrated 2026-11-19 on round 1 (184 characters) and round 2's sample: real animals score high (rat 0.93,
# raccoon 0.73); a person drawn by mistake spreads thin (top score 0.19). MIN_CONF 0.25 caught the human soldiers
# and redraws 7 of 184 round-1 characters (dark gothic squirrels, odd rat kings).
MIN_CONF = 0.25
CLOSE = 0.6  # a near miss (the right animal at 60%+ of the top match) still passes: dark squirrels read as raccoons


def check(img: Image.Image, expected: str, machine: bool = False):
    """None when the picture shows the expected animal, else a short reason in plain words.
    machine=True (a vehicle or gun with a small crew): only checks that it doesn't show a person; the crew is too
    small for the animal test (calibrated on round 1: 36 of 40 good machines would have failed it)."""
    s = scores(img)
    human = s['human soldier'] + s['man']
    if human > HUMAN_MAX:
        return f'looks like a person, not a {expected} (person {human:.0%})'
    if machine:
        return None
    ok = SAME.get(expected, {expected})
    best = max(s, key=s.get)
    mine = max(s[a] for a in ok)
    if mine < MIN_CONF:
        return f'not clearly a {expected} ({mine:.0%}; best match: {best} {s[best]:.0%})'
    if best not in ok and mine < CLOSE * s[best]:
        return f'looks like a {best} ({s[best]:.0%}), not a {expected} ({mine:.0%})'
    return None
