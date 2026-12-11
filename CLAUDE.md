# Daily Baby Rhymes: project instructions for Claude Code

Automated daily YouTube channel of baby rhymes and gentle woodland stories in a warm 3D storybook look.
The whole pipeline runs in the cloud (Claude Code cloud sessions + hosted APIs). Nothing needs a local GPU.

## Media rules (from Akash, 2026-12-11, non-negotiable)
1. **NO CODE-DRAWN ART.** Never draw characters, animals, trees, sky or environments with SVG, HTML/CSS, Canvas, PIL/numpy shapes or Three.js primitives. Not even as placeholders.
2. **REAL AI MEDIA ONLY.** Every scene is a real 3D original 3D storybook-style `.png` keyframe or `.mp4` clip made by a configured image/video generator (ComfyUI via MCP, or an image/video API key in `.env`).
3. **Remotion / FFmpeg role is limited to:** stitching generated `.mp4` clips (or subtle Ken Burns pan/zoom on generated `.png` keyframes when clips are not available); syncing narration, lullaby music and SFX at **-14 LUFS integrated**, music ducked under vocals; overlaying clean, minimal title/outro text and captions.
4. **FAIL LOUDLY, NEVER FAKE IT.** Before any build run `python3 scripts/check_generators.py`. If no generator is connected, STOP, report which tool/key is missing, and only write `assets_prompts.md` + the pipeline script. Never substitute SVG, drawn or placeholder graphics. Any missing keyframe aborts the render.
5. **Approval.** Show Akash every episode and get his approval before it is final.

## Golden rules
1. **Episode 1 is made manually and reviewed by Akash before any daily automation is turned on.**
2. **Never commit secrets.** Keys live in `.env` (gitignored) or in the cloud environment's secrets. Only `.env.example` is committed.
3. **Toddler-safe always.** Follow `.claude/skills/daily-baby-rhyme-director/SKILL.md` for structure, pacing and visual rules. It overrides any other skill on pacing and motion.
4. **Honest grounding.** No invented facts, stats or claims in narration or metadata. Mark anything unverified with `[VERIFY]`.
5. **Licensing.** Only public-domain rhymes or original lyrics. Every file in `assets/music` and `assets/sfx` needs a row in `assets/LICENSES.md` before it can be used.
6. **Human publishes.** Claude prepares the upload package. A person uploads, marks the video "Made for Kids", and sets the altered/synthetic content disclosure where it applies.

## Stack (cloud)
| Stage | Tool | Key (env var) |
|---|---|---|
| Orchestrator | Claude Code cloud session / scheduled task | none |
| Keyframes (free tier, current) | Cloudflare Workers AI `@cf/black-forest-labs/flux-1-schnell` (10k free neurons/day) | `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` |
| Keyframes (local option) | ComfyUI at `COMFYUI_URL` (default `http://127.0.0.1:8188`) via comfyui-mcp | none |
| Keyframes (paid, later) | fal.ai Flux (dev for finals, schnell for drafts), img2img from `assets/ref_images/` for consistency | `FAL_KEY` |
| Image-to-video | fal.ai Wan (default) or Kling (hero shots only) | `FAL_KEY` |
| Narration / singing voice | Kokoro TTS: free on CPU via `scripts/tts_kokoro.py`; fal.ai Kokoro or ElevenLabs when paid | `FAL_KEY` / `ELEVENLABS_API_KEY` |
| Music & SFX | Curated licensed files in `assets/`, optional ElevenLabs music/SFX | `ELEVENLABS_API_KEY` |
| Assembly & captions | Remotion (`remotion/`) + FFmpeg, ffmpeg-skill MCP for probe/loudness/QA frames | none |
| Scheduling (Step 4) | Claude Code scheduled task or GitHub Actions | repo secrets |

## Daily workflow (one episode)
1. **Plan.** Read `context/episode_history.json` and `context/rhyme_backlog.md`. Pick the next `todo` item that does not repeat a rhyme or lead character from the last 7 episodes.
2. **Write.** Create `episodes/YYYY-MM-DD-<slug>/` with `brief.md` and `script.md` (shot list with timestamps, `[VISUAL]`, `[ON-SCREEN TEXT]`, `[SFX/MUSIC]` cues).
3. **Generate visuals.** Build prompts only from `context/style_bible.md` + `context/characters.json` snippets. Save to `episodes/<id>/frames/` and `episodes/<id>/clips/`. Log every prompt, seed and model in `episodes/<id>/generation_log.json`.
4. **Generate audio.** Narration/vocals to `episodes/<id>/audio/`. Mix with licensed music at -14 LUFS integrated, true peak <= -1.5 dBTP, music sidechain-ducked under vocals.
5. **Assemble.** Render 1920x1080 30fps (long-form) and/or 1080x1920 30fps (Shorts), H.264 `yuv420p`, AAC 48 kHz, plus `.srt` captions. Always render a preview (still frames or low-res) before the full render.
6. **QA.** Extract one frame every 5 s plus every shot boundary. Check for extra limbs, melted faces, text artifacts, scary expressions, off-palette colours, caption overflow, audio clipping. Fix and re-render failed shots only.
7. **Package.** Write `episodes/<id>/metadata.md` (5 titles, description with chapters, tags, pinned comment, thumbnail concept). Append the episode to `context/episode_history.json` and mark the backlog item `done`.

## Episode folder layout
```
episodes/YYYY-MM-DD-<slug>/
  brief.md  script.md  assets_prompts.md  metadata.md
  generation_log.json  qa_report.md
  frames/  clips/  audio/  captions/  render/
```

## Cost guardrails
- Draft with Flux schnell; only final keyframes use Flux dev.
- Animate at most 12 shots per long-form episode; the rest use Ken Burns motion in Remotion.
- Stop and report if one episode's API spend would pass `MAX_EPISODE_COST_USD` from `.env`.
