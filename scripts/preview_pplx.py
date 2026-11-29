"""Copie de prévisualisation pour le site de test pplx (pas d'adresses propres) :
python3 scripts/preview_pplx.py <site> <dist>  — liens internes en .html, sans scripts/data/.github."""
import re, glob, os, subprocess, sys
site, dist = sys.argv[1], sys.argv[2]
subprocess.run(['rsync', '-a', '--delete'] + [f'--exclude={x}' for x in ['.git', '.github', 'scripts', 'data', 'header.html', '.vercelignore', '.gitignore', '.DS_Store']] + [site.rstrip('/') + '/', dist], check=True)
for f in glob.glob(f'{dist}/*.html') + glob.glob(f'{dist}/thematiques/*.html') + glob.glob(f'{dist}/assets/js/app.*.js'):
    s = open(f).read(); o = s
    s = re.sub(r'href="/thematiques/([a-z0-9-]+)"', r'href="/thematiques/\1.html"', s)
    s = s.replace('href="/mentions-legales"', 'href="/mentions-legales.html"')
    s = s.replace('const themePage = slug => `/thematiques/${slug}`;', 'const themePage = slug => `/thematiques/${slug}.html`;')
    if s != o: open(f, 'w').write(s)
print('copie pplx prête :', dist)
