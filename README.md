# daily-baby-rhymes

Cloud pipeline for a daily baby-rhyme / woodland-story YouTube channel in a warm 3D storybook style.
Claude Code orchestrates; fal.ai makes images, clips and voice; Remotion + FFmpeg assemble; a human reviews and uploads.

- Project rules: [CLAUDE.md](CLAUDE.md)
- Episode director skill: [.claude/skills/daily-baby-rhyme-director/SKILL.md](.claude/skills/daily-baby-rhyme-director/SKILL.md)
- Stack, repo vetting and cost: [docs/STACK.md](docs/STACK.md)

## Setup (cloud)
1. Add `FAL_KEY` (and optionally `ELEVENLABS_API_KEY`) as environment secrets. See `.env.example`.
2. `bash scripts/setup_cloud.sh --dry-run`, then `bash scripts/setup_cloud.sh`.

## Status
- [x] Step 1: vet stack, scaffold repo
- [ ] Step 2: style bible, characters, rhyme backlog, Remotion starter
- [ ] Step 3: Episode 1 made manually and reviewed
- [ ] Step 4: daily automation
