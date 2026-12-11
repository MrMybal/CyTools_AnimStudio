---
id: editing
title: Examiner, modifier et exporter
section: Guide utilisateur
description: Contrôler la lecture, ajuster une animation et l’adapter à un squelette cible.
parent: overview
order: 5
sourceRevision: 1
---

## Examiner la lecture {#playback}

Lecteur d’animation ouvre automatiquement les générations terminées. Ouvrir une
animation accepte aussi un JSON de mouvement existant. Utilisez lecture/pause,
position, vitesse et boucle. Glissez pour orbiter, utilisez la molette pour zoomer
et le bouton du milieu pour déplacer la vue. La caméra libre utilise WASD/flèches ;
F cadre le squelette. Maillage 3D inspecte les os exportés avec des réglages de
scène et d’éclairage ; cette inspection séparée du maillage est statique.

## Modifier et adapter {#edit}

Modifier une animation accepte un JSON de mouvement ou un BVH. Choisissez début/fin,
vitesse, images/s de sortie, miroir, lissage et raccord de boucle. Le raccord
interpole les extrémités ; il ne résout pas les contacts des pieds. Fin = 0 conserve
la suite de la source.

Adapter au squelette accepte une animation source, un JSON de squelette cible,
une correspondance d’articulations et une échelle. Associez explicitement les
articulations cibles et sources ; l’adaptation géométrique des directions n’est
pas un solveur universel de personnage. Le JSON cible décrit `names`, `parents`
et `offsets`, comme le squelette d’un JSON de mouvement. Le parent de la racine
est -1 ; les parents précèdent leurs enfants. La correspondance associe le nom
cible au nom source. Les unités BVH
entrantes sont interprétées en mètres : utilisez une échelle de 0,01 pour une
source créée en centimètres.

Vérifiez torsion, correspondances manquantes, échelle et contacts sur le personnage
final. L’import FBX et l’import de personnages arbitraires GLB/GLTF avec skin ne sont pas pris en charge.

## Exporter le résultat {#export}

Choisissez Exporter tous les résultats après traitement. Le lot contient
animation.motion.json, animation.bvh, animation.glb et report.json. Le JSON portable
conserve la hiérarchie, les échantillons, les images/s et les quaternions locaux XYZW.
Le BVH utilise des rotations intrinsèques ZXY. Le GLB contient l’animation et un
aperçu des os avec pondération, pas un personnage de jeu fini. Vérifiez axes et
unités dans le logiciel de destination.

Les sessions autonomes conservent leurs tâches. Les tâches IA sont temporaires :
exportez les résultats souhaités avant leur clôture. Consultez
[l’automatisation](doc:automation#lifecycle).
