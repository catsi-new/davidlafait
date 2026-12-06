/* Calendrier de l’Avent — David l’a fait
   Contenu des jours : assets/avent/jours.json (ajouté jour par jour).
   Aperçu : ?apercu=tout (tout ouvert) ou ?date=2026-12-07 (simule une date). */
(function () {
  'use strict';
  var ANNEE = 2026;
  var BASE = document.documentElement.getAttribute('data-base') || '';
  var DOSSIER = BASE + 'assets/avent/jours/';
  var ORDRE = [7, 14, 1, 20, 11, 3, 18, 5, 23, 9, 16, 12, 2, 21, 10, 24, 6, 15, 13, 4, 17, 8, 22, 19];
  var MOIS = ' décembre';
  var cle = 'avent-' + ANNEE + '-ouverts';

  var params = new URLSearchParams(location.search);
  var apercu = params.get('apercu') === 'tout';
  var dateSim = /^\d{4}-\d{2}-\d{2}$/.test(params.get('date') || '') ? params.get('date') : null;
  var enApercu = apercu || !!dateSim;

  function aujourdhui() {
    if (dateSim) { var p = dateSim.split('-'); return { a: +p[0], m: +p[1], j: +p[2] }; }
    var parts = new Intl.DateTimeFormat('fr-FR', { timeZone: 'Europe/Paris', year: 'numeric', month: 'numeric', day: 'numeric' }).formatToParts(new Date());
    var o = {}; parts.forEach(function (x) { if (x.type !== 'literal') o[x.type] = +x.value; });
    return { a: o.year, m: o.month, j: o.day };
  }
  function jourCourant() {
    if (apercu) return 25;
    var t = aujourdhui();
    if (t.a > ANNEE) return 25;
    if (t.a < ANNEE || t.m < 12) return 0;
    return Math.min(t.j, 25);
  }

  var JOURS = {};
  var ouverts = [];
  try { ouverts = JSON.parse(localStorage.getItem(cle) || '[]'); } catch (e) { ouverts = []; }
  function memoriser(n) { if (ouverts.indexOf(n) < 0) { ouverts.push(n); try { localStorage.setItem(cle, JSON.stringify(ouverts)); } catch (e) {} } }

  var grille = document.getElementById('grille');
  var courant = jourCourant();
  function aDuContenu(n) { return !!JOURS[n] || enApercu || n === 25; }
  function debloque(n) { return n <= courant && aDuContenu(n); }

  /* Fenêtres de la peinture (pixels de maison.webp, 1086 × 1448) : gauche, haut, largeur, hauteur */
  var IW = 1086, IH = 1448;
  var FEN = [];
  [280, 419, 565, 720, 873].forEach(function (t) { [281, 432, 585, 735].forEach(function (l) { FEN.push([l, t, 71, 84]); }); });
  [234, 332, 697, 794].forEach(function (l) { FEN.push([l, 1069, 64, 95]); });
  var PORTE = [487, 1060, 120, 205];
  var LUM = [[9.62,80.01],[41.62,76.73],[90.88,48.31],[46.36,26.86],[85.82,92.65],[51.24,13.33],[73.02,27.9],[38.49,27.28],[34.39,68.06],[5.34,58.15],[59.62,75.97],[90.33,52.0],[47.01,69.41],[50.23,13.36],[54.05,36.88],[3.04,42.78],[63.63,87.5],[69.48,89.68],[60.5,76.04],[53.41,27.31],[53.87,26.86],[63.35,90.61],[69.66,83.7],[62.15,69.99],[9.12,80.42],[43.65,58.56],[9.3,79.73],[7.41,77.69],[39.04,76.24],[49.26,12.95],[41.99,76.55],[51.84,70.99],[59.21,76.04],[8.93,80.46],[74.63,37.36],[32.6,47.65],[7.97,81.25],[61.33,75.93],[85.59,92.89],[46.41,37.64],[46.41,48.14],[31.31,91.02],[67.68,90.12],[72.79,37.81],[5.99,13.67],[36.92,46.62],[86.23,92.58],[7.32,81.04],[76.43,47.1],[31.49,11.81],[28.59,37.64],[33.52,90.16],[50.0,13.26],[12.85,21.51],[49.91,13.19],[84.9,74.59],[67.27,90.23],[73.02,27.73],[60.5,69.03],[52.58,13.05],[28.36,37.22],[48.25,57.6],[34.3,46.96],[49.36,12.09],[27.39,18.16],[77.44,20.41],[36.56,88.67],[37.62,90.47],[34.25,59.19],[50.18,13.85],[61.97,76.31],[62.52,38.29],[46.13,90.33],[15.42,91.54],[40.06,75.97],[8.2,75.0],[29.6,12.71],[82.78,66.99],[29.97,89.71],[70.53,89.57],[40.56,75.97],[62.89,57.42],[2.21,82.46],[64.64,88.47],[53.64,47.79],[45.3,59.19],[45.07,69.75],[38.21,90.4],[30.57,89.78],[41.71,76.42]];
  var FLAMMES = [[435, 1087], [655, 1087], [358, 1262], [727, 1262]];

  function placer(el, r) {
    el.style.left = (r[0] / IW * 100) + '%'; el.style.top = (r[1] / IH * 100) + '%';
    el.style.width = (r[2] / IW * 100) + '%'; el.style.height = (r[3] / IH * 100) + '%';
  }
  function decoupe(el, r) {
    el.style.backgroundSize = (IW / r[2] * 100) + '% ' + (IH / r[3] * 100) + '%';
    el.style.backgroundPosition = (r[0] / (IW - r[2]) * 100) + '% ' + (r[1] / (IH - r[3]) * 100) + '%';
  }
  function construire() {
    var cases = FEN.map(function (r, i) { return [ORDRE[i], r, 'fen']; }).concat([[25, PORTE, 'porte']]);
    cases.forEach(function (c) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = c[2]; b.dataset.jour = c[0];
      b.innerHTML = '<span class="vue"></span><span class="battant"><span class="etiquette">' + c[0] + '</span></span><span class="lecture" aria-hidden="true"></span>';
      placer(b, c[1]); decoupe(b.querySelector('.battant'), c[1]);
      grille.appendChild(b);
    });
    var lz = document.getElementById('lumieres'), h = '';
    LUM.forEach(function (p, i) { h += '<span class="lum" style="left:' + p[0] + '%;top:' + p[1] + '%;animation-delay:' + ((i * 0.53) % 2.6).toFixed(2) + 's;animation-duration:' + (1.8 + (i % 5) * 0.4).toFixed(1) + 's"></span>'; });
    FLAMMES.forEach(function (p, i) { h += '<span class="flamme" style="left:' + (p[0] / IW * 100) + '%;top:' + (p[1] / IH * 100) + '%;animation-delay:' + (i * 0.4) + 's"></span>'; });
    lz.innerHTML = h;
  }

  function etat() {
    courant = jourCourant();
    grille.querySelectorAll('[data-jour]').forEach(function (el) {
      var n = +el.dataset.jour, ok = debloque(n), vu = ouverts.indexOf(n) >= 0;
      el.classList.toggle('verrou', !ok);
      el.classList.toggle('dispo', ok && !vu);
      el.classList.toggle('ouverte', ok && vu);
      var vue = el.querySelector('.vue'), src = (ok && JOURS[n] && JOURS[n].affichage) ? DOSSIER + JOURS[n].affichage : '';
      if (vue.dataset.src !== src) { vue.dataset.src = src; vue.innerHTML = src ? '<img alt="" loading="lazy" src="' + src + '">' : ''; }
      var lib = n === 25 ? 'Porte du 25 décembre' : 'Fenêtre du ' + (n === 1 ? '1er' : n) + MOIS;
      el.setAttribute('aria-label', lib + (ok ? '' : ', pas encore ouverte'));
    });
    var c = document.getElementById('compte');
    if (courant === 0) {
      var t = aujourdhui();
      c.textContent = 'Rendez-vous le 1er décembre pour ouvrir la première fenêtre.';
      if (!dateSim) {
        var cible = new Date(Date.UTC(ANNEE, 11, 1, -1));
        var ms = cible - new Date();
        if (ms > 0 && ms < 40 * 864e5) {
          var j = Math.floor(ms / 864e5), h = Math.floor(ms / 36e5) % 24, mn = Math.floor(ms / 6e4) % 60;
          c.textContent = 'Première fenêtre dans ' + (j ? j + ' j ' : '') + h + ' h ' + String(mn).padStart(2, '0') + ' min';
        }
      }
    } else if (courant >= 25) c.textContent = 'Joyeux Noël. Toutes les fenêtres sont ouvertes.';
    else if (courant === 24) c.textContent = 'Dernière fenêtre avant Noël : le 24 vous attend.';
    else c.textContent = 'Aujourd’hui, la fenêtre n° ' + courant + ' vous attend.';
  }

  var COUL = ['#f7d67c', '#ffb1a1', '#7fe0da', '#ffffff', '#c9b6ff'];

  /* Message */
  var toastT;
  function toast(m) {
    var t = document.getElementById('toast'); t.textContent = m; t.classList.add('vu');
    clearTimeout(toastT); toastT = setTimeout(function () { t.classList.remove('vu'); }, 2800);
  }
  function etincelles(el) {
    var r = el.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    for (var i = 0; i < 18; i++) {
      var e = document.createElement('span'); e.className = 'etincelle';
      e.style.left = cx + 'px'; e.style.top = cy + 'px';
      e.style.background = COUL[i % COUL.length];
      document.body.appendChild(e);
      var a = Math.random() * Math.PI * 2, dist = 40 + Math.random() * 70;
      e.animate([{ transform: 'translate(-50%,-50%) scale(1)', opacity: 1 },
        { transform: 'translate(' + (Math.cos(a) * dist - 4) + 'px,' + (Math.sin(a) * dist - 4) + 'px) scale(.2)', opacity: 0 }],
        { duration: 800 + Math.random() * 400, easing: 'cubic-bezier(.2,.8,.2,1)' }).onfinish = (function (x) { return function () { x.remove(); }; })(e);
    }
  }

  /* Clic sur une fenêtre */
  var source = null;
  grille.addEventListener('click', function (ev) {
    var el = ev.target.closest('[data-jour]'); if (!el) return;
    var n = +el.dataset.jour;
    if (!debloque(n)) {
      el.classList.remove('secoue'); void el.offsetWidth; el.classList.add('secoue');
      if (n <= courant) toast('Cette fenêtre se prépare. Revenez un peu plus tard.');
      else toast('Patience : cette ' + (n === 25 ? 'porte' : 'fenêtre') + ' s’ouvrira le ' + (n === 1 ? '1er' : n) + MOIS + '.');
      return;
    }
    source = el;
    if (!el.classList.contains('ouverte')) {
      memoriser(n); el.classList.remove('dispo'); el.classList.add('ouverte');
      etincelles(el);
      setTimeout(function () { ouvrir(n); }, 750);
    } else ouvrir(n);
  });

  /* Instagram : partage du fichier sur téléphone, sinon téléchargement */
  function insta(url, titre) {
    var nom = url.split('/').pop();
    fetch(url).then(function (r) { return r.blob(); }).then(function (b) {
      var f = new File([b], nom, { type: b.type });
      if (navigator.canShare && navigator.canShare({ files: [f] })) {
        return navigator.share({ files: [f], title: titre }).catch(function () {});
      }
      var a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = nom;
      document.body.appendChild(a); a.click(); a.remove();
      toast('Fichier téléchargé : publiez-le depuis l’application Instagram.');
    }).catch(function () { toast('Téléchargement impossible pour le moment.'); });
  }

  /* Modale */
  var modale = document.getElementById('modale'), media = document.getElementById('media'), actions = document.getElementById('actions');
  var jourOuvert = 0;
  function urlJour(n) { return 'https://www.davidlafait.fr/calendrieravent/' + n; }
  function ouvrir(n) {
    jourOuvert = n;
    var d = JOURS[n] || {};
    document.getElementById('modale-titre').textContent = n === 25 ? 'Le 25 décembre' : (n === 1 ? '1er' : n) + MOIS;
    media.innerHTML = '';
    if (d.video) {
      var v = document.createElement('video');
      v.src = DOSSIER + d.video; v.controls = true; v.autoplay = true; v.playsInline = true; v.loop = true;
      if (d.affichage) v.poster = DOSSIER + d.affichage;
      media.appendChild(v);
      var p = v.play(); if (p && p.catch) p.catch(function () { v.muted = true; v.play(); });
    } else if (d.image || d.affichage) {
      var im = document.createElement('img');
      im.src = DOSSIER + (d.affichage || d.image); im.alt = d.alt || ('Carte du ' + n + MOIS); im.className = 'anime';
      media.appendChild(im);
      var ec = document.createElement('span'); ec.className = 'eclats'; media.appendChild(ec);
    } else {
      media.innerHTML = n === 25
        ? '<div class="attente"><div><span>25</span>Joyeux Noël<small>Merci d’avoir ouvert les fenêtres avec nous.</small></div></div>'
        : '<div class="attente"><div><span>' + n + '</span>Illustration à venir<small>Aperçu : le contenu de ce jour n’est pas encore déposé.</small></div></div>';
    }
    var src = document.getElementById('source-jour');
    if (d.source && d.source.url) {
      src.innerHTML = 'Source : <a target="_blank" rel="noopener" href="' + d.source.url + '">' + (d.source.nom || 'voir la source') + ' ↗</a>';
      if (d.source2 && d.source2.url) src.innerHTML += '<br>Autre source : <a target="_blank" rel="noopener" href="' + d.source2.url + '">' + (d.source2.nom || 'voir la source') + '\u00a0↗</a>';
      src.hidden = false;
    } else { src.hidden = true; src.innerHTML = ''; }
    var lib = (n === 25 ? 'La porte du 25 décembre' : 'La fenêtre du ' + (n === 1 ? '1er' : n) + MOIS) + ' du calendrier de l’Avent de David l’a fait';
    var u = encodeURIComponent(urlJour(n)), t = encodeURIComponent(lib);
    var fichier = d.image || d.video;
    var h = '<div class="ligne">';
    if (d.image) h += '<a href="' + DOSSIER + d.image + '" download>Télécharger la carte</a>';
    if (fichier) h += '<button type="button" class="ig" id="insta">Instagram</button>';
    h += '</div><div class="ligne">';
    h += '<a class="x" target="_blank" rel="noopener" href="https://x.com/intent/post?text=' + t + '&url=' + u + '">X</a>';
    h += '<a class="fb" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=' + u + '">Facebook</a>';
    h += '<a class="wa" target="_blank" rel="noopener" href="https://wa.me/?text=' + t + '%20' + u + '">WhatsApp</a>';
    h += '<button type="button" id="copier">Copier le lien</button></div>';
    actions.innerHTML = h;
    document.getElementById('copier').onclick = function () {
      (navigator.clipboard ? navigator.clipboard.writeText(urlJour(n)) : Promise.reject()).then(function () { toast('Lien copié.'); }, function () { toast(urlJour(n)); });
    };
    var ig = document.getElementById('insta');
    if (ig) ig.onclick = function () { insta(DOSSIER + fichier, lib); };
    majNav();
    modale.hidden = false; document.body.classList.add('modale-ouverte');
    modale.querySelector('.fermer').focus();
    var u = new URL(location.href); u.searchParams.set('jour', n); history.replaceState(null, '', u);
  }
  function suivants(dir) {
    for (var n = jourOuvert + dir; n >= 1 && n <= 25; n += dir) if (debloque(n)) return n;
    return 0;
  }
  function majNav() {
    document.getElementById('prec').disabled = !suivants(-1);
    document.getElementById('suiv').disabled = !suivants(1);
  }
  function aller(dir) {
    var n = suivants(dir); if (!n) return;
    memoriser(n); etat(); ouvrir(n);
  }
  document.getElementById('prec').onclick = function () { aller(-1); };
  document.getElementById('suiv').onclick = function () { aller(1); };
  function fermer() {
    if (modale.hidden) return;
    var v = media.querySelector('video'); if (v) v.pause();
    media.innerHTML = '';
    modale.hidden = true; document.body.classList.remove('modale-ouverte');
    var u = new URL(location.href); u.searchParams.delete('jour'); history.replaceState(null, '', u);
    var cible = grille.querySelector('[data-jour="' + jourOuvert + '"]');
    (cible || source) && (cible || source).focus();
  }
  modale.addEventListener('click', function (e) { if (e.target.hasAttribute('data-fermer')) fermer(); });
  document.addEventListener('keydown', function (e) {
    if (modale.hidden) return;
    if (e.key === 'Escape') fermer();
    if (e.key === 'ArrowLeft') aller(-1);
    if (e.key === 'ArrowRight') aller(1);
  });

  /* Neige */
  function neige() {
    var cv = document.getElementById('neige'); if (!cv.getContext) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var ctx = cv.getContext('2d'), W, H, dpr = Math.min(window.devicePixelRatio || 1, 2), flocons = [];
    function taille() {
      W = cv.clientWidth; H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var nb = Math.round(Math.min(160, W / 9));
      while (flocons.length < nb) flocons.push(nouveau(true));
      flocons.length = nb;
    }
    function nouveau(partout) { return { x: Math.random() * W, y: partout ? Math.random() * H : -6, r: .8 + Math.random() * 2.4, v: .3 + Math.random() * .9, o: Math.random() * 6.28, a: .5 + Math.random() * .5 }; }
    function pas() {
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < flocons.length; i++) {
        var f = flocons[i];
        f.y += f.v; f.o += .01; f.x += Math.sin(f.o) * .35;
        if (f.y > H + 6) flocons[i] = f = nouveau(false);
        ctx.globalAlpha = f.a; ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.283); ctx.fillStyle = '#fff'; ctx.fill();
      }
      requestAnimationFrame(pas);
    }
    taille(); addEventListener('resize', taille); pas();
  }

  /* Démarrage */
  construire();
  if (enApercu) {
    document.body.classList.add('avec-apercu');
    var b = document.createElement('div'); b.className = 'bandeau-apercu';
    b.textContent = apercu ? 'Aperçu : toutes les fenêtres sont ouvertes' : 'Aperçu à la date du ' + dateSim.split('-').reverse().join('/');
    document.body.appendChild(b);
  }
  fetch(BASE + 'assets/avent/jours.json', { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; })
    .then(function (j) {
      JOURS = (j && j.jours) || {};
      etat();
      var dj = +params.get('jour') || +(document.documentElement.getAttribute('data-jour') || 0);
      if (dj && debloque(dj)) { memoriser(dj); etat(); ouvrir(dj); }
    });
  setInterval(etat, 60000);
  neige();
})();
