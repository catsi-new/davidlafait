"""Dates de mise à jour : changent uniquement quand le contenu d'une page change."""
import json, hashlib, os, datetime
FR = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
CARD_KEYS = ('id','status','statusText','tag','title','body','impact','source','file')
def h(obj): return hashlib.sha1(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
def card_sig(c): return h([c.get(k) for k in CARD_KEYS])
def theme_sig(t, cards): return h([t.get('name'), t.get('fil'), [card_sig(c) for c in cards]])
def fr_date(iso):
    y, m, d = map(int, iso.split('-')); return f"{'1er' if d == 1 else d} {FR[m-1]} {y}"
def today():
    try:
        from zoneinfo import ZoneInfo; return datetime.datetime.now(ZoneInfo('Europe/Paris')).date().isoformat()
    except Exception: return datetime.date.today().isoformat()
def update(path, data, pages=None):
    """Met à jour dates.json : une date ne change que si l'empreinte du contenu change.
    pages : {clé: (contenu, date initiale)} pour les pages fixes (ex. à propos)."""
    store = json.load(open(path)) if os.path.exists(path) else {'themes': {}, 'cards': {}}
    changed = []
    for c in data['cards']:
        s = card_sig(c); cur = store['cards'].get(c['id'])
        if not cur or cur['hash'] != s: store['cards'][c['id']] = {'hash': s, 'date': today()}; changed.append(c['id'])
    for t in data['themes']:
        s = theme_sig(t, [c for c in data['cards'] if c['theme'] == t['slug']]); cur = store['themes'].get(t['slug'])
        if not cur or cur['hash'] != s: store['themes'][t['slug']] = {'hash': s, 'date': today()}; changed.append(t['slug'])
    for key, (content, seed) in (pages or {}).items():
        s = h(content); cur = store.setdefault('pages', {}).get(key)
        if not cur: store['pages'][key] = {'hash': s, 'date': seed or today()}
        elif cur['hash'] != s: store['pages'][key] = {'hash': s, 'date': today()}; changed.append(key)
    json.dump(store, open(path, 'w'), ensure_ascii=False, indent=1, sort_keys=True); open(path, 'a').write('\n')
    return store, changed
