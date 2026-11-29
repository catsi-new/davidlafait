"""Prépare les images au format du site.
  carte  : python prepare_assets.py card  <carte.png 1080x1620> <site>   -> assets/cards/<nom>.png + .webp 720x1080
  thème  : python prepare_assets.py theme <illustration> <slug> <site>   -> assets/img/themes/<slug>.webp 600x600
                                                                          + assets/img/og/<slug>.jpg 1200x630
Recadrage centré (cover), sans déformation. Ne touche à aucun autre fichier."""
import sys, os, shutil
from PIL import Image, ImageOps
kind = sys.argv[1]
if kind == 'card':
    src, site = sys.argv[2], sys.argv[3]
    name = os.path.splitext(os.path.basename(src))[0]
    im = Image.open(src).convert('RGBA')  # garder la transparence des coins (un WebP RGB les noircit)
    assert im.size == (1080, 1620), f'carte attendue en 1080x1620, reçu {im.size}'
    dst = f'{site}/assets/cards/{name}.png'
    if os.path.abspath(src) != os.path.abspath(dst): shutil.copy(src, dst)
    im.resize((720, 1080), Image.LANCZOS).save(f'{site}/assets/cards/{name}.webp', quality=86, exact=True)
    print('ok', name)
elif kind == 'theme':
    src, slug, site = sys.argv[2], sys.argv[3], sys.argv[4]
    im = Image.open(src).convert('RGB')
    ImageOps.fit(im, (600, 600), Image.LANCZOS).save(f'{site}/assets/img/themes/{slug}.webp', quality=86)
    ImageOps.fit(im, (1200, 630), Image.LANCZOS).save(f'{site}/assets/img/og/{slug}.jpg', quality=85)
    print('ok', slug)
