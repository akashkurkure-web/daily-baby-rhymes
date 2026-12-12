"""Assemble an episode from REAL generated keyframes/clips. Draws nothing.
Ken Burns on frames/<shot>.png|jpg (or uses clips/<shot>.mp4 if present), syncs Kokoro narration + music
(ducked, -14 LUFS), overlays minimal captions. Aborts if any keyframe is missing.
Usage: python3 scripts/assemble.py <episode_dir> [--format 16x9|9x16] [--dry-run]"""
import json, os, shutil, subprocess, sys, tempfile
import numpy as np
import soundfile as sf

EP = sys.argv[1]
FMT = sys.argv[sys.argv.index('--format') + 1] if '--format' in sys.argv else '16x9'
DRY = '--dry-run' in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'assets/fonts/Fredoka-Bold.ttf')
MUSIC = os.path.join(ROOT, 'assets/music/lullaby_xylo_01.wav')
W, H = (1920, 1080) if FMT == '16x9' else (1080, 1920)
FPS, LEAD, GAP, TAIL, XF = 30, 0.8, 0.9, 2.2, 0.5

for tool in ('ffmpeg', 'ffprobe'):
    if not shutil.which(tool):
        sys.exit(f'STOP: {tool} not in PATH')
timing = os.path.join(EP, 'audio', 'timing.json')
if not os.path.exists(timing):
    sys.exit('STOP: narration missing, run scripts/tts_kokoro.py first')
if not os.path.exists(FONT):
    sys.exit(f"STOP: caption font missing: {FONT}")
if not os.path.exists(MUSIC):
    sys.exit(f'STOP: music missing, run: python3 scripts/make_lullaby.py {MUSIC}')
lines = json.load(open(timing))
shots = json.load(open(os.path.join(EP, 'shots.json')))['shots']

# timeline: shots follow scene changes in lines.json, in order
t = LEAD
for ln in lines:
    ln['start'] = t; t += ln['dur'] + GAP
TOTAL = t + TAIL
groups = []
for ln in lines:
    if groups and groups[-1]['scene'] == ln['scene'] and ln['scene'] != 'chorus':
        groups[-1]['lines'].append(ln)
    else:
        groups.append({'scene': ln['scene'], 'lines': [ln]})
if len(groups) != len(shots) or any(g['scene'] != s['scene'] for g, s in zip(groups, shots)):
    sys.exit(f"STOP: shots.json scenes {[s['scene'] for s in shots]} do not match narration {[g['scene'] for g in groups]}")
for i, g in enumerate(groups):
    g['t0'] = 0 if i == 0 else g['lines'][0]['start'] - 0.35
for i, g in enumerate(groups):
    g['t1'] = groups[i + 1]['t0'] if i + 1 < len(groups) else TOTAL

# every shot needs a real generated source
missing, src = [], []
for s in shots:
    clip = os.path.join(EP, 'clips', f"{s['id']}.mp4")
    img = next((os.path.join(EP, 'frames', f"{s['id']}.{e}") for e in ('png', 'jpg', 'jpeg') if os.path.exists(os.path.join(EP, 'frames', f"{s['id']}.{e}"))), None)
    src.append(('clip', clip) if os.path.exists(clip) else ('img', img) if img else None)
    if src[-1] is None:
        missing.append(s['id'])
if missing:
    sys.exit(f'STOP: missing generated keyframes/clips for {missing}. Run scripts/gen_keyframes.py. Nothing faked.')

MOVES = {'title': (1.00, 1.06, 0), 'mole_wake': (1.04, 1.10, 0), 'chorus': (1.06, 1.06, 1), 'frog': (1.08, 1.00, 0),
         'bunny': (1.00, 1.06, 0), 'goodbye': (1.06, 1.00, 0)}


def run(cmd):
    print('+', ' '.join(cmd[:6]), '...') if not DRY else print('+', ' '.join(cmd))
    if not DRY:
        subprocess.run(cmd, check=True)


tmp = tempfile.mkdtemp(prefix='assemble_')
segs = []
for i, (g, s, (kind, path)) in enumerate(zip(groups, shots, src)):
    dur = (g['t1'] - g['t0']) + (XF if i + 1 < len(groups) else 0)
    n = int(round(dur * FPS)); out = os.path.join(tmp, f'seg{i:02d}.mp4')
    if kind == 'clip':
        cd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                  capture_output=True, text=True).stdout.strip() or dur)
        slow = min(1.6, max(1.0, dur / cd))  # gentle slow-motion to fill the shot (toddler pace), then hold
        vf = (f'setpts={slow:.3f}*PTS,minterpolate=fps={FPS}:mi_mode=blend,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,'
              f'crop={W}:{H},tpad=stop_mode=clone:stop_duration={dur}')
        run(['ffmpeg', '-y', '-v', 'error', '-i', path, '-t', f'{dur:.3f}', '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out])
    else:
        z0, z1, pan = MOVES[g['scene']]
        z = f"{z0}+({z1}-{z0})*on/{n}"
        x = f"(iw-iw/zoom)*(0.35+0.3*on/{n})" if pan else "iw/2-(iw/zoom/2)"
        vf = (f'scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},'
              f"zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}")
        run(['ffmpeg', '-y', '-v', 'error', '-i', path, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out])
    segs.append((out, dur))

# crossfade chain
inputs, fc, prev, off = [], [], '0:v', 0.0
for i, (p, d) in enumerate(segs):
    inputs += ['-i', p]
for i in range(1, len(segs)):
    off += segs[i - 1][1] - XF
    fc.append(f'[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]'); prev = f'x{i}'
# captions (minimal, rounded font, soft box), title + outro fade
cap_dir = os.path.join(tmp, 'caps'); os.makedirs(cap_dir, exist_ok=True)
fs = 96 if FMT == '16x9' else 84
draws = []
# title at top; sung lines at the bottom so they never cover faces (9:16 sits above the Shorts UI)
ytop = int(H * 0.07)
ybot = f"{int(H * (0.90 if FMT == '16x9' else 0.74))}-text_h"
for k, ln in enumerate(lines):
    tf = os.path.join(cap_dir, f'{k}.txt'); open(tf, 'w').write(ln['caption'])
    a, b = ln['start'] - 0.1, ln['start'] + ln['dur'] + GAP - 0.05
    big = ln['id'] == 'title'
    draws.append(f"drawtext=fontfile='{FONT}':textfile='{tf}':fontsize={int(fs * 1.2) if big else fs}:fontcolor=0x5C3A28:"
                 f"box=1:boxcolor=0xFFF9EE@0.88:boxborderw=28:x=(w-text_w)/2:y={ytop if big else ybot}:"
                 f"alpha='min(1,(t-{a:.2f})/0.35)':enable='between(t,{a:.2f},{b:.2f})'")
fc.append(f"[{prev}]{','.join(draws)},fade=t=out:st={TOTAL - 1.2:.2f}:d=1.2,format=yuv420p[v]")

# audio: narration track + ducked music, -14 LUFS
SR = 24000
voice = np.zeros(int(TOTAL * SR) + SR, np.float32)
for ln in lines:
    a, sr = sf.read(ln['wav'], dtype='float32'); s0 = int(ln['start'] * SR); voice[s0:s0 + len(a)] += a
vw = os.path.join(tmp, 'voice.wav'); sf.write(vw, voice[:int(TOTAL * SR)], SR)
af = (f"[{len(segs)}:a]aresample=48000,asplit=2[vo][sc];"
      f"[{len(segs) + 1}:a]atrim=0:{TOTAL:.2f},volume=0.35,afade=t=in:d=1,afade=t=out:st={TOTAL - 2.5:.2f}:d=2.5[mu];"
      f"[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[duck];"
      f"[vo][duck]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
os.makedirs(os.path.join(EP, 'render'), exist_ok=True)
out = os.path.join(EP, 'render', f'episode_{FMT}.mp4')
run(['ffmpeg', '-y', '-v', 'error', *inputs, '-i', vw, '-stream_loop', '-1', '-i', MUSIC,
     '-filter_complex', ';'.join(fc) + ';' + af, '-map', '[v]', '-map', '[a]', '-t', f'{TOTAL:.3f}',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS),
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out])

# second pass: hit -14 LUFS precisely (single-pass loudnorm lands ~1 LU low)
if not DRY:
    r = subprocess.run(['ffmpeg', '-nostats', '-i', out, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float([l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1])
    if abs(I + 14) > 0.5:
        fixed = out.replace('.mp4', '.tmp.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.75:level=false',
                        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', fixed], check=True)
        os.replace(fixed, out)
    print(f'loudness pass 1: {I} LUFS -> target -14')

def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}'
os.makedirs(os.path.join(EP, 'captions'), exist_ok=True)
with open(os.path.join(EP, 'captions', 'en.srt'), 'w') as f:
    for i, ln in enumerate(lines, 1):
        f.write(f"{i}\n{ts(ln['start'])} --> {ts(ln['start'] + ln['dur'] + 0.3)}\n{ln['text']}\n\n")
print(('DRY RUN ok: ' if DRY else 'wrote ') + out, f'{TOTAL:.2f}s')
