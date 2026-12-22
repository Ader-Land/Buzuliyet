# Atıflar ve lisanslar

Oyunda kullanılan üçüncü taraf varlıklar. Jenerik ekranına buradan aktarılır; künyeler yayın öncesi (Faz 9) yeniden doğrulanır.

## Simgeler: game-icons.net (CC BY 3.0)

Kaynak: <https://game-icons.net> (GitHub `game-icons/icons`), lisans: [Creative Commons BY 3.0](https://creativecommons.org/licenses/by/3.0/). Simgeler tek renk beyaza çevrildi, kareye oturtuldu ve 256 px PNG'ye basıldı (`Source_Art/UI/make_icons.py`, `fix_icons.py`). Özgün SVG'ler `Source_Art/UI/Icons/game-icons/` altında.

| Yazar | Simgeler (özgün ad → oyundaki `T_Icon_*`) |
| --- | --- |
| Delapouite | thermometer-cold (Heat), thermometer-hot (Warm), meal (Hunger), night-sleep (Fatigue), moncler-jacket (Coat), winter-gloves (Gloves), winter-hat (HatBoots), lighter (Lighter), wood-pile (Wood), canned-fish (CannedFood), hot-meal (CannedFoodHot), coffee-cup (Cup), steam (Steam), gas-stove (GasStove), fuel-tank (GasCanister), walkie-talkie (Radio), person (Person), save (Save), settings-knobs (Settings), speaker (Sound), mouse (Mouse), exit-door (Exit), person-in-bed (Bed), backpack (Backpack) |
| Lorc | drop (Thirst, Drop), trousers (Pants), walking-boot (Boot), snow-bottle (CupSnow), snowflake-2 (Snowflake), campfire (Campfire), hand (Hand), person-in-blizzard (Blizzard) |
| Guard13007 | pause-button (Pause), play-button (Play) |
| Delapouite ("badges" seti) | arrow-up (ArrowUp), arrow-down (ArrowDown) (yazar GitHub geçmişinden doğrulandı, 2026-12-04: `game-icons/icons` deposunda `badges` klasörünü Delapouite ekledi) |

Jenerik metni önerisi: "Simgeler: Delapouite, Lorc, Guard13007 ve game-icons.net katkıcıları (CC BY 3.0)".

## Yazı tipleri (SIL Open Font License 1.1)

| Aile | Kullanım | Kaynak |
| --- | --- | --- |
| Oswald (Vernon Adams, Kalapi Gajjar, Cyreal) | Başlıklar, menü, logo yazısı | Google Fonts, `Source_Art/UI/Fonts/_candidates/oswald/OFL.txt` |
| Barlow (Jeremy Tribby) | Gövde metni, altyazı, ayarlar | Google Fonts, `Source_Art/UI/Fonts/_candidates/barlow/OFL.txt` |

OFL yazı tiplerinin oyunla birlikte dağıtılmasına izin verir; yazı tipi tek başına satılamaz. Lisans metni oyun dosyalarına eklenir.

Tabela dokuları Blender'da Barlow SemiBold (OFL) ile PNG'ye basılır (`render_signs.py`). 2026-12-04'e kadar Arial Bold kullanılıyordu; Microsoft'un yazı tipi SSS'si yazı tipini bitmap biçimine dönüştürmeyi yasaklıyor ve oyunlara gömme için ek hak istiyor, bu yüzden tabelalar yeniden basıldı (Faz 9.E).

Lisans metinleri oyunla birlikte dağıtılır: `Content/Licenses/` (Oswald ve Barlow OFL metinleri, `THIRD_PARTY_NOTICES.txt`), pakette gevşek dosya olarak (`DefaultGame.ini` `DirectoriesToAlwaysStageAsNonUFS`).

## Seslendirme (yapay zeka)

Replikler Higgsfield üzerinden ElevenLabs motoruyla üretildi (hazır sesler; kim hangi sesle: `Source_Art/Audio/Voice/jobs.json`). Yayından önce: ticari kullanım hakkı (kaynaklar ücretsiz plan için çelişkili) doğrulanır, Steam mağaza formunda yapay zeka içerik beyanı verilir.

## Sesler

| Kaynak | Lisans | Kullanım |
| --- | --- | --- |
| Kenney (kenney.nl): Impact Sounds, RPG Audio, Interface Sounds | CC0 1.0 (atıf zorunlu değil) | Adımlar (kar, ahşap, beton, merdiven), kapı, gıcırtı, darbe, eşya alma/bırakma, arayüz sesleri; dosya eşlemesi `Source_Art/Audio/convert_kenney.py`, ayrıntı `Source_Art/Audio/Downloaded/SOURCES.md` |
| Freesound (dhallcomposer, SignatureSoundsOrg, BurghRecords, aleclubin, parkersenk, Vanalosswen, Vrymaa, HenKonen, ElevatorFan2020, ReadeOnly, logant547, craigglenday, squashy555, moai15, Stroms) | CC0 (atıf zorunlu değil) | Rüzgâr, kar yağışı, oda tonu, ağır nefes, titreme, buz çatırtısı, ateş, jeneratör, traktör rölantisi, şarj uğultusu, yeme/içme, sıvı dökme, otomatik kapı; ayrıntı `Source_Art/Audio/Downloaded/SOURCES.md` |
| Freesound müzik: Andrewkn (Daylight), xkeril (The slow music of our breakup), jcmbo369 (TheEternalLighthouse) | CC0 (atıf zorunlu değil) | Açılış, boş ev ve final müziği; ayrıntı `Source_Art/Audio/Downloaded/SOURCES.md` |
| Kendi sentezimiz (`Source_Art/Audio/synth_ambience.py`) | Atıf gerekmez | Sakin nefes ve kalan yer tutucular |

Jenerik önerisi: "Ses efektleri: Kenney ve Freesound katkıcıları (CC0)".
