# CyTools_AnimStudio 0.3.0

CyToolsCore-based skeletal animation desktop application with CyUI (Dear ImGui).
Windows: open `CyTools_AnimStudio.exe`. Linux: extract the Linux x64 package and
run `./CyTools_AnimStudio.sh`; see [Linux setup](Docs/Linux.md).

Implemented: six procedural text presets, real single-person MediaPipe video pose
capture, skeleton playback, clip editing, swing retargeting, BVH/animated GLB/JSON
exports, Options, generation configurations and native MCP/CLI.

Commercial Kimodo neural text generation is activated locally with the authorized
Llama 3 / LLM2Vec base and two adapters. Built with Meta Llama 3.
Real 50-step generations passed on RTX 3090 on Windows and Ubuntu 24.04 / WSL2.
Linux also validates the full Llama encoder on CPU with the motion generator on CUDA.
Select Text encoder device = CPU to reduce VRAM use without quantizing the model.
The encoder loads offline in the generation worker; no manual service is needed.

Read [the product guide](Docs/AnimStudio.md) and
[capability coverage](Docs/CapabilityCoverage.md) for precise limits and validation.
Tests: `runtime/python/Scripts/python -m pytest -q app/tests` from the Tool root.

Linux private environments live in runtime/linux; no Windows Python environment or DLL
is reused. The Linux native Core wheel is bundled; installed environments, weights and
credentials are excluded from the release. Both OS suites pass 44 product tests.
