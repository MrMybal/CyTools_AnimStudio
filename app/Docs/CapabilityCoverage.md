# AnimStudio 0.3.0 capability coverage

This matrix describes the delivered adapter, not every capability of its upstream engines.
Windows and Linux x64 CPU are validated for procedural/video work. CUDA Kimodo is validated on RTX 3090; Linux testing uses Ubuntu 24.04 / WSL2, including CPU text encoding with CUDA motion generation. macOS and all-CPU Kimodo are unvalidated.

| Engine capability | Common operation / parameters | Standalone | Evidence / limit |
|---|---|---|---|
| Authored procedural motions | `text_to_animation`, procedural: prompt, duration, FPS, seed, amplitude, in-place | Text page, six named shortcuts | Six presets tested. Keyword selection, **not neural text generation**. Unknown/ambiguous actions fail. |
| MediaPipe video tracking | `video_to_animation`: range, FPS, smoothing, confidence | Video page | Real Pose Lite inference on 30 transformed frames of Google's person image; 30 detections. This is a pipeline fixture, not a captured live performance quality benchmark. |
| Source dimensions / FPS | `inspect_video` | Automatic background source inspection | Source pixels and planned bounded processing size; output includes actual decoded dimensions. No video is encoded. |
| Kimodo single-prompt generation | `text_to_animation`, kimodo: prompt, duration, seed, generator device, text_encoder_device, steps, guidance, in-place, resampling | Text page | Authorized local Llama / LLM2Vec encoder installed and loaded offline. Real CUDA walk, jump and MCP wave: 50 steps, 3 s, 91 frames, 77 joints each. See kimodo-semantic-validation.json and kimodo-mcp-validation.json. Quality on arbitrary prompts/character rigs is not established. |
| Kimodo complete checkpoint | Pinned SOMA RP v1.2 catalogue, strict hashes and native Hub resolution | Installation | Motion checkpoint about 1.06 GiB. Separate text encoder about 16 GiB; never fetched as a generation fallback. No SMPL-X research checkpoint. |
| Kimodo multiprompt / transitions | Not exposed in 0.3.0 | Unavailable | Requires timeline segment authoring and native end-to-end validation; no claim of full Kimodo coverage. |
| Kimodo full-body/end-effector/path constraints | Not exposed in 0.3.0 | Unavailable | Native tensor/constraint objects require a typed serializable business contract and validation. Not accepted as arbitrary Python or kwargs. |
| Kimodo postprocessing | Fixed false | Unavailable | Native MotionCorrection extension is excluded from the minimal inference installation. |
| Kimodo robot models / alternate SOMA versions | Not exposed | Unavailable | Exact SOMA RP v1.2 only. No compatibility inferred from joint count or file extension. |
| LoRA, model derivatives, training | Not supported | Explicit limitation in Installation | No arbitrary weights, custom code, training data or generic LoRA controls. |
| Retarget | `retarget_animation`: target skeleton, target→source mapping, scale | Retarget page | Geometric swing solver; target bone lengths preserved. BVH/JSON target only. Twist, contact IK and arbitrary rest-axis retargeting are not production solved. |
| Clip editing | `edit_animation`: crop, FPS, speed, mirror, loop blend, in-place | Edit page | Crop/resample/mirror/loop closure exercised with external Unicode paths. |
| Motion inspection | `inspect_animation` | Advanced page | Validated JSON/BVH parser, version, coordinates and budgets. |
| BVH / GLB / JSON export | Every generation/edit/retarget output | Results, Export result bundle | BVH DFS/channel round trip and FK; animated GLB skin/animation accessors; composable output files. GLB includes a bone preview mesh, not a supplied character mesh. |
| FBX, supplied skinned GLB import | Not supported | Not offered | No Blender/FBX converter or arbitrary character skin retargeting shipped. |
| Skeleton playback | XYZW FK, FPS, play/pause, seek, loop, speed, orbit/free camera, zoom/pan, grid | Animation player | Real CyUI renders in EN/FR; opens this UI's completed results. |
| Static exported mesh inspection | Scaffold interactive mesh viewer | 3D mesh | Orbit/free navigation, scene and light controls. The scaffold viewer does not deform animated skins; use Animation player for motion. |
| Models / storage | `models_status`, `install_model`, `register_model_reference` and Core Hub operations | Installation / Options / Advanced | Hash-verified Pose Lite installed and run. Hub unavailable is preserved; explicit private installation is distinct from shared. No duplicate deletion. |
| Native communication | Core 0.15.1 / CyMCPSDK 0.8.0 | Native MCP starts with desktop, default port 8797 (ephemeral fallback) | Real stdio MCP text and video calls, exports and task cleanup tested; CLI export tested. No Python protocol server. |
| Configurations | Versioned Core schema, explicit capture/restore callbacks | Options + save button | Recipe replay test; loading restores the selected operation without launching it. Secrets and weights excluded. Installation acknowledgement is not loadable as a generation recipe. |
| Updates | configure/check/stage/rollback operations | Updates | Confined ZIPs, identity/version/ABI/dependency checks, restart activation, rollback and data retention tested with fixtures. No public application GitHub release repository exists/configured. |

Resource limits: local input bundle 2 GiB; motion JSON/BVH 128 MiB; 256 joints;
18,000 frames and one million joint samples; video range at most 120 seconds;
processing longest side at most 1280 pixels; default motion-package download budget 2 GiB and
5 GiB free disk reserve. Estimates reserve 1 GiB RAM for ordinary processing,
48 GiB RAM for Kimodo CPU; Kimodo CUDA reserves 24 GiB host RAM and 20 GiB VRAM
including the Llama encoder. CPU encoder + CUDA generator reserves 48 GiB host RAM,
4 GiB VRAM and up to 8 CPU threads. The selector is applied by the real loader and
saved in recipes/output provenance. Reservations are conservative, not measured peaks.
The private CUDA environment is installed and RTX 3090 inference was executed.

The separately authorized Llama / LLM2Vec installer is not subject to that motion-package
budget. Full encoder files are checked against the pinned catalogue; no artificial model
size filter is used. Delivery report: data/reports/delivery-validation.json (0.3.0).

Linux delivery: native Core/CyMCPSDK wheel, separate runtime/linux environments,
first-launch bootstrap, platform-filtered updates, licensed fonts/icons and executable
launcher. Product tests: 44 Windows + 44 Linux. Native Core Linux: 180 passed, 17 skipped.
MCP exports/task cleanup, Pose Lite inference, EN/FR rendering, generation configuration
restore without execution, static 3D viewport and real Kimodo generation were exercised.
The full release excludes weights, secrets, installed environments and Windows binaries.
