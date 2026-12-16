---
id: settings
title: Options et mises à jour
section: Guide utilisateur
description: Enregistrer les configurations, choisir la langue et gérer les mises à jour.
parent: overview
order: 6
sourceRevision: 2
---



## Apparence et configurations {#recipes}

Options conserve la langue anglais/français, le thème et la taille du texte et
affiche les licences par composant. Enregistrez la configuration de génération
courante en JSON versionné, puis rechargez-la pour restaurer l’opération et le
formulaire. Le chargement ne lance aucun traitement. L’enregistrement automatique
facultatif conserve les réglages lors de la soumission d’une génération.
Les configurations excluent identifiants et poids ; les chemins de modèles
référencés doivent exister sur la machine destinataire. Le choix des périphériques
fait partie de la configuration.

Le Python privé reste propre à cette application. Emplacement de cache et
installation partagée persistante des modèles sont des réglages distincts.
Changer de stockage ne déplace pas les modèles, ne remplace pas les bibliothèques
CUDA de PyTorch et ne modifie pas le pilote système.

## Mises à jour de l’application {#updates}

Les builds de release utilisent le moteur CyInstaller livré avec cette copie.
Dans Mises à jour, choisissez Ouvrir la fenêtre de mise à jour CyInstaller.
Vous pouvez continuer à travailler en lisant la version proposée et choisir
Plus tard. Enregistrez votre travail lorsque vous acceptez une mise à jour et que
le gestionnaire demande la fermeture normale de l’application. Le gestionnaire
vérifie et remplace les fichiers, conserve les données et gère le retour arrière ;
conservez _cyinstall intact.

Le dépôt est privé. Ses téléchargements exigent un compte GitHub autorisé ; le
moteur de mise à jour en ligne CyInstaller fait des requêtes anonymes et ne peut
pas utiliser les fichiers privés. Utilisez l’installateur hors ligne ou le portable
depuis la page de release. Aucun identifiant d’éditeur n’est stocké dans
l’application. Les mises à jour en ligne nécessitent des fichiers de version
accessibles sans connexion GitHub.

CyInstallerUpdate utilise le même moteur local. Chaque copie portable conserve
son état et ses données. La fenêtre de maintenance propose un retour arrière
lorsqu’une ancienne version existe. Conservez les exports souhaités avant de
changer de version.
