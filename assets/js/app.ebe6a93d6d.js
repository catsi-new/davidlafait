(() => {
  "use strict";
  /* Pages statiques générées par build.py. Ce script : redirige les anciens liens #/…,
     et gère la recherche de l’accueil et la recherche + les filtres de « Les cartes ».
     Données : assets/js/data.js (site.json). */
  const EXT = "";
  const SITE = window.__SITE__;
  const themes = SITE.themes;
  const cardsById = Object.fromEntries(SITE.cards.map(c => [c.id, c]));
  const OLD = {"securite-justice":"securite-civisme","jeunesse-sport":"sport-jeunesse-excellence","sante-prevention":"sport-sante-prevention","solidarite-logement":"solidarite-autonomie"};

  // Anciennes adresses #/fiches, #/a-propos, #/theme/…, #/fiche/… vers les nouvelles pages
  function legacy() {
    if (!location.hash.startsWith("#/")) return false;
    let path;
    try { path = decodeURIComponent(location.hash.slice(1)).replace(/\/$/, ""); } catch { path = ""; }
    const [, kind, id] = path.split("/");
    const slug = OLD[id] || id;
    let to = null;
    if (kind === "fiches") to = "/cartes" + EXT;
    else if (kind === "a-propos") to = "/a-propos" + EXT;
    else if (kind === "theme" && themes.some(t => t.slug === slug)) to = "/thematiques/" + slug + EXT;
    else if (kind === "fiche" && cardsById[id]) to = "/cartes/" + id + EXT;
    if (to) { location.replace(to); return true; }
    history.replaceState(null, "", location.pathname + location.search);
    return false;
  }
  window.addEventListener("hashchange", legacy);
  if (legacy()) return;

  const main = document.querySelector("main");
  const statusNode = document.getElementById("announcement");
  const input = main.querySelector(".search input");
  if (!input) return;
  const normalize = value => value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const cardSearch = card => normalize(`${card.id} ${card.title} ${card.body} ${card.impact||""} ${card.tag}`);
  const clear = main.querySelector(".search button");
  function listen(onChange) {
    input.addEventListener("input", () => { clear.hidden = !input.value; onChange(); });
    clear.addEventListener("click", () => { input.value = ""; clear.hidden = true; onChange(); input.focus(); });
  }
  const say = (n, word) => { if (statusNode) statusNode.textContent = `${n} ${word}${n > 1 ? "s" : ""}`; };

  // Accueil : recherche dans les thématiques et le texte de leurs cartes
  const tiles = main.querySelectorAll(".theme-grid li[data-slug]");
  if (tiles.length) {
    const text = Object.fromEntries(themes.map(t => [t.slug,
      [normalize(t.name + " " + t.fil)].concat(SITE.cards.filter(c => c.theme === t.slug).map(cardSearch))]));
    listen(() => {
      const q = normalize(input.value);
      let n = 0;
      tiles.forEach(li => { const show = text[li.dataset.slug].some(s => s.includes(q)); li.hidden = !show; n += show; });
      main.querySelector("#theme-empty").hidden = n > 0;
      say(n, "thématique");
    });
    return;
  }

  // Les cartes : filtre par statut (un second clic réaffiche tout) et recherche
  const fiches = main.querySelectorAll(".collection-grid .fiche");
  if (!fiches.length) return;
  const buttons = main.querySelectorAll("[data-filter]");
  let selected = "all";
  const render = () => {
    const q = normalize(input.value);
    let n = 0;
    fiches.forEach(f => {
      const c = cardsById[f.dataset.id];
      const show = (selected === "all" || f.dataset.status === selected) && (!q || (c && cardSearch(c).includes(q)));
      f.hidden = !show; n += show;
    });
    main.querySelector("#cards-empty").hidden = n > 0;
    say(n, "carte");
  };
  buttons.forEach(button => button.addEventListener("click", () => {
    selected = (button.dataset.filter !== "all" && selected === button.dataset.filter) ? "all" : button.dataset.filter;
    buttons.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.filter === selected)));
    render();
  }));
  listen(render);
})();
