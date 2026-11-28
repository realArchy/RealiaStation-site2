"""Nœud d'acquisition sEMG — Système 1.

Ce nœud fait quatre choses, dans cet ordre, et rien d'autre :

 1. lit des trames brutes (simulateur aujourd'hui ; matériel : non implémenté,
    et il le dit),
 2. calcule une enveloppe RMS par canal, sur une fenêtre bornée à 20 ms,
 3. publie un masque de validité pendant le blanking FES — des NaN, jamais des
    zéros,
 4. publie à la cadence demandée, sans jamais bloquer sur le réseau.

Ce qu'il ne fait PAS : filtrer finement, estimer une intention, décider quoi que
ce soit. Un capteur qui décide est un capteur qu'on ne peut plus déboguer.

Trois défauts corrigés ici, chacun avec son test (`tests/test_semg_reader.py`) :

 · **routage des canaux** — la trame 4×16 était aplatie en une seule liste avant
   d'entrer dans l'enveloppe : seuls les quatre premiers échantillons du canal 0
   étaient lus, et une trame dont le canal 3 valait 100 sortait en [0,0,0,0].
 · **blanking menteur** — les échantillons saturés par la stimulation étaient
   publiés à 0.0, c'est-à-dire comme une mesure de silence musculaire. Un modèle
   en aval apprenait le bruit de stimulation. Ils sortent maintenant en NaN avec
   un masque de validité à 0 : l'aval distingue « trou » de « mesure ».
 · **cadence ignorée** — `frequence_hz` était déclaré puis jamais lu, le timer
   restait à 10 ms et chaque cycle consommait 16 échantillons quelle que soit la
   fréquence réelle. La période du timer et la taille du paquet découlent
   maintenant du paramètre (`periode_et_taille`).

Latence assumée : une fenêtre RMS de W millisecondes introduit un retard moyen
de W/2 et un retard maximal de W. À 20 ms, cela reste sous la barre qu'on s'est
fixée pour la boucle de commande ; au-delà, le modèle décide sur du passé.
"""
from __future__ import annotations

import math
import random

try:  # ROS 2 n'est pas nécessaire pour importer et tester le reste du module
    import rclpy
    from rclpy.node import Node
    from std_msgs.msg import Bool, Float32MultiArray, MultiArrayDimension
    _ROS = True
except Exception:  # pragma: no cover - environnement sans ROS
    _ROS = False

    class Node:  # substitut minimal, pour que le fichier reste lisible et testable
        def __init__(self, *_a, **_k):
            pass

        def get_logger(self):
            class _L:
                def info(self, *a):
                    print(*a)

                def warn(self, *a):
                    print("WARN", *a)

            return _L()

        def create_publisher(self, *_a, **_k):
            class _P:
                def publish(self, _m):
                    pass

            return _P()

        def create_subscription(self, *_a, **_k):
            return None

        def create_timer(self, *_a, **_k):
            return None

        def declare_parameter(self, *_a, **_k):
            return None

        def get_parameter(self, name):
            class _V:
                value = None

            return _V()


#: fenêtre maximale de l'enveloppe, en millisecondes — c'est la latence du modèle
FENETRE_MAX_MS = 20.0


class SourceMaterielleNonImplementee(NotImplementedError):
    """Le chemin matériel n'existe pas encore. Le dire vaut mieux que simuler."""


def _bornes_fenetre(frequence_hz: float, fenetre_ms: float) -> int:
    if frequence_hz <= 0:
        raise ValueError("frequence_hz doit être strictement positive")
    if fenetre_ms <= 0:
        raise ValueError("fenetre_ms doit être strictement positive")
    demandee = int(round(frequence_hz * fenetre_ms / 1000.0))
    plafond = max(1, int(round(frequence_hz * FENETRE_MAX_MS / 1000.0)))
    return max(1, min(demandee, plafond))


class Envelope:
    """Enveloppe RMS par canal, avec fenêtre glissante bornée.

    Chaque canal garde ses propres échantillons : une électrode décollée ne doit
    pas contaminer le calcul des autres, et une trame mal orientée ne doit pas
    mélanger deux muscles.
    """

    def __init__(self, canaux: int, frequence_hz: float = 1000.0, fenetre_ms: float = FENETRE_MAX_MS):
        self.canaux = int(canaux)
        self.frequence_hz = float(frequence_hz)
        self.fenetre = _bornes_fenetre(self.frequence_hz, fenetre_ms)
        self.tampons = [[] for _ in range(self.canaux)]

    def pousser_paquets(self, trames: list) -> list:
        """`trames` est indexé par canal : trames[canal][echantillon].

        C'est le seul format accepté. Aplatir la trame avant de l'envoyer est
        précisément le défaut qui a coûté un canal sur quatre.
        """
        if len(trames) < self.canaux:
            raise ValueError(f"{len(trames)} canal(aux) reçu(s), {self.canaux} attendu(s)")
        for canal in range(self.canaux):
            t = self.tampons[canal]
            t.extend(float(v) for v in trames[canal])
            if len(t) > self.fenetre:
                del t[: len(t) - self.fenetre]
        return self.valeur()

    def valeur(self) -> list:
        out = []
        for t in self.tampons:
            if not t:
                out.append(0.0)
                continue
            out.append(math.sqrt(sum(x * x for x in t) / len(t)))
        return out

    def qualite(self) -> list:
        """0..1 : une électrode qui ne bouge pas du tout est probablement décollée.

        Critère grossier assumé : une variance nulle sur une fenêtre pleine est
        plus souvent un défaut de contact qu'un muscle parfaitement au repos.
        """
        q = []
        for t in self.tampons:
            if len(t) < self.fenetre:
                q.append(1.0)  # pas encore assez de recul pour juger
                continue
            moyenne = sum(t) / len(t)
            var = sum((x - moyenne) ** 2 for x in t) / len(t)
            q.append(0.0 if var < 1e-9 else 1.0)
        return q


def construire_sortie(valeurs: list, canaux: int, blanking: bool) -> tuple:
    """Valeurs publiées + masque de validité (1 = mesuré, 0 = trou).

    Pendant le blanking FES, l'amplificateur sature : la mesure n'existe pas.
    Publier 0.0 reviendrait à annoncer un muscle au repos.
    """
    if blanking:
        return [float("nan")] * canaux, [0] * canaux
    return [float(v) for v in valeurs], [1] * canaux


def periode_et_taille(frequence_hz: float, cadence_hz: float) -> tuple:
    """Période du timer et nombre d'échantillons à consommer par cycle."""
    if frequence_hz <= 0 or cadence_hz <= 0:
        raise ValueError("frequence_hz et cadence_hz doivent être strictement positifs")
    taille = int(round(frequence_hz / cadence_hz))
    if taille < 1:
        raise ValueError("la cadence de publication dépasse la fréquence d'acquisition")
    return 1.0 / cadence_hz, taille


class SimulateurEmg:
    """Source de remplacement : bruit + bouffées périodiques.

    Sert à faire tourner la chaîne complète (topic → enregistrement → jumeau)
    sans matériel. Ce n'est pas un modèle physiologique et ça ne prétend pas
    l'être : c'est un générateur de signal plausible pour tester le transport.
    """

    #: marque lisible dans les journaux et les jeux de données
    nature = "simulateur"

    def __init__(self, canaux: int = 4, graine: int = 0):
        self.canaux = canaux
        self.rng = random.Random(graine)
        self.t = 0

    def lire(self, n: int = 16) -> list:
        self.t += 1
        bouffee = 1.0 if (self.t % 300) < 40 else 0.05
        return [[self.rng.gauss(0.0, 20.0) * bouffee for _ in range(n)]
                for _ in range(self.canaux)]


def source_depuis_parametre(simulation: bool, canaux: int) -> object:
    """Choisit la source, ou refuse franchement.

    `simulation=False` signifie « je veux le vrai signal ». Tant que la chaîne
    matérielle n'est pas écrite, on lève une exception explicite : une
    simulation silencieuse produirait des données étiquetées « réelles ».
    """
    if simulation:
        return SimulateurEmg(canaux)
    raise SourceMaterielleNonImplementee(
        "acquisition matérielle (MyoWare / ADS1299) non implémentée : "
        "lancer avec simulation:=true, ou implémenter la source et son test"
    )


class SemgReaderNode(Node):
    def __init__(self):
        super().__init__("semg_reader")
        self.declare_parameter("canaux", 4)
        self.declare_parameter("frequence_hz", 1000)
        self.declare_parameter("cadence_hz", 100)
        self.declare_parameter("fenetre_ms", FENETRE_MAX_MS)
        self.declare_parameter("simulation", True)

        self.canaux = int(self.get_parameter("canaux").value or 4)
        self.frequence = float(self.get_parameter("frequence_hz").value or 1000.0)
        self.cadence = float(self.get_parameter("cadence_hz").value or 100.0)
        self.fenetre_ms = float(self.get_parameter("fenetre_ms").value or FENETRE_MAX_MS)
        self.simulation = bool(self.get_parameter("simulation").value)

        self.blanking = False
        self.enveloppe = Envelope(self.canaux, self.frequence, self.fenetre_ms)
        self.source = source_depuis_parametre(self.simulation, self.canaux)
        self.periode, self.taille_paquet = periode_et_taille(self.frequence, self.cadence)

        self.pub = self.create_publisher(Float32MultiArray, "/neuro_exo/sense/emg_envelope", 3)
        self.pub_valide = self.create_publisher(Float32MultiArray, "/neuro_exo/sense/emg_valid", 3)
        self.create_subscription(Bool, "/neuro_exo/sense/emg_blanking", self._sur_blanking, 10)
        self.create_timer(self.periode, self._cycle)

        self.get_logger().info(
            f"semg_reader demarre ({self.canaux} canaux, {self.frequence:.0f} Hz, "
            f"paquet {self.taille_paquet}, fenetre {self.enveloppe.fenetre} ech., "
            f"source={self.source.nature})"
        )

    def _sur_blanking(self, msg) -> None:
        self.blanking = bool(msg.data)

    def _cycle(self) -> None:
        trames = self.source.lire(self.taille_paquet)
        env = self.enveloppe.pousser_paquets(trames)
        valeurs, valides = construire_sortie(env, self.canaux, self.blanking)

        msg = Float32MultiArray()
        msg.layout.dim = [MultiArrayDimension(label="canal", size=len(valeurs), stride=len(valeurs))]
        msg.data = valeurs
        self.pub.publish(msg)

        msg_v = Float32MultiArray()
        msg_v.layout.dim = [MultiArrayDimension(label="canal", size=len(valides), stride=len(valides))]
        msg_v.data = [float(v) for v in valides]
        self.pub_valide.publish(msg_v)


def main() -> None:
    if not _ROS:
        print("rclpy absent : nœud non démarré (import et tests restent possibles)")
        return
    rclpy.init()
    noeud = SemgReaderNode()
    try:
        rclpy.spin(noeud)
    except KeyboardInterrupt:
        pass
    finally:
        noeud.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
