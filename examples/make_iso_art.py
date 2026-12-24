"""The diamond view's art for First Rain (owner, 2026-11-15: a classic isometric strategy-game camera, 8 facings,
turrets keep a turning barrel, the ARC redesigned, no shadows; then "queue up 3 more options for all the enemies,
buildings and objects ... just 1 picture").

Writes three request files (queue them in this order):
  iso-a-sample.json   5 pictures: a look at the angle, the sheet idea and the new ARC before the rest
  iso-b-main.json     look 61: every building and object once, every creature (and the hero) as a 5-view sheet
  iso-c-options.json  looks 62-64: 3 more designs of every enemy, building and object, one picture each

8 facings: each creature is drawn ONCE as a sheet of 5 views side by side (front, front three-quarter, side, back
three-quarter, back), so all views are the same creature; the game mirrors 3 of them (west-facing ones) to get 8.
The sheets are kind "scene" (kept whole); install slices and cuts them out.

Model: FLUX.2 klein (follows long plain instructions best; no negative prompt, so everything is said positively).
Run:  .venv\\Scripts\\python.exe examples\\make_iso_art.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ── the rules every picture shares (consistency) ──
ANGLE = ('seen from above at a classic isometric real-time strategy game angle, the camera about 30 degrees above the ground '
         'looking down at the front corner, three-quarter isometric view')  # (no game named: only its camera angle is wanted)
LOOK = ('2D hand-painted video game sprite art, crisp clean shapes, bold readable silhouette, rich colour, '
        'lit by bright desert sun from the upper left, soft shading')
ALONE = 'one single object, the whole thing in view, centred, isolated on a plain pure white background, nothing on the ground around it, no shadow'
PALETTE_COLONY = 'colony colours: steel-teal armour plates, gunmetal, cyan glowing lights'
PALETTE_ALIEN = 'alien hive colours: crimson and purple chitin with dusty pores and glowing crimson details'


def building(desc, palette=PALETTE_COLONY):
    return f'{LOOK}. {desc}. {palette}. {ANGLE}, it stands on a diamond-shaped square footprint. {ALONE}'


def thing(desc):
    return f'{LOOK}. {desc}. {ANGLE}. {ALONE}'


def creature_one(desc):
    return (f'{LOOK}. {desc}. {PALETTE_ALIEN}. {ANGLE}, the creature walks toward the lower right of the picture, '
            f'we see its front and its left side. {ALONE}')


def sheet(desc, palette=PALETTE_ALIEN):
    return (f'A character turnaround sprite sheet for a video game: the SAME creature drawn five times in one row, evenly '
            f'spaced, identical size, colours and details in every view. {desc}. {palette}. {LOOK}. Every view is {ANGLE}. '
            f'From left to right: 1 walking toward the viewer, 2 walking toward the lower right, 3 walking to the right '
            f'(side view), 4 walking toward the upper right (we see its back and right side), 5 walking away from the '
            f'viewer (its back). Plain pure white background, no shadows, no text, no numbers, no frames.')


# ── what each thing is (from the picker's descriptions, art-tools/sd/picks.py, plus the First Rain story) ──
BUILDINGS = {
    'extractor': 'a mining extractor: an armoured drilling rig over an ore hole, a big drill head and amber work lights',
    'reactor': 'a power reactor: a round armoured reactor dome with a glowing green energy core and cooling vents',
    'pylon': 'a small power pylon: a slim tower with a glowing cyan energy node on top and cables',
    'radar': 'a radar station: a large round radar dish on a short armoured tower with antennae',
    'gatling': 'the round armoured base of a gun turret: a low armoured drum on a heavy platform with an empty round gun mount on top (no gun: the gun is drawn separately)',
    'lance': 'the base of an energy cannon: a hexagonal armoured platform with magenta glowing power coils and an empty gun mount on top (no gun)',
    'mortar': 'a mortar pit: a round sandbagged gun pit dug into the sand with a short wide mortar tube pointing up in the middle',
    'flak': 'the base of an anti-air flak battery: a square armoured platform with ammunition boxes and an empty gun mount on top (no gun)',
    'artillery': 'the base of a long range artillery gun: a big armoured round turntable on a heavy concrete foundation with an empty gun mount (no gun)',
    'lab': 'a research laboratory: a compact armoured building with a glass dome, glowing screens and antennae',
    'silo': 'a missile launcher: a square armoured silo with big hatch doors open and a missile inside pointing up',
}
ARC = ('the ARC, the colony\'s heart: a gigantic fortified machine that pumps water up from deep underground to make rain '
       'clouds. A huge hexagonal armoured fortress with thick sloped walls, a tall central condenser tower with pipes, '
       'water tanks and big steam vents on top letting out white cloud vapour, glowing cyan water lines running through '
       'it, and six round empty gun mounts, one on each corner of the hexagon (no guns on them)')
LAND = {
    'hive': 'an enormous alien hive heart nest: a round organic mound of chitin and bone sunk into the sand with a glowing crimson core in its centre, menacing',
    'tree': 'a real oak tree from Earth with a broad round canopy of green leaves, growing straight out of the sand',
    'pine': 'a real pine tree from Earth, tall and dark green with layered conifer branches, growing straight out of the sand',
    'bush': 'a small round green leafy desert bush growing straight out of the sand',
    'boulder': 'a giant red-orange sandstone rock formation like the mountains of Wadi Rum, rounded weathered domes and cliffs',
    'deposit': 'an ore deposit: a cluster of glowing amber crystals and ore chunks breaking out of the sand',
    'wreck': 'the burnt-out wreck of a destroyed alien monster: charred broken chitin plates and bones',
}
ENEMIES = {  # the game's current monsters (picks.py PICK_THINGS)
    'skitter': 'a small fast scuttling alien hunter with six thin clawed legs, about the size of a dog',
    'strider': 'a medium four-legged alien walker with a glowing bio-cannon growing from its back',
    'bulwark': 'a large wide armoured alien tank-beast with a massive bone shield plate over its head',
    'hornet': 'a flying alien monster with four torn membrane wings spread wide and a barbed tail stinger, orange glow, flying above the ground',
    'leech': 'a long segmented burrowing alien worm with a round mouth full of drill teeth, magenta glow',
    'mender': 'a slender alien carrying a glowing green healing orb in its body, four thin legs, green glow',
    'crawler': 'a low wide alien siege beast on eight short legs with a long organic artillery tube on its back, orange glow',
    'brood': 'a bloated alien broodmother with a cluster of glowing pink egg sacs on its back, six legs',
    'juggernaut': 'a huge slow alien walking fortress, its whole back covered in thick overlapping steel-grey armour plates',
    'colossus': 'an enormous alien boss, a heavy apex predator with a massive body, four thick legs, huge crushing jaws and a glowing crimson core in its back',
    'ravager': 'a fast lean armoured alien hunter with two long scything blade arms and a spiked back, orange-red glow',
    'wyvern': 'a big armoured winged alien with two huge leathery bat wings spread wide and a long barbed tail, flying above the ground',
    'behemoth': 'a huge hulking alien siege beast, a wall of bone armour plates, massive tusks and a glowing purple-crimson maw',
}
HERO = ('the hero: a raccoon engineer standing on its hind legs, wearing light armour and a tool belt, with a backpack of '
        'gear and a small cyan-glowing tool in its paw, friendly and brave')

# 3 more designs (looks 62-64)
BUILDING_FAMILIES = {
    62: 'rugged frontier colony style: sand-coloured armour, canvas covers, patched metal and exposed pipes',
    63: 'sleek clean science fiction style: smooth white and teal panels with thin cyan light strips',
    64: 'heavy military fortress style: dark steel, thick rivets, sandbags and hazard stripes',
}
LAND_FAMILIES = {62: 'a dry sun-bleached desert version', 63: 'a lusher, greener version', 64: 'a rockier, more weathered version'}
ENEMY_FAMILIES = {  # the First Rain story's three enemy designs (game-studio/examples/make_first_rain_enemies.py)
    62: 'a desert insect of the Thirst hive, dusty sand-brown, rust and crimson chitin with small breathing pores',
    63: 'an alien hive creature of the Thirst crusted in white salt and grey stone from dried lake beds',
    64: 'a strange alien hive creature of the Thirst, soft purple and crimson skin with glowing orange breathing pores',
}

SHEET_SIZE = [1920, 512]  # 5 views of 384 x 512
SINGLE = 1024


def req(title, items):
    return {'project': 'khal-amity', 'title': title, 'mode': 'single', 'models': ['klein'], 'style': 'iso-plain',
            'retries': 1, 'items': items}


def single(name, prompt, seed):
    return {'name': name, 'kind': 'sprite', 'big': True, 'size': SINGLE, 'seed': seed, 'prompt': prompt}


def sheet_item(name, prompt, seed):
    return {'name': name, 'kind': 'scene', 'size': SHEET_SIZE, 'seed': seed, 'prompt': prompt}


seed = 13000
main, opts = [], []
main.append(single('pick-core-61', building(ARC), seed)); seed += 1
for k, d in BUILDINGS.items():
    main.append(single(f'pick-{k}-61', building(d), seed)); seed += 1
for k, d in LAND.items():
    main.append(single(f'pick-{k}-61', thing(d), seed)); seed += 1
for k, d in ENEMIES.items():
    main.append(sheet_item(f'pick-{k}-61', sheet(d), seed)); seed += 1
main.append(sheet_item('other-architect-21', sheet(HERO, 'warm brown and grey fur, steel-teal armour with cyan lights'), seed)); seed += 1

seed = 13500
for look in (62, 63, 64):
    fam = BUILDING_FAMILIES[look]
    opts.append(single(f'pick-core-{look}', building(f'{ARC}. In a {fam}'), seed)); seed += 1
    for k, d in BUILDINGS.items():
        opts.append(single(f'pick-{k}-{look}', building(f'{d}. In a {fam}'), seed)); seed += 1
    for k, d in LAND.items():
        opts.append(single(f'pick-{k}-{look}', thing(f'{LAND_FAMILIES[look]} of this: {d}'), seed)); seed += 1
    for k, d in ENEMIES.items():
        opts.append(single(f'pick-{k}-{look}', creature_one(f'{ENEMY_FAMILIES[look]}: {d}'), seed)); seed += 1

# the sample: the new ARC, a gun base, a tree, one monster sheet and the hero sheet (the same prompts and seeds as in
# the main set, under sample names, so a good sample predicts the main set exactly)
pick = {it['name']: it for it in main}
sample = [dict(pick[n], name=n.replace('-61', '-sample').replace('-21', '-sample')) for n in
          ('pick-core-61', 'pick-gatling-61', 'pick-pine-61', 'pick-skitter-61', 'other-architect-21')]

for fname, r in (('iso-a-sample.json', req('Diamond view SAMPLE: ARC, gun base, pine, Dustmite sheet, hero sheet (klein)', sample)),
                 ('iso-b-main.json', req('Diamond view look 61: 12 buildings + ARC, 7 land things, 13 enemy sheets + hero sheet (klein)', main)),
                 ('iso-c-options.json', req('Diamond view looks 62-64: 3 more designs of every enemy, building and land thing (klein)', opts))):
    with open(os.path.join(HERE, fname), 'w', encoding='utf-8') as f:
        json.dump(r, f, indent=1, ensure_ascii=False)
    print(fname, len(r['items']), 'pictures')
