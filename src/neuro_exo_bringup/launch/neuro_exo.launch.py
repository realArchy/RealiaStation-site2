"""Lancement Système 1 en simulation, sans matériel.

Aucun nœud du Système 2 ici : à ses débuts, le Système 1 doit pouvoir tourner
seul, sur un banc, sans réseau et sans GPU.

Les seuils, la fréquence d'acquisition et la fenêtre d'enveloppe vivent dans
`config/neuro_exo.yaml` : aucune valeur de sécurité n'est écrite en dur dans le
code d'un nœud.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    config = os.path.join(
        get_package_share_directory("neuro_exo_bringup"), "config", "neuro_exo.yaml"
    )

    return LaunchDescription([
        Node(
            package="neuro_exo_nodes",
            executable="semg_reader",
            name="semg_reader",
            parameters=[config, {"canaux": 4, "simulation": True}],
        ),
        Node(
            package="neuro_exo_nodes",
            executable="eeg_bridge",
            name="eeg_bridge",
            parameters=[config, {"canaux": 8, "simulation": True}],
        ),
        Node(
            package="neuro_exo_nodes",
            executable="harness_safety_monitor",
            name="harness_safety_monitor",
            parameters=[config],
        ),
    ])
