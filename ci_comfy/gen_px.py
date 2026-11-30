#!/usr/bin/env python3
"""Queue image-to-image prompts on a local ComfyUI server (CPU) and save the images. Usage: python gen_px.py PROMPTS.json JOB_INDEX OUTDIR
Graph: checkpoint (+ LCM LoRA) -> text encodes -> LoadImage -> VAEEncode -> (optional noise mask) -> KSampler(denoise) -> VAEDecode -> SaveImage.
Each item of a job: optional init (file in comfy/input; none = text-to-image), optional mask (white = repaint), denoise, seed, optional prompt,
optional ipa_ref / ipa_weight / ipa_type (IP-Adapter style reference image)."""
import json, sys, time, urllib.request, urllib.parse, os

CFG = json.load(open(sys.argv[1])); JOB = CFG['jobs'][int(sys.argv[2])]; OUT = sys.argv[3]
URL = 'http://127.0.0.1:8188'
os.makedirs(OUT, exist_ok=True)

def get(path):
    with urllib.request.urlopen(URL + path, timeout=60) as r: return r.read()

for _ in range(300):
    try: get('/system_stats'); break
    except Exception: time.sleep(2)

log = []
for it in JOB['items']:
    pos = it.get('prompt', CFG['positive'])
    name = it['name']
    g = {
        '1': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': CFG['checkpoint']}},
        '8': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': CFG['lora'], 'strength_model': 1.0}},
        '2': {'class_type': 'CLIPTextEncode', 'inputs': {'text': pos, 'clip': ['1', 1]}},
        '3': {'class_type': 'CLIPTextEncode', 'inputs': {'text': CFG['negative'], 'clip': ['1', 1]}},
        '10': {'class_type': 'LoadImage', 'inputs': {'image': it['init']}},
        '11': {'class_type': 'VAEEncode', 'inputs': {'pixels': ['10', 0], 'vae': ['1', 2]}},
        '5': {'class_type': 'KSampler', 'inputs': {'model': ['8', 0], 'positive': ['2', 0], 'negative': ['3', 0], 'latent_image': ['11', 0], 'seed': it['seed'],
              'steps': CFG['steps'], 'cfg': CFG['cfg'], 'sampler_name': CFG['sampler'], 'scheduler': CFG['scheduler'], 'denoise': it['denoise']}},
        '6': {'class_type': 'VAEDecode', 'inputs': {'samples': ['5', 0], 'vae': ['1', 2]}},
        '7': {'class_type': 'SaveImage', 'inputs': {'images': ['6', 0], 'filename_prefix': name}},
    }
    if not it.get('init'):   # text-to-image
        del g['10'], g['11']
        g['4'] = {'class_type': 'EmptyLatentImage', 'inputs': {'width': 512, 'height': 512, 'batch_size': 1}}
        g['5']['inputs']['latent_image'] = ['4', 0]
    if it.get('ipa_ref'):    # style reference through IP-Adapter (the anchor sprite)
        g['20'] = {'class_type': 'IPAdapterUnifiedLoader', 'inputs': {'model': ['8', 0], 'preset': 'PLUS (high strength)'}}
        g['21'] = {'class_type': 'LoadImage', 'inputs': {'image': it['ipa_ref']}}
        g['22'] = {'class_type': 'IPAdapter', 'inputs': {'model': ['20', 0], 'ipadapter': ['20', 1], 'image': ['21', 0], 'weight': it.get('ipa_weight', 0.8),
                   'start_at': 0.0, 'end_at': 1.0, 'weight_type': it.get('ipa_type', 'standard')}}
        g['5']['inputs']['model'] = ['22', 0]
    if it.get('mask'):
        g['12'] = {'class_type': 'LoadImageMask', 'inputs': {'image': it['mask'], 'channel': 'red'}}
        g['13'] = {'class_type': 'SetLatentNoiseMask', 'inputs': {'samples': ['11', 0], 'mask': ['12', 0]}}
        g['5']['inputs']['latent_image'] = ['13', 0]
    t0 = time.time()
    req = urllib.request.Request(URL + '/prompt', data=json.dumps({'prompt': g}).encode(), headers={'Content-Type': 'application/json'})
    try:
        pid = json.loads(urllib.request.urlopen(req, timeout=60).read())['prompt_id']
    except urllib.error.HTTPError as e:
        print('ERROR queue', name, e.read().decode()[:600]); log.append(f'{name} ERROR queue'); continue
    err = False
    while True:
        h = json.loads(get('/history/' + pid))
        if pid in h and h[pid].get('outputs'): break
        if pid in h and h[pid].get('status', {}).get('status_str') == 'error':
            print('ERROR', name, json.dumps(h[pid]['status'])[:600]); err = True; break
        time.sleep(3)
    if err: log.append(f'{name} ERROR run'); continue
    for img in h[pid]['outputs']['7']['images']:
        q = urllib.parse.urlencode({'filename': img['filename'], 'subfolder': img['subfolder'], 'type': img['type']})
        open(os.path.join(OUT, f'{name}.png'), 'wb').write(get('/view?' + q))
    line = f'{name} init {it.get("init")} ref {it.get("ipa_ref")} w {it.get("ipa_weight")} {it.get("ipa_type", "")} denoise {it["denoise"]} seed {it["seed"]} {time.time() - t0:.0f} s'
    print(line); log.append(line)
open(os.path.join(OUT, 'gen.log'), 'w').write('\n'.join(log) + '\n')
sys.exit(1 if any('ERROR' in l for l in log) else 0)
