---
id: video
title: Video to animation
section: User guide
description: Capture a single person's pose with MediaPipe Pose Lite.
parent: overview
order: 4
revision: 1
---

## Capture a performance {#capture}

Install Pose Lite in Installation, then open Video to animation. Browse to a local
video. Absolute paths are accepted and imported privately for the job. You do not
need to stage a second copy manually.

Set the start/end range, output fps, smoothing and minimum confidence. End = 0
uses the full available range. Review the source and processed pixel dimensions
shown by the probe. The exported report retains decoded/detected frame counts and
the actual processed resolution. Choose Generate animation and inspect the result
in the player.

## Choose suitable footage {#footage}

Use one visible person, a fixed camera, good light and a clear view of the whole
body. Occlusions and fast motion can reduce accuracy. Missing poses are interpolated;
this can smooth over a real action. Root motion is hip-centred, so the camera's
absolute travel is not reconstructed. Hands, fingers and face are not tracked.
Bone twist is estimated. This path is not a full multi-camera motion-capture system.

If the result is unstable, shorten the segment, check detection counts, adjust
smoothing/confidence and try clearer footage. Raising output fps does not create
additional observed poses. Review [editing and export](doc:editing#export).
