---
id: models
title: Models and licenses
section: User guide
description: Install the pose model, Kimodo and its complete authorized text encoder.
parent: installation
order: 2
revision: 1
---

## Components {#components}

Open Installation. Select a model, read its official terms and acknowledge the
license before installation. Install / resume / repair checks the pinned package.
You may instead verify and reference a complete local model directory in place.

| Component | Purpose | Terms |
|---|---|---|
| MediaPipe Pose Landmarker Lite | Single-person video capture | Apache-2.0 |
| Kimodo code | Optional motion engine | Apache-2.0 |
| Kimodo SOMA RP v1.2 | Neural motion weights | NVIDIA Open Model License |
| Meta-Llama-3-8B-Instruct | Text encoder base | Meta Llama 3 Community License and acceptable use policy |
| LLM2Vec MNTP adapter | Bidirectional encoder adaptation | MIT declaration; the base keeps its Meta terms |
| LLM2Vec supervised adapter | Motion text embeddings | MIT declaration; the base keeps its Meta terms |

Built with Meta Llama 3. Read the complete texts in LICENCES and the official
[Meta model page](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct),
[Kimodo weights](https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1.2) and
[LLM2Vec](https://huggingface.co/McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp).
Application MIT licensing does not replace these model conditions.

## Activate Kimodo {#kimodo}

1. Install the optional Kimodo CPU or CUDA engine in Installation. CUDA requires
   an existing compatible NVIDIA driver; its PyTorch libraries remain private.
2. Install or reference the complete Kimodo SOMA RP v1.2 package.
3. Request Meta access using Request Llama access. After approval, sign in through
   the official Hugging Face tooling for this OS account.
4. Read the LLM2Vec terms, acknowledge the encoder licenses, and choose
   Install / repair authorized text encoder. All three components are required.
5. Return to Text to animation, select Kimodo and choose compute devices.

Credentials come from the existing Hugging Face credential store or environment.
Never place them in a prompt, recipe, job parameter or command-line argument.
Generation loads the installed encoder offline; no separate Gradio service is needed.

## Storage and memory {#storage}

The Llama base and adapters require roughly 16.4 GB; Kimodo adds about 1.1 GiB.
The optional engine environment needs additional disk space. Leave room for
downloads, installation and results. Model Hub can resolve verified persistent
models without copying them into tasks. Its service is optional and external.
An unavailable Hub is different from a missing model. No duplicate is deleted automatically.

For all-CUDA operation, the scheduler reserves 20 GiB VRAM and 24 GiB RAM. With
Text encoder device = CPU and generator = CUDA, it reserves 4 GiB VRAM and up to
48 GiB RAM. The full bfloat16 encoder stays in RAM; no additional quantization is
applied. CPU encoding can be slower. All-CPU neural generation is not validated.
