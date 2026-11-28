#!/usr/bin/env python3
"""Banc logiciel sEMG → sécurité : latence et gigue, sans matériel.

Ce que ce banc mesure : le **temps de calcul** d'un cycle complet de la chaîne
logicielle — enveloppe par canal, masque de validité, règles de sécurité — à la
cadence nominale de 100 Hz, sur la station.

Ce qu'il ne mesure pas : la latence du capteur, celle du bus, ni celle de
l'actionneur. Un chiffre honnête vaut mieux qu'une latence totale inventée.

Aucune donnée physiologique : la source est le simulateur, et le fichier de
sortie le dit dans son nom et dans sa première colonne.

    python benchmarks/banc_semg.py                 # 3 000 cycles (~30 s)
    python benchmarks/banc_semg.py --cycles 500
    python benchmarks/banc_semg.py --csv resultats/banc.csv
"""

import argparse
import csv
import pathlib
import platform
import statistics
import sys
import time

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src" / "neuro_exo_nodes"))

from neuro_exo_nodes.safety_rules import Mesures, Verrou, evaluer  # noqa: E402
from neuro_exo_nodes.semg_reader_node import (  # noqa: E402
    Envelope, SimulateurEmg, construire_sortie, periode_et_taille,
)

CADENCE = 100.0
FREQUENCE = 1000.0
FENETRE_MS = 20.0
CANAUX = 4


def percentile(valeurs, p):
    if not valeurs:
        return 0.0
    tri = sorted(valeurs)
    k = (len(tri) - 1) * p / 100.0
    bas, haut = int(k), min(int(k) + 1, len(tri) - 1)
    return tri[bas] + (tri[haut] - tri[bas]) * (k - bas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycles", type=int, default=3000)
    ap.add_argument("--csv", default=str(RACINE / "benchmarks" / "resultats" / "banc-semg-simule.csv"))
    a = ap.parse_args()

    periode, taille = periode_et_taille(FREQUENCE, CADENCE)
    enveloppe = Envelope(CANAUX, FREQUENCE, FENETRE_MS)
    source = SimulateurEmg(CANAUX)
    verrou = Verrou()

    mesures_cycle = []
    debordements = 0
    t0 = time.perf_counter()
    prochain = t0

    for n in range(a.cycles):
        debut = time.perf_counter()

        trames = source.lire(taille)
        env = enveloppe.pousser_paquets(trames)
        blanking = (n % 500) >= 480                      # 20 cycles aveugles sur 500
        valeurs, valides = construire_sortie(env, CANAUX, blanking)
        d = evaluer(Mesures(age_dernier_cycle_s=0.0), verrou=verrou)

        fin = time.perf_counter()
        duree = (fin - debut) * 1000.0
        mesures_cycle.append((n, duree, d.niveau.name, blanking, sum(valides)))

        # le cycle a-t-il tenu sa période ?
        prochain += periode
        retard = prochain - time.perf_counter()
        if retard > 0:
            time.sleep(retard)
        else:
            debordements += 1

    total = time.perf_counter() - t0
    durees = [m[1] for m in mesures_cycle]
    cible = periode * 1000.0

    sortie = pathlib.Path(a.csv)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with sortie.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["# source", "simulateur", "canaux", CANAUX, "frequence_hz", FREQUENCE,
                    "cadence_hz", CADENCE, "fenetre_ms", FENETRE_MS])
        w.writerow(["cycle", "duree_calcul_ms", "niveau_securite", "blanking", "canaux_valides"])
        for ligne in mesures_cycle:
            w.writerow(ligne)

    print("  cycle nominal           %.2f ms (%.0f Hz)" % (cible, CADENCE))
    print("  temps de calcul moyen   %.3f ms" % statistics.mean(durees))
    print("  médiane                 %.3f ms" % statistics.median(durees))
    print("  p95                     %.3f ms" % percentile(durees, 95))
    print("  maximum                 %.3f ms" % max(durees))
    print("  écart-type              %.3f ms" % statistics.pstdev(durees))
    print("  marge moyenne           %.3f ms (nominal - calcul)" % (cible - statistics.mean(durees)))
    print("  cycles en retard        %d / %d (%.2f %%)" % (debordements, a.cycles,
                                                          100.0 * debordements / a.cycles))
    print("  durée totale            %.1f s pour %d cycles" % (total, a.cycles))
    print("  machine                 %s · Python %s" % (platform.machine(), platform.python_version()))
    print("  CSV                     %s" % sortie)
    print()
    print("  À lire avant d'exploiter ces chiffres : Python n'est pas temps réel.")
    print("  Le temps de calcul moyen est la seule partie maîtrisée ici ; la gigue")
    print("  d'ordonnancement du système d'exploitation s'y ajoute et ne se mesure")
    print("  pas depuis l'intérieur du processus. Un banc sur cible réelle (timer")
    print("  haute résolution, CPU isolé) reste à faire — voir docs/STATUT_COMPOSANTS.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
