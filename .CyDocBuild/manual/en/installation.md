---
id: installation
title: Install and launch
section: User guide
description: Prepare the private Python runtime on Windows or Linux x64.
parent: overview
order: 1
revision: 1
---

## First launch {#first-launch}

Use a writable application folder. Do not mix Windows and Linux Python environments.
The repository includes platform-specific CyToolsCore 0.15.1 wheels; Python
dependencies and optional models are installed separately. No system driver is installed.

On Linux x64, install Python 3.11 or 3.12 with venv support and desktop libraries.
Ubuntu 24.04 is the target; a desktop session and OpenGL 3.3+ are required.
Then run from the application folder:

```sh
./CyTools_AnimStudio.sh
```

The launcher creates runtime/linux/python and installs application dependencies.
Zenity supplies progress when available. Run `./CyTools_AnimStudio.sh --check-installation`
for missing prerequisites, or `--repair` to repair the private environment.

On Ubuntu 24.04, an administrator can install prerequisites with:

```sh
sudo apt install python3.12-venv libcurl4t64 libgl1 libglfw3 libglib2.0-0t64 \
  libxkbcommon0 libxrandr2 libxinerama1 libxcursor1 libxi6 libsm6 libxext6 zenity
```

On Windows x64, install Python 3.11 or 3.12 and prepare the private runtime from a
PowerShell terminal in the application folder:

```powershell
py -3.12 -m venv runtime/python
runtime/python/Scripts/python -m pip install runtime/packages/cytools_core-0.15.1-py3-none-win_amd64.whl
runtime/python/Scripts/python -m pip install -r app/requirements.txt
./CyTools_AnimStudio.exe
```

The executable launches the private interpreter. It does not bootstrap a missing
Windows environment. On Linux, prefer a native filesystem rather than a WSL
Windows-mounted volume for installation and model loading.

## Choose your next step {#next}

The procedural presets work immediately after dependency installation. For neural
generation or capture, continue with [models and licenses](doc:models#components).
Open Options to select French, a theme and text size.

Keep app, data, runtime, LICENCES and Documentation with the launcher. Store wanted
exports outside temporary task workspaces. macOS and Linux architectures other
than x86_64 are not offered by this version.
