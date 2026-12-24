"""First Rain: 5 more scarier versions of the aliens the owner did not pick in the first round (owner, 2026-11-17:
"For the enemies that I didn't pick, please draw 5 more versions"): hornet, wyvern, leech, mender, ravager.
Versions 4-8, same start (the alien's 3D look) and style as make_menacing_aliens.py, a spread of strengths, and words
against what went wrong last time (leech 3 turned humanoid, wyvern 3 thin with a stray speck, hornet 3 red streaks,
ravager 3 stood like a person).

Writes examples/menacing-aliens-b.json. Queue: .venv\\Scripts\\python.exe studio.py add examples\\menacing-aliens-b.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_menacing_aliens import ALIENS, STYLE, NEG, BL  # noqa: E402

KEEP = {  # what each one must stay
    'hornet': 'a flying insect seen from above with its wings spread, clean background with nothing around it',
    'wyvern': 'a wide flying creature with both large bat wings fully spread and its whole body in view, a solid heavy body',
    'leech': 'a legless segmented worm with no arms and no legs, rearing up from the sand, its round toothed mouth open',
    'mender': 'an egg-shaped body on long thin spider legs, the glowing orb held under its face',
    'ravager': 'a mantis-like beast on four legs close to the ground, two scythe arms raised, an insect not a person',
}
EXTRA_NEG = {'hornet': ', streaks, lines, rays, sparks', 'wyvern': ', thin, skeletal, small', 'leech': ', legs, arms, humanoid, standing person',
             'mender': ', humanoid', 'ravager': ', humanoid, standing upright like a person, two legs'}
MENACE = [
    (0.50, 'more menacing: sharper spikes, cruel serrated mandibles, eyes glowing bright red'),
    (0.56, 'menacing: barbed armour plates, hooked claws, dripping fangs, burning red eyes'),
    (0.62, 'far more menacing: jagged spikes along its back, scarred cracked armour, drooling jaws full of fangs, red glowing eyes'),
    (0.68, 'terrifying: bone spines, torn scarred armour, a gaping jaw of needle teeth, several burning red eyes, darker chitin'),
    (0.74, 'a nightmare version: long hooked spikes and bone blades, venom dripping, a cluster of burning red eyes, near-black chitin with red glow'),
]
EIGHT = {'juggernaut', 'behemoth', 'colossus'}

items = []
for kind, keep in KEEP.items():
    frame = f'{BL}/{kind}/walk_{1 if kind in EIGHT else 2:02d}_0.png'
    for i, (dn, extra) in enumerate(MENACE, 4):
        items.append({'name': f'menace-{kind}-{i}', 'kind': 'sprite', 'big': True,
                      'prompt': f'{STYLE}, {ALIENS[kind]}, {keep}, {extra}', 'negative': NEG + EXTRA_NEG[kind],
                      'init': frame, 'denoise': dn, 'seed': 9100 + 37 * len(items)})

req = {'project': 'khal-amity', 'title': 'Scarier aliens, round 2: 5 more versions of hornet, wyvern, leech, mender, ravager',
       'mode': 'single', 'models': ['dreamshaper'], 'count': 1, 'style': 'iso-plain', 'retries': 2, 'items': items}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'menacing-aliens-b.json')
json.dump(req, open(out, 'w'), indent=1)
print('wrote', out, len(items), 'pictures')
