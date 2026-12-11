# CyTools_AnimStudio 0.3.0

The root Windows launcher opens a CyUI interface. Python, model data and build products
are private to this Tool; CyToolsCore is installed from its platform wheel, not copied.
This is a local Windows installation depending on the installed Python 3.11 base,
not a self-contained Python redistributable or an installer for a clean machine.

Start with **Text to animation** and one of the six procedural buttons, or choose a
local video in **Video to animation**. The video engine uses the small Apache-2.0
MediaPipe Pose Lite bundle. Installation provides license links, bounded downloads,
explicit private/shared selection, resumption and verified local references.

Kimodo SOMA RP v1.2 is the commercial neural text adapter. Its motion package,
private CPU/CUDA environment and authorized Llama 3 / LLM2Vec encoder have separate
explicit installers in Installation. Built with Meta Llama 3.
The local Hugging Face account's access is now granted (2026-12-11).
The pinned 16.4 GB encoder installation includes the Llama base and the official
MNTP and supervised adapters. All files are SHA-256 verified. No weight download
occurs during generation. The encoder runs offline inside the Core-owned worker;
port 9550 and a separately launched Gradio service are no longer required.
Never paste a provider token into a job, configuration, command line or chat.

Windows and Ubuntu 24.04 / WSL2 have validated PyTorch 2.6.0+cu124 on RTX 3090.
Linux GUI rendering uses Xvfb/Mesa for validation; physical Linux desktop rendering
has not been tested separately. The Linux launcher and bootstrap are documented in
Linux.md; its verified native Core wheel is included in the application archive.
Select Kimodo and CUDA in Text to animation. When the complete encoder is installed,
the GUI selects Kimodo at startup; its validated local CUDA preference is retained.
The text encoder has its own CPU/CUDA/Auto selector. Auto follows the motion
generator. For limited free VRAM, keep the full encoder on CPU and the generator
on CUDA: no extra quantization is applied. Parameters, resource reservations and
output provenance retain the effective placement. Descriptions should be in English. Walk and jump were generated from different
prompts at the same seed, 3 seconds, 30 fps and 50 steps (91 frames / 77 exported
joints each). A wave was also generated through native MCP, exported and preserved
after temporary-task cleanup. See data/reports/kimodo-semantic-validation.json and
kimodo-mcp-validation.json. These functional examples do not establish production
quality for every prompt, character or retargeted rig. Native contact correction
remains disabled; review contacts and retargeting on the final character.

All result bundles contain `animation.motion.json`, `animation.bvh`,
`animation.glb` and `report.json`. Coordinates are metres, Y up, XYZW local
quaternions. BVH exports use intrinsic ZXY rotation channels. Input BVH files
are interpreted in metres; for centimetre source data use retarget scale 0.01.
The GLB contains an animated skeleton and a weighted bone preview, not a character.
FBX and arbitrary supplied skinned GLB/GLTF character import are not provided.
The portable output contract is `app/schemas/motion.schema.json`; the parser also
checks relational dimensions, hierarchy, finite values and sample budgets.

The skeleton player provides playback, seeking, speed, looping, orbit/free camera,
zoom and panning. The separate mesh viewer is a static inspection of the exported
bone mesh, with the scaffold's scene and lighting controls. Monocular capture is
single-person, hip-centred, with estimated twist and interpolated occlusions; it
does not recover absolute camera movement, hands or face. Review motion before
using it in a game. Loop blending is an interpolation tool, not contact-aware IK.

Options includes English/French, themes, text size, per-component licenses, save/load,
optional generation autosave, installation caches and registered CUDA Toolkits.
New configuration loading never starts a job. The current operation is remembered
while visiting Options. No weights or credentials are embedded in recipes.

Standalone sessions explicitly persist results. AI/MCP tasks are temporary: export
wanted artifacts before `artifacts.export_job` / `tasks.finish_task`. A local absolute
input path is automatically copied privately; no manual input staging is needed.
The UI starts the same native Core HTTP/MCP host, normally at
`http://127.0.0.1:8797/mcp`; Options shows the effective endpoint if the port is occupied.
An external CLI service must use its own data directory if the desktop is open.

From the Tool root:

```powershell
.\runtime\python\Scripts\python.exe .\app\tool.py describe
.\runtime\python\Scripts\python.exe .\app\tool.py invoke text_to_animation --params-file .\app\params.json --export-dir D:/AnimExports
.\runtime\python\Scripts\python.exe -m pytest -q .\app\tests
```

The optional engine installer uses pinned Kimodo code
`e1c219c99b4b94ba48be1fb6a1cbc64ecee4c954` and the bundled Core wheel.
The tested minimal inference environment overrides upstream's general-purpose demo
requirements with Transformers 4.44.2, PEFT 0.12.0 and Hub 0.36.0, compatible with
Kimodo's bundled bidirectional LLM2Vec implementation. Bidirectional attention is
checked explicitly. Full upstream web demos, video renderers and training extras
are not installed. Do not replace these pins with the upstream demo requirements.
The CUDA installer uses the official Torch cu124 wheel; it does not install a system
driver or CUDA Toolkit. The standalone encoder installer uses the existing private
Hugging Face login and exact package requirements through the native optional Hub.
A service-unavailable result remains distinct from an absent shared model; private
installation is explicit. Startup discovery includes all three encoder components.
Python stays private; model paths are persistent references outside task workspaces.
Linux x64 is validated on Ubuntu 24.04 / WSL2. macOS and all-CPU semantic
generation remain unvalidated. CPU text encoding plus CUDA motion generation is
validated on Linux. See data/reports/linux-delivery-validation.json.

Application updates require configuring the real application GitHub repository.
No repository is guessed and no publication is performed. A release must have
`animstudio-release.json` and a matching ZIP asset containing only `app/`:

```json
{"toolId":"cy.tools.animstudio","version":"0.3.0","runtimeAbi":"python311-core0.15","platform":"Windows-x64","archive":"AnimStudio-Windows-x64.zip","size":123,"sha256":"64 lowercase hex characters"}
```

Use the actual ZIP size and SHA-256. Dependencies must match the installed
`requirements.txt`; dependency-changing releases need a separate private runtime.
Updates stage under runtime/updates, acquire Core's runtime ownership lock at
activation, keep the old app and never replace data/. Published checksums are not
an independent author signature. Public release downloads have not been tested;
confinement, activation and rollback are tested with local fixtures.

See CapabilityCoverage.md for implemented, tested and excluded engine features.

Linux updates use animstudio-release-Linux-x64.json (or a legacy metadata file
whose platform is Linux-x64); Windows assets are rejected. Font integration uses
Roboto and Font Awesome Free from imgui-bundle, preserving all CyUI source hashes.
