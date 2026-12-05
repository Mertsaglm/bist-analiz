# BIST trend ve R:R bağımsız sanal deneyi

Dört kol. Mevcut giriş, yalnız trend SMA50 kapısı kaldırılmış, yalnız R:R
tabanı kaldırılmış ve iki kapı kaldırılmış. RSI ve net beklenti ayrı kapılar
olarak kalır. Stop/hedef, pozitif risk, taze sonraki kotasyon ve bütçe
kontrolleri ortak. Sıralayıcı, mühürlü çevrimdeki 20 seans Ridge ve
kalibre tahmin azalan, eşitlikte sembol artan sırasıdır. Model kimliği her
gözlemde, paylaşılan kod ve ekonomi hash'i deney sözleşmesinde saklanır.
Ek pasif tarihli BIST30 ve nakit kontrolü eş 50.000 TL ilk / aylık 5.000 TL
katkı kullanır. Eş maliyet ve vergi, kurumsal işlem SQL bilgisi, model stopu,
saklama ve taze kotasyon ana yürütme kodundan uygulanır. Aksiyon SQL'i
revizyon içerebilir. Tarihsel replay işlem yapılabilirlik garantisi vermez.

3 Aralık 2026 sabit defterinin 19 Kasım–3 Aralık 11 seansında diğer beş karar
kontrolünü geçmiş, yalnız R:R'da elenmiş **40 farklı sembol-seans** ve
dokuz farklı sembol görüldü. Aynı hız 63 seansta yaklaşık 229 sembol-seansa
denk gelir. Bu bir üst düzey fırsat projeksiyonudur. Aynı sembol, kotasyon
tekrarı ve 20 seanslık ufuk örtüşür. 63 seans en fazla üç tam ayrık 20 seans
penceresi sunar. Bağımsız dolum/etki sayısı bilinmiyor. 63 ara, 126 son
değerlendirme süresidir. Ön kayıt [birincil kuralı ve risk sınırını](https://github.com/Mertsaglm/bist-analiz/pull/9)
tanımlar. Her kol ortak son geçerli değerlemelerde net TWR ve düşüşle kıyaslanır.

`python -m scripts.independent_bist_trial --start YYYY-MM-DD --end YYYY-MM-DD`
geçici defterle replay yapar. Kapsülün içeriğini, kaynak karar kodunu ve ID'yi
doğrular. Eksik kapsül veya farklı kod açık hata verir. İleri etkinleştirme
`--activate --not-before <onay-saati-ISO>` yoluyla ayrı research defterinde
yapılır. Ana portföy, T0 ve mevcut momentum defteri kendi akışında kalır.

## Otomasyon ve ön kayıt kimliği

Sıralayıcı sürümü `ridge20-calibrated-desc-ticker-asc-v1`. Satışlar önce,
alışlar kalibre tahmin azalan ve sembol artan sıradadır. Mühürlü Ridge
model kimliği gözlemle birlikte kaydedilir. Ön kayıt için SHA-256 kod kimlikleri:

- `advisor/engine.py` — `a59236badd3b8f38fa06d887d4a5f2d950b83f42d20b71a13117ddb5a269f5ca`
- `advisor/learning.py` — `75e291e052f2bda3f393f6fe787470a4f5a32fc86d63d98c6ed4eb2963d86f06`
- `advisor/policy.py` — `f973ba437b5378bd416c9e1458faf44b3c0be01f401cb1fbe7d72e4a8b4d74eb`

BIST bağımsız deneyinin GitHub Actions işi, İstanbul saatiyle salı–cumartesi
07.42'de bir önceki takvim günü sonuna kadar mühürlü gözlemleri işler.
`data/research/` altındaki deney dizininde tarihle birlikte onay saati
kaydedilene kadar iş yalnızca onayı kontrol eder. İleri tarihli kayıt
`activation.json` dosyasında `start` ve saat dilimli `approved_at` alanlarını taşır.
Onaydan önceki gözlemler deney dışında kalır. Son maliyet sonrası
karşılaştırma `latest.json` dosyasına, olay zinciri `events.jsonl` dosyasına
yazılır. Ana portföy işiyle ayrı kuyruk kullanılır. Başarısız koşu sonraki
işte aynı gözlemleri tekrar okuyabilir. Sorun GitHub işinde görünür.
