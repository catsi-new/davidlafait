"""Signale à Bing (IndexNow) les adresses du sitemap. Lancé par .github/workflows/indexnow.yml après chaque mise à jour de main."""
import re, json, sys, time, urllib.request
HOST = 'www.davidlafait.fr'
KEY = '5741fe3603188eeaa9d667a9420bf248'
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'davidlafait-indexnow'}), timeout=30).read().decode()
# attendre que Vercel serve la nouvelle version (le fichier clé doit répondre)
for _ in range(20):
    try:
        if get(f'https://{HOST}/{KEY}.txt').strip() == KEY: break
    except Exception: pass
    time.sleep(15)
urls = re.findall(r'<loc>([^<]+)</loc>', get(f'https://{HOST}/sitemap.xml'))
body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    r = urllib.request.urlopen(req, timeout=30); print('IndexNow', r.status, len(urls), 'adresses')
except urllib.error.HTTPError as err:
    print('IndexNow', err.code, err.read()[:200]); sys.exit(0 if err.code in (200, 202) else 1)
