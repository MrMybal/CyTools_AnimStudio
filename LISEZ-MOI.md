# CyTools_AnimStudio

Manuel bilingue : ouvrir `Documentation/Documentation.html`, ou utiliser Aide/F1.
Pour un clone Git neuf, suivre les prérequis et commandes du [README français](README.fr.md).

**Windows** : ouvrir **CyTools_AnimStudio.exe**.
**Linux x64** : extraire l’archive Linux et lancer **./CyTools_AnimStudio.sh** ;
les dépendances Python sont installées dans un environnement privé.
Guide Linux : app/Docs/Linux.md. Anglais par défaut ; français dans Options.

- **Text to animation** : six mouvements procéduraux prêts à utiliser (marche,
  course, attente, saut, salut, accroupissement). Ce mode fonctionne sans modèle IA.
- **Video to animation** : capture locale d’une personne visible en entier avec
  MediaPipe Pose Lite (5,5 Mio). Résultat centré sur les hanches.
- Le résultat s’ouvre dans le lecteur de squelette : lecture, timeline, boucle,
  caméra orbitale/libre, zoom et grille.
- **Edit animation** : découpage, vitesse, miroir, raccord de boucle et FPS.
- **Retarget animation** : cible BVH/JSON en mètres, correspondance des articulations.
- Exporter le résultat : BVH, GLB animé avec aperçu des os, JSON et rapport.

Le moteur neuronal commercial **Kimodo** est activé avec l’encodeur Llama / LLM2Vec
autorisé et installé localement. Built with Meta Llama 3.
Choisir **Kimodo** et **CUDA** dans Text to animation, décrire le mouvement en anglais,
puis générer. Aucun service supplémentaire à démarrer. Les poids sont chargés hors ligne.
Marche, saut et salut ont été générés sur RTX 3090, à 50 étapes, dont un test via MCP.
Linux Ubuntu 24.04 / WSL2 est également validé sur RTX 3090. Si la VRAM est
occupée, choisir **CPU** pour l’encodeur de texte et **CUDA** pour le générateur.
Les poids et leur précision restent inchangés. Les résultats sont dans data/reports.
La qualité doit être vérifiée sur le personnage final ; la correction native des contacts
n’est pas activée. UniMate reste écarté pour sa licence de poids non commerciale.

Options : langue, thème, taille du texte, licences, configuration JSON, autosave
facultative, stockage des caches. Les configurations excluent les poids et secrets.
MCP natif disponible pendant l’ouverture de l’interface ; adresse effective dans Options.

Installation locale Windows testée, avec Python 3.11 existant. Ce dossier n’est pas
un installeur portable autonome pour une machine sans Python. Ne pas déplacer le venv.
Linux testé sous Ubuntu 24.04 / WSL2, interface Xvfb/Mesa et inférence CUDA.
Python système 3.11/3.12 et bibliothèques de bureau requis ; ce paquet n’est pas
une AppImage. macOS non validé. FBX et personnages skinnés GLB non disponibles.

Guide détaillé : app/Docs/AnimStudio.md. Preuves : data/reports.
Les mises à jour GitHub restent désactivées tant que le dépôt réel de cette application
n’est pas configuré dans Updates. Les données sont conservées lors des restaurations.

La distribution Linux inclut le wheel natif Core vérifié et les licences, sans
modèles ni identifiants. Installer/référencer les modèles dans Installation.
