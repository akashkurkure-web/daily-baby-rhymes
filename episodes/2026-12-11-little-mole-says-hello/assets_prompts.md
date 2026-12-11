# assets_prompts.md: Little Mole Says Hello! (episode 2026-12-11)

Generator (free, no key): Pollinations `flux` model at 1280x720 via GitHub Actions. Optional: Cloudflare Workers AI `flux-1-schnell` (1024x1024) when keys are set. Fixed seed per shot.

**Watermark:** anonymous Pollinations images carry a small 'pollinations.ai' mark bottom-right. Fine for review; before publishing, add a free `POLLINATIONS_TOKEN` (removes it legitimately) or switch generator. Do not crop it out.
Alternatives: ComfyUI (Flux dev + IP-Adapter from `assets/ref_images/`) or fal.ai when budget allows. Same prompts, same seeds.

**Character consistency risk:** flux-1-schnell on Workers AI takes no reference image, so characters are held only by the locked text descriptions + seeds below. Review all 8 keyframes before assembly and regenerate any off-model shot with a new seed.

## Locked style suffix (appended to every prompt)
> 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark

## Locked characters
- **Little Mole:** Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks
- **Froggy:** Froggy, a small round baby frog with glossy lime-green skin, a pale yellow-green belly, big friendly bulging eyes on top of its head, a wide happy smile, rosy cheeks
- **Bunny:** Bunny, a fluffy small baby bunny with snow-white fur, long upright ears with pink insides, a tiny pink nose, big dark sparkly eyes, rosy cheeks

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

### 01_title (seed 101)
```
Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks, peeking happily out of a round burrow in the ground, centered, wide establishing shot, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark
```

### 02_mole_wake (seed 102)
```
close-up of Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks, stretching and yawning sleepily with a gentle smile, half out of a cozy burrow, morning sun rays behind, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark
```

### 03_chorus_a (seed 103)
```
Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks, Froggy, a small round baby frog with glossy lime-green skin, a pale yellow-green belly, big friendly bulging eyes on top of its head, a wide happy smile, rosy cheeks and Bunny, a fluffy small baby bunny with snow-white fur, long upright ears with pink insides, a tiny pink nose, big dark sparkly eyes, rosy cheeks standing side by side waving hello at the camera, big smiles, medium-wide shot, a warm smiling sun above the trees, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark
```

### 04_frog (seed 104)
```
Froggy, a small round baby frog with glossy lime-green skin, a pale yellow-green belly, big friendly bulging eyes on top of its head, a wide happy smile, rosy cheeks, mid-hop over a small mossy log, joyful, Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks watching and clapping in the background, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark
```

### 05_chorus_b (seed 105)
```
Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks, Froggy, a small round baby frog with glossy lime-green skin, a pale yellow-green belly, big friendly bulging eyes on top of its head, a wide happy smile, rosy cheeks and Bunny, a fluffy small baby bunny with snow-white fur, long upright ears with pink insides, a tiny pink nose, big dark sparkly eyes, rosy cheeks dancing in a little circle holding hands, joyful, low-angle shot, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark
```

### 06_bunny (seed 106)
```
Bunny, a fluffy small baby bunny with snow-white fur, long upright ears with pink insides, a tiny pink nose, big dark sparkly eyes, rosy cheeks gently offering one shiny round red berry to Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks, both smiling, sharing, medium shot, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark
```

### 07_chorus_c (seed 107)
```
Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks, Froggy, a small round baby frog with glossy lime-green skin, a pale yellow-green belly, big friendly bulging eyes on top of its head, a wide happy smile, rosy cheeks and Bunny, a fluffy small baby bunny with snow-white fur, long upright ears with pink insides, a tiny pink nose, big dark sparkly eyes, rosy cheeks sitting together on a mossy log, waving hello, cheerful, wide shot, sun-dappled mossy forest clearing at golden hour, tiny daisies and red-capped mushrooms, soft bokeh trees, warm glowing light, 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark
```

### 08_goodbye (seed 108)
```
Little Mole, a cute baby mole (not a hamster) with a long pointed pink snout, soft velvety dark chocolate-brown fur, big pink spade-shaped digging paws, a cream round belly, big shiny friendly black eyes, rosy cheeks, Froggy, a small round baby frog with glossy lime-green skin, a pale yellow-green belly, big friendly bulging eyes on top of its head, a wide happy smile, rosy cheeks and Bunny, a fluffy small baby bunny with snow-white fur, long upright ears with pink insides, a tiny pink nose, big dark sparkly eyes, rosy cheeks waving goodbye sleepily, cuddled together on soft moss, the same mossy forest clearing at gentle twilight, lavender and peach sky, soft glowing fireflies, a smiling crescent moon, cozy and calm, 3D animated children's storybook film still, Pixar-style render, soft subsurface scattering, velvety fur detail, rounded cute proportions, pastel warm color palette, soft diffuse shadows, shallow depth of field, cinematic 16:9 composition, wholesome and calm, no text, no watermark
```

## Negative checklist (manual QA, schnell has no negative prompt)
scary, sharp teeth, angry brows, extra limbs, deformed paws, melted faces, text, watermark, logo, realistic humans, darkness, storms
