---
id: text
title: Texte vers animation
section: Guide utilisateur
description: Générer depuis un préréglage procédural ou une description de mouvement Kimodo.
parent: overview
order: 3
sourceRevision: 1
---

## Générer une animation {#generate}

Ouvrez Texte vers animation. Choisissez Procédural pour les six actions fixes :
marche, course, repos, saut, signe de la main et accroupissement. Ce sont des
préréglages déterministes, sans compréhension générale du texte. Choisissez
Kimodo pour la génération neuronale après [sa préparation](doc:models#kimodo).

Pour Kimodo, rédigez une description concrète en anglais, par exemple
`A person walks forward.` Commencez avec 3 secondes, 30 images/s, la graine 42,
50 étapes de débruitage et un guidage de 2. Choisissez CUDA pour le générateur
lorsqu’il est disponible. Auto suit le générateur pour l’encodage du texte ;
choisissez CPU pour l’encodeur si la VRAM libre est limitée. L’animation sur place
supprime le déplacement de la racine ; désactivez-la pour conserver la translation.

Choisissez Générer l’animation. La tâche affiche sa progression et son annulation.
Un résultat terminé s’ouvre dans Lecteur d’animation. Le périphérique et le placement
de l’encodeur indiqués correspondent au worker réel. L’annulation conserve les
réservations jusqu’à l’arrêt du worker. Un refus de ressources ne lance pas la génération.

## Améliorer le résultat {#quality}

Examinez le glissement des pieds, les contacts, les rotations et la torsion des
membres sur le personnage final. Essayez une description plus précise ou une autre
graine, puis comparez les animations. Davantage d’étapes ne garantit pas un meilleur
résultat. La correction native des contacts est désactivée. Le générateur neuronal
et l’adaptation au squelette ne garantissent pas une animation prête pour la production.

Enregistrer la configuration courante conserve l’opération et ses paramètres.
La charger restaure le formulaire sans lancer de tâche. Consultez
[les options](doc:settings#recipes) et [l’édition](doc:editing#edit) pour poursuivre.
