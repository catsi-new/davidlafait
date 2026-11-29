#!/usr/bin/env python3
"""Génère llms.txt à partir de site.json et de data/descriptions-thematiques.json."""
import json, argparse, os
ap = argparse.ArgumentParser()
ap.add_argument('--site', default='.')
ap.add_argument('--data', required=True)
a = ap.parse_args()
data = json.load(open(a.data, encoding='utf-8'))
desc = json.load(open(os.path.join(a.site, 'data', 'descriptions-thematiques.json'), encoding='utf-8'))
base = data['site']['url'].rstrip('/')
lines = ["# David l'a fait", "",
         "> Initiative indépendante et non officielle, non affiliée à Nouvelle Énergie. Cartes illustrées sourcées sur les réalisations de David Lisnard à Cannes et ses propositions pour la France.",
         "", "## Thématiques"]
for t in data['themes']:
    d = desc[t['slug']].rstrip('.')
    lines.append(f"- [{t['name']}]({base}/thematiques/{t['slug']}) : {d if d.startswith('David') else d[0].lower() + d[1:]}{'' if d.endswith('.') else '.'}")
lines += ["", "## Autres pages",
          f"- [Toutes les cartes]({base}/cartes) : les cartes classées par statut",
          f"- [Notre démarche]({base}/a-propos) : statuts, sources, indépendance", ""]
open(os.path.join(a.site, 'llms.txt'), 'w', encoding='utf-8').write("\n".join(lines))
print(f"llms.txt : {len(data['themes'])} thématiques")
