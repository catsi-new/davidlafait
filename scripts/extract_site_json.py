"""Reconstitue site.json à partir de assets/js/data.js (site local ou en ligne).
Usage : python extract_site_json.py <data.js | URL> <sortie site.json>"""
import json, sys, urllib.request
src, out = sys.argv[1], sys.argv[2]
txt = urllib.request.urlopen(urllib.request.Request(src, headers={'User-Agent': 'Mozilla/5.0'})).read().decode() if src.startswith('http') else open(src, encoding='utf-8').read()
body = txt.split('window.__SITE__ =', 1)[1].strip().rstrip(';').strip()
data = json.loads(body)
json.dump(data, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(data['themes']), 'thématiques,', len(data['cards']), 'cartes ->', out)
