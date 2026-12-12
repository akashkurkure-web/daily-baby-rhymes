"""Animate REAL generated keyframes into short clips with a free image-to-video model (Wan 2.2 I2V on a
Hugging Face ZeroGPU Space, AnimateLCM-SVD as fallback). Draws nothing; fails loudly.
Usage: python3 scripts/animate_clips.py <episode_dir> [--only 01_title,03_chorus_a]
Env: HF_TOKEN (optional, free account = own daily GPU quota; without it the small anonymous quota applies)."""
import json, os, shutil, sys, time
from gradio_client import Client, handle_file

EP = sys.argv[1]
ONLY = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
TOKEN = os.environ.get('HF_TOKEN') or None
WAN = os.environ.get('I2V_SPACE', 'zerogpu-aoti/wan2-2-fp8da-aoti-faster')
SVD = 'wangfuyun/AnimateLCM-SVD'
NEG = 'scary, creepy, deformed, extra limbs, melting face, flicker, text, watermark, logo, fast camera shake'
shots = json.load(open(os.path.join(EP, 'shots.json')))
style_motion = shots.get('motion_style', 'gentle smooth cartoon animation, soft natural motion, steady camera')
os.makedirs(os.path.join(EP, 'clips'), exist_ok=True)
log_p = os.path.join(EP, 'clips', 'clip_log.json')
log = json.load(open(log_p)) if os.path.exists(log_p) else {}


def client(space):
    if not TOKEN:
        return Client(space, verbose=False)
    try:
        return Client(space, token=TOKEN, verbose=False)
    except TypeError:
        return Client(space, hf_token=TOKEN, verbose=False)


def frame(sid):
    for e in ('png', 'jpg', 'jpeg'):
        p = os.path.join(EP, 'frames', f'{sid}.{e}')
        if os.path.exists(p):
            return p
    sys.exit(f'STOP: keyframe for {sid} missing. Run scripts/gen_keyframes.py first. Nothing faked.')


def wan(img, prompt, secs):
    c = client(WAN)
    out = c.predict(input_image=handle_file(img), prompt=prompt, steps=6, negative_prompt=NEG,
                    duration_seconds=secs, guidance_scale=1, guidance_scale_2=1, seed=42,
                    randomize_seed=True, api_name='/generate_video')
    v = out[0] if isinstance(out, (list, tuple)) else out
    return v['video'] if isinstance(v, dict) else v


def svd(img):
    c = client(SVD)
    out = c.predict(handle_file(img), 42, True, 80, 8, 1.2, 1, 1024, 576, 4, api_name='/video')
    v = out[0] if isinstance(out, (list, tuple)) else out
    return v['video'] if isinstance(v, dict) else v


failed = []
for s in shots['shots']:
    sid = s['id']
    if ONLY and sid not in ONLY:
        continue
    if s.get('thumbnail'):  # thumbnails stay stills; don't spend GPU quota on them
        continue
    dst = os.path.join(EP, 'clips', f'{sid}.mp4')
    prompt = f"{s.get('motion', 'the characters move gently and smile')}. {style_motion}"
    secs = float(s.get('clip_seconds', 4.5))
    for backend in ('wan', 'svd'):
        try:
            t = time.time()
            path = wan(frame(sid), prompt, secs) if backend == 'wan' else svd(frame(sid))
            shutil.copy(path, dst)
            log[sid] = {'backend': WAN if backend == 'wan' else SVD, 'prompt': prompt, 'seconds': secs,
                        'took_s': round(time.time() - t, 1), 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
            print(f'OK {sid} via {backend} in {log[sid]["took_s"]}s')
            break
        except Exception as e:  # quota, queue, API change: report verbatim
            print(f'{sid}: {backend} failed: {type(e).__name__}: {str(e)[:400]}', file=sys.stderr)
    else:
        failed.append(sid)
    json.dump(log, open(log_p, 'w'), indent=1)
if failed:
    sys.exit(f'STOP: could not animate {failed} (see errors above). Not substituting anything.')
