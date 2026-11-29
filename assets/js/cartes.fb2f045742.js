/* Filtres par statut (pages thématiques), clic sur l’image d’une page de carte (ordinateur uniquement) et partage de l’image sur téléphone.
   Dans les grilles (thématiques, « Les cartes »), l’image est un lien vers la page de la carte : rien à intercepter ici. */
(function () {
  "use strict";
  // Filtres fusionnés avec la légende : un clic trie, un second clic sur le même statut réaffiche tout.
  document.querySelectorAll(".filters.static-filters").forEach(function (group) {
    var grid = document.querySelector(".cards-grid");
    var buttons = group.querySelectorAll("[data-filter]");
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        var value = button.dataset.filter;
        if (value !== "all" && button.getAttribute("aria-pressed") === "true") value = "all";
        buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.filter === value)); });
        grid.querySelectorAll(".fiche").forEach(function (card) {
          card.hidden = value !== "all" && card.dataset.status !== value;
        });
      });
    });
  });
  // Page d’une carte : clic gauche sur l’image, ouvre la source dans un nouvel onglet, seulement avec une souris.
  // Le clic droit (Copier l’image) n’est pas intercepté.
  var fine = window.matchMedia("(hover: hover) and (pointer: fine)");
  document.addEventListener("click", function (event) {
    if (!fine.matches || event.button !== 0) return;
    var img = event.target.closest ? event.target.closest(".detail-picture .card-visual img") : null;
    if (!img) return;
    var card = img.closest(".detail-picture");
    var link = card && card.querySelector("a.source-link");
    if (link && /^https?:\/\//.test(link.href)) window.open(link.href, "_blank", "noopener,noreferrer");
  });

  // Téléphone et tablette : « Télécharger » ouvre le menu de partage avec l’image PNG
  // (Enregistrer l’image, X, messagerie…). X refuse le WebP affiché sur la page.
  // Sur ordinateur, ou si le partage de fichiers n’existe pas, le lien garde son comportement.
  var coarse = window.matchMedia("(hover: none), (pointer: coarse)");
  var files = {};
  function getFile(link) {
    var href = link.href;
    if (!files[href]) {
      var name = link.getAttribute("download") || "david-la-fait.png";
      files[href] = fetch(href).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.blob();
      }).then(function (blob) {
        return new File([blob], name, { type: "image/png" });
      });
      files[href].catch(function () { delete files[href]; });
    }
    return files[href];
  }
  function shareable(link) {
    return coarse.matches && navigator.share && navigator.canShare && window.File &&
      navigator.canShare({ files: [new File([""], "test.png", { type: "image/png" })] }) && !!link && link.origin === location.origin;
  }
  document.addEventListener("pointerdown", function (event) {
    var link = event.target.closest ? event.target.closest("a.download") : null;
    if (shareable(link)) getFile(link).catch(function () {});
  }, { passive: true });
  document.addEventListener("click", function (event) {
    var link = event.target.closest ? event.target.closest("a.download") : null;
    if (!shareable(link)) return;
    event.preventDefault();
    var card = link.closest(".fiche, .detail-picture");
    var title = card ? (card.getAttribute("aria-label") || card.getAttribute("data-title")) : "";
    getFile(link).then(function (file) {
      return navigator.share({ files: [file], title: title || "David l’a fait" });
    }).catch(function (err) {
      if (err && err.name === "AbortError") return;
      window.location.href = link.href;
    });
  });
})();