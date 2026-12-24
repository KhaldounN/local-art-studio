"""First Rain: army drawings round 2 (owner, 2026-11-18: "generate more tanks and soldier images", some clean
science fiction and some dark gothic). Two styles, 5 of each per unit: clean SCI-FI, and GRIMDARK GOTHIC (heavy ornate
armour, gothic arches, battle-worn banners; a general mood only, never another game's names, symbols or designs: the
game may be sold). The soldier stays a raccoon (the colony's soldiers are raccoons like the hero). Each starts from the unit's
3D render (art-tools/blender/units.py), at higher strengths than round 1 so the new styles really show.

Writes examples/unit-redraws-b.json. Queue: .venv\\Scripts\\python.exe studio.py add examples\\unit-redraws-b.json
"""
import json, os

LOOK = ('(3D rendered video game art:1.3), strategy game unit, clean readable shapes, rich detail, '
        'seen from above at a three-quarter angle, (isolated on a plain white background:1.2), the whole thing in view, no shadow')
NEG = ('text, letters, words, logo, emblem, watermark, frame, border, cropped, cut off, several objects, background scenery, '
       'landscape, floor, cast shadow, blurry, photo')
RACCOON = 'a real raccoon with a striped ringed tail, a black eye mask and grey fur, the raccoon face clearly visible'
STYLES = {
    'scifi': {
        'rifle': f'(sci-fi:1.3) raccoon space trooper standing, {RACCOON}, sleek white and gunmetal power armour with glowing cyan seams, '
                 'an open visor helmet, holding a futuristic plasma rifle',
        'tank': '(sci-fi:1.3) futuristic hover tank: a sleek angular armoured hull floating on glowing cyan hover pads, '
                'a turret with a long twin rail cannon, white and gunmetal plates, cyan light strips',
    },
    'gothic': {
        'rifle': f'(grimdark gothic sci-fi:1.3) raccoon war soldier standing, {RACCOON}, massive ornate battle-worn power armour with '
                 'gothic arched shoulder plates, brass trim, a torn red cloth banner and purity-seal ribbons, holding a heavy bolt rifle',
        'tank': '(grimdark gothic sci-fi:1.3) heavy battle tank like a fortress: a tall boxy riveted hull with gothic arches, '
                'brass trim and buttresses, thick tracks along the sides, a heavy turret cannon, battle damage, torn red banners',
    },
}
NEG_UNIT = {'rifle': ', human face, person, dog, cat, bear, skull face', 'tank': ', person, animal, car, truck, wheels'}


def spread(n, lo, hi):
    return [round(lo + (hi - lo) * i / max(1, n - 1), 3) for i in range(n)]


items = []
for style, units in STYLES.items():
    for k, desc in units.items():
        for i, dn in enumerate(spread(5, 0.62, 0.86), 1):
            items.append({'name': f'redraw-{k}-{style}-{i}', 'kind': 'sprite', 'big': True, 'prompt': f'{LOOK}, {desc}',
                          'negative': NEG + NEG_UNIT[k], 'init': f'art-incoming/sd/init/unit-{k}.png', 'denoise': dn,
                          'seed': 16100 + 59 * len(items)})
req = {'project': 'khal-amity', 'title': 'Army redraws round 2: sci-fi and grimdark gothic, 5 each of the soldier and the tank',
       'mode': 'single', 'models': ['dreamshaper'], 'count': 1, 'style': 'iso-plain', 'retries': 2, 'items': items}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unit-redraws-b.json')
json.dump(req, open(out, 'w'), indent=1)
print('wrote', out, len(items), 'pictures')
