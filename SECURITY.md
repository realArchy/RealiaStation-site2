# Sécurité et données — règles du dépôt

Ce dépôt est **public**. Il contient une architecture, des règles de sécurité
testables et des pages de site. Il ne contient **aucune donnée de sujet**, aucun
secret, aucun détail d'infrastructure privée.

## 1. Aucune donnée de personne

- **Pas de signal EMG, EEG, IMU ou vidéo d'une personne réelle**, y compris
  celui de l'auteur du projet. Un signal physiologique est une donnée de santé :
  il ne se publie pas dans un dépôt public, même anonymisé « à la main ».
- Les jeux de données livrés sont **simulés** et **étiquetés** comme tels
  (`nature = "simulateur"` dans le code, préfixe `sim-` dans les fichiers).
- Une séance réelle se publiera, si elle se publie, avec un consentement écrit,
  un jeu de données séparé et une revue avant diffusion — jamais par un commit
  dans ce dépôt.

## 2. Ce qui ne doit jamais entrer ici

| Interdit | Pourquoi |
|---|---|
| clés, jetons, mots de passe, fichiers `.env` | un secret poussé une fois est un secret perdu |
| adresses IP privées, noms d'hôtes, ports internes | carte du réseau offerte aux scanners |
| modèle exact de la machine, topologie du réseau privé | identification de la station et de son propriétaire |
| chemins de disques personnels (`/mnt/...`) | fuite de contexte, aucune valeur pour le lecteur |
| captures d'écran non relues | un coin d'écran suffit à divulguer un identifiant |

Le contrôle est automatique : `gitleaks` sur tout l'historique dans la CI, et
`tools/valider_donnees.py` sur les fichiers de données du site.

## 3. Règles de sécurité du code

- **Aucun modèle d'apprentissage dans la boucle de commande.** Le Système 1
  (acquisition, règles, actionnement) ne lit jamais un topic `think/`.
- **Un trou n'est pas un zéro.** Pendant le blanking FES, l'acquisition publie
  des `NaN` et un masque de validité à 0 — jamais des zéros, qui se liraient
  comme un silence musculaire.
- **Un arrêt ne se lève pas tout seul.** Le moniteur tient un verrou : `ARRETE`
  persiste jusqu'à `/safety/reset`, geste d'opérateur.
- **Un capteur muet n'est pas un capteur au repos.** Au-delà de 50 ms sans
  mesure, la valeur est ignorée et l'état passe en `DEGRADE`.
- **Le chemin matériel non écrit échoue franchement** (`NotImplementedError`),
  il ne simule jamais en silence.

## 4. Signaler un problème

Ouvrir une *issue* privée ou écrire au mainteneur. Ne pas ouvrir d'issue publique
pour un secret exposé : le signaler d'abord, tourner la clé ensuite.
