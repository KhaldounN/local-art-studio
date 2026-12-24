"""The web page for the studio: write a request, queue it, watch it draw, look at the results.

    studio.py web            open http://127.0.0.1:8765 in a browser
    studio.py web 9000       the same on another port

It uses only Python's own web server (no extra installs) and listens on this computer only (127.0.0.1).
It never draws by itself: it puts request files in the queue, the same as "studio.py add", and can start the runner
(the separate window that does the drawing).
"""
import io, json, os, re, shutil, subprocess, sys, time, urllib.parse, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import config
from .recipes import LICENCES, RECIPES, installed
from .requests import KINDS, enqueue, jobs, problems, shape

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web.html')
RUN_BAT = os.path.join(config.STUDIO, 'run-studio.bat')
IMAGES = ('.png', '.jpg', '.jpeg', '.webp')  # what a starting picture may be
NAME_OK = r'[A-Za-z0-9 _.-]+'                # what a picture's file name may be made of
MAX_BODY = 1_000_000                         # the biggest request the page may send, in bytes
SHOWN_DONE = 40                              # how many finished requests the page lists
THUMBS = {}     # (path, modified time) -> small PNG, so a big gallery stays quick
SUMMARIES = {}  # (result file, modified time) -> its line in the Finished list
LAUNCH = {'proc': None, 'time': 0.0, 'checked': 0.0, 'waiting': ''}  # the runner window this page opened


def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def read_dict(path):
    """A JSON file as a dict; an empty dict when it is missing, broken or not an object."""
    d = read_json(path)
    return d if isinstance(d, dict) else {}


def runner_running():
    """Is the runner drawing right now? (Its lock file names a process that still exists and is "studio.py run".)"""
    try:
        import psutil
        with open(config.LOCK) as f:
            pid = int(f.read())
        return config.is_runner(psutil.Process(pid).cmdline())
    except Exception:  # noqa: BLE001 - no lock, no such process, or psutil missing
        return False


def launcher_waiting():
    """'' or why the runner window is open but not drawing yet: 'starting', or 'waiting' for the graphics card
    (run-studio.bat can wait for an optional GPU queue before it starts the runner). Looks at the window's own
    processes, so it also sees a run-studio.bat that was started by a double-click."""
    now = time.time()
    if now - LAUNCH['checked'] < 2:
        return LAUNCH['waiting']
    what = 'starting' if LAUNCH['proc'] is not None and LAUNCH['proc'].poll() is None and now - LAUNCH['time'] < 15 else ''
    try:
        import psutil
        bat = os.path.normcase(RUN_BAT)
        for p in psutil.process_iter(['name']):
            try:
                if (p.info['name'] or '').lower() != 'cmd.exe' or bat not in os.path.normcase(' '.join(p.cmdline())):
                    continue
                kids = [c.name().lower() for c in p.children()]
            except Exception:  # noqa: BLE001 - a process that ended meanwhile, or one we may not look at
                continue
            if any(k.startswith('powershell') or k.startswith('pwsh') for k in kids):
                what = 'waiting'
            elif any(k.startswith('python') for k in kids):
                what = what or 'starting'
    except ImportError:
        pass
    LAUNCH.update(checked=now, waiting=what)
    return what


def count_pictures(req, proj):
    return len(jobs(req, proj)) * (2 if req.get('mode') == 'chain' else 1)


def is_draft(pic):
    return '-draft__' in str(pic.get('file', ''))


def done_summary(name):
    """One line of the Finished list (remembered until the result file changes: the page asks every few seconds)."""
    path = os.path.join(config.DONE, name)
    try:
        key = (path, os.path.getmtime(path))
    except OSError:
        return None
    if key not in SUMMARIES:
        res = read_dict(path)
        pics = [p for p in res.get('pictures') or [] if isinstance(p, dict) and not is_draft(p)]
        if len(SUMMARIES) > 400:
            SUMMARIES.clear()
        SUMMARIES[key] = {'id': name[:-12], 'title': str(res.get('title') or ''), 'project': str(res.get('project') or ''),
                          'mode': str(res.get('mode') or ''), 'finished': str(res.get('finished') or ''),
                          'pictures': len(pics), 'flagged': sum(p.get('status') != 'ok' for p in pics)}
    return SUMMARIES[key]


def state():
    """Everything the page shows that changes: runner, queue, finished and failed requests."""
    status = read_dict(config.STATUS) or {'state': 'never run'}
    running = runner_running()
    queue = []
    for f in sorted(os.listdir(config.QUEUE)):
        if f.endswith('.json'):
            req = read_dict(os.path.join(config.QUEUE, f))
            items = req.get('items')
            drawing = running and status.get('request') == f[:-5]
            queue.append({'id': f[:-5], 'title': str(req.get('title') or ''), 'project': str(req.get('project') or ''),
                          'items': len(items) if isinstance(items, list) else 0, 'drawing': drawing,
                          'locked': drawing or (running and not queue)})  # the runner takes the first one next
    names = sorted((f for f in os.listdir(config.DONE) if f.endswith('.result.json')), reverse=True)
    done = [d for d in (done_summary(f) for f in names[:SHOWN_DONE]) if d]
    failed = []
    for f in sorted((f for f in os.listdir(config.FAILED) if f.endswith('.error.txt')), reverse=True)[:10]:
        rid = f[:-10]
        failed.append({'id': rid, 'title': str(read_dict(os.path.join(config.FAILED, rid + '.json')).get('title') or ''),
                       'error': read_text(os.path.join(config.FAILED, f))})
    return {'status': status, 'running': running, 'waiting': '' if running else launcher_waiting(),
            'queue': queue, 'done': done, 'done_total': len(names), 'failed': failed}


def read_text(path, limit=600):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return f.read(limit).strip()
    except OSError:
        return ''


def project_problem(name):
    """'' when the project can be used on this computer, else why not (in plain words)."""
    try:
        root = config.project(name, make=False)['root']
    except config.ProjectError as e:
        return str(e)
    drive = os.path.splitdrive(os.path.abspath(root))[0]
    if drive and not os.path.exists(drive + os.sep):
        return f'its folder is on a drive this computer does not have: {root}'
    return ''


def setup():
    """What the page needs once: the models and the projects."""
    models = [{'key': k, 'label': r['label'], 'family': r['family'], 'licence': r['licence'],
               'sell': LICENCES[r['licence']]['sell'], 'note': LICENCES[r['licence']]['note'],
               'installed': installed(k), 'strengths': r['strengths']} for k, r in RECIPES.items()]
    projects = []
    for name in config.project_names():
        p = read_dict(os.path.join(config.PROJECTS, name + '.json'))
        styles = p.get('styles') if isinstance(p.get('styles'), dict) else {}
        projects.append({'key': name, 'name': str(p.get('name') or name), 'for_sale': bool(p.get('for_sale')),
                         'default_model': str(p.get('default_model') or 'dreamshaper'), 'styles': sorted(styles),
                         'problem': project_problem(name)})
    return {'models': models, 'projects': projects, 'kinds': sorted(KINDS), 'shown_done': SHOWN_DONE,
            'comfy_found': config.COMFY_FOUND}


def result(rid):
    """The pictures of a request and where it stands:
    waiting | drawing | finished | cancelled | failed | unknown (no request with that id)."""
    res = read_json(os.path.join(config.DONE, rid + '.result.json'))
    if isinstance(res, dict):
        res['state'] = 'finished'
        return res
    out = {'request': rid, 'title': '', 'project': '', 'mode': 'single', 'finished': '', 'pictures': [], 'state': 'unknown'}
    for where, folder in (('waiting', config.QUEUE), ('failed', config.FAILED), ('cancelled', config.CANCELLED)):
        path = os.path.join(folder, rid + '.json')
        if rid and os.path.exists(path):
            req = read_dict(path)
            out.update(state=where, title=str(req.get('title') or ''), project=str(req.get('project') or ''),
                       mode=str(req.get('mode') or 'single'),
                       models=[m for m in req.get('models') or [] if isinstance(m, str)] if isinstance(req.get('models'), list) else [])
            if where == 'waiting':
                if runner_running() and read_dict(config.STATUS).get('request') == rid:
                    out['state'] = 'drawing'
                try:  # how many pictures there will be (in chain mode half of them are drafts, drawn first)
                    out['expected'] = count_pictures(req, config.project(out['project'], make=False))
                except Exception:  # noqa: BLE001 - a request that cannot be worked out: the runner will say why
                    pass
            if where == 'failed':
                out['reason'] = read_text(os.path.join(folder, rid + '.error.txt'))
            break
    if out['state'] in ('waiting', 'drawing'):
        prog = read_dict(os.path.join(config.LOGS, rid + '.progress.json'))
        out['pictures'] = [p for p in prog.values() if isinstance(p, dict)]
    return out


def whole(v, low, high):
    return isinstance(v, int) and not isinstance(v, bool) and low <= v <= high


def number(v, low, high):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and low <= v <= high


def size_ok(v):
    return whole(v, 256, 2048) or (isinstance(v, list) and len(v) == 2 and all(whole(n, 256, 2048) for n in v))


def limits(req):
    """The extra rules for a request that comes from the web page (the page is stricter than a hand-written file)."""
    out = []
    if not isinstance(req.get('title'), str) or not req['title'].strip():
        out.append('Give the request a title.')
    elif len(req['title']) > 120:
        out.append('The title is too long (120 letters at most).')
    if 'count' in req and not whole(req['count'], 1, 20):
        out.append('Pictures per item must be a whole number from 1 to 20.')
    if 'size' in req and not size_ok(req['size']):
        out.append('Size must be between 256 and 2048 pixels.')
    if 'chain_denoise' in req and not number(req['chain_denoise'], 0, 1):
        out.append('Chain strength must be a number from 0 to 1.')
    if 'retries' in req and not whole(req['retries'], 0, 5):
        out.append('Retries must be a whole number from 0 to 5.')
    if any(not isinstance(v, (str, int)) or isinstance(v, bool) for v in (req.get('looks') or {}).values()):
        out.append('Every value in "looks" must be a number or a short text.')
    items = req.get('items') or []
    if len(items) > 200:
        out.append('One request can hold 200 items at most. Split it into several requests.')
    for it in items:
        name = it.get('name') or ''
        who = f'"{name}"' if name else 'An item'
        if name and not re.fullmatch(NAME_OK, re.sub(r'\{(model|look)\}', '', name) or 'x'):
            out.append(f'{who}: a file name may only use letters, numbers, spaces, - _ and . '
                       '(the fields {model} and {look} are also allowed).')
        if 'denoise' in it and not number(it['denoise'], 0, 1):
            out.append(f'{who}: the strength must be a number from 0 to 1.')
        if 'seed' in it and not whole(it['seed'], 0, 2 ** 31 - 1):
            out.append(f'{who}: the seed must be a whole number from 0 to 2147483647.')
        if 'size' in it and not size_ok(it['size']):
            out.append(f'{who}: size must be between 256 and 2048 pixels.')
        if 'turn' in it and not number(it['turn'], -360, 360):
            out.append(f'{who}: "turn" must be a number of degrees.')
        if 'big' in it and not isinstance(it['big'], bool):
            out.append(f'{who}: "big" must be true or false.')
        if 'look' in it and (not isinstance(it['look'], (str, int)) or isinstance(it['look'], bool)):
            out.append(f'{who}: "look" must be a number or a short text.')
    return out


def init_problem(init, proj):
    """A starting picture named on the web page must be a picture file inside the project's own folder."""
    if os.path.isabs(init) or init[:1] in '\\/' or re.match(r'[A-Za-z]:', init):
        return 'write the path from inside the project folder, for example art/tree.png (not a full path)'
    root = os.path.normcase(os.path.realpath(proj['root']))
    full = os.path.normcase(os.path.realpath(os.path.join(root, init)))
    try:
        inside = os.path.commonpath([root, full]) == root
    except ValueError:  # another drive
        inside = False
    if not inside:
        return 'the picture must be inside the project folder'
    if not full.endswith(IMAGES):
        return 'it must be a picture file (' + ', '.join(IMAGES) + ')'
    if not os.path.isfile(full):
        return f'no such picture in the project folder: {init}'
    return None


def add(req, dry):
    """Check a request; queue it unless this is only a check. Returns what to tell the person."""
    bad = shape(req)
    if not bad and req.get('project') not in config.project_names():
        bad = ['Choose a project.']
    bad = bad or limits(req)
    if bad:
        return {'ok': False, 'problems': bad}
    try:
        proj = config.project(req['project'], make=not dry)  # only a check: do not create the project's folders
    except config.ProjectError as e:
        return {'ok': False, 'problems': [str(e)]}
    checked = dict(req, items=[])
    for it in req.get('items') or []:
        why = init_problem(it['init'], proj) if it.get('init') else None
        if why:
            bad.append(f'"{it.get("name") or "An item"}": start from picture: {why}.')
        checked['items'].append({k: v for k, v in it.items() if not (why and k == 'init')})
    bad += problems(checked, proj)
    if bad:
        return {'ok': False, 'problems': bad}
    todo = jobs(req, proj)
    names = [j['name'] for j in todo if j['v'] == 1]
    for name in dict.fromkeys(names):
        if not re.fullmatch(NAME_OK, name):
            bad.append(f'"{name}": a file name may only use letters, numbers, spaces, - _ and .')
        elif names.count(name) > 1:
            bad.append(f'Two items would be saved under the same file name "{name}". Give each item its own name.')
    if bad:
        return {'ok': False, 'problems': bad}
    n = count_pictures(req, proj)
    if dry:
        return {'ok': True, 'pictures': n}
    slug = re.sub(r'[^a-z0-9]+', '-', req['title'].lower()).strip('-')[:40].strip('-') or 'request'
    return {'ok': True, 'pictures': n, 'id': enqueue(json.dumps(req, indent=1), slug)}


def cancel(rid):
    """Take a waiting request out of the queue (kept in requests/cancelled). Not the one being drawn, and not the
    first in line while the runner works: the runner may be picking it up at this moment."""
    rid = os.path.basename(rid)
    path = os.path.join(config.QUEUE, rid + '.json')
    if not rid or not os.path.exists(path):
        return {'ok': False, 'problems': ['That request is no longer in the queue.']}
    if runner_running():
        queue = sorted(f for f in os.listdir(config.QUEUE) if f.endswith('.json'))
        if read_dict(config.STATUS).get('request') == rid or queue[:1] == [rid + '.json']:
            return {'ok': False, 'problems': ['That request is being drawn right now, so it cannot be cancelled here. '
                                              'To stop it, close the runner window.']}
    os.makedirs(config.CANCELLED, exist_ok=True)
    try:
        shutil.move(path, os.path.join(config.CANCELLED, rid + '.json'))
    except FileNotFoundError:
        return {'ok': False, 'problems': ['That request is no longer in the queue.']}
    return {'ok': True}


def start_runner():
    """Start the runner (the separate window that does the drawing), so it keeps drawing if this page is closed."""
    if runner_running():
        return {'ok': True, 'note': 'The runner is already drawing. It picks up new requests by itself.'}
    LAUNCH['checked'] = 0
    waiting = launcher_waiting()
    if waiting:
        return {'ok': True, 'note': 'The runner window is already open and waiting for the graphics card to be free. '
                                    'It starts drawing by itself.' if waiting == 'waiting' else
                                    'The runner is already starting. Give it a few seconds.'}
    if os.name == 'nt' and os.path.exists(RUN_BAT):
        # its own minimized window, which closes by itself when the queue is empty
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 7  # minimized, without taking the keyboard away from the browser
        proc = subprocess.Popen(['cmd', '/c', RUN_BAT], cwd=config.STUDIO, startupinfo=si,
                                creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        proc = subprocess.Popen([sys.executable, os.path.join(config.STUDIO, 'studio.py'), 'run'], cwd=config.STUDIO)
    LAUNCH.update(proc=proc, time=time.time(), checked=0)
    return {'ok': True, 'note': 'The runner is starting in its own small window (look for it in the taskbar). '
                                'The first picture of each model takes the longest, because the model has to load.'}


def picture(project, name, where, small):
    """One picture from a project's processed or rejected folder: (its bytes, a tag that changes when the file does)."""
    if project not in config.project_names() or where not in ('processed', 'rejected'):
        return None
    try:
        folder = config.project(project, make=False)[where]  # only reading: never create folders here
        path = os.path.join(folder, os.path.basename(name))  # basename: never leave the folder
        if not path.lower().endswith('.png'):
            return None
        info = os.stat(path)
    except (OSError, config.ProjectError):
        return None
    tag = f'"{info.st_mtime_ns:x}-{info.st_size:x}{"-s" if small else ""}"'
    if not small:
        with open(path, 'rb') as f:
            return f.read(), tag
    key = (path, info.st_mtime_ns)
    if key not in THUMBS:
        try:
            from PIL import Image
            im = Image.open(path)
            im.thumbnail((360, 360))
            buf = io.BytesIO()
            im.save(buf, 'PNG')
            data = buf.getvalue()
        except Exception:  # noqa: BLE001 - no Pillow or a broken file: send the picture as it is
            with open(path, 'rb') as f:
                data = f.read()
        if len(THUMBS) > 600:
            THUMBS.clear()
        THUMBS[key] = data
    return THUMBS[key], tag


class Handler(BaseHTTPRequestHandler):
    server_version = 'LocalArtStudio'

    def log_message(self, *args):  # keep the window quiet
        pass

    def local(self):
        """Only this page, opened on this computer, may talk to the studio. The address the browser used (Host) and
        the page that sent the request (Origin, when the browser names it) must both be this server itself. That
        stops other websites, and other programs' pages on this computer, from queueing or cancelling requests."""
        port = self.server.server_address[1]
        mine = [f'{h}:{port}' for h in ('127.0.0.1', 'localhost')] + (['127.0.0.1', 'localhost'] if port == 80 else [])
        origin = self.headers.get('Origin')
        return (self.headers.get('Host') or '') in mine and (origin is None or origin in [f'http://{m}' for m in mine])

    def send(self, code, body, kind='application/json', tag=None):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        # pictures: the browser may keep them but must ask each time whether they changed (a redraw has the same name)
        self.send_header('Cache-Control', 'no-cache' if tag else 'no-store')
        if tag:
            self.send_header('ETag', tag)
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_GET(self):
        if not self.local():
            return self.send(403, {'error': 'This page only answers its own browser tab on this computer.'})
        url = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        try:
            if url.path == '/':
                with open(PAGE, 'rb') as f:
                    return self.send(200, f.read(), 'text/html; charset=utf-8')
            if url.path == '/api/setup':
                return self.send(200, setup())
            if url.path == '/api/state':
                return self.send(200, state())
            if url.path == '/api/result':
                return self.send(200, result(os.path.basename(q.get('id', ''))))
            if url.path == '/img':
                found = picture(q.get('project', ''), q.get('file', ''), q.get('where', 'processed'), q.get('small') == '1')
                if not found:
                    return self.send(404, {'error': 'no such picture'})
                if self.headers.get('If-None-Match') == found[1]:
                    self.send_response(304)
                    self.send_header('ETag', found[1])
                    self.send_header('Cache-Control', 'no-cache')
                    return self.end_headers()
                return self.send(200, found[0], 'image/png', tag=found[1])
            return self.send(404, {'error': 'not found'})
        except Exception as e:  # noqa: BLE001 - tell the page instead of dropping the connection
            return self.send(500, {'error': f'The studio hit a problem: {type(e).__name__}: {e}'})

    def do_POST(self):
        if not self.local() or self.headers.get_content_type() != 'application/json':
            return self.send(403, {'error': 'This page only answers its own browser tab on this computer.'})
        try:
            size = int(self.headers.get('Content-Length') or '')
        except ValueError:
            size = -1
        if not 0 <= size <= MAX_BODY:
            self.close_connection = True  # the body is not read, so this connection cannot be used again
            return self.send(413, {'error': 'That request is too big for the web page.'})
        try:
            body = json.loads(self.rfile.read(size) or b'{}')
        except ValueError:
            body = None
        if not isinstance(body, dict):
            return self.send(400, {'error': 'The page sent something the studio does not understand.'})
        try:
            if self.path == '/api/add':
                return self.send(200, add(body.get('request'), bool(body.get('dry'))))
            if self.path == '/api/cancel':
                return self.send(200, cancel(str(body.get('id', ''))))
            if self.path == '/api/start':
                return self.send(200, start_runner())
            return self.send(404, {'error': 'not found'})
        except Exception as e:  # noqa: BLE001
            return self.send(500, {'error': f'The studio hit a problem: {type(e).__name__}: {e}'})


class Server(ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows "reuse" would let a second copy share the port without any error
    daemon_threads = True


def main(port=8765, open_browser=True):
    try:
        port = int(port)
    except ValueError:
        print(f'"{port}" is not a port number. Example: studio.py web 9000')
        return 1
    url = f'http://127.0.0.1:{port}'
    try:
        server = Server(('127.0.0.1', port), Handler)
    except OSError:
        print(f'Port {port} is already in use: the studio page is probably open already. Opening {url}')
        print(f'(If another program uses that port, choose a different one: studio.py web {port + 1})')
        if open_browser:
            webbrowser.open(url)
        return 0
    print(f'Local Art Studio is open at {url}  (close this window or press Ctrl+C to stop the page)')
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0
