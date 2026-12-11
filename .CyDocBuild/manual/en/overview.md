---
id: overview
title: AnimStudio
section: User guide
description: Create, review and export skeletal animation for a game workflow.
order: 0
revision: 1
---

## Your animation workspace {#workspace}

CyTools_AnimStudio creates skeletal clips from an English motion description or a
single-person video. Review the skeleton, edit timing and export BVH, animated GLB
or the portable motion JSON. The interface uses CyUI and Dear ImGui.

Start with [installation](doc:installation#first-launch), then choose
[text to animation](doc:text#generate) or [video to animation](doc:video#capture).
The six procedural presets are available without model weights; Kimodo provides
neural text generation after its engine and authorized models are installed.

```image
{"id":"player","src":"assets/player-en.png","alt":"AnimStudio displaying a skeletal walk in its animation player.","controls":"minimal"}
```

## A practical workflow {#workflow}

1. Choose a generator and a short input.
2. Set duration, seed and compute devices, then generate.
3. Inspect the clip in Animation player, especially feet and turns.
4. Trim, change speed or mirror in Edit animation. Retarget with an explicit mapping.
5. Export the result and inspect it on the final character in your game engine.

Outputs describe metres, Y up, and local XYZW quaternions. The GLB contains a bone
preview with animation; it is not an imported character mesh. FBX and arbitrary
skinned character import are not provided. Contacts and bone twist need review.

## Find help {#help}

Press F1 or choose Help (F1) for the current page. Options changes language, theme
and text size. This manual opens locally; keep its whole Documentation folder.
Use the reader search or Ctrl+K to find a task. Image enlargement stays inside the
reader; Escape closes it. See [troubleshooting](doc:troubleshooting#startup).
