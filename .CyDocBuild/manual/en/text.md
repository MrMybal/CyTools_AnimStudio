---
id: text
title: Text to animation
section: User guide
description: Generate from a procedural preset or a Kimodo motion description.
parent: overview
order: 3
revision: 1
---

## Generate a clip {#generate}

Open Text to animation. Choose Procedural for the six fixed actions: walk, run,
idle, jump, wave and crouch. These are deterministic presets, not general text
understanding. Choose Kimodo for neural generation after [setup](doc:models#kimodo).

For Kimodo, write a concrete English description such as
`A person walks forward.` Start with 3 seconds, 30 fps, seed 42, 50 denoising steps
and guidance 2. Choose CUDA for the generator when available. Auto follows the
generator for text encoding; choose CPU for the encoder when free VRAM is limited.
In-place animation removes root travel; switch it off when translation is wanted.

Choose Generate animation. Progress and cancellation appear with the job. A
successful result opens in Animation player. The reported device and encoder
placement describe the actual worker. Cancellation keeps reservations until the
worker stops. A rejected resource estimate does not start generation.

## Improve a result {#quality}

Review foot sliding, contacts, turns and limb twist on the final character. Try a
more focused description or another seed, then compare clips. More denoising steps
do not guarantee a better result. Native contact correction is disabled. Neither
the neural generator nor the retargeter guarantees a production-ready clip.

Save current configuration to preserve the operation and its parameters. Loading
it restores the form without launching a job. See [options](doc:settings#recipes)
and [editing](doc:editing#edit) for the next steps.
