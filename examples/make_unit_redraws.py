"""First Rain: 5 drawings of each army unit (owner, 2026-11-18: "generate 5 drawings of each unit"), as pictures first.
Like the gun / hero redraws: each starts from the unit's CURRENT 3D look (its Blender render, art-tools/blender/units.py),
with a spread of strengths from close to bold. The owner picks on the picker page; picks are then built in 3D.
The Rocket Launcher is left out: it was taken out of the game the same evening.

Writes examples/unit-redraws.json. Queue: .venv\\Scripts\\python.exe studio.py add examples\\unit-redraws.json
"""
import json, os

LOOK = ('(3D rendered video game art:1.3), stylised military strategy game unit, clean readable shapes, rich detail, '
        'seen from above at a three-quarter angle, (isolated on a plain white background:1.2), the whole thing in view, no shadow')
NEG = ('text, letters, watermark, frame, border, cropped, cut off, several objects, background scenery, landscape, floor, '
       'cast shadow, blurry, photo')
ARMY = 'olive drab and khaki camouflage, worn gunmetal, desert dust, small cyan colony light'
UNITS = {
    'rifle': ('a raccoon soldier infantryman standing, a real raccoon with a striped ringed tail, a black eye mask and grey fur, '
              'wearing olive military fatigues, a combat helmet and a vest, holding an assault rifle', ', human face, person, dog, cat, bear'),
    'tank': ('a main battle tank: a tracked armoured hull, a rotating turret with a long heavy cannon, side skirts and road wheels',
             ', person, animal, car, truck'),
}


def spread(n, lo, hi):
    return [round(lo + (hi - lo) * i / max(1, n - 1), 3) for i in range(n)]


items = []
for k, (desc, neg) in UNITS.items():
    for i, dn in enumerate(spread(5, 0.45, 0.75), 1):
        items.append({'name': f'redraw-{k}-{i}', 'kind': 'sprite', 'big': True, 'prompt': f'{LOOK}, {desc}, {ARMY}',
                      'negative': NEG + neg, 'init': f'art-incoming/sd/init/unit-{k}.png', 'denoise': dn, 'seed': 15100 + 53 * len(items)})
req = {'project': 'khal-amity', 'title': 'Army redraws: 5 versions of the rifleman and of the tank (pictures only)',
       'mode': 'single', 'models': ['dreamshaper'], 'count': 1, 'style': 'iso-plain', 'retries': 2, 'items': items}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unit-redraws.json')
json.dump(req, open(out, 'w'), indent=1)
print('wrote', out, len(items), 'pictures')
