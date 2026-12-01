# Buzuliyet: Proje Kuralları

Birinci şahıs, foto-gerçekçi bir hayatta kalma ve iklim farkındalığı oyunu (Unreal Engine 5.7, Windows PC, Steam). Bu dosya Claude'un projede nasıl çalışacağını belirler.

## 1. Bilgi kaynakları ve öncelik

1. **GDD merkez bilgi kaynağıdır:** [`Buzuliyet Oyun Tasarım Dokümanı (GDD).md`](Buzuliyet%20Oyun%20Tasarım%20Dokümanı%20%28GDD%29.md). Tasarım, hikaye, sayısal değer ve kapsam kararları orada yaşar.
2. **Faz planı:** [`Docs/Fazlar/README.md`](Docs/Fazlar/README.md) ve `Faz-XX-*.md` dosyaları üretim sırasını verir. GDD'yi çoğaltmaz.
3. Bir iş için önce GDD'nin ilgili bölümünü, sonra ilgili faz dosyasını oku. Çelişki varsa **GDD kazanır**; çelişkiyi kullanıcıya bildir.
4. GDD'de olmayan bir tasarım kararı gerekiyorsa uydurma; kullanıcıya sor, karar verilince GDD'ye işle.
5. Prototipte ayarlanan sayısal değerler önce GDD'ye (Sayısal başlangıç değerleri) işlenir, sonra kodda/veri varlığında kullanılır.
6. Kullanıcı açık talimatı bu dosyadan önce gelir.

## 2. Dil

- Kullanıcıyla tüm iletişim, durum notları ve belge metinleri **Türkçe**.
- Oyun içi metin (altyazı, arayüz, replik) Türkçe; kasaba adı hiçbir yerde verilmez.
- **Kodla ilgili her şey tamamen İngilizce:** değişken, fonksiyon, sınıf, enum, event dispatcher ve Blueprint düğüm/değişken adları, dosya ve varlık adları, kod ve Blueprint yorumları, log/hata mesajları, Data Table sütun ve satır adları, gameplay tag'leri, commit mesajları. Türkçe karakter ya da Türkçe sözcük karışımı (`HeatOlcer`, `kapiAc` gibi) kullanılmaz.
- Yorumlar yalnızca "neden" için yazılır.
- Türkçe yalnızca oyuncunun gördüğü/duyduğu metinde bulunur (altyazı, arayüz, replik, not metni). Bu metinler kodun içine gömülmez; yerelleştirilebilir `Text` / String Table olarak tutulur ve anahtar adları İngilizcedir.

## 3. Tasarım değişmezleri (GDD'den, kısa hatırlatma)

Ayrıntı için GDD; burada yalnızca asla çiğnenmeyecek ilkeler:

- **Düşman yok.** Tehdit doğanın kendisidir (ısı, açlık, susuzluk, yorgunluk, fırtına, gece).
- **Kapılar merkezi motif.** Her bölgenin kendi fiziksel kapı problemi vardır.
- **Twist koruması:** Boş ev sahnesine kadar hiçbir ses, metin, sinematik ya da çevre ipucu ailenin gittiğini açık etmez. Açılış sinematiği Araz'ın uykuya dalışıyla biter.
- **Ekran yazısıyla öğretim yok.** Öğretim iç ses, çevre ve doğal engellerle yapılır; ipucu sistemi harita ya da hedef işaretçisi göstermez.
- **Kapsam ilkesi:** Önce bitmiş, cilalı 1-2 saatlik deneyim. Ekstra içerik sonraki sürüme kalır; yeni sistem/içerik eklemeden önce kullanıcıya sor.
- **Sosyal farkındalık amacı vazgeçilmezdir.** Bilgi ders gibi değil hikayenin parçası olarak verilir.

## 4. Bilimsel içerik kuralları

- Radyo, epilog ve "gerçek ve kurgu" ekranındaki her olgusal cümle bir kaynağa (IPCC AR6, SROCC vb.) bağlıdır. Kaynağı olmayan olgusal cümle yazma.
- Belirsiz şeyler "bilim insanlarına göre", "araştırmalar gösteriyor" gibi ifadelerle verilir; bilim insanları arasındaki tartışma gizlenmez.
- Tek gecede dünyayı kaplayan buzul çağının **kurgu** olduğu oyuncuya açıkça söylenir; kurguyu gerçekmiş gibi sunma.
- Kaynak künyeleri ve bağlantılar yayın öncesi yeniden doğrulanır (Faz 9).

## 5. Çalışma biçimi

- Bir faza başlarken faz dosyasını oku; görev bitince `- [x]` işaretle ve gerekirse "Notlar"a tarihli kısa satır ekle.
- Faz çıkış kriterleri sağlanmadan sonraki faza geçme (kullanıcı onayı istisnadır). Kapsamı faz dosyasına eklemek/çıkarmak kullanıcıya sorulur.
- Büyük ya da geri alınması zor işlerde (varlık silme, toplu yeniden adlandırma, seviye yeniden yapılandırma) önce plan sun.
- Yalnızca istenen işi yap; ilgisiz refactor ve "ekstra özellik" yok.
- Tamamlandı demeden önce doğrula: editörde çalıştır, log/derleme hatalarına bak, Blender varlığında sınır kutusunu kontrol et. Doğrulanmamış işi "bitti" diye raporlama.
- Test için oluşturulan geçici içerik `Content/_Test` altına konur ve iş bitince temizlenir. (2026-09-30 Door varlığı yalnızca testtir.)
- Git işlemlerini (init, commit, push) yalnızca kullanıcı isterse ya da onaylarsa yap; Faz 0'daki depo kurulumu da onayla yapılır.

## 6. Unreal Engine kuralları

- Motor: **UE 5.7**. Kod tabanı **hibrit**: sistemler (ölçer, envanter, kayıt, hava, etkileşim) C++ çekirdek olarak `Source/Buzuliyet/<Alan>/` altında yazılır; ayarlama, bölge mantığı ve içerik Blueprint'te (C++ sınıflarından türeyen `BP_` sınıfları) yapılır. Modül adı `Buzuliyet`, include kökü modül klasörüdür (ör. `#include "Core/BuzuliyetCharacter.h"`). Log kategorisi `LogBuzuliyet`.
- **Derleme (komut satırı, editör kapalıyken):** `Engine/Build/BatchFiles/Build.bat BuzuliyetEditor Win64 Development -Project=<.uproject> -WaitMutex` (PowerShell'den çağır; ilk derleme Monolith yüzünden ~22 dk sürer, sonrakiler ~1 dk). Visual Studio 2026 + MSVC 14.44 kurulu.
- **Render ve hedef donanım:** Hedef güçlü PC (RTX 3070 sınıfı), 60 FPS, **yazılım Lumen**; donanım ışın izleme ve Substrate kapalıdır (`DefaultEngine.ini`). Geliştirme makinesi (GTX 1650 4 GB, 8 GB RAM) hedeften çok zayıftır: editörde düşük ölçeklenebilirlik kullanılır, hedef FPS bu makinede ölçülemez; kalite ve performans doğrulaması ayrı testle yapılır.
- **Sürüm kontrolü:** Yerel git + Git LFS (`.gitattributes`: uasset, umap, blend, fbx, png, wav vb.). `Plugins/*/Binaries` ve `Intermediate` takip edilmez (Monolith ikilileri yerelde derlenir). Commit/push kullanıcı onayıyla.
- **Birimler ve ölçü standardı (kilitli, değiştirilmez):** 1 UE birimi = 1 cm. Modül ızgarası **50 cm**; kat yüksekliği 250 cm; standart kapı açıklığı **90 x 210 cm**; dış duvar kalınlığı **30 cm**, iç duvar **15 cm**. Oyuncu kapsülü yarıçap 34, yarı yükseklik 88; göz yüksekliği kapsül merkezinden +64.
- **Seviye yapısı (Faz 3 kararı):** Kasaba tek açık haritadır (`L_Town`, World Partition yok); bölgeler Outliner klasörleridir (`Town/ArazHouse`, `Town/Market` ...). Dünya koordinatları: +X doğu, +Y güney (rüzgar +X'e eser). Sorun çıkarsa Data Layer ya da alt seviyeye geçilir.
- **Veri odaklı tasarım:** Ölçer oranları, giysi değerleri, hava tablosu, fırtına zamanlaması ve eşya özellikleri koda gömülmez; Data Asset / Data Table / ayar varlıklarından okunur. GDD değeri değişince tek yerden ayarlanabilmeli.
- **Modülerlik:** Hayatta kalma, envanter, görev/ilerleme, radyo ve hava sistemleri bağımsız bileşenler olarak kurulur; her bölge ayrı seviye olarak üretilebilir olmalı.
- **Tek kaynak ilkesi:** Fırtına yoğunluğu (0-1) ve oyun saati (0-24) tek yerde tutulur; ısı, ses, görüş, rüzgar ve aydınlatma bunu okur. Kopya durum değişkeni oluşturma.
- **Girdi:** Yalnızca Enhanced Input; klavye-fare ve gamepad birlikte desteklenir.
- **Render:** Lumen ve Nanite varsayılan. Yeni statik mesh'ler Nanite uyumlu hazırlanır; performans bütçesi dikey dilimde (Faz 4) belirlenir ve Faz 2'den itibaren profil alınır.
- **Kalite çıtası (Faz 4, ölçülen):** Tek bina en çok ~6.000, tek mobilya ~1.000, tek prop ~2.000 üçgen; arazi çekirdeği Nanite kapalı (~340 bin üçgen); çoğaltılan her parça HISM (`ABuzInstanceActor`). Yüzey dokuları 2048 (sıva, taş, ahşap, kaya, çatı) ya da 1024 (beton, zemin, kar, yol), D/N/ORM üçlüsü, döşemeli, bina başına benzersiz doku yok. Işık: yazılım Lumen, hareketli güneş/ay, az sayıda sabit nokta ışığı. 3070 Ti'de 1080p Epic 73-112 FPS, VRAM %92 (yeni büyük varlıktan önce yeniden ölç). Ayrıntı: `Docs/Tempo/Tempo-ve-Kalite-2026-11-24.md`.
- **Girdi varlıkları (doğrulanmış tuzaklar):** Python ile `IMC_Default` düzenlerken `map_key` yalnızca bellekte kalır, kaydedilmez; kalıcı yol `default_key_mappings` yapısındaki `mappings` dizisini `EnhancedActionKeyMapping` nesneleriyle doldurup yapıyı yeniden atamaktır. Değiştiriciler de aynı dizi üzerinden atanır (`map_key` dönüşü kopyadır). `pie_inject_input_action` eşlemeyi atlayıp doğrudan eyleme girdi verir; bu yüzden eşleme eksikliğini yakalamaz. Girdi eşlemesi değişince editörü yeniden başlatıp diskten okuyarak doğrula.
- **Oyuncu-hacim ilişkileri:** İç mekan ve ateş yarıçapı gibi "oyuncu şurada mı" kararları overlap olaylarıyla değil, düzenli konum sorgusuyla verilir (`ABuzIndoorVolume`, `ABuzFireSource::UpdateWarmed`). Overlap olayları, hacmin içinde doğan oyuncuyu kaçırıyordu (PlayerStart evin içinde). Tetik şekilleri `NoCollision` olur; yoksa görünürlük ışınlarını engeller.
- **Arayüz:** Widget'lar `Content/Buzuliyet/UI/` altında WBP olarak durur; davranış C++ taban sınıfta (`UBuzHudWidget`, `UBuzInventoryScreenWidget`, `BindWidget` adlarıyla), düzen Monolith `ui_query` ile kurulur. Oyuncuya görünen **her metin** `ST_UI` String Table'ındadır (Türkçe değer, İngilizce anahtar; `BuzText::Get/Format`); koda ya da veri varlığına düz metin yazılmaz (eşya adları `NameKey` ile çözülür). PIE'de `HighResShot` UMG'yi yakalamaz; arayüz değerleri widget nesnelerinden okunarak doğrulanır, görünüm kullanıcı gözüyle kontrol edilir.
- **UI stili ve doğrulama (doğrulandı, 2026-11-24):** Renk, font, malzeme, simge ve HUD eşikleri `DA_UIStyle`'dadır (`UBuzUIStyle::Get()`); C++'a renk gömülmez. WBP'ler yalnızca düzendir (`build_ui_from_spec`, örnek `Source_Art/UI/Specs/`); görünüm, satır ve yuvalar C++'ta `WidgetTree->ConstructWidget` ile kurulur. Yeni simge: SVG → `make_icons.py` (başsız Blender: `blender.exe -b --factory-startup --python`) → `import_icons.py`, atfı `Docs/Credits.md`'ye yaz. Arayüzü görmek için PIE'de `Shot showui` konsol komutu tüm editör penceresini `Saved/Screenshots/WindowsEditor/` altına yazar (bir komut gecikir: ardından `stat none` gönder). Widget'ları `unreal.WidgetLibrary.get_all_widgets_of_class(world, unreal.UserWidget, True)` ile bul, BP'ye açık olmayan `UFUNCTION`'ları `obj.call_method('Ad', (args,))` ile çağır (menü tıklaması, ayar okları). Tuzaklar: `build_ui_from_spec`'te "fill" çapası yoktur, tam ekran için `set_anchor_preset stretch_fill` + `set_slot_property` ofsetleri 0; `BackgroundBlur.BlurStrength` yalnızca `set_widget_property raw_mode=true` ile yazılır; `UButton` içeriği varsayılan ortalanır (satır düzeni için `UButtonSlot` `HAlign_Fill`); `InitIsFocusable` korumalıdır, alt sınıf kurucusunda çağrılır; biçimli `ST_UI` metinleri `FindOrFullyLoad` ister (`BuzText`), yoksa "MISSING STRING TABLE ENTRY" çıkar. Oyun `L_MainMenu` ile açılır (`GameDefaultMap`), editör `L_Town` ile.
- **Python tuzakları (doğrulandı):** `unreal.Rotator(...)` konumsal sırası (roll, pitch, yaw)'dır; `Rotator(roll=0, pitch=-5, yaw=90)` yaz. `HighResShot` bir önceki konsol komutunun/durumun görüntüsünü yakalayabilir (aktör Tick'i sonraki karede işler): durum değiştirdikten sonra bir çağrı bekleyip çek. PIE'de BP sınıf varsayılanı (CDO) atandıktan sonra BP'yi `compile_blueprint` ile derleyip kaydetmeden PIE bunu görmeyebilir.
- **Kit içe aktarma ve malzeme tuzakları (doğrulandı):** UCX çarpışması için FbxImportUI'de `combine_meshes=False` ve `auto_generate_collision=True` olmalı (aksi halde UCX çarpışma değil çizim geometrisi olur ya da hiç gelmez). Blender +Y, Unreal'da -Y olur (asimetrik parçaları yerleştirirken). `build_material_graph` bağlantılarında tek çıkışlı/tek girişli düğümlerde pin adı boş bırakılır (`""`), vektör parametre çıkışı `RGB`. `CollectionParameter` düğümü PIE'de çalışır ama `MPC_World` değerleri `unreal.MaterialLibrary.set_scalar_parameter_value` ile verilir.
- **String Table doldurma (doğrulandı):** `ST_UI` Python'dan CSV içe aktarmasıyla güncellenmez (sessizce başarısız olur) ve Python'da yazma API'si yoktur; yeni anahtar için `unreal.BuzTextTools.set_string_table_entry(table, key, value)` kullan, ardından `save_loaded_asset`.
- **Tabela yazıları (doğrulandı):** `UTextRenderComponent` varsayılan fontu Türkçe harfleri (Ğ, İ, Ş) çizmez; tabelalar Blender'da TTF ile PNG'ye basılan dokuyla yapılır (`ABuzSign`, düzlem malzemesi `M_SignText`). Metin kaynağı yine `ST_UI` (`Sign_*` anahtarları); metin değişince `render_signs.py` ve `place_signs.py` yeniden çalıştırılır.
- **Arazi çarpışması (doğrulandı):** Büyük arazi mesh'inde (`SM_Terrain_Town`) Nanite açıkken çarpışma (complex-as-simple) kaba yedek ağdan gelir ve görsel yüksekliğinden ±0,5 m sapar; yedek ağ ayarı (`fallback_percent_triangles`) çarpışmayı düzeltmedi. Arazide Nanite kapalı tutulur. Ölçmek için PIE'de `line_trace_single` ile arazi dışındaki tüm aktörleri `actors_to_ignore`a verip `height.bin` ile karşılaştır.
- **Kapanan geçitler (doğrulandı):** Oyuncu 45° altı her araziyi yürüyebilir; engel yalnızca yol üstüne konunca dolaşılır. Bu yüzden havza kenarı ve iki geçit `build_terrain3.py` içinde dik kaya duvarına çevrilir: `BASIN` poligonu üç bölgeyi (kasaba, atölye cebi, çıkış koridoru) 16 m'lik boşluklarla birleştirir, poligon dışı şeritlere `RIM` (45 m, ~80°) eklenir. `RIM` bina ve yol yüksekliklerine karışmaz (en sonda eklenir; aksi halde zemin yükseklikleri kayar). Engeller boşluğu tam doldurur: atölye yolu `(294, 168)` (`SM_IceBarrier_Road`, `ice_barrier.py`), çıkış `(250, 497)`. Poligon ya da engel konumu değişirse arazi betiğini Blender'da çalıştırıp FBX'leri yeniden içe aktar (`SM_Terrain_Town` Nanite kapalı, complex-as-simple), `place_nature.py`'yi yeniden çalıştır, `place_cliff_rocks.py` ile duvarları kaya parçalarıyla (çarpışmasız, Town/CliffRocks) kapla, sonra `building z` değişmediğini ve kapalı durumda `(-200,5)` başlangıçlı taşma doldurmasının geçide geçmediğini doğrula.
- **İç mekânda kar:** `M_Surface` kar dünya konumundan ve normalden hesaplanır, çatıyı bilmez; bina içine konan her parçanın malzemesinde `SnowResponse` 0 olmalıdır (`MI_I_*`). Binanın kendi malzemesi kar alıyorsa (atölye betonu) zemin üstüne `FloorSlab` serilir.
- **Eşya ve dekor tuzakları (doğrulandı, 2026-11-24):** Python'dan yerleştirilen `StaticMeshActor`'da `set_collision_enabled(NO_COLLISION)` kaydedilmez, profil `BlockAll` kalır; çarpışmasız dekor için `set_collision_profile_name('NoCollision')` kullan (kapıdaki el izleri kapıyı tıkıyordu). Kapı kanadına konan dekor kanada `attach_to_component(Leaf)` ile bağlanır. Eşya mesh'leri `items_kit.py` (Blender, orijin taban ortası) → `import_items.py`; toplanabilir eşya görünüşünü `DA_Item_*.WorldMesh`'ten alır, sınıf varsayılanı 0,3 ölçekli gri küptür. Blender'da UCX nesne adı açıkça verilir (mesh verisi `.001` eki alırsa UCX ayrı mesh olarak içe gelir); kesimsiz kutuya alt bölme parçayı küçültür, ölçüyü sonra geri ver. Odalar zeminden tavana 260 cm.
- **Kar ve Niagara (doğrulandı, 2026-11-25):** Kar Niagara değil, malzeme tabanlı hacimdir (`SM_SnowVolume` + `M_Snowfall`, `ABuzWeatherActor::UpdateSnow`); Niagara'da BoxLocation/ShapeLocation tanelere konum vermedi ve Python'dan parçacık okunamıyor. Malzeme WPO'su kart merkezini kullanır (UE içe aktarırken V'yi çevirir: `v_ue = 1 - v_blender`), kutu kenarında kartı küçültür ve `output_translucent_velocity` açıktır (yoksa TSR taneleri çizgiye çevirir). Malzeme betikle kurulurken `delete_all_material_expressions` grafiği tek çağrıda temizlemez; sayı sıfırlanana kadar tekrarla. Kamera efekti şiddetleri `DA_SurvivalSettings` (Feedback), buzlanma `DA_UIStyle.FrostAtFullCold`.
- **İskeletli mesh hattı (doğrulandı, 2026-11-29):** Blender sahnesi santimetre (`scale_length 0.01`), dışa aktarma `FBX_SCALE_UNITS` + `bake_space_transform=True` + `add_leaf_bones=False`, Unreal'a ölçek 1; aksi halde kök kemik 100 ölçekli gelir. Armature nesnesinin adı tam `Armature` olmalı (yoksa fazladan kök kemik olur). Python'dan kemik pozu verirken bir kemiğin Z ipucu kemik eksenine paralelse çerçeve çöker; yedek ipucu kullan. Kol animasyonlarında poz kamera uzayında (Unreal cm) yazılır, `fp_arms_anims.py` iki kemikli IK ile dirseği bulur. UE birinci şahıs görüntülemesi (`SetFirstPersonPrimitiveType`, kamera `FirstPersonScale`) çalışıyor ama ölçek 0,7'nin altında yakın nesneler 10 cm'lik kırpma düzleminde kesilir. Animasyon ekran görüntüsü için araç gecikmesi animasyondan uzun: PIE'de `set_play_rate(0)` + `set_position()` ile dondur.
- **Unity derleme tuzağı:** Farklı `.cpp` dosyalarındaki aynı adlı anonim namespace yardımcıları (ör. `WithAlpha`) birleşik derlemede çakışır; ortak yardımcıyı başlığa koy (`BuzUI::WithAlpha`).
- **`unreal.Color` tuzağı:** Konumsal sırası (b, g, r, a)'dır; `unreal.Color(r=255, g=160, b=80, a=255)` yaz (ışık rengi mavi çıkmıştı).
- **Anlatım (Faz 4):** İç ses ve radyo satırları `DT_VoiceLines` satırlarıdır (`FBuzVoiceLineRow`: ST_UI anahtarı `Voice_<Satır>`, tür, süre, boşluk, isteğe bağlı ses); `UBuzNarrationComponent.QueueLine(<Satır>)` ile sıraya girer, `bOnce` satırlar kayda yazılır ve tekrar çalmaz. Yeni satır: önce `setup_narration.py` içindeki `LINES` listesine ekle (metin + süre), betiği editörde çalıştır. HUD'a yeni `BindWidget` eklenince C++ derlemesinden hemen sonra WBP'ye aynı adlı widget'ı ekle, yoksa HUD derlenmez.
- **Dekor ve dolgu ışığı (doğrulandı, 2026-11-30):** Ev dekoru `items_kit.py`'ye eklenir (`SM_Item_*`, çarpışmasız yerleştirilir: `set_collision_profile_name('NoCollision')`), `place_araz_decor.py` Town/ArazHouse/Decor'u temizleyip yeniden kurar. Pencere konumları yapı FBX'inin cam yüzeylerinden okunur (Blender `Glass` malzemesi). İç mekân dolgu ışığı `ABuzInteriorFill`: güneşin yoğunluğunu `ABuzWeatherActor`'dan okur, kendi saati yoktur. Monolith'te `import_items.py` gibi uzun betik editör bir modal döngüsündeyken bağlantıyı koparır; küçük betiklere böl. Decal malzemesinde `decal_blend_mode` 5.7'de yazılamaz (yalnızca `material_domain` ve `blend_mode`).
- **Araç modelleri (2026-11-30):** Binek, pikap, minibüs ve traktör `Source_Art/Environment/Props/vehicles_kit.py` + `vehicles_lib.py` ile üretilir (kesitlerden yüklenen gövde, boolean tekerlek yuvaları, camlar ve kapı panelleri kabuğa inset, iç mekân, farlar, tamponlar; marka/model taklidi yok). Bütçe istisnası: araç başına ~5-7 bin üçgen (tek prop çıtası 2.000'di; araçlar HISM örneği, kullanıcı onayıyla), Nanite kapalı (cam translucent). Yuva adları `V_<ad>`; içe aktarma `import_props.py` (`ONLY=[...]` ile alt küme), ardından `make_vehicle_paints.py` (araç başına boya, atölye traktörü için karsız `MI_I_PaintTractor`). `props_kit.py` artık araç üretmez. Önizleme: `preview_fbx.py` (başsız Blender, workbench). Gövdede `inset_region` iç yüzeyi cam olur (özgün yüzler), halka yüzler boyada kalır; kesit tablosundaki `belt`, `top - 0,07`'ye sıkıştırılır.
- **Ateş görünümü (doğrulandı, 2026-12-01):** `ABuzFireSource::UpdateFlameLook` ışığı titretir; ışık sobanın gövdesinin içinde değil kapı önünde durmalı (içeride kendi sobası gölgeliyordu). Parlayan yuva için malzemede `GlowIntensity` skaler parametresi olmalı; `GlowSlotName` mesh'in yuva adıdır (`SM_Item_Stove` için `BI_Light`, `make_fire_glow_material.py` ayarlar). Yol karı: `place_route_snow.py` (Town/RouteSnow).
- **Editör dosyaları:** `Intermediate`, `Saved`, `DerivedDataCache`, `Binaries` elle düzenlenmez, sürüm kontrolüne girmez.
- **Kayıtlı olmayan çalışmayı koru:** Editörü kapatmadan önce kirli paketleri listele ve kaydet.
- **Editör yeniden başlatma (C++ derlemesi):** Kullanıcıya sormadan kendin yap. Kapatmadan önce `list_dirty_packages` → `save_packages`, sonra Monolith `run_console_command QUIT_EDITOR`; sürecin kapandığını doğrula. Derleme sonrası `UnrealEditor.exe "<.uproject>"` ile arka planda aç ve `monolith_status` ile bağlantıyı bekle. Beklenmedik kirli paket (kullanıcı çalışması şüphesi) varsa kapatmadan önce sor.

## 7. Adlandırma ve klasörler

Önerilen varsayılan; Faz 0'da kesinleşir.

- Önekler: `BP_` Blueprint, `SM_` Static Mesh, `SK_` Skeletal Mesh, `M_` Material, `MI_` Material Instance, `MF_` Material Function, `T_` Texture (`_D`, `_N`, `_ORM` sonekleri), `NS_` Niagara, `A_`/`SFX_` ses, `WBP_` Widget, `DA_` Data Asset, `DT_` Data Table, `IA_` Input Action, `IMC_` Input Mapping Context, `LS_` Level Sequence, `L_` Level.
- Klasör yapısı: `Content/Buzuliyet/<Alan>/...` biçiminde alan bazlı (ör. `Core`, `Survival`, `Weather`, `Environment`, `Regions/<Bölge>`, `Characters`, `Audio`, `UI`, `Cinematics`).
- Bölge adları: `ArazHouse`, `Square`, `Market`, `Hospital`, `FamilyHouse`, `Garage`, `Exit`.
- Dosya ve varlık adlarında Türkçe karakter ve boşluk kullanma.
- Hazır (Fab/Megascans) içerik `Content/ThirdParty/` altında tutulur, proje içeriğiyle karışmaz.

## 8. Blender ve varlık hattı

- Varlıklar mümkün olduğunca **Blender'da sıfırdan** üretilir; Fab ve Megascans tamamlayıcıdır. Türkçe tabelalar, iç mekan detayları ve malzemeler özelleştirilir.
- Blender kaynak dosyaları `Source_Art/<Alan>/` altında (ilk gerçek varlıkla oluşturulur), proje içindeki Unreal içeriğinden ayrı tutulur.
- **FBX ölçek (2026-10-08'de doğrulandı, Blender 5.2, sahne birimi METRIC / ölçek 1.0 / metre):** Blender'dan `apply_scale_options="FBX_SCALE_ALL"` ile dışa aktar ve Unreal'a **`import_uniform_scale = 1.0`** ile al; 2 x 0,3 x 2,5 m kutu Unreal'da tam 200 x 30 x 250 cm geldi. Eski hafıza notundaki "uniform scale 100" bu çıktıda 100 kat büyütür; **kullanma**. Her aktarımdan sonra yine boyutu doğrula, sapma görürsen ölçeği bu tabloyla yeniden hesapla. İçe aktarım `editor_query run_python` içinde `FbxImportUI` + `AssetImportTask` ile yapılır (`mesh_query import_mesh` kullanma). Blender sahne birim ölçeği 1.0 dışına çıkarsa bu tarif geçersizdir.
- Çarpışma için `UCX_<MeshName>_NN` adlı Blender mesh'leri kullanılır; doğru alınır.
- İçe aktarmadan sonra **her zaman** `get_mesh_bounds` ile boyutu doğrula.
- Blender MCP betikleri başkasının Blender'ında çalışır: shader düğümlerini isimle değil tipiyle bul, enum kimliklerini sabit yazma, okuyarak al. Malzeme renkleri shader girişlerine verilir.
- İçe aktarılan/üretilen modeller rastgele ölçekte gelir; `world_bounding_box` ile boyutlandır ve zemine oturt.
- Üretken 3D (Meshy, generate_3d) yalnızca tamamlayıcı ve kullanıcı onayıyla kullanılır (kredi maliyeti olabilir).

## 9. Araçlar

- **Monolith MCP** (`.mcp.json`, `Plugins/Monolith`): Unreal Editör'ü sürmek için. Editör kapalıysa hata döner; editörü aç ve yeniden dene. Araçların şemaları ihtiyaç anında yüklenir.
- **Blender MCP:** Canlı Blender'ı sürer (`execute_blender_code`, `look`). İşi `look` ile gözle doğrula.
- Eklenti kaynak kodu (`Plugins/Monolith`) üçüncü taraf kodudur; kullanıcı istemedikçe değiştirilmez.
- Gerektiğinde eklenebilecek araçlar: ElevenLabs (ses), fal.ai (görsel), Meshy (3D). Kullanıcı onayı olmadan eklenmez.

## 10. Dokümantasyon bakımı

- GDD yaşayan belgedir. Kararlar değiştiğinde önce GDD güncellenir, ardından etkilenen faz dosyası.
- GDD'nin "Açık noktalar" listesi bir madde kapandığında işaretlenir.
- Bu dosya yalnızca çalışma kuralları içindir; tasarım içeriği buraya kopyalanmaz.
