/* ============================================================================
   i18n — quatre langues, sans dépendance ni build.

   Le français est écrit en dur dans le HTML : la page se lit, s'indexe et se
   partage même sans JavaScript. L'anglais, le portugais et le chinois vivent
   dans `traductions.js` et remplacent le texte au chargement.

   Choix tenu : on ne traduit QUE les nœuds marqués `data-t`. Le premier passage
   mémorise le français dans `data-fr`, ce qui permet d'y revenir exactement,
   sans recharger la page.
   ========================================================================== */

(function () {
  const CLE = 'langue';
  const LANGUES = ['fr', 'en', 'pt', 'zh'];

  /* ---- quelle langue pour ce visiteur ? ---------------------------------
     Trois sources, dans cet ordre, et aucune requête réseau :
       1. son choix explicite (mémorisé, il gagne toujours) ;
       2. la langue de son navigateur (navigator.languages) ;
       3. son fuseau horaire, quand la langue ne dit rien — un Brésilien avec
          un navigateur en anglais lit quand même en portugais.
     Rien n'est envoyé nulle part : tout se décide dans la page. */

  const FUSEAUX = [
    ['pt', /^America\/(Sao_Paulo|Bahia|Fortaleza|Recife|Manaus|Belem|Cuiaba|Campo_Grande|Porto_Velho|Rio_Branco|Noronha|Araguaina|Maceio|Santarem|Boa_Vista|Eirunepe)$/],
    ['fr', /^(Europe\/Paris|Europe\/Monaco|America\/Cayenne|America\/Guadeloupe|America\/Martinique|Indian\/Reunion|Indian\/Mayotte)$/],
    ['zh', /^Asia\/(Shanghai|Chongqing|Urumqi|Harbin|Macau|Hong_Kong|Taipei)$/],
    ['en', /^(Europe\/London|America\/New_York|America\/Chicago|America\/Denver|America\/Los_Angeles|America\/Toronto|Australia\/)/]
  ];

  function langueDuNavigateur() {
    const prefs = (navigator.languages && navigator.languages.length)
      ? navigator.languages : [navigator.language || ''];
    for (const pref of prefs) {
      const base = String(pref).toLowerCase().split('-')[0];
      if (LANGUES.includes(base)) return base;
    }
    return null;
  }

  function langueDuFuseau() {
    try {
      const fuseau = Intl.DateTimeFormat().resolvedOptions().timeZone || '';
      for (const [lg, motif] of FUSEAUX) if (motif.test(fuseau)) return lg;
    } catch (e) { /* navigateur sans Intl : on retombe sur le français */ }
    return null;
  }

  function detecter() {
    return langueDuNavigateur() || langueDuFuseau() || 'fr';
  }

  let langue;
  try {
    const memoire = localStorage.getItem(CLE);
    // une langue déjà mémorisée = un choix : on ne l'écrase pas
    langue = LANGUES.includes(memoire) ? memoire : detecter();
  } catch (e) {
    langue = detecter();
  }

  function t(cle) {
    if (langue === 'fr') return null;
    const table = window.TRADUCTIONS || {};
    const entree = table[cle];
    return entree ? entree[langue] || null : null;
  }

  function appliquer() {
    document.querySelectorAll('[data-t]').forEach(el => {
      const cle = el.getAttribute('data-t');
      if (!el.dataset.fr) el.dataset.fr = el.textContent;
      if (langue === 'fr') {
        el.textContent = el.dataset.fr;
        return;
      }
      const trad = window.TRADUCTIONS && window.TRADUCTIONS[cle];
      el.textContent = (trad && trad[langue]) || el.dataset.fr;
    });

    document.documentElement.lang = langue === 'zh' ? 'zh-Hans' : langue;
    document.querySelectorAll('[data-lang]').forEach(b => {
      b.setAttribute('aria-pressed', b.dataset.lang === langue ? 'true' : 'false');
    });
    document.dispatchEvent(new CustomEvent('langue-change', { detail: { langue } }));
  }

  function changer(nouvelle) {
    if (!LANGUES.includes(nouvelle)) return;
    langue = nouvelle;
    localStorage.setItem(CLE, nouvelle);
    appliquer();
  }

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-lang]').forEach(b => {
      b.addEventListener('click', () => changer(b.dataset.lang));
    });
    appliquer();
  });

  window.I18N = {
    t, changer, appliquer,
    get langue() { return langue; },
    get langues() { return LANGUES.slice(); }
  };
})();
