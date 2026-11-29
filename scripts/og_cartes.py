"""Images de partage des cartes (X, WhatsApp, Facebook, LinkedIn) : 1200×630 JPG léger.

  python3 scripts/og_cartes.py --site . --data data/site.json [--only <id> ...]

Pour chaque carte : l'illustration entière (fenêtre 1016×800 de la carte PNG) à gauche,
le titre de la carte, repris tel quel, à droite sur fond crème, « davidlafait.fr » en bas.
Écrit assets/img/og/cartes/<file>.jpg (lu par build.py pour og:image et twitter:image).
Le PNG vertical de 1,8 Mo n'était pas affiché par WhatsApp ni par X.
"""
import json, os, argparse
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('--site', default='.'); ap.add_argument('--data', default='data/site.json')
ap.add_argument('--only', nargs='*')
a = ap.parse_args()
SITE = os.path.abspath(a.site)
data = json.load(open(a.data, encoding='utf-8'))
FONT = os.path.join(SITE, 'assets/fonts/tubqal-bold.otf')
CREAM, INK, VIOLET, TEAL = '#F9F4EB', '#1B2E4B', '#8363B3', '#227B75'
W, H, IW = 1200, 630, 803          # IW : largeur de l'illustration (1004×788 -> 803×630)
PANEL = W - IW - 6                  # colonne du titre
OUT = os.path.join(SITE, 'assets/img/og/cartes'); os.makedirs(OUT, exist_ok=True)


def lines_for(d, title, f, width):
    out, cur = [], ''
    for w in title.split():
        s = (cur + ' ' + w).strip()
        if d.textlength(s, font=f) <= width: cur = s
        else: out.append(cur); cur = w
    return out + [cur]


def make(c):
    card = Image.open(os.path.join(SITE, 'assets/cards', c['file'] + '.png')).convert('RGB')
    assert card.size == (1080, 1620), (c['id'], card.size)
    ill = card.crop((38, 38, 1042, 826)).resize((IW, H), Image.LANCZOS)
    im = Image.new('RGB', (W, H), CREAM); im.paste(ill, (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((IW, 0, IW + 6, H), fill=VIOLET)
    for size in (48, 44, 40, 36, 32):
        f = ImageFont.truetype(FONT, size)
        L = lines_for(d, c['title'], f, PANEL - 60)
        lh = round(size * 1.17)
        if len(L) * lh <= 470: break
    cx = IW + 6 + PANEL // 2
    y0 = (H - 40 - len(L) * lh) // 2
    for i, l in enumerate(L): d.text((cx, y0 + i * lh), l, font=f, fill=INK, anchor='ma')
    d.text((cx, H - 38), 'davidlafait.fr', font=ImageFont.truetype(FONT, 24), fill=TEAL, anchor='ms')
    im.save(os.path.join(OUT, c['file'] + '.jpg'), quality=85, optimize=True)
    return len(L), size


n = 0
for c in data['cards']:
    if a.only and c['id'] not in a.only: continue
    make(c); n += 1
print(n, 'images de partage ->', OUT)
