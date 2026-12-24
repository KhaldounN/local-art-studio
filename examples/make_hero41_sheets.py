"""The owner's hero pick, design 41 (armoured engineer gear, sealed helmet, robotic tool arm, hovering helper drone), as
5-angle turnaround sheets for the diamond view's 8 facings (owner, 2026-11-15: "work really hard on making the hero look
good, it's the thing that all the focus in the game is on"). Same words as the picked picture (make_hero_rocks_fx.py) so
it stays the same character; 4 tries, the best one is installed. Writes iso-k-hero41.json (other-architect-42..45).
"""
import json, os
from make_iso_art import ANGLE, LOOK, req, sheet_item
from make_hero_rocks_fx import HERO, SUITS

HERE = os.path.dirname(os.path.abspath(__file__))
D41 = SUITS[7]  # design 41 = other-architect-34 + 7
who = HERO.replace(', standing upright and walking toward the lower right of the picture', ', standing upright')


def sheet(seed_note):
    return (f'A character turnaround sprite sheet for a video game: the SAME character drawn five times in one row, small enough '
            f'that each view fits inside its own fifth of the picture with a wide empty white gap between views. Identical '
            f'size, colours and details in every view. {who}{D41}. {LOOK}. Every view is {ANGLE}. From left to right: 1 facing '
            f'the viewer (we see the face), 2 facing the lower right, 3 facing right (side view), 4 facing the upper right (we '
            f'see the back and right side), 5 facing away (we see the back). Plain pure white background, no shadows, no '
            f'text, no numbers, no frames.')


items = [sheet_item(f'other-architect-{42 + i}', sheet(i), 17500 + i * 7) for i in range(4)]
with open(os.path.join(HERE, 'iso-k-hero41.json'), 'w', encoding='utf-8') as f:
    json.dump(req('Hero design 41 (owner pick): 4 five-angle turnaround sheets for the diamond view (klein)', items), f, indent=1, ensure_ascii=False)
print('iso-k-hero41.json', len(items), 'pictures')
