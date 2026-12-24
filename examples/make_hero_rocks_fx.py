"""Owner, 2026-11-15: "add more versions of the hero with more a space suit or armour, add more rock drawings that look
like mountains, add different art for how projectiles and rockets look, and more versions for all effects".

Four request files (queued in this order, most wanted first):
  iso-f-hero-armour.json   8 hero designs in space suits / armour (other-architect-34..41), the diamond angle
  iso-g-mountains.json     8 sandstone mountain rocks (pick-mountain-1..8 -> picker boulder looks 77-84)
  iso-h-projectiles.json   4 new looks of each projectile (vfx-<name>-8..11) and a new rocket row (vfx-missile-1..4)
  iso-i-effects.json       2 new looks of every other effect (vfx-<name>-8, -9) and of the 7 big effects (pick-<fx>-69/70)
FLUX.2 klein, positive wording (it ignores "no ..."). Effects on pure black, as the game draws them (glowing, added).
Run: .venv\\Scripts\\python.exe examples\\make_hero_rocks_fx.py
"""
import json, os
from make_iso_art import ANGLE, LOOK, req, single

HERE = os.path.dirname(os.path.abspath(__file__))
import sys


def game_folder():
    """Where the game itself lives: the environment variable KHAL_AMITY_DIR, or "root" in projects/khal-amity.json
    (my own project file, which is not in the repository). This script reads two lists from the game's art tools."""
    if os.environ.get('KHAL_AMITY_DIR'):
        return os.environ['KHAL_AMITY_DIR']
    try:
        with open(os.path.join(HERE, '..', 'projects', 'khal-amity.json'), encoding='utf-8') as f:
            return json.load(f)['root']
    except (OSError, ValueError, KeyError):
        sys.exit('This script needs my game folder: set KHAL_AMITY_DIR, or see examples/README.md.')


sys.path.insert(0, os.path.join(game_folder(), 'art-tools', 'sd'))
from more_looks import VFX  # noqa: E402  (what each effect is, from the game)
from picks import PICK_THINGS  # noqa: E402

# ── the hero: always Nassim the raccoon (story.md), now suited up ──
HERO = ('Nassim, a young raccoon engineer, clearly a raccoon: grey-brown fur, a black bandit mask around the eyes, small '
        'round ears and a striped ringed tail, standing upright and walking toward the lower right of the picture, holding '
        'a small light gun, a tiny glass bead holding one drop of water on a cord around the neck. This design: ')
SUITS = [
    'a full sealed white and teal space suit with a big round glass dome helmet, two oxygen tanks on the back, cyan lights',
    'heavy power armour of thick steel-teal plates, broad shoulder guards and a glowing cyan visor helmet with raccoon ear bumps',
    'desert ranger armour: sand-coloured cloth wrapped over light armour plates, dust goggles and a scarf, a small backpack',
    'a sleek pilot flight suit with a closed helmet and a jetpack with two small folding wings, teal and white',
    'a bulky miner exosuit with hydraulic arms, yellow and black hazard stripes and a lamp on the helmet',
    'light scout armour with a short dark cloak, a slim helmet with an antenna and a cyan glowing visor',
    'a retro-futuristic brass and copper diving-style space suit with round porthole windows on the helmet',
    'armoured engineer gear with a sealed helmet, a robotic tool arm over one shoulder and a small hovering helper drone',
]
ALONE_CHAR = 'one single character, the whole body in view, centred, isolated on a plain pure white background, no shadow'

# ── mountain rocks (blend with the sand: the game's ground is warm tan) ──
SAND = 'in the same warm tan desert sand colours as the ground around it (pale ochre, dusty beige, soft orange)'
MOUNTAINS = [
    'a tall flat-topped sandstone mesa mountain with steep layered cliffs, like Wadi Rum',
    'twin rounded sandstone mountain peaks joined by a saddle, weathered and wind-carved',
    'a natural sandstone rock arch mountain with a hole through it',
    'a long low sandstone mountain ridge with cracked slopes and fallen boulders at its foot',
    'a sheer sandstone cliff mountain with vertical grooves and a sloping scree base',
    'a cluster of rounded sandstone dome mountains, soft melted-looking shapes',
    'a group of jagged sandstone mountain spires pointing up',
    'a wide layered sandstone butte with striped rock bands',
]
ALONE_ROCK = ('one single object, the whole thing in view, centred, isolated on a plain pure white background, standing on bare '
              'ground with nothing under it, no tile, no platform, no shadow')

# ── effects ──
FX = ('2D hand-painted video game visual effect, crisp clean bold glowing shapes, rich bright colour, on a plain pure black '
      'background, centred, the whole effect in view, nothing else in the picture')
PROJECTILES = {
    'bullet-gatling': VFX['bullet-gatling'],
    'mortar-shell': VFX['mortar-shell'],
    'strider-plasma': VFX['strider-plasma'],
    'colossus-shell': VFX['colossus-shell'],
    'missile': 'a sci-fi missile rocket with a steel-teal body and fins, flying right, a bright orange exhaust flame and a short white smoke trail',
}
PROJ_TAKES = {8: 'a classic look', 9: 'a sleek high-tech science fiction look with thin light lines',
              10: 'a chunky bold cartoon look', 11: 'a hot glowing energy look with a long bright trail'}
TAKES = {8: 'a bolder, chunkier, more stylised take', 9: 'a more detailed, more energetic take with extra sparkle'}


def fx_item(name, prompt, seed):
    return {'name': name, 'kind': 'fx', 'size': 512, 'seed': seed, 'prompt': prompt}


hero = [single(f'other-architect-{34 + i}', f'{LOOK}. {HERO}{d}. {ANGLE}. {ALONE_CHAR}', 16000 + i) for i, d in enumerate(SUITS)]
mount = [single(f'pick-mountain-{i + 1}', f'{LOOK}. {d}, {SAND}. {ANGLE}. {ALONE_ROCK}', 16100 + i) for i, d in enumerate(MOUNTAINS)]
proj, seed = [], 16200
for name, what in PROJECTILES.items():
    for look, take in PROJ_TAKES.items():
        n = look - 7 if name == 'missile' else look  # the rocket is a new row: looks 1-4
        proj.append(fx_item(f'vfx-{name}-{n}', f'{FX}. {what}, {take}, seen from above at a three-quarter angle', seed)); seed += 1
eff, seed = [], 16300
for name, what in VFX.items():
    if name in PROJECTILES:
        continue
    for look, take in TAKES.items():
        eff.append(fx_item(f'vfx-{name}-{look}', f'{FX}. {what}, {take}', seed)); seed += 1
for t, (kind, what) in ((t, v) for t, v in PICK_THINGS.items() if v[0] == 'fx'):
    for look, take in ((69, TAKES[8]), (70, TAKES[9])):
        eff.append(fx_item(f'pick-{t}-{look}', f'{FX}. {what}, {take}', seed)); seed += 1

for fname, title, items in (
        ('iso-f-hero-armour.json', 'Hero: 8 space-suit and armour designs of Nassim, diamond angle (klein)', hero),
        ('iso-g-mountains.json', 'Diamond view: 8 sand-coloured mountain rocks (klein)', mount),
        ('iso-h-projectiles.json', 'Projectiles: 4 new looks each + a new rocket row (klein)', proj),
        ('iso-i-effects.json', 'Effects: 2 new looks of every effect (klein)', eff)):
    with open(os.path.join(HERE, fname), 'w', encoding='utf-8') as f:
        json.dump(req(title, items), f, indent=1, ensure_ascii=False)
    print(fname, len(items), 'pictures')
