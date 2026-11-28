# Protocole d'acquisition — première séance réelle

Ce document décrit **comment** une trace réelle sera acquise, horodatée,
documentée et publiée. Il ne contient **aucune donnée** : l'emplacement de la
trace réelle reste vide, et le restera jusqu'à ce qu'Anton soit devant le
matériel, avec un consentement écrit.

## 1. Ce qui sera enregistré

Une séance = un dossier `data/sessions/<date>/` (hors dépôt public), contenant :

| fichier | contenu | format |
|---|---|---|
| `emg.parquet` | canaux × échantillons, µV, horodatage du premier échantillon | colonnes : `t_ns` (uint64), `canal` (str), `uv` (float32), `valide` (bool) |
| `meta.yaml` | fréquence réelle, gain, électrodes (emplacement, référence), firmware | YAML |
| `protocole.md` | exercice demandé, consignes, durée, ordre des essais | Markdown |
| `consentement.md` | texte signé, portée de la publication, droit de retrait | Markdown, hors dépôt |
| `notes.md` | incidents, électrodes décollées, douleurs, arrêts | Markdown |

Règles de forme :

- **`valide` par échantillon**, jamais par fichier : une salve FES coupe la fin
  d'un paquet sans invalider son début ;
- **horodatage du premier échantillon** du paquet, pas de la fin ;
- **unités explicites** (`uv`), jamais normalisées sans le dire ;
- aucun fichier de séance ne porte de nom de personne : la date suffit.

## 2. Déroulé de la séance

1. **Vérification à vide** : électrodes posées, aucune stimulation, 60 s
   d'enregistrement. Sert de témoin de bruit et de contact.
2. **Contractions volontaires** guidées : 5 × 3 s par muscle, 10 s de repos.
3. **Série avec stimulation** (si le module FES est validé) : blanking actif,
   vérification que les échantillons invalides sortent bien en `NaN`.
4. **Arrêt** : contact matériel, verrou `ARRETE`, reset opérateur consigné.

À chaque étape : noter l'heure, l'état de sécurité affiché, et tout écart.

## 3. Ce qui doit être vrai avant de publier

- [ ] consentement écrit, portée explicite (recherche / communication / dépôt) ;
- [ ] séance relue par Anton avant tout partage, y compris les métadonnées ;
- [ ] aucun identifiant : ni nom de fichier, ni chemin, ni machine ;
- [ ] la mention **« données réelles »** n'apparaît que si les quatre points
      ci-dessus sont cochés ; sinon le jeu reste étiqueté `simulateur` ;
- [ ] le jeu de données vit dans un dépôt séparé, jamais dans celui du code.

## 4. Emplacement de la trace réelle — **VIDE**

```
data/sessions/            ← rien ici pour l'instant
```

Il n'y a **aucune** trace réelle dans ce dépôt, et aucune ne sera fabriquée pour
remplir la place. Le premier vrai fichier arrivera après la séance, avec son
consentement, son protocole et ses notes.
