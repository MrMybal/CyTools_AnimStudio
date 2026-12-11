---
id: troubleshooting
title: Dépannage
section: Guide utilisateur
description: Résoudre les problèmes de lancement, d’accès aux modèles, de ressources et de mouvement.
parent: overview
order: 8
sourceRevision: 1
---

## L’application ne s’ouvre pas {#startup}

Vérifiez que le lanceur se trouve avec app et runtime. Sous Windows, préparez le
Python privé comme indiqué dans [l’installation](doc:installation#first-launch).
Sous Linux, lancez `--check-installation` et corrigez les prérequis manquants.
Une session graphique et OpenGL sont requis. Consultez data/logs/startup.log ou
linux-setup.log pour l’erreur exacte. Après ouverture, Journal de l’application
propose un texte sélectionnable et des commandes de copie. Relisez les journaux
avant de les partager.

## Kimodo ne génère pas {#models}

Vérifiez le paquet de mouvement et les trois composants de l’encodeur dans
Installation. Demandez l’accès au dépôt exact Meta-Llama-3-8B-Instruct et connectez
le même compte système que celui qui lance AnimStudio. L’acceptation d’un autre
Llama ne prouve pas l’accès à ce modèle. Relancez l’installation de l’encodeur
autorisé après acceptation. N’envoyez aucun jeton dans un chat ou une configuration.

Un Model Hub facultatif déconnecté ne signifie pas que les modèles locaux sont
absents. Utilisez au besoin des références locales vérifiées, puis synchronisez
quand le service redevient disponible. Le moteur Kimodo privé et le périphérique
CPU/CUDA choisi doivent aussi être installés ; les poids seuls n’installent pas
les dépendances Python.

## La mémoire est insuffisante {#resources}

Vérifiez la mémoire libre, y compris celle occupée par les autres applications.
Utilisez l’encodeur de texte sur CPU et le générateur de mouvement sur CUDA si la
VRAM manque et que la RAM est disponible. Le planificateur refuse le lancement
lorsque la réservation ne tient pas. Consultez [les profils mémoire](doc:models#storage).
Réduire la durée de sortie ne supprime pas la mémoire nécessaire à la base Llama.
La génération sémantique entièrement sur CPU reste non validée.

## L’animation nécessite une correction {#motion}

Pour le texte, précisez la description anglaise et changez de graine. Pour la vidéo,
examinez les nombres d’images détectées et essayez une vue plus lisible. Vérifiez
unités, hiérarchie et correspondance des articulations lors de l’adaptation.
Le générateur ne garantit ni les contacts ni un rig universel. Examinez et finalisez
le mouvement dans votre logiciel d’animation de destination.
