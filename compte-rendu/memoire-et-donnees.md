# Datacenter smartphones — mémoire et données

*Compte rendu du 9 décembre 2026. Réflexion d'architecture : rien n'a encore été testé.*

## Le problème

- **La mémoire de stockage est soudée** (eMMC ou UFS) : impossible de la remplacer.
- **Elle s'use à chaque écriture**, comme un SSD, mais elle est prévue pour un téléphone, pas pour un serveur qui écrit en continu. Un téléphone de récupération a déjà consommé une partie de sa durée de vie, sans qu'on sache laquelle.
- **Si elle lâche, le téléphone est perdu** : tout ce qui sert à démarrer est dessus.
- **La mémoire vive est limitée** : environ 2 Go sur un Galaxy A5 2016 ⚠️ (selon le modèle). Le POC est rassurant : PyNode utilise environ 86 Mo.

## Où mettre les données

| Option | Avantages | Inconvénients |
|---|---|---|
| Mémoire interne seule | Aucun matériel en plus | Petite, s'use, perdue avec le téléphone |
| Carte microSD par téléphone | Pas chère, remplaçable | ⚠️ Souvent moins endurante que la mémoire interne, et lente |
| Disque USB par téléphone | Capacité | Le seul port USB sert déjà au lien avec l'hôte ; un disque et une alimentation par téléphone |
| **SSD dans l'hôte** | Un disque par unité, remplaçable, facile à sauvegarder | L'hôte devient aussi le point de défaillance des données |
| Stockage central (disques durs) | Gros volume pas cher, redondance possible | Un équipement de plus |

**Proposition : les données sont sur l'hôte**, sur SSD pour les données actives, avec éventuellement un stockage central en disques durs pour les sauvegardes. **Les téléphones ne stockent rien d'important** : la mémoire interne ne garde que le système et l'application. Elle écrit peu, donc dure plus longtemps, et si un téléphone meurt, on le remplace sans perte.

Le téléphone n'accède jamais au disque directement : tout passe par le câble USB, via adb.

## Deux façons de travailler

### Solution 1 : le téléphone va chercher les données

Le téléphone fait tourner une application complète, par exemple un site Django, et se connecte à la base de données de l'hôte via `adb reverse`.

```mermaid
flowchart LR
    C["Clients"] -->|"requête"| H["Hôte<br/>load balancer"]
    H -->|"adb forward"| T["Téléphone<br/>application complète"]
    T -->|"adb reverse<br/>requêtes SQL"| DB["Base de données<br/>sur l'hôte (SSD)"]
```

| Avantages | Inconvénients |
|---|---|
| N'importe quelle application web existante tourne telle quelle | Le téléphone détient le mot de passe de la base et peut la joindre |
| Adapté à l'hébergement de sites et d'API | Beaucoup d'allers-retours avec la base sur le lien USB |

### Solution 2 : l'hôte distribue le travail

L'hôte garde les données et une file de tâches. Il envoie à chaque téléphone **une tâche avec les données nécessaires** ; le téléphone calcule, renvoie le résultat et ne garde rien. C'est le principe des systèmes de file de tâches (Celery) ou du calcul distribué (BOINC).

```mermaid
flowchart LR
    DB["Données<br/>sur l'hôte (SSD)"] --- H["Hôte<br/>file de tâches"]
    H -->|"tâche + données"| T1["Téléphone 1<br/>calcule"]
    H -->|"tâche + données"| T2["Téléphone 2<br/>calcule"]
    T1 -->|"résultat"| H
    T2 -->|"résultat"| H
```

| Avantages | Inconvénients |
|---|---|
| Le téléphone n'a aucun accès aux données | L'hôte doit savoir quelles données accompagnent chaque tâche |
| Presque aucune écriture sur la mémoire interne | Adapté au calcul découpable (traitement par lots, conversions), pas à un site web classique |
| Si un téléphone meurt en pleine tâche, l'hôte la redonne à un autre | Les données transitent par l'USB : il faut des tâches avec peu de données et beaucoup de calcul |

## La sécurité

Les vieux téléphones ne reçoivent plus de correctifs de sécurité. Si un attaquant entre par l'application (une faille dans le code du site, ou simplement un client malveillant qui fait tourner son propre code), il peut plus facilement prendre le contrôle du téléphone entier. Ce qu'il récupère dépend de ce qu'il y a dessus :

- **Solution 1** : le mot de passe de la base, et donc les données qu'il ouvre.
- **Solution 2** : seulement la tâche en cours.

La solution 1 reste acceptable pour l'hébergement web avec deux règles :
1. **un compte de base de données par site**, qui n'accède qu'à sa base (pratique standard des hébergeurs) ;
2. **un client par téléphone** : isoler chaque client sur sa propre machine coûte cher avec des serveurs classiques, presque rien avec des téléphones de récupération. C'est aussi un argument commercial (matériel dédié par client).

## Ce que le POC apporte déjà

Les deux solutions s'appuient sur ce qui existe ([poc-network](../poc/poc-network/README.md)) :

| Existant | Rôle |
|---|---|
| PyNode (Python sur le téléphone, sans root, démarrage automatique) | Fait tourner l'application (solution 1) ou le code de calcul (solution 2) |
| Serveur web du téléphone sur le port 8080 | Reçoit les requêtes (solution 1) ou les tâches, via une route `/task` à ajouter (solution 2) |
| `push-app.sh` | Déploie le code sur tous les téléphones d'un coup |
| `lb.py` (répartition et contrôle de santé) | Base du distributeur de tâches (solution 2) |

## Conclusion

Les deux solutions ne s'excluent pas : elles correspondent à deux cas d'usage.

- **Hébergement web** → solution 1, avec une base cloisonnée par client et un client par téléphone.
- **Calcul** → solution 2, la plus sûre et la plus économe pour la mémoire des téléphones.

Dans les deux cas, les données restent sur l'hôte et les téléphones sont remplaçables.

À valider :
- prototyper la solution 2 (route `/task` dans PyNode, distributeur de tâches sur l'hôte) ;
- tester `adb reverse` avec une base PostgreSQL sur l'hôte pour la solution 1 (⚠️ le pilote `psycopg2` doit être compilable par Chaquopy) ;
- mesurer le débit réel du lien USB pour savoir quelle taille de données une tâche peut transporter.
