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
