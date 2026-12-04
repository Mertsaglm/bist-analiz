# 26 Kasım 2026 devir kaydı

## Devir kontrolü — 2026-11-26

26 Kasım 13.25 İstanbul kesitinde üretim arşivleri, kotasyonlar ve defterler doğrulandı.
İnceleme dalının doküman CI'ı iki depoda geçti. Araştırma paketi ve işletim düzeltmeleri 25 Kasım main yayın paketinde. İlk yeni kodlu canlı finansal çevrim ayrı doğrulanır.
Araştırma inceleme dalına gönderildi. [İlk paket `3d035cb`](https://github.com/Mertsaglm/bist-analiz/commit/3d035cb848d78f8e23c28c290e300c32b426ab87).
Üretim kaynağı `main`. Canlı kabul ayrıca ölçülür.

| Konu | Son doğrulanmış durum |
|---|---|
| BIST üretimi | 26 Kasım 13.18 V2 33/33, analiz ve çekirdek SQL 25 Kasım. Tarihli BIST30 ve uygun giriş kotasyonu 30/30. [Üretim çevrimi](https://github.com/Mertsaglm/bist-analiz/actions/runs/45799662675) |
| Altın üretimi | 26 Kasım 13.16 V2 1/1, analiz ve GC=F teorik SQL 25 Kasım. GRAM çekirdeğinde geçerli giriş kotasyonu. [Üretim çevrimi](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45799662442) |
| Ortak T0 | 27 Kasım iki config için ortak seans. 26 Kasım kesitinde aday defterleri 0/0, bütçeler 50.000/5.000 TL, aktif defter zincirleri doğrulandı. Başlangıçta BIST 26 Kasım, altın 25 Kasım kaynak kapanışını ve aynı seansın geçerli çekirdek kotasyonlarını bekler. İlk katkı ve ilk dolum teyidi açık. [Sözleşme](../../docs/PORTFOY-DENEYI-2026-10-01.md) |
| Araştırma | Bağımsız momentum 25 Kasım'da başladı. 30/30 sıra, 50.000 TL katkı, 5 strateji ve 30 pasif dolum. 22 Aralık vadesi korunuyor. [İlk gün görünümü](https://github.com/Mertsaglm/bist-analiz/blob/044e14fd12286ee0d94328d5ba16fbd5a228fe10/data/advisor/latest.json) |
| Tahmin araştırması | Ayrı 5/20/60 seans CPU koşusu tamamlandı, BIST 20 seans LambdaRank IC +0,0984, altında sıfır getiri MAE'de üç ufukta önde. 25 Kasım 01.09 yerel gölge, 29/30 hisse, altı sıralayıcı, vade 22 Aralık. [Kanıt](../../docs/TAHMIN-ARASTIRMASI-2026-11-25.md) |
| 26 Kasım tarihsel sınama | 25 Kasım kapanışına sabitlenen iki SQL ve üretim makbuzu doğrulandı. 20 seans, 2/3/5 yıl ve genişleyen eğitim. BIST 19 eşli dönem, gözlenen bar duyarlılığında 57 dönem. Bütün eşanlı aralıklar sıfırı içeriyor. Altın 59 olgun tahmin, tüm aktif kollar %3 ve %4 makasta pasifin altında. Yerel araştırma. [Rapor ve makbuzlar](../../docs/TARIHSEL-SINAMA-2026-11-26.md) |
| 26 Kasım takip denetimi | Ana altın Ridge ağırlıksız. Aynı 59 tarihte 126 yarı ömür MAE'yi 5,36'dan 6,69'a çıkardı. BIST ham bar yolu yarım seans sonrasında 199/200 gün yeterli özellik verdi, yakın etiketlerin 1.140/1.440'ı piyasa vadesinden kaydı. 14.17/14.31 İstanbul karar makbuzları ortak T0'ı bekliyor. [Kanıt ve deneme kaydı](../../docs/AGIRLIK-VE-TAKVIM-DENETIMI-2026-11-26.md) |
| Ek denetim | Tarihli 42 seans replay'inde saf LambdaRank 51.752,75 TL, momentum 52.135,60 TL, pasif 52.634,27 TL. Yeni sözleşme kapsamı ve 5 seans gölge yayın paketinde. [Denetim](../../docs/TAHMIN-DENETIMI-2026-11-25.md) |
| Yerel paket | Momentum/pasif hisse ve nakit payı, haftalık ortalama ve gün sayısı, stop ve stres ölçümleri. BIST OHLC reddinde dört ham değer. 25 Kasım main yayın paketinde. Her depoda 5 hedefli test, BIST'te 30 fiyat/telafi testi, 39 ortak modül eş. |
| Veri İzleme | Vercel canlı dosyası doğrulandı. Parolalı oturum, altın otomatik gün sonu makbuzu ve yeni haftalık teslim açık. |
| Kapasite | 24 Kasım aktif artifact: BIST 9 / 496 MB, altın 32 / 6,21 GB. Git defterleri 66,6 / 8,0 MB. BIST örnek günlük koşusu 4 dk 36 sn, V2 telafisi 3 dk 28 sn, CI toplamı 3 dk 48 sn. Hesap faturalama erişimi yok; kalan kota bilinmiyor. |

ARCLK ve SELEC, V1 canlı evreni, V2 izleme evreni ve BIST30 dışında.
Aynı Yahoo istemcisinin sonraki okuması iki barı da doğruladı. Üretimde
reddedilen ilk ham değerler olmadığından kök neden doğrulanmadı.

[BIST V2](https://github.com/Mertsaglm/bist-analiz/actions/runs/45464353034) ·
[BIST CI](https://github.com/Mertsaglm/bist-analiz/actions/runs/45464429266) ·
[Altın çevrimi](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45463521929) ·
[Altın telafisi](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45464093885) ·
[Mühürlü momentum](https://github.com/Mertsaglm/bist-analiz/blob/7e19f7e3c369fd9c961f1258fac5efd750e68ca9/reports/champion-challenger-2026-11-24/bist-momentum-forward.json)

Önceki çalışma ve ölçümler [24 Kasım denetiminde](../../docs/DENETIM-2026-11-24.md),
[portföy deneyinde](../../docs/PORTFOY-DENEYI-2026-10-01.md) ve
[işletim rehberinde](../../docs/ISLETIM-2026-11-18.md).

