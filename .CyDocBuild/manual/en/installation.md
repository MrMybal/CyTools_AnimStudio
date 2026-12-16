---
id: installation
title: Install and launch
section: User guide
description: Prepare the private Python runtime on Windows or Linux x64.
parent: overview
order: 1
revision: 2
---

## First launch {#first-launch}

Download the Windows x64 setup or Linux x64 .run from the
[0.3.0 release](https://github.com/MrMybal/CyTools_AnimStudio/releases/tag/v0.3.0).
Run it and choose a writable per-user application folder. The offline setup
contains the application and its private CPython 3.11.18; no system Python is needed.
Launch CyTools_AnimStudio after installation.

For a portable copy, download the matching portable ZIP, extract the complete
archive into a writable folder and run CyTools_AnimStudio.exe on Windows or
./CyTools_AnimStudio.sh on Linux. Keep every extracted directory together.
The bundled CyInstallerUpdate opens this copy's maintenance/update interface.
Settings, models and results remain under data; the optional Kimodo environment
is preserved separately from the managed application runtime.

Linux targets Ubuntu 24.04 x64 with a desktop session and OpenGL 3.3+.
If your extraction tool drops executable permissions, run
`chmod +x CyTools_AnimStudio.sh` before launching. Desktop system libraries must
be present. An administrator can install the Ubuntu prerequisites:

```sh
sudo apt install libcurl4t64 libgl1 libglfw3 libglib2.0-0t64 \
  libxkbcommon0 libxrandr2 libxinerama1 libxcursor1 libxi6 libsm6 libxext6 zenity
```

AnimStudio does not install system drivers. Use a native Linux filesystem when
possible; WSL Windows-mounted volumes can slow installation and model loading.
macOS and Linux architectures other than x86_64 are not offered.

## Choose your next step {#next}

Procedural presets are available immediately. Continue with
[models and licenses](doc:models#components) for video capture or Kimodo.
Optional inference dependencies and model weights are separate installations;
the setup never embeds gated Llama weights. Options selects language, theme and text size.

Keep app, data, runtime, _cyinstall, LICENCES and Documentation beside the launcher.
To move a portable copy, close it first and move its complete folder. The optional
engine's venv launchers are refreshed for the current bundled Python without
moving weights or replacing installed Torch/CUDA libraries.
