# assets_prompts.md: Little Mole Says Hello! (episode 2026-12-11)

Generator (free, no key): Pollinations `flux` model at 1280x720 via GitHub Actions. Optional: Cloudflare Workers AI `flux-1-schnell` (1024x1024) when keys are set. Fixed seed per shot.

**Watermark:** anonymous Pollinations images carry a small 'pollinations.ai' mark bottom-right. Fine for review; before publishing, add a free `POLLINATIONS_TOKEN` (removes it legitimately) or switch generator. Do not crop it out.
Alternatives: ComfyUI (Flux dev + IP-Adapter from `assets/ref_images/`) or fal.ai when budget allows. Same prompts, same seeds.

**Character consistency risk:** flux-1-schnell on Workers AI takes no reference image, so characters are held only by the locked text descriptions + seeds below. Review all 8 keyframes before assembly and regenerate any off-model shot with a new seed.

## Locked style suffix (appended to every prompt)
> original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos

## Locked characters
- **Little Mole:** Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf
- **Froggy:** Froggy, an original baby frog character with soft teal-green skin covered in small butter-yellow spots, a pale cream belly, big round friendly eyes, a wide gentle smile, wearing a little red-and-white mushroom cap as a hat
- **Bunny:** Bunny, an original baby bunny character with fluffy cream fur, peach-colored inner ears, a tiny pink nose, big sparkly brown eyes, rosy cheeks, a small lavender flower tucked behind one ear

## Shots (one keyframe each, Ken Burns in assembly)

| # | Shot id | Scene / lyric | Seed | Camera move |
|---|---|---|---|---|
| 1 | `01_title` | title: Little Mole Says Hello! | 101 | slow push-in 1.00→1.06 |
| 2 | `02_mole_wake` | mole_wake: Little Mole wakes up. Yawn, yawn, yawn. / Peeking out to see the golden dawn. | 102 | slow push-in on face 1.04→1.10 |
| 3 | `03_chorus_a` | chorus: Hello, sun! Hello, tree! Hello, forest! Hello, me! | 103 | gentle pan L→R |
| 4 | `04_frog` | frog: Froggy hops by. One, two, three! / Ribbit, ribbit! Come and see! | 104 | slow pull-out 1.08→1.00 |
| 5 | `05_chorus_b` | chorus: Hello, sun! Hello, tree! Hello, forest! Hello, me! | 105 | gentle pan L→R |
| 6 | `06_bunny` | bunny: Bunny brings a berry, round and red. / Let's all share it, Little Mole said. | 106 | slow push-in |
| 7 | `07_chorus_c` | chorus: Hello, sun! Hello, tree! Hello, forest! Hello, me! | 107 | gentle pan L→R |
| 8 | `08_goodbye` | goodbye: Bye bye, friends! See you tomorrow! | 108 | slow pull-out, fade to dark |

## Full prompts

### 01_title
```
Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf, peeking happily out of a round burrow in the ground, centered, wide establishing shot, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos
```

### 02_mole_wake
```
close-up of Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf, stretching and yawning sleepily with a gentle smile, half out of a cozy burrow, morning sun rays behind, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos
```

### 03_chorus_a
```
Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf, Froggy, an original baby frog character with soft teal-green skin covered in small butter-yellow spots, a pale cream belly, big round friendly eyes, a wide gentle smile, wearing a little red-and-white mushroom cap as a hat and Bunny, an original baby bunny character with fluffy cream fur, peach-colored inner ears, a tiny pink nose, big sparkly brown eyes, rosy cheeks, a small lavender flower tucked behind one ear standing side by side waving hello at the camera, big smiles, medium-wide shot, a warm smiling sun above the trees, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos
```

### 04_frog
```
Froggy, an original baby frog character with soft teal-green skin covered in small butter-yellow spots, a pale cream belly, big round friendly eyes, a wide gentle smile, wearing a little red-and-white mushroom cap as a hat, mid-hop over a small mossy log, joyful, Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf watching and clapping in the background, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos
```

### 05_chorus_b
```
Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf, Froggy, an original baby frog character with soft teal-green skin covered in small butter-yellow spots, a pale cream belly, big round friendly eyes, a wide gentle smile, wearing a little red-and-white mushroom cap as a hat and Bunny, an original baby bunny character with fluffy cream fur, peach-colored inner ears, a tiny pink nose, big sparkly brown eyes, rosy cheeks, a small lavender flower tucked behind one ear dancing in a little circle holding hands, joyful, low-angle shot, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos
```

### 06_bunny
```
Bunny, an original baby bunny character with fluffy cream fur, peach-colored inner ears, a tiny pink nose, big sparkly brown eyes, rosy cheeks, a small lavender flower tucked behind one ear gently offering one shiny round red berry to Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf, both smiling, sharing, medium shot, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos
```

### 07_chorus_c
```
Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf, Froggy, an original baby frog character with soft teal-green skin covered in small butter-yellow spots, a pale cream belly, big round friendly eyes, a wide gentle smile, wearing a little red-and-white mushroom cap as a hat and Bunny, an original baby bunny character with fluffy cream fur, peach-colored inner ears, a tiny pink nose, big sparkly brown eyes, rosy cheeks, a small lavender flower tucked behind one ear sitting together on a mossy log, waving hello, cheerful, wide shot, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos
```

### 08_goodbye
```
Little Mole, an original baby mole character with warm cocoa-brown velvety fur, a short rounded coral-pink nose, big friendly dark eyes, rosy cheeks, small pink digging paws, wearing a tiny mint-green knitted scarf, Froggy, an original baby frog character with soft teal-green skin covered in small butter-yellow spots, a pale cream belly, big round friendly eyes, a wide gentle smile, wearing a little red-and-white mushroom cap as a hat and Bunny, an original baby bunny character with fluffy cream fur, peach-colored inner ears, a tiny pink nose, big sparkly brown eyes, rosy cheeks, a small lavender flower tucked behind one ear cuddled together on soft moss, waving goodbye sleepily, the mossy forest clearing at gentle twilight, lavender and peach sky, glowing fireflies, a smiling crescent moon, original 3D animated children's storybook illustration, soft clay-like stylized render, rounded cute proportions, warm honey and moss-green palette with peach accents, soft diffuse light, gentle shadows, shallow depth of field, wholesome and calm, original character design, no text, no watermark, no logos
```

## Negative checklist (manual QA)
scary, sharp teeth, angry brows, extra limbs, deformed paws, melted faces, text, watermark, logo, realistic humans, darkness, storms, resemblance to any known studio character
