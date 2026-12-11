---
id: installation
title: Installer et lancer
section: Guide utilisateur
description: Préparer le Python privé sous Windows ou Linux x64.
parent: overview
order: 1
sourceRevision: 1
---

## Premier lancement {#first-launch}

Utilisez un dossier d’application accessible en écriture. Ne mélangez pas les
environnements Python Windows et Linux. Le dépôt contient les wheels de plateforme
CyToolsCore 0.15.1 ; les dépendances Python et les modèles facultatifs s’installent
séparément. Aucun pilote système n’est installé.

Sous Linux x64, installez Python 3.11 ou 3.12 avec venv et les bibliothèques de
bureau. La cible est Ubuntu 24.04 ; une session graphique et OpenGL 3.3+ sont requis.
Depuis le dossier de l’application, lancez :

```sh
./CyTools_AnimStudio.sh
```

Le lanceur crée runtime/linux/python et installe les dépendances de l’application.
Zenity affiche la progression lorsqu’il est disponible. La commande
`./CyTools_AnimStudio.sh --check-installation` indique les prérequis manquants ;
`--repair` répare l’environnement privé.

Sous Ubuntu 24.04, un administrateur peut installer les prérequis avec :

```sh
sudo apt install python3.12-venv libcurl4t64 libgl1 libglfw3 libglib2.0-0t64 \
  libxkbcommon0 libxrandr2 libxinerama1 libxcursor1 libxi6 libsm6 libxext6 zenity
```

Sous Windows x64, installez Python 3.11 ou 3.12 et préparez l’environnement privé
depuis PowerShell dans le dossier de l’application :

```powershell
py -3.12 -m venv runtime/python
runtime/python/Scripts/python -m pip install runtime/packages/cytools_core-0.15.1-py3-none-win_amd64.whl
runtime/python/Scripts/python -m pip install -r app/requirements.txt
./CyTools_AnimStudio.exe
```

L’exécutable lance l’interpréteur privé. Il ne prépare pas un environnement Windows
absent. Sous Linux, préférez un système de fichiers natif à un volume Windows monté
dans WSL pour accélérer l’installation et le chargement des modèles.

## Choisir la suite {#next}

Les préréglages procéduraux fonctionnent après installation des dépendances.
Pour la génération neuronale ou la capture, poursuivez avec
[les modèles et licences](doc:models#components). Options permet de sélectionner
le français, un thème et la taille du texte.

Conservez app, data, runtime, LICENCES et Documentation avec le lanceur. Exportez
les résultats souhaités hors des espaces temporaires de tâches. Cette version ne
propose ni macOS ni les architectures Linux autres que x86_64.
