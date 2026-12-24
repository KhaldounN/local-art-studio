"""First Rain: scarier versions of every alien, as pictures first (owner, 2026-11-17: "a different version of all the
enemies. First, do the image rendering. Don't do the 3D rendering, just do the images ... 3 different versions of
each alien. Make it very similar to the current version that we're using in the game, but make it more menacing, more
scary. And let me choose which ones to render in 3D").

Each picture starts from the alien's CURRENT in-game look: its Blender render walking toward the lower right (a
three-quarter front view, the side the player sees most), so the new versions keep the same body. Three versions per
alien, each a little further from the original (denoise 0.55 / 0.63 / 0.71): same creature, more menace.

Writes requests/menacing-aliens.json. Queue: .venv\\Scripts\\python.exe studio.py add examples\\menacing-aliens.json
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BL = 'art-incoming/blender'  # (relative to the game folder) the Blender frames the game's sheets were made from

# what each 3D model is (art-tools/blender/creatures.py), in the words a picture model understands
ALIENS = {
    'skitter': 'a small fast alien beetle with a big domed tan shell covered in knobs and a hooked horn at the back, a red-brown belly, a pointed snout with red eyes and pincers, six long thin legs',
    'strider': 'a long armoured alien beetle with a drill-tipped spike gun growing from its nose, four strong legs',
    'bulwark': 'a squat alien crab-tank with a tall shield crest on its back, six stout legs and tusks',
    'hornet': 'a giant alien sand wasp flying, a long segmented abdomen, four amber wings, a long stinger in front, dangling legs',
    'wyvern': 'a flying alien sky ray with bat wings, a long neck and tail and a plated back',
    'leech': 'a ringed alien sand worm rearing up, a round magenta-lit mouth full of teeth, no legs',
    'mender': 'an egg-shaped alien healer on long thin legs, holding a glowing magenta orb under its face',
    'crawler': 'an alien siege beetle carrying a long bronze cannon on its back, the muzzle glowing',
    'brood': 'a broad alien mother beetle with a cluster of glowing magenta eggs on its back',
    'juggernaut': 'a giant alien pill-bug wrapped in riveted steel armour plates',
    'ravager': 'a mantis-like alien hunter standing tall on four legs, two scythe arms raised',
    'colossus': 'an enormous alien walking fortress, a ridged shell with one huge glowing red eye, four massive legs and front claws',
    'behemoth': 'a plated alien war-beast with tusks and a glowing magenta maw, four pillar legs',
}
EIGHT = {'juggernaut', 'behemoth', 'colossus'}  # rendered in 8 directions (the rest in 16)

MENACE = [  # (denoise, what is added) per version: a little, more, most
    (0.55, 'more menacing: sharper spikes and barbs, cruel serrated mandibles, eyes glowing bright red'),
    (0.63, 'far more menacing and scary: jagged spikes along its back, scarred cracked armour, dripping jaws full of fangs, burning red eyes'),
    (0.71, 'a nightmare version, terrifying: long hooked spikes and bone blades, torn scarred armour, open jaws dripping with venom, several burning red eyes, darker chitin'),
]
STYLE = ('(3D rendered video game creature:1.3), same pose and same body as the reference, stylised game art, clean shapes, '
         'tan and red-brown chitin, magenta glow, seen from above at a three-quarter angle walking toward the lower right, '
         '(isolated on a plain white background:1.2), whole creature in view, no shadow')
NEG = ('text, watermark, frame, border, cropped, cut off, multiple creatures, human, person, background scenery, landscape, '
       'floor, cast shadow, blurry, cartoon, cute, friendly')

items = []
for kind, desc in ALIENS.items():
    frame = f'{BL}/{kind}/walk_{1 if kind in EIGHT else 2:02d}_0.png'  # walking toward the lower right
    for i, (dn, extra) in enumerate(MENACE, 1):
        items.append({'name': f'menace-{kind}-{i}', 'kind': 'sprite', 'big': True,
                      'prompt': f'{STYLE}, {desc}, {extra}', 'negative': NEG,
                      'init': frame, 'denoise': dn, 'seed': 7300 + 31 * len(items)})

req = {'project': 'khal-amity', 'title': 'Scarier aliens: 3 versions of each, from the 3D look (pictures only)',
       'mode': 'single', 'models': ['dreamshaper'], 'count': 1, 'style': 'iso-plain', 'retries': 2, 'items': items}
out = os.path.join(HERE, 'menacing-aliens.json')
json.dump(req, open(out, 'w'), indent=1)
print('wrote', out, len(items), 'pictures')
