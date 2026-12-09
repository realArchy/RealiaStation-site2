"""Génère les dix pages — mise en page en split-screen.

Chaque section de contenu est une grille à deux colonnes : le texte d'un côté,
le visuel de l'autre, en alternance. Aucune section n'empile « tout le texte
puis toutes les images ».

Le français est écrit dans le HTML (lisible sans JavaScript, indexable) ;
l'anglais, le portugais et le chinois sont dans traductions.js.
"""
from __future__ import annotations

import json
import pathlib
import random
import re
import sys
import time

RACINE = pathlib.Path(__file__).resolve().parent.parent  # …/web
sys.path.insert(0, str(RACINE / "_source"))

from contenu_1 import ACCUEIL, NAV, ORIENT, MERCI_MEMBRES  # noqa: E402
from contenu_affil import AFFIL  # noqa: E402
from contenu_2 import PAGES  # noqa: E402
from contenu_3 import BLUEPRINT  # noqa: E402
from contenu_4 import SOCIAL_PLUS  # noqa: E402

PAGES["blueprint"] = BLUEPRINT
PAGES["social"].update(SOCIAL_PLUS)

FR = "fr"

#: False tant que le site est en chantier : les pages portent noindex.
#: À passer à True le jour de la mise en ligne, en même temps qu'on supprime
#: web/robots.txt.
INDEXATION = True

#: URL publique utilisée par sitemap.xml. À remplacer par le domaine définitif
#: le jour de la mise en ligne — un sitemap qui pointe vers workers.dev fait
#: indexer workers.dev.
SITE_URL = "https://rexoia.org"

#: Jeton de vérification Google Search Console (fourni par Anton le 5 décembre).
#: Il prouve à Google que nous contrôlons le domaine — sans lui, pas de sitemap
#: ni d'inspection d'URL dans la console.
GOOGLE_VERIF = "AvWQUGPi87AVMatkCNO-wkn7MnaHYBqRoWxTJFS_KZg"

#: incrémenté à chaque génération — sert de cache-buster
VERSION = time.strftime("%Y%m%d%H%M")


def ecrire_robots() -> pathlib.Path:
    """robots.txt ouvert : le site est publié, on autorise l'indexation.

    On garde en revanche les robots des modèles de langage en refus — c'est une
    décision éditoriale, pas un oubli : le contenu est pour les humains.
    """
    contenu = f"""User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml

# Robots des modèles de langage : ni entraînement, ni citation.
User-agent: GPTBot
Disallow: /
User-agent: OAI-SearchBot
Disallow: /
User-agent: ChatGPT-User
Disallow: /
User-agent: ClaudeBot
Disallow: /
User-agent: Claude-Web
Disallow: /
User-agent: Google-Extended
Disallow: /
User-agent: CCBot
Disallow: /
User-agent: PerplexityBot
Disallow: /
User-agent: Bytespider
Disallow: /
User-agent: Amazonbot
Disallow: /
User-agent: Applebot-Extended
Disallow: /
User-agent: Meta-ExternalAgent
Disallow: /
"""
    chemin = RACINE / "robots.txt"
    chemin.write_text(contenu, encoding="utf-8")
    return chemin


def ecrire_sitemap(fichiers: list[str]) -> pathlib.Path:
    """Écrit web/sitemap.xml — seulement quand le site est indexable.

    Un sitemap publié sur un site en noindex ne sert à rien et donne une fausse
    impression de préparatif : on ne l'écrit que si INDEXATION est vrai.
    """
    jour = time.strftime("%Y-%m-%d")
    lignes = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for f in fichiers:
        url = SITE_URL.rstrip("/") + "/" + ("" if f == "index.html" else f[:-5])
        prio = "1.0" if f == "index.html" else "0.8"
        lignes += ["  <url>",
                   f"    <loc>{url}</loc>",
                   f"    <lastmod>{jour}</lastmod>",
                   "    <changefreq>monthly</changefreq>",
                   f"    <priority>{prio}</priority>",
                   "  </url>"]
    lignes.append("</urlset>")
    chemin = RACINE / "sitemap.xml"
    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return chemin

ORDRE = [
    ("index", "index.html", "luna-01-aventure"),
    ("virtuel", "virtuel.html", "luna-02-virtuel"),
    ("neuroexo", "rexoia.html", "luna-03-neuroexo"),
    ("devkit", "devkit.html", "luna-04-devkit"),
    ("realia", "realiastation.html", "luna-05-realiastation"),
    ("luna", "lunagalaxie.html", "luna-06-ghostsheller"),
    ("app", "app.html", "luna-13-app"),
    ("social", "meta-projet-social.html", "luna-07-ilot-ong"),
    ("blueprint", "blueprint.html", "luna-11-blueprint"),
    ("archi", "architecte.html", "luna-08-architecte"),
    ("avanc", "avancement.html", "luna-08-architecte"),
    ("cabinet", "cabinet.html", "luna-12-cabinet"),
    ("wish", "setup-wishlist.html", "luna-09-wishlist"),
    ("boutique", "boutique.html", "luna-10-noel"),
    ("plan", "plan-du-site.html", "luna-01-aventure"),
    ("merci", "remerciements.html", "luna-08-architecte"),
]

TOUS = {**NAV, **ACCUEIL, **AFFIL}
for _p in PAGES.values():
    for _k, _v in _p.items():
        if isinstance(_v, dict) and "fr" in _v:
            TOUS[f"{_p['cle']}.{_k}"] = _v
for _f, _cle, _t, _d in ORIENT:
    TOUS[_cle] = _t
    TOUS[_cle.replace(".carte", ".descr")] = _d


def t(cle: str) -> str:
    return TOUS[cle][FR]


def e(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------------------
# Fragments communs
# ---------------------------------------------------------------------------
def nav(page: str) -> str:
    idx = [p[0] for p in ORDRE].index(page)
    cles = ("accueil", "virtuel", "neuroexo", "devkit", "realia",
            "luna", "app", "social", "blueprint", "archi", "avancement", "cabinet",
            "wishlist", "boutique")
    liens = []
    # Le rail suivait l'ordre du récit : treize entrées à plat, illisibles
    # comme navigation. Mêmes trois groupes que le menu mobile.
    groupes_rail = (
        ("menu.eco", ("accueil", "virtuel", "neuroexo", "devkit", "realia", "blueprint")),
        ("menu.univers", ("luna", "app", "social", "archi", "avancement")),
        ("menu.services", ("cabinet", "menu.reexp", "wishlist", "boutique")),
    )
    par_cle = {cle: f for cle, (_pid, f, _a) in zip(cles, ORDRE)}
    rang_par_fichier = {p[1]: k for k, p in enumerate(ORDRE)}
    liens = []
    for titre_cle, entrees in groupes_rail:
      items = []
      for cle in entrees:
        if cle == "menu.reexp":
          items.append('      <a href="boutique.html#reexpedition">'
                       f'<span>{t("menu.reexp")}</span></a>')
          continue
        f = par_cle[cle]
        courant = ' aria-current="page"' if rang_par_fichier[f] == idx else ""
        items.append(f'      <a href="{f}"{courant}><span>{t("nav." + cle)}</span></a>')
      liens.append('      <div class="rail-groupe">\n'
                   f'      <p class="rail-titre">{t(titre_cle)}</p>\n'
                   + "\n".join(items) + '\n      </div>')
    station = "".join(
        ('<span class="lettre lettre-or">%s</span>' % c) if i == 0
        else ('<span class="lettre">%s</span>' % c)
        for i, c in enumerate("RealiaStation"))

    # --- menu mobile : trois groupes, dans l'ordre du récit ---------------- #
    groupes = (
        ("menu.eco", (("accueil", "index.html"), ("virtuel", "virtuel.html"),
                      ("neuroexo", "rexoia.html"), ("devkit", "devkit.html"),
                      ("realia", "realiastation.html"), ("blueprint", "blueprint.html"))),
        ("menu.univers", (("luna", "lunagalaxie.html"), ("app", "app.html"),
                          ("social", "meta-projet-social.html"), ("archi", "architecte.html"),
                          ("avancement", "avancement.html"))),
        ("menu.services", (("cabinet", "cabinet.html"),
                           ("menu.reexp", "boutique.html#reexpedition"),
                           ("wishlist", "setup-wishlist.html"),
                           ("boutique", "boutique.html"))),
    )
    blocs = []
    for titre_cle, entrees in groupes:
        items = "".join(
            f'          <a href="{href}">{t("nav." + cle) if cle != "menu.reexp" else t("menu.reexp")}</a>\n'
            for cle, href in entrees)
        blocs.append(f"""      <div class="menu-groupe">
        <p class="menu-titre">{t(titre_cle)}</p>
{items}      </div>""")
    blocs.append(f"""      <div class="menu-groupe menu-langues">
        <p class="menu-titre">{t('menu.langue')}</p>
        <div class="langues" role="group" aria-label="Langue">
          <button type="button" data-lang="fr" aria-pressed="true" aria-label="Français" title="Français"><span class="drapeau">🇫🇷</span></button>
          <button type="button" data-lang="pt" aria-pressed="false" aria-label="Português (Brasil)" title="Português (Brasil)"><span class="drapeau">🇧🇷</span></button>
          <button type="button" data-lang="en" aria-pressed="false" aria-label="English" title="English"><span class="drapeau">🇬🇧</span></button>
          <button type="button" data-lang="zh" aria-pressed="false" aria-label="中文" title="中文"><span class="drapeau">🇨🇳</span></button>
        </div>
      </div>""")
    menu_mobile = "\n".join(blocs)

    return f"""<header class="entete">
    <nav class="nav">
    <div class="nav-haut">
      <a href="index.html" class="marque" aria-label="R'ExoIA — accueil">
        <span class="marque-pastille">R</span>
        <span class="marque-bloc">
          <span class="marque-texte">R'Exo<span>IA</span></span>
          <span class="marque-sous">{t('commun.par')} <span class="marque-station" data-decoupe="lettres">{station}</span></span>
        </span>
      </a>
      <div class="nav-centre">
        <div class="langues" role="group" aria-label="Langue">
          <button type="button" data-lang="fr" aria-pressed="true" aria-label="Français" title="Français"><span class="drapeau">🇫🇷</span></button>
          <button type="button" data-lang="pt" aria-pressed="false" aria-label="Português (Brasil)" title="Português (Brasil)"><span class="drapeau">🇧🇷</span></button>
        </div>
        <div class="langues" role="group" aria-label="Language">
          <button type="button" data-lang="en" aria-pressed="false" aria-label="English" title="English"><span class="drapeau">🇬🇧</span></button>
          <button type="button" data-lang="zh" aria-pressed="false" aria-label="中文" title="中文"><span class="drapeau">🇨🇳</span></button>
        </div>
      </div>
      <div class="themes" role="group" aria-label="Thème d'affichage">
        <button type="button" data-theme-choix="clair" aria-pressed="true"
                aria-label="Thème clair" title="Thème clair">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"
               stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/>
            <path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.1 5.1l1.6 1.6M17.3 17.3l1.6 1.6M18.9 5.1l-1.6 1.6M6.7 17.3l-1.6 1.6"/></svg>
        </button>
        <button type="button" data-theme-choix="sombre" aria-pressed="false"
                aria-label="Thème sombre" title="Thème sombre">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"
               stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M20.5 14.3A8.6 8.6 0 0 1 9.7 3.5a8.6 8.6 0 1 0 10.8 10.8Z"/></svg>
        </button>
      </div>
      <a href="index.html#financer" class="bouton">{t('commun.soutenir')}</a>
      <button type="button" class="burger" id="burger" aria-expanded="false" aria-controls="menu-mobile"
              aria-label="{t('menu.ouvrir')}">
        <span></span><span></span><span></span>
      </button>
    </div>
    </nav>

    </header>

<nav class="rail" aria-label="Pages">
{chr(10).join(liens)}
</nav>

<div class="menu-voile" id="menu-voile" hidden></div>
<div class="menu-mobile" id="menu-mobile" hidden aria-hidden="true">
{menu_mobile}
  <div class="themes themes-menu" role="group" aria-label="Thème d'affichage">
    <button type="button" data-theme-choix="clair" aria-pressed="true" aria-label="Thème clair">☀ Clair</button>
    <button type="button" data-theme-choix="sombre" aria-pressed="false" aria-label="Thème sombre">☾ Sombre</button>
  </div>
  <a href="index.html#financer" class="menu-soutenir">{t('commun.soutenir')}</a>
</div>"""


def pied(extra: str = "") -> str:
    return f"""<footer class="pied">
  <div class="pied-corps">
    <p style="margin:0"><strong style="color:#fff">R'EXOIA</strong> — <span data-t="commun.nonmed">{t('commun.nonmed')}</span></p>
    <div style="display:flex; gap:1.1rem; flex-wrap:wrap">
      <a href="setup-wishlist.html" data-t="nav.wishlist">{t('nav.wishlist')}</a>
      <a href="boutique.html" data-t="nav.boutique">{t('nav.boutique')}</a>
      <a href="https://github.com/Realiastation/RealiaDevKit">GitHub</a>
      <a href="affiliations.html" style="opacity:.55">Affiliations</a>
      <a href="plan-du-site.html" data-t="plan.titre">{t('plan.titre')}</a>
      <a href="remerciements.html" data-t="merci.titre">{t('merci.titre')}</a>
    </div>
  </div>
  {extra}
</footer>"""


def scripts(particules: bool = False, page: str = "") -> str:
    scripts_page = {"boutique": "boutique.js", "wish": "setup-wishlist.js",
                    "virtuel": "impulsions.js"}
    boutique_js = (f'\n  <script src="{scripts_page[page]}?v={VERSION}" defer></script>'
                   if page in scripts_page else "")
    return f"""<script src="theme.js?v={VERSION}" defer></script>
  <script src="traductions.js?v={VERSION}" defer></script>
<script src="i18n.js?v={VERSION}" defer></script>
<script src="revele.js?v={VERSION}" defer></script>
<script src="tiroir.js?v={VERSION}" defer></script>
<script src="menu-mobile.js?v={VERSION}" defer></script>
<script src="diag.js?v={VERSION}" defer></script>
<script src="audio.js?v={VERSION}" defer></script>
<script type="module" src="systeme.js?v={VERSION}"></script>
  <script src="vendor/gsap.min.js?v={VERSION}"></script>
  <script src="ambiance.js?v={VERSION}" defer></script>
  <script src="impulsion.js?v={VERSION}" defer></script>
  <script src="devise-neon.js?v={VERSION}" defer></script>
  <script src="lumiere-scroll.js?v={VERSION}" defer></script>
  <script src="vendor/lenis.min.js?v={VERSION}" defer></script>
  <script src="defilement-doux.js?v={VERSION}" defer></script>{boutique_js}"""


def tete(titre: str, description: str, css_page: str = "", canonique: str = "") -> str:
    robots = ("" if INDEXATION else
              '\n<meta name="robots" content="noindex, nofollow, noarchive, nosnippet, noimageindex" />')
    social = ""
    if canonique:
        titre_complet = f"{titre} — R'ExoIA"
        social = f"""
<meta property="og:type" content="website" />
<meta property="og:site_name" content="R'ExoIA" />
<meta property="og:title" content="{titre_complet}" />
<meta property="og:description" content="{description}" />
<meta property="og:url" content="{canonique}" />
<meta name="twitter:card" content="summary_large_image" />
<link rel="canonical" href="{canonique}" />"""
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{titre} — R'ExoIA</title>
<meta name="description" content="{description}" />{robots}
<meta name="google-site-verification" content="{GOOGLE_VERIF}" />{social}
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Bricolage+Grotesque:wght@500;600;700;800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Caveat:wght@600;700&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="style.css?v={VERSION}" />
  <!-- banque de couleurs et typographies : chargée après style.css pour
       que ses variables gagnent -->
  <script type="importmap">{{"imports": {{"three": "./vendor/three.module.js"}}}}</script>
  <link rel="stylesheet" href="assets/css/design-tokens.css?v={VERSION}" />
  <link rel="stylesheet" href="assets/css/theme-clair.css?v={VERSION}" />{css_page}"""


def enveloppe(page: str, corps: str, titre_page: str, description: str,
              interne: bool = True, extra_pied: str = "") -> str:
    audio = [p for p in ORDRE if p[0] == page][0][2]
    # Le lecteur Luna n'est branché que si le morceau existe vraiment :
    # sinon le navigateur tente un chargement à chaque clic et laisse une
    # erreur 404 en console (mesuré le 03/12 : 13 mp3 référencés, 0 présent).
    # Sans data-audio, audio.js sort avant même de créer le lecteur.
    _mp3 = RACINE / "assets" / "audio" / f"{audio}.mp3"
    _attr_audio = (f' data-audio="assets/audio/{audio}.mp3"'
                   if _mp3.is_file() and _mp3.stat().st_size > 0 else "")
    # les voisines sont écrites dans la page : le script de défilement n'a
    # plus sa propre liste, donc plus de page oubliée quand on en ajoute une
    _rang = [k for k, p in enumerate(ORDRE) if p[0] == page][0]
    _suiv = ORDRE[_rang + 1][1] if _rang + 1 < len(ORDRE) else ""
    _prec = ORDRE[_rang - 1][1] if _rang > 0 else ""
    classe = "enveloppe interne" if interne else "enveloppe"
    feuilles = {"boutique": "boutique", "wish": "setup-wishlist", "avanc": "avancement",
                  "cabinet": "cabinet"}
    css_page = (f'\n  <link rel="stylesheet" href="assets/css/{feuilles[page]}.css?v={VERSION}" />'
                if page in feuilles else "")
    _fichier = [p for p in ORDRE if p[0] == page][0][1]
    _canonique = SITE_URL.rstrip("/") + "/" + ("" if _fichier == "index.html" else _fichier[:-5])
    return f"""{tete(titre_page, description, css_page, _canonique)}
</head>
<body data-page="{page}"{_attr_audio} data-suivant="{_suiv}" data-precedent="{_prec}">

<div class="ciel"></div>
<div class="systeme" data-position="bas-gauche" data-taille="280" data-opacite="0.4"></div>

{nav(page)}

<main class="{classe}">
{corps}
</main>

{pied(extra_pied)}

{scripts(page=page)}
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Blocs
# ---------------------------------------------------------------------------
def bloc(texte: str, visuel: str, inverse: bool = False) -> str:
    sens = " inverse" if inverse else ""
    return f"""  <section class="split{sens}">
    <div class="split-texte reveler">
{texte}
    </div>
    <div class="split-visuel reveler">
{visuel}
    </div>
  </section>"""


def img(nom: str, alt: str, legende: str = "", largeur: int = None, hauteur: int = None) -> str:
    """Image avec largeur et hauteur explicites.

    Sans elles, le navigateur ne connaît pas la place à réserver : le texte
    saute de la hauteur de l'image au moment du chargement. C'était l'une des
    causes des secousses signalées.
    """
    cap = (f'\n      <figcaption class="mono faible" style="font-size:.66rem; margin-top:.7rem; line-height:1.6">{legende}</figcaption>'
           if legende else "")
    portrait = " portrait" if "portrait" in nom else ""
    # rapports réels des visuels 4:3 de l'Îlot Intégré
    RATIOS = {"cooperative-agricole.jpg": (1152, 864),
              "rehabilitation-center.jpg": (1152, 864),
              "formation-emancipation.jpg": (1152, 864),
              "digital-twin-neuroexo.jpg": (1152, 864),
              "fablab-pmr.jpg": (1152, 864),
              "solar-fruit-processing.jpg": (1152, 864),
              "realia-virtual-economy.jpg": (1152, 864)}
    if largeur is None or hauteur is None:
        largeur, hauteur = RATIOS.get(nom, (825, 1100) if portrait else (1600, 900))
    return f"""      <figure class="profondeur" style="margin:0">
        <div class="cadre-neon">
          <picture>
              <source srcset="assets/{nom.rsplit('.', 1)[0]}.webp" type="image/webp" />
              <img src="assets/{nom}" alt="{alt}" width="{largeur}" height="{hauteur}"
               class="cadre{portrait}" loading="lazy" decoding="async" />
            </picture>
        </div>{cap}
      </figure>"""


def img_large(nom: str, alt: str, legende: str = "", largeur: int = 1600, hauteur: int = 900,
              classe: str = "") -> str:
    """Image en bandeau pleine largeur : les grands visuels ne sont pas écrasés
    dans une colonne de split."""
    cap = (f'\n    <figcaption class="mono faible">{legende}</figcaption>' if legende else "")
    return f"""    <figure class="bandeau reveler{(' ' + classe) if classe else ''}">
      <picture>
        <source srcset="assets/{nom.rsplit('.', 1)[0]}.webp" type="image/webp" />
        <img src="assets/{nom}" alt="{alt}" width="{largeur}" height="{hauteur}"
             loading="lazy" decoding="async" />
      </picture>{cap}
    </figure>"""


def panneau(titre: str, lignes: list, accent: str = "cyan",
            cles_lignes: list | None = None, cle_titre: str = "") -> str:
    """Visuel de remplacement : une console stylisée, sans image."""
    couleur = "var(--cyan)" if accent == "cyan" else "var(--magenta)"
    corps = "\n".join(
        f'          <div style="display:flex; gap:.7rem; align-items:baseline; '
        f'font-family:\'JetBrains Mono\',monospace; font-size:.78rem; color:var(--doux); padding:.35rem 0; '
        f'border-top:1px solid rgba(139,92,246,.10)">'
        f'<span style="color:{couleur}; font-size:.68rem; letter-spacing:.12em">{i:02d}</span>'
        f'<span{f" data-t=\"{cles_lignes[i - 1]}\"" if cles_lignes and i <= len(cles_lignes) else ""}>{e(l)}</span></div>'
        for i, l in enumerate(lignes, 1))
    return f"""      <div class="profondeur cadre-neon">
        <div style="padding:1.5rem; background:#08030f; border-radius:calc(var(--rayon) - 2px); min-height:260px">
          <p class="mono" style="font-size:.66rem; letter-spacing:.22em; text-transform:uppercase; color:{couleur}; margin-bottom:1rem"{f' data-t="{cle_titre}"' if cle_titre else ''}>{e(titre)}</p>
{corps}
        </div>
      </div>"""


def badge(page: str) -> str:
    p = PAGES.get(page)
    if not p:
        return ""
    return (f'      <span class="{p["classe"]}"><span class="point"></span>'
            f'<span data-t="{page}.badge">{t(page + ".badge")}</span></span>')


def titre_h1(page: str, taille: str = "clamp(2.2rem,4.4vw,3.4rem)") -> str:
    return f'      <h1 style="font-size:{taille}; margin:1.1rem 0 0" data-t="{page}.titre">{t(page + ".titre")}</h1>'


def reperes(page: str, accent: str = "cyan") -> str:
    """Visuel de remplacement : les trois axes de la page, numérotés.
    Aucun paragraphe recopié — c'est un sommaire latéral, pas un doublon."""
    cles = [f"{page}.c{i}t" for i in (1, 2, 3) if f"{page}.c{i}t" in TOUS]
    return panneau(t("commun.reperes"), [t(k) for k in cles] or [t(f"{page}.titre")],
                   accent, cles_lignes=cles or None, cle_titre="commun.reperes")


def chap(page: str, n: int, inverse: bool = False, visuel: str = "") -> str:
    texte = f"""      <h2 data-t="{page}.c{n}t">{t(f'{page}.c{n}t')}</h2>
      <p data-t="{page}.c{n}d">{t(f'{page}.c{n}d')}</p>"""
    return bloc(texte, visuel or reperes(page), inverse)


# ===========================================================================
# 1. Accueil
# ===========================================================================
def page_index() -> str:
    # Les neuf rubriques, rangées en trois actes (3 décembre) : un acte = un
    # moment du raisonnement, avec une phrase qui dit pourquoi on passe au
    # suivant. Le rang reste continu de 01 à 09.
    _par_fichier = {o[0]: o for o in ORIENT}
    _plans = ("blueprint.html", "index.carte_blueprint", "index.carte_blueprint.descr")
    _actes = [
        ("index.acte1_t", "index.acte1_s", "index.acte1_l",
         ["architecte.html", "meta-projet-social.html", "setup-wishlist.html"]),
        ("index.acte2_t", "index.acte2_s", "index.acte2_l",
         ["virtuel.html", "rexoia.html", _plans]),
        ("index.acte3_t", "index.acte3_s", "index.acte3_l",
         ["devkit.html", "realiastation.html", "lunagalaxie.html"]),
    ]
    orient = []
    rang = 0
    for acte_t, acte_s, acte_l, fichiers in _actes:
        elements = []
        for f in fichiers:
            rang += 1
            if isinstance(f, tuple):
                fichier, cle, cle_d = f
            else:
                o = _par_fichier[f]
                fichier, cle, cle_d = o[0], o[1], o[1].replace(".carte", ".descr")
            elements.append(f"""      <details>
        <summary>
          <span class="rang">{rang:02d}</span>
          <strong data-t="{cle}">{t(cle)}</strong>
        </summary>
        <div class="etape-corps">
          <p data-t="{cle_d}">{t(cle_d)}</p>
          <a class="etape-cta" href="{fichier}" data-t="index.etape_cta">{t('index.etape_cta')} →</a>
        </div>
      </details>""")
        _num = len(orient) + 1
        _badge = (f'<span class="acte-phase" data-t="index.acte3_badge">'
                  f'{t("index.acte3_badge")}</span>' if _num == 3 else "")
        orient.append(f"""      <div class="acte-bloc" id="acte-{_num}">
      <div class="acte-tete">
        <span class="acte-rang">Acte {_num}</span>
        <h2 data-t="{acte_t}">{t(acte_t)}</h2>
        <p class="acte-sous" data-t="{acte_s}">{t(acte_s)}</p>{_badge}
      </div>
{chr(10).join(elements)}
      <p class="acte-lien" data-t="{acte_l}">{t(acte_l)}</p>
      </div>""")

    quoi = f"""
    <section class="section quoi" id="quoi">
      <div class="section-titre reveler">
        <p class="etiq">Repères</p>
        <h2 data-t="index.quoi_t">{t('index.quoi_t')}</h2>
      </div>
      <div class="quoi-grille reveler">
        <article class="quoi-carte">
          <p class="quoi-label" data-t="index.quoi_1_l">{t('index.quoi_1_l')}</p>
          <p class="quoi-texte" data-t="index.quoi_1_p">{t('index.quoi_1_p')}</p>
        </article>
        <article class="quoi-carte">
          <p class="quoi-label" data-t="index.quoi_2_l">{t('index.quoi_2_l')}</p>
          <ul class="quoi-liste">
            <li data-t="index.quoi_2_a">{t('index.quoi_2_a')}</li>
            <li data-t="index.quoi_2_b">{t('index.quoi_2_b')}</li>
            <li data-t="index.quoi_2_c">{t('index.quoi_2_c')}</li>
          </ul>
        </article>
        <article class="quoi-carte">
          <p class="quoi-label" data-t="index.quoi_3_l">{t('index.quoi_3_l')}</p>
          <p class="quoi-texte" data-t="index.quoi_3_p">{t('index.quoi_3_p')}</p>
        </article>
        <article class="quoi-carte quoi-objectif">
          <p class="quoi-label" data-t="index.quoi_4_l">{t('index.quoi_4_l')}</p>
          <p class="quoi-texte" data-t="index.quoi_4_p">{t('index.quoi_4_p')}</p>
          <p class="quoi-lien"><a href="architecte.html" class="bouton-fantome" data-t="index.quoi_lien">{t('index.quoi_lien')} →</a></p>
        </article>
        <article class="quoi-carte quoi-qui">
          <p class="quoi-label" data-t="index.qui_l">{t('index.qui_l')}</p>
          <p class="quoi-texte" data-t="index.qui_p">{t('index.qui_p')}</p>
        </article>
      </div>
    </section>"""

    corps = f"""
  <section class="hero">
    <canvas id="hero3d" aria-hidden="true"></canvas>
    <aside class="barre-gauche" aria-label="Action principale">
      <a class="hero-cta cta-rail" href="avancement.html"><span data-t="index.cta_avancement">{t('index.cta_avancement')}</span> →</a>
    </aside>
    <div class="hero-centre">
    <p class="bienvenue" data-t="index.bienvenue">{t('index.bienvenue')}</p>
    <div class="hero-titre">
      <h1><span data-t="index.ligne_1">{t('index.ligne_1')}</span> <span data-t="index.ligne_2">{t('index.ligne_2')}</span></h1>
    </div>
    <p class="hero-soustitre" data-t="index.titre_2">{t('index.titre_2')}</p>
    </div>
    <div class="hero-indice"><span data-t="commun.defiler">{t('commun.defiler')}</span><span></span></div>
    </section>

  <div id="manifeste"></div>
"""
    corps += bloc(
        f"""      <p class="etiq">Manifeste</p>
        <h2 data-t="index.titre">{t('index.titre')}</h2>
        <p class="slogan" data-t="index.slogan1">{t('index.slogan1')}</p>
        <p class="lead" data-t="index.lead">{t('index.lead')}</p>
        <p class="slogan-final" data-t="index.slogan2">{t('index.slogan2')}</p>""",
        img("index-declic.jpg",
            "Silhouette dans un exosquelette face à un stade illuminé",
            "Le déclic — 12 juin 2014"))


    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Origine</p>
      <h2 data-t="index.reboot_titre">{t('index.reboot_titre')}</h2>
      <p class="lead" data-t="index.reboot_txt">{t('index.reboot_txt')}</p>
    </div>
  </section>"""

    corps += bloc(
        f"""      <h2 data-t="index.histoire_titre">{t('index.histoire_titre')}</h2>
      <p data-t="index.histoire_1">{t('index.histoire_1')}</p>
      <p data-t="index.histoire_2">{t('index.histoire_2')}</p>""",
        img("index-etincelle.jpg",
            "Deux électrodes posées sur une peau, une étincelle cyan entre elles",
            "L'étincelle résiduelle"),
        inverse=True)

    corps += quoi

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Orientation</p>
      <h2 data-t="index.orient_titre">{t('index.orient_titre')}</h2>
      <p class="lead" style="margin-top:1rem" data-t="index.orient_lead">{t('index.orient_lead')}</p>
    </div>
    <nav class="actes-apercu reveler" aria-label="Les trois actes">
      <a href="#acte-1"><span>Acte 1</span><strong data-t="index.acte1_s">{t('index.acte1_s')}</strong></a>
      <a href="#acte-2"><span>Acte 2</span><strong data-t="index.acte2_s">{t('index.acte2_s')}</strong></a>
      <a href="#acte-3"><span>Acte 3</span><strong data-t="index.acte3_s">{t('index.acte3_s')}</strong><em data-t="index.acte3_badge">{t('index.acte3_badge')}</em></a>
    </nav>
    <div class="orient reveler">
{chr(10).join(orient)}
    </div>
  </section>

    <section class="section schema-cercle" id="schema">
      <div class="section-titre reveler">
        <p class="etiq">Schéma</p>
        <h2 data-t="index.schema_t">{t('index.schema_t')}</h2>
        <p class="lead" data-t="index.schema_s">{t('index.schema_s')}</p>
      </div>
      <div class="schema reveler">
        <article class="schema-noeud n1">
          <span class="schema-num">01</span>
          <h3 data-t="index.sch1_t">{t('index.sch1_t')}</h3>
          <p data-t="index.sch1_p">{t('index.sch1_p')}</p>
        </article>
        <span class="schema-fleche" aria-hidden="true">→</span>
        <article class="schema-noeud n2">
          <span class="schema-num">02</span>
          <h3 data-t="index.sch2_t">{t('index.sch2_t')}</h3>
          <p data-t="index.sch2_p">{t('index.sch2_p')}</p>
        </article>
        <span class="schema-fleche" aria-hidden="true">→</span>
        <article class="schema-noeud n3">
          <span class="schema-num">03</span>
          <h3 data-t="index.sch3_t">{t('index.sch3_t')}</h3>
          <p data-t="index.sch3_p">{t('index.sch3_p')}</p>
        </article>
      </div>
      <p class="schema-note reveler" data-t="index.schema_note">{t('index.schema_note')}</p>
    </section>

  <section class="section" id="financer" style="text-align:center">
    <div class="verre-clair reveler" style="padding:2.8rem 1.6rem">
      <h2 data-t="commun.soutenir">{t('commun.soutenir')}</h2>
      <p class="lead" style="margin:1rem auto 0" data-t="index.fin_lead">{t('index.fin_lead')}</p>
      <div style="display:flex; flex-wrap:wrap; gap:.8rem; justify-content:center; margin-top:1.8rem">
        <a href="https://ko-fi.com/rexoia" target="_blank" rel="noopener"
           class="bouton" data-t="index.fin_cta">{t('index.fin_cta')}</a>
        <a href="https://github.com/sponsors/realArchy" target="_blank" rel="noopener"
           class="bouton-fantome">GitHub Sponsors</a>
        <a href="https://opencollective.com/rexoia" target="_blank" rel="noopener"
           class="bouton-fantome">Open Collective</a>
        <a href="setup-wishlist.html" class="bouton-fantome" data-t="index.fin_liste">{t('index.fin_liste')}</a>
      </div>
    </div>
  </section>
"""
    html = enveloppe("index", corps, "Capter l'étincelle",
                     "R'ExoIA : neuro-robotique libre, IA agentique et solidarité internationale.",
                     interne=False)
    return html.replace("</body>", """<script type="module">
  import { demarrerHero } from './hero3d.js?v={VERSION}';
  demarrerHero(document.getElementById('hero3d'));
</script>
<script>
  (function () {
    const b = document.getElementById('play-music');
    if (b) b.addEventListener('click', () => {
      if (window.LUNA) window.LUNA.jouer();
      const c = document.getElementById('manifeste');
      if (c) c.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  })();
</script>
</body>""")


# ===========================================================================
# Pages de contenu
# ===========================================================================
def page_virtuel() -> str:
    scene = """      <div class="profondeur verre" style="padding:1rem">
        <div style="display:flex; flex-wrap:wrap; gap:.5rem; margin-bottom:.9rem" role="group">
          <button type="button" class="onglet" data-etape="0" aria-pressed="true">1 · Flux</button>
          <button type="button" class="onglet" data-etape="1" aria-pressed="false">2 · Cinématique</button>
          <button type="button" class="onglet" data-etape="2" aria-pressed="false">3 · Harnais</button>
        </div>
        <div id="scene3d" style="border-radius:.7rem; overflow:hidden; height:340px; background:radial-gradient(circle at 50% 35%, rgba(40,10,60,.8), #08030f)"></div>
      </div>
        <p id="scene-legende" style="margin:.8rem 0 0; font-size:.82rem; color:var(--doux)">Étape 1 — le flux de signaux.</p>
      </div>"""

    corps = bloc(
        f"""{badge('virtuel')}
      <h1 style="margin:1.1rem 0 0" data-t="virtuel.titre">{t('virtuel.titre')}</h1>
      <p class="lead" style="margin-top:1.2rem" data-t="virtuel.lead">{t('virtuel.lead')}</p>""",
        img("simulation-biomecanique.jpg",
            "Simulation biomécanique en temps réel", "Le jumeau numérique en mouvement"))

    corps += bloc(
        f"""      <h2 data-t="virtuel.c1t">{t('virtuel.c1t')}</h2>
      <p data-t="virtuel.c1d">{t('virtuel.c1d')}</p>""",
        f"""      <figure class="profondeur" style="margin:0">
        <div class="cadre-neon">
          <canvas id="impulsions" width="640" height="400" role="img"
                  aria-label="Schéma animé : les impulsions partent du cerveau, descendent la moelle jusqu'aux jambes, puis remontent du pied vers le cerveau."
                  style="display:block;width:100%;aspect-ratio:16/10;background:#0b0716"></canvas>
        </div>
        <figcaption class="mono faible" style="font-size:.66rem;margin-top:.7rem;line-height:1.6"
          data-t="virtuel.c1leg">{t('virtuel.c1leg')}</figcaption>
      </figure>""",
        inverse=True)

    corps += bloc(
        f"""      <h2 data-t="virtuel.c2t">{t('virtuel.c2t')}</h2>
      <p data-t="virtuel.c2d">{t('virtuel.c2d')}</p>""",
        scene)

    corps += bloc(
        f"""      <h2 data-t="virtuel.c3t">{t('virtuel.c3t')}</h2>
      <p data-t="virtuel.c3d">{t('virtuel.c3d')}</p>""",
        img("virtuel-latence.jpg",
            "Courbe de latence sous son seuil sur un écran technique",
            "La latence, mesurée et publiée"),
        inverse=True)

    html = enveloppe("virtuel", corps, t("virtuel.titre"), t("virtuel.lead")[:150])
    return html.replace("</body>", """<script type="module">
  import { demarrerFlux } from './scene-flux.js?v={VERSION}';
  const c = document.getElementById('scene3d');
  // une seule scène, un seul contexte WebGL : la version 2D ne sert plus
  // que de repli quand WebGL manque (le module le signale par data-fallback).
  if (c) {
    const api = demarrerFlux(c);
    if (!api) c.dataset.fallback = 'sans-webgl';
  }
</script>
</body>""")


REALIDEVKIT_CHIFFRES = f"""
  {img_large("devkit-gui.jpg",
      "Interface de RealiaDevKit : barre latérale des projets, éditeur de code, terminal et panneau de chat avec le modèle chargé",
      "L\'interface réelle, capturée en service — accueil, éditeur, terminal et chat", largeur=1920, hauteur=1080, classe="capture-gui")}
  <section class="section">
    <p class="etiq" data-t="devkit.ch_t">{t('devkit.ch_t')}</p>
    <div class="verre reveler" style="padding:1.8rem">
      <p style="margin:0 0 .9rem" data-t="devkit.ch_d1">{t('devkit.ch_d1')}</p>
      <p style="margin:0" data-t="devkit.ch_d2">{t('devkit.ch_d2')}</p>
    </div>
  </section>
  <section class="section">
    <div class="chiffres">
      <div class="chiffre"><strong>66</strong><span data-t="devkit.ch_l1">{t('devkit.ch_l1')}</span></div>
      <div class="chiffre"><strong>16</strong><span data-t="devkit.ch_l2">{t('devkit.ch_l2')}</span></div>
      <div class="chiffre"><strong>2</strong><span data-t="devkit.ch_l3">{t('devkit.ch_l3')}</span></div>
      <div class="chiffre"><strong>16 Go</strong><span data-t="devkit.ch_l4">{t('devkit.ch_l4')}</span></div>
      <div class="chiffre"><strong>0</strong><span data-t="devkit.ch_l5">{t('devkit.ch_l5')}</span></div>
      <div class="chiffre"><strong>1</strong><span data-t="devkit.ch_l6">{t('devkit.ch_l6')}</span></div>
    </div>
  </section>
"""


def page_simple(page: str, visuel1: str, visuel2: str, journal_n: int = 0, extra: str = "") -> str:
    p = PAGES[page]
    corps = bloc(
        f"""{badge(page)}
      <h1 style="margin:1.1rem 0 0" data-t="{page}.titre">{t(page + '.titre')}</h1>
      <p class="lead" style="margin-top:1.2rem" data-t="{page}.lead">{t(page + '.lead')}</p>""",
        visuel1)

    corps += bloc(
        f"""      <h2 data-t="{page}.c1t">{t(page + '.c1t')}</h2>
      <p data-t="{page}.c1d">{t(page + '.c1d')}</p>
      <h2 style="margin-top:2rem; font-size:1.5rem" data-t="{page}.c2t">{t(page + '.c2t')}</h2>
      <p data-t="{page}.c2d">{t(page + '.c2d')}</p>""",
        visuel2, inverse=True)

    corps += bloc(
        f"""      <h2 data-t="{page}.c3t">{t(page + '.c3t')}</h2>
      <p data-t="{page}.c3d">{t(page + '.c3d')}</p>""",
        reperes(page, "magenta"),
    )

    if journal_n:
        lignes = []
        cle_lead = f"{page}.journal_lead"
        lead = (f'<p class="lead" style="margin:.8rem 0 1.4rem; max-width:64ch" '
                f'data-t="{cle_lead}">{t(cle_lead)}</p>') if cle_lead in TOUS else ""
        for i in range(1, journal_n + 1):
            cle = f"{page}.j{i}"
            if cle not in TOUS:
                continue
            txt = t(cle)
            if " — " in txt:
                date, reste = txt.split(" — ", 1)
                lignes.append(f'        <li><time>{date}</time><span class="txt" data-t="{cle}">{reste}</span></li>')
            else:
                # pas de date : une ligne de programme, pas une entrée de journal
                lignes.append(f'        <li><span class="txt" data-t="{cle}">{txt}</span></li>')
        corps += f"""
  <section class="section">
    <p class="etiq" data-t="{page}.journal_titre">{t(page + '.journal_titre')}</p>
    {lead}
    <div class="verre reveler" style="padding:1.6rem">
      <ul class="journal">
{chr(10).join(lignes)}
      </ul>
    </div>
  </section>"""

    corps += extra
    corps += f"""
  <section class="section" style="text-align:center">
    <a href="index.html#financer" class="bouton" data-t="commun.soutenir">{t('commun.soutenir')}</a>
  </section>
"""
    return enveloppe(page, corps, t(page + ".titre")[:60], t(page + ".lead")[:150])


def page_luna() -> str:
    p = PAGES["luna"]
    visuel = img("ghostsheller.jpg",
                 "Le GhostSheller, vaisseau quantique millénaire en orbite",
                 "GhostSheller — propulsion black-hole")
    corps = bloc(
        f"""{badge('luna')}
      <h1 style="margin:1.1rem 0 0; font-size:clamp(2.6rem,6vw,4.4rem); letter-spacing:-.045em" data-t="luna.titre">{t('luna.titre')}</h1>
      <p class="mono" style="letter-spacing:.36em; color:var(--magenta); font-size:.8rem; margin:.7rem 0 0">A.K.A. GYPSIELUNA</p>
      <p class="lead" style="margin-top:1.4rem" data-t="luna.lead">{t('luna.lead')}</p>""",
        visuel)

    corps += bloc(
        f"""      <h2 data-t="luna.prod_titre">{t('luna.prod_titre')}</h2>
      <p data-t="luna.prod_txt">{t('luna.prod_txt')}</p>
      <a href="realiastation.html" class="bouton-fantome" data-t="luna.prod_cta">{t('luna.prod_cta')}</a>""",
        img("luna-equipage.jpg", "L'équipage de LunaGalaxie, portraits cartoon cyberpunk",
            "L'équipage du GhostSheller"),
        inverse=True)
    corps += f"""
  <script type="module" src="galaxie3d.js?v={VERSION}"></script>
"""
    return enveloppe("luna", corps, t("luna.titre"), t("luna.lead")[:150])


def page_social() -> str:
    p = PAGES["social"]
    corps = f"""
  <section class="section hero-social">
    {badge('social')}
    <h1 style="margin:1.1rem 0 0" data-t="social.titre">{t('social.titre')}</h1>
    <p class="lead" style="margin-top:1.2rem; max-width:64ch" data-t="social.lead">{t('social.lead')}</p>
    <p class="chapo" style="max-width:66ch" data-t="social.chapo">{t('social.chapo')}</p>
  </section>
"""
    corps += img_large("ilot-hero.jpg",
            "Vue panoramique d'un campus intégré à Madagascar : bâtiments accessibles, "
            "serres solaires, ateliers, habitants et soignants sur les chemins",
            "Visualisation — l'Îlot Intégré tel qu'il est projeté, pas un bâtiment existant")

    corps += f"""
  <section class="section section-devise">
    <p class="devise-neon" data-t="social.devise">{t('social.devise')}</p>
  </section>"""

    corps += bloc(
        f"""      <p class="etiq">Le modèle</p>
      <h2 data-t="social.m1t">{t('social.m1t')}</h2>
      <p data-t="social.m1d">{t('social.m1d')}</p>
      <p data-t="social.m1d2">{t('social.m1d2')}</p>""",
        img("ilot-masterplan.jpg",
            "Plan-masse axonométrique de l'Îlot Intégré : huit bâtiments à toit solaire, "
            "voirie, serre, parcelles cultivées, château d'eau et bassin",
            "Plan-masse — géométrie à l'échelle, rendue dans Blender"),
        inverse=True)

    corps += bloc(
        f"""      <h2 data-t="social.m2t">{t('social.m2t')}</h2>
      <p data-t="social.m2d">{t('social.m2d')}</p>""",
        img("cooperative-agricole.jpg",
            "Producteurs malgaches triant mangues, bananes et ananas sous un abri ventilé",
            "Premier pilote : le terrain, pas la théorie"))

    corps += bloc(
        f"""      <h2 data-t="social.m3t">{t('social.m3t')}</h2>
      <p data-t="social.m3d">{t('social.m3d')}</p>""",
        img("rehabilitation-center.jpg",
            "Séance de rééducation dans un centre accessible : kinésithérapeute, "
            "patient en fauteuil, appareil d'aide à la marche",
            "Rééducation et accompagnement humain"),
        inverse=True)

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Impact</p>
      <h2 data-t="social.dm_t">{t('social.dm_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="social.eco_sys">{t('social.eco_sys')}</p>
    </div>
    <div class="duo" style="margin-top:1.5rem">
      <article class="verre carte reveler">
        <h3 data-t="social.dm1t">{t('social.dm1t')}</h3>
        <p data-t="social.dm1d">{t('social.dm1d')}</p>
      </article>
      <article class="verre carte reveler">
        <h3 data-t="social.dm2t">{t('social.dm2t')}</h3>
        <p data-t="social.dm2d">{t('social.dm2d')}</p>
      </article>
    </div>
    <div class="verre-clair reveler" style="margin-top:1.4rem; padding:1.7rem">
      <h3 data-t="social.rep_t">{t('social.rep_t')}</h3>
      <p style="color:var(--doux); margin-top:.6rem" data-t="social.rep_d">{t('social.rep_d')}</p>
    </div>
  </section>
"""

    actes = "".join(f"""      <article class="verre carte reveler">
        <h3 data-t="social.{cle}t">{t(f'social.{cle}t')}</h3>
        <p data-t="social.{cle}d">{t(f'social.{cle}d')}</p>
      </article>""" for cle in ("rbt", "a0", "a1", "a2", "a3"))

    corps += f"""
  <section class="section">
    <p class="etiq" data-t="social.actes_t">{t('social.actes_t')}</p>
    <div class="duo" style="margin-top:1.4rem">
{actes}
    </div>
  </section>
"""

    phases = "".join(f"""      <article class="verre carte reveler">
        <h3 data-t="social.ph{i}t">{t(f'social.ph{i}t')}</h3>
        <p data-t="social.ph{i}d">{t(f'social.ph{i}d')}</p>
        {f'<p class="carte-note" data-t="social.ph{i}l">{t(f"social.ph{i}l")}</p>' if i == 2 else ''}
      </article>""" for i in (1, 2, 3))

    corps += f"""
  <section class="section">
    <p class="etiq" data-t="social.phases_t">{t('social.phases_t')}</p>
    <div class="trio" style="margin-top:1.4rem">
{phases}
    </div>
  </section>
"""

    corps += bloc(
        f"""      <p class="etiq">Recherche</p>
      <h2>R'EXOIA</h2>
      <p data-t="social.ph1d">{t('social.ph1d')}</p>""",
        img("neuroexo-research.jpg",
            "Laboratoire de neuro-réhabilitation : patient en exosquelette, "
            "équipe pluridisciplinaire, écrans de signaux neuronaux",
            "La recherche, l'IA et la rééducation"),
        inverse=True)

    finances = "".join(f"""      <article class="verre carte carte-img reveler">
        <img src="assets/{nom}" alt="{alt}" width="1152" height="864" loading="lazy" decoding="async" />
        <h3 data-t="social.{cle}t">{t(f'social.{cle}t')}</h3>
        <p data-t="social.{cle}d">{t(f'social.{cle}d')}</p>
      </article>""" for cle, nom, alt in (
        ("f2", "cooperative-agricole.jpg",
         "Coopérative : tri des fruits et séchoir solaire en arrière-plan"),
        ("f3", "fablab-pmr.jpg",
         "FabLab : technicien et utilisateur de fauteuil roulant ajustant une pièce imprimée"),
        ("f4", "realia-virtual-economy.jpg",
         "Poste de travail IA : écrans de réseaux de neurones et de production de contenus"),
        ("f1", "logistique-import-export.jpg",
         "Port de l'océan Indien : grues, conteneurs et entrepôt logistique"),
    ))

    corps += f"""
  <section class="section">
    <p class="etiq" data-t="social.fin_t">{t('social.fin_t')}</p>
    <p class="lead" style="margin:.9rem 0 0; max-width:60ch" data-t="social.fin_lead">{t('social.fin_lead')}</p>
    <div class="duo" style="margin-top:1.6rem">
{finances}
    </div>
  </section>
"""

    corps += bloc(
        f"""      <p class="etiq">Sur place</p>
      <h2 data-t="social.sol_t">{t('social.sol_t')}</h2>
      <p data-t="social.sol_d">{t('social.sol_d')}</p>
      <h3 style="margin-top:1.6rem" data-t="social.sol_c1t">{t('social.sol_c1t')}</h3>
      <p data-t="social.sol_c1d">{t('social.sol_c1d')}</p>
      <h3 style="margin-top:1.2rem" data-t="social.sol_c2t">{t('social.sol_c2t')}</h3>
      <p data-t="social.sol_c2d">{t('social.sol_c2d')}</p>""",
        img("formation-emancipation.jpg",
            "Salle de formation inclusive : jeunes femmes et hommes, dont un utilisateur "
            "de fauteuil roulant, apprenant avec un formateur local",
            "Formation et émancipation"))

    corps += bloc(
        f"""      <p class="etiq">Ambition</p>
      <h2 data-t="social.amb_t">{t('social.amb_t')}</h2>
      <p data-t="social.amb_d">{t('social.amb_d')}</p>
      <h3 style="margin-top:1.6rem" data-t="social.close_t">{t('social.close_t')}</h3>
      <p data-t="social.close_d">{t('social.close_d')}</p>""",
        img("digital-twin-neuroexo.jpg",
            "Jumeau numérique biomécanique : modèle des membres inférieurs, signaux "
            "cérébraux et ondes musculaires projetés sur un grand écran",
            "Le jumeau numérique, phase 1"),
        inverse=True)

    def cartes(triples):
        return "\n".join(
            f'      <article class="verre carte reveler">\n'
            f'        <h3 data-t="social.{k}t">{t(f"social.{k}t")}</h3>\n'
            f'        <p data-t="social.{k}d">{t(f"social.{k}d")}</p>\n'
            f'      </article>' for k in triples)


    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Le pôle</p>
      <h2 data-t="social.s4a_t">{t('social.s4a_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="social.s4a_lead">{t('social.s4a_lead')}</p>
    </div>
    <div class="duo" style="margin-top:1.6rem">
{cartes(("s4a_1", "s4a_2", "s4a_3"))}
    </div>
  </section>
"""

    corps += img_large("ilot-pole-integre.jpg",
            "Planche illustrée du pôle intégré : port à conteneurs, entrepôt, serres solaires, "
            "séchage des récoltes, application de la coopérative, salle de rééducation et atelier de fabrication",
            "Le pôle intégré — logistique, énergie, coopérative, santé, atelier", largeur=896, hauteur=1200, classe="planche")

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Économie circulaire</p>
      <h2 data-t="social.s4b_t">{t('social.s4b_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="social.s4b_lead">{t('social.s4b_lead')}</p>
    </div>
    <div class="grille-atouts" style="margin-top:1.5rem">
      <p class="verre-clair" style="padding:1rem 1.2rem" data-t="social.s4b_1">{t('social.s4b_1')}</p>
      <p class="verre-clair" style="padding:1rem 1.2rem" data-t="social.s4b_2">{t('social.s4b_2')}</p>
      <p class="verre-clair" style="padding:1rem 1.2rem" data-t="social.s4b_3">{t('social.s4b_3')}</p>
      <p class="verre-clair" style="padding:1rem 1.2rem" data-t="social.s4b_4">{t('social.s4b_4')}</p>
    </div>
  </section>
"""

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Atelier</p>
      <h2 data-t="social.s4c_t">{t('social.s4c_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="social.s4c_lead">{t('social.s4c_lead')}</p>
    </div>
    <div class="triple" style="margin-top:1.5rem">
      <article class="verre carte reveler"><p data-t="social.s4c_1">{t('social.s4c_1')}</p></article>
      <article class="verre carte reveler"><p data-t="social.s4c_2">{t('social.s4c_2')}</p></article>
      <article class="verre carte reveler"><p data-t="social.s4c_3">{t('social.s4c_3')}</p></article>
    </div>
  </section>
"""

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Formation</p>
      <h2 data-t="social.s4d_t">{t('social.s4d_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="social.s4d_lead">{t('social.s4d_lead')}</p>
    </div>
    <div class="triple" style="margin-top:1.6rem">
{cartes(("s4d_1", "s4d_2", "s4d_3"))}
    </div>
  </section>
"""

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq" data-t="social.bois_t">{t('social.bois_t')}</p>
      <h2 data-t="social.bois_t">{t('social.bois_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:66ch" data-t="social.bois_d">{t('social.bois_d')}</p>
    </div>
  </section>
"""

    corps += img_large("ilot-emancipation.jpg",
            "Planche illustrée de la boucle d'émancipation : école, ateliers techniques, brigade de cuisine, "
            "bureau d'étude et équipes de direction, puis réplication sur plusieurs territoires",
            "De l'élève au dirigeant, puis du premier pôle aux suivants", largeur=896, hauteur=1200, classe="planche")

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Robustesse</p>
      <h2 data-t="social.s4e_t">{t('social.s4e_t')}</h2>
    </div>
    <div class="triple" style="margin-top:1.4rem">
      <article class="verre carte reveler"><p data-t="social.s4e_1">{t('social.s4e_1')}</p></article>
      <article class="verre carte reveler"><p data-t="social.s4e_2">{t('social.s4e_2')}</p></article>
      <article class="verre carte reveler"><p data-t="social.s4e_3">{t('social.s4e_3')}</p></article>
    </div>
  </section>
"""

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Duplication</p>
      <h2 data-t="social.s4f_t">{t('social.s4f_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="social.s4f_lead">{t('social.s4f_lead')}</p>
    </div>
    <div class="triple" style="margin-top:1.5rem">
      <article class="verre carte reveler"><p data-t="social.s4f_1">{t('social.s4f_1')}</p></article>
      <article class="verre carte reveler"><p data-t="social.s4f_2">{t('social.s4f_2')}</p></article>
      <article class="verre carte reveler"><p data-t="social.s4f_3">{t('social.s4f_3')}</p></article>
    </div>
  </section>
"""

    corps += img_large("ilot-franchise.jpg",
            "Planche illustrée de l'écosystème : équipes en formation, ateliers, direction, planisphère "
            "des implantations et réseau de pôles interconnectés",
            "Une méthode qui se duplique, un réseau qui s'ouvre", largeur=896, hauteur=1200, classe="planche")

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Synthèse</p>
      <h2 data-t="social.s4g_t">{t('social.s4g_t')}</h2>
    </div>
    <ul class="liste-puces" style="margin-top:1.2rem">
      <li data-t="social.s4g_1">{t('social.s4g_1')}</li>
      <li data-t="social.s4g_2">{t('social.s4g_2')}</li>
      <li data-t="social.s4g_3">{t('social.s4g_3')}</li>
      <li data-t="social.s4g_4">{t('social.s4g_4')}</li>
      <li data-t="social.s4g_5">{t('social.s4g_5')}</li>
    </ul>
  </section>
"""
    corps += f"""
  <section class="section" style="text-align:center">
    <a href="setup-wishlist.html" class="bouton" data-t="social.cta">{t('social.cta')}</a>
    <p class="mono faible" style="margin-top:1.2rem; font-size:.8rem">
      <a href="setup-wishlist.html">My Setup &amp; Wishlist</a> ·
      <a href="boutique.html">Boutique</a> ·
      <a href="https://github.com/Realiastation/RealiaDevKit" rel="noopener">GitHub</a>
    </p>
  </section>
"""
    return enveloppe("social", corps, t("social.titre"), t("social.lead")[:150])


def page_archi() -> str:
    p = PAGES["archi"]
    visuel = """      <figure class="profondeur" style="margin:0">
        <div class="cadre-neon">
          <img src="assets/portrait.jpg" alt="Portrait de l'Architecte, en fauteuil" loading="lazy" />
        </div>
        <figcaption class="mono faible" style="font-size:.64rem; margin-top:.8rem; letter-spacing:.1em" data-t="archi.photo_leg">{t('archi.photo_leg')}</figcaption>
      </figure>""".replace("{t('archi.photo_leg')}", t("archi.photo_leg"))

    corps = bloc(
        f"""{badge('archi')}
      <h1 style="margin:1.1rem 0 0" data-t="archi.titre">{t('archi.titre')}</h1>
      <p style="margin-top:1.4rem; font-style:italic; color:var(--doux)" data-t="archi.intro">{t('archi.intro')}</p>""",
        visuel)

    # Premier chapitre : en split, avec le fleuve — les racines se montrent.
    paras1 = "\n".join(f'      <p data-t="archi.{k}">{t("archi." + k)}</p>' for k in ("p1", "p2"))
    corps += f"""
  <section class="split">
    <div class="split-texte reveler">
      <h2 style="font-size:1.5rem; margin-bottom:1rem" data-t="archi.h1">{t('archi.h1')}</h2>
{paras1}
    </div>
    <div class="split-visuel reveler">
      <figure class="profondeur" style="margin:0">
        <div class="cadre-neon">
          <img src="assets/archi-guyane.jpg" width="1344" height="768" class="cadre" loading="lazy"
               alt="Fleuve de Guyane à l'aube, pirogue, brume sur l'eau noire" />
        </div>
        <figcaption class="mono faible" style="font-size:.64rem; margin-top:.7rem">Le fleuve, la forêt</figcaption>
      </figure>
    </div>
  </section>"""

    for h, ps in (("h2", ("p3", "p4", "p5")), ("h3", ("p6", "p7", "p8"))):
        paras = "\n".join(f'      <p data-t="archi.{k}">{t("archi." + k)}</p>' for k in ps)
        corps += f"""
  <section class="section">
    <div class="verre reveler" style="padding:2rem">
      <h2 style="font-size:1.5rem; margin-bottom:1rem" data-t="archi.{h}">{t('archi.' + h)}</h2>
{paras}
    </div>
  </section>"""

    corps += f"""
  <section class="section" style="text-align:center">
    <a href="meta-projet-social.html" class="bouton" data-t="archi.cta">{t('archi.cta')}</a>
  </section>
"""
    return enveloppe("archi", corps, t("archi.titre")[:60], t("archi.intro")[:150])


def page_app() -> str:
    p = PAGES["app"]
    # maquette dessinée en CSS : un rendu d'IA pour une interface n'aurait
    # aucun sens, et une capture d'écran d'une app qui n'existe pas serait un mensonge
    maquette = """      <div class="mockup-app reveler">
        <div class="phone">
          <span class="ph-encoche"></span>
          <p class="ph-titre" data-t="app.s1t">{0}</p>
          <div class="ph-ligne"></div><div class="ph-ligne courte"></div>
          <span class="ph-puce" data-t="app.s1r">{1}</span>
        </div>
        <div class="phone">
          <span class="ph-encoche"></span>
          <p class="ph-titre" data-t="app.s2t">{2}</p>
          <div class="ph-ligne"></div><div class="ph-ligne"></div><div class="ph-ligne courte"></div>
          <span class="ph-puce" data-t="app.s2r">{3}</span>
        </div>
        <div class="phone">
          <span class="ph-encoche"></span>
          <p class="ph-titre" data-t="app.s3t">{4}</p>
          <div class="ph-ligne"></div><div class="ph-ligne courte"></div>
          <span class="ph-puce" data-t="app.s3r">{5}</span>
        </div>
      </div>""".format(
        t('app.s1t'), t('app.s1r'),
        t('app.s2t'), t('app.s2r'),
        t('app.s3t'), t('app.s3r'))

    corps = f"""
  <section class="section hero-app">
    {badge('app')}
    <h1 style="margin:1.1rem 0 0" data-t="app.titre">{t('app.titre')}</h1>
    <p class="lead" style="margin-top:1.2rem; max-width:62ch" data-t="app.lead">{t('app.lead')}</p>
    <p class="chapo" style="max-width:64ch" data-t="app.why">{t('app.why')}</p>
    {maquette}
  </section>
"""

    cartes = "".join(f"""      <article class="verre carte reveler">
        <h3 data-t="app.s{i}t">{t(f'app.s{i}t')}</h3>
        <p data-t="app.s{i}d">{t(f'app.s{i}d')}</p>
        {f'<p class="carte-note" data-t="app.s{i}a">{t(f"app.s{i}a")}</p>' if i != 3 else ''}
        {f'<p class="carte-note" data-t="app.s{i}b">{t(f"app.s{i}b")}</p>' if i == 1 else ''}
      </article>""" for i in (1, 2, 3))

    corps += f"""
  <section class="section">
    <div class="trio" style="margin-top:1rem">
{cartes}
    </div>
  </section>

  <section class="section">
    <div class="verre-clair reveler" style="padding:1.8rem">
      <p class="etiq" data-t="app.v2t">{t('app.v2t')}</p>
      <p style="color:var(--doux); max-width:60rem" data-t="app.v2d">{t('app.v2d')}</p>
    </div>
  </section>

  <section class="section" style="text-align:center">
    <h2 data-t="app.date_t">{t('app.date_t')}</h2>
    <p class="lead" style="margin-top:.8rem" data-t="app.date_d">{t('app.date_d')}</p>
    <a href="blueprint.html" class="bouton" style="margin-top:1.6rem" data-t="app.cta">{t('app.cta')}</a>
  </section>
"""
    corps += f"""
    <canvas id="etoile-neutron" aria-hidden="true"></canvas>
    <script src="etoile-neutron.js?v={VERSION}" defer></script>
  """
    return enveloppe("app", corps, t("app.titre"), t("app.lead")[:150])


def page_avancement() -> str:
    """État d'avancement : trois colonnes, un statut par ligne.

    Les compteurs de la bande de synthèse sont calculés à partir des mêmes
    listes que les colonnes — un chiffre affiché ne peut pas diverger du contenu.
    """
    colonnes = (
        ("realise", ("i1", "i2", "i3", "i4"),
         ("st.demontre", "st.demontre", "st.demontre", "st.demontre")),
        ("encours", ("i5", "i6", "i7", "i8"),
         ("st.prototype", "st.prototype", "st.confirmer", "st.prototype")),
        ("avenir", ("i9", "i10", "i11", "i12", "i13"),
         ("st.intention", "st.confirmer", "st.intention", "st.intention", "st.confirmer")),
    )

    bande = "".join(
        f'      <div class="b-{cle}"><strong>{len(items)}</strong>'
        f'<span data-t="avanc.{cle}">{t("avanc." + cle)}</span></div>\n'
        for cle, items, _badges in colonnes)

    grille = ""
    for cle, items, badges in colonnes:
        corps = "".join(
            f'        <div class="avanc-item">\n'
            f'          <span class="avanc-badge st-{badge.split(".")[1]}" '
            f'data-t="avanc.{badge}">{t("avanc." + badge)}</span>\n'
            f'          <p data-t="avanc.{item}">{t("avanc." + item)}</p>\n'
            f'        </div>\n'
            for item, badge in zip(items, badges))
        grille += (f'      <article class="verre avanc-col avanc-{cle}">\n'
                   f'        <h2 data-t="avanc.{cle}">{t("avanc." + cle)}</h2>\n'
                   + corps + '      </article>\n')

    legende = " · ".join(
        f'<span class="avanc-badge st-{s_}" data-t="avanc.st.{s_}">{t("avanc.st." + s_)}</span>'
        for s_ in PAGES["avanc"]["statuts"])

    corps = bloc(
        f"""{badge('avanc')}
      <h1 style="margin:1.1rem 0 0" data-t="avanc.titre">{t('avanc.titre')}</h1>
      <p class="lead" style="margin-top:1.2rem" data-t="avanc.intro">{t('avanc.intro')}</p>
      <div class="avanc-bande">
{bande}      </div>""", "")

    corps += f"""
  <section class="section">
    <div class="avanc-grille">
{grille}    </div>
    <p class="mono faible" style="margin-top:1.6rem; font-size:.72rem">
      <span data-t="avanc.legende">{t('avanc.legende')}</span> {legende}
    </p>
    <p class="lead" style="margin-top:1rem; max-width:70ch" data-t="avanc.note">{t('avanc.note')}</p>
    <p style="margin-top:1.6rem">
      <a href="rexoia.html" class="bouton" data-t="avanc.cta">{t('avanc.cta')}</a>
    </p>
  </section>"""

    return enveloppe("avanc", corps, t("avanc.titre"), t("avanc.intro"))


def page_cabinet() -> str:
    p = PAGES["cabinet"]

    icones = {
        1: '<path d="M11 4a7 7 0 1 0 4.9 12L21 21"/><path d="M8 11h6M11 8v6"/>',
        2: '<path d="M4 5h11a3 3 0 0 1 3 3v5a3 3 0 0 1-3 3H9l-4 3v-3H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Z"/><path d="M8 11h4"/>',
        3: '<path d="M12 20v-5"/><path d="M8.5 12.5a5 5 0 0 1 7 0"/><path d="M5.5 9.5a9 9 0 0 1 13 0"/><circle cx="12" cy="17" r="1.4" fill="#d4af37" stroke="none"/>',
        4: '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4"/><path d="M9.5 13l1.8 1.8 3.2-3.6"/>',
    }

    def svg(i: int) -> str:
        return (f'<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#d4af37" '
                f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" '
                f'aria-hidden="true">{icones[i]}</svg>')

    visuel = f"""      <figure class="profondeur" style="margin:0">
        <div class="cadre-neon">
{img("cabinet-services.jpg", "Bureau de travail réel : plans dépliés, ordinateur portable, tasse et plante",
     "")}
        </div>
        <figcaption class="mono faible" style="font-size:.64rem; margin-top:.8rem; letter-spacing:.1em" data-t="cabinet.figure_leg">{t('cabinet.figure_leg')}</figcaption>
      </figure>"""

    corps = bloc(
        f"""<p class="etiq" data-t="cabinet.etiq">{t('cabinet.etiq')}</p>
      <h1 style="margin:.6rem 0 0" data-t="cabinet.titre">{t('cabinet.titre')}</h1>
      <p class="claim" style="margin:1.5rem 0 0" data-t="cabinet.claim_t">{t('cabinet.claim_t')}</p>
      <p class="lead" style="margin-top:1.2rem" data-t="cabinet.claim_d">{t('cabinet.claim_d')}</p>""",
        visuel)

    # ── Texte de positionnement fourni par Anton (5 décembre) ────────────────
    impact = f"""
<section class="section">
  <div class="encart-impact reveler">
    <p class="etiq" style="color:#d4af37; margin-bottom:.6rem">Modèle économique</p>
    <p style="margin:0" data-t="cabinet.impact">{t('cabinet.impact')}</p>
  </div>
</section>"""

    lignes_philo = "".join(f"""
    <div class="philo-ligne reveler">
      <p class="philo-gauche"><span class="philo-croix" aria-hidden="true">×</span><span data-t="cabinet.r{i}g">{t(f'cabinet.r{i}g')}</span></p>
      <p class="philo-droite"><span class="philo-coche" aria-hidden="true">✓</span><span data-t="cabinet.r{i}d">{t(f'cabinet.r{i}d')}</span></p>
    </div>""" for i in (1, 2, 3, 4))

    philo = f"""
<section class="section">
  <div class="section-titre reveler">
    <p class="etiq" data-t="cabinet.phil_t">{t('cabinet.phil_t')}</p>
  </div>
  <div class="philo reveler">
    <div class="philo-entete">
      <p class="mono" data-t="cabinet.th1">{t('cabinet.th1')}</p>
      <p class="mono" data-t="cabinet.th2">{t('cabinet.th2')}</p>
    </div>{lignes_philo}
  </div>
</section>"""

    def puces_niveau(cle):
        # une clé par puce : le changement de langue doit les traduire aussi
        return "".join(f'<li data-t="{cle}{i}">{t(f"{cle}{i}")}</li>'
                       for i in (1, 2, 3) if t(f"{cle}{i}").strip())

    niveaux = f"""
<section class="section">
  <div class="section-titre reveler">
    <p class="etiq" data-t="cabinet.niv_t">{t('cabinet.niv_t')}</p>
  </div>
  <div class="niveaux">
    <article class="niveau reveler">
      <p class="niveau-num mono">01</p>
      <h2 class="niveau-titre" data-t="cabinet.n1t">{t('cabinet.n1t')}</h2>
      <p class="niveau-sous" data-t="cabinet.n1s">{t('cabinet.n1s')}</p>
      <ul class="puces">{puces_niveau('cabinet.n1p')}</ul>
    </article>
    <article class="niveau reveler">
      <p class="niveau-num mono">02</p>
      <h2 class="niveau-titre" data-t="cabinet.n2t">{t('cabinet.n2t')}</h2>
      <p class="niveau-sous" data-t="cabinet.n2s">{t('cabinet.n2s')}</p>
      <ul class="puces">{puces_niveau('cabinet.n2p')}</ul>
    </article>
    <article class="niveau reveler">
      <p class="niveau-num mono">03</p>
      <h2 class="niveau-titre" data-t="cabinet.n3t">{t('cabinet.n3t')}</h2>
      <p class="niveau-sous" data-t="cabinet.n3s">{t('cabinet.n3s')}</p>
      <ul class="puces">{puces_niveau('cabinet.n3p')}</ul>
    </article>
  </div>
  <p style="text-align:center; margin-top:2.2rem">
    <a href="mailto:StationRealia@proton.me" class="bouton" data-t="cabinet.cta_diag">{t('cabinet.cta_diag')}</a>
  </p>
</section>"""

    # Le bloc éthique : encart distinct, bordé d'or.
    corps += f"""
{impact}
{philo}
{niveaux}
  <section class="section">
    <div class="encart-ethique reveler" style="padding:1.9rem">
      <p class="etiq" style="color:#f2c65a" data-t="cabinet.ethique_t">{t('cabinet.ethique_t')}</p>
      <p style="margin:0" data-t="cabinet.ethique">{t('cabinet.ethique')}</p>
    </div>
  </section>
"""

    # Les deux piliers, côte à côte : c'est la première chose qu'un client doit lire.
    corps += f"""
    <section class="section">
      <p class="etiq" data-t="cabinet.pilier_t">{t('cabinet.pilier_t')}</p>
      <div class="duo" style="margin-top:1.3rem">
        <article class="verre carte reveler">
          <p class="etiq" style="color:#7fe7ff; margin-bottom:.4rem">01</p>
          <h2 style="font-size:1.15rem" data-t="cabinet.pilier1_t">{t('cabinet.pilier1_t')}</h2>
          <p data-t="cabinet.pilier1_d">{t('cabinet.pilier1_d')}</p>
        </article>
        <article class="verre carte reveler">
          <p class="etiq" style="color:#f2c65a; margin-bottom:.4rem">02</p>
          <h2 style="font-size:1.15rem" data-t="cabinet.pilier2_t">{t('cabinet.pilier2_t')}</h2>
          <p data-t="cabinet.pilier2_d">{t('cabinet.pilier2_d')}</p>
        </article>
      </div>
    </section>
"""

    # Les quatre domaines, sur deux colonnes.
    cartes = "\n".join(f"""      <article class="carte-pro reveler">
        <div class="carte-tete">{svg(i)}<span class="carte-num">0{i}</span></div>
        <h3 data-t="cabinet.c{i}t">{t(f'cabinet.c{i}t')}</h3>
        <p class="carte-sous" data-t="cabinet.c{i}s">{t(f'cabinet.c{i}s')}</p>
        <p data-t="cabinet.c{i}d">{t(f'cabinet.c{i}d')}</p>
      </article>""" for i in (1, 2, 3, 4))

    corps += f"""
  <section class="section">
    <p class="etiq" data-t="cabinet.autres_t">{t('cabinet.autres_t')}</p>
    <p class="mono faible" style="font-size:.62rem; letter-spacing:.1em; margin-top:.2rem" data-t="cabinet.domaine_t">{t('cabinet.domaine_t')}</p>
    <div class="quatuor" style="margin-top:1.4rem">
{cartes}
    </div>
  </section>
"""

    # Études de terrain et accessibilité PMR, avec le visuel mesuré.
    puces = "".join(f'<li>{x}</li>' for x in t("cabinet.pmr_puces").split("|"))
    corps += f"""
  <section class="split inverse">
    <div class="split-texte reveler">
      <p class="etiq" data-t="cabinet.pmr_t">{t('cabinet.pmr_t')}</p>
      <p data-t="cabinet.pmr_d" style="margin-top:1rem">{t('cabinet.pmr_d')}</p>
      <ul class="puces">{puces}</ul>
        <p style="margin-top:1.15rem; padding-left:.9rem; border-left:2px solid rgba(0,245,255,.45); font-size:.92rem; line-height:1.65; color:var(--doux)"
           data-t="cabinet.pmr_ia">{t('cabinet.pmr_ia')}</p>
    </div>
    <div class="split-visuel reveler">
      <figure class="profondeur" style="margin:0">
        <div class="cadre-neon">
{img("cabinet-pmr.jpg", "Personne en fauteuil roulant franchissant un seuil plat, large ouverture en bois", "")}
        </div>
        <figcaption class="mono faible" style="font-size:.64rem; margin-top:.8rem; letter-spacing:.1em" data-t="cabinet.pmr_leg">{t('cabinet.pmr_leg')}</figcaption>
      </figure>
    </div>
  </section>
"""

    # L'offre : équipe d'assistants spécialisés (aucun jargon technique).
    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Offre</p>
      <h2 style="max-width:30ch" data-t="cabinet.offre_t">{t('cabinet.offre_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="cabinet.offre_d">{t('cabinet.offre_d')}</p>
    </div>
  </section>

  <section class="section">
    <p class="etiq" data-t="cabinet.met_t">{t('cabinet.met_t')}</p>
    <p style="margin-top:.9rem; max-width:64ch; color:var(--doux)" data-t="cabinet.met_d">{t('cabinet.met_d')}</p>
    <div class="trio" style="margin-top:1.6rem">
      <article class="verre carte reveler">
        <span class="etat encours" data-t="cabinet.m1t">{t('cabinet.m1t')}</span>
        <p data-t="cabinet.m1d">{t('cabinet.m1d')}</p>
      </article>
      <article class="verre carte reveler">
        <span class="etat next" data-t="cabinet.m2t">{t('cabinet.m2t')}</span>
        <p data-t="cabinet.m2d">{t('cabinet.m2d')}</p>
      </article>
      <article class="verre carte reveler">
        <span class="etat avenir" data-t="cabinet.m3t">{t('cabinet.m3t')}</span>
        <p data-t="cabinet.m3d">{t('cabinet.m3d')}</p>
      </article>
    </div>
  </section>

  <section class="section">
    <p class="etiq" data-t="cabinet.ben_t">{t('cabinet.ben_t')}</p>
    <div class="trio" style="margin-top:1.4rem">
      <article class="verre carte reveler">
        <h3 data-t="cabinet.b1t">{t('cabinet.b1t')}</h3>
        <p data-t="cabinet.b1d">{t('cabinet.b1d')}</p>
      </article>
      <article class="verre carte reveler">
        <h3 data-t="cabinet.b2t">{t('cabinet.b2t')}</h3>
        <p data-t="cabinet.b2d">{t('cabinet.b2d')}</p>
      </article>
      <article class="verre carte reveler">
        <h3 data-t="cabinet.b3t">{t('cabinet.b3t')}</h3>
        <p data-t="cabinet.b3d">{t('cabinet.b3d')}</p>
      </article>
    </div>
  </section>

  <section class="section" style="text-align:center">
    <a href="mailto:StationRealia@proton.me" class="bouton" data-t="cabinet.cta_audit">{t('cabinet.cta_audit')}</a>
  </section>
"""

    # Prise de contact.
    corps += f"""
  <section class="section" id="contact">
    <div class="encart-contact reveler" style="padding:1.9rem; text-align:center">
      <h2 style="font-size:1.4rem; margin-bottom:.7rem" data-t="cabinet.contact_t">{t('cabinet.contact_t')}</h2>
      <p style="margin:0 auto 1.5rem; max-width:52ch" data-t="cabinet.contact">{t('cabinet.contact')}</p>
      <a href="mailto:StationRealia@proton.me" class="bouton" data-t="cabinet.cta">{t('cabinet.cta')}</a>
      <p class="mono faible" style="font-size:.68rem; margin-top:1rem; letter-spacing:.1em">StationRealia@proton.me</p>
    </div>
  </section>
"""
    return enveloppe("cabinet", corps, t("cabinet.titre")[:60], t("cabinet.intro")[:150])


def page_wishlist() -> str:
    """My Setup & Wishlist — shell vide, setup-wishlist.js remplit.

    Toujours zéro matériel dans le HTML : data/setup.json est la seule source,
    partagée avec la future application mobile.
    """
    pays = "".join(
        f'        <button type="button" class="btn-pays" data-pays="{code}" aria-pressed="false">'
        f'{drapeau} {nom}</button>\n'
        for code, drapeau, nom in (("FR", "🇫🇷", "France"), ("BR", "🇧🇷", "Brasil"),
                                    ("GLOBAL", "🌍", "Global")))

    corps = f"""
  <section class="section">
    {badge('wish')}
    <h1 style="margin:1.1rem 0 0" data-t="wish.titre">{t('wish.titre')}</h1>
    <p class="lead" style="margin-top:1.2rem; max-width:66ch" data-t="wish.lead">{t('wish.lead')}</p>
    <div class="region-barre" role="group" aria-label="{t('wish.b_region')}">
      <span class="etq-region" data-t="wish.b_region">{t('wish.b_region')}</span>
{pays}    </div>

    <div class="encart-soutien" id="soutenir">
      <h2 data-t="wish.soutien_t">{t('wish.soutien_t')}</h2>
      <p class="objet" id="objet-retenu" aria-live="polite"></p>
      <div class="liens-soutien" id="liens-soutien"></div>
      <p class="mention-legale" data-t="commun.sponsors_note">{t('commun.sponsors_note')}</p>
    </div>
  </section>

  <section class="section" id="besoins">
    <div class="section-titre reveler">
      <p class="etiq" data-t="wish.besoins_etiq">{t('wish.besoins_etiq')}</p>
      <h2 data-t="wish.besoins_t">{t('wish.besoins_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="wish.besoins_d">{t('wish.besoins_d')}</p>
      <p class="compte-besoins" id="compte-besoins"></p>
    </div>
    <div class="liste-besoins" id="liste-besoins" aria-live="polite"></div>
    <p class="mention-legale" data-t="commun.amazon_mention">{t('commun.amazon_mention')}</p>
  </section>

  <section class="section" id="setup">
    <div class="section-titre reveler">
      <p class="etiq" data-t="wish.setup_etiq">{t('wish.setup_etiq')}</p>
      <h2 data-t="wish.setup_t">{t('wish.setup_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="wish.setup_d">{t('wish.setup_d')}</p>
    </div>
    <div class="onglets" id="onglets-setup" role="group"></div>
    <div class="grille-setup" id="grille-setup" aria-live="polite"></div>
    <p class="note-donnees" id="note-setup"></p>
  </section>

  <section class="section" style="text-align:center">
    <a href="index.html#financer" class="bouton" data-t="commun.soutenir">{t('commun.soutenir')}</a>
    <p class="mono faible" style="margin-top:1.4rem; font-size:.8rem">
      <a href="boutique.html">Boutique</a> ·
      <a href="meta-projet-social.html">Projet social</a> ·
      <a href="cabinet.html">Devenir partenaire</a>
    </p>
  </section>
"""
    return enveloppe("wish", corps, t("wish.titre")[:60], t("wish.lead")[:150])


def page_boutique() -> str:
    """Centre commercial agnostique : la page ne contient AUCUN produit.

    Elle pose la coquille (région, recherche, onglets, grilles vides) et
    boutique.js remplit à partir de data/partners.json et data/catalog.json.
    Une application mobile lira les mêmes fichiers.
    """
    onglets = "".join(
        f'        <button type="button" class="onglet" data-cat="{cat}" '
        f'aria-pressed="{"true" if cat == "all" else "false"}" '
        f'data-t="boutique.{cle}">{t("boutique." + cle)}</button>\n'
        for cle, cat in (("b_cat_all", "all"), ("b_cat_maker", "maker"), ("b_cat_gift", "gift"),
                         ("b_cat_tech", "tech"), ("b_cat_culture", "culture"),
                         ("b_cat_local", "local"), ("b_cat_reexp", "reexp")))

    pays = "".join(
        f'        <button type="button" class="btn-pays" data-pays="{code}" aria-pressed="false">'
        f'{drapeau} {nom}</button>\n'
        for code, drapeau, nom in (("FR", "🇫🇷", "France"), ("BR", "🇧🇷", "Brasil"),
                                    ("GLOBAL", "🌍", "Global")))

    corps = f"""
  <section class="section">
    {badge('boutique')}
    <h1 style="margin:1.1rem 0 0" data-t="boutique.titre">{t('boutique.titre')}</h1>
    <p class="lead" style="margin-top:1.2rem; max-width:66ch" data-t="boutique.lead">{t('boutique.lead')}</p>
    <p class="mention-affiliation" id="mention-affiliation" style="max-width:72ch"
       data-t="boutique.mention">{t('boutique.mention')}</p>
    <div class="region-barre" role="group" aria-label="{t('boutique.b_region')}">
      <span class="etq-region" data-t="boutique.b_region">{t('boutique.b_region')}</span>
{pays}    </div>
  </section>

  <section class="section" id="partenaires">
    <div class="section-titre reveler">
      <p class="etiq" data-t="boutique.b_part_etiq">{t('boutique.b_part_etiq')}</p>
      <h2 data-t="boutique.b_part_t">{t('boutique.b_part_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="boutique.b_part_d">{t('boutique.b_part_d')}</p>
    </div>
    <div class="grille-partenaires" id="grille-partenaires" aria-live="polite"></div>
    <p class="mention-legale" data-t="commun.amazon_mention">{t('commun.amazon_mention')}</p>
  </section>

  <section class="section" id="catalogue" data-ancre="reexpedition">
    <div class="section-titre reveler">
      <p class="etiq">Catalogue</p>
      <h2 data-t="boutique.b_prod_t">{t('boutique.b_prod_t')}</h2>
    </div>
    <div class="barre-recherche">
      <input id="champ-recherche" type="search" autocomplete="off"
             placeholder="{t('boutique.b_rech_ph')}" aria-label="{t('boutique.b_rech_ph')}" />
      <span class="compte" id="compte-resultats"></span>
    </div>
    <div class="onglets" role="group">
{onglets}    </div>
    <div class="grille-produits" id="grille-produits" aria-live="polite"></div>

    <div class="panneau-reexp" id="reexpedition" hidden>
      <h3 data-t="boutique.rx_t">{t('boutique.rx_t')}</h3>
      <p class="lead" style="margin:.6rem 0 1.2rem; max-width:64ch" data-t="boutique.rx_d">{t('boutique.rx_d')}</p>
      <ol class="etapes-reexp">
        <li data-t="boutique.rx_1">{t('boutique.rx_1')}</li>
        <li data-t="boutique.rx_2">{t('boutique.rx_2')}</li>
        <li data-t="boutique.rx_3">{t('boutique.rx_3')}</li>
        <li data-t="boutique.rx_4">{t('boutique.rx_4')}</li>
      </ol>
      <p class="note-donnees" data-t="boutique.rx_note">{t('boutique.rx_note')}</p>
    </div>
    <p class="b_compare_hint note-donnees" data-t="boutique.b_compare_hint">{t('boutique.b_compare_hint')}</p>
    <p class="note-donnees" id="note-donnees"></p>
  </section>

  <div class="barre-comparer" id="barre-comparer" hidden>
    <span id="comparer-compte"></span>
    <button type="button" id="comparer-lancer" disabled data-t="boutique.b_compare_go">{t('boutique.b_compare_go')}</button>
  </div>

  <div class="tiroir" id="tiroir-offres" hidden role="dialog" aria-modal="true" aria-labelledby="tiroir-titre">
    <div class="panneau">
      <button type="button" class="fermer" id="tiroir-fermer" data-t="boutique.b_fermer">{t('boutique.b_fermer')}</button>
      <h2 id="tiroir-titre"></h2>
      <div id="tiroir-corps"></div>
    </div>
  </div>

  <div class="compare-modal" id="compare-modal" hidden role="dialog" aria-modal="true">
    <div class="boite">
      <button type="button" class="fermer" id="compare-fermer" data-t="boutique.b_fermer">{t('boutique.b_fermer')}</button>
      <table id="compare-table"></table>
    </div>
  </div>

  <section class="section" style="text-align:center">
    <a href="index.html#financer" class="bouton" data-t="boutique.b_cta">{t('boutique.b_cta')}</a>
    <p class="mono faible" style="margin-top:1.4rem; font-size:.8rem">
      <a href="meta-projet-social.html">Projet social</a> ·
      <a href="setup-wishlist.html">My Setup &amp; Wishlist</a> ·
      <a href="cabinet.html">Devenir partenaire local</a>
    </p>
  </section>
  <p id="annonce" aria-live="polite" style="position:absolute;left:-9999px"></p>
"""
    return enveloppe("boutique", corps, t("boutique.titre")[:60], t("boutique.lead")[:150])



def page_blueprint() -> str:
    p = PAGES["blueprint"]

    donut = (
        '      <div class="profondeur" style="display:grid; place-items:center; gap:1.4rem">\n'
        '        <div class="donut" role="img" aria-label="40 % trésorerie, 30 % rendement, 20 % R&D, 10 % mécénat"></div>\n'
        '        <div class="legende-donut">\n'
        f'          <span><i style="background:#8b5cf6"></i>40 % <em data-t="blueprint.w40">{t("blueprint.w40")}</em></span>\n'
        f'          <span><i style="background:#d4af37"></i>30 % <em data-t="blueprint.w30">{t("blueprint.w30")}</em></span>\n'
        f'          <span><i style="background:#a855f7"></i>20 % <em data-t="blueprint.w20">{t("blueprint.w20")}</em></span>\n'
        f'          <span><i style="background:#ffd166"></i>10 % <em data-t="blueprint.w10">{t("blueprint.w10")}</em></span>\n'
        '        </div>\n'
        '      </div>')

    corps = bloc(
        f"""{badge('blueprint')}
      <h1 style="margin:1.1rem 0 0" data-t="blueprint.titre">{t('blueprint.titre')}</h1>
      <p class="lead" style="margin-top:1.2rem" data-t="blueprint.sous">{t('blueprint.sous')}</p>""",
        donut)

    corps += f"""
  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Trajectoire</p>
      <h2 style="max-width:26ch" data-t="blueprint.accroche">{t('blueprint.accroche')}</h2>
    </div>
    <div class="trio" style="margin-top:1.6rem">
      <article class="verre carte reveler">
        <span class="etat encours" data-t="blueprint.e1s">{t('blueprint.e1s')}</span>
        <h3 data-t="blueprint.e1t">{t('blueprint.e1t')}</h3>
        <p data-t="blueprint.e1d">{t('blueprint.e1d')}</p>
      </article>
      <article class="verre carte reveler">
        <span class="etat next" data-t="blueprint.e2s">{t('blueprint.e2s')}</span>
        <h3 data-t="blueprint.e2t">{t('blueprint.e2t')}</h3>
        <p data-t="blueprint.e2d">{t('blueprint.e2d')}</p>
      </article>
      <article class="verre carte reveler">
        <span class="etat avenir" data-t="blueprint.e3s">{t('blueprint.e3s')}</span>
        <h3 data-t="blueprint.e3t">{t('blueprint.e3t')}</h3>
        <p data-t="blueprint.e3d">{t('blueprint.e3d')}</p>
      </article>
    </div>
  </section>

  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Géographie</p>
      <h2 data-t="blueprint.axe_t">{t('blueprint.axe_t')}</h2>
      <p class="lead" style="margin-top:1rem; max-width:64ch" data-t="blueprint.axe_d">{t('blueprint.axe_d')}</p>
      <p style="margin-top:.9rem; max-width:64ch; color:var(--doux)" data-t="blueprint.axe_d2">{t('blueprint.axe_d2')}</p>
    </div>
  </section>
"""

    corps += f"""
    <section class="section">
      <div class="verre-clair reveler" style="padding:2rem">
      <p class="etiq" data-t="blueprint.tr_titre">{t('blueprint.tr_titre')}</p>
      <p style="color:var(--doux); max-width:52rem" data-t="blueprint.tr_txt">{t('blueprint.tr_txt')}</p>
      <ul class="points">
        <li data-t="blueprint.tr_1">{t('blueprint.tr_1')}</li>
        <li data-t="blueprint.tr_2">{t('blueprint.tr_2')}</li>
        <li data-t="blueprint.tr_3">{t('blueprint.tr_3')}</li>
      </ul>
      <p class="mentions" style="margin-top:1.4rem; text-align:left" data-t="blueprint.tr_note">{t('blueprint.tr_note')}</p>
    </div>
  </section>

  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Architecture</p>
      <h2 data-t="blueprint.archi_titre">{t('blueprint.archi_titre')}</h2>
      <p class="lead" style="margin-top:1rem" data-t="blueprint.archi_lead">{t('blueprint.archi_lead')}</p>
    </div>
    <div class="duo">
      <article class="verre carte reveler">
        <h3 data-t="blueprint.r1t">{t('blueprint.r1t')}</h3>
        <p data-t="blueprint.r1d">{t('blueprint.r1d')}</p>
      </article>
      <article class="verre carte reveler">
        <h3 data-t="blueprint.r2t">{t('blueprint.r2t')}</h3>
        <p data-t="blueprint.r2d">{t('blueprint.r2d')}</p>
      </article>
    </div>
  </section>

  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Structure juridique</p>
      <h2 data-t="blueprint.jur_titre">{t('blueprint.jur_titre')}</h2>
      <p class="lead" style="margin-top:1rem" data-t="blueprint.jur_lead">{t('blueprint.jur_lead')}</p>
    </div>
    <div class="juridique reveler">
      <article class="verre carte">
        <span class="rang">01</span>
        <h3 data-t="blueprint.ong_t">{t('blueprint.ong_t')}</h3>
        <p data-t="blueprint.ong_d">{t('blueprint.ong_d')}</p>
      </article>
      <div class="lien-juridique">
        <span class="trait"></span>
        <span class="mono" data-t="blueprint.flux">{t('blueprint.flux')}</span>
        <span class="trait"></span>
      </div>
      <article class="verre carte">
        <span class="rang">02</span>
        <h3 data-t="blueprint.holding_t">{t('blueprint.holding_t')}</h3>
        <p data-t="blueprint.holding_d">{t('blueprint.holding_d')}</p>
      </article>
    </div>
  </section>

  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Waterfall</p>
      <h2 data-t="blueprint.wf_titre">{t('blueprint.wf_titre')}</h2>
      <p class="lead" style="margin-top:1rem" data-t="blueprint.wf_lead">{t('blueprint.wf_lead')}</p>
    </div>
    <div class="waterfall reveler">
      <div class="part w40"><strong>40 %</strong><span data-t="blueprint.w40">{t('blueprint.w40')}</span><p data-t="blueprint.w40d">{t('blueprint.w40d')}</p></div>
      <div class="part w30"><strong>30 %</strong><span data-t="blueprint.w30">{t('blueprint.w30')}</span><p data-t="blueprint.w30d">{t('blueprint.w30d')}</p></div>
      <div class="part w20"><strong>20 %</strong><span data-t="blueprint.w20">{t('blueprint.w20')}</span><p data-t="blueprint.w20d">{t('blueprint.w20d')}</p></div>
      <div class="part w10"><strong>10 %</strong><span data-t="blueprint.w10">{t('blueprint.w10')}</span><p data-t="blueprint.w10d">{t('blueprint.w10d')}</p></div>
    </div>
  </section>

  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Tech-for-equity</p>
      <h2 data-t="blueprint.tech_titre">{t('blueprint.tech_titre')}</h2>
      <p class="lead" style="margin-top:1rem" data-t="blueprint.tech_lead">{t('blueprint.tech_lead')}</p>
    </div>
    <div class="trio">
      <article class="verre carte palier reveler">
        <h3 data-t="blueprint.tier1">{t('blueprint.tier1')}</h3>
        <p data-t="blueprint.tier1d">{t('blueprint.tier1d')}</p>
      </article>
      <article class="verre carte palier reveler">
        <h3 data-t="blueprint.tier2">{t('blueprint.tier2')}</h3>
        <p data-t="blueprint.tier2d">{t('blueprint.tier2d')}</p>
      </article>
      <article class="verre carte palier reveler">
        <h3 data-t="blueprint.tier3">{t('blueprint.tier3')}</h3>
        <p data-t="blueprint.tier3d">{t('blueprint.tier3d')}</p>
      </article>
    </div>
  </section>

  <section class="split inverse">
    <div class="split-texte reveler">
      <p class="etiq">Réseau</p>
      <h2 data-t="blueprint.archi_titre">{t('blueprint.archi_titre')}</h2>
      <p data-t="blueprint.archi_lead">{t('blueprint.archi_lead')}</p>
    </div>
    <div class="split-visuel reveler">
      <figure class="profondeur" style="margin:0">
        <div class="cadre-neon">
          <img src="assets/blueprint-reseau.jpg" alt="Réseau de R'Station reliées par des arcs lumineux" loading="lazy" />
        </div>
        <figcaption class="mono faible" style="font-size:.66rem; margin-top:.7rem">R'Station Network — modèle réticulaire</figcaption>
      </figure>
    </div>
  </section>

  <section class="section">
    <div class="section-titre reveler">
      <p class="etiq">Roadmap</p>
      <h2 data-t="blueprint.road_titre">{t('blueprint.road_titre')}</h2>
    </div>
    <ol class="roadmap reveler">
      <li><span class="rangee">P0</span><div><h3 data-t="blueprint.p0t">{t('blueprint.p0t')}</h3><p data-t="blueprint.p0d">{t('blueprint.p0d')}</p></div></li>
      <li><span class="rangee">P1</span><div><h3 data-t="blueprint.p1t">{t('blueprint.p1t')}</h3><p data-t="blueprint.p1d">{t('blueprint.p1d')}</p></div></li>
      <li><span class="rangee">P2</span><div><h3 data-t="blueprint.p2t">{t('blueprint.p2t')}</h3><p data-t="blueprint.p2d">{t('blueprint.p2d')}</p></div></li>
      <li><span class="rangee">P3</span><div><h3 data-t="blueprint.p3t">{t('blueprint.p3t')}</h3><p data-t="blueprint.p3d">{t('blueprint.p3d')}</p></div></li>
    </ol>
    <p class="mentions" style="margin-top:2rem; text-align:left" data-t="blueprint.legal">{t('blueprint.legal')}</p>
  </section>

  <section class="section" style="text-align:center">
    <a href="meta-projet-social.html" class="bouton" data-t="blueprint.cta">{t('blueprint.cta')}</a>
  </section>
"""
    return enveloppe("blueprint", corps, t("blueprint.titre")[:60], t("blueprint.sous")[:150])


# ===========================================================================
def nettoyer_html(html: str) -> str:
    """Deux corrections que html-validate signalait sur les douze pages.

    1. `<meta />`, `<link />`, `<img />` : la barre oblique finale est une
       syntaxe XHTML. En HTML5 on ferme sans, et le navigateur n'a rien à
       deviner.
    2. `&` nu dans le texte doit s'écrire `&amp;`, sinon il est lu comme le
       début d'une entité.
    """
    html = re.sub(r"<(meta|link|img|br|source|input)((?:[^>])*?)\s*/>", r"<\1\2>", html)
    html = re.sub(r"&(?!(?:[a-zA-Z][a-zA-Z0-9]{1,10}|#\d{1,6}|#x[0-9a-fA-F]{1,6});)", "&amp;", html)
    # La balise de vérification Google est fournie avec sa barre oblique finale.
    # Le nettoyage ci-dessus la retire ; on la remet à l'identique, pour cette
    # balise uniquement — c'est la chaîne que Google doit retrouver telle quelle.
    html = html.replace(
        f'<meta name="google-site-verification" content="{GOOGLE_VERIF}">',
        f'<meta name="google-site-verification" content="{GOOGLE_VERIF}" />')

    # Les deux imports de modules vivent dans des blocs qui ne sont pas des
    # f-strings : le numéro de version y restait écrit « {VERSION} », donc le
    # navigateur demandait « hero3d.js?v={VERSION} » et récoltait un 404.
    html = html.replace("{VERSION}", VERSION)
    # espaces en fin de ligne : invisibles à l'écran, signalés par le validateur
    html = "\n".join(ligne.rstrip() for ligne in html.split("\n"))
    return html


def _libelle(fichier: str) -> tuple:
    """Libellé d'une page et sa clé de traduction, pour que le plan du site
    change de langue comme le reste (sans data-t, il resterait en français)."""
    for o in ORIENT:
        if o[0] == fichier:
            return o[2][FR], o[1]
    page = next((x[0] for x in ORDRE if x[1] == fichier), "")
    for cle in (f"{page}.titre", f"{page}.c_titre"):
        if cle in TOUS:
            return t(cle), cle
    return fichier, ""


def page_plan() -> str:
    """Plan du site (7 décembre) : demandé en relecture, « un plan du site serait
    très utile ». Trois colonnes par usage, chaque entrée porte le titre réel."""
    groupes = [
        ("plan.g1", ["index.html", "architecte.html", "meta-projet-social.html",
                     "blueprint.html", "avancement.html"]),
        ("plan.g2", ["virtuel.html", "rexoia.html", "devkit.html",
                     "realiastation.html", "lunagalaxie.html", "app.html"]),
        ("plan.g3", ["cabinet.html", "boutique.html", "setup-wishlist.html",
                     "affiliations.html", "remerciements.html", "plan-du-site.html"]),
    ]
    blocs = []
    for cle_titre, fichiers in groupes:
        liens = "\n".join(
            f'          <li><a href="{f}"{f" data-t=\'{cle}\'" if cle else ""}>{lib}</a></li>'
            for f in fichiers for lib, cle in [_libelle(f)])
        blocs.append(f"""      <article class="plan-groupe reveler">
        <h2 data-t="{cle_titre}">{t(cle_titre)}</h2>
        <ul>
{liens}
        </ul>
      </article>""")
    corps = f"""    <section class="section">
      <div class="section-titre reveler">
        <p class="etiq">Navigation</p>
        <h1 data-t="plan.titre">{t('plan.titre')}</h1>
        <p class="lead" data-t="plan.lead">{t('plan.lead')}</p>
      </div>
      <div class="plan-grille">
{chr(10).join(blocs)}
      </div>
      <p class="plan-aide reveler" data-t="plan.aide">{t('plan.aide')}</p>
    </section>
"""
    return enveloppe("plan", corps, t("plan.titre"), t("plan.lead"))


def page_merci() -> str:
    """Remerciements : un mur de noms, alimenté par MERCI_MEMBRES.

    Ajouter une personne = une ligne dans contenu_1.MERCI_MEMBRES (nom, clé du
    rôle, clé du texte, lien). Aucun nom n'est cité sans accord, et la page dit
    elle-même qu'elle reste ouverte.
    """
    cartes = []
    for nom, cle_role, cle_texte, lien in MERCI_MEMBRES:
        titre = f'<a href="{lien}">{e(nom)}</a>' if lien else e(nom)
        cartes.append(f"""      <article class="merci-carte reveler">
        <h2 class="merci-nom">{titre}</h2>
        <p class="merci-role" data-t="{cle_role}">{t(cle_role)}</p>
        <p class="merci-texte" data-t="{cle_texte}">{t(cle_texte)}</p>
      </article>""")
    corps = f"""    <section class="section">
      <div class="section-titre reveler">
        <p class="etiq">Merci</p>
        <h1 data-t="merci.titre">{t('merci.titre')}</h1>
        <p class="lead" data-t="merci.lead">{t('merci.lead')}</p>
      </div>
      <div class="merci-mur">
{chr(10).join(cartes)}
      </div>
      <p class="merci-fin reveler" data-t="merci.fin">{t('merci.fin')}</p>
    </section>
"""
    return enveloppe("merci", corps, t("merci.titre"), t("merci.lead"))


def main() -> None:
    pages = {
        "index": page_index(),
        "virtuel": page_virtuel(),
        "neuroexo": page_simple(
            "neuroexo",
            img("neuroexo-harnais.jpg", "Ceinture et baudrier techniques posés sur un fond noir",
                "Le harnais, avant montage"),
            img("neuroexo-blanking.jpg", "Chronogramme de stimulation et de signal EMG",
                "Stimulation et fenêtre de blanking"),
            journal_n=3),
        "devkit": page_simple(
            "devkit",
            img("devkit-usine.jpg",
                "Couloir de serveurs aux lignes de lumière violette et dorée",
                "L'usine logicielle"),
            img("devkit-coffre.jpg",
                "Coffre ouvert et vide sous une lumière dorée",
                "Ce qu'on retire avant de publier"),
            journal_n=0, extra=REALIDEVKIT_CHIFFRES),
        "realia": page_simple(
            "realia",
            img("realia-station.jpg",
                "Poste de travail nocturne à trois écrans",
                "La station de production"),
            img("realia-production.jpg",
                "Chaîne de production holographique : écrans, storyboards et onde audio",
                "Ce que la station produit"),
            extra="""  <section class="section">
    <div class="verre-clair reveler" style="padding:1.8rem">
      <h2 style="font-size:1.3rem; margin-bottom:.6rem" data-t="realia.lien_titre">%s</h2>
      <p data-t="realia.lien_txt">%s</p>
      <a href="lunagalaxie.html" class="bouton-fantome" data-t="realia.lien_cta">%s</a>
    </div>
  </section>
""" % (t("realia.lien_titre"), t("realia.lien_txt"), t("realia.lien_cta"))),
        "luna": page_luna(),
        "social": page_social(),
        "blueprint": page_blueprint(),
        "archi": page_archi(),
        "app": page_app(),
        "avanc": page_avancement(),
        "cabinet": page_cabinet(),
        "wish": page_wishlist(),
        "boutique": page_boutique(),
        "plan": page_plan(),
        "merci": page_merci(),
    }

    ecrits = []
    for page, html in pages.items():
        fichier = [p for p in ORDRE if p[0] == page][0][1]
        (RACINE / fichier).write_text(nettoyer_html(html), encoding="utf-8")
        ecrits.append(fichier)
        print(f"  {fichier:26s} {len(html):>7} o")

    # affiliations.html est écrite à la main : elle ne sort pas de la boucle,
    # mais elle est publiée — elle doit donc figurer au sitemap.
    if (RACINE / "affiliations.html").is_file():
        ecrits.append("affiliations.html")

    # sitemap : écrit seulement quand le site est indexable, et retiré sinon
    # (un sitemap sur un site noindex est un faux préparatif).
    _sitemap = RACINE / "sitemap.xml"
    if INDEXATION:
        _r = ecrire_robots()
        print(f"  robots.txt                 {len(_r.read_text(encoding='utf-8')):>7} o (indexation ouverte, sitemap déclaré)")
        chemin = ecrire_sitemap(sorted(ecrits))
        print(f"  sitemap.xml                {len(chemin.read_text(encoding='utf-8')):>7} o "
              f"({len(ecrits)} URL, base {SITE_URL})")
    elif _sitemap.exists():
        _sitemap.unlink()
        print("  sitemap.xml                retiré (INDEXATION = False)")

    trad = {}
    for cle, valeurs in TOUS.items():
        trad[cle] = {"en": valeurs["en"], "pt": valeurs["pt"], "zh": valeurs["zh"]}
    trad["tiroir.suivant"] = {"en": "Next drawer", "pt": "Próxima gaveta", "zh": "下一个抽屉"}
    trad["tiroir.dernier"] = {"en": "Last drawer", "pt": "Última gaveta", "zh": "最后一个抽屉"}

    js = ("/* Généré par _source/generer.py — ne pas éditer à la main. */\n"
          "window.TRADUCTIONS = ")
    js += json.dumps(trad, ensure_ascii=False, indent=0).replace("\n", "")
    js += ";\n"
    (RACINE / "traductions.js").write_text(js, encoding="utf-8")

    # Balayage final : les pages écrites à la main (affiliations.html) passent
    # par le même nettoyage, sinon elles gardent la syntaxe XHTML.
    for f in RACINE.glob("*.html"):
        f.write_text(nettoyer_html(f.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"  traductions.js             {len(js):>7} o ({len(trad)} clés)")


if __name__ == "__main__":
    main()
