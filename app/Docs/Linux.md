# AnimStudio on Linux x86_64

Release 0.3.0 also provides a CyInstaller offline .run and autonomous portable ZIP.
These include private CPython 3.11.18; no system Python is required. The source
archive/bootstrap instructions below apply to development checkouts. Release
updates use the copy-local `_cyinstall` engine. Its online mode needs anonymously
readable release assets; the current private repository supports authorized
offline downloads. See the [release](https://github.com/MrMybal/CyTools_AnimStudio/releases/tag/v0.3.0).

This delivery targets Ubuntu 24.04 x86_64 with Python 3.11 or 3.12. It includes a
Linux-native CyToolsCore 0.15.1 wheel with CyMCPSDK 0.8.0 and the MIT Model Hub
client. It does not use a Windows DLL or a Python MCP server.

The archive contains application sources, CyUI, notices, the Linux launcher and
the verified native wheel. It excludes installed Python environments, model
weights, Hugging Face credentials, caches and user data. The private virtual
environment depends on the selected system Python; this is not an AppImage or a
self-contained Python redistributable.

## First launch

Extract `CyTools_AnimStudio-0.3.0-Linux-x64.tar.gz` into a writable folder. Run
`./CyTools_AnimStudio.sh`. Missing application Python dependencies are installed
privately in `runtime/linux/python`, with a progress dialog when Zenity is present.
The actual application uses the same Dear ImGui / CyUI interface as Windows.
No model or driver is installed by the first-launch bootstrap.

On Ubuntu 24.04, system prerequisites can be installed by the machine administrator:

```sh
sudo apt install python3.12-venv libcurl4t64 libgl1 libglfw3 libglib2.0-0t64 \
  libxkbcommon0 libxrandr2 libxinerama1 libxcursor1 libxi6 libsm6 libxext6 zenity
```

The application never runs apt or changes system drivers. A desktop session and
OpenGL 3.3+ are required. For unattended validation, Xvfb with Mesa can render the
GUI; it does not establish hardware OpenGL performance.

Optional commands:

```sh
./CyTools_AnimStudio.sh --check-installation
./CyTools_AnimStudio.sh --install
./CyTools_AnimStudio.sh --repair
./CyTools_AnimStudio.sh --cli describe
./CyTools_AnimStudio.sh --cli invoke text_to_animation --params-file app/params.json --export-dir /absolute/path/exports
./CyTools_AnimStudio.sh --cli serve --port 8797
```

Logs are in `data/logs/linux-setup.log` and the selectable Application log tab.
The launcher resolves its own directory and can be called from another working
directory. Linux environments are under `runtime/linux/`; the Windows environments
are never reused or modified. Keep separate extracted application directories when
using both operating systems, so preferences and model references remain private.

## Kimodo and authorized models

In Installation, choose the Kimodo CPU or CUDA environment. CUDA uses the official
PyTorch 2.6.0 cu124 wheel and its private libraries. An existing compatible NVIDIA
driver is required; no system driver or CUDA Toolkit is installed or replaced.
For less than 20 GiB of free VRAM, select CUDA for the generator and CPU for
Text encoder device. This keeps the original bfloat16 encoder weights in RAM
without additional quantization; reserve up to 48 GiB host RAM and 4 GiB VRAM.
Auto follows the generator device; all-CUDA reserves 20 GiB VRAM. Both placements
are recorded in outputs and reusable generation configurations.
The engine installer selects and verifies the Linux Core wheel automatically.

Install or reference the complete Kimodo SOMA RP v1.2 motion package. The Llama 3 /
LLM2Vec installer is separate and requires personally accepted Meta/McGill terms
and authorized Hugging Face login on this Linux account. Credentials are read from
the existing Hugging Face credential store or environment, never a generation
recipe or job parameter. Official access: https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct

All three encoder components use pinned revisions and SHA-256 verification. Once
installed, generation is offline. Existing verified persistent model directories
can be referenced in place; do not copy them into task workspaces. The optional
native Model Hub detector runs at startup. Hub unavailability remains distinct
from an absent model; no automatic duplicate download or deletion is performed.

Built with Meta Llama 3. Models retain their original licenses. Raw generated
animations need review on the final character; native contact correction remains
disabled. The geometric retargeter does not solve all twist and contact constraints.

## Updates and build

GitHub updates select `animstudio-release-Linux-x64.json`, with the legacy
`animstudio-release.json` accepted only when its platform also matches Linux.
The app ZIP contains `app/` only, with identical dependency requirements, identity,
ABI, size/hash checks, activation at restart and rollback. Windows update assets
are rejected on Linux. No public application repository is configured automatically.

To rebuild the native wheel, use the CyToolsCore 0.15.1 sources, CMake 3.24+, a C++20
compiler and libcurl development files. Build `Native/` using
`scripts/build_native.py` and the CyMCPSDK revision in `Native/dependency.json`,
then run `python -m build --no-isolation`. Update `runtime/packages/core-wheels.json`
with the exact Linux wheel filename, byte size and SHA-256 before packaging.
`app/scripts/package_linux.py` builds the application archive and checksum without
embedding environments, models or credentials.

Platform validation and its precise limits are recorded in the Linux delivery
report. WSL2 tests are distinguished from tests on a physical Linux desktop.

Use a native Linux filesystem for the extracted application when possible. WSL
access to a Windows-mounted volume can make installation and first model loading
substantially slower. No existing model directory is moved automatically.
