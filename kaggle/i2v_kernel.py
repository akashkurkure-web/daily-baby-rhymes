"""Runs ON a Kaggle GPU notebook (free, ~30 GPU h/week). Animates REAL keyframes from the attached dataset
into clips with LTX-Video image-to-video (diffusers). Draws nothing. Outputs /kaggle/working/clips/<id>.mp4.
Pushed and polled by scripts/kaggle_animate.py. UNTESTED until Kaggle keys exist: check the first run's log."""
import glob, json, os, subprocess, sys, time
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', 'diffusers', 'transformers', 'accelerate',
                'sentencepiece', 'imageio', 'imageio-ffmpeg'], check=True)
import torch
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video, load_image

inp = glob.glob('/kaggle/input/*/job.json')
if not inp:
    sys.exit('STOP: job.json not found in attached dataset')
root = os.path.dirname(inp[0]); job = json.load(open(inp[0]))
dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
pipe = LTXImageToVideoPipeline.from_pretrained(job.get('model', 'Lightricks/LTX-Video'), torch_dtype=dtype)
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
NEG = 'worst quality, inconsistent motion, blurry, jittery, distorted, scary, deformed, extra limbs, text, watermark'
os.makedirs('/kaggle/working/clips', exist_ok=True); log = {}
W, H = job.get('width', 768), job.get('height', 512)
for s in job['shots']:
    t = time.time()
    img = load_image(os.path.join(root, s['frame']))
    sc = max(W / img.width, H / img.height); img = img.resize((round(img.width * sc), round(img.height * sc)))
    l, tp = (img.width - W) // 2, (img.height - H) // 2; img = img.crop((l, tp, l + W, tp + H))  # center crop, no stretch
    frames = pipe(image=img, prompt=s['prompt'], negative_prompt=NEG, width=W, height=H,
                  num_frames=job.get('num_frames', 121), num_inference_steps=job.get('steps', 40),
                  generator=torch.Generator('cpu').manual_seed(s.get('seed', 42))).frames[0]
    export_to_video(frames, f"/kaggle/working/clips/{s['id']}.mp4", fps=24)
    log[s['id']] = {'model': job.get('model', 'Lightricks/LTX-Video'), 'prompt': s['prompt'], 'took_s': round(time.time() - t, 1)}
    print('OK', s['id'], log[s['id']]['took_s'], flush=True)
    json.dump(log, open('/kaggle/working/clips/clip_log.json', 'w'), indent=1)
