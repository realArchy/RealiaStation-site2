"""Verrou d'arrêt et vieillissement des capteurs — écrits avant le correctif.

Trois défauts visés :

 1. un `ARRETE` durait le temps d'un cycle : la mesure redevenue bonne, la
    machine repartait sans qu'un opérateur l'ait décidé ;
 2. un IMU muet gardait sa dernière inclinaison pour toujours, et cette valeur
    périmée pouvait aussi bien maintenir un arrêt que le justifier ;
 3. un capteur muet n'était pas distingué d'un capteur au repos.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src" / "neuro_exo_nodes"))

from neuro_exo_nodes.safety_rules import (  # noqa: E402
    Mesures, Niveau, Seuils, Verrou, evaluer,
)


def test_arret_verrouille_jusqu_au_reset_operateur():
    verrou = Verrou()
    d1 = evaluer(Mesures(obstacle_m=0.1), verrou=verrou)
    assert d1.niveau is Niveau.ARRETE and d1.couper

    # la mesure redevient bonne : l'arrêt tient quand même
    d2 = evaluer(Mesures(obstacle_m=1.5), verrou=verrou)
    assert d2.niveau is Niveau.ARRETE, d2
    assert any(m.startswith("verrou") for m in d2.motifs), d2.motifs

    verrou.reset_operateur()
    d3 = evaluer(Mesures(obstacle_m=1.5), verrou=verrou)
    assert d3.niveau is Niveau.NOMINAL, d3


def test_imu_muet_ne_garde_pas_son_ancienne_inclinaison():
    s = Seuils()
    # angle de chute, mais mesure vieille de 200 ms : on ne l'utilise pas
    d = evaluer(Mesures(inclinaison_deg=80.0, age_inclinaison_s=0.2), s)
    assert d.niveau is Niveau.DEGRADE, d
    assert any("imu" in m for m in d.motifs), d.motifs


def test_obstacle_perime_ne_declenche_pas_l_arret():
    d = evaluer(Mesures(obstacle_m=0.1, age_obstacle_s=0.2))
    assert d.niveau is Niveau.DEGRADE, d
    assert any("obstacle" in m for m in d.motifs), d.motifs


def test_capteur_frais_reste_utilise():
    d = evaluer(Mesures(inclinaison_deg=80.0, age_inclinaison_s=0.0))
    assert d.niveau is Niveau.ARRETE and d.couper


def test_watchdog_reste_un_arret():
    d = evaluer(Mesures(age_dernier_cycle_s=0.2))
    assert d.niveau is Niveau.ARRETE and d.couper
