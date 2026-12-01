# Faz 6: İkinci Yarı (Hastane, Tamirhane, Parça Zinciri)

**Amaç:** Çıkışa hazırlık yarısını tamamlamak: hastane ve tamirhane kapı problemleri ve üç araç parçasının toplanması.
**GDD referansı:** Hikaye akışı (7), Bölgeler ve ilerleme (Parça toplama zinciri, Kapı problemleri), Sayısal başlangıç değerleri.
**Bağımlılık:** Faz 5.

## Görevler

- [x] Hastane dış mekanı ve jeneratör kulübesi
- [x] Jeneratör problemi: yanmış sigortayı değiştirme (yedek sigorta kulübe rafında/ambulansta), şalter, marş basılı tutma (ilk denemede çalışmaz, 2-3 denemede çalışır)
- [ ] Hastane otomatik kapısı ve jeneratörle iç mekan ısınması
- [ ] Hastane iç mekanı: tahliye edilmiş yataklar, doktor listeleri, ilk yardım, yatak (uyku noktası), yedek güç odası
- [ ] Akü şarj mini görevi: şarj cihazı, ~60 sn bekleme (oyuncu ısınır ya da ses kaydı dinler)
- [ ] Yakıt bidonu (Faz 5'te marketten alınır) parça zincirine bağlanır; parçaların envanter slotu baskısı dengelenir
- [ ] Tamirhane dış mekanı: donmuş garaj kapısı, kilitli yan kapı, merdiven ve çatı
- [ ] Çatıya tırmanma, çatı penceresi, içeriden zincirle garaj kapısını açma (basılı tutma)
- [ ] Tamirhane iç mekanı: atölye sobası, yarım kalmış traktör/kamyon, buz kırıcı bıçak gövdesi ve bağlantı pimi, tezgâh birleştirme
- [ ] Parça takibi: akü, yakıt, bıçak envanterde birer slot; araca takma etkileşimi
- [ ] Bölge sırası esnekliği: market ve hastane serbest sırada; tamirhane en son
- [ ] Zorluk ve kıtlık geçişi testi: oyuncu yakıt/odun açısından sıkışıp ilerleyemez hale düşebiliyor mu?

## Çıkış kriterleri

- Orta noktadan sonra üç parça toplanıp araca takılabiliyor; oyun finale hazır duruma geliyor.
- İlerleme kilitlenmesi (soft-lock) yok: her durumda kaynak ve çözüm mevcut.
- Hastane orta noktadan önce de erişilebilir ve oynanabilir (GDD: market ve hastane ilk yarıda gezilebilir); yalnızca tamirhane yolu kazmayla açılır.
- İkinci yarının toplam süresi GDD'deki 1-2 saatlik hedefe sığıyor.

## Riskler

- Kapı problemleri tekrar hissi verebilir; her biri farklı mekanik tür (mekanik, elektrik, tırmanış) olarak korunur.

## Notlar
- **6.A tamam (2026-12-02):** Yeni bayraklar `GeneratorOn`, `BatteryCharged`, `BladeAssembled`, `GarageOpen`, `VehicleReady` (`Core/BuzStoryFlags.h`; `HospitalPowered` eklenmedi, `GeneratorOn` okunur). `ABuzIndoorVolume.WarmFlag`: bayrak set ve oyuncu içerideyken ısınma sayacı artar (soba başı gibi, uyku izni); `Hospital_Indoor` `GeneratorOn`'a bağlandı. Anahtar eşyalar iş bitince envanterden çıkar: levye buz kırılınca, kriko kepenk açılınca (`ABuzShutter.bConsumeTools`), kazma buz yığını açılınca (`ABuzIceBarrier.bConsumeTool`). Onaylı Faz 6 iç ses satırları `setup_narration.py` LINES'a işlendi (15 satır), GDD'de "Faz 6 metinleri". PIE: tüketim (levye 0/kriko 0/kazma 0), bayrakla ısınma ve uyku izni, çıkınca sayaç sıfırlanması doğrulandı.
- **6.B tamam (2026-12-02):** `ABuzGenerator` (`World/BuzGenerator.*`): iki parça, `Panel` (sigorta tak, şalter aç) ve `Engine` (marş, basılı tutma 3 sn); motor panel hazır değilse iç ses (`Generator_FuseBlown`, `Generator_SwitchFirst`), soğukta 2-3. denemede çalışır (sayı bir kez çekilir ve kayda yazılır, ilk iki başarısız denemede `Generator_Fail_1/2`), çalışınca `GeneratorOn` bayrağı ve `Generator_Running`; kayıt-yükle doğrulandı. Yeni modeller (Blender, sıfırdan): `SM_P_GeneratorShed` (3,4 x 3 m, açık cepheli, jeneratör seti, pano, raf), `SM_P_Ambulance` (minibüs gövdesinden beyaz, kırmızı şerit ve haç, tepe lambası, arka kapılar açık, sedye ve dolap; çarpışma açık arka bölmeye göre), `SM_Item_Fuse/FuseBlown/GeneratorSwitch`; sigorta simgesi ve `DA_Item_Fuse`. ST_UI: faz 6'nın tüm eşya adları/açıklamaları ve etiketleri (`setup_hospital_content.py`). Yerleşim `place_hospital_exterior.py` (Town/Hospital/Exterior): kulübe hastanenin kuzeydoğusunda (13,5, 99,5) meydana bakar, ambulans girişin önünde (7,5, 93) arka kapıları batıya (hastane girişine) açık, yedek sigorta ambulansın arka bölmesinde. PIE zinciri (ambulans, sigorta, şalter, marş denemeleri, çalışır) ve kayıt-yükle doğrulandı. Açık: oyun testi (sigorta aramanın bulunabilirliği, kulübenin yeri/görünümü, marş süresi).
