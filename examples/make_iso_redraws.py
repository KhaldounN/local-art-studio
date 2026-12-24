"""Redraws after the owner's "check the art" review of look 61 (2026-11-15, a review of the pictures, owner's standing OK:
"if you notice anything that need to be redrawn, go ahead and do it").

What failed in look 61 (and 62-64):
  - the ARC was never a hexagon and never had its six empty gun mounts (all 4 designs are square)
  - Flak and Artillery bases came with a gun drawn on, though asked for an empty mount (their barrel must turn in game)
  - 7 creature sheets don't split into 5 separate views: Strider, Mender, Brood, Colossus (4 views), Hornet, Ravager,
    Wyvern (views overlap: wings and blades touch)

Same rules as make_iso_art.py (LOOK, ANGLE, palette); the shape is now said FIRST and in positive words (FLUX.2 klein
ignores "no gun"), and sheets ask for a wide empty gap between views.
Writes iso-d-redraws.json.   Run: .venv\\Scripts\\python.exe examples\\make_iso_redraws.py
"""
import json, os
from make_iso_art import ANGLE, LOOK, ALONE, PALETTE_COLONY, PALETTE_ALIEN, ENEMIES, req, single, sheet_item

HERE = os.path.dirname(os.path.abspath(__file__))


def building(desc):
    return f'{LOOK}. {desc}. {PALETTE_COLONY}. {ANGLE}. {ALONE}'


ARC = ('A six-sided star fortress: seen from above its outer armoured wall is a HEXAGON, six straight thick sloped walls '
       'meeting at six corners, the hexagon filling the picture. On each of the six corners sits a round flat empty '
       'turret ring, an open circular gun platform with nothing standing on it. Inside the hexagon walls stands the ARC, '
       'a gigantic water machine: a tall central condenser tower with pipes, round water tanks, and big steam vents on top '
       'puffing white rain-cloud vapour, glowing cyan water lines running down the walls')
FLAK = ('the base of an anti-air battery: a square armoured platform with ammunition crates at its sides; in the middle of '
        'its top is a flat round open turret ring, an empty circle with a dark socket, and nothing standing on it')
ARTILLERY = ('the base of a big gun: a wide round armoured turntable on a heavy square concrete foundation; its top is a '
             'flat open circle with a dark round socket in the middle and nothing standing on it, like a turret with its '
             'gun removed')


def sheet(desc):
    return (f'A character turnaround sprite sheet for a video game: the SAME creature drawn five times in one row, small '
            f'enough that each view fits inside its own fifth of the picture, with a wide empty white gap between views '
            f'(no view touches another; wings and arms are kept inside its own fifth). Identical size, colours and '
            f'details in every view. {desc}. {PALETTE_ALIEN}. {LOOK}. Every view is {ANGLE}. From left to right: '
            f'1 facing the viewer (we see its face), 2 facing the lower right, 3 facing right (side view), 4 facing the '
            f'upper right (we see its back and right side), 5 facing away from the viewer (we see its back). Plain pure '
            f'white background, no shadows, no text, no numbers, no frames.')


items, seed = [], 14000
for i in range(4):
    items.append(single(f'pick-core-61-r{i + 1}', building(ARC), seed)); seed += 1
for i in range(2):
    items.append(single(f'pick-flak-61-r{i + 1}', building(FLAK), seed)); seed += 1
    items.append(single(f'pick-artillery-61-r{i + 1}', building(ARTILLERY), seed)); seed += 1
for k in ('strider', 'mender', 'brood', 'colossus', 'hornet', 'ravager', 'wyvern'):
    d = ENEMIES[k]
    if k in ('hornet', 'wyvern'):
        d += ', wings folded up high above its back so they stay narrow'
    if k == 'ravager':
        d += ', its blade arms held close to its body'
    for i in range(2):
        items.append(sheet_item(f'pick-{k}-61-r{i + 1}', sheet(d), seed)); seed += 1

r = req('Diamond view redraws: hexagon ARC, empty Flak/Artillery bases, 7 creature sheets with gaps (klein)', items)
with open(os.path.join(HERE, 'iso-d-redraws.json'), 'w', encoding='utf-8') as f:
    json.dump(r, f, indent=1, ensure_ascii=False)
print('iso-d-redraws.json', len(items), 'pictures')
