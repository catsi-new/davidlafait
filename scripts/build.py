"""Génère les données du site et les pages statiques des thématiques.

Ajouter une thématique ou une carte :
1. compléter site.json (thème : slug, name, image, fil ; carte : id, theme, status, statusText,
   tag, title, body, impact, source{name,url}, file), puis data/descriptions-thematiques.json
   (meta description, environ 150 caractères) et data/sujets-thematiques.json (fin du titre
   « Que propose David Lisnard pour … ? ») ;
2. déposer la carte (png + webp) dans assets/cards/, la vignette dans assets/img/themes/,
   l'image de partage 1200×630 dans assets/img/og/<slug>.jpg ;
3. lancer : python build.py --site <site> --data <site.json> --rev <révision>

Réécrit : assets/js/data.js, thematiques/<slug>.html, sitemap.xml, robots.txt, llms.txt,
les fichiers CSS/JS à empreinte (style.<empreinte>.css…), les références et l'en-tête
de index.html et mentions-legales.html, data/dates.json.
Les dates « Mis à jour le » ne changent que si le contenu d'une thématique ou d'une carte change.
Liens et canonicals sans .html (cleanUrls Vercel) ; --preview-html produit des liens .html
pour un hébergement sans adresses propres (site de test pplx).
"""
import json, html, os, re, glob, hashlib, argparse, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dates_lib

ap = argparse.ArgumentParser()
ap.add_argument('--site', required=True, help='dossier racine du site (index.html)')
ap.add_argument('--data', required=True, help='chemin de site.json')
ap.add_argument('--rev', required=True, help='révision de cache des images, ex. 20261201-theme-x')
a = ap.parse_args()
SITE, REV = a.site, a.rev
HERE = os.path.dirname(os.path.abspath(a.data))
data = json.load(open(a.data))
data['site']['rev'] = REV
BASE = data['site']['url']            # https://www.davidlafait.fr/
ROOT = BASE.rstrip('/')
ADH = data['site']['adhesion']
DESC = json.load(open(f'{SITE}/data/descriptions-thematiques.json'))
SUJ = json.load(open(f'{SITE}/data/sujets-thematiques.json'))
e = lambda s: html.escape(str(s), quote=True)
SUFFIX = ' | David l’a fait'
def page_title(t): return t + SUFFIX if len(t + SUFFIX) <= 70 else t

# Dates de mise à jour (contenu seulement)
DATES, changed = dates_lib.update(f'{SITE}/data/dates.json', data)
theme_date = lambda slug: DATES['themes'][slug]['date']
HOME_DATE = max(theme_date(t['slug']) for t in data['themes'])
data['site']['updated'] = HOME_DATE
data['site']['updatedText'] = dates_lib.fr_date(HOME_DATE)

# data.js puis fichiers à empreinte
open(f'{SITE}/assets/js/data.js', 'w').write('/* Généré par build.py à partir de site.json. */\nwindow.__SITE__ = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
HASHED = {}
for rel in ['assets/css/base.css', 'assets/css/style.css', 'assets/js/data.js', 'assets/js/app.js', 'assets/js/cartes.js']:
    src = f'{SITE}/{rel}'
    body = open(src, 'rb').read()
    stem, ext = os.path.splitext(rel)
    name = f'{stem}.{hashlib.sha256(body).hexdigest()[:10]}{ext}'
    for old in glob.glob(f'{SITE}/{stem}.*{ext}'):
        if re.fullmatch(re.escape(f'{SITE}/{stem}') + r'\.[0-9a-f]{10}' + re.escape(ext), old) and old != f'{SITE}/{name}':
            os.remove(old)
    open(f'{SITE}/{name}', 'wb').write(body)
    HASHED[rel] = '/' + name
CSS = ''.join(f'<link rel="stylesheet" href="{HASHED[r]}">' for r in ['assets/css/base.css', 'assets/css/style.css'])

def header(current):
    nav = [('/', 'home', 'Les thématiques'), ('/#/fiches', 'fiches', 'Les cartes'), ('/#/a-propos', 'about', 'À propos')]
    links = ''.join(f'<a href="{h}" data-nav="{k}"{" aria-current=\"page\"" if k == current else ""}>{t}</a>' for h, k, t in nav)
    return f'''<header class="header">
      <div class="header-top">
        <a class="wordmark" href="/" aria-label="David l’a fait, accueil"><img src="/assets/img/logo-david-la-fait.png" width="104" height="104" alt=""><span class="wordmark-text"><span>David</span> l’a fait</span></a>
        <nav aria-label="Navigation principale">{links}</nav>
      </div>
      <p class="independence">Initiative indépendante · Non officielle</p>
    </header>'''

def footer():
    return f'''<footer class="footer">
      <a class="footer-brand" href="/"><span>David</span> l’a fait</a>
      <div><p>Initiative indépendante · Non officielle. Illustrations non documentaires. <a href="/#/a-propos">Notre démarche</a> · <a href="/mentions-legales">Mentions légales</a></p><p><a class="lien-ne" href="{ADH}" target="_blank" rel="noopener">En savoir plus : Nouvelle Énergie ↗</a></p></div>
      <a href="/#/fiches">Toutes les cartes <span aria-hidden="true">↗</span></a>
    </footer>'''

def filters(cards):
    n = lambda k: sum(c['status'] == k for c in cards)
    b = lambda k, label, cls: f'<button type="button" class="filter{cls}" data-filter="{k}" aria-pressed="{'true' if k == 'all' else 'false'}">{label} <span class="count">· {len(cards) if k == 'all' else n(k)}</span></button>'
    return ('<div class="filters status-filters static-filters" role="group" aria-label="Filtrer par statut">'
            + b('all', 'Toutes', '') + b('realise', 'RÉALISÉ', ' st realise') + b('en-cours', 'EN COURS', ' st en-cours')
            + b('proposition', 'PROPOSITION', ' st proposition')
            + '<span class="legend-caption">Un fait établi, une étape en cours ou une mesure envisagée.</span></div>')

def theme_page(t, cards):
    url = f'{ROOT}/thematiques/{t["slug"]}'
    desc = DESC[t['slug']]
    h1 = f'Que propose David Lisnard pour {SUJ[t["slug"]]}\u00a0?'
    title = page_title(h1)
    og = f'{ROOT}/assets/img/og/{t["slug"]}.jpg'
    iso = theme_date(t['slug'])
    grid = ''.join(f'''<article class="fiche" data-status="{c['status']}" aria-label="{e(c['title'])}"><figure class="card-visual"><img src="/assets/cards/{c['file']}.webp?v={REV}" alt="{e(c['title'])}. Statut : {e(c['statusText'])}." width="1080" height="1620" loading="{'eager' if i < 2 else 'lazy'}"></figure><div class="card-actions"><a class="download" href="/assets/cards/{c['file']}.png?v={REV}" target="_blank" rel="noopener" download="{c['file']}.png"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/></svg>Télécharger</a><a class="source-link" href="{e(c['source']['url'])}" target="_blank" rel="noopener noreferrer">Voir la source ↗</a></div></article>''' for i, c in enumerate(cards))
    texts = ''.join(f'''<section class="card-text"><p class="card-tag"><span class="badge {c['status']}">{e(c['statusText'])}</span> {e(c['tag'])}</p><h3>{e(c['title'])}</h3><p>{e(c['body'])}</p>{f'<p><strong>Impact :</strong> {e(c["impact"])}</p>' if c.get('impact') else ''}<p class="card-source">Source : <a href="{e(c['source']['url'])}" target="_blank" rel="noopener noreferrer">{e(c['source']['name'])} ↗</a></p></section>''' for c in cards)
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": h1, "description": desc, "inLanguage": "fr-FR",
         "dateModified": iso, "image": og, "isPartOf": {"@type": "WebSite", "name": "David l’a fait", "url": BASE},
         "about": {"@type": "Person", "name": "David Lisnard"}, "breadcrumb": {"@id": url + "#fil"},
         "mainEntity": {"@type": "ItemList", "name": t['name'], "numberOfItems": len(cards), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": c['title'], "image": f'{ROOT}/assets/cards/{c["file"]}.png'} for i, c in enumerate(cards)]}},
        {"@type": "BreadcrumbList", "@id": url + "#fil", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": t['name'], "item": url}]}]}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f0dfdc">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Illustration de la thématique {e(t['name'])}">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="David l’a fait">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(desc)}">
  <meta name="twitter:image" content="{og}">
  <meta name="twitter:image:alt" content="Illustration de la thématique {e(t['name'])}">
  <link rel="icon" href="/assets/img/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png"><link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  {CSS}
  <script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
  <script defer src="/_vercel/insights/script.js"></script>
  <script defer src="{HASHED['assets/js/cartes.js']}"></script>
  <script type="application/ld+json">{ld}</script>
</head>
<body>
  <a class="skip-link" href="#main">Aller au contenu</a>
  <div class="site-shell">
    {header('home')}
    <main id="main" tabindex="-1">
      <a class="back" href="/">← Retour aux thématiques</a>
      <section class="theme-intro">
        <div class="theme-intro-text"><p class="eyebrow">{e(t['name'])} · {len(cards)} cartes</p><h1 class="page-title">{e(h1)}</h1><p class="fil">{e(t['fil'])}</p><p class="fil-note">Chaque carte renvoie à sa source. Mis à jour le <time datetime="{iso}">{dates_lib.fr_date(iso)}</time>.</p></div>
        <img class="david" src="/assets/img/david-lisnard.webp" width="440" height="499" alt="David Lisnard">
      </section>
      {filters(cards)}
      <div class="cards-grid">{grid}</div>
      <details class="cards-texts"><summary>Lire le texte des cartes</summary>{texts}</details>
      <a class="back back-bottom" href="/">← Retour aux thématiques</a>
    </main>
    {footer()}
  </div>
</body>
</html>
'''

os.makedirs(f'{SITE}/thematiques', exist_ok=True)
for t in data['themes']:
    cards = [c for c in data['cards'] if c['theme'] == t['slug']]
    open(f'{SITE}/thematiques/{t["slug"]}.html', 'w').write(theme_page(t, cards))

# Accueil et mentions légales : références à empreinte, titre, description, JSON-LD
N, M = len(data['cards']), len(data['themes'])
HOME_TITLE = 'David Lisnard : réalisations à Cannes et propositions | David l’a fait'
HOME_DESC = f'Ce que David Lisnard a réalisé à Cannes et ce qu’il propose pour la France : {N} cartes illustrées par thématique, chacune avec sa source.'
def refs(s):
    s = re.sub(r'<link rel="stylesheet" href="/?assets/css/base[^"]*">\s*<link rel="stylesheet" href="/?assets/css/style[^"]*">', CSS, s)
    for rel, dst in HASHED.items():
        stem, ext = os.path.splitext(rel)
        s = re.sub(r'src="/?' + re.escape(stem) + r'(\.[0-9a-f]{10})?' + re.escape(ext) + r'(\?v=[^"]*)?"', f'src="{dst}"', s)
    return s
def ld_block(s, obj):
    block = '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'
    s = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    return s.replace('</head>', f'  {block}\n</head>', 1)
idx = open(f'{SITE}/index.html').read()
idx = refs(idx)
idx = re.sub(r'<title>.*?</title>', f'<title>{e(HOME_TITLE)}</title>', idx)
idx = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(HOME_DESC)}">', idx)
idx = ld_block(idx, {"@context": "https://schema.org", "@graph": [
    {"@type": "WebSite", "@id": BASE + "#site", "url": BASE, "name": "David l’a fait", "inLanguage": "fr-FR",
     "description": "Initiative indépendante et non officielle : cartes illustrées et sourcées sur les réalisations et les propositions de David Lisnard."},
    {"@type": "WebPage", "@id": BASE, "url": BASE, "name": HOME_TITLE, "description": HOME_DESC, "inLanguage": "fr-FR",
     "dateModified": HOME_DATE, "isPartOf": {"@id": BASE + "#site"}, "about": {"@type": "Person", "name": "David Lisnard"},
     "image": f"{ROOT}/assets/img/og/accueil.jpg"}]})
open(f'{SITE}/index.html', 'w').write(idx)
ml = open(f'{SITE}/mentions-legales.html').read()
ml = refs(ml)
ml = ld_block(ml, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE},
    {"@type": "ListItem", "position": 2, "name": "Mentions légales", "item": f"{ROOT}/mentions-legales"}]})
open(f'{SITE}/mentions-legales.html', 'w').write(ml)

# Sitemap (adresses propres, lastmod = date de mise à jour du contenu), robots.txt, llms.txt
urls = [(BASE, HOME_DATE)] + [(f'{ROOT}/thematiques/{t["slug"]}', theme_date(t['slug'])) for t in data['themes']]
open(f'{SITE}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n')
open(f'{SITE}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
open(os.path.join(HERE, 'header.html'), 'w').write(header('home') + '\n' + footer())
import subprocess
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_llms.py'), '--data', a.data], check=True, cwd=SITE)
print(M, 'thématiques,', N, 'cartes ; dates modifiées :', ', '.join(changed) or 'aucune')
