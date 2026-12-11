"""Fail-loudly check: is any REAL image/video generator connected? Exit 0 = ready, 2 = none.
Usage: python3 scripts/check_generators.py [--json]"""
import json, os, sys, urllib.request, urllib.error


def load_env(path='.env'):
    if os.path.exists(path):
        for ln in open(path):
            ln = ln.strip()
            if ln and not ln.startswith('#') and '=' in ln:
                k, v = ln.split('=', 1)
                os.environ.setdefault(k.strip(), v.split('#')[0].strip())


def get(url, headers=None, timeout=8):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(2000).decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read(500).decode('utf-8', 'replace')
    except Exception as e:  # network refused, DNS, proxy block
        return None, str(e)


load_env()
res = {}
comfy = os.environ.get('COMFYUI_URL', 'http://127.0.0.1:8188').rstrip('/')
code, body = get(comfy + '/system_stats', timeout=4)
res['comfyui'] = {'ready': code == 200, 'detail': f'{comfy} -> {code or body[:120]}'}

acct, tok = os.environ.get('CLOUDFLARE_ACCOUNT_ID'), os.environ.get('CLOUDFLARE_API_TOKEN')
if acct and tok:
    code, body = get('https://api.cloudflare.com/client/v4/user/tokens/verify', {'Authorization': f'Bearer {tok}'})
    ok = code == 200 and '"active"' in body
    res['cloudflare_workers_ai'] = {'ready': ok, 'detail': f'token verify -> {code or body[:160]}'}
else:
    res['cloudflare_workers_ai'] = {'ready': False, 'detail': 'CLOUDFLARE_ACCOUNT_ID and/or CLOUDFLARE_API_TOKEN not set'}

code, body = get('https://image.pollinations.ai/models', timeout=10)
res['pollinations'] = {'ready': code == 200, 'detail': f'image.pollinations.ai -> {code or body[:120]} (free, no key; watermark unless POLLINATIONS_TOKEN)'}

fal = os.environ.get('FAL_KEY')
res['fal'] = {'ready': bool(fal), 'detail': 'FAL_KEY set (not verified)' if fal else 'FAL_KEY not set'}

ready = [k for k, v in res.items() if v['ready']]
if '--json' in sys.argv:
    print(json.dumps({'ready': ready, 'checks': res}, indent=1))
else:
    for k, v in res.items():
        print(f"{'READY  ' if v['ready'] else 'MISSING'}  {k:22s} {v['detail']}")
if not ready:
    print('\nSTOP: no real image/video generator is connected. Do not build. Connect one of the above first.', file=sys.stderr)
    sys.exit(2)
print('\nOK: generator(s) ready:', ', '.join(ready), file=sys.stderr)
