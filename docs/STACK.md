# Stack decisions and cost (Step 1, 2026-12-11)

Constraint: Windows PC, 8 GB RAM, no usable GPU. Everything runs in Claude Code cloud sessions + hosted APIs.

## Repo vetting (checked 2026-12-11 via GitHub API + shallow clone scan)
| Repo | Stars / last push | License | Safety scan | Use in cloud setup |
|---|---|---|---|---|
| artokun/comfyui-mcp | ~1.0k / 2026-12-10 | MIT | Large (2k files), active. Spawns processes and reads LLM credential files for its own sidebar agent. Normal for its scope but broad. | **Skip.** Built for a local/LAN ComfyUI. Its Comfy Cloud mode drops WebSocket and local-only tools. Calling fal.ai directly is simpler and cheaper. Revisit only if we move to Comfy Cloud workflows. |
| haidrrrry/claude-remotion-skill | ~1.7k / 2026-12-08 | MIT | Markdown + one theme.ts + a zip script. No code execution. | **Use.** Vendored to `.claude/skills/remotion-motion-graphics/` (commit f76b998). Toddler pacing rules override its punchy defaults. |
| kajisho5/ffmpeg-skill | ~15.9k / 2026-12-10 | MIT | Python stdlib scripts + stdio MCP server, no API keys, no network. Install verified in a cloud container. | **Use.** Installed by `scripts/setup_cloud.sh` (pinned 4.40.16), wired in `.mcp.json`. Probe, loudness, captions, QA frames. |
| instavar/remotion-templates | 4 / 2026-11-10 | MIT | Small, uses dotenv for narration scripts. | **Optional, skip for now.** Very low adoption. We may borrow its narration-sync idea when building `remotion/` in Step 2. |

## Cloud services picked
| Stage | Pick | Why |
|---|---|---|
| Keyframes | fal.ai Flux schnell (drafts) + Flux dev image-to-image (finals from reference images) | Cheap drafts, consistent characters via img2img |
| Image-to-video | fal.ai Wan (default), Kling 2.5 turbo Pro (hero shots) | Wan is cheapest per second; Kling for better motion when needed |
| Voice | fal.ai Kokoro TTS (default), ElevenLabs v3 (optional premium) | Kokoro was your original pick; same model, hosted |
| Music/SFX | Licensed library in `assets/` (free), ElevenLabs music/SFX optional | Keeps license proof simple |
| Assembly | Remotion + FFmpeg in the cloud container | No GPU needed |
| Schedule | Claude Code scheduled task or GitHub Actions (Step 4) | |

One API key covers the default path: `FAL_KEY`.

## Cost per episode (estimate, list prices fetched 2026-12-11, [VERIFY] on each model page before relying on them)
Unit prices: Flux schnell $0.003/MP, Flux dev $0.025/MP (img2img $0.03/MP), Wan $0.05/s, Kling 2.5 turbo Pro $0.07/s, Kokoro (fal) $0.02/1k chars, ElevenLabs TTS v3 $0.08/1k chars, ElevenLabs music $0.15/min.
Assumes a 3-min long-form episode, 36 shots, 1920x1080 frames (~2.1 MP), 30% regeneration, ~2,500 narration characters.

| Tier | What | Long-form 16:9 | Short 9:16 (~45 s) |
|---|---|---|---|
| Lean | Drafts + finals, 8 Wan clips x 5 s, Kokoro, library music | ~$5.40 | ~$1.50 |
| Standard (default) | 12 Wan clips x 5 s | ~$6.40 | ~$1.90 |
| Premium | 12 Kling clips, ElevenLabs voice + music | ~$8.30 | ~$2.50 |

Daily long-form + Short on Standard: about **$8/day, ~$250/month**, plus your Claude plan. Rendering in the cloud container costs nothing extra. GitHub Actions on a private repo includes 2,000 free minutes/month on the free plan [VERIFY].

Sources: https://fal.ai/pricing.md , https://elevenlabs.io/pricing/api
