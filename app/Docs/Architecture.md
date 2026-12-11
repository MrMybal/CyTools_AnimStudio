# Architecture

Depuis 0.13.0, le client optionnel [CyModelHub](ModelHub.md) est intégré en C++ MIT dans
la bibliothèque native, avec bindings Python fins et service externe. Le runtime ne charge
pas les poids : le handler passe le chemin partagé validé à son propre moteur. Les tâches
possèdent leurs entrées/résultats temporaires, jamais les installations partagées de modèles.

Depuis 0.14.0, la synchronisation des modèles locaux est un service de cycle de vie du
runtime : détection/enregistrement en arrière-plan au démarrage, une exécution simultanée
par service, arrêt coopératif avant libération du stockage. Une détection ignorant l'arrêt
conserve la propriété du runtime avec Busy. Aucun accès au Hub n'est déclenché par un import.

```text
Façade ImGui du Tool / CLI / JSONL / HTTP / MCP
          |
      LocalClient -- contexte authentifié (Principal)
          |
       Runtime -- validation -- descripteurs JSON
          |
       Scheduler -- ResourceLedger -- mesures psutil / NVIDIA optionnel
          |
       Handler(context, parameters)
          |
       Python métier / ProcessWorker / adaptateur distant
```

## Choix initiaux

Le SDK de référence utilise Python >= 3.11 pour les wrappers et workers.
Le protocole JSON ne contient aucun type Python sérialisé ni dépendance UI.
`jsonschema` valide Draft 2020-12 ; `psutil` fournit les mesures système.
Les transports IA passent par CyMCPSDK C++ 0.7.5. Le paquet MCP Python 1.30.0
est uniquement un client de test. Les façades Python sont des bindings C ABI,
pas des serveurs de protocole. Voir NativeCommunication.md.
Les transports, contrats et cycles de vie restent séparés ; une capacité déclarée
ne constitue pas une capacité validée.

## Propriété et synchronisation

Chaque runtime possède son stockage SQLite, ses sessions, ses handlers, sa file,
son ledger et ses workers enregistrés. Il n'existe pas de singleton global.
Une Condition/RLock protège les mutations et un seul scheduler attribue les réservations.
Le code métier s'exécute hors du verrou. Un verrou SQLite exclusif distinct interdit
deux runtimes utilisant le même répertoire de données ; sa libération suit le processus.

Les handlers sont enregistrés avant start. Le serveur HTTP traite plusieurs requêtes
et partage ce même runtime. Les workers sont possédés explicitement et arrêtés sans
tuer tous les processus portant le même nom.

## Persistance

SQLite conserve clients (empreintes SHA256 de jetons aléatoires), sessions, métadonnées
de jobs et observations de ressources. Les fichiers restent dans les workspaces.
Au redémarrage, les jobs non terminaux deviennent Failed/Interrupted. Ils ne sont pas
relancés automatiquement : un effet externe pourrait sinon être exécuté deux fois.
Les réservations sont reconstruites vides ; les modèles persistants doivent être
réenregistrés par leurs adaptateurs. Les événements sont un buffer borné en mémoire.

Les opérations peuvent déclarer `exclusiveGroups`. Le scheduler compare leurs groupes
à ceux de tous les jobs dans `_running`, sous la même Condition que les réservations.
Aucun groupe n'est pris partiellement et aucune attente n'occupe un thread de handler.
L'entrée dans `_running` précède le lancement ; sa sortie suit l'exécution et le nettoyage,
y compris après une annulation. Cette coordination est locale au Runtime.

Les métriques du runtime sont copiées sous ce verrou ; les observations des adaptateurs
workers sont réalisées ensuite, afin de ne pas inverser leurs propres verrous avec celui
du scheduler. Un statut inconnu est signalé explicitement par `unknownWorkers`.


## Communication native 0.11.0

CLI / JSONL / HTTP / MCP / SDK natif -> CyMCPSDK C++ -> callback hôte authentifié
-> LocalClient interne -> runtime métier existant. Le validateur Draft 2020-12 reste
celui du runtime, appelé explicitement par le registre natif ; aucun mot-clé n’est supprimé.
Le C++ ne reçoit aucune identité depuis les paramètres métier. Les appels réseau,
le parsing CLI et le serveur MCP ne sont plus exécutés par Python.


## Profils MCP locaux — SDK 0.12.0

Lire [LocalAccess.md](LocalAccess.md). Depuis Core 0.14.2, le serveur boucle locale
publie son annonce de découverte via CyMCPSDK 0.7.5 au commit
`35d2d4fd85982d3d0ba278594e85fa37f325b4f2`. CyMCPHub reste chargé du scan des ports.
Free est le choix initial sans jeton sur 127.0.0.1, avec toutes les opérations
enregistrées et validation conservée. Migrer les choix absents vers Free ; garder
les profils explicites Local contrôlé, Jeton seul et Protégé. Ne pas augmenter les
droits des clients CLI/embarqués ou des identités protégées lors de cette migration.
Le profil HTTP est une décision de l’hôte et les paramètres métier ne choisissent
jamais cette identité ou ce profil. Tester lecture/écriture sans jeton et refus de
Protégé sans jeton, puis les parcours CLI/chat existants, sans workflow GitHub.

## Découverte à la demande depuis 0.15.0

Le registre direct conserve les noms et schémas historiques. Le registre
catégorisé réutilise les mêmes handlers, le même validateur et la même politique.
`ToolGateway` publie des résumés avant les schémas complets. Le registre de
ressources CyMCPSDK conserve les résultats filtrables et les associe au principal
du transport. Le mode JavaScript, actif par défaut si compilé, passe par ce même
registre et transmet le contexte d’annulation. Le scheduler et l’export des fichiers
restent dans le runtime métier. L’index expose les liens publics du Core par défaut
et accepte les liens du Tool configurés par l’hôte.
