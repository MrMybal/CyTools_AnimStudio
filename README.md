<table width="100%">
  <tr>
    <td width="300" align="left" valign="top">
      <a href="Documentation/Documentation.html#/en/overview">Manual (open locally)</a><br>
      <a href="https://github.com/MrMybal/CyTools_AnimStudio">Repository</a><br><br>
      <sub>README</sub><br>
      <a href="README.md">English</a> Â· <a href="README.fr.md">FranÃ§ais</a>
    </td>
    <td width="400" align="center" valign="middle"><strong>AnimStudio</strong></td>
    <td width="300" align="right" valign="top">
      <p><sub>Application license</sub><br><a href="LICENSE"><strong>MIT</strong></a></p>
      <p><sub>Version</sub><br><a href="VERSION.md"><strong>0.3.0</strong></a><br><strong>EXPERIMENTAL</strong></p>
      <p><a href="https://github.com/MrMybal/CyTools_AnimStudio/releases/tag/v0.3.0"><strong>Download 0.3.0</strong></a><br><sub>Windows x64 Â· Linux x64</sub></p>
    </td>
  </tr>
</table>

<h1 align="center">CyTools_AnimStudio</h1>

Create skeletal animations from text or single-person video, review the motion,
adjust clips and export to a game animation workflow. AnimStudio uses CyToolsCore
and a CyUI / Dear ImGui interface. Built with Meta Llama 3.

> **EXPERIMENTAL Â· 0.3.0**
>
> Motion quality and final-character retargeting need review. Read the
> [version notes and known limitations](VERSION.md). Sources are available;
> The optional Kimodo environment and model weights are installed separately.

[![A generated walk in the AnimStudio skeleton player](assets/screenshots/player-en.png)](assets/screenshots/player-en.png)

## The application

Use Kimodo for neural generation from an English motion description after installing
its engine, motion weights and authorized Llama / LLM2Vec encoder. The encoder can
run on CPU while the motion generator uses CUDA. Six procedural presets work
without model weights; these fixed actions do not provide general text understanding.

Video to animation uses MediaPipe Pose Lite for a single visible person. Review
playback, trim, change speed, mirror or blend a loop, then retarget with a joint
mapping. Export BVH, animated GLB and versioned motion JSON. The GLB displays an
animated bone preview; FBX and arbitrary supplied skinned character import are absent.
Native contact correction is disabled.

Options provides English/French, theme, text size, component licenses and reusable
generation configurations. Native MCP/CLI exposes the same business operations.
Press F1 for the offline bilingual manual; Node.js is unnecessary for reading it.

---

## Installation

Download the matching CyInstaller offline setup or autonomous portable archive:

| Platform | Install | Portable |
|---|---|---|
| Windows x64 | [Setup .exe](https://github.com/MrMybal/CyTools_AnimStudio/releases/download/v0.3.0/CyTools_AnimStudio-0.3.0-win-x64-setup.exe) | [Portable .zip](https://github.com/MrMybal/CyTools_AnimStudio/releases/download/v0.3.0/CyTools_AnimStudio-0.3.0-win-x64-portable.zip) |
| Linux x64 | [Setup .run](https://github.com/MrMybal/CyTools_AnimStudio/releases/download/v0.3.0/CyTools_AnimStudio-0.3.0-linux-x64-setup.run) | [Portable .zip](https://github.com/MrMybal/CyTools_AnimStudio/releases/download/v0.3.0/CyTools_AnimStudio-0.3.0-linux-x64-portable.zip) |

Run the setup and choose a writable per-user folder, or extract the entire portable
ZIP and launch `CyTools_AnimStudio.exe` / `./CyTools_AnimStudio.sh`. Linux may require
`chmod +x CyTools_AnimStudio.sh` when the extraction utility drops executable bits.
Both formats include private CPython 3.11.18 and application dependencies; no system
Python is needed. Linux targets Ubuntu 24.04 x64 with a desktop session, OpenGL 3.3+
and the libraries listed in [Linux setup](app/Docs/Linux.md).

Open Installation for Pose Lite or the optional Kimodo environment and models.
Kimodo requires the complete SOMA RP v1.2 motion package plus **all three** text
components: Meta-Llama-3-8B-Instruct, LLM2Vec MNTP and LLM2Vec supervised adapters.
Accept the original terms and obtain access to the exact Meta repository first.
Credentials use the standard local Hugging Face login, outside generation recipes.
All-CUDA reserves 20 GiB VRAM; CPU encoder + CUDA generator reserves 4 GiB VRAM and
up to 48 GiB RAM. See the [model guide](Documentation/Documentation.html#/en/models).

Download the whole repository and open `Documentation/Documentation.html` locally;
GitHub's source preview does not run the HTML reader.

## Source, build and required libraries

Source checkouts need Python 3.11/3.12. Install the matching Core wheel first,
then `app/requirements.txt` in a private environment. Release builds include it.

```sh
git clone https://github.com/MrMybal/CyTools_AnimStudio.git
cd CyTools_AnimStudio
```

The verified native CyToolsCore 0.15.1 wheels are in runtime/packages. Core
communication uses CyMCPSDK 0.8.0; Python transports are thin native bindings.
Pinned UI/video dependencies are in [app/requirements.txt](app/requirements.txt).
The optional engine installer pins PyTorch 2.6.0 and Kimodo source; Transformers
4.44.2, PEFT 0.12.0 and Hugging Face Hub 0.36.0 are intentional inference pins.

<details>
<summary>Build launchers, packages and documentation</summary>

Windows launcher: use Visual Studio 2022 C++ tools and `app/scripts/build_windows.cmd`.
Release payloads: run `app/scripts/package_release.py` on each target OS, then
`cyinstall release --manifest .cyinstaller/cyinstaller.json --changelog CHANGELOG.md`
with that platform payload, version, output directory and `--no-websetup`.
See [.cyinstaller/BUILD.md](.cyinstaller/BUILD.md) for the local process.
Linux archive: `python app/scripts/package_linux.py` with the verified Linux wheel.
To rebuild Core, use its 0.15.1 sources, build Native/ first, then
`python -m build --no-isolation`; see [Linux setup](app/Docs/Linux.md).

Documentation generation uses Node.js 22+ and the vendored official **CyDoc 0.2.0**:
`cd .CyDocBuild`, `npm ci`, `npm run build`, `npm run check`.
See [.CyDocBuild/BUILD.md](.CyDocBuild/BUILD.md). Installed environments remain private.

</details>

---

## License

AnimStudio is [MIT](LICENSE). Model licenses are separate; retain their conditions
when using the optional neural pipeline. Complete notices are in [LICENCES](LICENCES/README.md).

| Library Â· source | License Â· text | Use / scope |
|---|---|---|
| [CyToolsCore](https://github.com/MrMybal/CyToolsCore), [CyMCPSDK](https://github.com/MrMybal/CyMCPSDK), [CyModelHub client](https://github.com/MrMybal/CyModelHub) | [MIT notices](LICENCES/README.md) | Runtime, native communication, optional shared-model client; external Hub service is separate |
| [CyUI](https://github.com/MrMybal/CyUI) | [MIT](LICENCES/CyUI-MIT.txt) | Vendored UI source; JetBrains Mono retains OFL |
| [imgui-bundle](https://github.com/pthom/imgui_bundle) | MIT/BSD and component notices in installed metadata | Dear ImGui desktop bindings; Roboto Apache-2.0 and Font Awesome font OFL |
| NumPy, SciPy, Pillow, ModernGL, trimesh | BSD/MIT/HPND component terms in installed metadata | Motion processing, image handling and viewport; see [component index](app/licenses.json) |
| [MediaPipe](https://github.com/google-ai-edge/mediapipe), OpenCV, Pose Lite | Apache-2.0 and included component notices | Optional video-pose path; dependencies installed separately |
| [Kimodo](https://github.com/nv-tlabs/kimodo) | Apache-2.0 code; [NVIDIA Open Model License](LICENCES/Kimodo-SOMA-NVIDIA-Open-Model-License.txt) weights | Optional neural motion engine and SOMA RP v1.2 weights |
| [Meta Llama 3](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct) | [Community License](LICENCES/Meta-Llama-3.txt) and [AUP](LICENCES/Meta-Llama-3-Use-Policy.md) | Gated optional text base; Built with Meta Llama 3 |
| [LLM2Vec](https://github.com/McGill-NLP/llm2vec), PyTorch, Transformers, PEFT, Hugging Face Hub | MIT/BSD/Apache-2.0; [model notices](LICENCES/README.md) and installed metadata | Optional encoder, adapters and inference dependencies; Meta base terms remain applicable |
| [CyDoc 0.2.0](https://github.com/MrMybal/CyDoc) | [MIT](LICENCES/CyDoc-MIT.txt) and generated DocData notices | Offline reader; Node.js toolchain used only for generation |

| [CyInstaller](https://github.com/MrMybal/CyInstaller) | [MIT and component notices](LICENCES/CyInstaller-MIT.txt) | Offline setup, portable receipt and local maintenance/update engine |
| [CPython / python-build-standalone](https://github.com/astral-sh/python-build-standalone) | PSF and bundled dependency notices inside runtime | Private relocatable Python 3.11.18, build 20261215 |

## References

- [Manual](Documentation/Documentation.html#/en/overview) â€” open locally with the whole Documentation folder.
- [Sources](https://github.com/MrMybal/CyTools_AnimStudio) Â· [Issues](https://github.com/MrMybal/CyTools_AnimStudio/issues).
- [CyToolsCore](https://github.com/MrMybal/CyToolsCore) Â· [Kimodo](https://github.com/nv-tlabs/kimodo).

<details>
<summary><strong>AI Usage</strong></summary>

- [Agent guide](Documentation/DocAI.md) â€” operation discovery, file lifetime and project entry points.
- [Development instructions](app/AGENTS.md) â€” Tool runtime and interface rules.

</details>
