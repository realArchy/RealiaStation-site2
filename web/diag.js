/* ---- diagnostic lisible : ouvrir n'importe quelle page avec ?diag=1 --------
   Sert à mesurer sur la machine d'Anton ce qu'on ne peut pas mesurer d'ici :
   à la largeur de SA fenêtre, la navigation est-elle présente, et le bouton
   répond-il ? Le panneau se lit à bout de bras : gros caractères, contraste
   élevé, trois lignes de verdict possibles. Aucune écriture, aucune requête. */
(function () {
  if (!new URLSearchParams(location.search).has('diag')) return;

  var panneau = document.createElement('div');
  panneau.id = 'diag-station';
  panneau.style.cssText = [
    'position:fixed', 'left:0', 'bottom:0', 'right:0', 'z-index:2147483647',
    'margin:0', 'padding:18px 20px 20px',
    'background:#05020a', 'color:#fff',
    'font:600 17px/1.35 system-ui,-apple-system,Segoe UI,Roboto,sans-serif',
    'border-top:3px solid #00f5ff', 'box-shadow:0 -8px 30px #000c',
    'max-height:62vh', 'overflow:auto'
  ].join(';');
  document.body.appendChild(panneau);

  function lisible(sel) {
    var e = document.querySelector(sel);
    if (!e) return 'absent';
    var st = getComputedStyle(e), r = e.getBoundingClientRect();
    var ok = st.display !== 'none' && st.visibility !== 'hidden' &&
             st.opacity !== '0' && r.width > 0 && r.height > 0;
    return ok ? 'oui' : 'non';
  }

  function moteur() {
    var u = navigator.userAgent;
    if (/Firefox\//.test(u)) return 'Firefox';
    if (/Edg\//.test(u)) return 'Edge';
    if (/Chrome\//.test(u) && !/Chromium/.test(u)) return 'Chrome';
    if (/Safari\//.test(u) && !/Chrome/.test(u)) return 'Safari';
    return 'autre';
  }

  function mesurer() {
    var rail = lisible('.rail');
    var burger = lisible('#burger, .burger');
    var navigation = (rail === 'oui' || burger === 'oui');

    var verdict, couleur;
    if (!navigation) {
      verdict = 'PROBLÈME : AUCUNE NAVIGATION À CETTE LARGEUR';
      couleur = '#ff4d6d';
    } else if (burger === 'oui') {
      verdict = 'NAVIGATION OK PAR LE BOUTON — touche le bouton pour confirmer';
      couleur = '#eaff00';
    } else {
      verdict = 'NAVIGATION OK PAR LE MENU LATÉRAL';
      couleur = '#00f5ff';
    }

    panneau.innerHTML = '';
    var l1 = document.createElement('div');
    l1.textContent = 'Fenêtre : ' + innerWidth + ' × ' + innerHeight + ' px · ' + moteur();
    l1.style.cssText = 'font-size:22px;font-weight:800;letter-spacing:.3px;margin-bottom:6px';
    var l2 = document.createElement('div');
    l2.textContent = 'Menu latéral : ' + rail + ' · bouton menu : ' + burger;
    l2.style.marginBottom = '10px';
    var l3 = document.createElement('div');
    l3.textContent = verdict;
    l3.style.cssText = 'font-size:19px;font-weight:800;color:' + couleur +
                       ';padding:10px 12px;border:2px solid ' + couleur +
                       ';border-radius:10px;margin-bottom:10px';
    var l4 = document.createElement('div');
    l4.style.cssText = 'font-size:15px;color:#d0d0e0';
    l4.textContent = 'Si un bouton apparaît à droite, touche-le : le panneau doit s\u2019ouvrir. ' +
                     'Puis envoie une capture de cet encadré.';
    panneau.appendChild(l1); panneau.appendChild(l2); panneau.appendChild(l3); panneau.appendChild(l4);

    var burgerEl = document.querySelector('#burger, .burger');
    if (burgerEl) {
      burgerEl.addEventListener('click', function () {
        setTimeout(function () {
          // la source de vérité est l'attribut posé par menu-mobile.js
          var ouvert = (burgerEl.getAttribute('aria-expanded') === 'true') ||
                       document.querySelector('.menu-mobile.ouvert, .panneau.ouvert, nav.ouvert');
          var l5 = document.createElement('div');
          l5.style.cssText = 'margin-top:10px;font-size:20px;font-weight:800;' +
            'color:' + (ouvert ? '#00f5ff' : '#ff4d6d');
          l5.textContent = ouvert ? 'Bouton : le menu s\u2019ouvre — OK'
                                  : 'Bouton : RIEN NE S\u2019OUVRE';
          panneau.appendChild(l5);
        }, 350);
      }, { once: true });
    }
  }

  mesurer();
  var t;
  window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(mesurer, 250); });
})();
