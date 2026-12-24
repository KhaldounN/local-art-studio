"""The queue runner: works through requests/queue one request at a time, one picture at a time.

- Memory guard: before each picture it waits until MIN_FREE_RAM_GB is free (empties ComfyUI's memory, and after
  10 minutes restarts ComfyUI, if that's what holds it).
- Pause switch (optional, see GAMING_FLAG in config.py): while that file exists it stops ComfyUI and waits.
- Resumable: every finished picture is noted in logs/<request>.progress.json, so after a crash or restart it carries
  on where it stopped.
- Every picture is checked (checks.py); failures are redrawn with a new seed, and the failed drafts kept in rejected/.
- Every picture gets a catalogue record: prompt, model, seed, settings, licence, time, check results.
"""
import datetime, json, os, shutil, sys, time, traceback

import psutil
from PIL import Image

from . import checks, comfy
from .config import (DONE, FAILED, GAMING_FLAG, LOCK, LOGS, MIN_FREE_RAM_GB, QUEUE, STATUS, ProjectError, is_runner,
                     project)
from .finish import finish
from .recipes import RECIPES
from .requests import jobs, load, problems

LOG = os.path.join(LOGS, 'runner.log')

# Optional: progress reports for the author's own job monitor (a private helper script that writes one small status
# file per request). It is not part of this project: on a computer without it the import fails quietly and
# reporting is skipped. Nothing else depends on it.
try:
    sys.path.insert(0, os.path.join(os.path.expanduser('~'), '.claude', 'scripts', 'jobstatus'))
    import jobstatus
except Exception:  # noqa: BLE001
    jobstatus = None


def reporter(rid, req, total, done):
    if jobstatus is None:
        return None
    try:
        r = jobstatus.Job(f'studio-{rid}', req.get('title') or rid, kind='art', project=req.get('project', ''),
                          unit='pictures', log=LOG, lease='Game Studio')
        return r.start(step='starting', total=total, detail=f'{len(req.get("items") or [])} items').progress(done=done, force=True)
    except Exception:  # noqa: BLE001
        return None


def log(msg):
    line = f'{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}'
    print(line, flush=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def status(**kw):
    kw['updated'] = datetime.datetime.now().isoformat(timespec='seconds')
    with open(STATUS, 'w', encoding='utf-8') as f:
        json.dump(kw, f, indent=1)


def free_gb():
    return psutil.virtual_memory().available / 2 ** 30


def wait_for_memory():
    t0 = time.time()
    restarted = False
    while free_gb() < MIN_FREE_RAM_GB:
        if time.time() - t0 < 5:
            log(f'memory guard: {free_gb():.1f} GB free, waiting for {MIN_FREE_RAM_GB} GB')
            comfy.free()
        if not restarted and time.time() - t0 > 60 and comfy.alive():
            log('memory guard: still low after a minute, restarting ComfyUI to give its memory back (it creeps up picture by picture)')
            comfy.stop()
            restarted = True
        time.sleep(15)


def wait_while_gaming():
    """The optional pause switch (config.GAMING_FLAG): while that file exists, stop ComfyUI and wait."""
    if os.path.exists(GAMING_FLAG):
        log('gaming mode is on: stopping ComfyUI and waiting')
        comfy.stop()
        while os.path.exists(GAMING_FLAG):
            time.sleep(60)
        log('gaming mode is off: carrying on')


def prepare_init(path, out_dir):
    """A cut-out sprite (transparent background) is set on a white 1024 square first: image models can't read
    transparency. Other pictures are used as they are."""
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P') and im.convert('RGBA').getextrema()[3][0] < 250:
        im = im.convert('RGBA')
        im.thumbnail((860, 860))
        bg = Image.new('RGBA', (1024, 1024), (255, 255, 255, 255))
        bg.alpha_composite(im, ((1024 - im.width) // 2, (1024 - im.height) // 2))
        path = os.path.join(out_dir, 'init-' + os.path.basename(path))
        bg.convert('RGB').save(path)
    return path


def archive_old(proj, key, keep_raw):
    """A finished picture with the same name already exists: move it to the archive, never delete it.
    (The raw file was already overwritten by the new drawing, so the old raw is kept in rejected/ by the retries
    or was archived with the processed one in earlier runs.)"""
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    old = os.path.join(proj['processed'], key + '.png')
    if os.path.exists(old):
        shutil.move(old, os.path.join(proj['archive'], f'processed-{key}-{stamp}.png'))


def start_point(job, proj):
    """(starting picture or None, denoise). Chain: the draft model's picture of this item."""
    if job['chain']:
        draft_key = job['key'].replace(job['name'], job['name'] + '-draft', 1)
        return os.path.join(proj['raw'], draft_key + '.png'), job['chain']['denoise']
    return job['init'], job['denoise']


def draw_raw(job, proj, seed):
    """Draw one raw picture, no cut-out yet. Returns the seconds it took."""
    raw_path = os.path.join(proj['raw'], job['key'] + '.png')
    tmp_dir = os.path.join(proj['raw'], '_work')
    os.makedirs(tmp_dir, exist_ok=True)
    init, denoise = start_point(job, proj)
    wait_for_memory()
    comfy.start()  # (before the upload: the upload goes to ComfyUI)
    init_name = comfy.upload(prepare_init(init, tmp_dir)) if init else None
    graph = RECIPES[job['model']]['build'](job['prompt'], job['negative'], seed, job['size'], init_name, denoise)
    return comfy.run(graph, raw_path)


def draw_group(group, proj, rid, on_done, on_status):
    """All pictures of ONE model, in two phases per round, so each model is loaded once per round:
    A) draw every picture with the image model; B) cut them all out (BiRefNet, also on the card) and check them.
    Pictures that fail a check are drawn again with a new seed in the next round (up to `retries` rounds).
    (One picture at a time swapped the image model and BiRefNet on the 6 GB card for every picture: ~4x slower.)"""
    tries = {j['key']: [] for j in group}
    # drawings already made for this request (a restart in the middle of phase A keeps them: 2026-11-14, eight scenes
    # were nearly drawn again because only finished, cut-out pictures were remembered)
    drawn_path = os.path.join(LOGS, rid + '.drawn.json')
    drawn = json.load(open(drawn_path, encoding='utf-8')) if os.path.exists(drawn_path) else {}
    pending, attempt = list(group), 0
    while pending:
        for n, job in enumerate(pending, 1):  # phase A
            raw_path = os.path.join(proj['raw'], job['key'] + '.png')
            if attempt == 0 and job['key'] in drawn and os.path.exists(raw_path):
                tries[job['key']].append({**drawn[job['key']], 'problems': []})
                continue  # drawn before a restart: keep it
            if attempt == 0 and os.path.exists(raw_path):  # an older drawing of this name: archive it first
                shutil.move(raw_path, os.path.join(proj['archive'], f'raw-{job["key"]}-{datetime.datetime.now():%Y%m%d-%H%M%S}.png'))
            wait_while_gaming()
            on_status(job, f'drawing {n}/{len(pending)}' + (f' (redraw round {attempt})' if attempt else ''))
            seed = job['seed'] + 7919 * attempt
            try:
                secs = draw_raw(job, proj, seed)
            except Exception as e:  # noqa: BLE001
                log(f'  {job["key"]}: ERROR {e}; restarting ComfyUI and trying once more')
                log(traceback.format_exc(limit=3))
                comfy.stop()
                time.sleep(5)
                try:
                    secs = draw_raw(job, proj, seed)
                except Exception as e2:  # noqa: BLE001
                    log(f'  {job["key"]}: FAILED again ({e2}); skipping it')
                    tries[job['key']].append({'seed': seed, 'seconds': None, 'problems': [str(e2)[:300]], 'failed': True})
                    continue
            tries[job['key']].append({'seed': seed, 'seconds': round(secs, 1), 'problems': []})
            log(f'  {job["key"]} [{job["model"]}] seed {seed}: drawn in {secs:.0f}s')
            if attempt == 0:
                drawn[job['key']] = {'seed': seed, 'seconds': round(secs, 1)}
                with open(drawn_path, 'w', encoding='utf-8') as f:
                    json.dump(drawn, f)
        comfy.free()  # the image model leaves the card; BiRefNet gets it for phase B
        again = []
        for job in pending:  # phase B
            t = tries[job['key']][-1]
            if t.get('failed'):
                on_done(job, {'file': job['key'] + '.png', 'model': job['model'], 'status': 'failed', 'problems': t['problems']})
                continue
            raw_path = os.path.join(proj['raw'], job['key'] + '.png')
            done, cut = finish(raw_path, job['kind'], job['turn'], job['big'])
            found = checks.run(job['kind'], Image.open(raw_path), done, cut, job['checks'])
            t['problems'] = found
            log(f'  {job["key"]}: ' + (f'REJECTED: {"; ".join(found)}' if found else 'ok'))
            if found and attempt < job['retries']:
                shutil.copy(raw_path, os.path.join(proj['rejected'], f'{job["key"]}-seed{t["seed"]}.png'))
                again.append(job)
                continue
            on_done(job, save(job, proj, rid, done, tries[job['key']]))
        comfy.free()
        pending, attempt = again, attempt + 1


def save(job, proj, rid, done, tries):
    """Save the finished picture (the old one goes to the archive first) and write its catalogue record."""
    recipe = RECIPES[job['model']]
    init, denoise = start_point(job, proj)
    archive_old(proj, job['key'], keep_raw=None)
    done.save(os.path.join(proj['processed'], job['key'] + '.png'))
    last = tries[-1]
    rec = {
        'time': datetime.datetime.now().isoformat(timespec='seconds'), 'request': rid, 'name': job['name'],
        'file': job['key'] + '.png', 'model': job['model'], 'model_label': recipe['label'], 'licence': recipe['licence'],
        'kind': job['kind'], 'prompt': job['prompt'], 'negative': job['negative'], 'seed': last['seed'],
        'size': job['size'], 'init': init, 'denoise': denoise, 'chain_from': job['chain']['draft_model'] if job['chain'] else None,
        'seconds': last['seconds'], 'attempts': len(tries),
        'status': 'flagged' if last['problems'] else 'ok', 'problems': last['problems'],
    }
    with open(proj['catalogue'], 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec) + '\n')
    return rec


def move_quietly(path, to):
    """Move a request file out of the queue. If it is already gone (cancelled from the web page), carry on."""
    try:
        shutil.move(path, to)
    except FileNotFoundError:
        log(f'{os.path.basename(path)}: no longer in the queue (it was cancelled)')


def cannot_run(path, rid, bad):
    """A request that cannot be drawn goes to requests/failed with the reasons, and the runner carries on."""
    log(f'{rid}: cannot run: ' + '; '.join(bad))
    with open(os.path.join(FAILED, rid + '.error.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(bad))
    move_quietly(path, os.path.join(FAILED, rid + '.json'))


def run_request(path):
    rid = os.path.basename(path)[:-5]
    try:
        req = load(path)
    except FileNotFoundError:  # cancelled between listing the queue and opening the file
        log(f'{rid}: no longer in the queue (it was cancelled)')
        return
    except (OSError, ValueError) as e:
        return cannot_run(path, rid, [f'the request file cannot be read: {e}'])
    if not isinstance(req, dict):
        return cannot_run(path, rid, ['a request must be one JSON object: { ... }'])
    # say at once which request is being worked on, so the web page stops offering to cancel it
    status(state='starting', request=rid, title=str(req.get('title', '')))
    try:
        proj = project(str(req.get('project', '')))
        bad = problems(req, proj)
    except ProjectError as e:
        bad = [str(e)]
    if bad:
        return cannot_run(path, rid, bad)
    todo = jobs(req, proj)
    if req.get('mode') == 'chain':  # the drafts come first, drawn by the first model under '<name>-draft'
        drafts = jobs({**req, 'mode': 'single', 'models': [req['models'][0]],
                       'items': [{**it, 'name': it['name'] + '-draft'} for it in req['items']]}, proj)
        todo = drafts + todo
    prog_path = os.path.join(LOGS, rid + '.progress.json')
    progress = json.load(open(prog_path, encoding='utf-8')) if os.path.exists(prog_path) else {}
    log(f'{rid}: "{req.get("title", "")}" — {len(todo)} pictures, mode {req.get("mode", "single")}, '
        f'models {", ".join(req.get("models", []))}')
    t0 = time.time()
    rep = reporter(rid, req, len(todo), len(progress))

    def on_done(job, rec):
        progress[job['key']] = rec
        with open(prog_path, 'w', encoding='utf-8') as f:
            json.dump(progress, f, indent=1)
        if rep:
            rep.progress(done=len(progress))

    def on_status(job, what):
        status(state=what, request=rid, title=req.get('title', ''), done=len(progress), total=len(todo),
               current=job['key'], model=job['model'], free_ram_gb=round(free_gb(), 1),
               minutes_so_far=round((time.time() - t0) / 60, 1))
        if rep:
            rep.progress(done=len(progress), step=job['model'], detail=f'{what} · {job["key"]}')

    groups = []  # consecutive jobs of the same model (jobs() already orders them by model)
    for job in todo:
        if job['key'] in progress:
            continue
        if groups and groups[-1][0]['model'] == job['model']:
            groups[-1].append(job)
        else:
            groups.append([job])
    try:
        for group in groups:
            comfy.free()  # never two models on the 6 GB card
            draw_group(group, proj, rid, on_done, on_status)
    except BaseException as e:  # noqa: BLE001 - tell the optional job monitor, then stop as before
        if rep:
            rep.fail(f'{type(e).__name__}: {e}' if str(e) else type(e).__name__)
        raise
    result = {'request': rid, 'title': req.get('title', ''), 'project': req['project'], 'mode': req.get('mode', 'single'),
              'models': req.get('models', []), 'finished': datetime.datetime.now().isoformat(timespec='seconds'),
              'pictures': list(progress.values())}
    with open(os.path.join(DONE, rid + '.result.json'), 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=1)
    move_quietly(path, os.path.join(DONE, rid + '.json'))
    flagged = [p['file'] for p in progress.values() if p['status'] != 'ok']
    if rep:
        rep.finish(detail=f'{len(progress)} pictures' + (f', {len(flagged)} flagged' if flagged else ''))
    log(f'{rid}: finished in {(time.time() - t0) / 60:.0f} min' + (f'; needs a look: {", ".join(flagged)}' if flagged else ''))


def already_running():
    """Another runner holds the lock (its process still exists and is "studio.py run")."""
    try:
        with open(LOCK) as f:
            pid = int(f.read())
        return pid != os.getpid() and is_runner(psutil.Process(pid).cmdline())
    except Exception:  # noqa: BLE001 - no lock file, or no such process
        return False


def main():
    if already_running():
        print('The studio runner is already running; it will pick up new requests by itself.')
        return
    with open(LOCK, 'w') as f:
        f.write(str(os.getpid()))
    log('runner started')
    started_comfy = not comfy.alive()
    try:
        while True:
            queue = sorted(f for f in os.listdir(QUEUE) if f.endswith('.json'))
            if not queue:
                break
            run_request(os.path.join(QUEUE, queue[0]))
    finally:
        if started_comfy:
            comfy.stop()
        status(state='idle')
        try:
            os.remove(LOCK)
        except OSError:
            pass
        log('runner finished: queue empty')


if __name__ == '__main__':
    sys.exit(main())
