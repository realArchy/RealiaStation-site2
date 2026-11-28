"""Tests de la chaîne d'acquisition sEMG — écrits avant le correctif.

Le premier test reproduit le défaut mesuré : une trame 4×16 dont le canal 3
vaut 100 et les autres 0 sortait en [0, 0, 0, 0], parce que la trame était
aplatie en une seule liste avant d'entrer dans l'enveloppe (les quatre premiers
échantillons du canal 0 seulement étaient lus).
"""

import math
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src" / "neuro_exo_nodes"))

from neuro_exo_nodes.semg_reader_node import (  # noqa: E402
    Envelope, SimulateurEmg, SourceMaterielleNonImplementee, construire_sortie,
    periode_et_taille, source_depuis_parametre,
)


def trame_4x16(canal_actif=3, valeur=100.0):
    trames = [[0.0] * 16 for _ in range(4)]
    trames[canal_actif] = [valeur] * 16
    return trames


def test_routage_par_canal():
    """Trame 4×16, canal 3 = 100, les autres 0 → [0, 0, 0, 100]."""
    env = Envelope(canaux=4, frequence_hz=1000, fenetre_ms=20)
    sortie = env.pousser_paquets(trame_4x16())
    assert [round(v, 3) for v in sortie] == [0.0, 0.0, 0.0, 100.0], sortie


def test_routage_ne_melange_pas_les_canaux():
    trames = [[float(i + 1)] * 16 for i in range(4)]
    env = Envelope(canaux=4, frequence_hz=1000, fenetre_ms=20)
    sortie = env.pousser_paquets(trames)
    assert [round(v, 3) for v in sortie] == [1.0, 2.0, 3.0, 4.0], sortie


def test_fenetre_bornee_a_20ms():
    """20 ms à 1000 Hz = 20 échantillons ; à 500 Hz = 10."""
    assert Envelope(canaux=4, frequence_hz=1000, fenetre_ms=20).fenetre == 20
    assert Envelope(canaux=4, frequence_hz=500, fenetre_ms=20).fenetre == 10
    # une fenêtre demandée plus longue que 20 ms est refusée : la latence du
    # modèle en aval se paie en millisecondes, pas en confort
    assert Envelope(canaux=4, frequence_hz=1000, fenetre_ms=50).fenetre == 20


def test_blanking_publie_un_trou_pas_un_zero():
    """Pendant le blanking : NaN + masque de validité à 0, jamais 0.0."""
    env = Envelope(canaux=4, frequence_hz=1000, fenetre_ms=20)
    env.pousser_paquets(trame_4x16())
    valeurs, valides = construire_sortie(env.valeur(), canaux=4, blanking=True)
    assert all(math.isnan(v) for v in valeurs), valeurs
    assert valides == [0, 0, 0, 0]

    valeurs, valides = construire_sortie(env.valeur(), canaux=4, blanking=False)
    assert valides == [1, 1, 1, 1]
    assert not any(math.isnan(v) for v in valeurs)


def test_source_materielle_refusee_honnetement():
    """`simulation=False` ne doit pas simuler en silence."""
    with pytest.raises(SourceMaterielleNonImplementee):
        source_depuis_parametre(simulation=False, canaux=4)
    source = source_depuis_parametre(simulation=True, canaux=4)
    assert isinstance(source, SimulateurEmg)


def test_periode_et_taille_de_paquet():
    """La cadence de publication commande le timer ET le nombre d'échantillons."""
    periode, taille = periode_et_taille(frequence_hz=1000, cadence_hz=100)
    assert round(periode, 6) == 0.01
    assert taille == 10                      # 1000 / 100
    periode, taille = periode_et_taille(frequence_hz=2000, cadence_hz=100)
    assert round(periode, 6) == 0.01
    assert taille == 20
    with pytest.raises(ValueError):
        periode_et_taille(frequence_hz=0, cadence_hz=100)
