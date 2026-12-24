"""Turrets for the diamond view (owner, 2026-11-15: "queue up some artwork around the miniguns mounted on the core; they
still look 2D ... look at all the guns' designs, the mount and the turret, and if they are not working produce new art").

Review: Mortar and Missile Launcher are whole pictures (fine). Gatling, Ion Lance, Flak and Artillery stand on a good
painted base but their turning barrel is a flat bar drawn by code, and the ARC's miniguns are top-down pictures laid on
the wall: both read as 2D. Fix: each turret head painted at the game's angle, as a 5-view turnaround (the game picks the
view for where it aims and mirrors 3 of them, like the creatures). Two tries each.
Writes iso-j-turrets.json (pick-turret-<gun>-1/2).  Run: .venv\\Scripts\\python.exe examples\\make_turrets.py
"""
import json, os
from make_iso_art import ANGLE, LOOK, PALETTE_COLONY, req, sheet_item

HERE = os.path.dirname(os.path.abspath(__file__))
TURRETS = {
    'minigun': 'a compact rotary minigun turret: a small armoured swivel housing with a six-barrel spinning gun and an ammo drum',
    'gatling': 'a gatling gun turret: a round armoured swivel housing with twin rotary gun barrels and ammunition belts',
    'lance': 'an energy cannon turret: an armoured swivel housing with one long emitter barrel ringed with magenta glowing coils',
    'flak': 'an anti-air flak turret: an armoured swivel housing with four short upward-angled autocannon barrels',
    'artillery': 'a long range artillery turret: a heavy armoured gun house with one very long thick cannon barrel and a muzzle brake',
}


def sheet(desc):
    return (f'A turnaround sprite sheet for a video game: the SAME gun turret drawn five times in one row, small enough that each '
            f'view fits inside its own fifth of the picture with a wide empty white gap between views. Only the turning turret '
            f'head, no base, no tower, no ground. {desc}. {PALETTE_COLONY}. {LOOK}. Every view is {ANGLE}. From left to right '
            f'the barrel points: 1 toward the viewer, 2 toward the lower right, 3 to the right (side view), 4 toward the upper '
            f'right, 5 away from the viewer. Plain pure white background, no shadows, no text, no numbers, no frames.')


items, seed = [], 17000
for name, d in TURRETS.items():
    for n in (1, 2):
        items.append(sheet_item(f'pick-turret-{name}-{n}', sheet(d), seed)); seed += 1
r = req('Diamond view: painted turret heads, 5 angles each (ARC minigun, Gatling, Ion Lance, Flak, Artillery) (klein)', items)
with open(os.path.join(HERE, 'iso-j-turrets.json'), 'w', encoding='utf-8') as f:
    json.dump(r, f, indent=1, ensure_ascii=False)
print('iso-j-turrets.json', len(items), 'pictures')
