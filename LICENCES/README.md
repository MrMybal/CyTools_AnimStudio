# Component licenses

The application and CyToolsCore are MIT. CyUI is MIT with bundled JetBrains Mono
under SIL OFL 1.1. Preserve all original notices when redistributing.

| Component | License / official source |
|---|---|
| CyToolsCore | MIT — https://github.com/MrMybal/CyToolsCore |
| CyUI | MIT — https://github.com/MrMybal/CyUI |
| CyDoc 0.2.0 | MIT — https://github.com/MrMybal/CyDoc ; full text in CyDoc-MIT.txt, generated reader dependency notices in Documentation/DocData |
| CyInstaller 0.1.1 | MIT — https://github.com/MrMybal/CyInstaller ; CyInstaller-MIT.txt and CyInstaller-components/ preserve engine dependency notices |
| Bundled CPython 3.11.18 | PSF and component licenses in the private Python distribution — https://github.com/astral-sh/python-build-standalone/releases/tag/20261215 |
| MediaPipe and Pose Lite | Apache-2.0 — https://github.com/google-ai-edge/mediapipe and https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker |
| Kimodo code, optional | Apache-2.0 — https://github.com/nv-tlabs/kimodo |
| Kimodo SOMA RP v1.2 weights | NVIDIA Open Model License — https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1.2/blob/0e3c89024d896064b6851201373f7834784a386b/LICENSE |
| Llama 3 base (Built with Meta Llama 3) | Meta Llama 3 Community License + AUP — https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct ; texts included in this directory |
| McGill LLM2Vec adapters and code | MIT declarations; the Llama base retains its Meta terms — https://huggingface.co/McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp and https://github.com/McGill-NLP/llm2vec |

UniMate was investigated, not integrated: its code is MIT, but published weights
are CC BY-NC 4.0, contrary to the requested commercial-use preference.
https://huggingface.co/Linzhan/UniMate/blob/174fc755ec248d0c98f27759b7a95648e7f05905/LICENSE

Options displays exact installed package metadata for NumPy, SciPy, Pillow,
OpenCV, imgui-bundle, ModernGL, trimesh, Torch and their dependencies. Upstream
license files and dist-info notices remain in the private environments. Model
licenses are distinct from source-code licenses. Do not redistribute private
environments, gated weights or caches as part of a source-only application release.

Linux uses the original Roboto (Apache-2.0) and Font Awesome Free font assets
(SIL OFL 1.1) from imgui-bundle 1.92.900. Their full notices are included here.
No Microsoft system font is redistributed. CyUI source files remain unchanged;
app/linux_ui.py provides the Linux integration.
