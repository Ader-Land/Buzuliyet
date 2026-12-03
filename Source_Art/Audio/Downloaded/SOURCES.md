# İndirilen ses kaynakları

Her dosya, kaynağı ve lisansıyla burada listelenir (Docs/Credits.md'ye de özetlenir). Yalnızca CC0 / kamu malı ses kullanılır; atıf gerektiren (CC BY) ya da paylaşım şartlı (CC BY-SA) dosya şimdilik alınmadı.

## Kenney (CC0 1.0)
- Yazar: Kenney, https://kenney.nl (3 Aralık 2026'da indirildi, resmî "Continue without donating" bağlantısıyla)
- Lisans: Creative Commons Zero, http://creativecommons.org/publicdomain/zero/1.0/ (`License-*.txt`, atıf zorunlu değil)
- Paketler:
  - Impact Sounds 1.0: https://kenney.nl/assets/impact-sounds (adımlar: kar, ahşap, beton; metal/ahşap/cam darbeleri)
  - RPG Audio 1.0: https://kenney.nl/assets/rpg-audio (kapı aç/kapat, gıcırtı, deri/kumaş tutma)
  - Interface Sounds 1.0: https://kenney.nl/assets/interface-sounds (arayüz tıklama/seçim/onay/hata)
- Kullanılan 55 dosya `convert_kenney.py` içindeki eşleme tablosundadır (oyun adı → paket dosyası); OGG → 44,1 kHz mono WAV dönüşümü `Downloaded/Kenney/Wav/`.

## Freesound (CC0, Creative Commons 0)
Giriş yapılmış hesapla Freesound'dan alındı (3 Aralık 2026); hepsi "Creative Commons 0" lisanslıdır, atıf zorunlu değil. Ham dosyalar `Downloaded/Freesound/Raw/` içindedir; oyun adları `convert_freesound.py` içinde.

| Freesound no | Ad | Yazar | Oyunda | Ham dosya |
| --- | --- | --- | --- | --- |
| 697217 | Looping Gentle Wind Ambience on an Open Desert Plain | dhallcomposer | Wind_Calm | HQ önizleme OGG |
| 875997 | Storm_Boelo_Heavy_Wind_Gusts_Whistling_5 | SignatureSoundsOrg | Wind_Storm | orijinal WAV (ham dosya boyut nedeniyle silindi, Freesound no ile yeniden indirilir) |
| 551118 | Snow Falling In Scotland | BurghRecords | Snowfall | HQ önizleme OGG |
| 641306 | House Room Tone | aleclubin | RoomTone_Indoor | orijinal WAV (ham dosya boyut nedeniyle silindi, Freesound no ile yeniden indirilir) |
| 452698 | Heavy breathing | parkersenk | Breath_Heavy | HQ önizleme OGG |
| 641217 | Teeth Chattering | Vanalosswen | Shiver | HQ önizleme OGG |
| 735401 | Ice - Fracture, roots or growing plants | Vrymaa | IceCreak_01-04 (en gürültülü 4 pencere) | HQ önizleme OGG |
| 797669 | Sauna fireplace loop | HenKonen | Fire_Loop | HQ önizleme OGG |
| 876887 | Standby Generator Loop | ElevatorFan2020 | Generator_Run | HQ önizleme OGG |
| 186939 | engine2_idle_loop | ReadeOnly | Tractor_Idle (traktör yer tutucusu) | HQ önizleme OGG |
| 677736 | Transformer buzz | logant547 | Charger_Hum | HQ önizleme OGG |
| 517173 | Drinking.wav | craigglenday | Consume_Drink | HQ önizleme OGG |
| 235905 | Eating a Toastie.wav | squashy555 | Consume_Food | HQ önizleme OGG |
| 336386 | Pouring_Water_04.wav | moai15 | Fuel_Pour | HQ önizleme OGG |
| 369500 | Automatic Door.wav | Stroms | Auto_Door | HQ önizleme OGG |

Not: Çoğu dosya Freesound'un HQ önizlemesidir (OGG, yaklaşık 128 kbps); orijinal indirme, çapraz alan yönlendirmesi yüzünden otomatik alınamadı. Döngüler 4-60 sn'ye kırpılıp sonu başına eşit güçte çapraz geçişle bağlandı. Sayfa adresi: `https://freesound.org/people/<yazar>/sounds/<no>/`.

## Müzik (Freesound, CC0)

| Freesound no | Ad | Yazar | Oyunda | Ham dosya |
| --- | --- | --- | --- | --- |
| 496204 | Daylight | Andrewkn | Music_Opening | HQ önizleme OGG (`Freesound/MusicRaw`) |
| 686660 | The slow music of our breakup | xkeril | Music_EmptyHouse | HQ önizleme OGG |
| 819108 | TheEternalLighthouse - a soft slow piano with basic chords and Rythm for my book promo video | jcmbo369 | Music_Final | HQ önizleme OGG |

## Hâlâ sentez
Breath_Calm (sakin nefes) ve kapı kilit/ateş yakma gibi 7.C'de gerekecek bazı sesler.

## Engellenen ya da bulunamayan
- OpenGameArt: tüm otomatik istekler HTTP 403 verdi; atlatılmadı.
- Wikimedia Commons: kısıtlı sonuç ve atıf/paylaşım şartlı lisanslar; kullanılmadı.
