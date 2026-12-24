"""Dead trees and sand-coloured boulders for First Rain's diamond view (owner, 2026-11-15: "trees redrawn to look like
dead trees or trees that have been dried out and weakened a lot, multiple variations with different sizes, and do the
same for the boulders ... blending well with the environment, at least use the same colour as the ground, the sand").

Same rules as make_iso_art.py (LOOK, ANGLE, ALONE). The ground in game is warm tan desert sand (about #c49a6c), so
colours are named against it. Plants: no ground tile (install_diamond.py also cuts one away if drawn).
Writes iso-e-dead-land.json (8 trees + 8 boulders, looks named pick-deadtree-N / pick-sandrock-N).
Run: .venv\\Scripts\\python.exe examples\\make_dead_trees.py
"""
import json, os
from make_iso_art import ANGLE, LOOK, req, single

HERE = os.path.dirname(os.path.abspath(__file__))
SAND = 'in the same warm tan desert sand colours as the ground around it (pale ochre, dusty beige, sun-bleached)'
ALONE = ('one single object, the whole thing in view, centred, isolated on a plain pure white background, standing '
         'straight on bare ground with nothing under it, no tile, no platform, no shadow')

TREES = [
    'a large dead oak tree, completely leafless, thick cracked grey-brown trunk and twisted bare branches, dried out by drought',
    'a tall dead pine tree, bare brittle branches with only a few brown dry needles left, bark peeling off',
    'a medium dried-out tree with a thin crown of a few withered yellow-brown leaves, weak drooping branches',
    'a small dead sapling, a thin bent trunk and a few bare twigs, very weak and dry',
    'a broken dead tree trunk snapped in half, a jagged splintered top and two short bare branches, bleached by the sun',
    'a wide gnarled dead acacia tree with a flat crown of bare thorny branches, pale sun-bleached wood',
    'a leaning dried-out tree with cracked bark, half its branches broken off, a few dead brown leaves hanging',
    'a cluster of three small dead shrubs of dry grey twigs, low to the ground',
]
ROCKS = [
    'a huge desert sandstone boulder, rounded and wind-worn, ' + SAND,
    'a large flat-topped sandstone rock with cracked layered sides, ' + SAND,
    'a medium smooth sandstone boulder, ' + SAND,
    'a medium pile of three rounded sandstone rocks, ' + SAND,
    'a small rounded sandstone stone, ' + SAND,
    'a small cluster of cracked sandstone pebbles and stones, ' + SAND,
    'a tall wind-carved sandstone pillar rock with soft layers, ' + SAND,
    'a half-buried sandstone boulder with sand drifted against it, ' + SAND,
]

items, seed = [], 15000
for i, d in enumerate(TREES):
    items.append(single(f'pick-deadtree-{i + 1}', f'{LOOK}. {d}, dry dusty wood that suits a sandy desert. {ANGLE}. {ALONE}', seed)); seed += 1
for i, d in enumerate(ROCKS):
    items.append(single(f'pick-sandrock-{i + 1}', f'{LOOK}. {d}. {ANGLE}. {ALONE}', seed)); seed += 1

r = req('Diamond view: 8 dead / dried trees and 8 sand-coloured boulders, different sizes (klein)', items)
with open(os.path.join(HERE, 'iso-e-dead-land.json'), 'w', encoding='utf-8') as f:
    json.dump(r, f, indent=1, ensure_ascii=False)
print('iso-e-dead-land.json', len(items), 'pictures')
