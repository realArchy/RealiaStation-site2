# Banc logiciel sEMG → sécurité

Mesure du **temps de calcul** d'un cycle complet de la chaîne logicielle, à la
cadence nominale. Aucune donnée physiologique : la source est le simulateur, et
le fichier de sortie le dit dans son nom (`-simule.csv`) et dans sa première
ligne.

## Rejouer en une commande

```
python benchmarks/banc_semg.py                 # 3 000 cycles ≈ 30 s
python benchmarks/banc_semg.py --cycles 500
```

Sortie : les statistiques à l'écran, plus un CSV ligne par ligne dans
`benchmarks/resultats/`.

## Résultats du 28/11/2026 (station, 2 000 cycles)

| mesure | valeur |
|---|---|
| cycle nominal | 10,00 ms (100 Hz) |
| temps de calcul moyen | **0,127 ms** |
| médiane | 0,124 ms |
| p95 | 0,220 ms |
| maximum | 0,441 ms |
| écart-type | 0,063 ms |
| marge moyenne sur la période | 9,873 ms |
| cycles en retard | **0 / 2 000** |
| machine | x86_64 · Python 3.13.2 |

## Ce que ces chiffres disent — et ne disent pas

Ils disent : le calcul de l'enveloppe, du masque de validité et des règles de
sécurité occupe **1,3 %** de la période de 10 ms. La marge est confortable, et
aucun cycle n'a été livré en retard sur 2 000.

Ils ne disent pas : la latence totale de la chaîne. Il manque le capteur, le bus
et l'actionneur. Et **Python n'est pas temps réel** : la gigue d'ordonnancement
du système d'exploitation s'ajoute au temps de calcul et ne se mesure pas depuis
l'intérieur du processus. « 0 cycle en retard » signifie « le processus s'est
rendormi à temps 2 000 fois », pas « garanti à la microseconde ».

Un banc sur cible réelle (timer haute résolution, cœur isolé, mesure externe)
reste à faire — il est en tête de la liste des prochaines étapes.

## Étiquetage

Tout fichier produit ici est **simulé**. Aucun résultat de ce dossier ne peut
être présenté comme une mesure sur une personne : `docs/PROTOCOLE_ACQUISITION.md`
décrit ce qu'il faudra pour qu'une trace réelle existe, et son emplacement reste
vide jusque-là.
