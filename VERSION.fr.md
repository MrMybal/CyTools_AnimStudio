# AnimStudio 0.3.0

Statut : **Expérimental**. Windows x64 et Linux x64 ; Ubuntu 24.04 / WSL2 constitue
l’environnement de validation Linux. Un bureau Linux physique et les autres
distributions n’ont pas été validés séparément. Les installateurs hors ligne CyInstaller et les ZIP portables autonomes sont
disponibles dans la [release 0.3.0](https://github.com/MrMybal/CyTools_AnimStudio/releases/tag/v0.3.0).

- Lanceur Linux, préparation du Python privé et CyToolsCore 0.15.1 natif Linux.
- Interface CyUI anglais/français, lecteur de squelette et inspection statique de maillage.
- Génération texte Kimodo facultative avec l’encodeur Llama 3 / LLM2Vec autorisé
  complet ; choix CPU/CUDA indépendant pour l’encodeur.
- Capture MediaPipe d’une personne, préréglages procéduraux, édition, adaptation des
  directions des os et exports BVH, GLB animé et JSON de mouvement.
- Manuel bilingue hors ligne CyDoc 0.2.0 et aide contextuelle par Aide/F1.

## Limites connues

Vérifiez qualité, contacts et adaptation sur le personnage final. La correction
native des contacts est désactivée. L’adaptation estime la direction des os sans
résoudre toutes les contraintes de torsion et de contact des rigs. L’import FBX
et l’import de personnages arbitraires GLB/GLTF avec skin ne sont pas fournis.
La capture vidéo est centrée sur les hanches, limitée à une personne, avec torsion
estimée et occultations interpolées ; ni doigts ni visage.

Le profil neuronal validé sous Linux utilise l’encodeur sur CPU et le générateur
sur CUDA. Le parcours entièrement CUDA a été exécuté sous Windows ; la génération
sémantique entièrement sur CPU et macOS restent non validés. Les modèles et le moteur Kimodo facultatif
sont des téléchargements séparés. Les builds de release incluent CPython privé. Les mises à jour GitHub exigent des fichiers
de version compatibles ; pousser les sources ne crée pas une mise à jour installable.
Consultez le [suivi des problèmes](https://github.com/MrMybal/CyTools_AnimStudio/issues)
pour les anomalies signalées. Ces limites ne signifient pas qu’aucun autre bug n’existe.
