# Statut par composant — conçu, implémenté, testé

Trois colonnes, trois vérités différentes. Un composant « implémenté » n'est pas
un composant « testé » ; un composant « testé sur banc » n'a jamais vu un patient.

| Composant | Conçu | Implémenté | Testé banc | Ce qui manque |
|---|---|---|---|---|
| `safety_rules` (seuils, verrou, âges capteurs) | ✅ | ✅ | ✅ 14 tests | validation des seuils sur données réelles |
| `semg_reader` — routage des canaux | ✅ | ✅ | ✅ test de régression | — |
| `semg_reader` — blanking (NaN + masque) | ✅ | ✅ | ✅ | blanking piloté par le générateur FES réel |
| `semg_reader` — acquisition matérielle | ✅ | ❌ | ❌ | source MyoWare / ADS1299 (`NotImplementedError` assumé) |
| `harness_safety_monitor` — consolidation | ✅ | ✅ | ⚠️ logique testée, nœud non lancé sous ROS | banc ROS 2 avec topics réels |
| `harness_safety_monitor` — verrou `ARRETE` | ✅ | ✅ | ✅ | geste opérateur ergonomique (bouton physique) |
| `eeg_bridge` | ✅ | ⚠️ squelette | ❌ | matériel OpenBCI / ADS1299 |
| `intent_detector` | ✅ | ❌ | ❌ | emplacement vide, seuil à définir |
| `model_runner` | ✅ | ❌ | ❌ | **aucun modèle dans la boucle de commande** (choix) |
| Interfaces ROS 2 (`ROS2_INTERFACES.md`) | ✅ | ⚠️ partiel | ❌ | paquet `neuro_exo_msgs` (`EmgFrame`, `EmgEnvelope`) |
| Banc de latence logicielle | ✅ | ✅ | ✅ 2 000 cycles, 0,13 ms moyen | mesure externe, cœur isolé |
| Jumeau MuJoCo | ✅ | ❌ | ❌ | **MuJoCo non installé sur la station** — scène non écrite |
| Acquisition réelle (séance) | ✅ protocole | ❌ | ❌ | matériel + consentement — voir `PROTOCOLE_ACQUISITION.md` |
| Site (15 pages, 4 langues) | ✅ | ✅ | ✅ 13 pages × 4 langues × 2 tailles | contenus définitifs, liens de dons |
| Boutique / wishlist pilotées par JSON | ✅ | ✅ | ✅ | liens d'affiliation réels, comptes de soutien |

Légende : ✅ fait · ⚠️ partiel ou non exercé · ❌ absent.

## Les trois choses à ne pas confondre

1. **La logique de sécurité est testée** (14 tests, une milliseconde). Le
   **système complet ne l'est pas** : personne n'a encore fait tourner les nœuds
   sous ROS 2 avec de vrais topics.
2. **La chaîne logicielle tient la cadence** sur cette station (0,13 ms de calcul
   pour 10 ms de période), mais la **latence totale** — capteur, bus, actionneur —
   n'est pas mesurée.
3. **Il n'existe aucune donnée physiologique** dans ce dépôt, ni simulée
   présentée comme réelle. La première trace réelle est un événement daté, avec
   consentement, pas un fichier à fabriquer.
