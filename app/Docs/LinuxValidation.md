# Linux delivery validation — AnimStudio 0.3.0

Executed on 2026-12-11, Ubuntu 24.04 x86_64 under WSL2, Python 3.12.3, NVIDIA
GeForce RTX 3090. GUI tests use Xvfb/Mesa software OpenGL; inference uses CUDA.
This is not a certification of every Linux distribution or physical desktop driver.

| Check | Executed result |
|---|---|
| Native SDK | CyToolsCore 0.15.1 compiled with GCC 13.3 and libcurl 8.5; CyMCPSDK 0.8.0, revision `721df76c33e49d7d7b05bb55dc388e2b2207184b` |
| SDK packaging | `python -m build --no-isolation`; Linux ELF library/helper, schemas, templates and notices in the wheel |
| Core tests on Linux | 180 passed, 17 skipped; optional/unavailable components remain skipped |
| Product tests | 44 passed on Linux; 44 passed on Windows |
| Installation | Native wheel checksum verified; private Linux Python environment installed from the package; Windows environments preserved |
| GUI | CyUI EN/FR, Roboto/Font Awesome fallbacks, Options and configuration restore without starting a job |
| 3D viewport | Real exported GLB loaded: 160 triangles, at least eight viewport frames; launched from another working directory |
| Video | Real MediaPipe Pose Lite inference, 30/30 fixture frames detected; 59 exported motion frames |
| MCP | Native stdio gateway: procedural and video operations, export, task cleanup and retained exported results |
| Kimodo GUI | Real text-conditioned walk, 50 steps, 3 seconds, 91 frames, 77 exported joints; automatic playback |
| Kimodo MCP | Real text-conditioned wave, 50 steps, 91 frames; export survived task cleanup |
| Compute applied | PyTorch 2.6.0+cu124; motion generator on CUDA, full bfloat16 Llama/LLM2Vec encoder on CPU, eight CPU threads |
| Model storage | Existing authorized persistent model paths reused by reference; no model moved, duplicated or removed |
| Updates | Linux asset selection and Windows asset rejection tested; archive confinement, activation/rollback and data preservation covered by product tests |

The tested Linux neural profile keeps Llama in RAM because other work occupied
GPU memory. Full all-CUDA semantic inference was previously validated on Windows;
it is implemented but not claimed tested on Linux here. All-CPU generation, macOS,
other Linux distributions and physical Linux desktop rendering remain unvalidated.

The source application archive includes the Linux-native Core wheel and full
notices, and excludes installed environments, caches, credentials and model weights.
Python 3.11/3.12 and desktop libraries are prerequisites; this is not an AppImage
or a bundled Python redistributable. No system package or driver was changed.

Native contact correction remains disabled. Review contacts, bone twist and final
character retargeting. The video fixture establishes pipeline execution and does
not benchmark motion-capture quality on a real filmed performance.

The detailed machine-local evidence is in `data/reports/linux-delivery-validation.json`;
private runtime paths and model references are not included in the release archive.
