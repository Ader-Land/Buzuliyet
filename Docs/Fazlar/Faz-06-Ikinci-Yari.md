# Faz 6: İkinci Yarı (Hastane, Tamirhane, Parça Zinciri)

**Amaç:** Çıkışa hazırlık yarısını tamamlamak: hastane ve tamirhane kapı problemleri ve üç araç parçasının toplanması.
**GDD referansı:** Hikaye akışı (7), Bölgeler ve ilerleme (Parça toplama zinciri, Kapı problemleri), Sayısal başlangıç değerleri.
**Bağımlılık:** Faz 5.

## Görevler

- [x] Hastane dış mekanı ve jeneratör kulübesi
- [x] Jeneratör problemi: yanmış sigortayı değiştirme (yedek sigorta kulübe rafında/ambulansta), şalter, marş basılı tutma (ilk denemede çalışmaz, 2-3 denemede çalışır)
- [x] Hastane otomatik kapısı ve jeneratörle iç mekan ısınması
- [x] Hastane iç mekanı: tahliye edilmiş yataklar, doktor listeleri, ilk yardım, yatak (uyku noktası), yedek güç odası
- [x] Akü şarj mini görevi: şarj cihazı, ~60 sn bekleme (oyuncu ısınır ya da ses kaydı dinler)
- [ ] Yakıt bidonu (Faz 5'te marketten alınır) parça zincirine bağlanır; parçaların envanter slotu baskısı dengelenir
- [x] Tamirhane dış mekanı: donmuş garaj kapısı, kilitli yan kapı, merdiven ve çatı
- [x] Çatıya tırmanma, çatı penceresi, içeriden zincirle garaj kapısını açma (basılı tutma)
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
- **6.C tamam (2026-12-02):** `ABuzAutoDoor` (`World/BuzAutoDoor.*`): hastanenin kayar çift kanadı, yalnızca `GeneratorOn` varken oyuncu 3 m yaklaşınca açılır (konum sorgusu, açıkken çarpışmasız), elektriksiz denenince `Hospital_NoPower`; eski salıncaklı kapılar kaldırıldı (`place_doors.py` hastaneyi atlar). `ABuzCharger` (`World/BuzCharger.*`): boş akü takılır, `GeneratorOn` ile 60 sn şarj olur (kayıtlı, ışık turuncu/yeşil), "Aküyü al" şarjlı aküyü verir ve `BatteryCharged` set eder; elektriksiz `Charger_NoPower`, şarjdayken `Charger_Charging`. `DA_Item_Battery/BatteryCharged` (tek mesh, iki tanım; simge kendi modelimizden). `ABuzInteriorFill` PowerFlag: hastane lambaları `GeneratorOn` ile ılık ışığa geçer (gece de). Kullanılabilir hastane yatağı `ABuzBed` (jeneratörle ısınınca uyku mümkün), dekor: ilk yardım çantaları, doktor tahtaları, yedek güç köşesi (tezgâh + şarj cihazı, raf + akü). Yeni modeller: `SM_Item_Battery/Charger/FirstAid/Clipboard`. Betik: `place_hospital_interior.py` (Town/Hospital/Interior), `setup_hospital_interior.py`. Not: tezgâh üst yüzeyi 0,95 m (mesh sınırı mengeneyi de içeriyordu): garaj ve hastane betikleri düzeltildi, kazma tezgâha oturuyor. PIE: kapı açılıp kapanma, elektriksiz iç ses, akü alma/takma/şarj (10x hız)/geri alma, `BatteryCharged`, yatak ve ısınma doğrulandı. Açık: oyun testi (kapı hissi, hastane ışığı ve ton, şarj bekleme süresi).
- **6.D tamam (2026-12-02):** Tamirhane dışı: iki garaj boşluğuna `ABuzGarageDoor` (dışarıdan donmuş: `DoorFrozen` etiketi, `Workshop_GarageFrozen` iç sesi; ikincisi kalıcı kapalı), yan kapı kilitli (`ABuzDoor.LockedLine` yeni alanı, `Workshop_SideDoorLocked`). Çözüm içeriden: `ABuzGarageChain` (iki kapı arası duvarda zincir, "Zinciri çek", 12 sn basılı tutma, ilerleme korunur ve kapıyı kademeli kaldırır, bitince `GarageOpen`). Çatıya yol: `SM_P_Ladder` ön cepheye dayalı, ayağında `ABuzClimbPoint` ("Tırman", 1 sn basılı tut, 4,5 sn betikli çıkış: girdi kapalı, önce yukarı sonra çatıya, `DestinationWorld`), çatıda aşağı inen ikinci nokta (4 sn), çatı kenarlarında dört görünmez bariyer (çatı 16° yürünebilir, çarpışması var), `ABuzRoofHatch` (`SM_P_RoofHatch`, "İçeri gir": ekran kararır, oyuncu içeride zincirin yanına iner; tek yön, çıkış garaj kapısıdır, zincire eşya gerekmez, soft-lock yok). İçeriye hafif dolgu ışığı (üç nokta). Yeni Blender modelleri: garaj kapısı (8 panel, pencere sırası, ray ve kasa), buz kabuğu (kapı buzu malzemesi), merdiven, çatı penceresi, zincir (`workshop_kit.py`). Betikler: `setup_workshop_content.py`, `place_workshop.py` (Town/Workshop/Exterior). PIE: dışarıdan donmuş etiketler, tırmanma (yer -4,7 m, çatı +0,9 m), çatıya iniş, hatch ile içeri düşüş, zincir 12 tikte yarısı/tamamı, kapı kalkışı ve `GarageOpen`, aşağı iniş, bariyer ışınları doğrulandı. Açık: oyun testi (çatıda yürüme hissi, tırmanış kamerası, bariyerlerin görünmezliği, zincir süresi).
