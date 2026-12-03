/* ---- Impulsions cerveau ↔ jambes (canvas 2D, sans dépendance) -------------
   Demandé le 5 décembre : « mon travail porte sur les impulsions, le message
   cerveau-muscle ; montre-les partir du cerveau jusqu'aux jambes, aller et
   retour ». Le squelette violet statique est remplacé par ce schéma animé.

   Principe : trois trajets (tronc, jambe gauche, jambe droite). Sur chacun,
   une impulsion descend (commande motrice, cyan) puis une remonte (retour
   sensoriel, or). Le trajet est une polyligne : la position est calculée par
   longueur parcourue, donc la vitesse reste constante dans les coudes.

   Contraintes tenues : pas de Math.random (rendu reproductible), respect de
   prefers-reduced-motion, aucun dépassement de la boîte (aucun saut de mise en
   page : le conteneur a un rapport fixe). */
(function () {
  var canvas = document.getElementById('impulsions');
  if (!canvas) return;
  var ctx = canvas.getContext('2d');

  var repos = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- géométrie en unités normalisées (0..1), origine en haut à gauche
  var cerveau = { x: 0.5, y: 0.115, r: 0.052 };
  var tronc = [
    { x: 0.5, y: 0.19 },
    { x: 0.5, y: 0.40 },
    { x: 0.5, y: 0.56 }
  ];
  var jambeG = [{ x: 0.5, y: 0.56 }, { x: 0.415, y: 0.71 }, { x: 0.405, y: 0.88 }, { x: 0.40, y: 0.94 }];
  var jambeD = [{ x: 0.5, y: 0.56 }, { x: 0.585, y: 0.71 }, { x: 0.595, y: 0.88 }, { x: 0.60, y: 0.94 }];

  function longueurs(points) {
    var cumul = [0], total = 0;
    for (var i = 1; i < points.length; i++) {
      total += Math.hypot(points[i].x - points[i - 1].x, points[i].y - points[i - 1].y);
      cumul.push(total);
    }
    return { cumul: cumul, total: total };
  }

  function pointA(points, info, d) {
    var t = Math.max(0, Math.min(d, info.total));
    for (var i = 1; i < points.length; i++) {
      if (t <= info.cumul[i]) {
        var seg = info.cumul[i] - info.cumul[i - 1];
        var k = seg ? (t - info.cumul[i - 1]) / seg : 0;
        return {
          x: points[i - 1].x + (points[i].x - points[i - 1].x) * k,
          y: points[i - 1].y + (points[i].y - points[i - 1].y) * k
        };
      }
    }
    return points[points.length - 1];
  }

  var trajets = [
    { points: jambeG, info: longueurs(jambeG), phase: 0.0 },
    { points: jambeD, info: longueurs(jambeD), phase: 0.5 }
  ];
  var troncInfo = longueurs(tronc);

  var VITESSE = 0.30;   // unités normalisées par seconde
  var PERIODE = 2.6;    // secondes pour un aller-retour

  var couleurs = { fond: '#0b0716', os: '#8b8fa3', cyan: '#00f5ff', or: '#d4af37' };

  function majCouleurs() {
    var clair = document.documentElement.getAttribute('data-theme') === 'clair';
    couleurs.fond = clair ? '#ffffff' : '#0b0716';
    couleurs.os = clair ? '#9a94ad' : '#8b8fa3';
    couleurs.cyan = clair ? '#0093a8' : '#00f5ff';
    couleurs.or = clair ? '#a9821c' : '#d4af37';
  }
  majCouleurs();
  new MutationObserver(majCouleurs).observe(document.documentElement,
    { attributes: true, attributeFilter: ['data-theme'] });

  function dimensionner() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var r = canvas.getBoundingClientRect();
    canvas.width = Math.round(r.width * dpr);
    canvas.height = Math.round(r.height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { l: r.width, h: r.height };
  }

  var taille = dimensionner();
  window.addEventListener('resize', function () { taille = dimensionner(); });

  function point(t, p) { return { x: t * p.x, y: taille.h * p.y }; }

  function silhouette(C) {
    var l = taille.l, h = taille.h;
    var P = function (x, y) { return { x: x * l, y: y * h }; };
    function trait(a, b, ep, coul, alpha) {
      var A = P(a[0], a[1]), B = P(b[0], b[1]);
      ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(B.x, B.y);
      ctx.lineWidth = ep; ctx.strokeStyle = coul; ctx.globalAlpha = alpha == null ? 1 : alpha;
      ctx.lineCap = 'round'; ctx.stroke(); ctx.globalAlpha = 1;
    }
    // épaules et bras
    trait([0.37, 0.235], [0.63, 0.235], 3, C.os, .9);
    trait([0.37, 0.235], [0.325, 0.40], 2.4, C.os, .75);
    trait([0.63, 0.235], [0.675, 0.40], 2.4, C.os, .75);
    // tronc jusqu'au bassin
    trait([0.46, 0.235], [0.44, 0.545], 2.6, C.os, .9);
    trait([0.54, 0.235], [0.56, 0.545], 2.6, C.os, .9);
    // bassin
    trait([0.44, 0.545], [0.56, 0.545], 3, C.os, .9);
    // cuisses et tibias
    trait([0.44, 0.545], [0.415, 0.71], 3, C.os, .9);
    trait([0.415, 0.71], [0.405, 0.88], 3, C.os, .9);
    trait([0.56, 0.545], [0.585, 0.71], 3, C.os, .9);
    trait([0.585, 0.71], [0.595, 0.88], 3, C.os, .9);
    // pieds
    trait([0.405, 0.885], [0.445, 0.905], 3, C.os, .9);
    trait([0.595, 0.885], [0.635, 0.905], 3, C.os, .9);
    // cerveau dans la tête : deux lobes et une fissure
    var t = P(0.5, 0.115);
    ctx.beginPath();
    ctx.arc(t.x, t.y, cerveau.r * l, 0, Math.PI * 2);
    ctx.strokeStyle = C.os; ctx.lineWidth = 2.4; ctx.globalAlpha = .9; ctx.stroke();
    ctx.globalAlpha = .5;
    ctx.beginPath();
    ctx.arc(t.x - cerveau.r * l * 0.32, t.y - cerveau.r * h * 0.12, cerveau.r * l * 0.5, Math.PI * 0.15, Math.PI * 1.6);
    ctx.arc(t.x + cerveau.r * l * 0.32, t.y - cerveau.r * h * 0.12, cerveau.r * l * 0.5, Math.PI * 1.4, Math.PI * 0.85);
    ctx.lineWidth = 1.6; ctx.stroke();
    ctx.globalAlpha = 1;
  }

  function trace(points, epaisseur, couleur, alpha) {
    ctx.beginPath();
    for (var i = 0; i < points.length; i++) {
      var p = point(taille.l, points[i]);
      if (i === 0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y);
    }
    ctx.lineWidth = epaisseur;
    ctx.strokeStyle = couleur;
    ctx.globalAlpha = alpha;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.stroke();
    ctx.globalAlpha = 1;
  }

  function halo(p, rayon, couleur) {
    var g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, rayon);
    g.addColorStop(0, couleur);
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g;
    ctx.globalAlpha = 0.55;
    ctx.beginPath();
    ctx.arc(p.x, p.y, rayon, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 1;
  }

  function dessiner(s) {
    var l = taille.l, h = taille.h;
    ctx.clearRect(0, 0, l, h);

    // fond
    ctx.fillStyle = couleurs.fond;
    ctx.fillRect(0, 0, l, h);

    silhouette(couleurs);

    // repères de lecture : ce qui descend, ce qui remonte
    ctx.font = '600 10px ui-monospace, SFMono-Regular, monospace';
    ctx.fillStyle = couleurs.cyan; ctx.globalAlpha = .85;
    ctx.fillText('commande →', l * 0.60, h * 0.16);
    ctx.fillStyle = couleurs.or;
    ctx.fillText('← retour', l * 0.60, h * 0.32);
    ctx.globalAlpha = 1;

    // impulsions
    trajets.forEach(function (tr) {
      var u = ((s / PERIODE) + tr.phase) % 1;           // 0..1 sur un aller-retour
      if (u < 0.5) {
        // descente : cerveau → pied
        var p = 1 - (0.5 - u) * 2;                       // 0 → 1
        var d = p * tr.info.total;
        var pos = pointA(tr.points, tr.info, d);
        var ecran = point(l, pos);
        halo(ecran, 16, couleurs.cyan);
        ctx.beginPath(); ctx.arc(ecran.x, ecran.y, 4.2, 0, Math.PI * 2);
        ctx.fillStyle = couleurs.cyan; ctx.fill();
        // le tronc s'allume au passage
        var dp = p * troncInfo.total;
        var pt = point(l, pointA(tronc, troncInfo, dp));
        halo(pt, 10, couleurs.cyan);
      } else {
        // remontée : pied → cerveau
        var q = (u - 0.5) * 2;                           // 0 → 1
        var d2 = (1 - q) * tr.info.total;
        var pos2 = pointA(tr.points, tr.info, d2);
        var e2 = point(l, pos2);
        halo(e2, 14, couleurs.or);
        ctx.beginPath(); ctx.arc(e2.x, e2.y, 3.6, 0, Math.PI * 2);
        ctx.fillStyle = couleurs.or; ctx.fill();
        var dt = (1 - q) * troncInfo.total;
        halo(point(l, pointA(tronc, troncInfo, dt)), 9, couleurs.or);
      }
    });
  }

  if (repos) { dessiner(0.9); return; }

  var debut = null;
  function boucle(ts) {
    if (debut === null) debut = ts;
    dessiner((ts - debut) / 1000);
    requestAnimationFrame(boucle);
  }
  requestAnimationFrame(boucle);
})();
