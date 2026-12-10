# Mevcut durum

## Kapanış telafisi — 2026-12-10

- 10 Aralık 04.06 TSİ'deki telafi, 04.00 sınırı yüzünden 9 Aralık makbuzunu hiç okumadı. Koşu SQL'inde 9 Aralık **0/73**, 10 Aralık main kopyasında **73/73**. 9 Aralık 05.11'deki değerleme önceki seansa dönüktü ve analiz eksikti. 9 Aralık'a ait kapanış mührü ve tam Telegram makbuzu bulunmadı. [Telafi koşusu](https://github.com/Mertsaglm/bist-analiz/actions/runs/48445611396/job/148808291788) · [Sonraki SQL kesiti](https://github.com/Mertsaglm/bist-analiz/commit/9861337cb1ee0c1d49a2ac43e66e9a2fa2909d79)
- Yerelde kapanış denetimi rapor saatinden ayrıldı. 07.00 yedeği, tarihi sabitler ve SQL ile varsa aynı seansın mühürlü görünümünü kullanır. Gerçek SQL/defter kopyasında yalnız bir eksik deneme makbuzu oluştu. 48.048 mühürlü olay korundu ve yeni dolum oluşmadı. Uygun kotasyon ve SQL içeren test verisiyle tekrar dahil tek tam makbuz doğrulandı. Yayın ve ilk canlı tam makbuz açık. [İzole regresyon](../tests/test_production_repairs.py) · [04.06/07.00 tetik testi](../tests/test_cloud_recovery.py)
- 7–9 Aralık kabulü BIST **0/3**, altın **0/3**. İki piyasanın 2/3 yayın eşiği açık. Sağlık PR'ları ve sıraya bağlı deney yayınları bekliyor. [BIST sağlık #8](https://github.com/Mertsaglm/bist-analiz/pull/8) · [Altın sağlık #5](https://github.com/Mertsaglm/gold_tracking_system/pull/5)
- 7 ve 8 Aralık'ta daha sonra gelen Telegram API makbuzları kapanış kabulünü karşılamadı. 9 Aralık'ta kapanış makbuzu yoktu. [7 Aralık #367](https://github.com/Mertsaglm/bist-analiz/commit/2740266675e7a408c855c1bd44742a33bfb88275) · [8 Aralık #375](https://github.com/Mertsaglm/bist-analiz/commit/e482055ad85bae5fb04da9d615c031c493b0a980) · [9 Aralık gözlemi](https://github.com/Mertsaglm/bist-analiz/actions/runs/48445383122/job/148807515767)
- Yerel doğrulama, 10 Aralık. BIST 1.607, üretim SQL'i kurulan ana dal tabanlı telafi kopyasında 1.612 Python testi geçti. Altın yerel serisinde 1.094 geçti, 14 atlandı. İki projede 39 ortak modül eş.
- 27 Kasım ortak T0 mevcut. Bu iş deney açılışı veya canlı hesap değişikliği içermedi. [BIST T0 kanıtı](https://github.com/Mertsaglm/bist-analiz/blob/ba0794ef888b655b789ca7494b90ebde94be0e66/data/advisor/latest.json) · [Altın T0 kanıtı](https://github.com/Mertsaglm/gold_tracking_system/blob/f8c510673be0af4ae5d0578186881f2c7246fb0f/data/advisor/latest.json)

## 5 Aralık 2026 · Kontrollü yayın

- BIST #7, #9, #10 ve #6, altın #4 ve #3 üretimde. Bu deponun [kapanış yayını `bd580db`](https://github.com/Mertsaglm/bist-analiz/commit/bd580db8f79aa29a4e333a0a848a8fc8edd78ad9) ve [ana dal CI'ı](https://github.com/Mertsaglm/bist-analiz/actions/runs/47434781703) doğrulandı.
- 4 Aralık üretim kapsülleriyle iki piyasada beşer T0 sözleşmesi ve BIST momentum defteri geçici kopyalarda oynatıldı. Sözleşmeler, önekler ve tekrar koşusunun defter karmaları korundu.
- [Sağlık #8](https://github.com/Mertsaglm/bist-analiz/pull/8) 7–9 Aralık canlı kapanış gözlemlerinden sonra ele alınır. [Bağımsız deney #11](https://github.com/Mertsaglm/bist-analiz/pull/11) 5 Aralık’ta açılış onayını aldı. Onay dosyası bu PR’da. Yayın sırası canlı kabul → sağlık → deney. İlk uygun deney tarihi 10 Aralık.
- Dış çağrı için yakın zamanda kullanılan sınırlı bir GitHub anahtarı bulundu. 16 Aralık'ta sona eriyor. Çağıran servis ve anahtarın depo yetkileri doğrulanmadı. 1–4 Aralık Actions depolaması 616,5 GB-saat, brüt 0,21 USD ve net 0 USD. [İşletim ve kabul kaydı](../docs/ISLETIM-2026-11-18.md).

## Revizyon paketi — 2026-12-04

- 3 Aralık kesitinde aynı gün görünümüyle tam teslim **2/11**. Son 20 seans 2/20, eski tarih kuralı 3/20. [Sağlık PR #8](https://github.com/Mertsaglm/bist-analiz/pull/8).
- [Kapanış #6](https://github.com/Mertsaglm/bist-analiz/pull/6) arşivde duran geçersiz gün barlarını da yeniden çekiyor. USDTRY rol ayrımı planlandı. Aralık vadesi son denemede eksik sonucu mühürleyecek [#9](https://github.com/Mertsaglm/bist-analiz/pull/9). Takvim adayında ayrı eğitim/ortak test [#10](https://github.com/Mertsaglm/bist-analiz/pull/10). Filtre kolları ayrı ve varsayılanı kapalı.
- Yerel birleşik doğrulama, üretim tabanı `60bfb7c`. BIST 1.617 Python, 15 panel testi, build ve 204 bağlantı geçti. [Ayrı deney PR'ı](https://github.com/Mertsaglm/bist-analiz/pull/11).
- Yayın ve ilk üç seansın canlı kabulü açık. [Kabul, kapasite ve tetikleme planı](../docs/ISLETIM-2026-11-18.md).

## Son doğrulanmış üretim kesiti — 2026-12-03

- 21.33 İstanbul görünümü 33/33 güncel referans fiyat ve 3 Aralık analiz tarihi taşıyor. Kapanış çalışma kapsamı SQL'de 72/73 hisse. DSTKF OHLC tutarsızlığı nedeniyle reddedildi. SASA'nın 2 Aralık hacmi ayrı bir veri sorunu. Kapanış makbuzu eksik. [3 Aralık kapanış koşusu](https://github.com/Mertsaglm/bist-analiz/actions/runs/47173775333)
- 6 Kasım–3 Aralık takvimli 20 seansta tam SQL, bağlı mühürlü defter ve tam kapanış makbuzu birlikte **3/20**. Tam günler 19, 20 ve 24 Kasım. Son beş seansta 0/5. Aynı kesitte 3 Aralık gündüz 32 çevrimin 32'si veri engelli, 29'u tam referans fiyatlı.
- Ortak T0 27 Kasım. Beş aktif defter her biri 50.000 TL ilk ve 5.000 TL Aralık katkısını kaydetti. İlk dolumlar çekirdek nakit/Ridge/uzman kollarında 27 Kasım 11.19, pasif kolda 30 Kasım 11.16 İstanbul. Kontrol kolunda dolum 0. 3 Aralık'ta pasif +%1,74, çekirdek Ridge +%1,33, uzman +%1,50 katkı hariç getiri. Beş seans üstünlük kararı için yetersiz.
- [Bağımsız momentum](../docs/TAHMIN-ARASTIRMASI-2026-11-25.md) ortak T0 dışında izleniyor. 1 Aralık araştırma ölçümünde 29/29 hisse, tek vade kesiti. 15 ve 22 Aralık mühürleri vade bekliyor.
- [Kapanış PR #6](https://github.com/Mertsaglm/bist-analiz/pull/6) 95 hedefli yerel testle incelemede. Bu paket için yayın ve ilk canlı tam kapanış açık.

26 Kasım tarihli karşılaştırmalar ve yayın kanıtları [devir arşivinde](archive/STATE-2026-11-26-devir.md).

## Açık bulgular ve kanıt sınırı

- BIST girişinde dört ekonomik kapısı ölçülen 14.861 kararın sıfırı
  birlikte geçti. R:R çıkarılırsa 2.130 aday kalıyor. Vade ve kotasyonu
  eşleşen 14 R:R reddinin 11’i masraf sonrası nakdin altında.
- 20 Kasım: BIST 8/9 işlem çevrimi, kapanış Telegram 286 dışa aktarımla
  eşleşti. 21.54 AGHOL veri uyarısı gerçek. Altında 33/33 fiyatlı çevrim var,
  sonuncusu 18.26. Geciken işler hafta sonu sebebiyle atlandı, kapanış yok.
- 23 Kasım: BIST 8/10 çalışan işlem çevrimi, makbuz 298 eksik kapanış.
  24 Kasım kesitinde arşiv toparlandı. Kaynak arızasının nedeni DOĞRULANMADI.
- Canlı parolalı panel, yeni haftalık teslim ve altın V2 kapanış makbuzu açık.
- BIST’te 6 şablon testi, çalışma kopyasında önceden kaldırılmış
  `Proje Yardımcısı/yeni-proje.sh` dosyasını bekliyor. 25 Kasım
  araştırma paketinde 42 hedefli ve 1.545 toplam test geçti.
- CCOLA/HEKTS kırılmaları 40 eğitim etiketini etkiliyor. Offline duyarlılık
  MAE ve Rank IC'yi kayda değer değiştirmedi. Kaynak tarihleri doğrulanacak.
- Altın 2026-11-17 sabah kaynak kimliği hatası, ardından toparlanma doğrulandı;
  başarısız yanıtın gövdesi yok, kök neden DOĞRULANMADI. Kontrol gevşetilmedi.
- Altın dış tetikleyicide 14:45–15:58 UTC boşluğu; nöbetçi doğru alarm üretti.
  Dış scheduler arızasının nedeni DOĞRULANMADI; cron zaman garantisi yok.
- 24 Kasım 20.20: Geçici arşivde gerçek kaynakla 73/73 hisse ve beş
  kur/endeks serisi 24 Kasım'a ulaştı. [Yerel telafi](../reports/champion-challenger-2026-11-24/bist-closing-recovery.json)
- Arşivde 61 eski USDTRY OHLC ihlali; bağımsız kaynak olmadan onarılmadı.
- BIST data/advisor uzak Git ağacı 3.349.042.744 byte; geçmiş silinmedi.
- İki canlı model approved=false, tamamlanmış strateji roundtrip 0.
  Offline sıralama başarısı net portföy üstünlüğü değildir; otomatik T0 yok.

[Revizyon devri ve açık görevler](../docs/ISLETIM-2026-11-18.md#5-aralık-2026--revizyon-devri).

## Sıradaki 3 İş

1. Kapanış telafisi için yayın onayını ve iki piyasanın canlı kabulünü takip et. DoD: Piyasa başına üç seanstan en az ikisinde aynı gün SQL, mühür ve tam Telegram API makbuzu. Telafi dolumu ve mükerrer tam makbuz sıfır.
2. Sağlık PR'larını kapanış kabulünden sonra ele al. DoD: İlk üç otomatik işin kuyruk gecikmesi kayıtlı. Dış tetikleyici ve 16 Aralık anahtar devamlılığı doğrulandı.
3. Sıradaki bağımsız deneyleri yayın koşulları sağlandığında izle. DoD: Her deney için ilk iki koşunun kayıtları, ayrı defterler ve vade çıktısı eşleşiyor.

## TAKVİM

| Tarih | İş | Kim | Durum |
|---|---|:--:|---|
| 2026-11-20 | İlk günlük Telegram canlı kabulü | 🤖 | BIST geçti, altın eksik |
| 2026-11-25 | GC=F roll, bağımsız prim/FRED kapsamı | 🤖 | Bekliyor |
| 2026-12-07–09 | Kapanış yayınının üç seanslık kabulü | 🤖 | Bekliyor |
| 2026-12-01 | [5 seans gölge vade ölçümü, 29/29](../docs/BIST-VADE-OLCUMU-2026-12-04.md#1-aralık-ölçümü) | 🤖 | Tamamlandı |
| 2026-12-15 | 32 mühürlü BIST tahmininin vadesi | 🤖 | Bekliyor |
| 2026-12-22 | Bağımsız 30 momentum sırası ve 29 isimlik ML gölge vadesi | 🤖 | Bekliyor |

## SENDE KALANLAR

- 24 Kasım: Mert önceki paket için commit, push ve üretim yayınına onay verdi.
  25 Kasım tahmin araştırması inceleme dalında izlenir. Ortak T0 ve altın V2 kapanış kabulü açık.
- 👤 Mert yayın onayını 2026-11-18 tarihinde verdi.
- 2026-11-19: Mert yayın onayı verdi. Üretim `2764d23` ile güncellendi.
  19 Kasım yeni işletim dönemi başlangıç kesiti. Eski defterler korunuyor.

## Backlog

- D-01 BIMAS tarihsel düzeltme, erken Ekim telafi kayıpları ve kaynak
  revizyonları önceki kayıtta açık; yeni denetim bunları kapatmıyor.
- Geçmiş üyelik, banka kotasyonu/emir sırası, kişisel tarife/MKK, temettü
  ödeme günü ve revizyon geçmişli TÜFE sınırları devam ediyor.
- 2027 tahmini takvim resmi kaynakla doğrulanmalı.
- Ayrıntılı önceki kayıt: `ai/archive/STATE-2026-11-17-before-audit.md`.
- Denetim: `docs/DENETIM-2026-11-17.md`; kanıtlar `reports/denetim-2026-11-17/`.
- V1 ön kayıt: `docs/on-kayit-seviye-02.md`; tetikleyici olmadan çalıştırılmaz.
- İşletim ve kabul rehberi `docs/ISLETIM-2026-11-18.md`.
