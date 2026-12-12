"""Hindi voice test: 2 expressive engines + our SFX + playful music, mixed at -14 LUFS. Runs on GitHub Actions (CPU).
A = AI4Bharat Indic Parler-TTS (open model, style set by a text description). B = Edge neural voice hi-IN-SwaraNeural via edge-tts.
Usage: python3 scripts/voice_test.py <out_dir>"""
import asyncio, os, subprocess, sys
import numpy as np, soundfile as sf
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); SR = 48000
LINES = [("अरे! गोलू का हरा मफ़लर... कहाँ गया?", 'pop'), ("चिंता मत करो गोलू! हम ढूँढेंगे!", 'whoosh'),
         ("टिंकू ने लगाई ऊँची छलाँग... बोइंग!", 'boing'), ("मिल गया! हुर्रे!", 'twinkle')]
sys.path.insert(0, os.path.dirname(__file__)); import sfx_music as fx
S = {'pop': fx.pop(), 'whoosh': fx.whoosh(), 'boing': fx.boing(), 'twinkle': fx.twinkle()}
def load(p):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-ar', str(SR), '-ac', '1', p + '.48k.wav'], check=True)
    return sf.read(p + '.48k.wav')[0]
def parler():
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer
    tok = os.environ.get('HF_TOKEN')
    m = ParlerTTSForConditionalGeneration.from_pretrained('ai4bharat/indic-parler-tts', token=tok)
    t = AutoTokenizer.from_pretrained('ai4bharat/indic-parler-tts', token=tok)
    dt = AutoTokenizer.from_pretrained(m.config.text_encoder._name_or_path, token=tok)
    desc = ("Divya speaks in a very cheerful, playful and expressive storytelling voice for little children, with a high pitch, "
            "lively intonation and a slightly slow pace. The recording is very clear and close-sounding with no background noise.")
    outs = []
    for i, (txt, _) in enumerate(LINES):
        torch.manual_seed(1)
        g = m.generate(input_ids=dt(desc, return_tensors='pt').input_ids, prompt_input_ids=t(txt, return_tensors='pt').input_ids)
        p = os.path.join(OUT, f'A_{i}.wav'); sf.write(p, g.cpu().numpy().squeeze(), m.config.sampling_rate); outs.append(load(p))
    return outs
def edge():
    import edge_tts
    outs = []
    for i, (txt, _) in enumerate(LINES):
        p = os.path.join(OUT, f'B_{i}.mp3')
        asyncio.run(edge_tts.Communicate(txt, 'hi-IN-SwaraNeural', rate='-5%', pitch='+25Hz').save(p)); outs.append(load(p))
    return outs
def mix(voc, name):
    gap = int(SR * 0.6); parts, cues, pos = [], [], int(SR * 0.8)
    for (txt, sfx), v in zip(LINES, voc):
        cues.append((pos, sfx)); pos += int(SR * 0.35); parts.append((pos, v)); pos += len(v) + gap
    n = pos + SR; vt = np.zeros(n); st = np.zeros(n)
    for p, v in parts: vt[p:p + len(v)] += v
    for p, s in cues: st[p:p + len(S[s])] += S[s][:n - p] * 0.5
    mu = fx.music(n / SR + 1)[:n] * 0.22
    envl = np.convolve(np.abs(vt), np.ones(4800) / 4800, 'same'); mu *= 1 - 0.6 * np.clip(envl * 8, 0, 1)  # duck under voice
    raw = os.path.join(OUT, f'{name}_raw.wav'); sf.write(raw, np.clip(vt + st + mu, -1, 1), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k',
                    os.path.join(OUT, f'voice_test_{name}.m4a')], check=True)
ok = []
ENG = {'A_parler': parler, 'B_edge': edge}
for name in os.environ.get('VOICE_ENGINES', 'A_parler').split(','):
    fn = ENG[name]
    try:
        mix(fn(), name); ok.append(name); print('OK', name)
    except Exception as e:
        print(f'{name} FAILED: {type(e).__name__}: {str(e)[:500]}', file=sys.stderr)
if not ok:
    sys.exit('STOP: no voice engine worked')
