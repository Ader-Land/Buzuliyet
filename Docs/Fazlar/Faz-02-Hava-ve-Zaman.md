# Faz 2: Hava ve Zaman

**Amaç:** Gün/gece döngüsünü ve fırtınaları veri odaklı kurmak; ısı, ses ve görüş sistemlerini tek bir fırtına değerine bağlamak.
**GDD referansı:** Oynanış (Gün/gece, Fırtınalar), Kalan sistem ayrıntıları (Fırtına ayrıntıları, Hava sisteminin teknik tasarımı), Üretim notları (Hava sistemi).
**Bağımlılık:** Faz 1.

## Görevler

- [x] Oyun saati (0-24) yöneticisi; 20 dakikalık döngü (~13 gündüz, ~7 gece), oyun sabah başlar
- [x] Hava veri tablosu: saat ve fırtına zamanlayıcısına göre Sky Atmosphere, Volumetric Clouds, Exponential Height Fog, güneş/ay parametreleri
- [x] Fırtına yoğunluğu: tek 0-1 değeri; ısı, ses, görüş ve rüzgar sistemleri bunu okur
- [x] Fırtına zamanlayıcısı: ilk fırtına ~15. dk, sonrakiler ~12 dk arayla, 2 dk süre, 30 sn önceden uyarı
- [x] Fırtına etkileri: whiteout (~8 m görüş), batıdan doğuya rüzgar itmesi ve %30 yavaşlama, ısı x2 (radyo/adım sesi azalması ve cızırtı için yalnızca kancalar: `GetRadioVolumeMultiplier`, `GetFootstepVolumeMultiplier`, `GetRadioStatic01`, `GetWindLoudness01`; gerçek ses Faz 7)
- [x] Fırtınada hiçbir açık ateş yanmaz, gaz ocak açık havada rüzgarla söner; sobalar etkilenmez (Faz 1 ateş sistemi fırtına değerini okur)
- [x] Kar Niagara sistemi (hava durumuna bağlı yoğunluk)
- [x] Gece x1,5 ısı çarpanı ve gece görüş/aydınlatma dengesi
- [x] Uyku sırasında zaman atlaması (6-8 oyun saati) ve fırtına sayacının durması
- [x] Hava hata ayıklama komutları: saati ayarlama, fırtınayı zorla başlatma/bitirme

## Çıkış kriterleri

- [x] Bir tam gün/gece döngüsü ve en az iki fırtına kesintisiz oynanıyor.
- [x] Fırtına etkilerinin tamamı tek yoğunluk değerinden sürülüyor.
- [x] Hava durumu komutlarıyla test edilebiliyor.

## Riskler

- Lumen, volumetrik bulut ve kar efektleri birlikte performansı zorlar; erken profil alınır (Faz 9'a bırakılmaz).

## Notlar

- 2026-10-16: Kod: `Weather/BuzWeatherSettings` (DA_WeatherSettings + FBuzWeatherRow/DT_Weather), saat ve fırtına zamanlayıcısı `ABuzuliyetGameState` içinde (BP_BuzuliyetGameState), ortam sürücüsü `ABuzWeatherActor` (L_SurvivalProto'da `WeatherActor`). Güneş, ay, gökyüzü ışığı, sis, bulut ve `NS_Snow` yalnızca sunum; durum tutmaz. Test komutları: BuzTime, BuzTimeSpeed, BuzStorm (negatif = takvime dön), BuzStormNow, BuzStormEnd, BuzWeather (BuzNight kaldırıldı; gece saatten türetilir).
- PIE'de doğrulandı: saat/gece sınırları, fırtına takvimi (ilk fırtına, +720 sn, 120 sn süre, yükselme/sönme), ısı x(1..2), yürüme hızı ve rüzgar sürüklenmesi, açık ateşin fırtınada sönmesi, uykuda zaman/sayaç duruşu (+7 saat, sayaç kaldığı yerden), kayıttan yüklemede sayaç geri gelir. Sis yoğunluğu motor formülüne göre görüş mesafesinden hesaplanır (yoğunluk/1000 cm⁻¹ sönüm; 3000/800 = 3,75).
- Kullanıcı gözüyle bakılacak: gündüz/gece/şafak/akşam görünümü, whiteout, kar yoğunluğu (ekran görüntüsüyle ayırt edilemedi; gecenin yeterince aydınlık olup olmadığı özellikle).
- Açık: bulut kapsama parametresi (`CloudCoverageParameter`) varsayılan bulut malzemesinde bulunmayabilir; yoksa kapsama sabit kalır.
