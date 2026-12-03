/* ---- choix du thème : clair par défaut ------------------------------------
   Demande du 5 décembre : « le mode sombre gêne certaines personnes ».
   Deux icônes dans l'en-tête, clair par défaut, choix mémorisé.
   Le thème est posé sur <html data-theme="clair|sombre"> ; tout le CSS du
   thème clair est préfixé par cet attribut, donc rien ne fuit. */
(function () {
  var CLE = 'theme';
  var racine = document.documentElement;

  function appliquer(nom) {
    racine.setAttribute('data-theme', nom);
    try { localStorage.setItem(CLE, nom); } catch (e) {}
    document.querySelectorAll('[data-theme-choix]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-theme-choix') === nom));
    });
  }

  // clair par défaut : on ne suit PAS les préférences système, pour que tous
  // les testeurs voient la même chose.
  var enregistre = null;
  try { enregistre = localStorage.getItem(CLE); } catch (e) {}
  appliquer(enregistre === 'sombre' ? 'sombre' : 'clair');

  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-theme-choix]');
    if (!b) return;
    e.preventDefault();
    appliquer(b.getAttribute('data-theme-choix'));
  });
})();
