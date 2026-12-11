---
id: troubleshooting
title: Troubleshooting
section: User guide
description: Resolve startup, model access, resources and motion problems.
parent: overview
order: 8
revision: 1
---

## The application does not open {#startup}

Check that the launcher is beside app and runtime. On Windows prepare the private
Python environment as described in [installation](doc:installation#first-launch).
On Linux run `--check-installation` and repair missing prerequisites. A graphical
session and OpenGL are required. Read data/logs/startup.log or linux-setup.log for
the exact startup error. Application log provides selectable text and copy controls
once the interface opens. Review logs before sharing them.

## Kimodo cannot generate {#models}

Verify the motion package and all three encoder components in Installation.
Request access to the exact Meta-Llama-3-8B-Instruct repository and sign in using
the same OS account that launches AnimStudio. A different Llama approval does not
prove access to this model. Re-run the authorized encoder installer after access
is granted. Do not send tokens in chat or embed them in configurations.

A disconnected optional Model Hub does not mean that local models are missing.
Use verified local references when appropriate, then synchronize again when the
service is available. The private Kimodo engine and selected CPU/CUDA device must
also be installed; model files alone do not install Python dependencies.

## There is not enough memory {#resources}

Check free memory, including other applications. Use CPU text encoding with CUDA
motion generation when GPU memory is insufficient and host RAM is available.
The scheduler rejects a job before launch if its reservation cannot fit.
See [memory profiles](doc:models#storage). A smaller output duration does not
remove the memory needed for the Llama base. All-CPU semantic generation remains unvalidated.

## The animation needs correction {#motion}

For text, refine the English description and vary the seed. For video, inspect
detected-frame counts and try a clearer view. Check units, hierarchy and joint
mapping when retargeting. The generator does not guarantee contacts or a universal
character rig. Review and finish the motion in your destination animation tool.
