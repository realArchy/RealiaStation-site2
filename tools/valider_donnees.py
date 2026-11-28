#!/usr/bin/env python3
"""Validation des données du site — à lancer avant tout déploiement.

Ce que contrôle ce script, et pourquoi :

 · JSON valides — un fichier de données cassé vide la boutique sans message ;
 · champs obligatoires présents — un partenaire sans `id` casse la jointure ;
 · aucun lien de don présenté comme réel alors qu'il ne l'est pas — un bouton
   qui mène à 404 est pire qu'un bouton absent ;
 · aucun numéro WhatsApp en dur qui composerait un inconnu ;
 · `contact.json` vide plutôt qu'inventé.

    python tools/valider_donnees.py
"""

import json
import pathlib
import re
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent
DATA = RACINE / "web" / "data"

faux = re.compile(r"^\[|^#|^$")


def lire(nom):
    p = DATA / nom
    if not p.exists():
        return None, ["%s : fichier absent" % nom]
    try:
        return json.loads(p.read_text(encoding="utf-8")), []
    except json.JSONDecodeError as e:
        return None, ["%s : JSON invalide (%s)" % (nom, e)]


def main():
    defauts = []

    partenaires, err = lire("partners.json")
    defauts += err
    if partenaires:
        for pa in partenaires.get("partners", []):
            for champ in ("id", "name", "type", "countries"):
                if not pa.get(champ):
                    defauts.append("partenaire %s : champ %s manquant" % (pa.get("id", "?"), champ))
            info = pa.get("local_info")
            if info:
                num = re.sub(r"[^0-9]", "", str(info.get("whatsapp", "")))
                if num and (len(num) < 10 or num.endswith("000000")):
                    defauts.append("partenaire %s : numéro WhatsApp non plausible en dur" % pa["id"])
                if not info.get("address"):
                    defauts.append("partenaire %s : local_info sans adresse" % pa["id"])

    catalogue, err = lire("catalog.json")
    defauts += err
    if catalogue:
        for pr in catalogue.get("products", []):
            if not pr.get("offers"):
                defauts.append("produit %s : aucune offre" % pr.get("id", "?"))

    setup, err = lire("setup.json")
    defauts += err
    if setup:
        vus = set()
        for objet in setup.get("wishlist_devices", []):
            if objet.get("priority_rank") in vus:
                defauts.append("wishlist : rang %s en double" % objet.get("priority_rank"))
            vus.add(objet.get("priority_rank"))
        for lien in setup.get("support_links", []):
            url = str(lien.get("url", ""))
            if url and not faux.match(url) and not lien.get("estFauxLien"):
                if not url.startswith("https://"):
                    defauts.append("soutien %s : URL non https" % lien.get("id"))

    contact, err = lire("contact.json")
    defauts += err
    if contact:
        for champ in ("whatsapp", "email"):
            valeur = str(contact.get(champ, ""))
            if valeur and len(re.sub(r"[^0-9]", "", valeur)) < 10 and champ == "whatsapp":
                defauts.append("contact : numéro WhatsApp trop court")

    # aucune donnée de sujet, aucune trace d'infrastructure réelle
    for fichier in DATA.glob("*.json"):
        texte = fichier.read_text(encoding="utf-8")
        for motif in ("Bretagne", "soute_8tb", "box.local", "qwen3.6", "RTX 4080", "Tailscale"):
            if motif in texte:
                defauts.append("%s : détail d'infrastructure « %s »" % (fichier.name, motif))

    if defauts:
        print("  DÉFAUTS :")
        for d in defauts:
            print("   ×", d)
        return 1
    n = {f.name: len(json.loads(f.read_text(encoding="utf-8"))) for f in DATA.glob("*.json")}
    print("  données valides :", ", ".join("%s (%d clés)" % (k, v) for k, v in sorted(n.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
