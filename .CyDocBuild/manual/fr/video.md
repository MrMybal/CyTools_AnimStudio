---
id: video
title: Vidéo vers animation
section: Guide utilisateur
description: Capturer la pose d’une personne avec MediaPipe Pose Lite.
parent: overview
order: 4
sourceRevision: 1
---

## Capturer une performance {#capture}

Installez Pose Lite dans Installation, puis ouvrez Vidéo vers animation. Parcourez
les fichiers pour choisir une vidéo locale. Les chemins absolus sont acceptés et
importés de façon privée pour la tâche. Aucune seconde copie manuelle n’est nécessaire.

Réglez la plage début/fin, les images/s en sortie, le lissage et la confiance minimale.
Fin = 0 utilise toute la plage disponible. Examinez les dimensions source et
traitées affichées par l’analyse. Le rapport conserve les nombres d’images décodées
et détectées ainsi que la résolution réelle traitée. Choisissez Générer l’animation,
puis examinez le résultat dans le lecteur.

## Choisir une vidéo adaptée {#footage}

Utilisez une seule personne visible, une caméra fixe, un bon éclairage et une vue
du corps entier. Les occultations et les mouvements rapides peuvent réduire la
précision. Les poses manquantes sont interpolées, ce qui peut lisser une action
réelle. Le mouvement de racine est centré sur les hanches : le déplacement absolu
de la caméra n’est pas reconstruit. Les mains, les doigts et le visage ne sont pas
suivis. La torsion des os est estimée. Ce parcours n’est pas un système complet de
capture de mouvement avec plusieurs caméras.

Si le résultat est instable, raccourcissez la séquence, vérifiez les nombres de
détections, ajustez lissage et confiance et essayez une vidéo plus lisible.
Augmenter les images/s de sortie n’ajoute pas de poses observées.
Consultez [l’édition et l’export](doc:editing#export).
