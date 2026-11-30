#!/usr/bin/env python3
"""Ajoute le contenu d'un jour au calendrier de l'Avent.

  python3 scripts/avent_jour.py 7 --image carte.png [--video canva.mp4] [--alt "texte"]
        [--titre "Titre de la carte"] [--source-nom "TV5MONDE"] [--source-url "https://…"]

Crée aussi l'image de partage d'après révélation assets/avent/og/jour-07-carte.jpg
(utilisée à partir du lendemain par scripts/avent_pages.py), puis régénère les pages de partage.
Crée assets/avent/jours/jour-07.png (téléchargement), jour-07.webp (affichage, 720 px),
jour-07.mp4 (compressé, lecture rapide) et met à jour assets/avent/jours.json.
"""
import argparse, json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image

RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / 'assets/avent/jours'
MANIF = RACINE / 'assets/avent/jours.json'

ap = argparse.ArgumentParser()
ap.add_argument('jour', type=int)
ap.add_argument('--image')
ap.add_argument('--video')
ap.add_argument('--alt')
ap.add_argument('--titre')
ap.add_argument('--source-nom')
ap.add_argument('--source-url')
a = ap.parse_args()
if not 1 <= a.jour <= 25: sys.exit('Jour entre 1 et 25.')
if not (a.image or a.video): sys.exit('Donner --image et/ou --video.')
DOSSIER.mkdir(parents=True, exist_ok=True)
nom = f'jour-{a.jour:02d}'
m = json.loads(MANIF.read_text()) if MANIF.exists() else {'jours': {}}
e = m['jours'].get(str(a.jour), {})
if a.image:
    im = Image.open(a.image).convert('RGBA')
    im.save(DOSSIER / f'{nom}.png', optimize=True)
    w = 720; im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(DOSSIER / f'{nom}.webp', quality=86)
    e['image'] = f'{nom}.png'; e['affichage'] = f'{nom}.webp'
if a.video:
    sortie = DOSSIER / f'{nom}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.video, '-vf', "scale='min(1080,iw)':-2",
                    '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(sortie)], check=True)
    e['video'] = f'{nom}.mp4'
    if 'affichage' not in e:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(sortie), '-vframes', '1', '-vf', 'scale=720:-2',
                        str(DOSSIER / f'{nom}.webp')], check=True)
        e['affichage'] = f'{nom}.webp'
if a.alt: e['alt'] = a.alt
if a.titre: e['titre'] = a.titre
if a.source_url: e['source'] = {'nom': a.source_nom or 'Voir la source', 'url': a.source_url}
m['jours'][str(a.jour)] = e
m['jours'] = dict(sorted(m['jours'].items(), key=lambda kv: int(kv[0])))
MANIF.write_text(json.dumps(m, ensure_ascii=False, indent=1) + '\n')

# Image de partage après révélation : carte à gauche, texte à droite
from PIL import ImageDraw, ImageFont, ImageFilter
og = Image.new('RGB', (1200, 630), (36, 54, 95))
fond = Image.open(RACINE / 'assets/avent/maison.webp').convert('RGB').resize((1200, 1600)).crop((0, 300, 1200, 930)).filter(ImageFilter.GaussianBlur(18))
og = Image.blend(og, fond, 0.35)
carte = Image.open(DOSSIER / f'{nom}.webp').convert('RGBA')
h = 570; w = round(carte.width * h / carte.height)
if w > 520: w = 520; h = round(carte.height * w / carte.width)
cr = carte.resize((w, h), Image.LANCZOS); og.paste(cr, (40, (630 - h) // 2), cr)
d = ImageDraw.Draw(og)
F = RACINE / 'scripts/fonts/nunito-900.ttf'
f1, f2, f3 = ImageFont.truetype(str(F), 26), ImageFont.truetype(str(F), 50), ImageFont.truetype(str(RACINE / 'assets/fonts/tubqal-regular.otf'), 26)
x = 40 + w + 50; y = 150
d.text((x, y), 'LE CALENDRIER DE L’AVENT', font=f1, fill=(247, 214, 124)); y += 38
d.text((x, y), 'David', font=f1, fill=(191, 224, 255)); d.text((x + d.textlength('David ', font=f1), y), 'l’a fait', font=f1, fill=(255, 255, 255)); y += 60
quand = '1er' if a.jour == 1 else str(a.jour)
titre = e.get('titre') or (f'Le {quand} décembre')
mots, lignes, cur = titre.split(), [], ''
for m_ in mots:
    t = (cur + ' ' + m_).strip()
    if d.textlength(t, font=f2) > 1200 - x - 40 and cur: lignes.append(cur); cur = m_
    else: cur = t
lignes.append(cur)
for l in lignes[:4]: d.text((x, y), l, font=f2, fill=(255, 255, 255)); y += 60
d.text((x, y + 20), f'Fenêtre du {quand} décembre · davidlafait.fr', font=f3, fill=(246, 234, 223))
(RACINE / 'assets/avent/og').mkdir(exist_ok=True)
og.save(RACINE / f'assets/avent/og/jour-{a.jour:02d}-carte.jpg', quality=86)
subprocess.run([sys.executable, str(RACINE / 'scripts/avent_pages.py')], check=True)
print(f'Jour {a.jour} : {e}')
