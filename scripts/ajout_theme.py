#!/usr/bin/env python3
"""Ajoute UNE thématique au site en une commande, sans toucher au reste.

  python3 scripts/ajout_theme.py <dossier-du-lot> [--site .] [--dry-run]

Le dossier du lot contient :
  theme.json   {"theme": {"slug", "name", "fil", "description", "sujet"},
                "apres": "<slug existant>" | null (null = en dernier),
                "cards": [{"id", "status", "tag", "title", "body", "impact",
                           "source": {"name", "url"}, "file"}, ...]}
  vignette.png|jpg|webp   illustration carrée du thème
  <file>.png              une carte 1080x1620 par entrée de "cards"

Étapes : contrôle du lot -> images (prepare_assets) -> data/site.json,
descriptions et sujets -> build.py avec la révision actuelle (inchangée, pour
que les pages existantes restent identiques) -> contrôle que seuls les
fichiers attendus ont changé. Aucun commit, aucune publication.
"""
import json, os, re, subprocess, sys, argparse, glob
STATUS = {'realise': 'RÉALISÉ', 'en-cours': 'EN COURS', 'proposition': 'PROPOSITION'}
ap = argparse.ArgumentParser(); ap.add_argument('lot'); ap.add_argument('--site', default='.')
ap.add_argument('--dry-run', action='store_true'); a = ap.parse_args()
SITE, LOT = os.path.abspath(a.site), os.path.abspath(a.lot)
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *x: os.path.join(SITE, *x)
spec = json.load(open(os.path.join(LOT, 'theme.json'), encoding='utf-8'))
data = json.load(open(P('data/site.json'), encoding='utf-8'))
desc = json.load(open(P('data/descriptions-thematiques.json'), encoding='utf-8'))
suj = json.load(open(P('data/sujets-thematiques.json'), encoding='utf-8'))
t, cards, err = spec['theme'], spec['cards'], []
slug = t.get('slug', '')
# 1. contrôle du lot (rien n'est écrit si une erreur est trouvée)
if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', slug): err.append(f'slug invalide : {slug!r}')
if any(x['slug'] == slug for x in data['themes']): err.append(f'thème déjà présent : {slug}')
for k in ('name', 'fil', 'description', 'sujet'):
    if not t.get(k, '').strip(): err.append(f'thème : champ {k} manquant')
if len(t.get('description', '')) > 160: err.append(f'description de {len(t["description"])} caractères (max 160)')
if spec.get('apres') and not any(x['slug'] == spec['apres'] for x in data['themes']): err.append(f'"apres" inconnu : {spec["apres"]}')
vign = [f for f in glob.glob(os.path.join(LOT, 'vignette.*')) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
if len(vign) != 1: err.append('il faut exactement un fichier vignette.(png|jpg|webp)')
ids, files = {c['id'] for c in data['cards']}, {c['file'] for c in data['cards']}
if not cards: err.append('aucune carte')
for c in cards:
    cid = c.get('id', '?')
    for k in ('id', 'status', 'tag', 'title', 'body', 'impact', 'file'):
        if not str(c.get(k, '')).strip(): err.append(f'{cid} : champ {k} manquant')
    s = c.get('source')
    if not isinstance(s, dict) or not s.get('name') or not str(s.get('url', '')).startswith('http'):
        err.append(f'{cid} : il faut une seule source {{name, url}}')
    if c.get('status') not in STATUS: err.append(f'{cid} : statut {c.get("status")!r} (realise, en-cours, proposition)')
    if cid in ids or [x['id'] for x in cards].count(cid) > 1: err.append(f'{cid} : id déjà utilisé')
    if c.get('file') in files: err.append(f'{cid} : fichier déjà utilisé')
    if 'download=1' in str(s and s.get('url')): err.append(f'{cid} : retirer download=1 de la source')
    png = os.path.join(LOT, f'{c.get("file")}.png')
    if not os.path.exists(png): err.append(f'{cid} : {c.get("file")}.png absent du lot')
    else:
        from PIL import Image
        if Image.open(png).size != (1080, 1620): err.append(f'{cid} : la carte doit faire 1080x1620')
if err: sys.exit('Lot refusé :\n- ' + '\n- '.join(err))
print(f'Lot valide : {t["name"]} ({len(cards)} cartes)')
if a.dry_run: sys.exit(0)
# 2. images
run = lambda *cmd: subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
for c in cards: run(sys.executable, f'{HERE}/prepare_assets.py', 'card', os.path.join(LOT, c['file'] + '.png'), SITE)
run(sys.executable, f'{HERE}/prepare_assets.py', 'theme', vign[0], slug, SITE)
# images de partage 1200×630 des nouvelles cartes (lues par build.py)
run(sys.executable, f'{HERE}/og_cartes.py', '--site', SITE, '--data', os.path.join(LOT, 'theme.json'), '--only', *[c['id'] for c in cards])
# 3. données
theme = {'slug': slug, 'name': t['name'], 'image': f'assets/img/themes/{slug}.webp', 'fil': t['fil']}
pos = len(data['themes']) if not spec.get('apres') else [x['slug'] for x in data['themes']].index(spec['apres']) + 1
data['themes'].insert(pos, theme)
for c in cards:
    data['cards'].append({'id': c['id'], 'theme': slug, 'status': c['status'], 'statusText': STATUS[c['status']],
                          'tag': c['tag'], 'title': c['title'], 'body': c['body'], 'impact': c['impact'],
                          'source': {'name': c['source']['name'], 'url': c['source']['url']}, 'file': c['file']})
desc[slug], suj[slug] = t['description'], t['sujet']
for f, obj in (('site.json', data), ('descriptions-thematiques.json', desc), ('sujets-thematiques.json', suj)):
    open(P('data', f), 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=1 if f == 'site.json' else 2) + ('' if f == 'site.json' else '\n'))
# 4. génération, révision inchangée
rev = re.search(r'\?v=([0-9a-z-]+)', open(P('index.html'), encoding='utf-8').read()).group(1)
out = run(sys.executable, f'{HERE}/build.py', '--site', SITE, '--data', P('data/site.json'), '--rev', rev)
print(out.strip().splitlines()[-1])
# 5. contrôle : seuls les fichiers attendus changent
st = subprocess.run(['git', '-C', SITE, 'status', '--porcelain', '-uall'], capture_output=True, text=True).stdout.splitlines()
changed = sorted(l[3:] for l in st)
attendus = {f'thematiques/{slug}.html', f'assets/img/themes/{slug}.webp', f'assets/img/og/{slug}.jpg',
            'index.html', 'cartes.html', 'sitemap.xml', 'llms.txt', 'data/dates.json', 'data/site.json',
            'data/descriptions-thematiques.json', 'data/sujets-thematiques.json', 'assets/js/data.js'}
for c in cards: attendus |= {f'cartes/{c["id"]}.html', f'assets/cards/{c["file"]}.png', f'assets/cards/{c["file"]}.webp', f'assets/img/og/cartes/{c["file"]}.jpg'}
ok_re = re.compile(r'assets/js/data\.[0-9a-f]+\.js$')
autres = [f for f in changed if f not in attendus and not ok_re.match(f)]
print(f'{len(changed)} fichiers modifiés ou créés.')
if autres: print('À vérifier (hors périmètre attendu) :\n- ' + '\n- '.join(autres))
else: print('Aucun autre fichier touché : thématiques et cartes existantes identiques.')
home = open(P('index.html'), encoding='utf-8').read()
manque = [u for u in [f'/thematiques/{slug}'] if u not in home]
page = open(P('thematiques', f'{slug}.html'), encoding='utf-8').read()
manque += [f'/cartes/{c["id"]}' for c in cards if f'/cartes/{c["id"]}' not in page]
print('Liens du nouveau thème : ' + ('tous présents' if not manque else 'MANQUANTS ' + ', '.join(manque)))
print(f'Aperçu : node scripts/apercu.mjs {slug} {cards[0]["id"]}')
