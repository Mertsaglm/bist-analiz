# BIST R:R kapısının tek değişkenli ileri deneyi

Ön kayıt 4 Aralık 2026. Çalışmıyor. Kimlik `bist-rr-ablation-v1`.
Ayrı sanal defterler ancak bu ön kayıt incelenip açılış kararı verildikten
sonra kurulabilir. Başlangıç, bu karar sonrası iki kolun aynı eksiksiz fiyat
ve sinyal kesitini ilk kez gördüğü uygun BIST seansı.

## Hipotez ve karşılaştırma

Ana stratejinin mevcut modelini, giriş sırasını ve risk rejimini kopyala.
Kontrol kolu 1,50 net ödül/risk tabanını öneri ve dolumda uygular. Deney
kolu aynı eşik şartını her iki yerde uygulatmaz. Hedef ve stop, net beklenen
getiri, trend, işlem riski, lot ve limitler, likidite, fiyat tazeliği,
portföy riski, çeşitlendirme, çıkış ve bekleyen emrin ömrü aynıdır. Geçersiz
stop veya hedef her iki kolda da girişe kapalıdır. Sinyal/işlem zamanı
arasında aynı sırayı, bir sonraki geçerli ayrı kotasyonu ve aynı sıralamayı
kullan. Varlık evreni aktif ana politika kapsamıyla eş olmalı.

Her kola 50.000 TL ve her ay İstanbul takviminde ilk ortak uygun seansta
5.000 TL. Aynı tarihli BIST30 üyeliğiyle pasif kıyas ve aynı katkılı saf
nakit bağımsız kontrollerdir. Gerçek lot yuvarlaması, komisyon, BSMV, borsa
payı, kayma, saklama, temettü ve kurumsal aksiyonlar aynı kuralla uygulanır.
Taranan, sadece R:R'den dönen, başka kapılardan da dönen, dolan ve
gerçekleşmeyen adayların sayısı ayrı tutulur. Aynı seansta iki tarafa da
uygun veri yoksa eksik seans rapora girer ve minimum gözleme sayılmaz.

## Karar kuralı

Birincil ölçüt katkı hariç, tüm maliyetler sonrası tasfiye değeri üzerinden
hesaplanan zaman ağırlıklı getirinin kapılı kola yüzde puan farkı. Pasif,
nakit, düşüş, maliyet, devir hızı, ortak geçerli seans ve dolum sayısı
birlikte raporlanır. Tutar karşılaştırması aynı katkı takviminde yapılır.

İlk okuma 63 ortak geçerli seans. Bulgular keşif olarak kalır. Nihai
karşılaştırma 126 ortak geçerli seansta. Deney kolunun getirisi kapılı
koldan, pasiften ve nakitten yüksekse ve azami düşüş kapılı koldan en fazla
2 yüzde puan kötüyse bir sonraki bağımsız doğrulama ön kaydı hazırlanabilir.
Koşullar birlikte sağlanmazsa ana politika korunur. Teknik bütünlük,
muhasebe ve taze fiyat kuralları iki kolun ortak güvenlik koşuludur.

Gerekçe. Mevcut BIST denetiminde ölçülebilen 14.861 karar dört ekonomik
kapıyı birlikte geçmedi. R:R tek başına çıkarıldığında 2.130 aday kaldı.
Fiyat ve vadesi eşleşen 14 R:R reddinin 11'i maliyet sonrası nakdin altında
kaldı. Reddedilenlerin daha çok işlem üretmesi ekonomik fayda koşulunu
sağlamaz. Bu küçük gözlem deneyi önceden sonuçlandırmaz.
