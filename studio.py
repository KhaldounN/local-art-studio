"""Local Art Studio: one queue for all game art, many local models.

    studio.py add <request.json>       check a request and put it in the queue (prints any problems)
    studio.py run                       draw everything in the queue (or double-click run-studio.bat)
    studio.py status                    what the runner is doing, and what is queued
    studio.py models                    the models, whether they are installed, and their licences
    studio.py page <request-id> <out.html>   a page showing a finished request (compare mode: one column per model)
    studio.py find <name>               the catalogue records for a picture (prompt, model, seed...)
    studio.py web [port]                the web page: write requests, watch the queue, see results (or open-studio.bat)
    studio.py comfy                     the ComfyUI folder the studio uses (set COMFYUI_DIR to change it)

Run it with the studio's own Python:  .venv\\Scripts\\python.exe studio.py ...
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # ComfyUI's own Python does not add this folder by itself

from studio import config
from studio.recipes import LICENCES, RECIPES, installed


def add(path):
    from studio.requests import enqueue, jobs, problems, shape
    try:
        with open(path, encoding='utf-8') as f:
            text = f.read()
        req = json.loads(text)
        bad = shape(req)
        if not bad:
            proj = config.project(str(req.get('project', '')))
            bad = problems(req, proj)
    except (OSError, ValueError, config.ProjectError) as e:
        bad = [str(e)]
    if bad:
        print('Not queued. Problems:\n  - ' + '\n  - '.join(bad))
        return 1
    name = re.sub(r'[^A-Za-z0-9._-]+', '-', os.path.splitext(os.path.basename(path))[0]) or 'request'
    rid = enqueue(text, name)
    n = len(jobs(req, proj)) * (2 if req.get('mode') == 'chain' else 1)
    print(f'Queued {rid}: {n} pictures. Start (or leave running) run-studio.bat.')
    return 0


def status():
    s = json.load(open(config.STATUS, encoding='utf-8')) if os.path.exists(config.STATUS) else {'state': 'never run'}
    print(json.dumps(s, indent=1))
    q = sorted(os.listdir(config.QUEUE))
    print(f'queued: {len(q)}' + ''.join(f'\n  {f}' for f in q))


def models():
    for k, r in RECIPES.items():
        lic = LICENCES[r['licence']]
        print(f'{k:12} {r["label"]:28} {"installed" if installed(k) else "NOT installed":14} {r["licence"]:26} '
              f'{"can sell" if lic["sell"] else "NO selling"}')


def find(name):
    found = 0
    for proj_name in config.project_names():
        try:
            p = config.project(proj_name, make=False)  # only reading: never create a project's folders here
            if not os.path.exists(p['catalogue']):
                continue
            with open(p['catalogue'], encoding='utf-8') as f:
                for line in f:
                    r = json.loads(line)
                    if name in r.get('file', ''):
                        print(json.dumps(r, indent=1))
                        found += 1
        except (OSError, ValueError, config.ProjectError) as e:
            print(f'(skipped project "{proj_name}": {e})')
    if not found:
        print(f'No picture with "{name}" in its file name.')


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 0
    cmd = argv[1]
    if cmd in ('add', 'find') and len(argv) < 3 or cmd == 'page' and len(argv) < 4:
        print(__doc__)
        return 1
    if cmd == 'add':
        return add(argv[2])
    if cmd == 'run':
        from studio import runner
        return runner.main()
    if cmd == 'status':
        return status()
    if cmd == 'models':
        return models()
    if cmd == 'page':
        from studio import page
        return page.build(argv[2], argv[3])
    if cmd == 'find':
        return find(argv[2])
    if cmd == 'comfy':
        print(config.COMFY)
        return 0
    if cmd == 'web':
        from studio import web
        return web.main(*argv[2:3])
    print(__doc__)
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv) or 0)
