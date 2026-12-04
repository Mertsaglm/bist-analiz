# Öncelikli teknik iş · BIST piyasa seansı hedefi

26 Kasım 2026. `bist-market-session-target-v1` ayrı çevrimdışı adaydır.
Özellikleri ve sinyal evrenini koruyup yalnız öğrenme hedefinin bitişini
ortak piyasa takvimine bağlar. Pozitif hacimli, düzeltmeli kapanış tam
vade gününde yoksa etiket eksik kalır. Aynı hissenin sonraki barına
kaydırılmaz. 5/20/60 seans aynı kuralla ölçülür.

25 Kasım arşivinde 20 seanslık 192.958 uygun mevcut etiketin 1.160'ı
farklı tarihe düşüyordu. 1.101'inde yeni hedef gününün fiyatı bulunabildi.
Bu satırlarda mutlak hedef getiri değişimi ortalama 2,19 yüzde puan.
Yeni kuralla toplam 313 satırın tam vade fiyatı yok. Sonuç etiket
denetimidir. [Çalıştırılabilir deney](../scripts/bist_market_target_audit.py) ·
[Makbuz](../reports/historical-window-2026-11-26/bist-market-session-target-v1.json)

Sonraki deneyde aynı tarihlerde, aynı özellik/maliyet ve olgun eğitim
kesitiyle iki hedefi karşılaştır. Paydası tam fiyatla eşleşen satırları
ve kapsam dışı kalanları açıkça raporla. Veri kesiti, hedef sürümü ve
mühürlü tarih ayrı saklanır. Üretim kararı için eski mühürlerin aynı
şekilde çözülmesi, yeni hedefle uçtan uca davranış testi ve ileri kanıt
gerekir. [İlk denetim](AGIRLIK-VE-TAKVIM-DENETIMI-2026-11-26.md)

## 4 Aralık 2026 · Piyasa takvimi v2

`bist-market-session-target-v2` etiketleri doğrulanmış 2025–2026 BIST
takvimine sabitler. Yarım seans sayılır. Tam vade barı yoksa veya OHLC ve
hacim kontrolü geçmezse etiket eksik kalır. Model karşılaştırması iki hedefte
de belirlenen eğitim gününden önce olgunlaşmış aynı satırlarla, aynı sekiz
özellikle ve Ridge 20 ile yapılır. Birbirini izleyen 20 seanslık beş pencere
1 Temmuz–20 Kasım arasında yer alır. Değerlendirme gerçek tam vade
getirisiyle ve iki modelde aynı sembollerle yapılır.

3 Aralık üretim SQL kesitinde 33.327 uygun sinyal satırında 74 kesin vade
etiketi yok. Sembol barı yöntemi bunların 73'üne yine de etiket vermiş.
Her iki etiketi mevcut olan satırlarda farklı vade görülmedi. Beş pencerenin
ortalaması iki modelde de Rank IC +0,084857, ilk beşin brüt eş evren farkı
−6,388967 yüzde puan. Bu dar, çevrimdışı ölçüm ekonomik terfi için
yetersiz. Önceki daha geniş ve farklı arşivli 1.160/192.958 ölçümü kendi
kesitiyle geçerlidir.

[Sınama komutu](../scripts/bist_calendar_target_trial.py) ·
[3 Aralık arşivi](https://github.com/Mertsaglm/bist-analiz/blob/ba0794ef888b655b789ca7494b90ebde94be0e66/data/bist.sql).
`python -m scripts.bist_calendar_target_trial --asof 2026-12-03 --dump /path/to/pinned-bist.sql`

### Her yöntemin kendi olgun eğitimi

3 Aralık 2026 sabit SQL arşivinde 1 Temmuz–22 Ekim sinyalli beş ayrık
20 seanslık test penceresi aynı sembol ve tam-vade gerçekleşen getirileri
kullandı. Önceki eşli kontrol korunuyor. İkinci karşılaştırma her yöntemin
olgun ve geçerli kendi etiketlerini eğitimde tutar. Eski yöntem beş
kesitte sırasıyla 56, 61, 63, 66, 70 fazla eğitim satırı kullandı.

| Eğitim hedefi | Ortalama Rank IC | Ortalama ilk beş brüt farkı |
|---|---:|---:|
| Sembol barı | +0,080167 | −6,388967 yp |
| Piyasa takvimi | +0,084857 | −6,388967 yp |

Takvim adayının katsayıları ayrı. İlk beş kümesi bu beş pencerede değişmedi.
Piyasa vadesi sabitleme davranışı doğrulandı. Ekonomik üstünlük için ileri
kanıt gerekiyor. `--fit-candidate` aynı komutta `bist-market-session-ridge-v2`
kimliğini ve içerik hash'ini üreten bağımsız eğitim girişidir.
