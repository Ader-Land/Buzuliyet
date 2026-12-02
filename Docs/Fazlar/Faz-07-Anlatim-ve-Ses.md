# Faz 7: Anlatım ve Ses

**Amaç:** İç ses, el radyosu, ses kayıtları, yazılı notlar, altyazı, ortam sesi ve müziği oyuna entegre etmek.
**GDD referansı:** Anlatım: iç ses ve el radyosu, Sosyal farkındalık amacı, Kalan sistem ayrıntıları (Radyo tetik anları, Müzik tetikleri), Metin taslakları, Varlık listesi (Ses).
**Bağımlılık:** Faz 4 ile başlar, Faz 5-6 içerikleri geldikçe tamamlanır.

## Görevler

- [x] Seslendirme yöntemi kararı (AI ses / gerçek insan / karma); karar GDD'nin açık noktalarından kapatılır
- [~] Replik envanteri: iç ses (~30-40), radyo (6), kasaba halkı kayıtları (5), ailenin mesajı (5), epilog anlatıcısı (~9); son metinlerin onayı
- [ ] Altyazı sistemi (Türkçe, tüm sesli satırlar için)
- [x] El radyosu sistemi: envanterde taşıma, kapatma, GDD'deki altı otomatik tetik, fırtınada ses azalması ve cızırtı
- [ ] İç ses sistemi: durum/duygu satırları, kritik eşik uyarıları, takılma ipuçları (90 sn / 3 dk)
- [ ] Ses kayıtları: etkileşimle çalma, slot kaplamama, yürürken dinleme
- [ ] Yazılı notlar: market, hastane, tamirhane (okuma arayüzü)
- [ ] Ortam sesi: rüzgar, buz çatırtısı, yüzeye göre adımlar, ateş, kapı/kepenk, jeneratör, araç motoru, nefes ve titreme
- [ ] Ses karışımı: sessizlik ağırlıklı mix, fırtınada bozulma, bina içi/dışı akustik
- [ ] Müzik: 3 parça (açılış, boş ev, final) üretimi ve tetikleri
- [ ] Radyo olgusal içeriğinin kaynak eşlemesi: Yayın 2 → IPCC AR6, Yayın 5 → IPCC SROCC
- [ ] "Gerçek ve kurgu" ekranı metni ve kaynak listesinin kredilere yerleştirilmesi

## Çıkış kriterleri

- Tüm replikler yazılı, altyazılı ve doğru tetikte çalıyor (yer tutucu ses kabul edilir, seslendirme kararından bağımsız).
- Twist koruması korunuyor: boş evden önce hiçbir ses ailenin gittiğini açık etmiyor.
- Olgusal cümlelerin hepsi bir kaynağa bağlı.

## Riskler

- Yanlış bilgi riski: olgusal ifadeler kaynak künyeleriyle doğrulanmadan yayına girmez (bkz. Faz 9).

## Notlar
- **Kararlar (2026-12-02):** seslendirme **gerçek insan kaydı** (kayıt listesi `Docs/Ses/Kayit-Listesi.md`, `setup_narration.py` tablosundan üretilir; dosya adı `<Satır kimliği>.wav`); ortam sesi ve efektler **kendi sentezim** (Blender/numpy); müzik **prosedürel yer tutucu**, gerçek müzik sonra.
- **Adım 0 (2026-12-02):** yeni metinler onaylandı (`Docs/Ses/Replik-Taslagi.md`): 16 durum + 8 yer/an iç sesi, 20 takılma ipucu satırı, Yayın 4 ve 6; kasaba halkı kayıtları, epilog ve "Gerçek ve kurgu" taslağı 7.F/7.G'de kullanılır. Dr. Nurhan satırı GDD'den bilinçli saptı: jeneratör çalışır bırakılmadı, sigortasına bakılamadı (oyunla tutarlı).
- **7.A tamam (2026-12-02):** `Audio/BuzAudioTypes.h` (`EBuzAudioCategory`, `FBuzSoundCue`, `UBuzAudioSettings` = `DA_AudioSettings`), `UBuzAudioLibrary` (`PlayCue`, `PlayCue2D`, `StartLoop`, `RefreshLoop`, `GetCategoryVolume`; kategori seviyesi x oyuncu kaydırıcısı, fırtına boğması, iç mekân alçak geçiren), `SA_BuzDefault` atenuasyonu. `UBuzNarrationComponent`: `Sound` doluysa onu çalar (radyoda 3,2 kHz alçak geçiren), süre klip uzunluğundan, radyo sesi fırtınada %60 kısılır ve cızırtı iki katına çıkar (veri varlığında). Ayarlar menüsüne Müzik, Efekt, Replik düzeyi satırları (+ Genel ses). 44 yeni replik satırı `DT_VoiceLines`'ta. Derleme tuzağı: birleşik derlemede aynı adlı anonim namespace sabitleri çakıştı (`IcePath`, `BatteryPath`); sınıfa özgü ön ek verildi. PIE: kategori seviyeleri, cue/loop çalma ve bilinmeyen cue'nun sessizce atlanması, radyo ve iç ses satırları doğrulandı. Açık: kulakla kontrol sizde (şimdilik yalnızca cızırtı sesi var; gerçek sesler 7.B ile gelir).
- **7.B tamam (2026-12-02):** Sesler Blender'da numpy ile sıfırdan sentezlendi (`Source_Art/Audio/synth_ambience.py`, çıktı `Ambience/*.wav`, 27 dosya ~9,6 MB: rüzgar sakin/fırtına 24 sn kenarsız döngü, kar yağışı, bina içi oda tonu, 4 buz çatırtısı, kar/ahşap/beton/merdiven adımları 5+4+4+3 varyasyon, sakin/ağır nefes, titreme). `import_audio.py` SoundWave içe aktarır (döngü bayrağı) ve `DA_AudioSettings` cue tablosunu doldurur (12 cue). `UBuzAmbienceComponent` (`Audio/BuzAmbienceComponent.*`, karakterde): rüzgar (sakin ↔ fırtına, uyarı artışı `GetWindLoudness01`, gece +%15, içeride x0,35 + alçak geçiren), kar yağışı (yalnızca dışarıda, fırtınada artar), oda tonu (yalnızca içeride), nefes (ısı ≥50 sakin ve hafif dışarıda; <50 ağır; <25 titreme), kat edilen mesafeye göre adımlar (170 cm adım, hıza göre güç; dışarıda kar, içeride ahşap, malzeme adı beton/döşeme ise beton), dışarıda 16-38 sn'de bir uzak buz çatırtısı. `GetDebugLevels()` test okuması. PIE: iç/dış seviyeler, tam fırtınada wind_storm 0,72 / snow 0,56, ısı 40'ta ağır nefes, ısı <25'te titreme, `IA_Move` enjeksiyonuyla dışarıda `step_snow`, içeride `step_wood` doğrulandı. Açık: kulakla kontrol (sentez kalitesi prototip düzeyinde; rüzgar/adım dengesi, çatırtı sıklığı) sizde.

- 2026-12-02 Karar değişti: sesler internetten alınacak. Kenney CC0 paketleriyle (Impact, RPG, Interface; 55 dosya) adımlar, kapı, gıcırtı, darbe, alma/bırakma ve arayüz cue'ları gerçek kayda bağlandı (`convert_kenney.py`, `import_kenney.py`, `Downloaded/SOURCES.md`). OpenGameArt (403) ve Freesound (giriş) kullanılamadı; rüzgâr, kar, oda tonu, nefes, titreme, buz gıcırtısı sentez kaldı. Kalan: ateş, jeneratör, traktör, müzik için uygun CC0 kaynağı aranıyor.
- 2026-12-02 Freesound CC0 sesleri (rüzgâr x2, kar, oda tonu, ağır nefes, titreme, buz, ateş, jeneratör, traktör) `convert_freesound.py` + `import_freesound.py` ile içe aktarıldı; yeni cue'lar `fire_loop`, `generator_run`, `tractor_idle`. Cue anahtarları Python'da FName döner: `str(k)` ile normalleştir (yoksa kopya girdi oluşur).
- 2026-12-02 7.C (bitti): nesne sesleri `UBuzAudioLibrary::PlayCue` ile kancalandı: kapı aç/kapa/kilitli (`ABuzDoor`), kepenk buz kırma + kriko darbesi + açılış (`ABuzShutter`), jeneratör parça takma/şalter/marş başarısız + çalışma döngüsü (`ABuzGenerator`, `StartLoopAttached`), ateş döngüsü (`ABuzFireSource.FireLoop`), zincir ve garaj (`ABuzGarageChain`), merdiven adımı (`ABuzClimbPoint`), çatı penceresi, tezgâh, araç parçası, şarj pili takma, buz bariyeri ve donmuş kapı çözülmesi, alma ve bırakma. Doğrulama: PIE'de `Log LogBuzuliyet Verbose` ile cue izi (kapı, parça takma, şalter, marş, bırakma, alma) ve ateş/jeneratör döngü bileşenleri (`Fire_Loop`, `Generator_Run` çalıyor). Kalanlar da bağlandı ve PIE'de doğrulandı: otomatik kapı kayması (`auto_door`), şarj uğultusu (`charger_hum` döngüsü, şarj bitince `ui_confirm`), yeme/içme (`consume_food`/`consume_drink`), yakıt doldurma (`fuel_pour`), arayüz sesleri (menü seçme/tıklama, ayarlar, envanter seçme/kullanma/hata). Yeni Freesound CC0 sesleri: 517173, 235905, 336386, 677736, 369500 (`SOURCES.md`). Traktör rölantisi (`tractor_idle` cue hazır) sürüş sahnesi gelince Faz 8'de bağlanır; Faz 7 kapsamı dışında bırakıldı.
- 2026-12-02 7.D tamam: `UBuzNarrationComponent` radyo anahtarı (`ToggleRadio`, `IsRadioOn`, `IsCarryingRadio`; radyo `DA_Item_Radio` taşınıyorsa çalışır), yeni `IA_Radio` (R / Gamepad_DPad_Up, `IMC_Default`'a eklendi ve editör yeniden başlatılarak diskten doğrulandı; karakter eylemi yoksa yoldan yükler), tık sesleri `radio_on`/`radio_off` (Kenney `metalClick`/`metalLatch`). Kapatmak çalan yayını keser ve kuyruktaki radyo satırlarını düşürür; her yayın radyoyu açar. Yayın 4: `StormWarning01` > 0.02 olunca bir kez; Yayın 6: yeni `BuzStory::ExitOpen` bayrağı (finali Faz 8 set eder). Yayın 1, 2, 3, 5 tetikleri önceden vardı (uyanış dizisi, donmuş kapı `lines_after_open`, `ABuzShutter.FirstEntryLines`, `ABuzStoryTrigger`). Doğrulama (PIE): radyo taşınmadan anahtar etkisiz; `IA_Radio` enjeksiyonuyla Yayın 5'in ilk satırı sırasında kapatınca satır durdu, kalan iki satır oynamadı, radyo kapalı; hızlandırılmış zamanla gerçek fırtına uyarısında Yayın 4 oynadı ve radyo kendiliğinden açıldı; `BuzFlag ExitOpen` ile Yayın 6 altyazısı geldi. Fırtınada radyo %60 kısılır ve cızırtı artar (7.A). Açık: kulakla kontrol sizde.
