# Aralık BIST ileri tahmin ölçümü

Ön kayıt 4 Aralık 2026. Birincil ölçüt Spearman Rank IC, ikincil ölçüt ilk
beşin eşit ağırlıklı toplam brüt getirisinin dondurulan evrenin eşit ağırlıklı
ortalamasına farkı. Eşit puanda sembol sırası kullanılır. Bir tarihteki
otuz hisse yaklaşık otuz bağımsız deney sayılmaz.

| Tahmin mühürü | Sinyal | Vade | Beklenen N |
|---|---|---|---:|
| 17 Kasım Ridge ve LightGBM | 17 Kasım | 15 Aralık | 32 |
| Momentum 120–20 | 24 Kasım | 22 Aralık | 30 |
| ML gölge modelleri | 24 Kasım | 22 Aralık | 29 |

Sinyal ve vade kapanışı aynı SQL arşivinden, tam tarihte, pozitif hacimli ve
OHLC tutarlı barla alınır. Fiyat yalnız sembol bazında eşleşir. Eksik sembol
varsa sayı ve semboller Actions logunda görünür, tam sonuç üretilmez. Beklenen
N ile eşleşen N ve bağımsız vade kesiti ayrı yazılır. Fiyatın gelmesi için
31 Aralık 20.25 İstanbul'a kadar yeniden denenir. İlk otomatik koşular
15 ve 22 Aralık 20.25, iki seri için son normal deneme 31 Aralık 20.25.
Bu son slot düşerse 1–7 Ocak 20.25 slotları aynı bekleyen ölçümleri tamamlar.
Son denemede açık kalan sonuç eksik semboller veya hata sınıfıyla SHA-256
özetli sonuç dosyası olarak saklanır. Workflow makbuzu yükledikten sonra
başarısız durum gösterir. Daha sonra revizyon, ayrı tarihli araştırma kaydı
olarak yapılabilir.


İkincil ekonomik karşılaştırmada her sepet 50.000 TL, ilk beş ve tüm donmuş
evren eş ağırlıklı, nakit kontrolü %0. Sinyal tarihinden sonraki ilk piyasa
seansının açılış fiyatında alış vekili ve vade kapanışında satış vekili
kullanılır. Tam lot, artan nakit, %0,2 komisyon (1 TL taban, mevcut küçük
emir kuralı), komisyon üzerinden %5 BSMV, %0,003 borsa payı ve iki yönde 5
baz puan kayma uygulanır. Tercih sırası brüt puandan gelir. Getiri hesabı
düzeltmeli seriyle, satış bedeli giriş lotu birimlerine çevrilerek yapılır.
Bu kapanış/açılış vekili gerçekleşmiş emir, emir defteri veya banka
ekstresi değildir. Dönem içi saklama tahakkuku ve kişisel tarife bu kısa
pencerede ölçülmez. Tek vade taraması bir strateji terfi testi sayılmaz.

İş, tahmin mühürlerini ölçmeden önce kontrol eder. Başarılı sonuç, tahmin
mührü ve ölçülen fiyat satırlarının özet hash'iyle ve kendi içerik hash'iyle
araştırma çıktısı olarak saklanır. Mevcut sonuç dosyası ikinci çalıştırmada
doğrulanır ve korunur. Girdi/çıktı yolu araştırma dizinindedir.

## 1 Aralık ölçümü

24 Kasım kesitinden 1 Aralık vadeli 5 seans gölge, 29/29 sembol eşleşti.
Başlangıçta SASA mühür kapsamı dışındaydı. N bir bağımsız vade kesiti. Eğitim
756 tarih. Bu geriye dönük kayıt ilk mühürlü 5 seans yöntemini kullanır.
Aşağıdaki fark düzeltilmiş brüt getiri farkıdır. Bu ölçüm için ayrı canlı
maliyet veya emir ölçülmedi.

| Model | Rank IC | İlk beş farkı, yüzde puan |
|---|---:|---:|
| Momentum 120–20 | −0,278325 | −0,637125 |
| Ridge | −0,310345 | −0,071061 |
| Elastic Net | −0,046305 | +2,401661 |
| LightGBM regresyon | +0,470748 | +3,387578 |
| LambdaRank | +0,273892 | +1,185038 |

Yöntem `scripts/forecast_rank_shadow.py` içindeki `measure`.
Mühür `94baa0d816bc746646ea3997af6753a104c7fa36d883b4f393cc10e4a2313067`.
3 Aralık SQL kesiti `d1b3e4d644c0d31001268e0ef01107605ab196aa8cf6f0b8e686fc4de6a04f47`.
[Ölçümde okunan SQL](https://github.com/Mertsaglm/bist-analiz/blob/ba0794ef888b655b789ca7494b90ebde94be0e66/data/bist.sql)
