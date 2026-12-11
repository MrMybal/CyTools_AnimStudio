---
id: automation
title: Automatisation CLI et MCP
section: Guide utilisateur
description: Utiliser les mêmes opérations par les transports natifs du Core.
parent: overview
order: 7
sourceRevision: 1
---

## Découvrir les opérations {#operations}

L’interface, la CLI et MCP utilisent les mêmes opérations validées et le même
planificateur. Opérations avancées expose le formulaire métier complet.
Découvrez le schéma effectif au lieu de deviner les paramètres. Génération texte,
capture vidéo, édition, adaptation au squelette, installation des modèles et
mises à jour partagent le contrat portable.

Sous Linux, depuis le dossier de l’application :

```sh
./CyTools_AnimStudio.sh --cli describe
./CyTools_AnimStudio.sh --cli list-operations
./CyTools_AnimStudio.sh --cli invoke text_to_animation --params-file app/params.json --export-dir /tmp/animstudio-exports
```

Sous Windows, utilisez `runtime/python/Scripts/python app/tool.py` avant les mêmes
arguments CLI. `mcp` démarre la communication native stdio. Le bureau expose aussi
son endpoint HTTP/MCP local, normalement `http://127.0.0.1:8797/mcp` ; Options affiche
l’adresse effective si le port est occupé. Un service séparé doit avoir son propre
`--data-dir` lorsque le bureau est ouvert. Ne partagez pas un stockage SQLite entre processus.

## Durée de vie des tâches et fichiers {#lifecycle}

Les chemins absolus locaux sont importés automatiquement dans un espace privé.
Soumettez l’opération, attendez un état terminal et exportez les résultats souhaités
avec `artifacts.export_job` avant `tasks.finish_task`. La clôture supprime les
imports temporaires et les espaces générés seulement après arrêt des workers.
Les poids partagés persistants n’appartiennent jamais à la tâche. Les sessions
autonomes conservent explicitement leur travail.

Le catalogue fournit des schémas à la demande et le filtrage des résultats
conservés. La communication utilise CyMCPSDK natif livré par CyToolsCore ; les
modèles s’exécutent dans des workers Python possédés. Consultez le fichier séparé
Documentation/DocAI.md pour les instructions des agents et les schémas JSON dans
app/schemas pour les formats publics.
