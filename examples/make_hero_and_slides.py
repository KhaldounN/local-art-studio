"""Hero options and the story intro slides (owner, 2026-11-15).

hero:   "a lot of options for the hero, how it would look inside the game ... keep the lore in mind": 12 designs of
        Nassim (docs/lore/first-rain.md) in the diamond view's angle, one picture each -> other-architect-22..33
slides: "when the player logs into the game, a very condensed explanation of the story, a couple of slides ...
        generate some art options for them, keep it light": 5 slides x 2 new paintings -> story-slide-<n>-<2|3>
        (option 1 of each slide is the matching story-show painting, cropped: made by the game's art tools)

Writes iso-b2-hero.json and iso-b3-slides.json. They are queued and then renamed to sort right after iso-b-main (the
runner takes the queue in file-name order), so they come before the 96-picture options batch.
Run:  .venv\\Scripts\\python.exe examples\\make_hero_and_slides.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

# the same rules as make_iso_art.py (one look for the whole diamond-view set)
ANGLE = ('seen from above at a classic isometric real-time strategy game angle, the camera about 30 degrees above the ground '
         'looking down at the front corner, three-quarter isometric view')
LOOK = ('2D hand-painted video game sprite art, crisp clean shapes, bold readable silhouette, rich colour, '
        'lit by bright desert sun from the upper left, soft shading')
ALONE = 'one single character, the whole body in view, centred, isolated on a plain pure white background, no shadow'
NASSIM = ('Nassim, a young raccoon engineer, clearly a raccoon: grey-brown fur, a black bandit mask around the eyes, small '
          'round ears and a striped ringed tail, standing upright and walking toward the lower right of the picture. '
          'Nassim wears a building suit: a light frame with two small jets on the back for flying, a welding beam tool '
          'on one arm, a small light gun on the other arm, and a tiny glass bead holding one drop of water on a cord '
          'around the neck')
DESIGNS = [  # each one a different take on the same lore
    'a sand-coloured exoskeleton suit with a round glass helmet visor pushed open, brave and calm',
    'a patched miner suit from the cave town, a headlamp, moss-green cloth and leather straps, practical and humble',
    'a sleek steel-teal engineer suit with cyan glowing light strips, matching the colony machines',
    'heavy welder armour with a big welding mask flipped up, a few sparks from the welding beam',
    'a light scout suit with flight goggles, a long scarf blowing in the wind, a compact jet pack',
    'a technician look with a tool belt full of wrenches and a backpack of pipes and valves',
    'a rain-blue hooded cloak over the suit, the water bead glowing softly, hopeful',
    'a sturdy exoskeleton with short mechanical leg braces and a bigger arm gun, strong and steady',
    'desert travel wraps over light armour, sun-bleached cloth, a water flask, a wanderer',
    'a pilot jumpsuit with a radio headset and a small antenna on the backpack, talking to home',
    'a young cheerful look in a slightly oversized suit with big boots and bright orange details',
    'a battle-worn look, scratched and dented armour plates, a determined face, steady and stubborn',
]

STORY = ('cinematic painted illustration for a video game intro, warm storybook mood, rich colour, painterly brushwork, '
         'wide shot, no text, no letters, no words, no signature, no logo, no watermark, no frame')
SLIDES = [  # the owner's outline, in five pictures
    'a green lush valley full of water: a wide blue lake and rivers, green fields, wooden stilt houses of a raccoon '
    'people, small fishing boats, sunny and peaceful',
    'night over the green lake valley: glowing crimson alien seeds fall from space like meteors, then a swarm of '
    'crimson insect-like aliens burrows into the ground and drags the water down deep under the earth',
    'the same valley turned into a dry desert: the lake bed is cracked mud and sand dunes, dead trees, empty stilt '
    'houses, a harsh white sun',
    'generations of raccoons living in a harsh underground cave town of tunnels, lit by small lamps, moss farms on the '
    'walls, families working hard together, tired but hopeful',
    'raccoon engineers finishing a gigantic machine called the ARC in a vast cave hangar: a huge fortified hexagonal '
    'water pump with condenser towers and pipes, glowing cyan water lines, ready to bring the rain back',
]

hero = [{'name': f'other-architect-{22 + i}', 'kind': 'sprite', 'big': True, 'size': 1024, 'seed': 13900 + i,
         'prompt': f'{LOOK}. {NASSIM}. This design: {d}. {ANGLE}. {ALONE}'} for i, d in enumerate(DESIGNS)]
slides = [{'name': f'story-slide-{n + 1}-{k}', 'kind': 'scene', 'size': [1344, 768], 'seed': 14000 + n * 10 + k,
           'prompt': f'{STORY}. {s}'} for n, s in enumerate(SLIDES) for k in (2, 3)]

for fname, title, items in (('iso-b2-hero.json', 'Hero options: 12 Nassim designs from the lore, diamond-view angle (klein)', hero),
                            ('iso-b3-slides.json', 'Story intro slides: 5 slides x 2 new paintings (klein)', slides)):
    with open(os.path.join(HERE, fname), 'w', encoding='utf-8') as f:
        json.dump({'project': 'khal-amity', 'title': title, 'mode': 'single', 'models': ['klein'], 'style': 'iso-plain',
                   'retries': 1, 'items': items}, f, indent=1, ensure_ascii=False)
    print(fname, len(items), 'pictures')
