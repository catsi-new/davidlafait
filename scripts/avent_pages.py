#!/usr/bin/env python3
"""Génère les pages de partage du calendrier : calendrieravent/1.html … 25.html.

Chaque page affiche le calendrier (et ouvre le jour s'il est arrivé). Son image de partage
(X, Facebook, WhatsApp) est l'annonce « Que cache la fenêtre n° N ? » jusqu'au jour N inclus,
puis, à partir du lendemain, l'image de la carte si elle a été déposée (og/jour-NN-carte.jpg).
Lancé chaque nuit par .github/workflows/avent.yml ; sans dépendance.
"""
import json, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

R = Path(__file__).resolve().parent.parent
SITE = 'https://www.davidlafait.fr/'
ANNEE = 2026

def paris_today():
    if len(sys.argv) > 1: return datetime.strptime(sys.argv[1], '%Y-%m-%d').date()
    # heure de Paris en décembre : UTC+1
    return (datetime.now(timezone.utc) + timedelta(hours=1)).date()

def main():
    src = (R / 'calendrieravent.html').read_text()
    jours = json.loads((R / 'assets/avent/jours.json').read_text()).get('jours', {})
    today = paris_today()
    out = R / 'calendrieravent'; out.mkdir(exist_ok=True)
    for n in range(1, 26):
        jour = datetime(ANNEE, 12, n).date()
        d = jours.get(str(n), {})
        carte = R / f'assets/avent/og/jour-{n:02d}-carte.jpg'
        apres = today > jour and carte.exists()
        quand = '1er' if n == 1 else str(n)
        nom = 'La porte du 25 décembre' if n == 25 else f'La fenêtre n° {n}'
        if apres:
            img = f'assets/avent/og/jour-{n:02d}-carte.jpg'
            desc = d.get('titre') or f'{nom} du calendrier de l’Avent est ouverte.'
            alt = d.get('titre') or f'Carte du {quand} décembre'
        else:
            img = f'assets/avent/og/jour-{n:02d}.jpg'
            desc = (f'Que cache la porte du 25 ?' if n == 25 else f'Que cache la fenêtre n° {n} ?') + f' Ouverture le {quand} décembre sur davidlafait.fr.'
            alt = f'La maison du calendrier de l’Avent, {nom.lower()} illuminée'
        titre = f'{nom} · Le calendrier de l’Avent de David l’a fait'
        url = f'{SITE}calendrieravent/{n}'
        h = src.replace('data-base="" data-jour=""', f'data-base="../" data-jour="{n}"')
        h = re.sub(r'(href|src)="assets/', r'\1="../assets/', h)
        h = re.sub(r'<title>.*?</title>', f'<title>{titre}</title>', h)
        h = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + titre, h)
        h = re.sub(r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*', lambda m: m.group(1) + desc, h)
        h = re.sub(r'(<meta (?:property|name)="(?:og|twitter):image" content=")[^"]*', lambda m: m.group(1) + SITE + img, h)
        h = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda m: m.group(1) + alt, h)
        h = h.replace(f'content="{SITE}calendrieravent"', f'content="{url}"').replace(f'href="{SITE}calendrieravent"', f'href="{url}"')
        f = out / f'{n}.html'
        if not f.exists() or f.read_text() != h:
            f.write_text(h); print('mis à jour :', f.name, '→', img)

if __name__ == '__main__':
    main()
