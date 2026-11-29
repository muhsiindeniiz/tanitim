# İzmir petshop & restoran tanıtım siteleri

## Ne var?

| Dosya / klasör | İçerik |
|---|---|
| `tanitim-site/` | **Vercel'e yüklenecek klasör.** 29 petshop, her biri kendi klasöründe (`tanitim-site/karinca-pet/index.html` → `tanitim-site.vercel.app/karinca-pet`) |
| `WHATSAPP_MESAJLARI.md` | Her işletmeye özel hazır mesaj + 2–3 gün sonrası takip mesajı + itirazlara cevaplar. 20 restoran için de mesaj (site linki boş) |
| `musteri_adaylari.csv` | 49 adayın listesi (Excel/Numbers'da açılır). `whatsapp_linki` sütununa tıklayınca mesaj WhatsApp'ta hazır açılır |
| `data/petshops.json` | Sitelerdeki tüm yazılar (başlık, slogan, öne çıkanlar…). Değiştirip yeniden üretebilirsiniz |
| `data/restoran_leads.json` | 20 restoran adayı (telefon, puan, Instagram, saatler, notlar) |
| `data/config.json` | Site adresi, fiyat, imzanız |
| `generator/` | Siteleri ve mesajları üreten kod |

## Yayınlama (Vercel)

```bash
cd /Users/dancho/Desktop/petshop/tanitim-site
vercel --prod
```

İlk seferde proje adı sorulursa `tanitim-site` yazın. Vercel başka bir adres verirse (ör. `tanitim-site-abc.vercel.app`):

1. `data/config.json` içinde `base_url` değerini yeni adresle değiştirin
2. Siteleri ve mesajları yeniden üretip tekrar yayınlayın:

```bash
cd /Users/dancho/Desktop/petshop && python3 generator/build.py && python3 generator/messages.py
```

Bu adım önemli: WhatsApp'taki link önizlemesi (işletmenin fotoğrafı + adı) bu adrese göre çalışıyor.

## Göndermeden önce

- `data/config.json` → `"designer"` alanına adınızı/markanızı yazın ve iki komutu yeniden çalıştırın. Mesajların sonundaki `[Adınız]` ve site altbilgisindeki "Tasarım:" satırı buradan dolar.
- Mesajda "kendi alan adınızla yayına almak" diyor. Paketinize alan adı + 1 yıl barındırma dahil değilse metni değiştirin (`generator/messages.py`).
- İtiraz cevaplarındaki "Yıllık ücret var mı?" kısmını kendi paketinize göre doldurun.
- WhatsApp'ta yeni numaradan günde 15–20'den fazla soğuk mesaj atmayın, hesap kısıtlanabilir. Mesajları tek tek, okuyarak gönderin.

## Siteler hakkında

- Her sitenin üstünde "Tasarım önizlemesi · Bu site X için özel olarak hazırlanmıştır" şeridi var, sitelerde arama motoru engeli (`noindex`) açık. Satış olunca şeridi silip `noindex` satırını kaldırın.
- Sitedeki "Alo Mama" formu müşterinin yazdığı siparişi doğrudan işletmenin WhatsApp'ına hazır mesaj olarak gönderiyor. Demoda en etkileyici kısım bu.
- "Şu an açık / kapalı" rozeti Google Haritalar saatlerinden canlı hesaplanıyor.
- Yorum bölümündeki öne çıkanlar Google yorumlarından özetlendi (birebir alıntı ya da yorumcu adı yok).
- Fotoğraflar: Instagram'ı bulunan 20 işletmede logo + elle seçilmiş gönderiler, diğerlerinde Google Haritalar kapak fotoğrafı ve harfli logo.

## Elenenler

- **Haylaz Pati (Karşıyaka):** Instagram'da "sağlık sorunları nedeniyle devren kiralık" ilanı var.
- **Mösyö Petshop (Konak):** yakın tarihli yorumda hayvana şiddet iddiası var.
- **Garfield Petshop (Buca):** 4,2 puan, son yorumların çoğu olumsuz.
- Çalışan web sitesi olanlar (Fındık, D&D, Flamingo, Kanki, Boomerang, Engoo…) ve zincirler (ZOO, Smartpet+) listeye alınmadı.
