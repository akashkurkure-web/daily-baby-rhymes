"""Animate keyframes on a free Kaggle GPU (runs from GitHub Actions; kaggle.com is reachable there).
Uploads frames + job as a private dataset, pushes kaggle/i2v_kernel.py as a private GPU notebook, polls, downloads clips.
Usage: python3 scripts/kaggle_animate.py <episode_dir> [--only a,b]   Env: KAGGLE_USERNAME, KAGGLE_KEY"""
import json, os, shutil, subprocess, sys, tempfile, time
EP = sys.argv[1]
ONLY = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
U = os.environ.get('KAGGLE_USERNAME')
if not U or not os.environ.get('KAGGLE_KEY'):
    sys.exit('STOP: KAGGLE_USERNAME / KAGGLE_KEY missing (add them as GitHub secrets)')
sh = json.load(open(os.path.join(EP, 'shots.json'))); ms = sh.get('motion_style', '')
DS, KN = f'{U}/dbr-i2v-input', f'{U}/dbr-i2v'
k = lambda *a, **kw: subprocess.run(['kaggle', *a], check=kw.get('check', True), capture_output=True, text=True)

d = tempfile.mkdtemp(); shots = []
for s in sh['shots']:
    if ONLY and s['id'] not in ONLY:
        continue
    f = next((os.path.join(EP, 'frames', f"{s['id']}.{e}") for e in ('png', 'jpg') if os.path.exists(os.path.join(EP, 'frames', f"{s['id']}.{e}"))), None)
    if not f:
        sys.exit(f"STOP: keyframe {s['id']} missing. Nothing faked.")
    shutil.copy(f, d); shots.append({'id': s['id'], 'frame': os.path.basename(f), 'prompt': f"{s.get('motion', '')}. {ms}"})
json.dump({'shots': shots, 'model': os.environ.get('KAGGLE_I2V_MODEL', 'Lightricks/LTX-Video')}, open(os.path.join(d, 'job.json'), 'w'), indent=1)
json.dump({'title': 'dbr-i2v-input', 'id': DS, 'licenses': [{'name': 'other'}]}, open(os.path.join(d, 'dataset-metadata.json'), 'w'))
r = k('datasets', 'version', '-p', d, '-m', EP, '--dir-mode', 'zip', check=False)
if r.returncode:
    r = k('datasets', 'create', '-p', d, '--dir-mode', 'zip', check=False)
print(r.stdout[-500:], r.stderr[-500:])
time.sleep(60)  # let the dataset version finish processing

kd = tempfile.mkdtemp(); shutil.copy('kaggle/i2v_kernel.py', kd)
json.dump({'id': KN, 'title': 'dbr-i2v', 'code_file': 'i2v_kernel.py', 'language': 'python', 'kernel_type': 'script',
           'is_private': True, 'enable_gpu': True, 'enable_internet': True, 'dataset_sources': [DS]},
          open(os.path.join(kd, 'kernel-metadata.json'), 'w'))
r = k('kernels', 'push', '-p', kd, check=False); print(r.stdout, r.stderr)
if r.returncode:
    sys.exit('STOP: kaggle kernels push failed (phone-verified account needed for GPU)')
t0 = time.time()
while time.time() - t0 < 5.5 * 3600:
    time.sleep(60); st = k('kernels', 'status', KN, check=False).stdout.lower(); print(st.strip(), flush=True)
    if 'complete' in st or 'error' in st or 'cancel' in st:
        break
o = tempfile.mkdtemp(); k('kernels', 'output', KN, '-p', o, check=False)
os.makedirs(os.path.join(EP, 'clips'), exist_ok=True); got = []
for root, _, files in os.walk(o):
    for f in files:
        if f.endswith('.mp4') or f == 'clip_log.json':
            shutil.copy(os.path.join(root, f), os.path.join(EP, 'clips', f)); got.append(f)
        if f.endswith('.log'):
            print(open(os.path.join(root, f)).read()[-3000:])
print('downloaded', got)
miss = [s['id'] for s in shots if f"{s['id']}.mp4" not in got]
if miss:
    sys.exit(f'STOP: Kaggle did not return clips for {miss}. Nothing faked.')
