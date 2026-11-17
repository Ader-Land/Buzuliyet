# Faz 4: Dikey Dilim (Araz'ın Evi ve İlk 10 Dakika)

**Amaç:** Oyunun kalite çıtasını belirleyen, uçtan uca cilalı ilk bölümü üretmek: uyanıştan aile evinin donmuş kapısına kadar.
**GDD referansı:** Hikaye akışı (2-4), İlk 10 dakika tablosu, Araz'ın evi, Aile yanılgısının kanıtları.
**Bağımlılık:** Faz 1, 2, 3.

## Görevler

- [ ] Araz'ın evi iç mekanı: yatak odası, soba odası, giriş; foto-gerçekçi malzeme, ışık, dekor
- [ ] Araz'ın evi dış cephesi ve sokak (kapıda ailenin donmuş el izleri)
- [ ] Uyanış sekansı: radyo sesi, nefes buharı, ilk iç ses, ısı düşüşü. Yapıldı: karartmadan açılma (3,5 sn), Yayın 1 + "Herkes nerede?" + ilk üşüme satırı, `UBuzBreathComponent` nefes bulutları (dışarıda güçlü, evde hafif, ateş yanında yok; yer tutucu küre görünümü, Niagara sürümü efekt turunda). Açık: gözle kontrol (nefes bulutu ve iç mekân karanlığı), ısı düşüşü ayarı tempo testinde
- [ ] Dolaptan giysi, el radyosu alma (radyo olmadan çıkış engeli). Yapıldı: `DA_Item_Radio` + `SM_I_HandRadio`, yatak odasındaki sandığın ucunda (E ile alınır, PIE'de doğrulandı). Açık: radyo olmadan çıkış engeli (kapı adımında, `Voice_Radio_Missing`)
- [ ] Soba yakma, kar eritme, konserve ısıtma akışı (FPS kolları animasyonlarıyla)
- [ ] Araz'ın kapısının buzla sıkışması: sıcak su dökme ve kapı açılışı. Yapıldı: `ABuzFrozenDoor` (kapı kenarında buz şeritleri, radyo yoksa "Radyoyu almadan…", suyu yoksa "Bu kapı neden açılmıyor?", sıcak su kabı 2,5 sn basılı tutulunca dökülür, buz 4 sn'de erir, kapı açılır, Yayın 2 çalar); PIE'de zincir doğrulandı. Açık: basılı tutma ve görsel kullanıcı gözüyle
- [ ] Dışarı çıkış anı: donmuş kasaba, ayak izleri (meydan → aile evi), ısı baskısı başlar. Yapıldı (`place_exit_scene.py`): Araz'ın kapısında ve yanındaki duvarda 8 donmuş el izi, kapıdan meydana ve aile evi kapısına ~630 net bot izi (`T_Handprint`, `T_Footprint`, `M_Marks`). Açık: gözle kontrol (boyut, görünürlük)
- [ ] Meydan ve aile evine giden yolun ilk cilalı geçişi; meydandaki çay ocağı sobası (ara sığınak ve kayıt noktası). Yapıldı: çay ocağına soba (`SM_I_Stove`) + `ABuzFireSource` kayıt noktası + 6 odun; odun ekle, yak, kaydet akışı PIE'de çalıştı. Açık: yolun cilalı geçişi, yanma görünümü
- [ ] Yayın 1 (uyanış) ve Yayın 2 (evden ilk çıkış) ile iç ses satırları, yer tutucu sesle (Faz 7'de son hali). Yapıldı: `UBuzNarrationComponent` + `DT_VoiceLines` + HUD `SubtitleText` + üretilen cızırtı `SW_RadioStatic` (`Source_Art/Audio/make_radio_static.py`); Yayın 1 + "Herkes nerede?" + ilk üşüme PIE'de sırayla çalıştı, oynanan satırlar kayda girer. Açık: Yayın 2 tetikleyicisi (dış kapı), satır metinleri taslak (kullanıcı onayı)
- [ ] Aile evi dış cephesi: donmuş kapı, pencerede yanan gaz lambası. Yapıldı: kapı `ABuzFrozenDoor` (sıcak suyla açılmaz; deneyince "Bu buz sıcak suyla çözülmez…" taslak iç ses); eritme Faz 5'te (market gaz ocağı). Lamba önceden vardı
- [ ] 10 dakikalık tempo testi; tablodaki zamanlarla karşılaştırma ve ayar
- [ ] Teknik kalite çıtası belgesi: poly bütçesi, doku çözünürlüğü, ışık yaklaşımı (CLAUDE.md'ye özetlenir)
- [ ] Öğretimin ekran yazısı olmadan çalıştığının doğrulanması (iç ses, çevre, doğal engel)

## Faz 3'ten devredilenler

- [x] Kaya ve ağaç kiti (kar kaplı), kasaba çevresi için (orman, kayalar, çıplak meydan ağaçları; `Source_Art/Environment/Nature`)
- [x] Terk edilmiş araçlar ve sığınak noktaları: araçlar sokaklara dağıtıldı; yol boyunca 4 otobüs durağı (odun yığını, varil, DURAK tabelası) + meydandaki durak `place_shelters.py` ile yerleştirildi. Yalnızca görsel; ısınma/ateş işlevi Faz 4'te
- [x] Türkçe tabela seti (ilk dilim): `ABuzSign` + `ST_UI` `Sign_*` anahtarları (BAKKAL, SAĞLIK OCAĞI, TAMİRHANE, ÇAY OCAĞI). Motor yazı yazısı bileşeni Ğ/İ harflerini çizmediği için yazılar Blender'da Arial Bold ile şeffaf PNG'ye basılıyor (`Source_Art/Environment/Signs/render_signs.py`, `signs.json` ST_UI'dan dışa aktarılır); PIE'de okunuyor ve ters değil. Sokak/durak/tehlike tabelaları ve bina cephe detayları sonra.
- [x] Kapı kanadı yerleştirme ve açılma mantığı: `ABuzDoor` (menteşe, E ile açılır, açana göre ters yöne döner, `bLocked` ile kilit, kayıtlı), `place_doors.py` ile 129 kanat (tekli/çift) bina kapılarına asıldı; etiketler `ST_UI` (DoorOpen, DoorClose, DoorLocked). Kapalı kapı oyuncuyu durduruyor, açıkken geçiliyor (PIE'de doğrulandı). Donmuş/anahtarlı kapı bulmacaları bölge fazlarında `SetLocked` ile sürülecek.
- [ ] İnce (15 cm) iç duvar parçası (kapı gövdeleri için gerekmedi, iç bölmeler şimdilik 15 cm kutu)
- [x] Bina içi eşyalar: 17 bina tipinin tamamı `furnish_interiors.py` ile döşendi (`Source_Art/Environment/Interiors`, 34 parça `SM_I_*`; ev, market, sağlık ocağı, tamirhane, çay ocağı, cami halıları, baraka, apartman katları). Araz'ın evinde işlevsel nesneler tezgâh ve sandığın üstüne taşındı. Parçalar kar tepkisi kapalı `MI_I_*` malzemeleriyle gelir; atölyenin beton zemini kar aldığı için üstüne `FloorSlab` serilir
- [x] Aile evi penceresinde gaz lambası (`place_family_lamp.py`): sıcak, hafif titreyen ışık (ışık fonksiyonu malzemesi `M_LF_Flicker`). Kapı ve içerik Faz 4'te
- [x] Arazi çarpışması düzeltildi: `SM_Terrain_Town` Nanite açıkken çarpışma kaba yedek ağdan geliyor ve görünen araziden ±0,5 m sapıyordu (binaların yarısında zemin arazinin altında kalıyordu). Nanite kapatıldı; çarpışma yükseklik dosyasıyla birebir. Sağlık ocağı +0,38 m, tamirhane +0,15 m yükseltildi (yol ucu ve eğim)
- [x] Yürüme süreleri kararı: ölçülen süreler kabul edildi, GDD tablosu güncellendi
- [ ] Gündüz/gece/donmuş kasaba görünümünün kullanıcı gözüyle onayı
- [x] Buz engelleri gerçekten kapatıyor (2026-11-17): havza kenarı ve iki geçit dik kaya duvarı oldu; atölye yolu ve çıkış 16 m'lik boşluklardan geçer, engeller boşluğu doldurur (atölye engeli Blender'da üretilen `SM_IceBarrier_Road`, çıkış duvarı gri-kutu M_Ice). Çıkış duvarının nihai modeli finalde üretilecek; kaya duvarları ~10.000 çarpışmasız kaya parçasıyla kaplandı (`place_cliff_rocks.py`), atölye binası yoldan 9 m doğuya ve 8 m güneye çekildi, kaya şeridi güneye kaydırıldı (üç bina kayaların içinde kalıyordu) (kapı artık yol kenarında, ön avlu açık); görsel onay açık.
- [ ] Hedef donanımda iç mekân aydınlatma ve performans ölçümü (2026-11-17 performans kısmı yapıldı: tüm ölçülen noktalar 60 FPS üstü, VRAM %92, ayrıntı `Docs/Perf/Perf-2026-11-17.md`; açık: iç mekân aydınlatmasının gözle kontrolü, atölye ve pazar içi ölçümü) (geliştirme makinesinde iç mekânlar öğlen bile karanlık: düşük ölçeklenebilirlik + yazılım Lumen; karar: hedef PC'de ölç)

## Çıkış kriterleri

- Yeni bir oyuncu hiçbir ekran yazısı olmadan ilk 10 dakikayı tamamlayıp aile evi kapısına ulaşabiliyor.
- Görsel kalite hedef kalitede ve hedef donanımda kabul edilebilir kare hızında.
- Kullanıcı dikey dilimi onaylar; sonraki bölgeler bu kaliteye göre üretilir.

## Riskler

- Çıta çok yüksek tutulursa tüm proje yetişemez; dikey dilim "ulaşılabilir en iyi", "ideal en iyi" değildir.

## Notlar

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
