# Veille R&D — YouTube, 7 décembre 2026

**Statut :** archive locale, **non publiée**. Aucun outil n'est installé, aucun port n'est touché, rien n'est déployé sur le site.
**Source :** `https://www.youtube.com/watch?v=QuMcMALeG8I`
**À rappeler :** la semaine prochaine, après la visite à l'Institut IIN-ELS.

Deux règles d'écriture pour ce fichier :
1. **Les chiffres de la vidéo ne sont pas des mesures.** Tout ce qui est annoncé (débits, scores, tailles) est marqué *annoncé* ; rien n'entre dans une proposition commerciale avant d'avoir été mesuré ici.
2. **Les liens génériques restent génériques.** Quand la veille n'a retenu que `https://github.com` ou `https://huggingface.co`, c'est écrit *lien à préciser* — je n'invente pas d'URL de dépôt.

---

## Vue d'ensemble

| # | Outil | Catégorie | Lien | Statut |
|---|---|---|---|---|
| 1 | Forma 3D | CAO déterministe (Rust) | à préciser | à tester |
| 2 | Qwen4-35B-A3B | LLM local (MoE) | à préciser | successeur de `:9098` |
| 3 | RustingStrata / Strata AI | moteur d'inférence (Rust) | à préciser | à tester sur `:9100` |
| 4 | Qwen4-35B-A3B Uncensored | LLM local (abliterated) | à préciser | à tester |
| 5 | VelvetVoice | TTS + clonage 3 s | à préciser | à tester |
| 6 | Haru 4B | speech-to-speech | `huggingface.co/higurashi-ai` | à tester |
| 7 | Molmo 3 | vision 3D | `allenai.org` | à tester |
| 8 | Holosoma Tracker | robotique (mouvements) | à préciser | à tester |
| 9 | Unlimited SVG | image → SVG | à préciser | à tester |
| 10 | BEN3 | détourage image/vidéo | `backgrounderase.com` | à tester |
| 11 | VisionPsy2 | VLM embarqué | à préciser | à tester |

---

## A. CAO & génération 3D — `Plans & Architecture`, `L'Îlot Intégré`

### 1. Forma 3D — moteur CAO déterministe en Rust

- **Ce que c'est :** moteur de CAO écrit en Rust, binaire de 1,7 Mo, pilotable par un agent (serveur MCP annoncé à 723 tokens).
- **Annoncé :** 17 ms par opération, sur CPU, zéro GPU.
- **Ce qu'il apporte :** vérification d'étanchéité (*watertight*) des STL/OBJ avant impression, contrôle des jeux mécaniques, plans 2D cotés, viewer 3D web.
- **Pourquoi ça compte ici :** remplacerait `bpy` (Blender piloté par script) pour les agents — Blender est lourd, lent à démarrer, et son API Python est un piège à contexte. Et il vérifie ce que Blender laisse passer : une pièce non étanche ne s'imprime pas.
- **Action prévue :** intégration avec Luan dans **RealiaDevKit** pour les boîtiers capteurs (BNO085, OpenBCI, LiDAR LD19) et les pièces imprimables de R'ExoIA.
- **Statut :** lien de dépôt à préciser avant tout essai.

---

## B. Moteurs d'inférence & LLM locaux — RTX 4080 SUPER 16 Go + 128 Go DDR5

### 2. Qwen4-35B-A3B (Alibaba, Apache 2.0)

- **Architecture :** MoE 256 experts, 3 B actifs par token, contexte 1 M.
- **Annoncé :** dépasse Qwen 125B Flash-Next en code (61,8 DeepSWE) ; 27,4 tok/s sur un mini-PC 65 W **sans GPU**.
- **Rôle prévu :** successeur du planificateur `:9098` (Qwen3.6-35B-A3B).
- **Statut :** modèle réel, GGUF Unsloth existant. Les chiffres restent à mesurer ici.
- **Rappel :** la contrainte n'est pas le modèle, c'est la carte — 16 Go de VRAM, et l'Engram se déporte en RAM ou sur SSD.

### 3. RustingStrata / Strata AI — moteur d'inférence en Rust

- **Ce que c'est :** moteur pur Rust exposant des endpoints compatibles OpenAI et Anthropic.
- **Annoncé :** +75 % face à `llama.cpp` sur Qwen4-35B-A3B (133 tok/s sur un GPU 12 Go), par répartition dynamique GPU / RAM / SSD et MTP natif.
- **Précautions, à respecter à la lettre :**
  - **Poids Unsloth GGUF uniquement** (3 bits ou 4 bits). Le pack « Strata Compact » 2,13 bits **boucle** — ne pas l'utiliser.
  - **Désactiver `--tail-skip`** pour le code.
  - **Tester sur un port dédié `:9100`** avant de toucher à `:9098`.
- **Statut :** lien de dépôt à préciser. Aucun essai sans ces trois précautions.

### 4. Qwen4-35B-A3B Uncensored (Atomic Chat)

- **Ce que c'est :** variante *abliterated* en GGUF (23–35 Go), Apache 2.0, tournant en `llama.cpp`.
- **Annoncé :** 0 refus sur 20 prompts sensibles, 88 % de réponses identiques à l'original.
- **Usage visé :** audits de sécurité défensifs, sans faux refus qui font perdre un tour entier.
- **Statut :** à tester hors production.

---

## C. Voix, audio & accessibilité mains-libres — tétraplégie C6-C7, LunaGalaxie

### 5. VelvetVoice — TTS et clonage vocal (3 s d'échantillon)

- **Taille :** 151 Mo à 280 Mo selon la variante.
- **Annoncé :** plus rapide que le temps réel **sur CPU pur**, 0 VRAM.
- **Pourquoi ça compte ici :** un TTS qui ne prend pas la carte graphique peut tourner sur le portique R'ExoIA, ou dans LunaGalaxie, sans disputer la VRAM aux modèles.
- **Note :** le TTS actuel est cassé (binaire `crispasr` absent, code 127) — ticket MCO ouvert. VelvetVoice est un candidat de remplacement, pas un doublon.
- **Statut :** lien à préciser.

### 6. Haru 4B — speech-to-speech temps réel

- **Ce que c'est :** modèle vocal bidirectionnel, interruptible en pleine phrase.
- **Usage visé :** pilotage vocal mains-libres du poste de dev — une option d'accessibilité, pas un gadget.
- **Statut :** `huggingface.co/higurashi-ai`, à tester.

---

## D. Vision 3D & robotique — capteurs et cinématique

### 7. Molmo 3 (Allen Institute, 4B et 8B)

- **Ce que c'est :** compréhension spatiale 3D, estimation de profondeur et de distances, points d'interaction.
- **Usage visé :** tourne en local sur la 4080 SUPER, en complément du LiDAR LD19 et du radar RD-03D — la couche qui dit « où est le sol, où est l'obstacle ».
- **Statut :** `allenai.org`, à tester.

### 8. Holosoma Tracker (Amazon FAR)

- **Ce que c'est :** modèle open-source (code + checkpoints) pour reproduire des mouvements de référence en temps réel.
- **Usage visé :** trajectoires de marche de référence pour la cinématique R'ExoIA — le chaînon qui manquait pour débloquer MuJoCo (bloqué faute de cinématique chiffrée).
- **Statut :** lien à préciser.

---

## E. Outils annexes légers — web & documentation

### 9. Unlimited SVG — image vers SVG éditable

- **Poids annoncé :** moins de 7 Go.
- **Usage visé :** schémas techniques de `rexoia.org` en vectoriel éditable (les schémas actuels sont en HTML/CSS).
- **Statut :** lien à préciser.

### 10. BEN3 — détourage image et vidéo (MIT)

- **Poids annoncé :** moins de 500 Mo.
- **Usage visé :** visuels du site et des vidéos, sans passer par un service en ligne.
- **Statut :** `backgrounderase.com`, MIT, à tester.

### 11. VisionPsy2 — VLM embarqué (Apache 2.0)

- **Poids annoncé :** moins de 1,7 Go.
- **Usage visé :** analyse d'image sur cible mobile ou embarquée, sans GPU — à rapprocher du poste Contrôle Visuel (SmolVLM2) déjà documenté.
- **Statut :** lien à préciser.

---

## Ordre de test proposé (quand la semaine s'ouvre)

```
  1  Forma 3D          le plus petit risque, effet immédiat sur les boîtiers
  2  VelvetVoice       CPU pur, aucune VRAM, remplace un TTS cassé
  3  VisionPsy2/BEN3   légers, hors production
  4  Molmo 3           consomme la carte, à faire quand rien ne tourne
  5  Qwen4 + Strata    le seul couple qui touche VRAM et RAM : en dernier,
                       sur :9100, jamais sur :9098 en service
```

## Ce que ce fichier ne dit pas

Il ne dit pas que ces outils fonctionnent ici. Il dit qu'ils existent, ce qu'ils promettent, et dans quel ordre les essayer sans casser la pile en service. Les débits, les scores et les tailles sont ceux de la vidéo du 7 décembre : à revérifier par la mesure avant d'en tirer un argument.
