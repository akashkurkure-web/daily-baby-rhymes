"""Generate REAL AI keyframes for an episode. Never draws anything itself.
Usage: python3 scripts/gen_keyframes.py <episode_dir> [--only 04_frog] [--seed-bump N]
Backends (first ready wins): Cloudflare Workers AI flux-1-schnell -> fal.ai flux/schnell -> Pollinations flux (free, no key). Exits non-zero if none."""
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
EP = sys.argv[1]
only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
bump = int(sys.argv[sys.argv.index('--seed-bump') + 1]) if '--seed-bump' in sys.argv else 0

r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'check_generators.py'), '--json'], capture_output=True, text=True)
if r.returncode != 0:
    print(r.stdout); sys.exit('STOP: no generator connected (see above). No keyframes generated, nothing faked.')
ready = json.loads(r.stdout)['ready']


def post(url, headers, payload, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={**headers, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


GEN = {}  # per-episode generator settings from shots.json "generator"


def multipart(fields):
    b = '----dbr' + str(int(time.time() * 1000))
    out = b''
    for k, v in fields.items():
        out += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    return out + f'--{b}--\r\n'.encode(), f'multipart/form-data; boundary={b}'


def cloudflare(prompt, seed, sh=None):
    acct, tok = os.environ['CLOUDFLARE_ACCOUNT_ID'], os.environ['CLOUDFLARE_API_TOKEN']
    base = f'https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/'
    model = GEN.get('model', '@cf/black-forest-labs/flux-1-schnell')
    if 'flux-2' in model:  # FLUX.2 models take multipart form data with width/height/seed
        sh = sh or {}
        body, ctype = multipart({'prompt': prompt[:2048], 'seed': seed,
                                 'width': sh.get('width', GEN.get('width', 1024)), 'height': sh.get('height', GEN.get('height', 1024))})
        req = urllib.request.Request(base + model, data=body, headers={'Authorization': f'Bearer {tok}', 'Content-Type': ctype})
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            fb = GEN.get('fallback')
            msg = e.read(600).decode('utf-8', 'replace')
            if not fb:
                raise RuntimeError(f'{model} HTTP {e.code}: {msg}')
            print(f'WARNING: {model} HTTP {e.code}: {msg} -> falling back to {fb} (logged)')
            data = json.loads(post(base + fb, {'Authorization': f'Bearer {tok}'}, {'prompt': prompt[:2048], 'steps': 8}))
            model = fb
    else:
        data = json.loads(post(base + model, {'Authorization': f'Bearer {tok}'}, {'prompt': prompt[:2048], 'steps': 8}))
    res = data.get('result', data)
    if not data.get('success', True) or not isinstance(res, dict) or 'image' not in res:
        raise RuntimeError(f'cloudflare error: {str(data)[:300]}')
    return base64.b64decode(res['image']), 'cloudflare/' + model


def pollinations(prompt, seed):
    import urllib.parse
    q = {'width': 1280, 'height': 720, 'seed': seed, 'model': 'flux', 'nologo': 'true', 'enhance': 'false'}
    url = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(prompt) + '?' + urllib.parse.urlencode(q)
    hdr = {'User-Agent': 'daily-baby-rhymes-pipeline'}
    if os.environ.get('POLLINATIONS_TOKEN'):
        hdr['Authorization'] = f"Bearer {os.environ['POLLINATIONS_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=180) as resp:
        img = resp.read()
    if len(img) < 20000 or img[:3] not in (b'\xff\xd8\xff', b'\x89PN'):
        raise RuntimeError(f'pollinations returned {len(img)} bytes, not an image')
    time.sleep(16)  # anonymous tier rate limit
    return img, 'pollinations/flux'


def fal(prompt, seed):
    data = json.loads(post('https://fal.run/fal-ai/flux/schnell', {'Authorization': f"Key {os.environ['FAL_KEY']}"},
                           {'prompt': prompt, 'seed': seed, 'image_size': 'landscape_16_9', 'num_inference_steps': 4}))
    url = data['images'][0]['url']
    with urllib.request.urlopen(url, timeout=120) as resp:
        return resp.read(), 'fal-ai/flux/schnell'


backend = (cloudflare if 'cloudflare_workers_ai' in ready else fal if 'fal' in ready
           else pollinations if 'pollinations' in ready else None)
if backend is None:
    sys.exit(f'STOP: ready generators {ready} have no keyframe backend here yet (ComfyUI goes through comfyui-mcp).')

_cfg = json.load(open(os.path.join(EP, 'shots.json')))
GEN.update(_cfg.get('generator', {}))
shots = _cfg['shots']
fdir = os.path.join(EP, 'frames'); os.makedirs(fdir, exist_ok=True)
logp = os.path.join(EP, 'generation_log.json')
log = json.load(open(logp)) if os.path.exists(logp) else []
for sh in shots:
    if only and sh['id'] not in only.split(','):
        continue
    seed = sh['seed'] + bump
    for attempt in range(3):
        try:
            img, model = backend(sh['prompt'], seed, sh) if backend is cloudflare else backend(sh['prompt'], seed)
            break
        except urllib.error.HTTPError as e:
            body = e.read(600).decode('utf-8', 'replace')
            print(f"{sh['id']}: attempt {attempt + 1} failed: HTTP {e.code}: {body}"); time.sleep(3 * (attempt + 1))
        except (urllib.error.URLError, RuntimeError) as e:
            print(f"{sh['id']}: attempt {attempt + 1} failed: {e}"); time.sleep(3 * (attempt + 1))
    else:
        sys.exit(f"STOP: {sh['id']} failed 3 times. Not substituting anything.")
    ext = 'png' if img[:4] == b'\x89PNG' else 'jpg'
    path = os.path.join(fdir, f"{sh['id']}.{ext}")
    open(path, 'wb').write(img)
    log.append({'shot': sh['id'], 'model': model, 'seed': seed, 'prompt': sh['prompt'], 'file': path, 'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())})
    print('wrote', path)
json.dump(log, open(logp, 'w'), indent=1)
