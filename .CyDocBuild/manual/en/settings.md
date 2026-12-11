---
id: settings
title: Options and updates
section: User guide
description: Save recipes, select a language and manage application updates.
parent: overview
order: 6
revision: 1
---

## Appearance and recipes {#recipes}

Options provides persistent English/French selection, theme and text size, plus
per-component licenses. Save the current generation configuration as versioned
JSON and load it later to restore the operation and form. Loading never starts
processing. Optional autosave records settings when a generation is submitted.
Recipes exclude credentials and weights; referenced model paths must exist on
the receiving machine. Device selections are part of the recipe.

Private Python stays with this application. Cache location and shared persistent
model installation are different settings. Changing storage does not move models,
replace PyTorch CUDA libraries or modify the system driver.

## Application updates {#updates}

In Updates, configure `MrMybal/CyTools_AnimStudio` as the application repository.
Automatic checking is optional. Check for updates reads published application
release metadata. A source commit alone is not an installable update. If no
compatible release assets exist, no update can be staged.

Download and stage update verifies platform, identity, ABI, dependencies, size and
SHA-256 before staging an app-only ZIP. Activation occurs at the next launch.
Data and the previous application are preserved. Restore previous version stages
the prior application for restart. Windows assets cannot update Linux.

Updates to dependencies require a compatible private runtime rather than replacing
an active environment. Keep wanted exports separately before changing versions.
