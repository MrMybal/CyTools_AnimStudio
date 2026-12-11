---
id: models
title: Modèles et licences
section: Guide utilisateur
description: Installer le modèle de pose, Kimodo et son encodeur de texte autorisé complet.
parent: installation
order: 2
sourceRevision: 1
---

## Composants {#components}

Ouvrez Installation. Sélectionnez un modèle, lisez ses conditions officielles et
acceptez sa licence avant installation. Installer / reprendre / réparer vérifie le
paquet épinglé. Vous pouvez aussi vérifier et référencer sur place un dossier local complet.

| Composant | Rôle | Conditions |
|---|---|---|
| MediaPipe Pose Landmarker Lite | Capture vidéo d’une seule personne | Apache-2.0 |
| Code Kimodo | Moteur de mouvement facultatif | Apache-2.0 |
| Kimodo SOMA RP v1.2 | Poids neuronaux du mouvement | NVIDIA Open Model License |
| Meta-Llama-3-8B-Instruct | Base de l’encodeur de texte | Meta Llama 3 Community License et politique d’utilisation acceptable |
| Adaptateur LLM2Vec MNTP | Adaptation bidirectionnelle de l’encodeur | Déclaration MIT ; la base conserve ses conditions Meta |
| Adaptateur LLM2Vec supervisé | Représentation du texte de mouvement | Déclaration MIT ; la base conserve ses conditions Meta |

Built with Meta Llama 3. Lisez les textes complets dans LICENCES et les pages
officielles du [modèle Meta](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct),
des [poids Kimodo](https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1.2) et de
[LLM2Vec](https://huggingface.co/McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp).
La licence MIT de l’application ne remplace pas les conditions des modèles.

## Activer Kimodo {#kimodo}

1. Installez le moteur Kimodo CPU ou CUDA facultatif dans Installation. CUDA exige
   un pilote NVIDIA compatible déjà présent ; les bibliothèques PyTorch restent privées.
2. Installez ou référencez le paquet Kimodo SOMA RP v1.2 complet.
3. Demandez l’accès Meta avec Demander l’accès Llama. Après acceptation, connectez
   ce compte du système via l’outillage officiel Hugging Face.
4. Lisez les conditions LLM2Vec, acceptez les licences de l’encodeur, puis choisissez
   Installer / réparer l’encodeur de texte autorisé. Les trois composants sont requis.
5. Revenez dans Texte vers animation, choisissez Kimodo et les périphériques de calcul.

Les identifiants proviennent du stockage Hugging Face existant ou de l’environnement.
Ne les placez jamais dans une description, une configuration, un paramètre de tâche
ou un argument de ligne de commande. La génération charge l’encodeur installé hors
ligne ; aucun service Gradio séparé n’est nécessaire.

## Stockage et mémoire {#storage}

La base Llama et les adaptateurs occupent environ 16,4 Go ; Kimodo ajoute environ
1,1 Gio. L’environnement du moteur exige de l’espace supplémentaire. Gardez une
marge pour les téléchargements, l’installation et les résultats. Model Hub peut
résoudre des modèles persistants vérifiés sans les copier dans les tâches. Son
service est facultatif et externe. Un Hub indisponible se distingue d’un modèle
absent. Aucun doublon n’est supprimé automatiquement.

Avec les deux composants sur CUDA, le planificateur réserve 20 Gio de VRAM et
24 Gio de RAM. Avec Encodeur de texte = CPU et générateur = CUDA, il réserve
4 Gio de VRAM et jusqu’à 48 Gio de RAM. L’encodeur bfloat16 complet reste en RAM,
sans quantification supplémentaire. L’encodage CPU peut être plus lent.
La génération neuronale entièrement sur CPU n’est pas validée.
