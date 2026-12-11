"""Free local narration with Kokoro ONNX (CPU). Usage: python3 scripts/tts_kokoro.py <episode_dir> [model_dir]"""
import json, sys, os
import soundfile as sf
from kokoro_onnx import Kokoro
ep = sys.argv[1]; md = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("KOKORO_MODEL_DIR", "models/kokoro")
for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
    if not os.path.exists(os.path.join(md, f)):
        sys.exit(f"missing {md}/{f}; download from github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0)")
k = Kokoro(os.path.join(md, "kokoro-v1.0.onnx"), os.path.join(md, "voices-v1.0.bin"))
voice = os.environ.get("KOKORO_VOICE", "af_heart"); speed = float(os.environ.get("KOKORO_SPEED", "0.85"))
lines = json.load(open(os.path.join(ep, "lines.json")))
os.makedirs(os.path.join(ep, "audio"), exist_ok=True)
out = []
for ln in lines:
    samples, sr = k.create(ln["text"], voice=voice, speed=speed, lang="en-us")
    p = os.path.join(ep, "audio", f"{ln['id']}.wav"); sf.write(p, samples, sr)
    out.append({**ln, "wav": p, "dur": round(len(samples) / sr, 3)})
    print(ln["id"], out[-1]["dur"])
json.dump(out, open(os.path.join(ep, "audio", "timing.json"), "w"), indent=1)
