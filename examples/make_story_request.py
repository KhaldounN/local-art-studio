"""Writes examples/first-rain-story-art.json (the First Rain story show's pictures) and adds the 'story' and
'creature' styles to the Khal-amity project. Run once with the studio's Python."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, '..', 'projects', 'khal-amity.json')
d = json.load(open(p, encoding='utf-8'))
d['styles']['story'] = {
    'prefix': 'cinematic painted concept art for a video game story, dramatic light, rich colour, painterly brushwork, '
              'detailed, wide establishing shot, epic science fantasy',
    'negative': 'text, letters, watermark, signature, frame, border, blurry, deformed hands, extra limbs'}
d['styles']['creature'] = {
    'prefix': 'painted creature concept art for a video game bestiary, alien insect-like hive creature, crimson and '
              'purple chitin armour with dusty pores, full body, dramatic side light, dark desert background, painterly, detailed',
    'negative': 'text, letters, watermark, frame, border, blurry, human'}
json.dump(d, open(p, 'w', encoding='utf-8'), indent=2)

NASSIM = ('a small anthropomorphic raccoon engineer in a sleek sand-coloured exoskeleton building suit with a round '
          'glass helmet visor, small jets on the back and a welding torch on one arm')
ARC = 'a tall rain machine of cold silver coils rising like metal trees above four big round glass water tanks'
WIDE = [1344, 768]
SCENES = [
    ('green-world', 'the green years: a peaceful town of raccoon people on wooden stilt houses over a clear blue lake, small fishing boats, rice fields and green forested hills, warm morning sun'),
    ('the-fall', 'night sky full of glowing red stones falling like shooting stars over a lake town on stilts, raccoon people looking up from the boardwalks, red light on the water'),
    ('dry-world', 'a huge dried-up lake bed turned to cracked salt and orange sand dunes, the ruins of old wooden stilt houses standing in the sand, dead trees, harsh sun, no water anywhere'),
    ('the-hollow', 'a vast cave town inside a mountain lit by glowing amber crystals, moss farms on the rock walls, raccoon families, small raccoon children drawing long blue lines of rain on the cave wall with chalk'),
    ('the-arc-hangar', f'inside a giant cave workshop, raccoon engineers finishing {ARC}, sparks, scaffolding, warm crystal light, a landing pod beside it'),
    ('thirst-nest', 'deep underground, a dark lake in a vast cave, hundreds of glowing pale eggs floating in the black water, crimson insect-like hive creatures with armoured shells crawling on the rocks around it, eerie red light'),
    ('nassim', f'character portrait of {NASSIM}, holding up a tiny glass bead with one drop of water inside on a cord around the neck, determined eyes, cave light'),
    ('tamsin', 'character portrait of a very old grey raccoon woman with a shawl, sitting at an old brass radio with headphones in a cave, many raccoons gathered quietly behind her listening, warm lamp light'),
    ('landing', f'dusk over a dry lake bed of brown sand, a small landing pod opened, {NASSIM} stepping out, behind them {ARC} unfolding with its lights coming on one by one, purple dusk sky'),
    ('first-drops', 'extreme close-up at dawn: tiny drops of dew running down cold silver metal coils and falling into an almost empty glass water tank, soft golden morning light'),
    ('dustmites', 'harsh noon desert: a swarm of small fast crimson insect creatures with six legs pouring out of a hole in the sand beside an old paved road, heat haze, a lone machine with four tanks in the distance'),
    ('dusk-raid', 'dark blue dusk sky, a flight of winged crimson insect creatures diving at glowing blue power masts and a domed reactor in the desert, a small raccoon in an exoskeleton flying up to meet them with jets'),
    ('water-carrier', 'a slender insect-like hive creature on four thin legs carrying a glowing green orb of water inside its translucent body, healing wounded crimson creatures around it on a desert road'),
    ('dead-shaft', 'a broken open burrow hole in desert sand revealing a short dry tunnel that ends in solid rock, glittering yellow crystals in the rubble, a raccoon in an exoskeleton looking down into it'),
    ('rockhide', f'a huge slow walking fortress creature covered in thick overlapping grey armour plates marching down a desert road toward {ARC}, a small raccoon in an exoskeleton releasing a huge blue electric blast at it'),
    ('deep-drinker', 'a colossal monster bursting up out of the desert ground, a mountain of crimson and purple armour with a glowing red core in its back, sand and rocks falling around it, a tiny raccoon figure and a machine with four tanks in the foreground for scale'),
    ('cloud', f'night, stars, {ARC} glowing softly, a single thin white cloud hanging over it lit by starlight, {NASSIM} sitting on the ladder looking up at the cloud'),
    ('second-sun', 'a gigantic white-orange blast like a second sun on a desert road at sunset, a shockwave ring of sand, silhouettes of armoured monsters, a machine with four tanks far away'),
    ('last-day', f'{ARC} roaring a huge column of white mist high into the sky, darkening clouds forming, giant armoured monsters and swarms of flying creatures approaching across the dunes, epic battle'),
    ('first-rain', f'heavy rain falling on a desert valley under dark grey clouds, {NASSIM} with the glass helmet open, face turned up to the rain, arms wide, puddles forming on cracked sand, emotional, beautiful'),
    ('below', 'deep underground, a dark still lake with glowing pale eggs floating in it, a faint crimson light, ominous and quiet, water drops falling from the cave ceiling'),
    ('sealed', f'a quiet desert valley at night after a battle, a collapsed burrow hole filled with fallen rock, {ARC} humming softly in the distance with blue lights, peaceful starry sky'),
]
CREATURES = [
    ('dustmite', 'a small fast six-legged hive creature the size of a dog, thin clawed legs, low body'),
    ('dust-walker', 'a medium four-legged walker creature with a glowing orange spitting tube growing from its back'),
    ('sand-wasp', 'a flying hive creature with four torn membrane wings spread wide and a barbed tail, orange glow'),
    ('saltback', 'a large wide armoured tank-beast covered in white crusted plates of old salt, a massive shield plate over its head'),
    ('sapper', 'a long segmented burrowing worm creature with a round mouth of drill teeth, magenta glow, half buried in sand'),
    ('water-carrier', 'a slender four-legged creature carrying a glowing green orb of water inside a translucent body'),
    ('brood-sac', 'a bloated slow creature carrying a cluster of glowing pink egg sacs on its back, six legs'),
    ('spitter', 'a low wide creature on eight short legs with a long acid tube on its back dripping green acid'),
    ('rockhide', 'a huge walking fortress creature, its back covered in thick overlapping steel-grey armour plates, some cracked'),
    ('sand-hound', 'a fast lean armoured hunter creature with two long scything blade arms and a spiked back, orange-red glow'),
    ('sky-ray', 'a huge armoured flying creature shaped like a manta ray with leathery wings spread wide, flying in a dusky sky'),
    ('deep-drinker', 'an enormous guardian creature, massive armoured body swollen with water, four thick legs, huge jaws, glowing crimson core in its back'),
    ('dune-crusher', 'a huge hulking siege creature, a wall of bone armour plates, massive tusks and a glowing purple-crimson mouth'),
]
items = [{'name': f'story-{n}', 'kind': 'scene', 'size': WIDE, 'style': 'story', 'prompt': t, 'seed': 9000 + i}
         for i, (n, t) in enumerate(SCENES)]
items += [{'name': f'beast-{n}', 'kind': 'scene', 'size': 1024, 'style': 'creature', 'prompt': t, 'seed': 9500 + i}
          for i, (n, t) in enumerate(CREATURES)]
req = {'project': 'khal-amity', 'title': 'First Rain story show: 22 scenes and 13 creature portraits',
       'mode': 'single', 'models': ['klein'], 'retries': 0, 'items': items}
json.dump(req, open(os.path.join(HERE, 'first-rain-story-art.json'), 'w', encoding='utf-8'), indent=1)
print(len(items), 'items')
