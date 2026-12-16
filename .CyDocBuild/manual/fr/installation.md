---
id: installation
title: Installer et lancer
section: Guide utilisateur
description: Préparer le Python privé sous Windows ou Linux x64.
parent: overview
order: 1
sourceRevision: 2
---

## Premier lancement {#first-launch}

Téléchargez l’installateur Windows x64 ou le .run Linux x64 depuis la
[release 0.3.0](https://github.com/MrMybal/CyTools_AnimStudio/releases/tag/v0.3.0).
Lancez-le et choisissez un dossier utilisateur accessible en écriture.
L’installateur hors ligne inclut l’application et CPython 3.11.18 privé ; aucun
Python système n’est requis. Lancez CyTools_AnimStudio après installation.

Pour une copie portable, téléchargez le ZIP de la bonne plateforme, extrayez toute
l’archive dans un dossier accessible en écriture et lancez CyTools_AnimStudio.exe
sous Windows ou ./CyTools_AnimStudio.sh sous Linux. Conservez tous les dossiers
extraits ensemble. CyInstallerUpdate ouvre la maintenance et les mises à jour de
cette copie. Réglages, modèles et résultats restent dans data ; l’environnement
Kimodo facultatif est conservé séparément du runtime géré de l’application.

La cible Linux est Ubuntu 24.04 x64 avec une session graphique et OpenGL 3.3+.
Si l’outil d’extraction perd les droits d’exécution, lancez
`chmod +x CyTools_AnimStudio.sh` avant l’ouverture. Les bibliothèques système de
bureau doivent être présentes. Un administrateur peut installer les prérequis Ubuntu :

```sh
sudo apt install libcurl4t64 libgl1 libglfw3 libglib2.0-0t64 \
  libxkbcommon0 libxrandr2 libxinerama1 libxcursor1 libxi6 libsm6 libxext6 zenity
```

AnimStudio n’installe pas les pilotes système. Préférez un système de fichiers
Linux natif ; les volumes Windows montés par WSL peuvent ralentir installation et
chargement des modèles. macOS et les architectures Linux autres que x86_64 ne sont pas proposés.

## Choisir la suite {#next}

Les préréglages procéduraux sont disponibles immédiatement. Poursuivez avec
[les modèles et licences](doc:models#components) pour la capture vidéo ou Kimodo.
Dépendances d’inférence facultatives et poids des modèles s’installent séparément ;
l’installateur n’embarque pas les poids Llama soumis à accès. Options règle langue,
thème et taille du texte.

Conservez app, data, runtime, _cyinstall, LICENCES et Documentation avec le lanceur.
Pour déplacer une copie portable, fermez-la et déplacez tout son dossier.
Les lanceurs venv du moteur facultatif sont actualisés pour le Python privé courant,
sans déplacer les poids ni remplacer les bibliothèques Torch/CUDA installées.
