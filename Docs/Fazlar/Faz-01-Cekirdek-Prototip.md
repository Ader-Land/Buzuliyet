# Faz 1: Çekirdek Prototip

**Amaç:** Gri kutu (blockout) üzerinde, görselden bağımsız oynanabilir hayatta kalma çekirdeğini kurmak ve hissi doğrulamak.
**GDD referansı:** Oynanış ve hayatta kalma sistemleri, Sayısal başlangıç değerleri, Arayüz ve geri bildirim.
**Bağımlılık:** Faz 0.

## Görevler

Faz alt adımlara bölünmüştür; her alt adım derlenir, kullanıcı oyun testini yapar ve ancak sonra sonrakine geçilir. Mimari: C++ çekirdek (`Source/Buzuliyet/<Alan>/`), ayar değerleri `DA_`/`DT_` varlıklarından okunur. Hava girdileri (oyun saati, gece, fırtına yoğunluğu) tek yerde, `ABuzuliyetGameState` üzerinde tutulur; Faz 2 bunları sürer, Faz 1'de test için elle ayarlanabilir.

### 1.A Veri ve ölçerler
- [x] Ayar veri varlığı (`UBuzSurvivalSettings`): tüm GDD oranları, çarpanlar, eşikler, ateş yarıçapı
- [x] `ABuzuliyetGameState`: oyun saati, gece bayrağı, fırtına yoğunluğu (0-1)
- [x] `UVitalsComponent`: ısı, açlık, susuzluk, yorgunluk; GDD "Isı hesaplama kuralı" formülü
- [x] Ortam girdileri: bina içi/dışı, ateş yakınlığı, giysi koruması
- [x] Geçici ekran hata ayıklama göstergesi (ölçer değerleri ve çarpanlar)
- [x] PIE testi (Claude): 14 formül senaryosu, bina içi (giriş/çıkış, fırtına/gece/giysi), ölüm ve sıfırlama geçti

### 1.B Etkileşim ve envanter
- [x] Etkileşim izi (line trace), `IBuzInteractable`, E ile basılı tutma altyapısı
- [x] Eşya tanımı (`UBuzItemDefinition`), envanter bileşeni (10-12 slot, yığınlar)
- [x] Giysi bileşeni: 4 slot, koruma yüzdeleri, giy/çıkar
- [x] PIE testi (Claude): E girdisi, odaklanma/etiket, kısa/uzun basış, yığın ve taşma kuralları, 10/10 dolu envanter, giyme/takas/çıkarma, protection → ısı senkronu, yeme

### 1.C Ateş, yemek, uyku
Kurallar: GDD "Ateş, yemek ve su kuralları (karar)". Üç alt adım:

**1.C1 Ateş kaynakları**
- [x] Eşya alanları: yakıt süresi (`FuelBurnSeconds`), şarj (`MaxCharges`); envanter yuvasında `Charges`
- [x] Çakmak (20 şarj, sarf), odun (180 sn); `ABuzFireSource` soba: odun ekle, çakmakla yak, yanma süresi, ısı yarıçapı (oyuncuya ateş etkisi)
- [x] Koruma kuralı: soba yalnızca iç mekanda; korunmasız ateş söner (korumalı hacimler)
- [x] Test: yakma, söndürme, yakıt bitişi, ısı +20/dk ve çıkınca kesilme
- [x] PIE testi (Claude): odun ekleme, çakmakla yakma (şarj 20→19), +20/dk ısı, yarıçaptan çıkış/giriş, yakıt bitişi, korunmasız yerde yanmama ve sönme, çakmak bitişi. Test bir hata yakaladı ve düzeltildi: bina içi hacmi Visibility ışınını engelliyordu.

**1.C2 Yemek ve su**
- [x] Pişirme yüzeyi (2 yuva): konserve ısıtma (ham → sıcak konserve, 20 sn), kar kabı eritme (kar dolu → su dolu, 30 sn), süreler veri varlığında; ateş yanarken ilerler
- [x] Kar kaynağı etkileşimi (boş kap → kar dolu kap), içme/yeme ile ölçer etkisi
- [x] Test: tam yemek/su zinciri
- [x] PIE testi (Claude): kar toplama, ham konserve/kar yenmez-içilmez, 2 yuvada paralel pişirme (20 sn / 30 sn), alma, yeme/içme etkisi, kap geri dönüşü, ateş sönünce ilerlemenin durması

**1.C3 Gaz ocak ve uyku**
- [x] Taşınabilir gaz ocak: envanterden kurma/toplama, tüp yakıtı (~6 dk), korumalı yerde yanar
- [x] Yatak ve uyku: ısıtılmış sığınak şartı, zaman atlaması, açlık/susuzluk düşüşü, soba odunu tüketimi
- [x] Test: uyku kuralları
- [x] PIE testi (Claude): kurma (zemine oturur), yakıtın tüp ve toplama ile taşınması, korumasız yerde yanmama, rüzgar korumalı hacimde yanma, F ile toplama, uyku reddi (ısı yok) ve uyku (yorgunluk 100, açlık/susuzluk -10, saat +7, soba yakıtı azalır, girdi geri gelir). Testte iki hata bulunup düzeltildi: başlangıçta zaten kesişen oyuncu ateş/iç mekan hacmine sayılmıyordu; kurulan eşya yere gömülü doğuyordu.

### 1.D Kayıt ve ölüm
Kurallar: GDD "Kayıt ve ölüm kuralları (karar)".
- [x] Kayıt altyapısı: `IBuzSaveable`, `UBuzSaveGame`, `UBuzSaveSubsystem` (tek yuva; oyuncu, envanter, giysi, ölçerler, saat/hava, dünya aktörleri)
- [x] Yerinde geri yükleme: kurulu eşyaları sil/yeniden kur, alınmış eşyaları kaldır, ateş ve pişirme durumunu geri getir
- [x] Kayıt noktaları: yanan sabit sobada F ile Kaydet; uyku sonunda otomatik kayıt; yeni oyunda ilk kayıt
- [x] Ölüm akışı: kararma, kısa bekleme, son kayda dönüş, girdinin geri gelmesi
- [x] Test: kaydet → durumu boz → yükle; ölüm döngüsü; kurulu gaz ocağı ve alınmış eşya kalıcılığı
- [x] PIE testi (Claude): ilk otomatik kayıt, F ile Kaydet, bozulan durumun tam geri yüklenmesi (envanter, giysi, ölçerler, konum, soba yakıtı/yanma, kurulu gaz ocağı yeniden kurulumu), kayıttan sonra alınan eşyanın geri gelmesi (iki tur), kayıttan önce alınanın gelmemesi, ölüm → kararma → son kayıt → girdi, uyku sonrası otomatik kayıt. Testte bulunup düzeltilen hata: kayıttan sonra yok edilen seviye eşyaları geri gelmiyordu (artık özgün kimlik etiketiyle yeniden doğuyor).

### 1.E Arayüz ve geri bildirim
Kararlar: WBP varlıkları (Monolith ui) + C++ taban sınıflar; HUD şimdilik yalnızca işlevsel (görsellik sanat geçişinde); oyuncu metni Türkçe String Table (`ST_UI`).
- [x] HUD (`WBP_Hud`): sol altta 4 çubuk, ekran altında etkileşim istemleri ([E] / [F]) ve basılı tutma çubuğu, ipucu metni
- [x] Tab ekranı (`WBP_InventoryScreen`): envanter ve giysi tek ekran, seçim, Kullan/Giy/Çıkar/Kur; ekran açıkken oyun akar
- [x] Eşik geri bildirimleri (basit sürüm): buzlanan kenar + soğuk mavi ton + titreme (ısı), açlık/susuzluk solması, yorgunlukta kararan kenarlar
- [x] İpucu zamanlayıcıları: 90 sn ve 3 dk, ilerleme (etkileşim/envanter/giysi değişimi) sayacı sıfırlar; ipucu metinleri yer tutucu
- [x] Türkçe String Table: tüm istemler, eşya adları ve arayüz metinleri
- [x] PIE testi (Claude): HUD değerleri/istemleri, basılı tutma çubuğu, Tab ekranı akışları (seç, giy, çıkar, ye, kur, şarj/yakıt satırları), Tab açma/kapama, açıkken zamanın akması, eşik seviyeleri ve toparlanma, ipucu 1 ve 2. Bulunup düzeltilenler: diskte olmayan E/F/Tab eşlemeleri (bkz. CLAUDE.md "Girdi varlıkları").
- [ ] Kullanıcı gözüyle görsel kontrol: HUD ve Tab ekranının görünümü (ekran görüntüsü UMG'yi yakalamıyor)

### 1.F Gri kutu test seviyesi
Seviye: `/Game/Buzuliyet/Maps/L_SurvivalProto` (varsayılan harita). Ölçü standardına uygun blokaj (30 cm duvar, 90x210 kapı, 250 cm kat).
- [x] Ev A (Araz'ın evi, 600x500): başlangıçta soğuk, soba (kayıt noktası), yatak, iç mekandaki kar pervazı, dolap eşyaları (mont, pantolon, eldiven, bere/bot), çakmak, odun, konserve, kap
- [x] Ev B (350 m doğuda, 400x400): soba (kayıt noktası), odun, konserve, kalın mont, gaz ocağı ve tüpler, rüzgar korumalı kapı girintisi
- [x] Aralarında açık arazi (yürüme ~2,5 m/s ile 140 sn): giysisiz/mont/tam set için farklı ısı kayıpları
- [x] Duman testi (Claude): başlangıç evin içinde (içeride -1,5/dk), eşyaları al ve giy (%64), sobayı yak (+20/dk), kar kabı + konserve pişirme, dışarıda tam set (-9/dk), ev B kapı girintisinde gaz ocağı kurma/yakma (oyuncu iç mekan sayılmıyor ama ısınıyor), ev B sobası, uzakta ölüm → ilk kayıt (ev A), dünyanın geri yüklenmesi
- [x] Testte bulunup düzeltilen hata: hacmin içinde doğan oyuncu "iç mekan" sayılmıyordu (overlap olayı kaçırıyordu); iç mekan ve ateş yarıçapı artık konum sorgusuyla belirleniyor

## Çıkış kriterleri

- [x] Gri kutu seviyede ısı döngüsü (giy → çık → üşü → ateşe dön → ısın) oynanabiliyor ve GDD'nin 5-8 dakikalık güvenli aralığını veriyor: tam set -9/dk ile 100→25 yaklaşık 8,3 dk, yalnız mont -18,75/dk ile yaklaşık 4 dk (GDD tablosuyla uyumlu; oranlar PIE'de doğrulandı).
- [x] Kayıt, ölüm ve devam akışı hatasız çalışıyor.
- [x] Tüm oranlar `DA_SurvivalSettings` ve eşya varlıklarından ayarlanıyor; kodda sabit yok.
- [ ] Kullanıcı onayı: gerçek klavye (E, F, Tab) ve HUD/Tab ekranı görünümü elle denenecek. Bu madde kullanıcıdadır; Faz 1 bunun ardından kapanır.

## Riskler

- Sistemler hikayenin önüne geçmemeli; "orta derinlik" ilkesi korunur, gereksiz mekanik eklenmez.

## Notlar

- 2026-10-08: Ertelenenler: nefes buharı (Niagara, sanat geçişi), mide guruldaması/titreme sesi (Faz 7), yorgunlukta mikro uyku (aralık GDD'de yok; Faz 9 cila turunda karar), ipucu metinlerinin son hali ve iç ses (Faz 7). Gamepad'de Tab ekranı gezinmesi ve odak (Faz 9).
- 2026-10-08: Kayıt geçici davranış: ana menü olmadığı için her oyun oturumu başında ilk kayıt yazılır ve eski kaydın üzerine yazar. Menü (Faz 9) "Devam"ı `UBuzSaveSubsystem::LoadGame()` ile bağlayacak. Geri yükleme yerinde yapılır (seviye yeniden yüklenmez); çok seviyeli yapıda (Faz 3 kararı) kayıt kimlikleri seviye bazlı genişletilmeli.
- 2026-10-08: Tasarım notu: ateş etkileşimi bağlama göre tek E tuşuyla yürür (öncelik: al, yak, pişir, odun ekle). Oyuncunun elinde pişirilecek eşya varken boş yuva varsa "odun ekle" bir sonraki adıma kalır; yuvalar dolunca ya da eşya bitince açılır.
- 2026-10-08: 1.B tamam. Varsayım: 4. giysi slotu "HatBoots" bere/botun birleşik tek slotu (GDD 4 slot ve %14 değerini böyle veriyor). Test eşyaları L_Sandbox'ta (`Pickup_*`), eşya varlıkları `Content/Buzuliyet/Survival/Items`.
- 2026-10-08: 1.A derlendi ve varlıklar kuruldu (`DA_SurvivalSettings`, test odası + `IndoorVolume_Test` L_Sandbox'ta). Test komutları: BuzDebug, BuzClothing, BuzNight, BuzStorm, BuzMeter, BuzSimSpeed, BuzFire.
