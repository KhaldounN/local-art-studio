"""Model recipes: one per model. A recipe knows which files a model needs, its licence, its best settings, and how to
build the ComfyUI graph for it (text-to-image, or image-to-image when a starting picture is given).

Adding a model = adding one entry to RECIPES (and its files to setup/download-models.bat).
"""
import os, re

from .config import MODELS

# What each licence allows, as the author read it (not legal advice; licences change, so read the current text).
# 'sell': may the pictures go into a game that is sold?
LICENCES = {
    'Apache 2.0': {'sell': True, 'note': 'Free to use, also in a game you sell.'},
    'MIT': {'sell': True, 'note': 'Free to use, also in a game you sell.'},
    'CreativeML Open RAIL++-M': {'sell': True, 'note': 'Free to use, also in a game you sell. The licence lists uses that are not allowed (for example harming or deceiving people).'},
    'Stability Community': {'sell': True, 'note': 'Free while yearly income is under 1 million USD; above that, a paid licence.'},
    'Non-commercial': {'sell': False, 'note': 'Never in a game that is sold.'},
}


def wh(size):
    """size is one number (a square) or [width, height] (e.g. a 16:9 story scene)."""
    return (size, size) if isinstance(size, int) else (int(size[0]), int(size[1]))


def plain(text):
    """FLUX and Z-Image read plain sentences: drop the SDXL '(words:1.4)' weighting marks."""
    text = re.sub(r'\(([^():]+):[0-9.]+\)', r'\1', text)
    return re.sub(r'\s+', ' ', text).strip()


def _sdxl(ckpt, steps, cfg, sampler, scheduler):
    def build(prompt, negative, seed, size, init=None, denoise=1.0):
        w, h = wh(size)
        g = {
            'ckpt': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': ckpt}},
            'pos': {'class_type': 'CLIPTextEncode', 'inputs': {'text': prompt, 'clip': ['ckpt', 1]}},
            'neg': {'class_type': 'CLIPTextEncode', 'inputs': {'text': negative, 'clip': ['ckpt', 1]}},
            'latent': {'class_type': 'EmptyLatentImage', 'inputs': {'width': w, 'height': h, 'batch_size': 1}},
            'sample': {'class_type': 'KSampler', 'inputs': {
                'seed': seed, 'steps': steps, 'cfg': cfg, 'sampler_name': sampler, 'scheduler': scheduler, 'denoise': 1.0,
                'model': ['ckpt', 0], 'positive': ['pos', 0], 'negative': ['neg', 0], 'latent_image': ['latent', 0]}},
            'decode': {'class_type': 'VAEDecode', 'inputs': {'samples': ['sample', 0], 'vae': ['ckpt', 2]}},
            'save': {'class_type': 'SaveImage', 'inputs': {'filename_prefix': 'studio/img', 'images': ['decode', 0]}},
        }
        if init:
            g['load'] = {'class_type': 'LoadImage', 'inputs': {'image': init}}
            g['latent'] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['load', 0], 'vae': ['ckpt', 2]}}
            g['sample']['inputs']['denoise'] = denoise
        return g
    return build


def _zimage(prompt, negative, seed, size, init=None, denoise=1.0):
    w, h = wh(size)
    """Z-Image Turbo: 8 steps, no real negative prompt (cfg 1), plain-sentence prompts."""
    g = {
        'unet': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': 'z_image_turbo-Q4_K_S.gguf'}},
        'shift': {'class_type': 'ModelSamplingAuraFlow', 'inputs': {'shift': 3.0, 'model': ['unet', 0]}},
        'clip': {'class_type': 'CLIPLoaderGGUF', 'inputs': {'clip_name': 'Qwen3-4B-Q4_K_M.gguf', 'type': 'lumina2'}},
        'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'ae.safetensors'}},
        'pos': {'class_type': 'CLIPTextEncode', 'inputs': {'text': plain(prompt), 'clip': ['clip', 0]}},
        'neg': {'class_type': 'ConditioningZeroOut', 'inputs': {'conditioning': ['pos', 0]}},
        'latent': {'class_type': 'EmptySD3LatentImage', 'inputs': {'width': w, 'height': h, 'batch_size': 1}},
        'sample': {'class_type': 'KSampler', 'inputs': {
            'seed': seed, 'steps': 8, 'cfg': 1.0, 'sampler_name': 'res_multistep', 'scheduler': 'simple', 'denoise': 1.0,
            'model': ['shift', 0], 'positive': ['pos', 0], 'negative': ['neg', 0], 'latent_image': ['latent', 0]}},
        'decode': {'class_type': 'VAEDecode', 'inputs': {'samples': ['sample', 0], 'vae': ['vae', 0]}},
        'save': {'class_type': 'SaveImage', 'inputs': {'filename_prefix': 'studio/img', 'images': ['decode', 0]}},
    }
    if init:
        g['load'] = {'class_type': 'LoadImage', 'inputs': {'image': init}}
        g['latent'] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['load', 0], 'vae': ['vae', 0]}}
        g['sample']['inputs']['denoise'] = denoise
    return g


def _schnell(prompt, negative, seed, size, init=None, denoise=1.0):
    w, h = wh(size)
    """FLUX.1 schnell: 4 steps, cfg 1, plain-sentence prompts. Two text readers (CLIP-L and T5)."""
    g = {
        'unet': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': 'flux1-schnell-Q4_K_S.gguf'}},
        'clip': {'class_type': 'DualCLIPLoaderGGUF', 'inputs': {
            'clip_name1': 'clip_l.safetensors', 'clip_name2': 't5-v1_1-xxl-encoder-Q4_K_M.gguf', 'type': 'flux'}},
        'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'ae.safetensors'}},
        'pos': {'class_type': 'CLIPTextEncode', 'inputs': {'text': plain(prompt), 'clip': ['clip', 0]}},
        'neg': {'class_type': 'ConditioningZeroOut', 'inputs': {'conditioning': ['pos', 0]}},
        'latent': {'class_type': 'EmptySD3LatentImage', 'inputs': {'width': w, 'height': h, 'batch_size': 1}},
        'sample': {'class_type': 'KSampler', 'inputs': {
            'seed': seed, 'steps': 4, 'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'denoise': 1.0,
            'model': ['unet', 0], 'positive': ['pos', 0], 'negative': ['neg', 0], 'latent_image': ['latent', 0]}},
        'decode': {'class_type': 'VAEDecode', 'inputs': {'samples': ['sample', 0], 'vae': ['vae', 0]}},
        'save': {'class_type': 'SaveImage', 'inputs': {'filename_prefix': 'studio/img', 'images': ['decode', 0]}},
    }
    if init:
        g['load'] = {'class_type': 'LoadImage', 'inputs': {'image': init}}
        g['latent'] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['load', 0], 'vae': ['vae', 0]}}
        g['sample']['inputs']['denoise'] = denoise
    return g


def _klein(prompt, negative, seed, size, init=None, denoise=1.0):
    w, h = wh(size)
    """FLUX.2 klein 4B (the fast 'distilled' one): 4 steps, cfg 1, its own resolution-aware schedule."""
    g = {
        'unet': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': 'flux-2-klein-4b-Q5_K_M.gguf'}},
        'clip': {'class_type': 'CLIPLoaderGGUF', 'inputs': {'clip_name': 'Qwen3-4B-Q4_K_M.gguf', 'type': 'flux2'}},
        'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'flux2-vae.safetensors'}},
        'pos': {'class_type': 'CLIPTextEncode', 'inputs': {'text': plain(prompt), 'clip': ['clip', 0]}},
        'guider': {'class_type': 'BasicGuider', 'inputs': {'model': ['unet', 0], 'conditioning': ['pos', 0]}},
        'noise': {'class_type': 'RandomNoise', 'inputs': {'noise_seed': seed}},
        'sampler': {'class_type': 'KSamplerSelect', 'inputs': {'sampler_name': 'euler'}},
        'sigmas': {'class_type': 'Flux2Scheduler', 'inputs': {'steps': 4, 'width': w, 'height': h}},
        'latent': {'class_type': 'EmptyFlux2LatentImage', 'inputs': {'width': w, 'height': h, 'batch_size': 1}},
        'sample': {'class_type': 'SamplerCustomAdvanced', 'inputs': {
            'noise': ['noise', 0], 'guider': ['guider', 0], 'sampler': ['sampler', 0], 'sigmas': ['sigmas', 0],
            'latent_image': ['latent', 0]}},
        'decode': {'class_type': 'VAEDecode', 'inputs': {'samples': ['sample', 0], 'vae': ['vae', 0]}},
        'save': {'class_type': 'SaveImage', 'inputs': {'filename_prefix': 'studio/img', 'images': ['decode', 0]}},
    }
    if init:
        g['load'] = {'class_type': 'LoadImage', 'inputs': {'image': init}}
        g['latent'] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['load', 0], 'vae': ['vae', 0]}}
        g['sigmas']['inputs']['steps'] = max(4, round(4 / max(denoise, 0.25)))  # keep about 4 real steps after the split
        g['split'] = {'class_type': 'SplitSigmasDenoise', 'inputs': {'sigmas': ['sigmas', 0], 'denoise': denoise}}
        g['sample']['inputs']['sigmas'] = ['split', 1]  # the low (final) part of the schedule
    return g


RECIPES = {
    'dreamshaper': {
        'label': 'DreamShaper XL Lightning', 'family': 'SDXL', 'licence': 'CreativeML Open RAIL++-M',
        'files': ['checkpoints/DreamShaperXL_Lightning.safetensors'],
        'build': _sdxl('DreamShaperXL_Lightning.safetensors', 6, 2.0, 'dpmpp_sde', 'karras'),
        'strengths': 'Fast, with a strong cartoon look. The only model here that reads the "Avoid" box. '
                     'You can make a word stronger by writing it like (word:1.4).',
    },
    'zimage': {
        'label': 'Z-Image Turbo', 'family': 'Z-Image', 'licence': 'Apache 2.0',
        'files': ['diffusion_models/z_image_turbo-Q4_K_S.gguf', 'text_encoders/Qwen3-4B-Q4_K_M.gguf', 'vae/ae.safetensors'],
        'build': _zimage,
        'strengths': 'Sharp and detailed, and it follows long prompts well. It does not read the "Avoid" box: '
                     'describe what you want instead.',
    },
    'klein': {
        'label': 'FLUX.2 klein 4B', 'family': 'FLUX.2', 'licence': 'Apache 2.0',
        'files': ['diffusion_models/flux-2-klein-4b-Q5_K_M.gguf', 'text_encoders/Qwen3-4B-Q4_K_M.gguf',
                  'vae/flux2-vae.safetensors'],
        'build': _klein,
        'strengths': 'Good at doing exactly what the prompt says. It does not read the "Avoid" box.',
    },
    'schnell': {
        'label': 'FLUX.1 schnell', 'family': 'FLUX.1', 'licence': 'Apache 2.0',
        'files': ['diffusion_models/flux1-schnell-Q4_K_S.gguf', 'text_encoders/t5-v1_1-xxl-encoder-Q4_K_M.gguf',
                  'text_encoders/clip_l.safetensors', 'vae/ae.safetensors'],
        'build': _schnell,
        'strengths': 'Draws in its own style, with clear shapes: useful as a second opinion. It does not read the '
                     '"Avoid" box. The slowest of the four.',
    },
}


def installed(model):
    return all(os.path.exists(os.path.join(MODELS, f)) for f in RECIPES[model]['files'])


def sellable(model):
    return LICENCES[RECIPES[model]['licence']]['sell']
