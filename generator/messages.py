#!/usr/bin/env python3
"""Builds personalised WhatsApp outreach messages.

Outputs (in data/ and project root):
  WHATSAPP_MESAJLARI.md   one ready-to-send message per business + follow-ups + objection replies
  musteri_adaylari.csv    lead sheet (opens in Excel/Numbers) with a one-click wa.me link per lead
"""
import json, os, csv, re, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'data', 'config.json')))
BASE = CFG['base_url'].rstrip('/')
PRICE = CFG.get('price', '17.000 TL')
SIGN = CFG.get('designer') or '[Adınız]'

TR = str.maketrans('çğıöşüÇĞİÖŞÜ', 'cgiosuCGIOSU')


def domain_for(name):
    d = re.sub(r'[^a-z0-9]', '', name.translate(TR).lower().replace('&', ''))
    return d + '.com'


def genitive(name):
    w = name.strip().split()[-1].lower()
    digit = {'0': 'ın', '1': 'in', '2': 'nin', '3': 'ün', '4': 'ün', '5': 'in', '6': 'nın', '7': 'nin', '8': 'in', '9': 'un'}
    if w[-1] in digit: return f"{name}'{digit[w[-1]]}"
    v = [c for c in w if c in 'aeıioöuü']
    last = v[-1] if v else 'e'
    suf = {'a': 'ın', 'ı': 'ın', 'e': 'in', 'i': 'in', 'o': 'un', 'u': 'un', 'ö': 'ün', 'ü': 'ün'}[last]
    if w[-1] in 'aeıioöuü': suf = 'n' + suf
    return f"{name}'{suf}"


def dative(name):
    """…'e / …'a / …'ye / …'ya"""
    w = name.strip().split()[-1].lower()
    digit = {'0': 'a', '1': 'e', '2': 'ye', '3': 'e', '4': 'e', '5': 'e', '6': 'ya', '7': 'ye', '8': 'e', '9': 'a'}
    if w[-1] in digit: return f"{name}'{digit[w[-1]]}"
    v = [c for c in w if c in 'aeıioöuü']
    back = (v[-1] if v else 'e') in 'aıou'
    suf = 'a' if back else 'e'
    if w[-1] in 'aeıioöuü': suf = 'y' + suf
    return f"{name}'{suf}"


PROBLEM = {
    'none': "Ama bir eksik var: Google'da \"{district} petshop\" diye arayan müşteri sizi buluyor ama tıklayacağı bir web siteniz yok. Telefonda sitesi olan rakibe geçmek tek dokunuş.",
    'ig_only': "Ama bir eksik var: Google'da web sitesi yerine sadece Instagram'ınız görünüyor. Instagram'ı olmayan ya da hızlıca saat, adres, ürün bakmak isteyen müşteri orada kayboluyor.",
    'broken': "Ama bir şey dikkatimi çekti: {site_note}. Sizi araştıran müşteri bu hatayı görünce \"kapanmış mı?\" diye düşünüp başka yere gidebiliyor.",
    'construction': "Ama bir şey dikkatimi çekti: {site_note}. Müşteri tarafında bu \"henüz hazır değiliz\" mesajı veriyor ve güveni zedeliyor.",
    'marketplace': "Ama bir şey dikkatimi çekti: {site_note}. Yani sizi arayan müşteri doğrudan size değil, komisyon ödediğiniz platforma yönleniyor.",
}


def petshop_message(b):
    url = f"{BASE}/{b['slug']}"
    hello = f"Merhaba {b['owner']} 👋" if b.get('owner') else "Merhaba 👋"
    problem = PROBLEM[b['site_status']].format(district=b['district'], site_note=b['site_note'])
    gal = "Instagram fotoğraflarınız ve logonuzla hazırlanmış galeri" if b.get('ig') else "Mağazanızın fotoğraflarıyla galeri (dilediğiniz fotoğrafları ekleriz)"
    return f"""{hello}
Ben İzmir'de yerel işletmelere web sitesi hazırlıyorum. {"Google ve Instagram'daki " + b['name'] + " sayfalarınızı" if b.get('ig') else "Google'daki " + b['name'] + " sayfanızı"} inceledim: {b['hook']}. Bu gerçekten değerli bir itibar 👏

{problem}

Bu yüzden *{b['name']} için özel* bir site tasarladım. Şu an yayında, telefonunuzdan hemen açıp bakabilirsiniz 👇
{url}

✅ Tek dokunuşla WhatsApp'tan sipariş: müşteri ürünü yazıyor, mesaj size hazır düşüyor
✅ Google puanınız ({b['rating']} ★, {b['reviews']} yorum), çalışma saatleri, harita ve yol tarifi
✅ {gal}
✅ Telefonda hızlı açılan, şık bir tasarım

Kendi alan adınızla (örn. {domain_for(b['name'])}) yayına almanın bedeli *tek seferlik {PRICE}*.

Bunu masraf değil yatırım olarak düşünün: ayda 2.000 TL mama alan *tek bir* düzenli müşteri, yılda 24.000 TL ciro demek. Site, getireceği ilk düzenli müşteriyle kendini çıkarır; sonrası yıllarca 7/24 sizin için çalışan bir vitrin.

İnceleyin, beğenmezseniz hiçbir yükümlülüğünüz yok. Beğenirseniz renk, yazı, fotoğraf ne isterseniz birlikte düzenleyip hemen yayına alalım 🐾

İlgilenmiyorsanız "hayır" yazmanız yeterli, bir daha rahatsız etmem.
{SIGN}"""


def followup(b, url):
    return f"""Merhaba, {b['name']} için hazırladığım siteye bakma fırsatınız oldu mu? 👇
{url}
Değiştirmek istediğiniz bir şey varsa (renk, fotoğraf, yazı) ücretsiz düzenleyip tekrar gönderebilirim. Kısa bir sesli mesaj da atabilirsiniz 🙂"""


R_PROBLEM = {
    'yok': "Ama bir eksik var: Google'da sizi bulan müşteri menüye, fiyatlara ve fotoğraflara ulaşabileceği bir web sitesi bulamıyor. Aç gelen müşteri, menüsünü 10 saniyede gördüğü rakibe gidiyor.",
    'sadece instagram': "Ama bir eksik var: Google'da web sitesi yerine sadece Instagram'ınız görünüyor. Instagram'da menü aramak zahmetli; müşteri fiyatı ve menüyü hızlıca göremeyince vazgeçebiliyor.",
    'sadece facebook': "Ama bir eksik var: Google'da web sitesi olarak eski bir Facebook sayfanız görünüyor. Müşteri güncel menü ve saatlere ulaşamıyor.",
}


def restaurant_message(r):
    nm = re.sub(r'\s*\(.*?\)', '', r['name']).strip()
    hello = "Merhaba 👋"
    status = r['website_status'] if r['website_status'] in R_PROBLEM else 'yok'
    return f"""{hello}
Ben İzmir'de yerel işletmelere web sitesi hazırlıyorum. Google'daki {nm} sayfanızı inceledim: {str(r['rating']).replace('.', ',')} puan ve {r['reviews']} yorum, müşterileriniz sizi gerçekten seviyor 👏

{R_PROBLEM[status]}

Bu yüzden *{nm} için özel* bir site tasarladım. Şu an yayında, telefonunuzdan hemen açıp bakabilirsiniz 👇
[SİTE LİNKİ]

✅ Fotoğraflı dijital menü (QR kodla masalara da koyabilirsiniz)
✅ Tek dokunuşla WhatsApp'tan rezervasyon ve paket sipariş
✅ Google puanınız, çalışma saatleri, harita ve yol tarifi
✅ Telefonda hızlı açılan, iştah açan bir tasarım

Kendi alan adınızla (örn. {domain_for(nm)}) yayına almanın bedeli *tek seferlik {PRICE}*.

Bunu masraf değil yatırım olarak düşünün: ayda sadece 4 yeni masa (ortalama 1.500 TL hesap) yılda 72.000 TL ciro demek. Site, ilk ayların ek müşterisiyle kendini çıkarır; sonrası komisyonsuz, 7/24 çalışan bir vitrin.

İnceleyin, beğenmezseniz hiçbir yükümlülüğünüz yok. Beğenirseniz birlikte düzenleyip hemen yayına alalım 🍽️

İlgilenmiyorsanız "hayır" yazmanız yeterli, bir daha rahatsız etmem.
{SIGN}"""


def wa_link(phone, text):
    p = re.sub(r'\D', '', phone)
    p = '90' + p[1:] if p.startswith('0') else p
    return f"https://wa.me/{p}?text=" + urllib.parse.quote(text)


STATUS_TR = {'none': 'Site yok', 'ig_only': 'Sadece Instagram', 'broken': 'Site bozuk / açılmıyor',
             'construction': 'Site yapım aşamasında', 'marketplace': 'Sadece pazaryeri/sipariş linki'}

OBJECTIONS = """## İtirazlara hazır cevaplar

**"Pahalı."**
Haklısınız, küçük bir rakam değil. Ama aylık reklam gibi her ay ödemiyorsunuz; bir kez yapılıyor ve yıllarca çalışıyor. Ayda bir düzenli müşteri bile bunu birkaç ayda çıkarır. İsterseniz ödemeyi ikiye bölebiliriz: yarısı başlarken, yarısı site yayına girince.

**"Instagram'ım var, yetiyor."**
Instagram harika, kalsın; site onun yerine geçmiyor, onu büyütüyor. Google'da arama yapan müşterinin çoğu Instagram'a girmiyor; saati, adresi, ürünü tek sayfada görmek istiyor. Sitedeki galeri zaten Instagram'ınıza bağlı, takipçiniz de artar.

**"Bir düşüneyim."**
Tabii, acelesi yok. Site bu linkte açık duruyor, istediğiniz zaman bakabilirsiniz. Merak ettiğiniz bir şey olursa yazmanız yeterli.

**"Daha önce yaptırdık, işe yaramadı."**
Çoğu site kurulup unutuluyor: Google Haritalar'a bağlanmıyor, telefonda kötü görünüyor, sipariş butonu yok. Bu site doğrudan WhatsApp siparişi için tasarlandı ve Google profilinize bağlanacak. Farkı zaten linkte görebilirsiniz.

**"Yıllık ücret var mı?"**
[Burayı kendi paketinize göre doldurun: örn. "İlk yıl alan adı ve barındırma dahil, sonraki yıllar sadece alan adı yenileme bedeli."]
"""


def main():
    pets = json.load(open(os.path.join(ROOT, 'data', 'petshops.json'), encoding='utf-8'))
    rests = json.load(open(os.path.join(ROOT, 'data', 'restoran_leads.json'), encoding='utf-8'))
    maps = json.load(open(os.path.join(ROOT, 'data', 'maps.json'), encoding='utf-8'))
    for b in pets:
        b.setdefault('phone', maps.get(b['maps'], {}).get('phone', ''))
    md = [f"# WhatsApp mesajları\n\nFiyat: {PRICE} · Site adresleri: {BASE}/<isim>\n\n"
          "Gönderim: CSV'deki `whatsapp_linki` sütununa tıklayınca mesaj hazır açılır; okuyup kendiniz gönderin. "
          "Yeni numaradan günde 15–20'den fazla soğuk mesaj atmayın (WhatsApp hesabı kısıtlanabilir).\n\n"]
    rows = []
    md.append("# PETSHOP'LAR\n")
    for b in pets:
        url = f"{BASE}/{b['slug']}"
        msg = petshop_message(b)
        note = f"\n> ⚠️ {b['phone_note']}\n" if b.get('phone_note') else ''
        md.append(f"\n---\n\n## {b['name']} · {b['district']}\n"
                  f"- Telefon: {b.get('phone') or ''} · Durum: **{STATUS_TR[b['site_status']]}** · Instagram: {('@' + b['ig']) if b.get('ig') else 'bulunamadı'}\n"
                  f"- Tespit: {b['site_note']}\n- Demo site: {url}\n{note}\n```\n{msg}\n```\n\n**Takip mesajı (2–3 gün sonra):**\n```\n{followup(b, url)}\n```\n")
        rows.append({'tur': 'Petshop', 'isletme': b['name'], 'ilce': b['district'], 'telefon': b.get('phone', ''),
                     'puan': b['rating'], 'yorum': b['reviews'], 'instagram': b.get('ig') or '', 'site_durumu': STATUS_TR[b['site_status']],
                     'tespit': b['site_note'], 'demo_site': url, 'whatsapp_linki': wa_link(b.get('phone', ''), msg),
                     'not': b.get('phone_note', ''), 'gonderildi': '', 'cevap': ''})
    md.append("\n\n# RESTORANLAR\n\nBu işletmelerin demo siteleri henüz hazır değil; mesajdaki [SİTE LİNKİ] yerine site linkini koyun.\n")
    for r in rests:
        msg = restaurant_message(r)
        md.append(f"\n---\n\n## {r['name']} · {r['district']}\n- Telefon: {r['phone']} · Durum: **{r['website_status']}** · Instagram: {('@' + r['instagram']) if r.get('instagram') else 'bulunamadı'}\n"
                  f"- Not: {r.get('notes', '')}\n\n```\n{msg}\n```\n")
        rows.append({'tur': 'Restoran', 'isletme': r['name'], 'ilce': r['district'], 'telefon': r['phone'],
                     'puan': str(r['rating']).replace('.', ','), 'yorum': r['reviews'], 'instagram': r.get('instagram') or '',
                     'site_durumu': r['website_status'], 'tespit': r.get('notes', ''), 'demo_site': '(henüz yok)',
                     'whatsapp_linki': '', 'not': 'Site hazır olunca link eklenecek', 'gonderildi': '', 'cevap': ''})
    md.append('\n---\n\n' + OBJECTIONS)
    open(os.path.join(ROOT, 'WHATSAPP_MESAJLARI.md'), 'w', encoding='utf-8').write(''.join(md))
    with open(os.path.join(ROOT, 'musteri_adaylari.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=';')
        w.writeheader(); w.writerows(rows)
    print(len(pets), 'petshop +', len(rests), 'restoran')


if __name__ == '__main__':
    main()
