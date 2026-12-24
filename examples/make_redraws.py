"""First Rain: new design versions of the guns, the hero and the core, as pictures first (owner, 2026-11-17: "redraw 6
new versions of all guns, redraw 20 versions of the hero ... redraw 10 versions of the core"). Like the scarier aliens:
each starts from the thing's CURRENT 3D look (its Blender render), so versions stay recognisable, with a spread of
strengths from close to bold. The owner picks on a picker page; picks are then built in 3D.

Writes examples/redraws.json. Queue: .venv\\Scripts\\python.exe studio.py add examples\\redraws.json
"""
import json, os

BL = 'art-incoming/blender'
LOOK = ('(3D rendered video game art:1.3), stylised sci-fi colony game asset, clean readable shapes, rich detail, '
        'seen from above at a three-quarter angle, (isolated on a plain white background:1.2), the whole thing in view, no shadow')
NEG = ('text, letters, watermark, frame, border, cropped, cut off, several objects, background scenery, landscape, floor, '
       'cast shadow, blurry, photo')
COLONY = 'steel-teal armour plates, gunmetal, cyan glowing light strips, orange hazard chevrons'

GUNS = {  # (frame: angle 8 of 64, turned toward the lower right)
    'gatling': 'a gatling gun turret: an armoured turret head with a six-barrel rotary cannon on a square armoured base',
    'lance': 'an ion lance energy cannon turret: a long energy cannon with magenta glowing coils on an armoured base',
    'mortar': 'a mortar pit: a short wide mortar tube on a round armoured mount behind sandbags',
    'flak': 'an anti-air flak battery: a turret with four short anti-aircraft barrels on an armoured base',
    'artillery': 'a long range artillery tower: a very long heavy cannon on a round armoured tower',
    'radar': 'a radar station: a large round radar dish on an armoured tower with antennae',
}
HERO = ('a raccoon soldier hero character standing, a real raccoon with a striped ringed tail, a black eye mask and '
        'fur, wearing sci-fi colony armour and a helmet, holding a tool gun')
CORE = ('a sci-fi colony fortress: a hexagonal armoured wall with six round gun towers, a domed reactor in the middle and '
        'a tall chimney stack rising from it, cyan glowing light rings')

def spread(n, lo, hi):
    return [round(lo + (hi - lo) * i / max(1, n - 1), 3) for i in range(n)]

items = []
for g, desc in GUNS.items():
    for i, dn in enumerate(spread(6, 0.45, 0.75), 1):
        items.append({'name': f'redraw-{g}-{i}', 'kind': 'sprite', 'big': True, 'prompt': f'{LOOK}, {desc}, {COLONY}',
                      'negative': NEG + ', person, animal', 'init': f'art-incoming/sd/init/{g}.png', 'denoise': dn, 'seed': 12100 + 41 * len(items)})
for i, dn in enumerate(spread(20, 0.40, 0.78), 1):
    items.append({'name': f'redraw-hero-{i}', 'kind': 'sprite', 'big': True, 'prompt': f'{LOOK}, {HERO}, {COLONY}',
                  'negative': NEG + ', human face, person, dog, cat, bear', 'init': 'art-incoming/sd/init/hero.png', 'denoise': dn,
                  'seed': 13300 + 43 * i})
for i, dn in enumerate(spread(10, 0.40, 0.72), 1):
    items.append({'name': f'redraw-core-{i}', 'kind': 'sprite', 'big': True, 'prompt': f'{LOOK}, {CORE}, {COLONY}',
                  'negative': NEG + ', person, animal, city, skyscraper', 'init': 'art-incoming/sd/init/arc.png', 'denoise': dn,
                  'seed': 14500 + 47 * i})

req = {'project': 'khal-amity', 'title': 'Redraws: 6 versions of every gun, 20 of the hero, 10 of the core (pictures only)',
       'mode': 'single', 'models': ['dreamshaper'], 'count': 1, 'style': 'iso-plain', 'retries': 2, 'items': items}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'redraws.json')
json.dump(req, open(out, 'w'), indent=1)
print('wrote', out, len(items), 'pictures')
