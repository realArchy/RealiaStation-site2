/* ---- Repli 2D pour la scène « Flux · Cinématique · Harnais » --------------
   Constat du 5 décembre sur iPhone : la scène WebGL (#scene3d) devenait noire
   et sautait. Plutôt que de parier sur le GPU du téléphone, on dessine les
   trois étapes en Canvas 2D sous 700 px (ou si WebGL manque) : mêmes idées,
   aucun contexte graphique à négocier, aucune frame perdue.

     1 · Flux          impulsions cerveau → moelle → jambes, et retour
     2 · Cinématique   les trois articulations qui bougent, angles en degrés
     3 · Harnais       6 points de mesure sur le corps, qui clignotent
*/
(function () {
  var boite = document.getElementById('scene3d');
  if (!boite) return;

  function webglDispo() {
    try {
      var c = document.createElement('canvas');
      return !!(window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl')));
    } catch (e) { return false; }
  }

  var petit = window.matchMedia('(max-width: 700px)').matches;
  if (!petit && webglDispo()) return;   // desktop avec WebGL : on ne touche à rien

  var canvas = document.createElement('canvas');
  canvas.setAttribute('role', 'img');
  canvas.style.cssText = 'display:block;width:100%;height:100%';
  boite.innerHTML = '';
  boite.appendChild(canvas);
  var ctx = canvas.getContext('2d');

  var legende = document.getElementById('scene-legende');
  var LEGENDES = [
    'Étape 1 — le flux : l’ordre descend du cerveau, la sensation remonte du pied.',
    'Étape 2 — la cinématique : trois articulations, des angles mesurés.',
    'Étape 3 — le harnais : six points de mesure sur le corps.'
  ];

  var mode = 0;
  var clair = document.documentElement.getAttribute('data-theme') === 'clair';

  function couleurs() {
    clair = document.documentElement.getAttribute('data-theme') === 'clair';
    return clair
      ? { fond: '#ffffff', os: '#a49dba', fort: '#3b3548', cyan: '#0093a8', or: '#a9821c', grille: '#ece8f5' }
      : { fond: '#08030f', os: '#8b8fa3', fort: '#d8d4e6', cyan: '#00f5ff', or: '#d4af37', grille: '#1a1230' };
  }

  function dimensionner() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var r = boite.getBoundingClientRect();
    canvas.width = Math.round(r.width * dpr);
    canvas.height = Math.round(r.height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { l: r.width, h: r.height };
  }
  var T = dimensionner();
  window.addEventListener('resize', function () { T = dimensionner(); });
  new MutationObserver(function () {}).observe(document.documentElement,
    { attributes: true, attributeFilter: ['data-theme'] });

  // ----- silhouette commune (unités 0..1)
  var P = {
    tete: { x: 0.5, y: 0.11, r: 0.045 },
    cou: { x: 0.5, y: 0.17 },
    epaules: { y: 0.24, demi: 0.13 },
    bassin: { y: 0.50, demi: 0.075 },
    genouG: { x: 0.42, y: 0.71 }, piedG: { x: 0.415, y: 0.90 },
    genouD: { x: 0.58, y: 0.71 }, piedD: { x: 0.585, y: 0.90 }
  };

  function pt(p) { return { x: T.l * p.x, y: T.h * p.y }; }

  function ligne(a, b, ep, coul, alpha) {
    var A = pt(a), B = pt(b);
    ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(B.x, B.y);
    ctx.lineWidth = ep; ctx.strokeStyle = coul; ctx.globalAlpha = alpha == null ? 1 : alpha;
    ctx.lineCap = 'round'; ctx.stroke(); ctx.globalAlpha = 1;
  }

  function corps(C) {
    var e = pt({ x: P.epaules.demi * 2 + 0.0, y: P.epaules.y });
    var g = pt({ x: 0.5 - P.epaules.demi, y: P.epaules.y });
    var d = pt({ x: 0.5 + P.epaules.demi, y: P.epaules.y });
    var b = pt({ x: 0.5, y: P.bassin.y });
    // tête
    var t = pt(P.tete);
    ctx.beginPath(); ctx.arc(t.x, t.y, P.tete.r * T.l, 0, Math.PI * 2);
    ctx.strokeStyle = C.os; ctx.lineWidth = 2.2; ctx.stroke();
    ligne(P.cou, { x: 0.5, y: P.epaules.y }, 2.2, C.os);
    ligne({ x: 0.5 - P.epaules.demi, y: P.epaules.y }, { x: 0.5 + P.epaules.demi, y: P.epaules.y }, 2.2, C.os);
    ligne({ x: 0.5 - P.epaules.demi, y: P.epaules.y }, { x: 0.5 - 0.10, y: 0.42 }, 2, C.os, .8);
    ligne({ x: 0.5 + P.epaules.demi, y: P.epaules.y }, { x: 0.5 + 0.10, y: 0.42 }, 2, C.os, .8);
    ligne({ x: 0.5, y: P.epaules.y }, { x: 0.5, y: P.bassin.y }, 2.2, C.os);
    ligne({ x: 0.5 - P.bassin.demi, y: P.bassin.y }, { x: 0.5 + P.bassin.demi, y: P.bassin.y }, 2.2, C.os);
    ligne({ x: 0.5 - P.bassin.demi, y: P.bassin.y }, P.genouG, 2.4, C.os);
    ligne(P.genouG, P.piedG, 2.4, C.os);
    ligne({ x: 0.5 + P.bassin.demi, y: P.bassin.y }, P.genouD, 2.4, C.os);
    ligne(P.genouD, P.piedD, 2.4, C.os);
  }

  // ----- mode 1 : flux
  function flux(C, s) {
    corps(C);
    var chemins = [
      [{ x: 0.5, y: 0.17 }, { x: 0.5, y: 0.50 }, P.genouG, P.piedG],
      [{ x: 0.5, y: 0.17 }, { x: 0.5, y: 0.50 }, P.genouD, P.piedD]
    ];
    chemins.forEach(function (ch, i) {
      var total = 0, cumul = [0];
      for (var k = 1; k < ch.length; k++) {
        total += Math.hypot(ch[k].x - ch[k - 1].x, ch[k].y - ch[k - 1].y);
        cumul.push(total);
      }
      var u = ((s / 2.4) + i * 0.5) % 1;
      var versBas = u < 0.5;
      var p = versBas ? u * 2 : (1 - u) * 2;
      var d = p * total;
      var pos = ch[ch.length - 1];
      for (var j = 1; j < ch.length; j++) {
        if (d <= cumul[j]) {
          var seg = cumul[j] - cumul[j - 1];
          var kk = seg ? (d - cumul[j - 1]) / seg : 0;
          pos = { x: ch[j - 1].x + (ch[j].x - ch[j - 1].x) * kk,
                  y: ch[j - 1].y + (ch[j].y - ch[j - 1].y) * kk };
          break;
        }
      }
      var e = pt(pos), coul = versBas ? C.cyan : C.or;
      var g = ctx.createRadialGradient(e.x, e.y, 0, e.x, e.y, 18);
      g.addColorStop(0, coul); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.globalAlpha = .55; ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(e.x, e.y, 18, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 1; ctx.fillStyle = coul;
      ctx.beginPath(); ctx.arc(e.x, e.y, 4, 0, Math.PI * 2); ctx.fill();
    });
  }

  // ----- mode 2 : cinématique
  function cinematique(C, s) {
    corps(C);
    var angle = Math.sin(s * 0.7) * 14;
    var articulations = [[P.genouG, 'genou'], [P.genouD, 'genou'],
                         [{ x: 0.5, y: 0.50 }, 'hanche'], [{ x: 0.42, y: 0.90 }, 'cheville']];
    articulations.forEach(function (a, i) {
      var q = pt(a[0]);
      ctx.beginPath(); ctx.arc(q.x, q.y, 6, 0, Math.PI * 2);
      ctx.fillStyle = C.cyan; ctx.globalAlpha = .85; ctx.fill(); ctx.globalAlpha = 1;
      ctx.fillStyle = C.fort;
      ctx.font = '600 10px ui-monospace, monospace';
      ctx.fillText((Math.abs(angle) + i * 3).toFixed(0) + '°', q.x + 9, q.y + 3);
    });
    // l'angle qui varie : une aiguille sur le genou gauche
    var g0 = pt(P.genouG);
    ctx.beginPath(); ctx.moveTo(g0.x, g0.y);
    var rad = (angle - 90) * Math.PI / 180;
    ctx.lineTo(g0.x + Math.cos(rad) * 34, g0.y + Math.sin(rad) * 34);
    ctx.strokeStyle = C.or; ctx.lineWidth = 2; ctx.stroke();
  }

  // ----- mode 3 : harnais
  function harnais(C, s) {
    corps(C);
    var points = [
      { x: 0.5, y: 0.18 },   // nuque
      { x: 0.5 - P.epaules.demi, y: P.epaules.y },
      { x: 0.5 + P.epaules.demi, y: P.epaules.y },
      { x: 0.5, y: 0.50 },   // bassin
      P.genouG, P.genouD
    ];
    points.forEach(function (p, i) {
      var q = pt(p);
      var pulsation = 0.45 + 0.55 * Math.abs(Math.sin(s * 1.6 - i * 0.5));
      ctx.beginPath(); ctx.arc(q.x, q.y, 7, 0, Math.PI * 2);
      ctx.strokeStyle = C.or; ctx.lineWidth = 2; ctx.globalAlpha = pulsation; ctx.stroke();
      ctx.globalAlpha = 1;
      ctx.beginPath(); ctx.arc(q.x, q.y, 2.4, 0, Math.PI * 2);
      ctx.fillStyle = C.or; ctx.fill();
    });
  }

  var debut = null;
  function boucle(ts) {
    if (debut === null) debut = ts;
    var s = (ts - debut) / 1000;
    var C = couleurs();
    ctx.clearRect(0, 0, T.l, T.h);
    ctx.fillStyle = C.fond; ctx.fillRect(0, 0, T.l, T.h);
    if (mode === 0) flux(C, s);
    else if (mode === 1) cinematique(C, s);
    else harnais(C, s);
    requestAnimationFrame(boucle);
  }

  // les trois onglets pilotent le dessin
  document.querySelectorAll('.onglet[data-etape]').forEach(function (b) {
    b.addEventListener('click', function () {
      mode = parseInt(b.getAttribute('data-etape'), 10) || 0;
      if (legende && LEGENDES[mode]) legende.textContent = LEGENDES[mode];
    });
  });

  if (legende && LEGENDES[0]) legende.textContent = LEGENDES[0];
  requestAnimationFrame(boucle);
  window.__scene2d = { actif: true };
})();
