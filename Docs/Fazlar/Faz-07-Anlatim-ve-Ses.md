# Faz 7: Anlatım ve Ses

**Amaç:** İç ses, el radyosu, ses kayıtları, yazılı notlar, altyazı, ortam sesi ve müziği oyuna entegre etmek.
**GDD referansı:** Anlatım: iç ses ve el radyosu, Sosyal farkındalık amacı, Kalan sistem ayrıntıları (Radyo tetik anları, Müzik tetikleri), Metin taslakları, Varlık listesi (Ses).
**Bağımlılık:** Faz 4 ile başlar, Faz 5-6 içerikleri geldikçe tamamlanır.

## Görevler

- [x] Seslendirme yöntemi kararı (AI ses / gerçek insan / karma); karar GDD'nin açık noktalarından kapatılır
- [~] Replik envanteri: iç ses (~30-40), radyo (6), kasaba halkı kayıtları (5), ailenin mesajı (5), epilog anlatıcısı (~9); son metinlerin onayı
- [ ] Altyazı sistemi (Türkçe, tüm sesli satırlar için)
- [ ] El radyosu sistemi: envanterde taşıma, kapatma, GDD'deki altı otomatik tetik, fırtınada ses azalması ve cızırtı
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
