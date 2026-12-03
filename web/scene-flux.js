/* ============================================================================
   SCÈNE 3D — « Flux · Cinématique · Harnais » (page Labo virtuel)

   Refonte du 5 décembre 2025. Le dessin 2D « fil de fer » est remplacé par une
   vraie scène three.js : volumes, lumières, brouillard de profondeur, bloom et
   particules qui parcourent un système nerveux en trois dimensions.

   Choix techniques, et pourquoi :

     · three.js r160 (déjà dans vendor/) + addons de post-traitement r160
       téléchargés depuis unpkg (MIT, publics) et déposés dans
       vendor/three-addons/ : aucun CDN à l'exécution, rien de payant.
     · Le « corps » n'est pas un modèle importé : ce sont des courbes
       CatmullRom balayées en TubeGeometry. Un modèle GLTF de squelette aurait
       pesé plusieurs Mo pour un rendu moins juste sur NOTRE geste.
     · Les impulsions sont des Points avec un shader maison (sprite rond doux,
       taille atténuée par la distance) : plus léger et plus net que des
       dizaines de sphères.
     · Bloom uniquement si le GPU le supporte et si l'écran est assez large ;
       sinon on garde les halos additifs, ce qui reste lisible.
     · prefers-reduced-motion : une seule image, pas de boucle.

   Contrat : le module ne touche QUE le conteneur #scene3d et les onglets de la
   section. Si WebGL manque, il le signale (data-fallback) et la page garde son
   image statique.
   ========================================================================== */

import * as THREE from 'three';
import { EffectComposer } from './vendor/three-addons/postprocessing/EffectComposer.js';
import { RenderPass } from './vendor/three-addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from './vendor/three-addons/postprocessing/UnrealBloomPass.js';

const CYAN = 0x00f5ff;
const OR = 0xd4af37;
const VIOLET = 0x8b5cf6;

function palettes() {
  const clair = document.documentElement.getAttribute('data-theme') === 'clair';
  return clair
    ? {
        fond: 0xf7f5fb, brouillard: 0xf7f5fb, densite: 0.010,
        tube: 0x3b3548, tubeEmissif: 0x000000,
        cyan: 0x00727f, or: 0x7a5c0e, violet: 0x4b21a6,
        sol: 0xb9b1cc, intensiteSol: 0.55, bloom: 0
      }
    : {
        fond: 0x05020a, brouillard: 0x05020a, densite: 0.018,
        tube: 0x9aa0b4, tubeEmissif: 0x1a2333,
        cyan: CYAN, or: OR, violet: VIOLET,
        sol: 0x1b1230, intensiteSol: 0.55, bloom: 0.32
      };
}

// ---------------------------------------------------------------- géométrie
function systemeNerveux() {
  const cerveau = new THREE.Vector3(0, 2.32, 0);
  const cou = new THREE.Vector3(0, 2.10, 0);
  const bassin = new THREE.Vector3(0, 0.92, 0);
  const genouG = new THREE.Vector3(-0.17, 0.50, 0.02);
  const genouD = new THREE.Vector3(0.17, 0.50, 0.02);
  const piedG = new THREE.Vector3(-0.19, 0.04, 0.10);
  const piedD = new THREE.Vector3(0.19, 0.04, 0.10);

  const colonne = new THREE.CatmullRomCurve3([
    cerveau.clone(), cou.clone(),
    new THREE.Vector3(0, 1.75, -0.02), new THREE.Vector3(0, 1.35, 0.01),
    bassin.clone()
  ]);
  const jambeG = new THREE.CatmullRomCurve3([
    bassin.clone(), new THREE.Vector3(-0.09, 0.72, 0.01), genouG.clone(),
    new THREE.Vector3(-0.18, 0.26, 0.05), piedG.clone()
  ]);
  const jambeD = new THREE.CatmullRomCurve3([
    bassin.clone(), new THREE.Vector3(0.09, 0.72, 0.01), genouD.clone(),
    new THREE.Vector3(0.18, 0.26, 0.05), piedD.clone()
  ]);
  const brasG = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-0.08, 1.86, 0), new THREE.Vector3(-0.34, 1.55, 0.04),
    new THREE.Vector3(-0.40, 1.18, 0.06)
  ]);
  const brasD = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.08, 1.86, 0), new THREE.Vector3(0.34, 1.55, 0.04),
    new THREE.Vector3(0.40, 1.18, 0.06)
  ]);
  return { cerveau, bassin, genouG, genouD, piedG, piedD, colonne, jambeG, jambeD, brasG, brasD };
}

// ------------------------------------------------------- nuage d'impulsions
const SHADER_POINTS = {
  vertex: `
    attribute float taille;
    attribute vec3 couleur;
    varying vec3 vCouleur;
    void main() {
      vCouleur = couleur;
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = clamp(taille * (10.0 / -mv.z), 2.5, 16.0);
      gl_Position = projectionMatrix * mv;
    }`,
  fragment: `
    varying vec3 vCouleur;
    void main() {
      vec2 d = gl_PointCoord - vec2(0.5);
      float r = length(d);
      if (r > 0.5) discard;
      float a = smoothstep(0.5, 0.05, r);
      gl_FragColor = vec4(vCouleur, a);
    }`
};

export function demarrerFlux(conteneur, options = {}) {
  if (!conteneur) return null;

  // ---- WebGL ? sinon on le dit, sans mentir
  const sonde = document.createElement('canvas');
  const gl = sonde.getContext('webgl2') || sonde.getContext('webgl');
  if (!gl) {
    conteneur.dataset.fallback = 'sans-webgl';
    return null;
  }

  const petit = window.innerWidth <= 700;
  const reduit = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const P = palettes();

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(P.fond);
  scene.fog = new THREE.FogExp2(P.brouillard, P.densite);

  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 40);
  camera.position.set(1.5, 1.85, 3.15);

  const renderer = new THREE.WebGLRenderer({ antialias: !petit, alpha: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, petit ? 1.5 : 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.95;
  conteneur.innerHTML = '';
  conteneur.appendChild(renderer.domElement);
  renderer.domElement.style.cssText = 'display:block;width:100%;height:100%';

  // ---- lumières : une froide derrière, une chaude devant, une d'appoint
  const ambiante = new THREE.AmbientLight(0xffffff, 0.45);
  scene.add(ambiante);
  const froide = new THREE.DirectionalLight(0x8fd8ff, 0.55);
  froide.position.set(-2.4, 3.2, -2.2);
  scene.add(froide);
  const chaude = new THREE.PointLight(0xffc46b, 1.6, 7, 2);
  chaude.position.set(0.6, 1.0, 1.6);
  scene.add(chaude);
  const violette = new THREE.PointLight(0x8b5cf6, 1.4, 8, 2);
  violette.position.set(-1.2, 2.2, 0.8);
  scene.add(violette);

  // ---- sol : grille fine qui se perd dans le brouillard
  const sol = new THREE.GridHelper(24, 48, P.sol, P.sol);
  sol.material.transparent = true;
  sol.material.opacity = P.intensiteSol;
  sol.position.y = -0.02;
  scene.add(sol);

  // ---- matière des nerfs : tube fin, légèrement émissif
  const matiereTube = new THREE.MeshStandardMaterial({
    color: P.tube, emissive: P.tubeEmissif, emissiveIntensity: 0.05,
    roughness: 0.95, metalness: 0.0
  });
  // le filament : non éclairé, il ne peut donc pas saturer en blanc
  const matiereFil = new THREE.MeshBasicMaterial({ color: P.cyan, transparent: true, opacity: 0.8 });

  const G = systemeNerveux();
  const tubes = [];
  const fils = [];
  function ajouterTube(curve, rayon) {
    const geo = new THREE.TubeGeometry(curve, 96, rayon, 10, false);
    const m = new THREE.Mesh(geo, matiereTube);
    scene.add(m); tubes.push(m);
    const fil = new THREE.Mesh(new THREE.TubeGeometry(curve, 96, rayon * 0.42, 6, false), matiereFil);
    scene.add(fil); fils.push(fil);
    return m;
  }
  ajouterTube(G.colonne, 0.018);
  ajouterTube(G.jambeG, 0.015);
  ajouterTube(G.jambeD, 0.015);
  ajouterTube(G.brasG, 0.009);
  ajouterTube(G.brasD, 0.009);

  // ---- cerveau : sphère facettée + halo
  const cerveau = new THREE.Mesh(
    new THREE.IcosahedronGeometry(0.13, 2),
    new THREE.MeshStandardMaterial({
      color: P.violet, emissive: P.violet, emissiveIntensity: 0.55,
      roughness: 0.45, metalness: 0.15, flatShading: true
    })
  );
  cerveau.position.copy(G.cerveau);
  scene.add(cerveau);

  // ---- articulations : anneaux fins aux genoux et à la hanche
  const matiereAnneau = new THREE.MeshStandardMaterial({
    color: P.cyan, emissive: P.cyan, emissiveIntensity: 0.9, roughness: 0.4
  });
  const anneaux = [];
  [[G.genouG, 0.075], [G.genouD, 0.075], [G.bassin, 0.10]].forEach(([pos, r]) => {
    const a = new THREE.Mesh(new THREE.TorusGeometry(r, 0.007, 8, 40), matiereAnneau);
    a.position.copy(pos);
    a.rotation.x = Math.PI / 2;
    scene.add(a); anneaux.push(a);
  });

  // ---- capteurs du harnais (mode 3)
  const capteurs = [];
  const matiereCapteur = new THREE.MeshStandardMaterial({
    color: P.or, emissive: P.or, emissiveIntensity: 0.7, roughness: 0.3, metalness: 0.6
  });
  [
    G.cerveau.clone().add(new THREE.Vector3(0, 0.02, 0.14)),
    new THREE.Vector3(-0.30, 1.62, 0.12), new THREE.Vector3(0.30, 1.62, 0.12),
    G.bassin.clone().add(new THREE.Vector3(0, 0, 0.12)),
    G.genouG.clone().add(new THREE.Vector3(0, 0, 0.10)),
    G.genouD.clone().add(new THREE.Vector3(0, 0, 0.10))
  ].forEach((p) => {
    const c = new THREE.Mesh(new THREE.OctahedronGeometry(0.028, 0), matiereCapteur);
    c.position.copy(p); c.visible = false;
    scene.add(c); capteurs.push(c);
  });

  // ---- anneau de balayage : il monte le long de la colonne, donne l'échelle
  const balayage = new THREE.Mesh(
    new THREE.TorusGeometry(0.30, 0.006, 8, 64),
    new THREE.MeshBasicMaterial({ color: P.cyan, transparent: true, opacity: 0.35 })
  );
  balayage.rotation.x = Math.PI / 2;
  scene.add(balayage);

  // ---- impulsions : points le long des courbes
  const PAR_COURBE = petit ? 8 : 14;
  const courbes = [
    { c: G.colonne, sens: 1 },
    { c: G.jambeG, sens: 1 }, { c: G.jambeD, sens: 1 },
    { c: G.jambeG, sens: -1 }, { c: G.jambeD, sens: -1 },
    { c: G.colonne, sens: -1 }
  ];
  const total = PAR_COURBE * courbes.length;
  const pos = new Float32Array(total * 3);
  const coul = new Float32Array(total * 3);
  const tailles = new Float32Array(total);
  const phases = new Float32Array(total);
  const cCyan = new THREE.Color(P.cyan), cOr = new THREE.Color(P.or);
  for (let i = 0; i < total; i++) {
    phases[i] = Math.random();                       // décalage de départ
    const descend = courbes[Math.floor(i / PAR_COURBE)].sens > 0;
    const col = descend ? cCyan : cOr;
    coul[i * 3] = col.r; coul[i * 3 + 1] = col.g; coul[i * 3 + 2] = col.b;
    tailles[i] = descend ? 3.4 : 2.8;
  }
  const geoPoints = new THREE.BufferGeometry();
  geoPoints.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geoPoints.setAttribute('couleur', new THREE.BufferAttribute(coul, 3));
  geoPoints.setAttribute('taille', new THREE.BufferAttribute(tailles, 1));
  const points = new THREE.Points(geoPoints, new THREE.ShaderMaterial({
    vertexShader: SHADER_POINTS.vertex,
    fragmentShader: SHADER_POINTS.fragment,
    transparent: true, depthWrite: false
  }));
  scene.add(points);

  // ---- post-traitement : bloom si on se le permet
  let composer = null;
  if (!petit && options.bloom === true && P.bloom > 0) {
    try {
      composer = new EffectComposer(renderer);
      composer.addPass(new RenderPass(scene, camera));
      const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), P.bloom, 0.45, 0.88);
      composer.addPass(bloom);
    } catch (e) {
      composer = null;   // on garde les halos additifs
    }
  }

  // ---- dimensionnement
  function dimensionner() {
    const r = conteneur.getBoundingClientRect();
    const l = Math.max(1, r.width), h = Math.max(1, r.height);
    camera.aspect = l / h;
    camera.updateProjectionMatrix();
    renderer.setSize(l, h, false);
    if (composer) composer.setSize(l, h);
  }
  dimensionner();
  const ro = new ResizeObserver(dimensionner);
  ro.observe(conteneur);

  // ---- thème : on rejoue les couleurs sans reconstruire la scène
  function appliquerTheme() {
    const p = palettes();
    scene.background = new THREE.Color(p.fond);
    scene.fog = new THREE.FogExp2(p.brouillard, p.densite);
    matiereFil.color.setHex(p.cyan);
    matiereFil.opacity = (document.documentElement.getAttribute('data-theme') === 'clair') ? 1.0 : 0.8;
    matiereTube.color.setHex(p.tube);
    matiereTube.emissive.setHex(p.tubeEmissif);
    matiereAnneau.color.setHex(p.cyan);
    matiereAnneau.emissive.setHex(p.cyan);
    matiereCapteur.color.setHex(p.or);
    matiereCapteur.emissive.setHex(p.or);
    sol.material.color.setHex(p.sol);
    sol.material.opacity = p.intensiteSol;
    cCyan.setHex(p.cyan); cOr.setHex(p.or);
    for (let i = 0; i < total; i++) {
      const descend = courbes[Math.floor(i / PAR_COURBE)].sens > 0;
      const col = descend ? cCyan : cOr;
      coul[i * 3] = col.r; coul[i * 3 + 1] = col.g; coul[i * 3 + 2] = col.b;
    }
    geoPoints.attributes.couleur.needsUpdate = true;
  }
  new MutationObserver(appliquerTheme).observe(document.documentElement,
    { attributes: true, attributeFilter: ['data-theme'] });

  // ---- modes (onglets)
  const cameraCible = new THREE.Vector3(1.5, 1.85, 3.15);
  let mode = 0;
  function appliquerMode(m) {
    mode = m;
    capteurs.forEach((c) => { c.visible = (m === 2); });
    anneaux.forEach((a) => { a.visible = (m !== 2); });
    points.visible = (m !== 2);
    const cible = m === 1 ? new THREE.Vector3(0.9, 1.05, 2.5)
                : m === 2 ? new THREE.Vector3(0, 1.5, 3.0)
                : new THREE.Vector3(1.5, 1.85, 3.15);
    cameraCible.copy(cible);
  }
  document.querySelectorAll('.onglet[data-etape]').forEach((b) => {
    b.addEventListener('click', () => appliquerMode(parseInt(b.getAttribute('data-etape'), 10) || 0));
  });
  appliquerMode(0);

  // ---- caméra : orbite lente + parallaxe souris
  const souris = { x: 0, y: 0 };
  if (!petit) {
    window.addEventListener('pointermove', (e) => {
      souris.x = (e.clientX / window.innerWidth - 0.5) * 0.6;
      souris.y = (e.clientY / window.innerHeight - 0.5) * 0.3;
    }, { passive: true });
  }

  // ---- boucle
  const regard = new THREE.Vector3(0, 1.30, 0);
  const _v = new THREE.Vector3();
  let fini = false;

  function image(t) {
    if (fini) return;
    const s = t * 0.001;

    // caméra
    _v.copy(cameraCible);
    _v.x += Math.sin(s * 0.18) * 0.22 + souris.x;
    _v.y += Math.sin(s * 0.13) * 0.06 + souris.y;
    camera.position.lerp(_v, 0.06);
    camera.lookAt(regard);

    // anneau de balayage
    balayage.position.y = 0.15 + ((s * 0.32) % 1) * 2.15;
    balayage.material.opacity = 0.10 + 0.25 * Math.sin((s * 0.32 % 1) * Math.PI);

    // cerveau : pulsation
    const battement = 1 + Math.sin(s * 2.1) * 0.05;
    cerveau.scale.setScalar(battement);
    cerveau.rotation.y = s * 0.35;
    matiereAnneau.emissiveIntensity = 0.7 + Math.sin(s * 1.7) * 0.25;

    // impulsions
    const vitesse = 0.34;
    for (let i = 0; i < total; i++) {
      const k = Math.floor(i / PAR_COURBE);
      const idx = i % PAR_COURBE;
      const courbe = courbes[k];
      let u = (phases[i] + s * vitesse * courbe.sens * 0.5 + idx / PAR_COURBE) % 1;
      if (u < 0) u += 1;
      const pt = courbe.c.getPointAt(courbe.sens > 0 ? u : 1 - u);
      pos[i * 3] = pt.x; pos[i * 3 + 1] = pt.y; pos[i * 3 + 2] = pt.z;
    }
    geoPoints.attributes.position.needsUpdate = true;

    // capteurs qui respirent
    if (mode === 2) {
      capteurs.forEach((c, i) => {
        const k = 0.75 + 0.35 * Math.sin(s * 2.4 - i * 0.7);
        c.scale.setScalar(k);
        c.rotation.y = s * 0.6 + i;
      });
    }

    if (composer) composer.render(); else renderer.render(scene, camera);
    requestAnimationFrame(image);
  }

  if (reduit) {
    // une seule image, pas de boucle
    for (let i = 0; i < total; i++) {
      const k = Math.floor(i / PAR_COURBE), courbe = courbes[k];
      const pt = courbe.c.getPointAt(phases[i]);
      pos[i * 3] = pt.x; pos[i * 3 + 1] = pt.y; pos[i * 3 + 2] = pt.z;
    }
    geoPoints.attributes.position.needsUpdate = true;
    renderer.render(scene, camera);
  } else {
    requestAnimationFrame(image);
  }

  // --- pause hors écran : on ne brûle pas le GPU d'un téléphone
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting && !reduit) { if (fini) { fini = false; requestAnimationFrame(image); } }
      else fini = true;
    });
  }, { threshold: 0.05 });
  io.observe(conteneur);

  conteneur.dataset.scene3d = 'prete';
  return { scene, camera, renderer, appliquerMode, appliquerTheme };
}
