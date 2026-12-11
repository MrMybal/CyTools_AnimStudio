---
id: overview
title: AnimStudio
section: Guide utilisateur
description: Créer, examiner et exporter des animations de squelette pour le jeu vidéo.
order: 0
sourceRevision: 1
---

## Votre atelier d’animation {#workspace}

CyTools_AnimStudio crée des animations de squelette à partir d’une description de
mouvement en anglais ou d’une vidéo avec une seule personne. Examinez le squelette,
modifiez le rythme et exportez en BVH, GLB animé ou JSON de mouvement portable.
L’interface utilise CyUI et Dear ImGui.

Commencez par [l’installation](doc:installation#first-launch), puis choisissez
[le texte vers animation](doc:text#generate) ou [la vidéo vers animation](doc:video#capture).
Les six préréglages procéduraux fonctionnent sans poids de modèle ; Kimodo fournit
la génération neuronale après installation de son moteur et des modèles autorisés.

```image
{"id":"player","src":"assets/player-fr.png","alt":"AnimStudio affiche une marche de squelette dans son lecteur d’animation.","controls":"minimal"}
```

## Un parcours concret {#workflow}

1. Choisissez un générateur et une entrée courte.
2. Réglez la durée, la graine et les périphériques de calcul, puis générez.
3. Examinez le résultat dans Lecteur d’animation, surtout les pieds et les rotations.
4. Découpez, changez la vitesse ou appliquez un miroir dans Modifier une animation.
   Adaptez au squelette cible avec une correspondance explicite.
5. Exportez et vérifiez le résultat sur le personnage final dans votre moteur de jeu.

Les sorties utilisent le mètre, Y vers le haut et des quaternions locaux XYZW.
Le GLB contient un aperçu des os animé ; ce n’est pas un personnage importé.
L’import FBX et l’import de personnages arbitraires avec skin ne sont pas fournis.
Les contacts et la torsion des os nécessitent une vérification.

## Trouver de l’aide {#help}

Appuyez sur F1 ou choisissez Aide (F1) pour la page courante. Options règle la
langue, le thème et la taille du texte. Ce manuel s’ouvre localement ; conservez
tout son dossier Documentation. La recherche et Ctrl+K permettent de trouver une
tâche. L’agrandissement des images reste dans le lecteur ; Échap le ferme.
Consultez [le dépannage](doc:troubleshooting#startup).
