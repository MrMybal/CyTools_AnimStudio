<table width="100%">
  <tr>
    <td width="300" align="left" valign="top">
      <a href="Documentation/Documentation.html#/fr/overview">Manuel (ouvrir localement)</a><br>
      <a href="https://github.com/MrMybal/CyTools_AnimStudio">Dépôt</a><br><br>
      <sub>README</sub><br>
      <a href="README.md">English</a> · <a href="README.fr.md">Français</a>
    </td>
    <td width="400" align="center" valign="middle"><strong>AnimStudio</strong></td>
    <td width="300" align="right" valign="top">
      <p><sub>Licence de l’application</sub><br><a href="LICENSE"><strong>MIT</strong></a></p>
      <p><sub>Version</sub><br><a href="VERSION.fr.md"><strong>0.3.0</strong></a><br><strong>EXPÉRIMENTAL</strong></p>
      <p><a href="https://github.com/MrMybal/CyTools_AnimStudio/releases/tag/v0.3.0"><strong>Télécharger 0.3.0</strong></a><br><sub>Windows x64 · Linux x64</sub></p>
    </td>
  </tr>
</table>

<h1 align="center">CyTools_AnimStudio</h1>

Créez des animations de squelette depuis du texte ou une vidéo avec une personne,
examinez le mouvement, ajustez les séquences et exportez vers votre chaîne
d’animation de jeu. AnimStudio utilise CyToolsCore et une interface CyUI / Dear ImGui.
Built with Meta Llama 3.

> **EXPÉRIMENTAL · 0.3.0**
>
> La qualité du mouvement et l’adaptation au personnage final nécessitent une
> vérification. Consultez les [notes de version et limites connues](VERSION.fr.md).
> Le moteur Kimodo facultatif et les poids des modèles s’installent séparément.

[![Une marche générée dans le lecteur de squelette AnimStudio](assets/screenshots/player-fr.png)](assets/screenshots/player-fr.png)

## L’application

Utilisez Kimodo pour générer depuis une description de mouvement en anglais après
installation du moteur, des poids de mouvement et de l’encodeur Llama / LLM2Vec
autorisé. L’encodeur peut utiliser le CPU pendant que le générateur utilise CUDA.
Six préréglages procéduraux fonctionnent sans poids de modèle ; ces actions fixes
ne constituent pas une compréhension générale du texte.

Vidéo vers animation utilise MediaPipe Pose Lite pour une personne visible.
Examinez la lecture, découpez, changez la vitesse, appliquez un miroir ou raccordez
une boucle, puis adaptez au squelette avec une correspondance d’articulations.
Exportez en BVH, GLB animé et JSON de mouvement versionné. Le GLB affiche un aperçu
des os animé ; l’import FBX et l’import de personnages arbitraires avec skin sont
absents. La correction native des contacts est désactivée.

Options propose anglais/français, thème, taille du texte, licences des composants
et configurations de génération réutilisables. MCP/CLI natif expose les mêmes
opérations métier. F1 ouvre le manuel bilingue hors ligne, lisible sans Node.js.

---

## Installation

Téléchargez l’installateur hors ligne CyInstaller ou l’archive portable autonome :

| Plateforme | Installer | Portable |
|---|---|---|
| Windows x64 | [Setup .exe](https://github.com/MrMybal/CyTools_AnimStudio/releases/download/v0.3.0/CyTools_AnimStudio-0.3.0-win-x64-setup.exe) | [Portable .zip](https://github.com/MrMybal/CyTools_AnimStudio/releases/download/v0.3.0/CyTools_AnimStudio-0.3.0-win-x64-portable.zip) |
| Linux x64 | [Setup .run](https://github.com/MrMybal/CyTools_AnimStudio/releases/download/v0.3.0/CyTools_AnimStudio-0.3.0-linux-x64-setup.run) | [Portable .zip](https://github.com/MrMybal/CyTools_AnimStudio/releases/download/v0.3.0/CyTools_AnimStudio-0.3.0-linux-x64-portable.zip) |

Lancez l’installateur et choisissez un dossier utilisateur accessible en écriture,
ou extrayez tout le ZIP portable et lancez `CyTools_AnimStudio.exe` /
`./CyTools_AnimStudio.sh`. Sous Linux, utilisez au besoin
`chmod +x CyTools_AnimStudio.sh` si l’outil d’extraction perd les droits d’exécution.
Les deux formats incluent CPython 3.11.18 privé et les dépendances ; aucun Python
système n’est nécessaire. La cible Linux est Ubuntu 24.04 x64 avec une session
graphique, OpenGL 3.3+ et les bibliothèques du [guide Linux](app/Docs/Linux.md).

Ouvrez Installation pour Pose Lite ou pour le moteur Kimodo facultatif et ses modèles.
Kimodo exige le paquet SOMA RP v1.2 complet et **les trois** composants de texte :
Meta-Llama-3-8B-Instruct, adaptateur LLM2Vec MNTP et adaptateur LLM2Vec supervisé.
Acceptez les conditions originales et obtenez d’abord l’accès au dépôt Meta exact.
Les identifiants utilisent la connexion locale Hugging Face standard, hors des
configurations de génération. Le parcours entièrement CUDA réserve 20 Gio de VRAM ;
encodeur CPU + générateur CUDA réserve 4 Gio de VRAM et jusqu’à 48 Gio de RAM.
Consultez le [guide des modèles](Documentation/Documentation.html#/fr/models).

Téléchargez tout le dépôt et ouvrez `Documentation/Documentation.html` localement ;
l’aperçu des sources GitHub n’exécute pas le lecteur HTML.

## Sources, compilation et bibliothèques nécessaires

Un clone de sources exige Python 3.11/3.12. Installez le wheel Core de la bonne
plateforme, puis `app/requirements.txt` dans un environnement privé. Les versions
de release incluent cet environnement.

```sh
git clone https://github.com/MrMybal/CyTools_AnimStudio.git
cd CyTools_AnimStudio
```

Les wheels natifs CyToolsCore 0.15.1 vérifiés sont dans runtime/packages.
La communication du Core utilise CyMCPSDK 0.8.0 ; les transports Python sont des
bindings natifs fins. Les dépendances UI/vidéo épinglées figurent dans
[app/requirements.txt](app/requirements.txt). L’installateur facultatif épingle
PyTorch 2.6.0 et les sources Kimodo ; Transformers 4.44.2, PEFT 0.12.0 et
Hugging Face Hub 0.36.0 sont des versions choisies pour l’inférence.

<details>
<summary>Compiler les lanceurs, paquets et documentation</summary>

Paquets de release : exécutez `app/scripts/package_release.py` sur chaque OS,
puis `cyinstall release` avec le manifeste `.cyinstaller/cyinstaller.json`, le
changelog, le payload de plateforme, la version, le dossier de sortie et
`--no-websetup`. Voir [.cyinstaller/BUILD.md](.cyinstaller/BUILD.md).

Lanceur Windows : utilisez les outils C++ Visual Studio 2022 et
`app/scripts/build_windows.cmd`. Archive Linux : `python app/scripts/package_linux.py`
avec le wheel Linux vérifié. Pour reconstruire le Core, utilisez ses sources 0.15.1,
compilez Native/ d’abord, puis `python -m build --no-isolation` ; voir le
[guide Linux](app/Docs/Linux.md).

La génération de documentation utilise Node.js 22+ et le paquet officiel
**CyDoc 0.2.0** inclus : `cd .CyDocBuild`, `npm ci`, `npm run build`, `npm run check`.
Consultez [.CyDocBuild/BUILD.md](.CyDocBuild/BUILD.md). Les environnements installés
restent privés.

</details>

---

## Licence

AnimStudio est sous [MIT](LICENSE). Les modèles ont des licences distinctes ;
respectez leurs conditions pour le parcours neuronal facultatif.
Les notices complètes figurent dans [LICENCES](LICENCES/README.md).

| Bibliothèque · sources | Licence · texte | Utilisation / périmètre |
|---|---|---|
| [CyToolsCore](https://github.com/MrMybal/CyToolsCore), [CyMCPSDK](https://github.com/MrMybal/CyMCPSDK), [client CyModelHub](https://github.com/MrMybal/CyModelHub) | [Notices MIT](LICENCES/README.md) | Runtime, communication native, client de modèles partagés facultatif ; service Hub externe séparé |
| [CyUI](https://github.com/MrMybal/CyUI) | [MIT](LICENCES/CyUI-MIT.txt) | Sources UI incluses ; JetBrains Mono conserve OFL |
| [imgui-bundle](https://github.com/pthom/imgui_bundle) | MIT/BSD et notices des composants installés | Bindings Dear ImGui ; Roboto Apache-2.0 et police Font Awesome OFL |
| NumPy, SciPy, Pillow, ModernGL, trimesh | Conditions BSD/MIT/HPND des composants installés | Traitement du mouvement, images et viewport ; voir [l’index des composants](app/licenses.json) |
| [MediaPipe](https://github.com/google-ai-edge/mediapipe), OpenCV, Pose Lite | Apache-2.0 et notices des composants inclus | Capture de pose vidéo facultative ; dépendances installées séparément |
| [Kimodo](https://github.com/nv-tlabs/kimodo) | Code Apache-2.0 ; poids sous [NVIDIA Open Model License](LICENCES/Kimodo-SOMA-NVIDIA-Open-Model-License.txt) | Moteur neuronal facultatif et poids SOMA RP v1.2 |
| [Meta Llama 3](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct) | [Community License](LICENCES/Meta-Llama-3.txt) et [AUP](LICENCES/Meta-Llama-3-Use-Policy.md) | Base de texte facultative soumise à accès ; Built with Meta Llama 3 |
| [LLM2Vec](https://github.com/McGill-NLP/llm2vec), PyTorch, Transformers, PEFT, Hugging Face Hub | MIT/BSD/Apache-2.0 ; [notices des modèles](LICENCES/README.md) et métadonnées installées | Encodeur, adaptateurs et dépendances d’inférence facultatifs ; conditions Meta conservées pour la base |
| [CyDoc 0.2.0](https://github.com/MrMybal/CyDoc) | [MIT](LICENCES/CyDoc-MIT.txt) et notices générées dans DocData | Lecteur hors ligne ; outillage Node.js réservé à la génération |

| [CyInstaller](https://github.com/MrMybal/CyInstaller) | [MIT et notices des composants](LICENCES/CyInstaller-MIT.txt) | Installateur hors ligne, reçu portable et moteur local de maintenance/mise à jour |
| [CPython / python-build-standalone](https://github.com/astral-sh/python-build-standalone) | PSF et notices des dépendances incluses dans runtime | Python 3.11.18 privé déplaçable, build 20261215 |

## Références

- [Manuel](Documentation/Documentation.html#/fr/overview) — ouvrir localement avec tout le dossier Documentation.
- [Sources](https://github.com/MrMybal/CyTools_AnimStudio) · [Problèmes](https://github.com/MrMybal/CyTools_AnimStudio/issues).
- [CyToolsCore](https://github.com/MrMybal/CyToolsCore) · [Kimodo](https://github.com/nv-tlabs/kimodo).

<details>
<summary><strong>AI Usage</strong></summary>

- [Guide pour agents](Documentation/DocAI.md) — découverte des opérations, durée de vie des fichiers et points d’entrée.
- [Instructions de développement](app/AGENTS.md) — règles du runtime et de l’interface du Tool.

</details>
