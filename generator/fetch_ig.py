# Downloads Instagram profile pictures + post images for verified handles into tanitim-site/<slug>/img/
import json, subprocess, os, sys
ROOT = '/Users/dancho/Desktop/petshop'
MAP = {
 'karinca-pet':'karincapetizmir','jako-petshop':'jako.petshop','koylu-akvaryum':'koyluakvaryumpetshop',
 'unsallar-petshop':'unsallar_petshop','elif-akvaryum':'elifakvaryumpetshop','anka-petshop':'ankapetshop3535',
 'tarcin-pet':'tarcinkuaforshop','cizmeli-kedi':'cizmelikedipetshop35','izmir-petshop-yem':'izmirpetshopyem',
 'elada-petshop':'eladapetshop35','german-petshop':'german_petshop_buca','nuhun-gemisi':'nuhungemisipetshopalsancak',
 'haylaz-pati':'haylaz_pati_pet_shop','sans-petshop':'sans.petshop','asvaryum-petshop':'asvaryumpetshopp',
 'yildiz-petshop':'yildiz_petshop35','petrick-petshop':'petrickpetmarket','alican-petshop':'alicanpetshop',
 'lina-petshop':'linapetshop','golden-petshop':'golden_petshop35','duru-pet-market':'durupetmarket',
}
ig = {}
for l in open(f'{ROOT}/data/inbox.jsonl'):
    l = l.strip()
    if l.startswith('{"h"'):
        d = json.loads(l); ig[d['h']] = d
meta = {}
for slug, h in MAP.items():
    d = ig.get(h)
    if not d: print('MISSING', slug, h); continue
    out = f'/Users/dancho/Desktop/personal-portfolio/public/tanitim/{slug}/img'; os.makedirs(out, exist_ok=True)
    items = []
    if d.get('pp'): items.append(('logo.jpg', d['pp'], ''))
    for i, p in enumerate(d.get('posts', [])[:8], 1): items.append((f'ig{i}.jpg', p['s'], p['a']))
    got = []
    for fn, url, alt in items:
        dst = f'{out}/{fn}'
        r = subprocess.run(['curl', '-sL', '-m', '25', '-o', dst, '-w', '%{http_code}', url], capture_output=True, text=True)
        if r.stdout != '200' or os.path.getsize(dst) < 2000:
            if os.path.exists(dst): os.remove(dst)
            continue
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-Z', '1000', dst, '--out', dst], capture_output=True)
        got.append({'file': fn, 'alt': alt})
    meta[slug] = {'handle': h, 'bio': d.get('bio', ''), 'title': d.get('title', ''), 'files': got}
    print(slug, len(got), 'files')
json.dump(meta, open(f'{ROOT}/data/ig_meta.json', 'w'), ensure_ascii=False, indent=1)
