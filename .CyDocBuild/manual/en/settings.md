---
id: settings
title: Options and updates
section: User guide
description: Save recipes, select a language and manage application updates.
parent: overview
order: 6
revision: 2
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

Release builds use the CyInstaller engine shipped with that specific copy.
In Updates, choose Open CyInstaller update window. You can continue working while
reading the proposed version and choose Later. Save your work when you accept an
update and the manager requests normal application closure. The manager owns
verification, replacement, data preservation and rollback; keep _cyinstall intact.

The repository is private. Its downloads require an authorized GitHub account;
CyInstaller's online updater makes anonymous requests and cannot use private release
assets. Use the offline setup or portable download from the release page.
No publisher credentials are stored in the application. Online updates become
available only with anonymously readable application release assets.

The standalone CyInstallerUpdate uses the same local engine. A portable copy
maintains its own state and data. A maintenance window offers rollback when an
older application is available. Preserve wanted exports before changing versions.
