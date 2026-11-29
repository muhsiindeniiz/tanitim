#!/usr/bin/env python3
"""Builds one static demo site per business into tanitim-site/<slug>/ (Vercel-ready).

Inputs
  data/petshops.json   curated content per business (written by hand)
  data/maps.json       Google Maps details (address, hours, hero photo, reviews)
  data/ig_meta.json    Instagram handle, bio and downloaded image list
Run
  python3 generator/build.py            # build all
  python3 generator/build.py karinca-pet  # build one
"""
import json, os, re, sys, html, subprocess, urllib.parse, shutil, struct, colorsys, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tanitim-site')
DATA = os.path.join(ROOT, 'data')
CFG = json.load(open(os.path.join(DATA, 'config.json')))
BASE_URL = CFG['base_url'].rstrip('/')
TPL = open(os.path.join(ROOT, 'generator', 'template.html'), encoding='utf-8').read()

ICON_WA = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4C2.7 15.7 2.2 13.9 2.2 12 2.2 6.6 6.6 2.2 12 2.2c2.6 0 5.1 1 6.9 2.9 1.8 1.8 2.9 4.3 2.9 6.9 0 5.4-4.4 9.8-9.8 9.8zm8.4-18.2C18.1 1.3 15.2.1 12 .1 5.5.1.1 5.4.1 12c0 2.1.6 4.1 1.6 5.9L0 24l6.3-1.6c1.7.9 3.7 1.4 5.7 1.4 6.6 0 11.9-5.3 11.9-11.9 0-3.2-1.2-6.2-3.5-8.3z"/></svg>'
ICON_PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'
ICON_PIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>'
ICON_IG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.4A4 4 0 1 1 12.6 8 4 4 0 0 1 16 11.4z"/><line x1="17.5" y1="6.5" x2="17.5" y2="6.5"/></svg>'

PALETTES = {  # primary, primary-dark, accent, soft
    'coral': ('#F2613F', '#C9452A', '#FFB547', '#FFEDE6'),
    'sun':   ('#E8930C', '#B86F00', '#2F7DF6', '#FFF3DC'),
    'leaf':  ('#2E9E62', '#1F7748', '#FFB547', '#E5F6EC'),
    'teal':  ('#0E9AA7', '#0A7480', '#FFB547', '#E2F5F6'),
    'ocean': ('#2E6FE8', '#1E51B8', '#FFC145', '#E7EFFE'),
    'grape': ('#7556E8', '#5639C4', '#FFC145', '#EFEBFF'),
    'berry': ('#DB3F78', '#B42A5C', '#FFC145', '#FDE8F0'),
    'ink':   ('#2B3A67', '#1B264A', '#FFB547', '#E9ECF5'),
}

PET_INFO = {
    'kedi':     ('🐱', 'Kedi', 'Kedi Maması & Kum', 'Kuru ve yaş mamalar, ödül maması, topaklanan kumlar.'),
    'kopek':    ('🐶', 'Köpek', 'Köpek Maması & Ödül', 'Her yaşa uygun mamalar, kemik ve ödüller.'),
    'kus':      ('🦜', 'Kuş', 'Kuş Yemi & Kafes', 'Muhabbet, kanarya ve papağan yemleri, kafes ekipmanları.'),
    'balik':    ('🐠', 'Balık', 'Akvaryum & Balık', 'Akvaryum, filtre, yem ve süs balıkları.'),
    'kemirgen': ('🐹', 'Kemirgen', 'Kemirgen & Tavşan', 'Hamster, tavşan ve guinea pig yem ve talaşları.'),
    'surungen': ('🐢', 'Sürüngen', 'Kaplumbağa & Sürüngen', 'Yem, teraryum ve bakım ürünleri.'),
}
EXTRA_INFO = {
    'aksesuar': ('🧸', 'Aksesuar & Oyuncak', 'Tasma, yatak, taşıma çantası, tırmalama ve oyuncaklar.', 'aksesuar'),
    'kuafor':   ('✂️', 'Pet Kuaför', 'Yıkama, tıraş, tırnak ve tüy bakımı. Randevuyla.', 'pet kuaför randevusu'),
    'kiyafet':  ('🧥', 'Pet Kıyafetleri', 'Kedi ve köpekler için mont, kazak ve tasarım kıyafetler.', 'pet kıyafetleri'),
    'bakim':    ('🧴', 'Bakım & Hijyen', 'Şampuan, pire-kene ürünleri, tüy bakım ve hijyen ürünleri.', 'bakım ürünleri'),
    'akvaryum': ('🐠', 'Akvaryum Kurulum', 'Akvaryum kurulumu, bitkiler, ekipman ve canlılar.', 'akvaryum'),
}
DAYS = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']


def clean(s):
    """Strip Google Maps icon glyphs (private-use unicode) and stray whitespace."""
    return re.sub(r'[\ue000-\uf8ff\u200b-\u200f\u202a-\u202e]', '', str(s or '')).strip()


def genitive(name):
    """Turkish possessive suffix: Market'in, Petshop'un, Masalı'nın, Rainbow35'in."""
    w = name.strip().split()[-1].lower()
    digit = {'0': 'ın', '1': 'in', '2': 'nin', '3': 'ün', '4': 'ün', '5': 'in', '6': 'nın', '7': 'nin', '8': 'in', '9': 'un'}
    if w[-1] in digit: return f"{name}'{digit[w[-1]]}"
    vowels = [c for c in w if c in 'aeıioöuü']
    last = vowels[-1] if vowels else 'e'
    suf = {'a': 'ın', 'ı': 'ın', 'e': 'in', 'i': 'in', 'o': 'un', 'u': 'un', 'ö': 'ün', 'ü': 'ün'}[last]
    if w[-1] in 'aeıioöuü': suf = 'n' + suf
    return f"{name}'{suf}"


def esc(s):
    return html.escape(str(s or ''), quote=True)


def wa_number(phone):
    p = re.sub(r'\D', '', phone or '')
    if p.startswith('0'): p = p[1:]
    if not p.startswith('90'): p = '90' + p
    return p


def fmt_phone(phone):
    p = re.sub(r'\D', '', phone or '')
    if len(p) == 11:
        return f'{p[0:4]} {p[4:7]} {p[7:9]} {p[9:11]}'
    return phone


def parse_hours(rows, override=None):
    """Maps rows look like 'Pazartesi09:00–21:00'. Returns {day: value} or {}."""
    if override:
        return override
    out = {}
    for r in rows or []:
        for d in sorted(DAYS, key=len, reverse=True):
            if r.startswith(d):
                val = clean(r[len(d):])
                val = re.sub(r'\s*\(.*?\)', '', val)  # drop holiday notes
                val = re.split(r'Saatler farklı|Bayram|Tatil', val)[0].strip()
                if val:
                    out[d] = val.replace(' - ', '–')
                break
    return out if len(out) >= 5 else {}


def avg_color(path):
    tmp = path + '.1x1.bmp'
    subprocess.run(['sips', '-s', 'format', 'bmp', '-z', '1', '1', path, '--out', tmp], capture_output=True)
    try:
        b = open(tmp, 'rb').read()
        off = struct.unpack('<I', b[10:14])[0]
        bl, g, r = b[off], b[off + 1], b[off + 2]
        return r, g, bl
    except Exception:
        return None
    finally:
        if os.path.exists(tmp): os.remove(tmp)


def pick_palette(biz, logo_path):
    if biz.get('palette'): return biz['palette']
    rgb = avg_color(logo_path) if logo_path else None
    if rgb:
        h, l, s = colorsys.rgb_to_hls(*[c / 255 for c in rgb])
        if s > 0.18 and 0.12 < l < 0.9:
            deg = h * 360
            for lim, name in [(18, 'coral'), (48, 'sun'), (160, 'leaf'), (200, 'teal'), (250, 'ocean'), (290, 'grape'), (340, 'berry'), (361, 'coral')]:
                if deg < lim: return name
    keys = ['coral', 'leaf', 'teal', 'ocean', 'grape', 'berry', 'sun']
    if 'balik' in biz.get('pets', []) or 'akvaryum' in biz.get('extras', []):
        keys = ['ocean', 'teal']
    return keys[int(hashlib.md5(biz['slug'].encode()).hexdigest(), 16) % len(keys)]


def monogram_svg(name, p, pd):
    letters = ''.join(w[0] for w in re.findall(r'[A-Za-zÇĞİÖŞÜçğıöşü]+', name)[:2]).upper() or 'P'
    return (f'<svg viewBox="0 0 84 84" role="img" aria-label="{esc(name)}"><defs><linearGradient id="mg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{p}"/><stop offset="1" stop-color="{pd}"/></linearGradient></defs>'
            f'<circle cx="42" cy="42" r="42" fill="url(#mg)"/><text x="42" y="54" text-anchor="middle" font-family="Baloo 2,Nunito,sans-serif" '
            f'font-weight="800" font-size="34" fill="#fff">{esc(letters)}</text></svg>')


def maps_photo(url, w=1200, h=1500):
    if not url: return None
    return re.sub(r'=w\d+-h\d+[^/]*$', f'=w{w}-h{h}-k-no', url) if '=w' in url else url + f'=w{w}-h{h}-k-no'


def download(url, dst):
    r = subprocess.run(['curl', '-sL', '-m', '25', '-o', dst, '-w', '%{http_code}', url], capture_output=True, text=True)
    ok = r.stdout == '200' and os.path.exists(dst) and os.path.getsize(dst) > 3000
    if ok:
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-Z', '1400', dst, '--out', dst], capture_output=True)
    elif os.path.exists(dst):
        os.remove(dst)
    return ok


def make_og(src, dst):
    shutil.copy(src, dst)
    subprocess.run(['sips', '--resampleWidth', '1200', dst], capture_output=True)
    subprocess.run(['sips', '-c', '630', '1200', dst], capture_output=True)


def build(biz, maps, igm):
    slug = biz['slug']
    d = os.path.join(OUT, slug); img = os.path.join(d, 'img'); os.makedirs(img, exist_ok=True)
    m = maps.get(biz['maps'], {})
    ig = igm.get(slug) if biz.get('ig') else None
    files = [f['file'] for f in (ig or {}).get('files', [])]
    alts = {f['file']: f['alt'] for f in (ig or {}).get('files', [])}

    # Google Maps cover photo (downloaded once)
    maps_img = os.path.join(img, 'maps.jpg')
    if not os.path.exists(maps_img) and m.get('hero'):
        download(maps_photo(m['hero']), maps_img)
    has_maps = os.path.exists(maps_img)

    logo_file = 'logo.jpg' if 'logo.jpg' in files and not biz.get('no_logo') else None
    posts = [f for f in files if f.startswith('ig') and f not in biz.get('skip_imgs', [])]
    texty = lambda f: 'text' in (alts.get(f) or '')
    posts_sorted = [f for f in posts if not texty(f)] + [f for f in posts if texty(f)]

    hero = biz.get('hero') or (posts_sorted[0] if posts_sorted and biz.get('hero_from_ig', True) and not has_maps else None) \
        or ('maps.jpg' if has_maps else (posts_sorted[0] if posts_sorted else None))
    gallery = [] if biz.get('no_gallery') else [f for f in (biz.get('gallery') or posts_sorted) if f != hero and os.path.exists(os.path.join(img, f))][:6]
    if 0 < len(gallery) < 3 and has_maps and hero != 'maps.jpg':
        gallery = (gallery + ['maps.jpg'])[:6]

    pal = PALETTES[pick_palette(biz, os.path.join(img, logo_file) if logo_file else None)]
    P, PD, A, SOFT = pal

    url_base = f'/{slug}/img/'
    logo_tag = (f'<img src="{url_base}{logo_file}" alt="{esc(biz["name"])} logo">' if logo_file else monogram_svg(biz['name'], P, PD))
    logo_src = f'{url_base}{logo_file}' if logo_file else ''
    hero_src = f'{url_base}{hero}' if hero else ''

    og_src = os.path.join(img, hero) if hero else (os.path.join(img, logo_file) if logo_file else None)
    if og_src and os.path.exists(og_src):
        make_og(og_src, os.path.join(img, 'og.jpg'))
    og_image = f'{BASE_URL}/{slug}/img/og.jpg'

    phone = biz.get('phone') or m.get('phone')
    wa = wa_number(biz.get('wa') or phone)
    wa_msg = f'Merhaba {biz["name"]}, web sitenizden ulaşıyorum. Bilgi almak istiyorum.'
    wa_link = f'https://wa.me/{wa}?text=' + urllib.parse.quote(wa_msg)
    address = biz.get('address') or clean(m.get('addr', ''))
    q = f'{biz.get("maps_query") or biz["maps"]}, {address}'
    map_embed = 'https://www.google.com/maps?q=' + urllib.parse.quote(q) + '&output=embed&hl=tr'
    dir_link = 'https://www.google.com/maps/dir/?api=1&destination=' + urllib.parse.quote(q)

    rating = biz.get('rating') or ''
    reviews = biz.get('reviews') or ''

    hours = parse_hours(m.get('hours'), biz.get('hours'))
    if hours:
        rows = ''.join(f'<tr data-day="{d_}"><td>{d_}</td><td>{esc(hours.get(d_, "—"))}</td></tr>' for d_ in DAYS)
    else:
        rows = '<tr><td colspan="2">Güncel çalışma saatleri için bize WhatsApp\'tan yazın.</td></tr>'

    pets = biz.get('pets', ['kedi', 'kopek', 'kus'])
    extras = biz.get('extras', ['aksesuar'])
    cats = []
    for k in pets:
        e, short, title, desc = PET_INFO[k]
        cats.append((e, title, desc, title.lower()))
    for k in extras:
        e, title, desc, ask = EXTRA_INFO[k]
        cats.append((e, title, desc, ask))
    cat_html = ''
    for e, title, desc, ask in cats[:8]:
        link = f'https://wa.me/{wa}?text=' + urllib.parse.quote(f'Merhaba, {ask} hakkında bilgi almak istiyorum.')
        cat_html += f'<div class="cat reveal"><div class="ic">{e}</div><h3>{esc(title)}</h3><p>{esc(desc)}</p><a href="{link}" target="_blank" rel="noopener">Fiyat sor →</a></div>'

    pet_radios = ''.join(f'<label><input type="radio" name="pet" value="{PET_INFO[k][1]}"{" checked" if i == 0 else ""}><span>{PET_INFO[k][0]} {PET_INFO[k][1]}</span></label>' for i, k in enumerate(pets))

    trust = ''.join(f'<div><i>{t[0]}</i><span>{esc(t[1])}<small>{esc(t[2])}</small></span></div>' for t in biz['trust'][:4])
    stickers = ''
    st = biz.get('stickers') or [biz['trust'][0], ['⭐', f'{rating} / 5', f'{reviews} Google yorumu']]
    if st[0][0] == '⭐' and len(biz['trust']) > 1:
        st = [biz['trust'][1], st[1]]
    for cls, s in zip(['s1', 's2'], st):
        stickers += f'<div class="sticker {cls}"><i>{s[0]}</i><span>{esc(s[1])}<small>{esc(s[2])}</small></span></div>'

    strip_words = [PET_INFO[k][1] for k in pets] + [EXTRA_INFO[k][1] for k in extras] + biz.get('strip_extra', [])
    strip = ''.join(f'<span>🐾 {esc(w)}</span>' for w in strip_words) * 2

    order_points = ''.join(f'<li>{esc(x)}</li>' for x in biz.get('order_points', ['Hızlı dönüş', 'Stok ve fiyat bilgisi', 'Mağazadan teslim veya servis']))

    if gallery:
        gal = ''.join(f'<a href="{"https://instagram.com/" + biz["ig"] if biz.get("ig") else url_base + g}" target="_blank" rel="noopener"><img loading="lazy" src="{url_base}{g}" alt="{esc(biz["name"])} fotoğraf"></a>' for g in gallery)
        ig_btn_big = (f'<div class="center"><a class="btn btn-p" href="https://instagram.com/{biz["ig"]}" target="_blank" rel="noopener" title="@{esc(biz["ig"])}">{ICON_IG}Instagram\'da takip et</a></div>' if biz.get('ig') else '')
        gallery_section = (f'<section id="galeri"><div class="wrap"><div class="sec-head reveal"><span class="eyebrow">{"Instagram" if biz.get("ig") else "Galeri"}</span>'
                           f'<h2>{esc(biz.get("gal_title", "Mağazamızdan kareler"))}</h2></div><div class="gal reveal">{gal}</div>{ig_btn_big}</div></section>')
        nav_gal = '<a href="#galeri">Galeri</a>'
        rev_pad = '20px'
    else:
        gallery_section, nav_gal, rev_pad = '', '', '84px'

    hl = ''.join(f'<div class="reveal"><i>{h[0]}</i><h3>{esc(h[1])}</h3><p>{esc(h[2])}</p></div>' for h in biz['highlights'][:3])
    ig_btn = f'<a class="btn btn-o btn-sm" href="https://instagram.com/{biz["ig"]}" target="_blank" rel="noopener">{ICON_IG}Instagram</a>' if biz.get('ig') else ''
    social = f'<a href="{wa_link}" target="_blank" rel="noopener" aria-label="WhatsApp" style="color:#25D366">{ICON_WA}</a><a href="tel:{phone}" aria-label="Telefon">{ICON_PHONE}</a>'
    if biz.get('ig'):
        social += f'<a href="https://instagram.com/{biz["ig"]}" target="_blank" rel="noopener" aria-label="Instagram">{ICON_IG}</a>'
    credit = f' · Tasarım: {esc(CFG["designer"])}' if CFG.get('designer') else ''

    rep = {
        'NAME': esc(biz['name']), 'NAME_GEN': esc(genitive(biz['name'])), 'NAME_JSON': json.dumps(biz['name'], ensure_ascii=False), 'DISTRICT': esc(biz['district']),
        'AREA': esc(biz.get('area') or f'{biz["district"]} · İzmir'),
        'META_DESC': esc(biz['meta']), 'OG_DESC': esc(biz.get('og') or f'{biz["district"]} · ★ {rating} ({reviews} Google yorumu) · WhatsApp\'tan sipariş'),
        'OG_IMAGE': og_image, 'PAGE_URL': f'{BASE_URL}/{slug}',
        'P': P, 'PD': PD, 'A': A, 'SOFT': SOFT,
        'LOGO_TAG': logo_tag, 'LOGO_SRC': logo_src or og_image, 'HERO_SRC': hero_src,
        'WA_LINK': esc(wa_link), 'WA_NUMBER': wa, 'TEL': re.sub(r'\D', '', phone or ''), 'PHONE_FMT': fmt_phone(phone),
        'H1': biz['h1'], 'LEAD': esc(biz['lead']), 'RATING': esc(rating), 'REVIEWS': esc(reviews),
        'STICKERS': stickers, 'STRIP': strip, 'TRUST': trust,
        'CATS_TITLE': esc(biz.get('cats_title', 'Patili dostunuz için her şey')), 'CATS_SUB': esc(biz.get('cats_sub', 'Aradığınızı bulamazsanız yazın; sizin için temin edelim.')),
        'CATS': cat_html, 'ORDER_POINTS': order_points, 'PET_RADIOS': pet_radios, 'SEMT_EX': esc(biz.get('semt_ex', biz['district'])),
        'GALLERY_SECTION': gallery_section, 'NAV_GAL': nav_gal, 'REV_PAD': rev_pad,
        'REV_TITLE': esc(biz.get('rev_title', 'Komşularımızın gözünden')), 'HIGHLIGHTS': hl,
        'HOURS_ROWS': rows, 'HOURS_JSON': json.dumps(hours, ensure_ascii=False), 'ADDRESS': esc(address),
        'DIR_LINK': esc(dir_link), 'MAP_EMBED': esc(map_embed), 'IG_BTN': ig_btn, 'SOCIAL': social, 'CREDIT': credit,
        'FINAL_TITLE': esc(biz.get('final_title', 'Maması bitmeden bir mesaj atın')),
        'FINAL_SUB': esc(biz.get('final_sub', 'Sipariş, stok ve fiyat için WhatsApp hattımız açık.')),
        'ICON_WA': ICON_WA, 'ICON_PHONE': ICON_PHONE, 'ICON_PIN': ICON_PIN,
    }
    page = TPL
    for k, v in rep.items():
        page = page.replace('{{' + k + '}}', str(v))
    left = re.findall(r'\{\{[A-Z_]+\}\}', page)
    if left: print('  ! unreplaced', slug, set(left))
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)
    return {'slug': slug, 'hero': hero, 'gallery': len(gallery), 'logo': bool(logo_file), 'hours': bool(hours), 'palette': P}


def main():
    leads = json.load(open(os.path.join(DATA, 'petshops.json'), encoding='utf-8'))
    maps = json.load(open(os.path.join(DATA, 'maps.json'), encoding='utf-8'))
    igm = json.load(open(os.path.join(DATA, 'ig_meta.json'), encoding='utf-8'))
    only = set(sys.argv[1:])
    for biz in leads:
        if only and biz['slug'] not in only: continue
        print(build(biz, maps, igm))
    # Root: neutral landing (does not list other businesses) + Vercel config
    open(os.path.join(OUT, 'vercel.json'), 'w').write(json.dumps({'cleanUrls': True, 'trailingSlash': False}, indent=2))
    root = f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>İşletmenize özel web sitesi</title><meta name="robots" content="noindex"><style>body{{margin:0;min-height:100vh;display:grid;place-items:center;font-family:system-ui,sans-serif;background:#fffaf5;color:#1d2433;text-align:center;padding:24px}}h1{{font-size:28px;margin:0 0 8px}}p{{color:#5b6475}}</style></head>
<body><div><h1>İşletmenize özel web siteleri</h1><p>{esc(CFG.get("designer") or "")} · İzmir</p></div></body></html>'''
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(root)


if __name__ == '__main__':
    main()
