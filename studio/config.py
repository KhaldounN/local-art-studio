"""Where everything lives. Change paths here, nowhere else."""
import json, os

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the studio folder (where studio.py is)


def _find_comfy():
    """ComfyUI (the drawing engine): the folder of the Windows portable build, the one that holds "python_embeded"
    and "ComfyUI". Looked for in this order:
      1. the environment variable COMFYUI_DIR
      2. ComfyUI_windows_portable inside the studio folder (where install.bat puts it)
      3. the folder written in comfyui-folder.txt in the studio folder (install.bat writes it for a ComfyUI elsewhere)
      4. the author's own folder (so the author's computer needs no setting)
    setup/download-models.bat asks "studio.py comfy" for the same answer, so there is one place to change."""
    local = os.path.join(STUDIO, 'ComfyUI_windows_portable')
    noted = ''
    try:
        with open(os.path.join(STUDIO, 'comfyui-folder.txt'), encoding='utf-8-sig') as f:
            noted = f.read().strip()
    except OSError:
        pass
    for folder in (os.environ.get('COMFYUI_DIR'), local, noted):
        if folder and os.path.exists(os.path.join(folder, 'python_embeded')):
            return folder
    return os.environ.get('COMFYUI_DIR') or noted or r'F:\StableDiffusion\ComfyUI_windows_portable'


COMFY = _find_comfy()
COMFY_FOUND = os.path.exists(os.path.join(COMFY, 'python_embeded', 'python.exe'))  # False: run install.bat first
MODELS = os.path.join(COMFY, 'ComfyUI', 'models')
SERVER = 'http://127.0.0.1:8188'

QUEUE = os.path.join(STUDIO, 'requests', 'queue')    # requests waiting (oldest first)
DONE = os.path.join(STUDIO, 'requests', 'done')      # finished requests
FAILED = os.path.join(STUDIO, 'requests', 'failed')  # requests that could not run (each has an .error.txt)
CANCELLED = os.path.join(STUDIO, 'requests', 'cancelled')  # requests taken out of the queue from the web page
LOGS = os.path.join(STUDIO, 'logs')
STATUS = os.path.join(STUDIO, 'status.json')         # what the runner is doing right now
PROJECTS = os.path.join(STUDIO, 'projects')
LOCK = os.path.join(LOGS, 'runner.lock')              # holds the process number of the runner while it works

MIN_FREE_RAM_GB = 2.0          # the memory guard: wait before each picture until this much RAM is free
# Optional pause switch: while this file exists the runner stops ComfyUI and waits (the author's PC creates it when
# a game is being played). On a computer without the file nothing happens.
GAMING_FLAG = os.path.expanduser(r'~\.claude\gaming.json')
CUTOUT_MODEL = 'birefnet.safetensors'  # BiRefNet (MIT), run inside ComfyUI on the graphics card (studio/comfy.py cutout)

for _d in (QUEUE, DONE, FAILED, CANCELLED, LOGS):
    os.makedirs(_d, exist_ok=True)


def is_runner(args):
    """Is this command line (a list of words) the queue runner, "python studio.py run"?"""
    args = list(args or [])
    return any(os.path.basename(a).lower() == 'studio.py' and args[i + 1:i + 2] == ['run'] for i, a in enumerate(args))


class ProjectError(Exception):
    """A project file that cannot be used on this computer; the message says why in plain words."""


def project_names():
    """The projects on this computer: every projects/<name>.json."""
    return sorted(f[:-5] for f in os.listdir(PROJECTS) if f.endswith('.json'))


def project(name, make=True):
    """A game's settings (projects/<name>.json): its folders, style and checks.
    make=False only reads the settings; make=True also creates the project's picture folders (needed before drawing)."""
    try:
        with open(os.path.join(PROJECTS, name + '.json'), encoding='utf-8') as f:
            p = json.load(f)
        if not isinstance(p, dict) or not isinstance(p.get('root'), str) or not p['root']:
            raise ValueError('it needs a "root" folder')
    except (OSError, ValueError) as e:
        raise ProjectError(f'project "{name}" cannot be read (projects/{name}.json): {e}') from e
    root = p['root'] = os.path.join(STUDIO, p['root'])  # a relative root is inside the studio folder; a full path stays as it is
    p['raw'] = os.path.join(root, p.get('raw', 'art-incoming/raw'))
    p['processed'] = os.path.join(root, p.get('processed', 'art-incoming/processed'))
    p['rejected'] = os.path.join(root, p.get('rejected', 'art-incoming/rejected'))
    p['archive'] = os.path.join(root, p.get('archive', 'archive/art'))
    p['catalogue'] = os.path.join(root, p.get('catalogue', 'art-incoming/catalogue.jsonl'))
    if make:
        try:
            for k in ('raw', 'processed', 'rejected', 'archive'):
                os.makedirs(p[k], exist_ok=True)
        except OSError as e:
            raise ProjectError(f'project "{name}": its folder cannot be opened or created on this computer: {root}') from e
    return p
