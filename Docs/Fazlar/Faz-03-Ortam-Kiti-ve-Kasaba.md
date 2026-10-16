# Faz 3: Ortam Kiti ve Kasaba

**Durum: Kapandı (2026-10-16, kullanıcı onayıyla).** Devredilenler Faz 4'e: kaya ve ağaç kiti, terk edilmiş araçlar, sığınak noktaları, Türkçe tabela seti (String Table), ince iç duvar parçası ve kapı kanadı yerleştirme; kasabanın gündüz/gece/donmuş görünümünün kullanıcı gözüyle onayı.

**Amaç:** Tüm binaların temelini oluşturacak modüler bina kitini üretmek ve kasabanın ölçekli blokout'unu kurmak.
**GDD referansı:** Dünya ve ortam, Kasaba krokisi, Varlık listesi (Ortam, Meydan ve sokaklar, Dağlar ve çevre), Üretim notları (Varlıklar).
**Bağımlılık:** Faz 0 (ölçü standardı). Faz 1-2 ile kısmen paralel yürüyebilir.

## Görevler

- [x] Referans toplama: Türkiye dağ kasabası mimarisi (taş/ahşap, çatı formları, tabelalar)
- [x] Modüler kit tasarımı: duvar, köşe, çatı, pencere, kapı, merdiven; ızgara ölçüleri Faz 0'daki standartla uyumlu
- [x] Blender'da kit üretimi; Nanite uyumlu, UCX çarpışmalı, ikinci UV kanalı gerekiyorsa hazır
- [x] Kar ve buz kaplamalı malzeme sistemi (master malzeme + örnekler; kar birikimi parametresi)
- [x] Kasaba blokout'u (~400-600 m): Araz'ın evi (batı), meydan (merkez), market (kuzey), hastane (güney), aile evi (doğu), tamirhane (güneydoğu), çıkış (güney uç)
- [x] Yürüme süreleri doğrulaması (GDD tablosu) ve gerekirse tablo/harita güncellemesi; yürüme hızı (250 cm/s) da burada son kez ayarlanır
- [x] Dağ sınırları ve arazi (kar kaplı): `SM_Terrain_Town` (kaya ve ağaç kiti Faz 4'e devredildi)
- [x] Buz engelleri: tamirhane/çıkış yolunun buz yığını (orta noktadan sonra açılacak şekilde durum değişkeni)
- [x] Sokak ögeleri: sokaklar ve meydan blokout'u (terk edilmiş araçlar, sığınak noktaları ve Türkçe tabela seti Faz 4'e devredildi)
- [x] Kasabanın iki hali: açılış sinematiği ve epilog güneşli kasaba ister; malzeme/ışık/kar katmanları güneşli ve donmuş durum arasında geçiş yapacak şekilde kurulur
- [x] Seviye yapısı kararı: tek açık harita mı, bölge bazlı alt seviyeler mi (World Partition / Level Streaming); karar CLAUDE.md'ye işlenir

## Kararlar (2026-10-16, kullanıcı "önerilerle devam et" dedi)

- **Seviye yapısı:** Tek açık harita (`L_Town`), World Partition yok (kasaba ~500 m). Bölgeler Outliner klasörleri olarak ayrılır (`Town/ArazHouse`, `Town/Square` ...); iç mekanlar aynı haritadadır. Bellek/performans sorunu çıkarsa Data Layer ya da alt seviyeye geçilir (kit ve bölge klasörleri bunu engellemez). Çok seviyeli kayıt kimliği sorunu (Faz 1'den ertelenen) bu yüzden ortadan kalkar.
- **Kit stili:** Gerçekçi, taş temel + ahşap/sıva üst yapı; geometri ile detay (Nanite), malzemeyle kar/buz. İlk iki bina tipi: Araz'ın evi (tek katlı konut) ve market (dükkan); aile evi ve hastane aynı kitten türer.
- **Referanslar:** Claude kendi bilgisiyle tarif eder; kullanıcı isterse görsel ekler. Hazır içerik (Fab/Megascans) yalnızca doku/araç için.
- **Kit modül ölçüleri (50 cm ızgara):** duvar 300 x 250 x 30 (iç duvar 15), yarım duvar 150; kapı açıklığı 90 x 210 duvar ortasında; pencere açıklığı 100 x 120, denizlik 90; döşeme levhası 300 x 300 x 20; çatı eğimi 30 derece, 60 cm saçak; köşe parçası 30 x 30 x 250 sütun. Pivot: alt-sol köşe değil, modül tabanının merkezi (yerleştirme kolaylığı); ölçü Blender'da metre, FBX tarifi CLAUDE.md'de.

## Çıkış kriterleri

- [x] Kasaba blokout'u içinde Araz'ın evinden çıkışa yürünebiliyor; süreler GDD ile tutarlı (ya da GDD güncellenmiş).
- [x] Kit parçaları en az iki farklı bina tipini kurabiliyor.
- [x] Kar/buz malzemesi parametrik çalışıyor.

## Riskler

- Türk mimarisine özel hazır içerik sınırlı; kit üretimi planlanandan uzun sürebilir. Önce birkaç bina tipine odaklanılır.

## Notlar

- 2026-10-16: Kit v1 üretildi: `Source_Art/Environment/Kit/Kit.blend` + 10 FBX (`SM_Kit_Wall_300/150`, `Wall_Door_300`, `Wall_Window_300`, `Corner_34`, `Floor_300`, `Step_300`, `Roof_Eave_300`, `Roof_Slope_300`, `Gable_600`), Unreal'da `/Game/Buzuliyet/Environment/Kit/`. Boyutlar doğrulandı (örn. duvar 300 x 34 x 250 cm; kapılı duvar 3, pencereli duvar 4 dışbükey çarpışma). Pivot: modül tabanının merkezi. Malzeme yuvaları `Stone/Plaster/Wood/Floor/Roof`, `MI_Kit_*` örnekleri atanmış.
- Kar/buz: `M_Kit_Master` (BaseColor, Roughness, SnowResponse, SnowSharpness, IceResponse) + `MPC_World` (SnowAmount, FrozenAmount). Küresel iki parametre kasabanın güneşli ve donmuş halini tek yerden sürer (SnowAmount=0/FrozenAmount=0 güneşli kasaba). PIE'de doğrulandı: çatı beyazlaşır, ahşap buz tonu alır. Sınırlama: kar maskesi yalnızca yüzey normaline göre (doku/gürültü yok), ilk sürümdür.
- Doğrulama maketi: `/Game/_Test/L_KitTest` (6x6 m ev). Faz bitince `_Test` temizlenir.
- Kit v2 (2026-10-16): konut dışı parçalar eklendi: vitrin, pencere şeridi, çift kapı, garaj (450), kapı kanadı, kepenk, düz çatı, korkuluk, baca, merdiven, tabela panosu, `Metal`/`Sign` malzeme yuvaları. Toplam 21 parça, hepsinin boyutu ve çarpışması doğrulandı.
- Kasaba (2026-10-16): `/Game/Buzuliyet/Maps/L_Town` (965 aktör; varsayılan harita hâlâ `L_SurvivalProto`). Hero binalar: Araz'ın evi, market, hastane, çay ocağı, aile evi, tamirhane; 20 dolgu ev; sokaklar ve meydan blokout; `ABuzIceBarrier` (kayıtlı, `Open()` ile açılır) tamirhane yolunda, çıkışta statik buz duvarı; Faz 2 hava aktörleri taşındı. Dağlar: Blender'dan tek Nanite arazi (`SM_Terrain_Town`, karmaşık çarpışma), havza düz, çıkış geçidi güneyde.
- Yürüme doğrulaması (PIE kapsül taraması): tüm sokak güzergahları ve altı kapı geçişi açık, buz bariyeri yolu kapatıyor, oyuncu Araz'ın evinde "iç mekan". Süreler GDD'de güncellendi (çıkış 6,6 dk). Sınırlama: iç mekanlar boş kabuk (ara duvar yalnızca Araz'ın evinde), kapı kanadı yok (Faz 4), tabela yazıları yok.
- Açık: ev içi bölmeler için ince (15 cm) iç duvar parçası, kapı kanatları yerleştirme, kaya/ağaç kiti, araçlar, sığınak noktaları, tabela metinleri (String Table).
-
