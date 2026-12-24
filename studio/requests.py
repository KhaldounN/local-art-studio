"""Request files: what to draw. A request is a small JSON file; the runner turns it into jobs (one picture each).

{
  "project": "demo",                       which game (projects/<name>.json)
  "title": "Pine and bush without pots",
  "mode": "single",                        single | compare | chain
  "models": ["dreamshaper"],               single: one model. compare: several. chain: [draft model, finishing model]
  "chain_denoise": 0.45,                   chain only: how much the finishing model may change the draft
  "count": 1,                              pictures per item (per model)
  "style": "topdown",                      a named style from the project (adds its words to every prompt)
  "looks": {"dreamshaper": 48, "zimage": 49},  optional: fills {look} in names, one look number per model
  "checks": {"avoid_colours": [[20, 31, 55]]}, optional: tunes the automatic checks for the whole request
  "items": [
    {"name": "pick-pine-{look}", "kind": "sprite", "prompt": "...", "negative": "...",
     "init": "public/assets/sprites-png/tree-pine.png", "denoise": 0.65, "seed": 7001}
  ]
}

More optional fields. On the request: "size" (one number for a square, or [width, height]; default 1024) and
"retries" (how many times a picture that fails a check is drawn again; default 2). On an item: "style", "size",
"checks", "look", "turn" (degrees to rotate the cut-out) and "big" (true = a 512 px sprite instead of 256 px).
"init" is a starting picture (a path inside the project folder) and "denoise" says how much of it may change
(0 = nothing, 1 = everything).

Names: {model} and {look} are filled in. In compare mode a name without either gets "-<model>" added, so the
models' pictures never overwrite each other.
"""
import datetime, json, os, threading, zlib

from . import config
from .recipes import RECIPES, installed, sellable

KINDS = {'sprite', 'head', 'tile', 'fx', 'scene'}  # scene: a whole illustration, no cut-out (story art)


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def shape(req):
    """Is the request built the right way (lists where lists belong, text where text belongs)? The other checks
    only make sense when this returns an empty list."""
    if not isinstance(req, dict):
        return ['a request must be one JSON object: { ... }']
    out = []
    for key in ('project', 'title', 'mode', 'style'):
        if req.get(key) is not None and not isinstance(req[key], str):
            out.append(f'"{key}" must be text')
    models = req.get('models')
    if models is not None and not (isinstance(models, list) and all(isinstance(m, str) for m in models)):
        out.append('"models" must be a list of model names')
    for key in ('looks', 'checks'):
        if req.get(key) is not None and not isinstance(req[key], dict):
            out.append(f'"{key}" must be an object: {{ ... }}')
    items = req.get('items')
    if items is not None and not (isinstance(items, list) and all(isinstance(it, dict) for it in items)):
        return out + ['"items" must be a list of objects: [ { ... }, { ... } ]']
    for it in items or []:
        for key in ('name', 'prompt', 'negative', 'kind', 'style', 'init'):
            if it.get(key) is not None and not isinstance(it[key], str):
                out.append(f'an item\'s "{key}" must be text')
        if it.get('checks') is not None and not isinstance(it['checks'], dict):
            out.append('an item\'s "checks" must be an object: { ... }')
    return out


def problems(req, project):
    """Everything wrong with a request, in plain words (empty list = fine)."""
    out = shape(req)
    if out:
        return out
    mode = req.get('mode', 'single')
    models = req.get('models') or [project.get('default_model', 'dreamshaper')]
    if mode not in ('single', 'compare', 'chain'):
        out.append(f'Unknown mode "{mode}". Use single, compare or chain.')
    if mode == 'single' and len(models) != 1:
        out.append('Single mode needs exactly one model.')
    if mode == 'chain' and len(models) != 2:
        out.append('Chain mode needs exactly two models: the first draws the draft, the second finishes it.')
    for m in models:
        if m not in RECIPES:
            out.append(f'Unknown model "{m}". The models are: {", ".join(RECIPES)}.')
        elif not installed(m):
            out.append(f'The model "{m}" is not installed yet (see setup/download-models.bat).')
        elif project.get('for_sale') and not sellable(m):
            out.append(f'The model "{m}" has a non-commercial licence, and this project is marked as a game that may be sold.')
    if not req.get('items'):
        out.append('Add at least one thing to draw.')
    for it in req.get('items', []):
        if not it.get('name') or not it.get('prompt'):
            out.append('Every item needs a file name and a prompt.')
        if it.get('kind', 'sprite') not in KINDS:
            out.append(f'"{it.get("name")}": the kind must be one of: {", ".join(sorted(KINDS))}.')
        if it.get('init') and not os.path.exists(resolve(it['init'], project)):
            out.append(f'"{it.get("name")}": the starting picture was not found: {it["init"]}')
    for s in {req.get('style')} | {it.get('style') for it in req.get('items', [])}:
        if s and s not in project.get('styles', {}):
            out.append(f'Unknown style "{s}". This project has: {", ".join(project.get("styles", {})) or "no styles"}.')
    return out


_QUEUE_LOCK = threading.Lock()


def enqueue(text, name):
    """Put a request (its JSON text) in the queue and return its new id: "<date>-<time>-<name>".
    Two requests with the same name in the same second get "-2", "-3"... so one never replaces the other. The file
    is written under a temporary name first, so the runner never reads half a file."""
    base = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + name
    with _QUEUE_LOCK:
        n, rid = 1, base
        while any(os.path.exists(os.path.join(d, rid + ext)) for d in (config.QUEUE, config.DONE, config.FAILED, config.CANCELLED)
                  for ext in ('.json', '.json.tmp', '.result.json')):
            n += 1
            rid = f'{base}-{n}'
        tmp = os.path.join(config.QUEUE, rid + '.json.tmp')
        with open(tmp, 'x', encoding='utf-8') as f:
            f.write(text)
        os.replace(tmp, os.path.join(config.QUEUE, rid + '.json'))
    return rid


def resolve(path, project):
    return path if os.path.isabs(path) else os.path.join(project['root'], path)


def seed_for(name):
    return zlib.crc32(name.encode()) % 100000


def jobs(req, project):
    """Expand a request into jobs, grouped by model so ComfyUI swaps models as rarely as possible."""
    mode = req.get('mode', 'single')
    models = req.get('models') or [project.get('default_model', 'dreamshaper')]
    count = int(req.get('count', 1))
    looks = req.get('looks', {})
    stages = [models[0]] if mode == 'single' else models if mode == 'compare' else [models[1]]
    out = []
    for model in stages:
        for it in req['items']:
            look = it.get('look', looks.get(model, ''))
            name = it['name'].format(model=model, look=look)
            if mode == 'compare' and '{model}' not in it['name'] and '{look}' not in it['name']:
                name = f'{name}-{model}'
            style = project.get('styles', {}).get(it.get('style', req.get('style')), {})  # an item may use its own style
            prompt = ', '.join(p for p in (style.get('prefix'), it['prompt']) if p)
            negative = ', '.join(p for p in (style.get('negative'), it.get('negative')) if p)
            base_seed = it.get('seed', seed_for(it['name']))
            for v in range(1, count + 1):
                out.append({
                    'key': f'{name}__v{v}', 'name': name, 'v': v, 'model': model, 'kind': it.get('kind', 'sprite'),
                    'prompt': prompt, 'negative': negative, 'seed': base_seed + 1000 * (v - 1),
                    'init': resolve(it['init'], project) if it.get('init') else None,
                    'denoise': it.get('denoise', 1.0) if it.get('init') else 1.0,
                    'turn': it.get('turn', 0), 'big': it.get('big', False), 'size': it.get('size', req.get('size', 1024)),
                    'checks': {**project.get('checks', {}), **req.get('checks', {}), **it.get('checks', {})},
                    'retries': req.get('retries', project.get('retries', 2)),
                    'chain': {'draft_model': models[0], 'denoise': req.get('chain_denoise', 0.45)} if mode == 'chain' else None,
                })
    return out
