# Alimentation des téléphones : sortir la batterie

*Premier défrichage, 25 novembre 2026. Recherche documentaire uniquement : rien n'a encore été testé par l'équipe.*

## Le problème

Un datacenter fait tourner les téléphones 24 h/24, branchés en permanence. Une vieille batterie lithium gardée pleine en continu vieillit vite et peut gonfler, ce qui crée un risque d'incendie. C'est la principale motivation de tous les projets trouvés pour faire tourner un téléphone sans sa batterie ([GreatScott!](https://yt.dorper.me/v/yt/7f8SliNGeDM), [Sandorex](https://sandorex.github.io/2021/10/powering-an-android-without-a-battery)).

## Pourquoi on ne peut pas juste retirer la batterie

Un téléphone ne se comporte pas comme un appareil branché sur secteur : il est conçu autour de sa batterie.

| Obstacle | Ce qui se passe | Source |
|---|---|---|
| **Détection de la batterie** | Le connecteur a souvent une 3ᵉ broche (thermistance de température). Sans la bonne résistance, le téléphone refuse de démarrer ou de fonctionner. | [Forum All About Circuits](https://forum.allaboutcircuits.com/threads/using-a-mobile-phone-without-battery-using-a-capacitor-and-a-resistor.170668/) (environ 7 kΩ mesurés sur une batterie) |
| **Électronique de la batterie (BMS, jauge)** | Sur les téléphones récents, la batterie contient une carte qui dialogue avec le téléphone. Brancher 5 V directement démarre le téléphone, mais il ne démarre pas complètement. | [Kédio, OnePlus 6T](https://blog.kedio.co/post/how-to-run-a-oneplus-6t-without-battery/) ; GreatScott! : le problème de jauge « est propre à chaque appareil » |
| **Pics de courant** | Le téléphone tire de forts courants par à-coups (radio, processeur). Un fil trop fin ou trop long fait chuter la tension et le téléphone s'éteint. | [Sandorex](https://sandorex.github.io/2021/10/powering-an-android-without-a-battery) |
| **Tension** | Une batterie lithium fournit environ 3,7 à 4,2 V, un chargeur USB 5 V. Il faut abaisser la tension ; une erreur de tension ou de polarité détruit le téléphone. | [ShadowPhone](https://www.shadowphone.io/blog/phone-farm-power-management-2026) |

Ce qu'il y a dans une batterie de téléphone, et ce que le téléphone attend d'elle :

```mermaid
flowchart LR
    subgraph BAT["Bloc batterie d'origine"]
        CELL["Cellule lithium<br/>3,7 à 4,2 V"] --- BMS["Carte de protection (BMS)<br/>et parfois jauge"]
        NTC["Thermistance<br/>(capteur de température)"]
    end
    BMS -->|"broches + et −<br/>courant"| PH["Téléphone"]
    NTC -->|"3ᵉ broche<br/>« la batterie est là et pas trop chaude »"| PH
    BMS -.->|"dialogue avec la jauge<br/>(téléphones récents)"| PH
```

Retirer la batterie supprime les trois liens d'un coup : le courant, la thermistance et le dialogue. Il faut donc les remplacer tous les trois.

Conséquence : **il n'existe pas de solution universelle**. Chaque modèle de téléphone demande sa propre adaptation.

## Les quatre approches possibles

| Approche | Principe | Avantages | Inconvénients | Exemples réels |
|---|---|---|---|---|
| **1. Batterie factice** | Un faux bloc batterie qui se glisse dans le logement et reçoit le courant d'une alimentation | Simple, réversible, sans soudure | Seulement pour les téléphones à **batterie amovible** ; un modèle de batterie factice par téléphone | Utilisé pour les tests en laboratoire ([brevet US10451686](https://patents.google.com/patent/US10451686)) |
| **2. Garder la carte de la batterie** | On retire les cellules lithium d'une batterie neuve et on garde sa carte de protection (BMS), qui « fait croire » au téléphone que la batterie est là. Le 5 V USB passe par une diode (MUR460) qui abaisse la tension. | Pas besoin de comprendre l'électronique interne du téléphone ; matériel peu cher | Une batterie à sacrifier par téléphone ; une diode est un abaissement grossier, pas régulé | **OnePlus 6T sous postmarketOS** ([Kédio](https://blog.kedio.co/post/how-to-run-a-oneplus-6t-without-battery/), [Hackaday 2024](https://hackaday.com/2024/12/09/smartphone-runs-home-server/)) ; aussi testé sur un Sony Xperia XA1, signalé sur un Galaxy S10e |
| **3. Alimentation directe régulée** | Un convertisseur abaisseur (*buck*) transforme le 5 V en 3,7-4,2 V, soudé sur les contacts batterie, avec un condensateur pour encaisser les pics et une résistance pour simuler la thermistance | Propre et stable ; c'est la voie « industrielle » | Soudure et réglage par modèle ; il faut trouver la bonne valeur de résistance | Pratiqué par les « fermes de téléphones » ([ShadowPhone](https://www.shadowphone.io/blog/phone-farm-power-management-2026), [Some3C](https://doc.some3c.com/user-guide/build-setup-mobile-farm-guide)) |
| **4. Garder la batterie, limiter la charge** | Le logiciel arrête la charge vers 40-60 % au lieu de 100 % | **Aucune électronique** ; la batterie sert d'onduleur en cas de coupure | La batterie reste (risque réduit mais pas nul) ; demande le contrôle du chargeur (root sous Android, ou Linux) | Xiaomi sous postmarketOS bloqué à 3,8 V, soit environ 40-50 % ([Hackaday 2026](https://hackaday.com/2026/02/01/limiting-battery-risk-on-repurposed-smartphones-with-postmarketos/), [méthode](https://github.com/bryansplace/PostmarketOS-limit-battery-voltage/blob/main/README.md)) |

Ordres de grandeur de consommation donnés par un fournisseur de fermes de téléphones, ⚠️ non vérifiés : 0,5-1 W au repos écran éteint, 3-5 W en activité, 8-15 W en charge ([ShadowPhone](https://www.shadowphone.io/blog/phone-farm-power-management-2026)).

### Schémas de principe

Schémas simplifiés pour comprendre l'idée, **pas des plans de câblage** : les valeurs exactes dépendent de chaque modèle.

**1. Batterie factice** : on remplace le bloc batterie par une pièce de même forme, reliée à une alimentation.

```mermaid
flowchart LR
    A["Alimentation<br/>3,7 à 4,2 V"] -->|"+ et −"| F["Batterie factice<br/>(même forme que la vraie)"]
    F -->|"contacts du logement"| PH["Téléphone"]
```

**2. Garder la carte de la batterie** : la carte BMS fait croire au téléphone que la batterie est là ; la diode fait tomber le 5 V vers une tension de batterie (≈ 5 V − 1 V ≈ 4 V, ⚠️ ordre de grandeur, la chute varie avec le courant). ⚠️ Schéma reconstitué à partir de la description du guide Kédio, dont le plan exact n'est donné qu'en image.

```mermaid
flowchart LR
    USB["Chargeur USB<br/>5 V"] --> D["Diode MUR460<br/>abaisse la tension"]
    D -->|"≈ 4 V"| BMS["Carte BMS d'une batterie<br/>(cellules lithium retirées)"]
    BMS -->|"connecteur d'origine<br/>+ / − / détection"| PH["Téléphone"]
```

**3. Alimentation directe régulée** : un convertisseur fournit une tension stable, un condensateur encaisse les pics de courant, et une résistance remplace la thermistance.

```mermaid
flowchart LR
    A["Alimentation<br/>5 V"] --> BUCK["Convertisseur abaisseur (buck)<br/>réglé vers 4 V"]
    BUCK -->|"+ et −"| PH["Téléphone<br/>(soudé sur les contacts batterie)"]
    C["Condensateur<br/>(en parallèle)"] -.->|"encaisse les pics"| PH
    R["Résistance<br/>(valeur propre au modèle)"] -->|"3ᵉ broche"| PH
```

**4. Limiter la charge** : rien ne change côté électronique ; c'est le logiciel qui dit au chargeur du téléphone de s'arrêter à mi-charge.

```mermaid
flowchart LR
    USB["Chargeur USB"] --> CH["Chargeur interne du téléphone<br/>stop vers 40 à 60 %<br/>(réglé par logiciel)"]
    CH --> BAT["Batterie gardée<br/>(sert de secours en cas de coupure)"]
    CH --> PH["Téléphone"]
```

## Le piège de la recharge (approches 1 à 3)

Le téléphone ne sait pas que sa « batterie » est en fait une alimentation. Dès qu'il reçoit du 5 V par son port USB, son chargeur interne essaie de la « recharger » et envoie du courant dans l'alimentation ([Sandorex](https://sandorex.github.io/2021/10/powering-an-android-without-a-battery)). Au mieux sans effet, au pire l'alimentation ou le chargeur s'abîment.

**Notre architecture est concernée** : les téléphones sont reliés à l'hôte en USB, et un câble USB normal apporte du 5 V.

```mermaid
flowchart LR
    H["Hôte<br/>(port USB : 5 V)"] -->|"câble USB normal<br/>5 V + données"| CH["Chargeur interne<br/>du téléphone"]
    CH -->|"« recharge » ⚠️"| A["Alimentation<br/>branchée sur les broches batterie"]
```

Pistes pour l'éviter, aucune n'est testée :

| Piste | Principe | Limite |
|---|---|---|
| **Câble USB sans le 5 V** | On coupe le fil 5 V du câble : le téléphone ne voit plus de chargeur | Risque de détection, voir ci-dessous |
| **Diode en sortie d'alimentation** | Le courant ne peut aller que de l'alimentation vers le téléphone | Protège l'alimentation, mais le chargeur continue d'essayer : comportement à tester |
| **Couper la charge par logiciel** | Le chargeur reçoit l'ordre de ne pas charger (Linux/Nura : `inhibit-charge` ; Android : root) | Dépend du modèle et du pilote |
| **Tromper la thermistance** | Une résistance qui fait croire à une batterie « trop froide » : les chargeurs refusent souvent de charger sous 0 °C | ⚠️ Hypothèse non sourcée ; le téléphone pourrait aussi alerter ou s'éteindre |

### Couper le 5 V du câble : ce que ça change

Avoir deux alimentations différentes de chaque côté n'est pas un problème en soi. Les signaux de données (D+, D−) sont mesurés par rapport à la **masse**, pas au 5 V. C'est déjà le cas des appareils USB qui ont leur propre bloc secteur, comme un disque dur externe.

| Fil du câble USB 2.0 | Rôle | Câble modifié |
|---|---|---|
| 5 V (VBUS) | Alimentation, et signal « je suis branché » | **Coupé** |
| GND | Masse commune, référence des signaux | **Gardé (indispensable)** |
| D+ / D− | Données | Gardés |

Deux problèmes restent possibles :

1. **La détection (principal obstacle).** La norme USB interdit à un appareil de s'annoncer sur les données s'il ne voit pas de 5 V. Sans 5 V, le téléphone risque de ne jamais apparaître sur l'hôte : pas d'adb, pas de modem USB. ⚠️ À tester en premier.
2. **Une différence de masse (moindre).** Si l'hôte et l'alimentation des téléphones sont branchés sur des prises éloignées, leurs masses peuvent légèrement différer, et un petit courant passe par le fil GND du câble. Tout brancher sur la même multiprise rend ce risque négligeable.

## Ce que la liste postmarketOS apporte

**postmarketOS s'appelle Nura depuis le 27 septembre 2026** (site : nura.eco). Le projet est le même, seul le nom change ([It's FOSS](https://itsfoss.com/news/postmarketos-nura-rebranding/), [LinuxFr](https://linuxfr.org/news/postmarketos-devient-nura)).

Pourquoi cette liste est utile pour la batterie :
- Sous Linux, **on contrôle le chargeur**. On peut limiter la tension de charge (approche 4) ou couper la charge (`charge_behaviour = inhibit-charge`, selon le pilote), ce qui est très difficile sous Android sans root.
- Les **deux exemples les plus aboutis** trouvés (OnePlus 6T sans batterie, Xiaomi à charge limitée) tournent sous postmarketOS. La communauté documente ce type de modification.

Ce qu'elle ne dit pas : elle n'indique pas si la batterie est amovible, ni comment le téléphone réagit sans batterie. Il faut le vérifier modèle par modèle.

### État de la liste au 25 novembre 2026

Comptage dans le dépôt des appareils ([pmaports](https://gitlab.nura.eco/nura/pmaports), dossier `device/`). Le wiki, protégé par un anti-robot, n'a pas pu être lu automatiquement.

| Catégorie | Signification | Nombre de paquets |
|---|---|---|
| Main | Support officiel, uniquement des noyaux génériques | Aucun paquet propre à un appareil |
| **Community** | Bon support, noyau proche du noyau officiel, maintenu | **38** (dont environ 15 téléphones, le reste étant des Chromebooks, tablettes et cartes) |
| Testing | Démarre, support minimal, peut être archivé sans préavis | 160 |
| Downstream | Ancien noyau du constructeur, étape transitoire | 19 |
| Archived | Plus maintenu | 457 |

La grande majorité des modèles sont en *testing* ou archivés : beaucoup de téléphones courants ne sont pas utilisables sous Linux natif. Pour eux, restent les approches 2 et 3 (électronique), ou la 4 si on arrive à contrôler la charge sous Android.

Téléphones de la catégorie *community*, identifiés par leur nom de code :

| Nom de code | Téléphone | Batterie amovible ? |
|---|---|---|
| `oneplus-enchilada` / `oneplus-fajita` | OnePlus 6 / 6T | Non (6T : déjà fait sans batterie, voir plus haut) |
| `xiaomi-beryllium` | Xiaomi Poco F1 | Non ⚠️ à vérifier |
| `google-sargo` / `google-bonito` | Google Pixel 3a / 3a XL | Non ⚠️ à vérifier |
| `fairphone-fp4` | Fairphone 4 | Oui ⚠️ de mémoire, à vérifier |
| `shift-axolotl` | SHIFT6mq | ⚠️ à vérifier |
| `samsung-starqltechn` | Samsung Galaxy S9 (variante chinoise) | Non ⚠️ à vérifier |
| `samsung-m0` | Samsung Galaxy S III | Oui ⚠️ de mémoire, à vérifier |
| `samsung-coreprimevelte` | Samsung Galaxy Core Prime | Oui ⚠️ de mémoire, à vérifier |
| `qcom-msm8953`, `qcom-sm7150` | Plusieurs téléphones à puce Snapdragon 625/450 et 730 (paquets génériques) | Selon le modèle |
| `pine64-pinephonepro`, `purism-librem5`, `nokia-n900` | Téléphones Linux de niche | Oui ⚠️ de mémoire ; peu probables en récupération |

## Proposition pour la suite

1. **Sans électronique, tout de suite** : limiter la charge (approche 4) sur un téléphone de test. C'est le gain de sécurité le plus rapide.
2. **Premier montage électronique** : reproduire l'approche 2 (carte de batterie + diode) ou 3 (convertisseur régulé) sur **un téléphone sacrifiable** d'un modèle courant. Mesurer : stabilité sur 24 h, tension sous charge, consommation en watts.
3. **Pour le datacenter** : viser une alimentation centrale en 5 V et un petit module par téléphone (convertisseur + condensateur + résistance de thermistance). Comme chaque modèle demande sa propre adaptation, **un parc limité à quelques modèles** rendrait cette solution beaucoup plus simple à industrialiser.

```mermaid
flowchart LR
    PSU["Alimentation centrale<br/>5 V"] --> M1["Module 1<br/>convertisseur + condensateur<br/>+ résistance"]
    PSU --> M2["Module 2"]
    PSU --> MN["Module N"]
    M1 --> T1["Téléphone 1<br/>sans batterie"]
    M2 --> T2["Téléphone 2<br/>sans batterie"]
    MN --> TN["Téléphone N<br/>sans batterie"]
```

⚠️ **Sécurité** : manipuler une batterie lithium (gonflée ou non) présente un risque d'incendie. La décharger complètement avant de la retirer, ne jamais la percer, et la déposer dans un point de collecte.
