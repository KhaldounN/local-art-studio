"""Writes first-rain-enemies.json: every enemy reimagined from the First Rain story (khal-amity/docs/lore/first-rain.md),
three completely different designs each (owner, 2026-11-15), top-down, head to the right.

Three design families, one per picker look, so the owner can pick per enemy or take a whole family:
  52  desert insect    ants, beetles, wasps of the dry basin: dusty sand, rust and crimson chitin
  53  salt and stone   crabs, armadillos, boulders crusted in the white salt of the dead lakes
  54  strange hive     jellyfish, fungal and ray-like aliens with glowing breathing pores, purple and crimson
Run:  python make_first_rain_enemies.py   (then  studio.py add first-rain-enemies.json)"""
import json
import os

TOP = ('seen from directly above, looking straight down on its back, the head points to the right, '
       'the whole body in view, one single creature')
FAMILY = {
    52: 'an alien desert insect of the Thirst hive, dusty sand-brown, rust and crimson chitin with small breathing pores',
    53: 'an alien hive creature of the Thirst crusted in white salt and grey stone from dried lake beds',
    54: 'a strange alien hive creature of the Thirst, soft purple and crimson skin with glowing orange breathing pores',
}
# game key: (story name, [design 52, design 53, design 54]); the game's own key names stay (skitter = Dustmite...)
ENEMIES = {
    'skitter': ('Dustmite', [
        'a small fast six-legged mite with a flat oval shell, many thin legs spread out, tiny red eyes',
        'a tiny round pebble-like crab with a salt-white crust on its back and four short pointed legs',
        'a small flat wriggling grub with frilled edges and a ring of glowing pores along its back']),
    'strider': ('Dust Walker', [
        'a long-legged ant soldier with a big rust-red abdomen and an acid gland at its tail, four long legs',
        'a squat armoured scorpion-like crab with grey stone plates and a short spitting tube on its back',
        'a walker with three thick legs around a round body and a glowing green spout on top']),
    'hornet': ('Sand Wasp', [
        'a desert wasp with long amber wings spread wide and a striped sand-yellow and black body',
        'a dragonfly-like flyer with four thin crystal-white salt wings and a long segmented body',
        'a flying manta-moth with dusty fluttering wings covered in eye spots']),
    'bulwark': ('Saltback', [
        'a huge beetle with a heavy domed shell crusted in white salt crystals, short strong legs',
        'a giant armadillo-like creature covered in overlapping slabs of white salt',
        'a turtle-like creature with a back of jagged pink and white salt crystal spikes']),
    'leech': ('Sapper', [
        'a mole-cricket insect with big digging claws at the front and a segmented brown body',
        'a long ringed grey sandworm with a spiral drill-like mouth at its head',
        'a burrowing creature with a wide shovel-shaped head and loose sand spilling off its back']),
    'mender': ('Water Carrier', [
        'a slender ant with a swollen see-through abdomen full of glowing green water',
        'a long-legged crab carrying a round glassy water bladder on its back, glowing soft green',
        'a jellyfish-like creature walking on thin legs, its round see-through body full of glowing green water']),
    'brood': ('Brood Sac', [
        'a fat swollen termite queen with a huge pale egg-filled abdomen and a small head',
        'a big round sac-shaped crab with small dark shapes visible through its stretched pale skin',
        'a pulsing egg bag on short legs, veined skin with little creatures pressing out from inside']),
    'crawler': ('Spitter', [
        'a bombardier beetle with a long raised acid cannon tail curled forward over its body',
        'a giant snail-like creature with a stone shell and a long tube that spits acid',
        'a creature with a big yellow-green acid bulb on its back and a long nozzle-like neck dripping acid']),
    'juggernaut': ('Rockhide', [
        'a massive rhinoceros beetle with thick cracked brown armour plates and one big horn',
        'a giant walking boulder creature with heavy stone slab armour and short stumpy legs',
        'a huge armoured tortoise-like creature with a back like a cracked rock fortress, red glow in the cracks']),
    'ravager': ('Sand Hound', [
        'a fast armoured hunting spider with long legs and big fangs',
        'a lean four-legged hound-like hunter with sand-coloured plate armour and a long jaw',
        'a sleek centipede hunter with many legs and sharp mandibles, dusty red armour']),
    'wyvern': ('Sky Ray', [
        'a giant armoured flying beetle with its hard wing cases open and wide brown wings spread',
        'a huge flat manta ray shaped flyer with armoured salt-white wings spread wide',
        'a giant sky ray with wide translucent purple wings and long trailing tendrils']),
    'behemoth': ('Dune Crusher', [
        'a giant stag beetle with enormous bone-white crushing mandibles and a heavy body',
        'a huge beast like a living mammoth skeleton, heavy bone plates and two great curved tusks',
        'a massive crusher with a wide bone shield for a head, two great tusks and a ridged bone back']),
    'colossus': ('Deep Drinker', [
        'an enormous hive queen insect, a mountain of dark armour with a glowing crimson core in its back',
        'a colossal crab-like nest guardian with a huge stone shell, water dripping from its cracks, a crimson glow',
        'a gigantic leviathan with a swollen water-filled back glowing crimson inside and many thick legs']),
}

items = []
for i, (key, (story, designs)) in enumerate(ENEMIES.items()):
    for look, design in zip((52, 53, 54), designs):
        item = {'name': f'pick-{key}-{look}', 'kind': 'sprite', 'size': 768, 'seed': 12000 + i * 10 + (look - 52),
                'prompt': f'{FAMILY[look]}: {design}. It is the {story}. {TOP}'}
        if key == 'colossus':
            item.update(big=True, size=1024)
        items.append(item)

req = {'project': 'khal-amity',
       'title': 'Enemies reimagined from the First Rain story: 13 enemies x 3 designs (looks 52-54, FLUX.2 klein)',
       'mode': 'single', 'models': ['klein'], 'style': 'sprite-on-white', 'retries': 1, 'items': items}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'first-rain-enemies.json')
json.dump(req, open(out, 'w', encoding='utf-8'), indent=1)
print(f'{len(items)} pictures -> {out}')
