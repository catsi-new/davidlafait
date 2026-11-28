"""Génère les données du site et les pages statiques des thématiques.

Ajouter une thématique ou une carte :
1. compléter site.json (thème : slug, name, image, fil ; carte : id, theme, status, statusText,
   tag, title, body, impact, source{name,url}, file) ;
2. déposer la carte (png + webp) dans assets/cards/, la vignette dans assets/img/themes/,
   l'image de partage 1200×630 dans assets/img/og/<slug>.jpg ;
3. lancer : python build.py --site <site> --data <site.json> --rev <révision>
Seuls assets/js/data.js, thematiques/<slug>.html et sitemap.xml sont réécrits.
"""
import json, html, os, argparse

ap = argparse.ArgumentParser()
ap.add_argument('--site', required=True, help='dossier racine du site (index.html)')
ap.add_argument('--data', required=True, help='chemin de site.json')
ap.add_argument('--rev', required=True, help='révision de cache, ex. 20261201-theme-x')
a = ap.parse_args()
SITE, REV = a.site, a.rev
HERE = os.path.dirname(os.path.abspath(a.data))
data = json.load(open(a.data))
BASE = data['site']['url']
ADH = data['site']['adhesion']
e = lambda s: html.escape(str(s), quote=True)

def header(prefix, current):
    nav = [('index.html#/', 'home', 'Les thématiques'), ('index.html#/fiches', 'fiches', 'Les cartes'), ('index.html#/a-propos', 'about', 'À propos')]
    links = ''.join(f'<a href="{prefix}{h}" data-nav="{k}"{" aria-current=\"page\"" if k == current else ""}>{t}</a>' for h, k, t in nav)
    return f'''<header class="header">
      <div class="header-top">
        <a class="wordmark" href="{prefix}index.html#/" aria-label="David l’a fait, accueil"><img src="{prefix}assets/img/logo-david-la-fait.png" width="104" height="104" alt=""><span class="wordmark-text"><span>David</span> l’a fait</span></a>
        <nav aria-label="Navigation principale">{links}</nav>
      </div>
      <p class="independence">Initiative indépendante · Non officielle</p>
    </header>'''

def footer(prefix):
    return f'''<footer class="footer">
      <a class="footer-brand" href="{prefix}index.html#/"><span>David</span> l’a fait</a>
      <div><p>Initiative indépendante · Non officielle. Illustrations non documentaires. <a href="{prefix}index.html#/a-propos">Notre démarche</a> · <a href="{prefix}mentions-legales.html">Mentions légales</a></p><p><a class="lien-ne" href="{ADH}" target="_blank" rel="noopener">En savoir plus : Nouvelle Énergie ↗</a></p></div>
      <a href="{prefix}index.html#/fiches">Toutes les cartes <span aria-hidden="true">↗</span></a>
    </footer>'''

def filters(cards):
    n = lambda k: sum(c['status'] == k for c in cards)
    b = lambda k, label, cls: f'<button type="button" class="filter{cls}" data-filter="{k}" aria-pressed="{'true' if k == 'all' else 'false'}">{label} <span class="count">· {len(cards) if k == 'all' else n(k)}</span></button>'
    return ('<div class="filters status-filters static-filters" role="group" aria-label="Filtrer par statut">'
            + b('all', 'Toutes', '') + b('realise', 'RÉALISÉ', ' st realise') + b('en-cours', 'EN COURS', ' st en-cours')
            + b('proposition', 'PROPOSITION', ' st proposition')
            + '<span class="legend-caption">Un fait établi, une étape en cours ou une mesure envisagée.</span></div>')

def theme_page(t, cards):
    p = '../'
    url = f'{BASE}thematiques/{t["slug"]}.html'
    desc = t['fil'][:155].rsplit(' ', 1)[0] + '…'
    grid = ''.join(f'''<article class="fiche" data-status="{c['status']}" aria-label="{e(c['title'])}"><figure class="card-visual"><img src="{p}assets/cards/{c['file']}.webp?v={REV}" alt="{e(c['title'])}. Statut : {e(c['statusText'])}." width="1080" height="1620" loading="{'eager' if i < 2 else 'lazy'}"></figure><div class="card-actions"><a class="download" href="{p}assets/cards/{c['file']}.png?v={REV}" target="_blank" rel="noopener" download="{c['file']}.png"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/></svg>Télécharger</a><a class="source-link" href="{e(c['source']['url'])}" target="_blank" rel="noopener noreferrer">Voir la source ↗</a></div></article>''' for i, c in enumerate(cards))
    texts = ''.join(f'''<section class="card-text"><p class="card-tag"><span class="badge {c['status']}">{e(c['statusText'])}</span> {e(c['tag'])}</p><h3>{e(c['title'])}</h3><p>{e(c['body'])}</p>{f'<p><strong>Impact :</strong> {e(c["impact"])}</p>' if c.get('impact') else ''}<p class="card-source">Source : <a href="{e(c['source']['url'])}" target="_blank" rel="noopener noreferrer">{e(c['source']['name'])} ↗</a></p></section>''' for c in cards)
    ld = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": t['name'], "description": t['fil'], "url": url, "isPartOf": {"@type": "WebSite", "name": "David l’a fait", "url": BASE}}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f0dfdc">
  <title>{e(t['name'])} | David l’a fait</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(t['name'])} | David l’a fait">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{BASE}assets/img/og/{t['slug']}.jpg">
  <meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Illustration de la thématique {e(t['name'])}">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="David l’a fait">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(t['name'])} | David l’a fait">
  <meta name="twitter:description" content="{e(desc)}">
  <meta name="twitter:image" content="{BASE}assets/img/og/{t['slug']}.jpg">
  <meta name="twitter:image:alt" content="Illustration de la thématique {e(t['name'])}">
  <link rel="icon" href="{p}assets/img/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="{p}assets/img/favicon-32.png"><link rel="apple-touch-icon" href="{p}assets/img/apple-touch-icon.png">
  <link rel="stylesheet" href="{p}assets/css/base.css">
  <link rel="stylesheet" href="{p}assets/css/style.css?v={REV}">
  <script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
  <script defer src="/_vercel/insights/script.js"></script>
  <script defer src="{p}assets/js/cartes.js?v={REV}"></script>
  <script type="application/ld+json">{ld}</script>
</head>
<body>
  <a class="skip-link" href="#main">Aller au contenu</a>
  <div class="site-shell">
    {header(p, 'home')}
    <main id="main" tabindex="-1">
      <a class="back" href="{p}index.html#/">← Retour aux thématiques</a>
      <section class="theme-intro">
        <div class="theme-intro-text"><p class="eyebrow">Thématique · {len(cards)} cartes</p><h1 class="page-title">{e(t['name'])}</h1><p class="fil">{e(t['fil'])}</p><p class="fil-note">Chaque carte renvoie à sa source.</p></div>
        <img class="david" src="{p}assets/img/david-lisnard.webp" width="440" height="499" alt="David Lisnard">
      </section>
      {filters(cards)}
      <div class="cards-grid">{grid}</div>
      <details class="cards-texts"><summary>Lire le texte des cartes</summary>{texts}</details>
      <a class="back back-bottom" href="{p}index.html#/">← Retour aux thématiques</a>
    </main>
    {footer(p)}
  </div>
</body>
</html>
'''

os.makedirs(f'{SITE}/thematiques', exist_ok=True)
for t in data['themes']:
    cards = [c for c in data['cards'] if c['theme'] == t['slug']]
    open(f'{SITE}/thematiques/{t["slug"]}.html', 'w').write(theme_page(t, cards))
open(f'{SITE}/assets/js/data.js', 'w').write('/* Généré par build.py à partir de site.json. */\nwindow.__SITE__ = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
urls = [BASE] + [f'{BASE}thematiques/{t["slug"]}.html' for t in data['themes']]
open(f'{SITE}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(f'{SITE}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
open(os.path.join(HERE, 'header.html'), 'w').write(header('', 'home') + '\n' + footer(''))
print(len(data['themes']), 'thématiques,', len(data['cards']), 'cartes')
