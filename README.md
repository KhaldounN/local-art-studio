# Local Art Studio ( games assets generation) 

**Draw game art from text prompts on your own computer: a queue, four local AI image models, automatic checks, and a
web page to run it all. No cloud, no account, no cost per picture.**

![Licence: MIT](https://img.shields.io/badge/licence-MIT-2f7a4f)
![Platform: Windows](https://img.shields.io/badge/platform-Windows-1d2127)
![Runs on a 6 GB graphics card](https://img.shields.io/badge/graphics%20card-6%20GB%20is%20enough-b5562a)
![No cloud](https://img.shields.io/badge/cloud-none-5d646e)
![Python 3.13](https://img.shields.io/badge/python-3.13-3776ab)

![The web page: a finished request with the same boulder drawn by four models, the form for a new request, and the queue](docs/web-page.png)

*The web page. The four boulders are the real result of my first test: one prompt, four models, drawn on a laptop
with a GTX 1660 Ti (6 GB) and 16 GB of RAM. The number under each picture is how many seconds it took.*

![How Local Art Studio works, in nine steps: write a request, queue, draw, cut out, check, catalogue, results page, you pick, into the game](docs/workflow.svg)

## Contents

- [What it does](#what-it-does)
- [Quick start](#quick-start)
- [The web page](#the-web-page)
- [About this project](#about-this-project)
- [How it works](#how-it-works)
- [Request files](#request-files)
- [Your own project](#your-own-project)
- [Commands](#commands)
- [Questions and problems](#questions-and-problems)
- [Folders](#folders)
- [What may come next, and how to help](#what-may-come-next-and-how-to-help)

## What it does

- **A queue you can leave running.** Add as many requests as you like. A separate window (the *runner*) draws them
  one picture at a time, for as long as it takes. If it is stopped, the next start carries on where it stopped.
- **Four image models, one at a time.** DreamShaper XL Lightning, Z-Image Turbo, FLUX.2 klein 4B and FLUX.1 schnell.
  Only one model is in memory at any moment, so a 6 GB graphics card is enough.
- **Three modes.** *Single*: one model draws each item. *Compare*: several models draw the same item, side by side.
  *Chain*: one model draws a draft and a second model redraws on top of it.
- **Game-ready pictures.** Sprites get their background cut out (BiRefNet), are trimmed and centred. Tiles are made
  seamless. Effects stay on black. Scenes are kept whole.
- **Automatic checks and redraws.** Every picture is checked: blank, cut off at the edges, background not removed,
  broken into many pieces. A picture that fails is drawn again with a new seed. A picture that still fails after the
  last try is kept and marked "needs a look", so you decide.
- **A catalogue.** One line per picture with the prompt, model, seed and settings, so any picture can be drawn again.
- **A web page** to write requests, watch the queue and look at the results. It listens on your computer only.
- **A licence guard.** Mark a project as a game you sell, and the studio refuses models whose licence does not allow it.

## Quick start

You need:

- **Windows** 10 or 11. The studio does not run on Linux or macOS today.
- An **NVIDIA graphics card** with 6 GB of memory or more, and about 16 GB of RAM.
- **Free disk space**: about 20 GB for the starter set (one model), about 40 GB for all four models.
- An internet connection for the install. After that the studio works offline.

You do **not** need to install Python, Git or ComfyUI first. The installer brings its own.

Three steps:

1. **Get the studio.** On this page press the green **Code** button, then **Download ZIP**, and unpack it. Use a
   short folder on a drive with enough space, for example `D:\local-art-studio`.
   (If you use Git: `git clone https://github.com/KhaldounN/local-art-studio.git`.)
2. **Double-click `install.bat`.** It asks one question (the starter model, or all four) and then downloads
   everything **into the studio folder**: ComfyUI (the drawing engine, about 8 GB), the Python libraries and the
   models. This takes a while. If it is interrupted, run it again: it carries on where it stopped.
3. **Double-click `open-studio.bat`.** Your browser opens the studio's page. Choose the **Demo** project, write a
   prompt, press **Add to queue**, then **Start drawing**. The pictures are saved in `demo-output/`.

**Everything stays in one folder.** Nothing is installed anywhere else on your computer and nothing is added to
Windows. To move the studio, move the folder. To remove it, delete the folder.

**More models later:** run `install.bat` again and choose "All four models". It only downloads what is missing.

**How long does a picture take?** On my GTX 1660 Ti the first test took between 225 and 458 seconds for each 1024
pixel picture, with one picture per model, so that includes loading each model. A newer card is much faster. Smaller
pictures (768 or 512 pixels) are faster too.

**Good to know:** the studio starts ComfyUI by itself, and it may close and restart ComfyUI to free memory.

### If you already have ComfyUI

You can use your own copy instead of downloading a second one. It must be the **Windows portable build**, a recent
version (the studio uses ComfyUI's built-in FLUX.2 and background-removal nodes). Open a Command Prompt in the
studio folder and run:

```bat
install.bat -ComfyDir "D:\ComfyUI_windows_portable"
```

The installer then adds the GGUF loader, the Python libraries and the models to that ComfyUI, and writes its folder
into `comfyui-folder.txt` so the studio finds it. Do not use that ComfyUI for other work while the runner is drawing.

Other options: `install.bat -Models starter`, `-Models all` or `-Models none` (no question asked), and `-Yes`
(no questions at all). `studio comfy` prints the ComfyUI folder the studio is using, and `studio models` shows which
models are installed.

## The web page

Double-click **`open-studio.bat`** (or run `studio web`) and your browser opens `http://127.0.0.1:8765`.

1. **Choose a project.** The Demo project works at once and saves into `demo-output/`.
2. **Give the request a title**, choose a mode and tick the models. A model that is not installed, or that may not be
   used for a game you sell, cannot be ticked, and the page says why.
3. **Describe each thing to draw**: a file name, a kind (sprite, tile, effect, scene...) and the prompt. Under
   *More options* you can start from an existing picture, or set the seed.
4. Press **Check only** to see how many pictures it would draw, or **Add to queue**.
5. Press **Start drawing**. The runner opens in its own small window, so you can close the page and it carries on.
6. Watch the progress bar. Click a request to see its pictures as they finish. **Needs a look** shows only the
   pictures that still failed a check. Click a picture to open it full size.

The page talks only to your own computer (`127.0.0.1`). Nobody else on your network can reach it, and other websites
open in your browser cannot send it commands. The page itself needs no extra installs: it uses Python's built-in web
server.

## About this project

I make video games on my own computer, and games need a lot of art: hundreds of sprites, tiles, effects and story
scenes, and each of them is redrawn many times before it looks right. Online art services charge for every picture or
stop when the credits are used up. I wanted an art studio that I could leave running for as long as I liked, day and
night, without thinking about the cost. So I built one that runs on my own computer. This is it.

I am sharing it so that anyone can use it, learn from it or change it for their own games. The code is free to use
under the MIT licence.

**It is built entirely from free, openly licensed parts:** software and AI models whose makers published them for
anyone to download and use. The studio is only the glue. The real work is done by what other people made
and shared.

### Thank you

To the people and teams who made everything this studio uses:

| What | Used for | Made by | Licence |
|---|---|---|---|
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | The drawing engine | Comfy Org and contributors | GPL-3.0 |
| [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) | Runs big models on a small graphics card | city96 | Apache 2.0 |
| [DreamShaper XL Lightning](https://huggingface.co/Lykon/dreamshaper-xl-lightning) | Drawing (fast, cartoon looks) | Lykon (built on Stable Diffusion XL by Stability AI) | CreativeML Open RAIL++-M |
| [Z-Image Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) | Drawing (sharp, follows long prompts) | Tongyi-MAI (Alibaba) | Apache 2.0 |
| [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) | Drawing (does what the prompt says) | Black Forest Labs | Apache 2.0 |
| [FLUX.1 schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell) | Drawing (its own style, a second opinion) | Black Forest Labs | Apache 2.0 |
| Qwen3 4B and T5 v1.1 XXL | Reading the prompts for the models above | Alibaba, Google | Apache 2.0 |
| [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) | Cutting out backgrounds | Peng Zheng and co-authors | MIT |
| [CLIP](https://github.com/openai/CLIP) | The optional "right animal?" check | OpenAI | MIT |
| Pillow, NumPy, SciPy, psutil, ONNX Runtime, tokenizers | The studio's Python libraries | their communities | free libraries (MIT, BSD, Apache 2.0 and similar licences) |

Thank you also to the people who make these models smaller ("quantize" them) and repackage them, so that they fit
on ordinary hardware: **city96**, **unsloth**, **jayn7**, **Comfy Org** and **Xenova**. Without their work none of
this would run on a 6 GB card.

### Who can use it, and the rules

- **The code in this repository** is under the [MIT licence](LICENSE): anyone may use, copy, change and share it,
  also in commercial work, as long as the licence text stays with it.
- **The AI models are not part of this repository** and are not covered by that licence. You download them yourself,
  and each one has its own licence. The table above lists them as I understood them when I set this up. Licences
  change: read the current licence of every model before you use it, and read it again before you sell anything.
  DreamShaper's licence also lists uses that are not allowed.
- **Selling your game?** Put `"for_sale": true` in your project file and the studio refuses models that I marked as
  "no selling". Those marks are my own reading of each licence. They are a helper, not legal advice.
- **Check what it draws.** AI models can produce pictures that look like someone else's work, that are wrong, or that
  are offensive. Look at every picture before you publish it.
- **You are responsible for what you make.** Do not use it to copy another artist's or another game's work, to make
  pictures of real people without their permission, or for anything the models' licences forbid. The law on
  AI-made pictures is different from country to country: check the rules where you live and where you publish.
- **No warranty.** This is a personal tool, and I share it in the state it is in. It may not work on your computer,
  and I cannot promise support. It keeps a graphics card busy for hours, so make sure a laptop does not get too hot.
- **Not affiliated.** This project has no connection with, and is not endorsed by, any of the companies or people
  named above.

## How it works

1. **You write a request**: on the web page, or as a small JSON file with the prompts, the style and the models.
2. **It waits in the queue.** Requests are files in `requests/queue`, drawn oldest first.
3. **The runner draws** every picture with ComfyUI. It groups the pictures by model and unloads one model before it
   loads the next, so a small graphics card is enough. Before each picture it checks that enough RAM is free.
4. **It cuts out the background of each sprite** with BiRefNet. Tiles, effects and scenes are not cut out.
5. **It checks every picture**: blank or one colour, cut off at the edges, background not removed, broken into many
   pieces, too large. A picture that fails is drawn again with a new seed, up to `retries` times (2 unless you change
   it). The failed drafts are kept in the project's `rejected` folder.
6. **It writes the catalogue**: one line per picture with the prompt, model, seed, time and check results. A picture
   that still fails after the last try is saved too, marked `flagged`. The web page shows it under "Needs a look".
7. **It shows the results**, in compare mode with the models side by side, so you can pick the best.

The picked pictures can then go into a game, or into a separate image-to-3D step (not part of this project).

**The optional "right animal?" check.** A request can ask the studio to check that a picture shows a certain animal:
`"checks": {"animal": "raccoon"}`. It uses CLIP and I tuned it for the four animals of one of my games (raccoon,
squirrel, cat, rat), in `studio/animal.py`. It is off unless a request file asks for it. For other animals you need to
change the lists in that file.

**Two things in the code are for my own computer.** `run-studio.bat` waits for a private "GPU queue" script if that
script exists, and the runner reports progress to a private job monitor and pauses while a certain file exists
(`GAMING_FLAG` in `studio/config.py`). On your computer these files do not exist, and the code skips those parts.

## Request files

The web page writes these files for you. You can also write one by hand and queue it with `studio add`.

```json
{
  "project": "demo",
  "title": "Desert props",
  "mode": "compare",
  "models": ["zimage", "klein"],
  "style": "cartoon-sprite",
  "items": [
    {"name": "cactus", "kind": "sprite", "prompt": "one tall green cactus with two arms"},
    {"name": "sand", "kind": "tile", "prompt": "dry orange desert sand with small pebbles"}
  ]
}
```

For the whole request:

| Field | Meaning |
|---|---|
| `project` | Which project file to use: `projects/<name>.json`. |
| `title` | A short name. It becomes part of the request's id. |
| `mode` | `single`, `compare` or `chain`. Default: `single`. |
| `models` | `dreamshaper`, `zimage`, `klein`, `schnell`. Single: one model. Compare: several. Chain: two, first the draft model, then the model that finishes. Default: the project's `default_model`. |
| `chain_denoise` | Chain mode only: how much the second model may change the draft, from 0 to 1. Default: 0.45. |
| `count` | Pictures per item, for each model. Default: 1. |
| `size` | One number for a square, or `[width, height]`. Default: 1024. |
| `style` | A named style from the project. Its words are added to every prompt. |
| `retries` | How many times a picture that fails a check is drawn again. Default: the project's value, or 2. |
| `looks` | Optional. Fills `{look}` in item names, one value per model: `{"zimage": 48, "klein": 49}`. |
| `checks` | Optional. Changes the checks, for example `{"several": false}`, `{"avoid_colours": [[20, 31, 55]]}` or `{"animal": "raccoon"}`. |
| `items` | The things to draw. See the next table. |

For each item:

| Field | Meaning |
|---|---|
| `name` | The file name, without `.png`. `{model}` and `{look}` are filled in. In compare mode a name without them gets `-<model>` added, so the models' pictures never replace each other. |
| `prompt` | What to draw. |
| `negative` | What to avoid. Only DreamShaper reads it. |
| `kind` | `sprite` (cut out, 256 px), `head` (cut out, centred on the middle of the picture), `tile` (made seamless), `fx` (an effect, kept on black) or `scene` (kept whole). Default: `sprite`. |
| `init` | Optional. A starting picture, as a path inside the project folder. The model redraws it. |
| `denoise` | With `init`: how much the picture may change, from 0 (nothing) to 1 (everything). |
| `seed` | Optional. The same seed draws the same picture again. Without it the seed is worked out from the name. |
| `style`, `size`, `checks`, `look` | The same as for the whole request, for this item only. |
| `big` | `true` gives a 512 px sprite. |
| `turn` | Degrees to rotate a cut-out. |

A picture is saved as `<name>__v1.png` (`__v2`, `__v3`... when `count` is more than 1). If a picture with that name
exists already, the old one is moved to the project's archive folder. Nothing is deleted.

## Your own project

A project file tells the studio where a game's pictures go and which styles it has. Copy `projects/demo.json` to
`projects/my-game.json` and change it:

- `root`: the folder for the pictures. A full path such as `D:/games/my-game`, or a name for a folder inside the
  studio.
- `raw`, `processed`, `rejected`, `archive`, `catalogue`: where things go inside `root`.
- `styles`: named sets of words (`prefix`, `negative`) that are added to every prompt.
- `default_model`, `retries`, `checks`: the defaults for requests of this project.
- `for_sale`: `true` if the game may be sold. See [the rules](#who-can-use-it-and-the-rules).

Your own project files stay on your computer: Git ignores everything in `projects/` except `demo.json`.

## Commands

The web page covers everyday use. The same things from the command line:

```
studio web                   open the web page (or open-studio.bat)
studio add <request.json>    check a request and queue it
studio run                   draw everything in the queue (or run-studio.bat)
studio status                what is running and what is queued
studio models                the models, installed or not, and their licences
studio page <id> <out.html>  one file showing a finished request (works offline)
studio find <name>           the catalogue record of a picture
studio comfy                 the ComfyUI folder the studio uses
python -m unittest           run the tests (any Python 3)
```

## Questions and problems

**"The studio is not installed yet."** Double-click `install.bat`. If it stopped half way, run it again: it
carries on where it stopped.

**"ComfyUI was not found" or "ComfyUI did not start in time."** Run `studio comfy` to see which folder the studio
uses. It looks, in this order, at the environment variable `COMFYUI_DIR`, at `ComfyUI_windows_portable` inside the
studio folder (where `install.bat` puts it), and at the folder written in `comfyui-folder.txt`. The very first start
of ComfyUI can be slow: if it did not start in time, press **Start drawing** once more.

**The install fails while unpacking, or with a "path too long" message.** Move the studio to a short folder such as
`D:\local-art-studio` and run `install.bat` again.

**A model cannot be ticked.** The page says why under the model's name. "Not installed" means one of its files is
missing: run `install.bat` again and choose "All four models" (it only downloads what is missing). The other reason is the licence
guard: the project says `"for_sale": true` and the model is marked "no selling".

**The first picture is very slow.** Each model has to be loaded from the disk before its first picture, and that
takes the longest. The studio draws all pictures of one model before it changes to the next, so the later pictures
are faster. A smaller size is faster too.

**The cut-out looks rough, or the background is still there.** If BiRefNet is missing or fails, the studio uses a
simple method instead: it removes the plain colour around the edge. That only works on a plain background. Check
that `ComfyUI\models\background_removal\birefnet.safetensors` exists (`install.bat` fetches it) and, if you use
your own ComfyUI, that it is recent enough to have the background-removal nodes.

**A request is under "Could not run".** The runner refused it. Click it to see the reason, fix it and add it again.
The file and the reason are in `requests/failed`.

**The page says "The studio is not answering".** The window that serves the page was closed. Start
`open-studio.bat` again. The runner is a different window and is not affected.

**How do I stop the drawing?** Close the runner window. The pictures that are finished are kept, and the next start
carries on with the rest. A request that is still waiting can be cancelled on the page.

**Where is the log?** `logs/runner.log`.

## Folders

- `studio/`: the code (queue runner, ComfyUI client, model recipes, checks, cut-outs, web page).
- `projects/`: one file per game. `demo.json` is a starting point; your own files are not committed.
- `examples/`: one request that works anywhere (`demo-smoke-test.json`), and real requests from my games to read.
  See [examples/README.md](examples/README.md).
- `install.bat`, `open-studio.bat`, `run-studio.bat`, `studio.bat`: install, open the page, draw the queue, commands.
- `setup/`: the installer and the model download script.
- `tests/`: tests for the request and web-page logic.
- `docs/`: the pictures in this README.
- `ComfyUI_windows_portable/`: ComfyUI and the models, put there by `install.bat`. Not committed.
- `requests/`, `logs/`, `demo-output/`: made when the studio runs. They are not committed.

## What may come next, and how to help

This is a personal tool that I improve when my games need it. Things I may add, with no promise and no date:
picking favourites on the web page, a button to draw one picture again, more models, and running on Linux.

Bug reports and small fixes are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.
