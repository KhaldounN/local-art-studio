"""Talking to ComfyUI: start it, stop it, empty its memory, send it a drawing job and fetch the picture."""
import json, os, subprocess, time, urllib.parse, urllib.request, uuid

from .config import COMFY, SERVER


def call(path, data=None, timeout=60):
    req = urllib.request.Request(SERVER + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def alive():
    try:
        call('/system_stats', timeout=2)
        return True
    except Exception:
        return False


def start(wait=180):
    """Start ComfyUI in its own minimized window (same command as the old batch files) and wait until it answers."""
    if alive():
        return
    # (a string, not a list: `start` only takes "ComfyUI" as the window title when it is in quotes)
    # --cache-ram 4 6: ComfyUI drops cached models to keep 4 GB (active) / 6 GB (inactive) of RAM free. Without it,
    # Z-Image + BiRefNet held 8.4 GB and free RAM fell to 0.4 GB in the middle of a picture (2026-11-14 18:11).
    subprocess.Popen(f'cmd /c start "ComfyUI" /min /D "{COMFY}" python_embeded\\python.exe -s ComfyUI\\main.py '
                     '--windows-standalone-build --disable-auto-launch --cache-ram 4 6',
                     creationflags=subprocess.CREATE_NO_WINDOW)
    t0 = time.time()
    while not alive():
        if time.time() - t0 > wait:
            raise RuntimeError('ComfyUI did not start in time')
        time.sleep(3)


def stop():
    """End ComfyUI. Found by its command line (ComfyUI\\main.py), never by a guessed process number."""
    import psutil
    for p in psutil.process_iter(['cmdline']):
        try:
            cmd = ' '.join(p.info['cmdline'] or [])
        except Exception:
            continue
        if 'ComfyUI\\main.py' in cmd or 'ComfyUI/main.py' in cmd:
            for c in p.children(recursive=True):
                c.kill()
            p.kill()


def free():
    """Ask ComfyUI to unload every model (between two different models, so they never share the 6 GB card)."""
    try:
        call('/free', {'unload_models': True, 'free_memory': True})
    except Exception:
        pass


def node_types():
    return json.loads(call('/object_info', timeout=120))


def upload(path):
    """Send a starting picture to ComfyUI (for image-to-image); returns the name it was saved under."""
    b = uuid.uuid4().hex
    nl = '\r\n'
    head = (f'--{b}{nl}Content-Disposition: form-data; name="image"; filename="studio-{os.path.basename(path)}"{nl}'
            f'Content-Type: image/png{nl}{nl}')
    tail = f'{nl}--{b}{nl}Content-Disposition: form-data; name="overwrite"{nl}{nl}true{nl}--{b}--{nl}'
    body = head.encode() + open(path, 'rb').read() + tail.encode()
    req = urllib.request.Request(SERVER + '/upload/image', data=body,
                                 headers={'Content-Type': f'multipart/form-data; boundary={b}'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())['name']


CUTOUT_FILE = 'birefnet.safetensors'  # Comfy-Org/BiRefNet (MIT), models/background_removal


def cutout(path):
    """Cut a picture out with BiRefNet inside ComfyUI, on the graphics card (on the processor it used 6-7 GB of RAM).
    Returns the picture as RGBA, its alpha = BiRefNet's foreground mask."""
    from PIL import Image
    import tempfile
    name = upload(path)
    graph = {
        'load': {'class_type': 'LoadImage', 'inputs': {'image': name}},
        'bgm': {'class_type': 'LoadBackgroundRemovalModel', 'inputs': {'bg_removal_name': CUTOUT_FILE}},
        'mask': {'class_type': 'RemoveBackground', 'inputs': {'bg_removal_model': ['bgm', 0], 'image': ['load', 0]}},
        'img': {'class_type': 'MaskToImage', 'inputs': {'mask': ['mask', 0]}},
        'save': {'class_type': 'SaveImage', 'inputs': {'filename_prefix': 'studio/mask', 'images': ['img', 0]}},
    }
    with tempfile.TemporaryDirectory() as tmp:
        mpath = os.path.join(tmp, 'mask.png')
        run(graph, mpath)
        im = Image.open(path).convert('RGBA')
        mask = Image.open(mpath).convert('L').resize(im.size)
        im.putalpha(mask)
        return im


def run(graph, out_path, save_node='save', timeout=1800):
    """Queue a graph, wait for it, save the picture its SaveImage node made. Returns the seconds it took."""
    pid = json.loads(call('/prompt', {'prompt': graph, 'client_id': str(uuid.uuid4())}))['prompt_id']
    t0 = time.time()
    while True:
        hist = json.loads(call(f'/history/{pid}'))
        if pid in hist:
            entry = hist[pid]
            if entry.get('status', {}).get('status_str') == 'error':
                raise RuntimeError(json.dumps(entry['status'].get('messages', []))[:1500])
            imgs = entry.get('outputs', {}).get(save_node, {}).get('images', [])
            if imgs:
                im = imgs[0]
                q = urllib.parse.urlencode({'filename': im['filename'], 'subfolder': im['subfolder'], 'type': im['type']})
                with urllib.request.urlopen(f'{SERVER}/view?{q}', timeout=60) as r, open(out_path, 'wb') as fh:
                    fh.write(r.read())
                return time.time() - t0
        if time.time() - t0 > timeout:
            raise RuntimeError('timed out')
        time.sleep(1.5)
