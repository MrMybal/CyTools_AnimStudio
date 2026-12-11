---
id: settings
title: Options et mises à jour
section: Guide utilisateur
description: Enregistrer les configurations, choisir la langue et gérer les mises à jour.
parent: overview
order: 6
sourceRevision: 1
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

Dans Mises à jour, indiquez `MrMybal/CyTools_AnimStudio` comme dépôt de l’application.
La vérification automatique est facultative. Vérifier les mises à jour lit les
métadonnées des versions applicatives publiées. Un commit de sources n’est pas
une mise à jour installable. Sans fichiers de version compatibles, aucune mise
à jour ne peut être préparée.

Télécharger et préparer la mise à jour vérifie plateforme, identité, ABI,
dépendances, taille et SHA-256 avant de préparer un ZIP limité à app.
L’activation a lieu au prochain lancement. Les données et l’application précédente
sont conservées. Restaurer la version précédente prépare le retour au redémarrage.
Les fichiers Windows ne peuvent pas mettre à jour Linux.

Une modification des dépendances exige un environnement privé compatible plutôt
que le remplacement de l’environnement actif. Conservez séparément les exports
souhaités avant de changer de version.
