/* ---- choix du thème : clair par défaut ------------------------------------
   Demande du 5 décembre : « le mode sombre gêne certaines personnes ».
   Deux icônes dans l'en-tête, clair par défaut, choix mémorisé.
   Le thème est posé sur <html data-theme="clair|sombre"> ; tout le CSS du
   thème clair est préfixé par cet attribut, donc rien ne fuit. */
(function () {
  var CLE = 'theme';
  var CLE_SESSION = 'theme_session';
  var racine = document.documentElement;

  /* Période de test UX : le clair est imposé à l'ouverture, quel que soit le
     choix mémorisé d'avant — sinon la moitié des retours parle encore du sombre.
     Mais un visiteur qui a besoin du sombre le garde pendant sa visite
     (sessionStorage), et le choix mémorisé n'est pas écrasé : le jour où on
     lève ce drapeau, chacun retrouve sa préférence. */
  var FORCER_CLAIR = true;

  function appliquer(nom, memoriser) {
    racine.setAttribute('data-theme', nom);
    try {
      if (memoriser) { localStorage.setItem(CLE, nom); sessionStorage.setItem(CLE_SESSION, nom); }
    } catch (e) {}
    document.querySelectorAll('[data-theme-choix]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-theme-choix') === nom));
    });
  }

  // clair par défaut : on ne suit PAS les préférences système, pour que tous
  // les testeurs voient la même chose.
  var enregistre = null, session = null;
  try {
    enregistre = localStorage.getItem(CLE);
    session = sessionStorage.getItem(CLE_SESSION);
  } catch (e) {}

  var depart;
  if (session) depart = session === 'sombre' ? 'sombre' : 'clair';
  else if (FORCER_CLAIR) depart = 'clair';
  else depart = (enregistre === 'sombre') ? 'sombre' : 'clair';
  appliquer(depart, false);

  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-theme-choix]');
    if (!b) return;
    e.preventDefault();
    appliquer(b.getAttribute('data-theme-choix'), true);
  });
})();
