---
id: editing
title: Review, edit and export
section: User guide
description: Inspect playback, adjust a clip and retarget it to a target skeleton.
parent: overview
order: 5
revision: 1
---

## Review playback {#playback}

Animation player opens completed generation results automatically. Open animation
also accepts an existing motion JSON. Use play/pause, seeking, speed and looping.
Drag to orbit, wheel to zoom and middle-drag to pan. Free camera uses WASD/arrows;
F frames the skeleton. The 3D mesh page inspects the exported bone mesh and offers
scene and lighting controls; it is a separate static mesh inspection.

## Edit and retarget {#edit}

Edit animation accepts motion JSON or BVH. Choose start/end, speed, output fps,
mirror, smoothing and loop blend. Loop blending interpolates the ends; it does not
solve foot contacts. End = 0 retains the remainder of the source.

Retarget animation accepts a source clip, a target skeleton JSON, a joint mapping
and scale. Map target and source joints explicitly; this is geometric swing
retargeting, not a universal character solver. The target JSON describes
`names`, `parents` and `offsets`, as in the skeleton of a motion JSON. The root
parent is -1; parents precede their children. The mapping is target-name to
source-name. BVH input units are interpreted
as metres: use scale 0.01 for a source authored in centimetres.

Inspect twist, missing mappings, scale and contacts on the final character.
Arbitrary FBX and skinned GLB/GLTF character import are not supported.

## Export the result {#export}

Choose Export result bundle after completion. The bundle contains
animation.motion.json, animation.bvh, animation.glb and report.json.
The portable JSON records the hierarchy, samples, fps and local XYZW quaternions.
BVH uses intrinsic ZXY rotation channels. The GLB includes animation and a weighted
bone preview, not a finished game character. Review axes and units in the destination tool.

Standalone sessions keep their jobs. AI tasks are temporary: export wanted artifacts
before finishing a task. See [automation](doc:automation#lifecycle).
