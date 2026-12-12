"""Assemble a SILENT Short (or long-form) from REAL generated keyframes/clips. Draws nothing.
For episodes where audio (music + SFX) is added later in an editor such as CapCut.
- One 5 s gentle Ken Burns clip per shot (or the generated clips/<id>.mp4 if present) -> render/scenes/<id>.mp4
- Stitched master with clean cuts, plus any dissolves listed in shots.json "transitions" -> render/<slug>_<fmt>.mp4
- A silent 48 kHz AAC track is included so editors and YouTube accept the file.
Aborts if any keyframe is missing. Nothing is substituted.
Usage: python3 scripts/assemble_silent.py <episode_dir> [--format 9x16|16x9] [--preview] [--dry-run]
  --preview  writes only render/preview_contact.jpg (all keyframes on one sheet) for a quick look."""
import json, os, shutil, subprocess, sys, tempfile

EP = sys.argv[1].rstrip('/')
FMT = sys.argv[sys.argv.index('--format') + 1] if '--format' in sys.argv else '9x16'
DRY, PREVIEW = '--dry-run' in sys.argv, '--preview' in sys.argv
W, H = (1080, 1920) if FMT == '9x16' else (1920, 1080)
FPS = 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

for tool in ('ffmpeg', 'ffprobe'):
    if not shutil.which(tool):
        sys.exit(f'STOP: {tool} not in PATH')
cfg = json.load(open(os.path.join(EP, 'shots.json')))
shots = [s for s in cfg['shots'] if not s.get('thumbnail')]
trans = cfg.get('transitions', {})


def run(cmd):
    print('+', ' '.join(cmd) if DRY else ' '.join(cmd[:8]) + ' ...')
    if not DRY:
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'STOP: ffmpeg failed: {r.stderr[-800:]}')


def source(s):
    clip = os.path.join(EP, 'clips', f"{s['id']}.mp4")
    if os.path.exists(clip):
        return 'clip', clip
    for e in ('png', 'jpg', 'jpeg'):
        p = os.path.join(EP, 'frames', f"{s['id']}.{e}")
        if os.path.exists(p):
            return 'img', p
    return None, None


srcs = [source(s) for s in shots]
missing = [s['id'] for s, (k, _) in zip(shots, srcs) if k is None]
if missing:
    sys.exit(f'STOP: missing generated keyframes/clips for {missing}. Run scripts/gen_keyframes.py. Nothing faked.')

rdir = os.path.join(EP, 'render'); os.makedirs(os.path.join(rdir, 'scenes'), exist_ok=True)
if PREVIEW:
    imgs = [p for k, p in srcs if k == 'img']
    ins = sum((['-i', p] for p in imgs), [])
    cols = 5
    rows = -(-len(imgs) // cols)
    tw, th = (216, 384) if FMT == '9x16' else (384, 216)
    fc = ''.join(f'[{i}:v]scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}[t{i}];' for i in range(len(imgs)))
    layout = '|'.join(f'{(i % cols) * tw}_{(i // cols) * th}' for i in range(len(imgs)))
    fc += ''.join(f'[t{i}]' for i in range(len(imgs))) + f'xstack=inputs={len(imgs)}:layout={layout}[v]'
    run(['ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', fc, '-map', '[v]', '-frames:v', '1', '-q:v', '3', os.path.join(rdir, 'preview_contact.jpg')])
    sys.exit(0)

# per-shot durations: extend the outgoing shot of each dissolve so total runtime stays as planned
durs = [float(s.get('dur', 5)) for s in shots]
xf = []
for i in range(len(shots) - 1):
    t = trans.get(f"{shots[i]['id']}->{shots[i + 1]['id']}")
    xf.append(float(t['dur']) if isinstance(t, dict) and t.get('type') == 'dissolve' else 0.0)
for i, d in enumerate(xf):
    durs[i] += d

segs = []
for s, (kind, path), dur in zip(shots, srcs, durs):
    n = int(round(dur * FPS)); out = os.path.join(rdir, 'scenes', f"{s['id']}.mp4")
    if kind == 'clip':
        vf = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration={dur}'
        run(['ffmpeg', '-y', '-v', 'error', '-i', path, '-t', f'{dur:.3f}', '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out])
    else:
        m = s.get('move', {})
        z0, z1 = float(m.get('z0', 1.0)), float(m.get('z1', 1.04))
        z0, z1 = max(1.0, z0), max(1.0, z1)
        if abs(z1 - z0) > 0.0501:
            sys.exit(f"STOP: {s['id']} zoom change > 5% (director rule)")
        px, py = int(m.get('pan_x', 0)), int(m.get('pan_y', 0))
        fx = f'(0.5-0.1*{px}+0.2*{px}*on/{n})' if px else '0.5'
        fy = f'(0.5+0.1*{-py}-0.2*{-py}*on/{n})' if py else '0.5'
        # always keep a little zoom headroom so pans have room to move
        zb = 1.03 if (px or py) else 0
        z = f"max({zb},{z0}+({z1}-{z0})*on/{n})"
        vf = (f'scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase:in_range=auto:out_range=tv,crop={W * 2}:{H * 2},format=yuv420p,'
              f"zoompan=z='{z}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d={n}:s={W}x{H}:fps={FPS}")
        run(['ffmpeg', '-y', '-v', 'error', '-i', path, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS), out])
    segs.append((out, dur))

# stitch: concat for cuts, xfade where a dissolve is listed
inputs = sum((['-i', p] for p, _ in segs), [])
# normalise timebase/fps so concat and xfade can be chained
fc = [f'[{i}:v]fps={FPS},setpts=PTS-STARTPTS[s{i}]' for i in range(len(segs))]
prev, t = '[s0]', segs[0][1]
for i in range(1, len(segs)):
    d = xf[i - 1]
    if d > 0:
        fc.append(f'{prev}[s{i}]xfade=transition=fade:duration={d}:offset={t - d:.3f},fps={FPS}[v{i}]')
        t += segs[i][1] - d
    else:
        fc.append(f'{prev}[s{i}]concat=n=2:v=1:a=0,fps={FPS}[v{i}]')
        t += segs[i][1]
    prev = f'[v{i}]'
fc.append(f'{prev}scale=in_range=auto:out_range=tv,format=yuv420p[v]')
total = t
slug = os.path.basename(EP).split('-', 3)[-1]
out = os.path.join(rdir, f'{slug}_{FMT}.mp4')

# audio: original music bed + SFX cues from shots.json "audio"/"sfx_cues", loudness-normalised (-14 LUFS, TP -1.5)
aud = cfg.get('audio')
if aud and not DRY:
    import numpy as np, soundfile as sf
    SR = 48000
    mix = np.zeros(int(total * SR) + SR)
    def load(p):
        p = os.path.join(ROOT, p)
        if not os.path.exists(p):
            sys.exit(f'STOP: audio file missing: {p}')
        x, sr = sf.read(p, dtype='float64', always_2d=True)
        if sr != SR:
            sys.exit(f'STOP: {p} must be 48 kHz')
        return x.mean(axis=1)
    m = load(aud['music']) * 10 ** (aud.get('music_gain_db', -20) / 20)
    if len(m) < len(mix):
        m = np.tile(m, int(np.ceil(len(mix) / len(m))))
    mix += m[:len(mix)]
    fade = int(1.5 * SR); end = int(total * SR); mix[end - fade:end] *= np.linspace(1, 0, fade); mix[end:] = 0
    start = 0.0
    for sh, d0 in zip(shots, [float(x.get('dur', 5)) for x in shots]):
        for c in sh.get('sfx_cues', []):
            x = load(c['sfx']) * 10 ** (c.get('gain_db', -10) / 20)
            a = int((start + c['at']) * SR); e = min(len(mix), a + len(x)); mix[a:e] += x[:e - a]
        start += d0
    raw = os.path.join(rdir, 'mix_raw.wav'); sf.write(raw, mix[:end].astype(np.float32), SR)
    I, TP = aud.get('target_lufs', -14), aud.get('true_peak', -1.5)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', raw, '-af', f'loudnorm=I={I}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    os.makedirs(os.path.join(EP, 'audio'), exist_ok=True)
    final = os.path.join(EP, 'audio', 'mix_final.wav')
    run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af',
         f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000",
         '-ar', '48000', final])
    os.remove(raw)
    # loudnorm falls back short of target when SFX peaks hit the TP ceiling: top up with gain + soft limiter
    for _ in range(2):
        r = subprocess.run(['ffmpeg', '-nostats', '-i', final, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        got = float([l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1])
        if abs(got - I) <= 0.5:
            break
        tmpw = final.replace('.wav', '.tmp.wav')
        run(['ffmpeg', '-y', '-v', 'error', '-i', final, '-af', f'volume={I - got:.2f}dB,alimiter=limit={10 ** ((TP - 0.5) / 20):.3f}:level=false:attack=2:release=60', '-ar', '48000', tmpw])
        os.replace(tmpw, final)
    ain = ['-i', final]
else:
    ain = ['-f', 'lavfi', '-t', f'{total:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']
run(['ffmpeg', '-y', '-v', 'error', *inputs, *ain,
     '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', f'{len(segs)}:a', '-t', f'{total:.3f}',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS),
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', out])
if aud and not DRY:
    r = subprocess.run(['ffmpeg', '-nostats', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    lines = [l.strip() for l in r.splitlines()]
    print('loudness:', [l for l in lines if l.startswith('I:')][-1], '| true peak:', [l for l in lines if l.startswith('Peak:')][-1])
print(f'wrote {out} ({total:.2f} s) and {len(segs)} scene clips in {rdir}/scenes/')
