# Faz 4: Dikey Dilim (Araz'ın Evi ve İlk 10 Dakika)

**Amaç:** Oyunun kalite çıtasını belirleyen, uçtan uca cilalı ilk bölümü üretmek: uyanıştan aile evinin donmuş kapısına kadar.
**GDD referansı:** Hikaye akışı (2-4), İlk 10 dakika tablosu, Araz'ın evi, Aile yanılgısının kanıtları.
**Bağımlılık:** Faz 1, 2, 3.

## Görevler

- [x] Araz'ın evi iç mekanı: yatak odası, soba odası, giriş; foto-gerçekçi malzeme, ışık, dekor. Yapıldı (2026-11-30): yaşanmış ev dekoru Blender'da sıfırdan (`items_kit.py`: perde, duvar saati, askılık ve atkı, çaydanlık, masa eşyaları, battaniye, paspas, pencere kırağı; `import_items.py`), `Source_Art/Environment/Town/place_araz_decor.py` ile yerleştirilir (Town/ArazHouse/Decor; hepsi çarpışmasız); tavan nem lekeleri `M_DampStain` decal'ı; hafif dolgu ışığı `ABuzInteriorFill` (güneşi izler, gece söner). Ailenin gittiğini ima eden hiçbir şey konmadı. Açık: kullanıcı gözüyle onay, hedef PC'de dolgu şiddeti ayarı
- [x] Araz'ın evi dış cephesi ve sokak (kapıda ailenin donmuş el izleri). Yapıldı (2026-11-30): ön cephede ve alın duvarlarında kar yığınları, saçak ve sundurma kenarında buz saçakları, caddenin ilk ~60 m'sinde iki yanda kar bankları (`SM_Item_SnowDrift*`, `SM_Item_SnowBank`, `SM_Item_Icicles`; `Source_Art/Environment/Town/place_araz_exterior.py`, Town/ArazHouse/Exterior, çarpışmasız). Açık: kullanıcı gözüyle onay (gündüz, gece, fırtına)
- [x] Uyanış sekansı: radyo sesi, nefes buharı, ilk iç ses, ısı düşüşü. Yapıldı: karartmadan açılma (3,5 sn), Yayın 1 + "Herkes nerede?" + ilk üşüme satırı, `UBuzBreathComponent` nefes bulutları (dışarıda güçlü, evde hafif, ateş yanında yok; 2026-11-25'ten beri yumuşak buhar kartları). Isı 85'ten başlar (karar 2026-11-25, `DA_SurvivalSettings.StartHeat`). Açık: iç mekân karanlığının gözle kontrolü
- [x] Dolaptan giysi, el radyosu alma (radyo olmadan çıkış engeli). `DA_Item_Radio` + `SM_I_HandRadio`, yatak odasındaki sandığın ucunda; donmuş kapı radyo ister (`RequiredItem`), yoksa `Radio_Missing` iç sesi (2026-11-25 PIE'de doğrulandı)
- [x] Soba yakma, kar eritme, konserve ısıtma akışı (FPS kolları animasyonlarıyla). Yapıldı (2026-11-29): kol yerine yalnızca eşya görünür (GDD kararı); `UBuzFPArmsComponent` + `DA_FPArms`, görünmeyen kol iskeleti `Source_Art/Characters/Arms` (`fp_arms.py`, `fp_arms_anims.py`, `import_fp_arms.py`, `setup_fp_arms.py`) 6 hareketi oynar, eşya `prop_r/l` kemiğinde. Etkileşimler `GetArmsRequest` ile hangi hareketi istediğini söyler. PIE'de doğrulandı: eşya alma zinciri, radyo tutma döngüsü, dökme pozu. Radyo (2026-11-30): iskeletten ayrıldı, yayın boyunca sol alt kenarda düz ve önü dönük durur, aşağıdan kayarak girer/çıkar (`DA_FPArms.RadioHeldTransform`). Açık: ateş yakma, içme, yatağa yatma tam akışta kullanıcı gözüyle
- [x] Araz'ın kapısının buzla sıkışması: sıcak su dökme ve kapı açılışı. Yapıldı: `ABuzFrozenDoor` (kapı kenarında buz şeritleri, radyo yoksa "Radyoyu almadan…", suyu yoksa "Bu kapı neden açılmıyor?", sıcak su kabı 2,5 sn basılı tutulunca dökülür, buz 4 sn'de erir, kapı açılır, Yayın 2 çalar); PIE'de zincir doğrulandı. Açık: basılı tutma ve görsel kullanıcı gözüyle
- [x] Dışarı çıkış anı: donmuş kasaba, ayak izleri (meydan → aile evi), ısı baskısı başlar. Yapıldı (`place_exit_scene.py`): Araz'ın kapısında ve yanındaki duvarda 8 donmuş el izi, kapıdan meydana ve aile evi kapısına ~630 net bot izi (`T_Handprint`, `T_Footprint`, `M_Marks`). Açık: gözle kontrol (boyut, görünürlük)
- [x] Meydan ve aile evine giden yolun ilk cilalı geçişi; meydandaki çay ocağı sobası (ara sığınak ve kayıt noktası). Yapıldı (2026-12-01): ateş görünümü (titreyen, sallanan alev ışığı, yakıt azalınca sönme, soba mika penceresinde parlama; `ABuzFireSource`, `M_FireGlow`), ev ile aile evi arasındaki yolun iki yanında kar bankları, bank/lamba/direk diplerinde kar (`place_route_snow.py`, Town/RouteSnow). Açık: kullanıcı gözüyle onay (gündüz, gece, fırtına) Yapıldı: çay ocağına soba (`SM_I_Stove`) + `ABuzFireSource` kayıt noktası + 6 odun; odun ekle, yak, kaydet akışı PIE'de çalıştı. Açık: yolun cilalı geçişi, yanma görünümü
- [x] Yayın 1 (uyanış) ve Yayın 2 (evden ilk çıkış) ile iç ses satırları, yer tutucu sesle (Faz 7'de son hali). Yapıldı: `UBuzNarrationComponent` + `DT_VoiceLines` + HUD `SubtitleText` + üretilen cızırtı `SW_RadioStatic` (`Source_Art/Audio/make_radio_static.py`); Yayın 1 + "Herkes nerede?" + ilk üşüme PIE'de sırayla çalıştı, oynanan satırlar kayda girer. Yayın 2 kapı buzu eriyip açılınca çalar (`LinesAfterOpen`, 2026-11-25 PIE'de doğrulandı). Satır metinleri 2026-11-25'te onaylandı; ses kaydı Faz 7'de
- [x] Aile evi dış cephesi: donmuş kapı, pencerede yanan gaz lambası. Yapıldı: kapı `ABuzFrozenDoor` (sıcak suyla açılmaz; deneyince "Bu buz sıcak suyla çözülmez…" taslak iç ses); eritme Faz 5'te (market gaz ocağı). Lamba önceden vardı
- [x] 10 dakikalık tempo testi (evden kapıya): zincir PIE'de uçtan uca çalıştı, otomatik süreler ölçüldü, GDD tablosuyla karşılaştırıldı; ayrıntı `Docs/Tempo/Tempo-ve-Kalite-2026-11-24.md`. Açık karar: ısı düşüşü görünmüyor (ilk 3 dk'da 100 → 98); ilk kez oynayan sürüsü gerçek oyuncu testine kalır
- [x] Teknik kalite çıtası belgesi: poligon bütçesi, doku çözünürlüğü, ışık yaklaşımı yazıldı (`Docs/Tempo/Tempo-ve-Kalite-2026-11-24.md` bölüm 2), özeti CLAUDE.md'de
- [ ] Öğretimin ekran yazısı olmadan çalıştığının doğrulanması (iç ses, çevre, doğal engel) (Ertelendi, kullanıcı onayıyla 2026-12-01: gerçek oyuncu testi Faz 9 oyun testinde yapılır)

## UI elden geçirme (2026-11-24, kullanıcı isteği)

Menüler Faz 9'dan buraya çekildi. Görsel dil "buz ve kor" (GDD "Arayüz ve geri bildirim"); stil `DA_UIStyle`, betikler `Source_Art/UI/`.

- [x] Temeller: Oswald + Barlow yazı tipleri (OFL), 37 game-icons.net simgesi (CC BY 3.0, Blender'da 256 px'e basıldı, `make_icons.py`), UI malzemeleri (`M_UI_Ring`, `M_UI_Scrim`, `M_UI_SideShade`, `M_PP_Frost`), eşya simgeleri ve taslak açıklamaları (`setup_ui_style.py`)
- [x] HUD: bağlama duyarlı simgeli halkalar, ısı oku, nokta nişangâh + tuş kapaklı istem + basılı tutma halkası, altyazı şeridi (radyo simgesi, iç ses italik), kayıt bildirimi, uyku reddi iç sesi, ekran kenarı buzlanması
- [x] Envanter: bulanık arka plan, siluetli giysi yuvaları, simgeli çanta yuvaları (yığın, şarj şeridi), ayrıntı paneli ve tuş ipuçlu eylem butonu, klavye gezinmesi
- [x] Ana menü (`L_MainMenu`, kasabayı akışla yükler, gece kamerası), duraklatma (`IA_Pause`: Esc, gamepad Menü), ayarlar (`UBuzGameUserSettings`); Devam/Yeni oyun akışı (`UBuzGameInstance`); `GameDefaultMap` = `L_MainMenu`. PIE'de duraklat → ayarlar → kalıcılık → ana menü → devam zinciri doğrulandı
- [x] Kullanıcı gözüyle onay (gündüz, gece, fırtına; kar beyazı ve karanlık zeminde okunurluk)
- [x] Taslak metinlerin onayı: eşya açıklamaları, slogan "BİR GECEDE DONAN DÜNYA", menü etiketleri, taslak iç ses satırları (2026-11-25, GDD "Metin taslakları")
- [ ] Not okuma arayüzü stil şablonu (içerik Faz 7) (Faz 7'ye devredildi)
- [ ] Ses ayarı kategorileri (müzik/efekt/diyalog) ses sistemi gelince (Faz 7'ye devredildi, ses sistemi gelince)

## Eşya modelleri ve oynanış hataları (2026-11-24, kullanıcı geri bildirimi)

- [x] Gri kutular modellendi (`Source_Art/Environment/Items/items_kit.py` → `import_items.py`, `/Game/Buzuliyet/Environment/Items/SM_Item_*`, `MI_I_*`): silindir soba (boru 2,6 m tavana), odun demeti, çakmak, konserve (kapalı/açık), emaye kap (boş/karlı/sulu), katlanmış mont ve pantolon, yün eldiven, bot ve bere, kamp gaz ocağı, gaz kartuşu, pervaz karı. Eşyalar görünüşünü `DA_Item_*.WorldMesh`'ten alır; soba/yatak/kar pervazı `place_araz_house.py` ve `place_exit_scene.py` ile gerçek mesh'e geçti (yatak `SM_I_Bed`), `BP_GasStove` gaz ocağı mesh'i. Çay ocağındaki dekor sobası kaldırıldı (gerçek soba orada)
- [x] El radyosu küçüktü: `ABuzPickupActor` küp için verilen 0,3 ölçeği gerçek mesh'e de uyguluyordu (radyo 8 cm); gerçek mesh gelince ölçek 1
- [x] Araz'ın kapısından geçilemiyordu: kapıdaki donmuş el izleri `BlockAll` çarpışmalı düzlemlerdi ve kapı açılınca boşlukta asılı kalıyordu; çarpışmasız yapıldı, kanattaki izler kanada bağlandı (yerleri de düzeltildi: kapı izleri duvarda, duvar izleri boşluktaydı). Erime sonrası geçiş PIE'de doğrulandı
- [x] Ana menüden oyuna geçince tuşlar çalışmıyordu: menünün UI-only girdi modu yeni haritaya taşınıyordu; `ABuzuliyetPlayerController::BeginPlay` girdiyi oyuna verir. Açık: klavyeyle gerçek deneme kullanıcı gözüyle (enjeksiyon odağı atlar)
- [x] Kar yağmıyordu (2026-11-25): `NS_Snow` bütün taneleri tek noktada doğuruyordu (oyuncunun tepesinde beyaz kapsül); Niagara konum modülleri ne yapılsa dağıtmadı. Yerine malzemeyle sürülen kar hacmi: `SM_SnowVolume` (12.000 kart, `Source_Art/Weather/snow_volume.py`) + `M_Snowfall` (`make_snow_material.py`), `ABuzWeatherActor` yoğunluğu ve sürüklenmeyi fırtınadan alır, içeride söndürür. Sakin, fırtına ve iç mekân PIE'de doğrulandı
- [x] Kamera efektleri oynanışı engelliyordu (2026-11-25): şiddetler `DA_SurvivalSettings`'e taşındı ve hafifletildi (GDD sayısal tablo), buzlanma `DA_UIStyle` 0,55. Her şey 5'teyken yol görünüyor (PIE)
- [x] Nefes buharı (2026-11-25): yer tutucu küreler yerine kameraya dönük yumuşak buhar kartları (`UBuzBreathComponent`, her nefeste 3 kart, dönerek büyür ve söner; `M_BreathPuff` gürültülü, yüzeyde ve objektifte solar, `Source_Art/Survival/make_breath_material.py`). Kullanıcı gözüyle onaylandı
- [x] Kapı buz şeritleri modellendi (2026-11-25): `SM_DoorIce_Edge` (kilit aralığında yumrulu kabuk, akıntılar, küçük saçaklar) ve `SM_DoorIce_Sill` (eşikte topaklı sırt), `Source_Art/Environment/Barriers/door_ice.py`; kırağı beyazı `MI_DoorIce` (`make_door_ice_material.py`), çünkü `M_Ice` kapı gölgesinde koyu bir boru gibi kayboluyordu. `ABuzFrozenDoor` mesh'leri çalışma anında yükler (yoksa küpe döner), erime aynı. PIE'de görünüm ve erime doğrulandı
- [x] Araçlar yeniden modellendi (2026-11-30, kullanıcı isteği: oyuncak gibi duruyordu): binek, pikap, dolmuş ve traktör gerçek gövde çizgileri, tekerlek yuvaları, iç mekân, farlar, tamponlar ve lastik/jant detayıyla (`vehicles_kit.py`); araç başına boya (`make_vehicle_paints.py`); sokaktaki ve atölyedeki örnekler PIE'de görüldü. Açık: kullanıcı gözüyle onay
- [ ] Kalan gri kutu: çıkış buz duvarı (finalde) (Finale devredildi)

## Faz 3'ten devredilenler

- [x] Kaya ve ağaç kiti (kar kaplı), kasaba çevresi için (orman, kayalar, çıplak meydan ağaçları; `Source_Art/Environment/Nature`)
- [x] Terk edilmiş araçlar ve sığınak noktaları: araçlar sokaklara dağıtıldı; yol boyunca 4 otobüs durağı (odun yığını, varil, DURAK tabelası) + meydandaki durak `place_shelters.py` ile yerleştirildi. Yalnızca görsel; ısınma/ateş işlevi Faz 4'te
- [x] Türkçe tabela seti (ilk dilim): `ABuzSign` + `ST_UI` `Sign_*` anahtarları (BAKKAL, SAĞLIK OCAĞI, TAMİRHANE, ÇAY OCAĞI). Motor yazı yazısı bileşeni Ğ/İ harflerini çizmediği için yazılar Blender'da Arial Bold ile şeffaf PNG'ye basılıyor (`Source_Art/Environment/Signs/render_signs.py`, `signs.json` ST_UI'dan dışa aktarılır); PIE'de okunuyor ve ters değil. Sokak/durak/tehlike tabelaları ve bina cephe detayları sonra.
- [x] Kapı kanadı yerleştirme ve açılma mantığı: `ABuzDoor` (menteşe, E ile açılır, açana göre ters yöne döner, `bLocked` ile kilit, kayıtlı), `place_doors.py` ile 129 kanat (tekli/çift) bina kapılarına asıldı; etiketler `ST_UI` (DoorOpen, DoorClose, DoorLocked). Kapalı kapı oyuncuyu durduruyor, açıkken geçiliyor (PIE'de doğrulandı). Donmuş/anahtarlı kapı bulmacaları bölge fazlarında `SetLocked` ile sürülecek.
- [ ] İnce (15 cm) iç duvar parçası (kapı gövdeleri için gerekmedi, iç bölmeler şimdilik 15 cm kutu) (Gerekirse sonra; kapatmayı engellemez)
- [x] Bina içi eşyalar: 17 bina tipinin tamamı `furnish_interiors.py` ile döşendi (`Source_Art/Environment/Interiors`, 34 parça `SM_I_*`; ev, market, sağlık ocağı, tamirhane, çay ocağı, cami halıları, baraka, apartman katları). Araz'ın evinde işlevsel nesneler tezgâh ve sandığın üstüne taşındı. Parçalar kar tepkisi kapalı `MI_I_*` malzemeleriyle gelir; atölyenin beton zemini kar aldığı için üstüne `FloorSlab` serilir
- [x] Aile evi penceresinde gaz lambası (`place_family_lamp.py`): sıcak, hafif titreyen ışık (ışık fonksiyonu malzemesi `M_LF_Flicker`). Kapı ve içerik Faz 4'te
- [x] Arazi çarpışması düzeltildi: `SM_Terrain_Town` Nanite açıkken çarpışma kaba yedek ağdan geliyor ve görünen araziden ±0,5 m sapıyordu (binaların yarısında zemin arazinin altında kalıyordu). Nanite kapatıldı; çarpışma yükseklik dosyasıyla birebir. Sağlık ocağı +0,38 m, tamirhane +0,15 m yükseltildi (yol ucu ve eğim)
- [x] Yürüme süreleri kararı: ölçülen süreler kabul edildi, GDD tablosu güncellendi
- [x] Gündüz/gece/donmuş kasaba görünümünün kullanıcı gözüyle onayı
- [x] Buz engelleri gerçekten kapatıyor (2026-11-17): havza kenarı ve iki geçit dik kaya duvarı oldu; atölye yolu ve çıkış 16 m'lik boşluklardan geçer, engeller boşluğu doldurur (atölye engeli Blender'da üretilen `SM_IceBarrier_Road`, çıkış duvarı gri-kutu M_Ice). Çıkış duvarının nihai modeli finalde üretilecek; kaya duvarları ~10.000 çarpışmasız kaya parçasıyla kaplandı (`place_cliff_rocks.py`), atölye binası yoldan 9 m doğuya ve 8 m güneye çekildi, kaya şeridi güneye kaydırıldı (üç bina kayaların içinde kalıyordu) (kapı artık yol kenarında, ön avlu açık); görsel onay açık.
- [x] Hedef donanımda iç mekân aydınlatma ve performans ölçümü (2026-11-17 performans kısmı yapıldı: tüm ölçülen noktalar 60 FPS üstü, VRAM %92, ayrıntı `Docs/Perf/Perf-2026-11-17.md`; açık: iç mekân aydınlatmasının gözle kontrolü, atölye ve pazar içi ölçümü) (geliştirme makinesinde iç mekânlar öğlen bile karanlık: düşük ölçeklenebilirlik + yazılım Lumen; karar: hedef PC'de ölç)

## Çıkış kriterleri

- Yeni bir oyuncu hiçbir ekran yazısı olmadan ilk 10 dakikayı tamamlayıp aile evi kapısına ulaşabiliyor.
- Görsel kalite hedef kalitede ve hedef donanımda kabul edilebilir kare hızında.
- Kullanıcı dikey dilimi onaylar; sonraki bölgeler bu kaliteye göre üretilir.

## Riskler

- Çıta çok yüksek tutulursa tüm proje yetişemez; dikey dilim "ulaşılabilir en iyi", "ideal en iyi" değildir.

## Notlar

- **Faz 4 kapandı (2026-12-01, kullanıcı onayı):** Dikey dilim (Araz'ın evi, çıkış, meydan ve aile evi yolu) kullanıcı tarafından onaylandı. Hedef donanım (RTX 3070 Ti, 1080p Epic) ölçümü: en düşük 96,5 FPS, hitch yok (`Docs/Perf/Perf-2026-12-01.md`). Açık bırakılanlar sonraki fazlara bağlandı: ekran yazısız öğretimin gerçek oyuncu testi (Faz 9), not arayüzü ve ses kategorileri (Faz 7), çıkış buz duvarı nihai modeli (final), gündüz dolgu ışığı 700-900 lm denemesi ve pazar/atölye iç ışığının gözle kontrolü (isteğe bağlı cila).

-

## Harita çalışması: durum notu (2026-10-17, oturum arası)

Kullanıcı "AAA kalitesinde harita" istedi; kasaba `L_Town` baştan kuruldu. **Commit atılmadı** (kullanıcı isterse). Yapılanlar:
- Dokular: `Source_Art/Textures/gen_textures.py` (Blender'da numpy ile üretilen taş, sıva, ahşap, metal/kiremit çatı, kar, kaya, zemin, yol, beton PBR setleri) -> `/Game/Buzuliyet/Environment/Textures/`. `M_Surface` (dokulu ana malzeme, kar/buz MPC'ye bağlı) ve `MI_S_*` örnekleri.
- Binalar: `Source_Art/Environment/Buildings/` (building_lib.py + build_buildings.py + archetypes_more.py): 17 bina (5 kulübe, 3 iki katlı, 2 apartman, dükkan, hastane, tamirhane, çay ocağı, 2 kulübe/ahır, cami) iç mekanlı ve ince duvarlı, `meta.json` ile kapı konumu.
- Kasaba planı: `Source_Art/Environment/Town/layout.py` -> `layout.json` (eğri sokaklar, meydan, dere, 138 bina), `build_terrain3.py` (Blender: havza + dağlar + uzak dağlar + dere buzu; son sürüm), `place_town.py`, `place_nature.py` (editörde çalışır). `L_Town` yerleştirilmiş: bina, arazi, uzak dağ, ladin/çınar/kaya (HISM, `ABuzInstanceActor`), hava aktörleri.
- Hava tablosu (DT_Weather) parlaklaştırıldı.
- Props (2026-10-17): 18 FBX Unreal'a alındı (`/Game/Buzuliyet/Environment/Props/`), `place_props.py` ile yerleştirildi: direk/lamba, meydanda çeşme-anıt-bank-otobüs durağı, terk edilmiş araçlar (çıkış yolunda araç sıkışıklığı), yard çit/odun/varil, su kulesi.
- Araz'ın evi: `place_araz_house.py` ile yeni bina içinde soba (kayıt noktası), yatak, kar pervazı, dolap eşyaları ve iki dolgu ışığı; oyuncu yatak odası kapısında doğuyor. Cam yarı saydam.
- `L_Town` artık varsayılan harita (`DefaultEngine.ini`). `_Test` haritaları temizlendi.
- Yürüme testi (PIE, `walk_test_town.py`): süreler GDD'de güncellendi. Arabalar yol kenarında; dere donmuş ve yürünebilir (köprü yok).
- Kalan: kapı kanatları ve açılma mantığı, tabela seti, bina içi eşya (ev, market, hastane, tamirhane, aile evi), Ev B (eski prototip) yerine aile evinde soba/gaz ocağı yerleşimi, hava/ışık/gece görünümünün kullanıcı gözüyle onayı, süre-GDD uyumu kararı, performans profili (14.500 ağaç + Nanite), eski `L_SurvivalProto` (prototip haritası) saklanıyor.
