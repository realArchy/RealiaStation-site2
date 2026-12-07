#!/usr/bin/env python3
"""Vérification du site en une commande — utilisée par la CI et par Anton.

Démarre `scripts/servir.py` sur un port libre, parcourt toutes les pages en
français à deux largeurs, et échoue si une seule chose ne va pas :

  · code HTTP autre que 200,
  · erreur de page (JavaScript),
  · débordement horizontal,
  · absence de la balise `noindex` (le site est un chantier),
  · lien interne mort.

    python tools/verifier_site.py
    python tools/verifier_site.py --langues fr,en,pt,zh
"""

import argparse
import sys
import pathlib
import socket
import subprocess
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

RACINE = pathlib.Path(__file__).resolve().parent.parent
#: La règle « noindex obligatoire » ne vaut que pendant le chantier. On lit le
#: drapeau réellement utilisé par le générateur, sinon le contrôle contredit le
#: site qu'il est censé vérifier (mesuré le 4/12 : 15 pages « noindex absent »).
def _indexation_ouverte() -> bool:
    try:
        src = (RACINE / "web" / "_source" / "generer.py").read_text(encoding="utf-8")
        for ligne in src.splitlines():
            if ligne.startswith("INDEXATION"):
                return "True" in ligne
    except OSError:
        pass
    return False


INDEXATION = _indexation_ouverte()

PAGES = ["index.html", "virtuel.html", "rexoia.html", "devkit.html", "realiastation.html",
         "lunagalaxie.html", "app.html", "meta-projet-social.html", "blueprint.html",
         "architecte.html", "avancement.html", "cabinet.html", "setup-wishlist.html",
         "boutique.html", "affiliations.html",
         "plan-du-site.html", "remerciements.html"]


def port_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--langues", default="fr")
    ap.add_argument("--tailles", default="1440x900,390x844")
    # sortie lisible par un poste (rapport structuré, cf. poste « Contrôle »)
    ap.add_argument("--json", action="store_true", help="rend le rapport en JSON sur stdout")
    a = ap.parse_args()

    port = port_libre()
    serveur = subprocess.Popen(
        [sys.executable, str(RACINE / "scripts" / "servir.py"), str(port)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    base = "http://127.0.0.1:%d/" % port
    for _ in range(50):
        try:
            urllib.request.urlopen(base + "index.html", timeout=1)
            break
        except Exception:
            time.sleep(0.1)

    langues = a.langues.split(",")
    tailles = [tuple(int(x) for x in t.split("x")) for t in a.tailles.split(",")]
    defauts = []
    echecs = []
    liens = set()

    def ajouter(fichier, langue, taille, texte):
        """une ligne lisible pour l'humain, une entrée structurée pour la machine"""
        defauts.append("%s %s %s : %s" % (fichier, langue, taille, texte))
        echecs.append({"page": fichier, "langue": langue, "taille": "%dx%d" % taille,
                       "defaut": texte})

    try:
        with sync_playwright() as p:
            nav = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
            for taille in tailles:
                for langue in langues:
                    ctx = nav.new_context(viewport={"width": taille[0], "height": taille[1]},
                                          is_mobile=taille[0] < 700, has_touch=taille[0] < 700)
                    ctx.add_init_script("localStorage.setItem('langue', '%s');" % langue)
                    page = ctx.new_page()
                    erreurs = []
                    page.on("pageerror", lambda e: erreurs.append(str(e)[:160]))
                    for fichier in PAGES:
                        erreurs.clear()
                        rep = page.goto(base + fichier, wait_until="networkidle", timeout=45000)
                        page.wait_for_timeout(1200)
                        infos = page.evaluate("""() => ({
                          debord: document.documentElement.scrollWidth - innerWidth,
                          robots: (document.querySelector('meta[name=robots]') || {}).content || '',
                          liens: [...document.querySelectorAll('a[href]')]
                                   .map(a => a.getAttribute('href'))
                                   .filter(h => h && !h.startsWith('#') && !h.startsWith('http')
                                                && !h.startsWith('mailto:') && !h.startsWith('tel:'))
                        })""")
                        liens.update(infos["liens"])
                        etat = rep.status if rep else 0
                        if etat != 200:
                            ajouter(fichier, langue, taille, "HTTP %s" % etat)
                        if erreurs:
                            ajouter(fichier, langue, taille, erreurs[0])
                        if infos["debord"] > 0:
                            ajouter(fichier, langue, taille, "débordement %d px" % infos["debord"])
                        if not INDEXATION and "noindex" not in infos["robots"]:
                            ajouter(fichier, langue, taille, "noindex absent")
                        if INDEXATION and "noindex" in infos["robots"]:
                            ajouter(fichier, langue, taille, "noindex encore present alors que le site est publie")
                    ctx.close()
            nav.close()

        # les liens se vérifient AVANT d'arrêter le serveur
        for h in sorted(liens):
            try:
                with urllib.request.urlopen(base + h.split("#")[0], timeout=3) as rep:
                    if rep.status != 200:
                        ajouter("lien-interne", "*", "0x0", "%s : HTTP %s" % (h, rep.status))
            except Exception as e:
                ajouter("lien-interne", "*", "0x0", "%s : %s" % (h, str(e)[:60]))
    finally:
        serveur.terminate()
        serveur.wait(timeout=5)

    if a.json:
        import json as _json
        _json.dump({
            "pages_mesurees": len(PAGES),
            "langues": langues,
            "tailles": ["%dx%d" % t for t in tailles],
            "echecs": echecs,
            "non_verifie": ["contraste non mesuré", "liens externes non testés"],
            "tronque": False,
            "incomplet": False,
        }, sys.stdout, ensure_ascii=False, indent=1)
        print()
        return 0 if not defauts else 1

    print("  %d page(s) × %d langue(s) × %d taille(s) · %d lien(s) interne(s)"
          % (len(PAGES), len(langues), len(tailles), len(liens)))
    if defauts:
        print("  DÉFAUTS :")
        for d in defauts:
            print("   ×", d)
        return 1
    print("  tout est vert")
    return 0


if __name__ == "__main__":
    sys.exit(main())
