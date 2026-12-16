# AnimStudio 0.3.0

Status: **Experimental**. Windows x64 and Linux x64; Ubuntu 24.04 / WSL2 is the
Linux validation environment. A physical Linux desktop and other distributions
have not been separately validated. CyInstaller offline setups and autonomous portable ZIPs are available in the
[0.3.0 release](https://github.com/MrMybal/CyTools_AnimStudio/releases/tag/v0.3.0).

- Linux launcher, private Python bootstrap and Linux-native CyToolsCore 0.15.1.
- CyUI interface with English/French, skeleton playback and static mesh inspection.
- Optional Kimodo text generation with the complete authorized Llama 3 / LLM2Vec
  encoder; independent CPU/CUDA text-encoder selection.
- Single-person MediaPipe capture, procedural presets, clip editing, swing retargeting
  and BVH/animated GLB/motion JSON exports.
- Offline bilingual CyDoc 0.2.0 manual and contextual Help/F1.

## Known limitations

Review motion quality, contacts and retargeting on the final character. Native
contact correction is disabled. The retargeter estimates swing rather than solving
every rig's twist and contact constraints. FBX and arbitrary supplied skinned
GLB/GLTF character import are not provided. Video capture is hip-centred,
single-person, with estimated twist and interpolated occlusions; no fingers or face.

Linux neural execution uses CPU text encoding plus CUDA motion generation in the
validated profile. All-CUDA was exercised on Windows; all-CPU semantic generation
and macOS remain unvalidated. Model weights and the optional Kimodo environment are separate downloads. The
application includes private CPython; system Python is unnecessary for release builds.
GitHub updates require compatible release assets; pushing sources alone does not
make an installable update. Consult the [issue tracker](https://github.com/MrMybal/CyTools_AnimStudio/issues)
for reported problems. These limitations are not a claim that no other bugs exist.
