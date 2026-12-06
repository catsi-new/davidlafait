"""Génère toutes les pages statiques du site à partir de site.json.

Ajouter une thématique ou une carte :
1. compléter site.json (thème : slug, name, image, fil ; carte : id, theme, status, statusText,
   tag, title, body, impact, source{name,url}, file), puis data/descriptions-thematiques.json
   (meta description, environ 150 caractères) et data/sujets-thematiques.json (fin du titre
   « Que propose David Lisnard pour … ? ») ;
2. déposer la carte (png + webp) dans assets/cards/, la vignette dans assets/img/themes/,
   l'image de partage 1200×630 dans assets/img/og/<slug>.jpg ;
3. lancer : python build.py --site <site> --data <site.json> --rev <révision>

Écrit : index.html (accueil avec la grille des thématiques), cartes.html (toutes les cartes),
a-propos.html, thematiques/<slug>.html, cartes/<id>.html (une page par carte),
assets/js/data.js, sitemap.xml, robots.txt, llms.txt, les fichiers CSS/JS à empreinte
(style.<empreinte>.css…), l'en-tête, le pied et les références de mentions-legales.html,
data/dates.json.
Les dates « Mis à jour le » ne changent que si le contenu d'une page change.
Liens et canonicals sans .html (cleanUrls Vercel) ; scripts/preview_pplx.py produit une copie
avec des liens .html pour le site de test pplx.
"""
import json, html, os, re, glob, hashlib, argparse, sys, subprocess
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
_miss = [c['id'] for c in data['cards'] if not os.path.exists(f"{SITE}/assets/img/og/cartes/{c['file']}.jpg")]
if _miss: sys.exit('Images de partage manquantes (lancer scripts/og_cartes.py) : ' + ', '.join(_miss))
data['site']['rev'] = REV
BASE = data['site']['url']            # https://www.davidlafait.fr/
ROOT = BASE.rstrip('/')
ADH = data['site']['adhesion']
DESC = json.load(open(f'{SITE}/data/descriptions-thematiques.json'))
SUJ = json.load(open(f'{SITE}/data/sujets-thematiques.json'))
e = lambda s: html.escape(str(s), quote=True)
SUFFIX = ' | David l’a fait'
def page_title(t): return t + SUFFIX if len(t + SUFFIX) <= 70 else t
THEMES = data['themes']
TH = {t['slug']: t for t in THEMES}
ORDER = {'realise': 0, 'en-cours': 1, 'proposition': 2}
CARDS = sorted(data['cards'], key=lambda c: ([t['slug'] for t in THEMES].index(c['theme']), ORDER[c['status']]))
theme_cards = lambda slug: [c for c in data['cards'] if c['theme'] == slug]
N, M = len(data['cards']), len(THEMES)
COUNT = {k: sum(c['status'] == k for c in data['cards']) for k in ORDER}

# Page « À propos » (texte approuvé, repris de l'ancienne route #/a-propos)
ABOUT = '''<article class="prose"><p class="eyebrow">Notre démarche</p><h1 class="page-title">Des faits, des propositions.<br>Et de quoi les vérifier.</h1><section><h2>Un site indépendant</h2><p>« David l’a fait » est une initiative indépendante, non officielle et non affiliée à Nouvelle Énergie. Ce site rassemble des cartes illustrées sur des actions locales, des travaux parlementaires et des propositions nationales, avec des liens vers les documents qui permettent de les examiner.</p><p>Le nom ne signifie pas que toutes les mesures présentées ont été réalisées : la pastille précise toujours leur statut.</p></section><section><h2>Trois statuts, sans confusion</h2><ul class="statuts"><li><span class="badge realise">RÉALISÉ</span> Où, quand et ce qui a effectivement été mis en place.</li><li><span class="badge en-cours">EN COURS</span> L’étape atteinte et ce qui reste à réaliser.</li><li><span class="badge proposition">PROPOSITION</span> La mesure envisagée, son périmètre et sa source.</li></ul><p>Une réalisation locale ne prouve pas à elle seule les effets d’une proposition nationale. Les effets attendus des propositions sont formulés au futur ; les chiffres de capacité, les objectifs et les résultats mesurés ne sont pas confondus.</p></section><section><h2>Une image pour raconter, une source pour vérifier</h2><p>Les illustrations sont non documentaires : elles ne représentent pas des scènes photographiées et ne constituent pas des preuves visuelles. Les cartes proposent une synthèse ; chaque lien « Voir la source » donne accès à l’unique document cité sur la carte.</p></section><section><h2>Une démarche par thématique</h2><p>Chaque thématique réunit des réalisations cannoises, des actions en cours et des propositions nationales, reliées par un fil conducteur. Chaque carte cite sa source. Le site s’enrichira au fil des thématiques.</p><p><a href="/">Parcourir les thématiques ↗</a></p></section></article>'''

# Dates de mise à jour (contenu seulement)
DATES, changed = dates_lib.update(f'{SITE}/data/dates.json', data, {'a-propos': (ABOUT, '2026-11-18')})
theme_date = lambda slug: DATES['themes'][slug]['date']
card_date = lambda cid: DATES['cards'][cid]['date']
HOME_DATE = max(theme_date(t['slug']) for t in THEMES)
ABOUT_DATE = DATES['pages']['a-propos']['date']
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
JS = lambda *names: ''.join(f'\n  <script defer src="{HASHED["assets/js/" + n + ".js"]}"></script>' for n in names)
FONTS = '''<link rel="preload" href="/assets/fonts/tango-bold.ttf" as="font" type="font/ttf" crossorigin>
  <link rel="preload" href="/assets/fonts/tubqal-regular.otf" as="font" type="font/otf" crossorigin>'''
HOME_OG = (f'{ROOT}/assets/img/og/accueil.jpg', 1200, 630, 'David l’a fait : cartes illustrées sur les réalisations et les propositions de David Lisnard')

def header(current):
    nav = [('/', 'home', 'Les thématiques'), ('/cartes', 'fiches', 'Les cartes'), ('/a-propos', 'about', 'À propos')]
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
      <div><p>Initiative indépendante · Non officielle. Illustrations non documentaires. <a href="/a-propos">Notre démarche</a> · <a href="/mentions-legales">Mentions légales</a></p><p><a class="lien-ne" href="{ADH}" target="_blank" rel="noopener">En savoir plus : Nouvelle Énergie ↗</a></p></div>
      <a href="/cartes">Toutes les cartes <span aria-hidden="true">↗</span></a>
    </footer>'''

def page(*, title, desc, url, ld, main, nav, og=None, og_title=None, og_desc=None, og_type='website', scripts=('cartes',), fonts=False, tail=''):
    img, w, hgt, alt = og or HOME_OG
    ot, od = og_title or title, og_desc or desc
    return f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f0dfdc">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:title" content="{e(ot)}">
  <meta property="og:description" content="{e(od)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{img}">
  <meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{hgt}">
  <meta property="og:image:alt" content="{e(alt)}">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="David l’a fait">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(ot)}">
  <meta name="twitter:description" content="{e(od)}">
  <meta name="twitter:image" content="{img}">
  <meta name="twitter:image:alt" content="{e(alt)}">
  {FONTS + chr(10) + '  ' if fonts else ''}<link rel="icon" href="/assets/img/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png"><link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  {CSS}
  <script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
  <script defer src="/_vercel/insights/script.js"></script>{JS(*scripts)}
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
  <a class="skip-link" href="#main">Aller au contenu</a>
  <div class="site-shell">
    {header(nav)}
    <main id="main" tabindex="-1">
      {main}
    </main>
    {footer()}
  </div>{tail}
</body>
</html>
'''

def crumbs(url, *items):
    lst = [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE}]
    lst += [{"@type": "ListItem", "position": i + 2, "name": n, "item": u} for i, (n, u) in enumerate(items)]
    return {"@type": "BreadcrumbList", "@id": url + "#fil", "itemListElement": lst}

DOWNLOAD_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/></svg>'
def actions(c):
    return (f'<div class="card-actions"><a class="download" href="/assets/cards/{c["file"]}.png?v={REV}" target="_blank" rel="noopener" download="{c["file"]}.png">{DOWNLOAD_SVG}Télécharger</a>'
            f'<a class="source-link" href="{e(c["source"]["url"])}" target="_blank" rel="noopener noreferrer">Voir la source ↗</a></div>')
def thumb(c, i):
    """Carte dans une grille : un clic (ou un toucher) sur l'image ouvre la page de la carte."""
    return (f'<article class="fiche" data-status="{c["status"]}" data-id="{e(c["id"])}" aria-label="{e(c["title"])}"><figure class="card-visual">'
            f'<a class="card-open" href="/cartes/{c["id"]}" aria-label="Ouvrir la carte : {e(c["title"])}"><img src="/assets/cards/{c["file"]}.webp?v={REV}" alt="{e(c["title"])}. Statut : {e(c["statusText"])}." width="1080" height="1620" loading="{"eager" if i < 2 else "lazy"}"></a>'
            f'</figure>{actions(c)}</article>')

def filters(cards, static=True):
    n = lambda k: sum(c['status'] == k for c in cards)
    b = lambda k, label, cls: f'<button type="button" class="filter{cls}" data-filter="{k}" aria-pressed="{'true' if k == 'all' else 'false'}">{label} <span class="count">· {len(cards) if k == 'all' else n(k)}</span></button>'
    return (f'<div class="filters status-filters{" static-filters" if static else ""}" role="group" aria-label="Filtrer par statut">'
            + b('all', 'Toutes', '') + b('realise', 'RÉALISÉ', ' st realise') + b('en-cours', 'EN COURS', ' st en-cours')
            + b('proposition', 'PROPOSITION', ' st proposition')
            + '<span class="legend-caption">Un fait établi, une étape en cours ou une mesure envisagée.</span></div>')

def search(placeholder):
    return f'<label class="search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg><span class="sr-only">{placeholder}</span><input type="search" placeholder="{placeholder}" autocomplete="off"><button type="button" aria-label="Effacer la recherche" hidden>×</button></label>'
def empty(title, text):
    return f'<div class="empty"><h2>{title}</h2><p>{text}</p><a href="/">Retrouver les thématiques ↗</a></div>'

# ---------- Pages thématiques ----------
def theme_page(t, cards):
    url = f'{ROOT}/thematiques/{t["slug"]}'
    desc = DESC[t['slug']]
    h1 = f'Que propose David Lisnard pour {SUJ[t["slug"]]}\u00a0?'
    title = page_title(h1)
    og = f'{ROOT}/assets/img/og/{t["slug"]}.jpg'
    iso = theme_date(t['slug'])
    grid = ''.join(thumb(c, i) for i, c in enumerate(cards))
    texts = ''.join(f'''<section class="card-text"><p class="card-tag"><span class="badge {c['status']}">{e(c['statusText'])}</span> {e(c['tag'])}</p><h3><a href="/cartes/{c['id']}">{e(c['title'])}</a></h3><p>{e(c['body'])}</p>{f'<p><strong>Impact :</strong> {e(c["impact"])}</p>' if c.get('impact') else ''}<p class="card-source">Source : <a href="{e(c['source']['url'])}" target="_blank" rel="noopener noreferrer">{e(c['source']['name'])} ↗</a></p>{f'<p class="card-source">Autre source : <a href="{e(c["source2"]["url"])}" target="_blank" rel="noopener noreferrer">{e(c["source2"]["name"])} ↗</a></p>' if c.get('source2') else ''}</section>''' for c in cards)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": h1, "description": desc, "inLanguage": "fr-FR",
         "dateModified": iso, "image": og, "isPartOf": {"@type": "WebSite", "name": "David l’a fait", "url": BASE},
         "about": {"@type": "Person", "name": "David Lisnard"}, "breadcrumb": {"@id": url + "#fil"},
         "mainEntity": {"@type": "ItemList", "name": t['name'], "numberOfItems": len(cards), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": c['title'], "url": f'{ROOT}/cartes/{c["id"]}', "image": f'{ROOT}/assets/cards/{c["file"]}.png'} for i, c in enumerate(cards)]}},
        crumbs(url, (t['name'], url))]}
    main = f'''<a class="back back-home" href="/">Retour aux thématiques</a>
      <section class="theme-intro">
        <div class="theme-intro-text"><p class="eyebrow">{e(t['name'])} · {len(cards)} cartes</p><h1 class="page-title">{e(h1)}</h1><p class="fil">{e(t['fil'])}</p><p class="fil-note">Chaque carte renvoie à sa source. Mis à jour le <time datetime="{iso}">{dates_lib.fr_date(iso)}</time>.</p></div>
        <img class="david" src="/assets/img/david-lisnard.webp" width="440" height="499" alt="David Lisnard">
      </section>
      {filters(cards)}
      <div class="cards-grid">{grid}</div>
      <details class="cards-texts"><summary>Lire le texte des cartes</summary>{texts}</details>
      <a class="back back-home back-bottom" href="/">Retour aux thématiques</a>'''
    return page(title=title, desc=desc, url=url, ld=ld, main=main, nav='home',
                og=(og, 1200, 630, f'Illustration de la thématique {t["name"]}'))

# ---------- Pages des cartes ----------
STATUS_LABEL = {'realise': 'Réalisation de David Lisnard', 'en-cours': 'Action en cours de David Lisnard', 'proposition': 'Proposition de David Lisnard'}
def card_title(c):
    t = c['title'].rstrip(' .')
    for suffix in (f' | {STATUS_LABEL[c["status"]]}', ' | David Lisnard'):
        if len(t + suffix) <= 70: return t + suffix
    return t
SMALL = {'de', 'du', 'des', 'la', 'le', 'les', 'l’', "l'", 'd’', "d'", 'et', 'à', 'au', 'aux', 'en', 'pour', 'par', 'un', 'une', 'sur', 'dans', 'avec', 'sans', 'ou', 'qui', 'que'}
def card_desc(c, limit=155):
    """Texte de la carte + Impact, coupé proprement (fin de mot) sous 155 caractères."""
    body, imp = c['body'].strip(), (c.get('impact') or '').strip()
    full = f'{body} {imp}'.strip()
    if len(full) <= limit: return full
    room = limit - len(body) - 2          # espace + « … »
    words, out = imp.split(), []
    for w in words:
        if len(' '.join(out + [w])) > room: break
        out.append(w)
    while out and (out[-1].lower().strip(',;:') in SMALL or out[-1].lower().endswith(('’', "'"))): out.pop()
    cut = " ".join(out).rstrip(",;:")
    if len(out) >= 5 and cut.count('«') == cut.count('»') and cut.count('"') % 2 == 0: return f'{body} {cut}…'
    return body
def card_page(c):
    t = TH[c['theme']]
    url, turl = f'{ROOT}/cartes/{c["id"]}', f'{ROOT}/thematiques/{t["slug"]}'
    title, desc, iso = card_title(c), card_desc(c), card_date(c['id'])
    png = f'{ROOT}/assets/cards/{c["file"]}.png'
    others = [o for o in theme_cards(c['theme']) if o['id'] != c['id']]   # même ordre que la page thématique
    lst = ''.join(f'<li><a href="/cartes/{o["id"]}">{e(o["title"])}</a> <span class="badge {o["status"]}">{e(o["statusText"])}</span></li>' for o in others)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url, "url": url, "name": title, "headline": c['title'], "description": desc, "inLanguage": "fr-FR",
         "dateModified": iso, "image": png,
         "primaryImageOfPage": {"@type": "ImageObject", "url": png, "contentUrl": png, "width": 1080, "height": 1620, "caption": c['title']},
         "citation": {"@type": "CreativeWork", "name": c['source']['name'], "url": c['source']['url']},
         "isPartOf": {"@type": "CollectionPage", "@id": turl, "name": t['name']},
         "about": {"@type": "Person", "name": "David Lisnard"}, "breadcrumb": {"@id": url + "#fil"}},
        crumbs(url, (t['name'], turl), (c['title'], url))]}
    impact = f'<section class="impact"><h2>Impact</h2><p>{e(c["impact"])}</p></section>' if c.get('impact') else ''
    retour = lambda extra='': f'''<nav class="back-nav{extra}" aria-label="Retour"><a class="back" href="/thematiques/{t['slug']}">← Retour à la thématique « {e(t['name'])} »</a><a class="back back-home" href="/">Retour aux thématiques</a></nav>'''
    main = f'''{retour()}
      <article class="detail-grid">
        <div class="detail-picture" data-title="{e(c['title'])}"><figure class="card-visual"><img src="/assets/cards/{c['file']}.webp?v={REV}" alt="{e(c['title'])}. Statut : {e(c['statusText'])}." width="1080" height="1620" fetchpriority="high"></figure>{actions(c)}</div>
        <div class="detail-copy"><p class="card-tag"><span class="badge {c['status']}">{e(c['statusText'])}</span> {e(c['tag'])}</p><h1>{e(c['title'])}</h1><p>{e(c['body'])}</p>{impact}<p class="card-source">Source : <a href="{e(c['source']['url'])}" target="_blank" rel="noopener noreferrer">{e(c['source']['name'])} ↗</a></p>{f'<p class="card-source">Autre source : <a href="{e(c["source2"]["url"])}" target="_blank" rel="noopener noreferrer">{e(c["source2"]["name"])} ↗</a></p>' if c.get('source2') else ''}
          <section class="detail-section"><h2>Dans la même thématique</h2>
            <div class="theme-chapo"><a href="/thematiques/{t['slug']}" tabindex="-1" aria-hidden="true"><img src="/{t['image'].lstrip('/')}?v={REV}" width="600" height="600" alt="" loading="lazy"></a><div><h3><a href="/thematiques/{t['slug']}">{e(t['name'])}</a></h3><p class="fil">{e(t['fil'])}</p></div></div>
            <ul class="meme-theme">{lst}</ul>
          </section>
        </div>
      </article>
      {retour(' back-bottom')}'''
    return page(title=title, desc=desc, url=url, ld=ld, main=main, nav='fiches', og_type='article',
                og=(f'{ROOT}/assets/img/og/cartes/{c["file"]}.jpg', 1200, 630, f'{c["title"]}. Statut : {c["statusText"]}.'))

# ---------- Les cartes ----------
CARTES_TITLE = 'Les cartes à partager | David l’a fait'
CARTES_DESC = f'David l’a fait : {N} cartes illustrées, {COUNT["realise"]} réalisations, {COUNT["en-cours"]} actions en cours et {COUNT["proposition"]} propositions de David Lisnard, chacune avec sa source.'
def cartes_page():
    url = f'{ROOT}/cartes'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": 'Les cartes à partager', "description": CARTES_DESC, "inLanguage": "fr-FR",
         "dateModified": HOME_DATE, "isPartOf": {"@type": "WebSite", "name": "David l’a fait", "url": BASE},
         "about": {"@type": "Person", "name": "David Lisnard"}, "breadcrumb": {"@id": url + "#fil"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": N, "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": c['title'], "url": f'{ROOT}/cartes/{c["id"]}'} for i, c in enumerate(CARDS)]}},
        crumbs(url, ('Les cartes', url))]}
    main = f'''<a class="back back-home" href="/">Retour aux thématiques</a>
      <div class="page-heading"><p class="eyebrow">La collection</p><h1 class="page-title">Les cartes à partager</h1><p>{N} cartes, classées par thématique. Les réalisations, les actions en cours et les propositions restent distinctes.</p></div>
      <div class="section-head">{filters(CARDS, static=False)}{search("Rechercher une carte…")}</div>
      <div class="cards-grid collection-grid">{''.join(thumb(c, i) for i, c in enumerate(CARDS))}</div>
      <div id="cards-empty" hidden>{empty("Aucune carte pour cette sélection", "Modifiez le statut ou effacez votre recherche.")}</div>
      <a class="back back-home back-bottom" href="/">Retour aux thématiques</a>'''
    return page(title=CARTES_TITLE, desc=CARTES_DESC, url=url, ld=ld, main=main, nav='fiches', scripts=('data', 'app', 'cartes'),
                tail='\n  <div id="announcement" class="sr-only" role="status" aria-live="polite"></div>')

# ---------- À propos ----------
ABOUT_TITLE = 'À propos : notre démarche | David l’a fait'
ABOUT_DESC = 'David l’a fait est une initiative indépendante et non officielle : trois statuts distincts, une source par carte et des illustrations non documentaires.'
def about_page():
    url = f'{ROOT}/a-propos'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "AboutPage", "@id": url, "url": url, "name": ABOUT_TITLE, "description": ABOUT_DESC, "inLanguage": "fr-FR",
         "dateModified": ABOUT_DATE, "isPartOf": {"@type": "WebSite", "name": "David l’a fait", "url": BASE}, "breadcrumb": {"@id": url + "#fil"}},
        crumbs(url, ('À propos', url))]}
    main = f'<a class="back back-home" href="/">Retour aux thématiques</a>{ABOUT}'
    return page(title=ABOUT_TITLE, desc=ABOUT_DESC, url=url, ld=ld, main=main, nav='about')

# ---------- Accueil ----------
HOME_TITLE = 'David Lisnard : réalisations à Cannes et propositions | David l’a fait'
HOME_DESC = f'Ce que David Lisnard a réalisé à Cannes et ce qu’il propose pour la France : {N} cartes illustrées par thématique, chacune avec sa source.'
HOME_SUMMARY = f'Ce site rassemble {N} cartes illustrées sur les réalisations de David Lisnard à Cannes et ses propositions pour la France, classées en {M} thématiques. Chaque carte indique son statut et cite sa source : choisissez une thématique et suivez le fil, du réalisé à la proposition. D’autres thématiques sont en préparation.'
def home_page():
    tiles = ''.join(f'''<li data-slug="{t['slug']}"><a class="theme-tile" href="/thematiques/{t['slug']}"><img src="/{t['image'].lstrip('/')}?v={REV}" width="600" height="600" alt="" loading="{'eager' if i < 4 else 'lazy'}"><span class="tile-arrow" aria-hidden="true">↗</span><span class="tile-label">{e(t['name'])}<span class="tile-count">{len(theme_cards(t['slug']))} carte{'s' if len(theme_cards(t['slug'])) > 1 else ''}</span></span></a></li>''' for i, t in enumerate(THEMES))
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": BASE + "#site", "url": BASE, "name": "David l’a fait", "inLanguage": "fr-FR",
         "description": "Initiative indépendante et non officielle : cartes illustrées et sourcées sur les réalisations et les propositions de David Lisnard."},
        {"@type": "WebPage", "@id": BASE, "url": BASE, "name": HOME_TITLE, "description": HOME_DESC, "inLanguage": "fr-FR",
         "dateModified": HOME_DATE, "isPartOf": {"@id": BASE + "#site"}, "about": {"@type": "Person", "name": "David Lisnard"},
         "image": f"{ROOT}/assets/img/og/accueil.jpg"}]}
    main = f'''<section class="intro"><div class="intro-text"><h1>Des réalisations, des propositions et les sources pour comprendre.</h1><p class="principle">Un fait documenté. Un fil logique. Les liens pour approfondir.</p></div><img class="david" src="/assets/img/david-lisnard.webp" width="440" height="499" alt="David Lisnard"></section>
      <section aria-labelledby="themes-title"><div class="section-head"><h2 id="themes-title">Les thématiques</h2>{search("Rechercher un sujet…")}</div><ul class="theme-grid">{tiles}</ul><div id="theme-empty" hidden>{empty("Aucune thématique trouvée", "Essayez un autre mot ou effacez la recherche.")}</div></section>
      <div class="home-note"><div><p class="home-summary">{e(HOME_SUMMARY)}</p><p>Mis à jour le <time datetime="{HOME_DATE}">{dates_lib.fr_date(HOME_DATE)}</time>.</p></div><a href="/cartes">Voir les {N} cartes ↗</a></div>'''
    return page(title=HOME_TITLE, desc=HOME_DESC, url=BASE, ld=ld, main=main, nav='home', fonts=True,
                og_title='David l’a fait', og_desc='Ce qu’il a fait. Ce qu’il propose. Des cartes illustrées et les sources pour comprendre.',
                scripts=('data', 'app', 'cartes'),
                tail='\n  <div id="announcement" class="sr-only" role="status" aria-live="polite"></div>')

# ---------- Écriture ----------
os.makedirs(f'{SITE}/thematiques', exist_ok=True)
os.makedirs(f'{SITE}/cartes', exist_ok=True)
for t in THEMES:
    open(f'{SITE}/thematiques/{t["slug"]}.html', 'w').write(theme_page(t, theme_cards(t['slug'])))
ids = {c['id'] for c in data['cards']}
for old in glob.glob(f'{SITE}/cartes/*.html'):
    if os.path.basename(old)[:-5] not in ids: os.remove(old)
for c in data['cards']:
    open(f'{SITE}/cartes/{c["id"]}.html', 'w').write(card_page(c))
open(f'{SITE}/cartes.html', 'w').write(cartes_page())
open(f'{SITE}/a-propos.html', 'w').write(about_page())
open(f'{SITE}/index.html', 'w').write(home_page())

# Mentions légales : contenu rédigé à la main ; en-tête, pied, références à empreinte et JSON-LD regénérés
def refs(s):
    s = re.sub(r'<link rel="stylesheet" href="/?assets/css/base[^"]*">\s*<link rel="stylesheet" href="/?assets/css/style[^"]*">', CSS, s)
    for rel, dst in HASHED.items():
        stem, ext = os.path.splitext(rel)
        s = re.sub(r'src="/?' + re.escape(stem) + r'(\.[0-9a-f]{10})?' + re.escape(ext) + r'(\?v=[^"]*)?"', f'src="{dst}"', s)
    return s
ml = open(f'{SITE}/mentions-legales.html').read()
ml = refs(ml)
ml = re.sub(r'<header class="header">.*?</header>', lambda m: header(''), ml, flags=re.S)
ml = re.sub(r'<footer class="footer">.*?</footer>', lambda m: footer(), ml, flags=re.S)
ml = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', '', ml, flags=re.S)
mlu = f'{ROOT}/mentions-legales'
ml = ml.replace('</head>', '  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", **crumbs(mlu, ('Mentions légales', mlu))}, ensure_ascii=False) + '</script>\n</head>', 1)
open(f'{SITE}/mentions-legales.html', 'w').write(ml)

# Sitemap (adresses propres, lastmod = date de mise à jour du contenu), robots.txt, llms.txt
urls = ([(BASE, HOME_DATE), (f'{ROOT}/cartes', HOME_DATE), (f'{ROOT}/a-propos', ABOUT_DATE)]
        + [(f'{ROOT}/thematiques/{t["slug"]}', theme_date(t['slug'])) for t in THEMES]
        + [(f'{ROOT}/cartes/{c["id"]}', card_date(c['id'])) for c in CARDS])
open(f'{SITE}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n')
open(f'{SITE}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
open(os.path.join(HERE, 'header.html'), 'w').write(header('home') + '\n' + footer())
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_llms.py'), '--data', a.data], check=True, cwd=SITE)
print(M, 'thématiques,', N, 'cartes,', len(urls), 'adresses dans le sitemap ; dates modifiées :', ', '.join(changed) or 'aucune')
