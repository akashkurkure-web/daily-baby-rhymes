# qa_report.md: The Bouncy Berry Surprise

Render: `render/bouncy-berry-surprise_9x16.mp4`, 1080x1920, 30 fps, H.264 yuv420p, 50.00 s, silent AAC 48 kHz track. Scene clips: `render/scenes/*.mp4` (5 s each; 09 is 5.2 s because of the 0.2 s dissolve into 10).
Keyframes: Cloudflare Workers AI `flux-2-klein-4b`, native 1088x1920, seeds 2101–2110 (thumb 2199). Log: `generation_log.json`.

| Scene | Result | Note |
|---|---|---|
| 01 hook | pass | Burrow, berry on stone, sunbeams |
| 02 pip | pass, minor | Pip sits ON the strawberry rather than behind it |
| 03 reach | pass | |
| 04 catapult | pass | Berry in the air above the mushrooms, Pip small in frame |
| 05 look up | pass | Mouths open, eyes up |
| 06 berry hat | pass | Best shot; not cross-eyed |
| 07 laugh | pass | Tongue out, happy |
| 08 share | minor | Strawberries look like two whole berries, not halves |
| 09 crunch | pass | |
| 10 hug | pass | Butterflies faint |
| thumb | pass | |

Open issue: Milo reads as a hamster/gopher (big eyes, round nose, small paws), not a true mole. That follows the sheet's description; a mole look needs a pointed pink snout and big spade digging paws. Waiting on Akash.
No extra limbs, melted faces, text or watermarks seen at contact-sheet and frame-sample level.
