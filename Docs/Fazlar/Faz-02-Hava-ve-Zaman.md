# Faz 2: Hava ve Zaman

**Amaç:** Gün/gece döngüsünü ve fırtınaları veri odaklı kurmak; ısı, ses ve görüş sistemlerini tek bir fırtına değerine bağlamak.
**GDD referansı:** Oynanış (Gün/gece, Fırtınalar), Kalan sistem ayrıntıları (Fırtına ayrıntıları, Hava sisteminin teknik tasarımı), Üretim notları (Hava sistemi).
**Bağımlılık:** Faz 1.

## Görevler

- [ ] Oyun saati (0-24) yöneticisi; 20 dakikalık döngü (~13 gündüz, ~7 gece), oyun sabah başlar
- [ ] Hava veri tablosu: saat ve fırtına zamanlayıcısına göre Sky Atmosphere, Volumetric Clouds, Exponential Height Fog, güneş/ay parametreleri
- [ ] Fırtına yoğunluğu: tek 0-1 değeri; ısı, ses, görüş ve rüzgar sistemleri bunu okur
- [ ] Fırtına zamanlayıcısı: ilk fırtına ~15. dk, sonrakiler ~12 dk arayla, 2 dk süre, 30 sn önceden uyarı
- [ ] Fırtına etkileri: whiteout (~8 m görüş), batıdan doğuya rüzgar itmesi ve %30 yavaşlama, radyo sesi ~%60 azalma ve cızırtı, adım sesi bastırma, ısı x2
- [ ] Fırtınada hiçbir açık ateş yanmaz, gaz ocak açık havada rüzgarla söner; sobalar etkilenmez (Faz 1 ateş sistemi fırtına değerini okur)
- [ ] Kar Niagara sistemi (hava durumuna bağlı yoğunluk)
- [ ] Gece x1,5 ısı çarpanı ve gece görüş/aydınlatma dengesi
- [ ] Uyku sırasında zaman atlaması (6-8 oyun saati) ve fırtına sayacının durması
- [ ] Hava hata ayıklama komutları: saati ayarlama, fırtınayı zorla başlatma/bitirme

## Çıkış kriterleri

- Bir tam gün/gece döngüsü ve en az iki fırtına kesintisiz oynanıyor.
- Fırtına etkilerinin tamamı tek yoğunluk değerinden sürülüyor.
- Hava durumu komutlarıyla test edilebiliyor.

## Riskler

- Lumen, volumetrik bulut ve kar efektleri birlikte performansı zorlar; erken profil alınır (Faz 9'a bırakılmaz).

## Notlar

-
