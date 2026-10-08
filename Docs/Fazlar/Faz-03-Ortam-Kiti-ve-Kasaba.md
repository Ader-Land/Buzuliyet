# Faz 3: Ortam Kiti ve Kasaba

**Amaç:** Tüm binaların temelini oluşturacak modüler bina kitini üretmek ve kasabanın ölçekli blokout'unu kurmak.
**GDD referansı:** Dünya ve ortam, Kasaba krokisi, Varlık listesi (Ortam, Meydan ve sokaklar, Dağlar ve çevre), Üretim notları (Varlıklar).
**Bağımlılık:** Faz 0 (ölçü standardı). Faz 1-2 ile kısmen paralel yürüyebilir.

## Görevler

- [ ] Referans toplama: Türkiye dağ kasabası mimarisi (taş/ahşap, çatı formları, tabelalar)
- [ ] Modüler kit tasarımı: duvar, köşe, çatı, pencere, kapı, merdiven; ızgara ölçüleri Faz 0'daki standartla uyumlu
- [ ] Blender'da kit üretimi; Nanite uyumlu, UCX çarpışmalı, ikinci UV kanalı gerekiyorsa hazır
- [ ] Kar ve buz kaplamalı malzeme sistemi (master malzeme + örnekler; kar birikimi parametresi)
- [ ] Kasaba blokout'u (~400-600 m): Araz'ın evi (batı), meydan (merkez), market (kuzey), hastane (güney), aile evi (doğu), tamirhane (güneydoğu), çıkış (güney uç)
- [ ] Yürüme süreleri doğrulaması (GDD tablosu) ve gerekirse tablo/harita güncellemesi; yürüme hızı (250 cm/s) da burada son kez ayarlanır
- [ ] Dağ sınırları ve arazi (kar kaplı), kaya ve ağaç kiti
- [ ] Buz engelleri: tamirhane/çıkış yolunun buz yığını (orta noktadan sonra açılacak şekilde durum değişkeni)
- [ ] Sokak ögeleri: terk edilmiş araçlar, sığınak noktaları, Türkçe tabela seti
- [ ] Kasabanın iki hali: açılış sinematiği ve epilog güneşli kasaba ister; malzeme/ışık/kar katmanları güneşli ve donmuş durum arasında geçiş yapacak şekilde kurulur
- [ ] Seviye yapısı kararı: tek açık harita mı, bölge bazlı alt seviyeler mi (World Partition / Level Streaming); karar CLAUDE.md'ye işlenir

## Çıkış kriterleri

- Kasaba blokout'u içinde Araz'ın evinden çıkışa yürünebiliyor; süreler GDD ile tutarlı (ya da GDD güncellenmiş).
- Kit parçaları en az iki farklı bina tipini kurabiliyor.
- Kar/buz malzemesi parametrik çalışıyor.

## Riskler

- Türk mimarisine özel hazır içerik sınırlı; kit üretimi planlanandan uzun sürebilir. Önce birkaç bina tipine odaklanılır.

## Notlar

-
