# Faz 8: Sinematikler

**Amaç:** Açılış sinematiğini, final sürüş sekansını ve epilog sinematiğini üretmek; MetaHuman karakterleri hazırlamak.
**GDD referansı:** Açılış sinematiği, Final sürüş, Final epilog sinematiği, Karakterler, Üretim notları (İnsanlar, Final sürüş).
**Bağımlılık:** Faz 6 (araç ve kasaba varlıkları). Açılış sinematiğinin ön görselleştirmesi daha erken yapılabilir.

## Görevler

- [x] ~~MetaHuman~~ Araz, Ayşe, Mehmet figürleri (karar 2026-12-03: kamera/siluet çözümü; yüz ve konuşma animasyonu yok, konuşma altyazıyla)
- [x] Kasaba halkı: 4-6 düşük detaylı siluet; uzak plan, sırtı dönük, yüz animasyonu yok (Şükrü Amca, Dr. Nurhan, Kadir Usta tanıtımı dahil)
- [x] Açılış sinematiği (3-4 dk): (1) güneşli kasaba ~1 dk, (2) ani soğuk ~1 dk, (3) aile evinde ikna sahnesi ~1-1,5 dk; Araz'ın uykuya dalışıyla biter
- [x] Twist koruması: ailenin Araz'ın kapısına gelişi gösterilmez
- [ ] Final sürüş: aracın ilk çalışma anı, tek basılı tutma etkileşimi, buz kırma sekansı tamamen sinematik
- [ ] Final: ufka kadar donmuş dünya, uzakta ışık, net radyo sinyali (Yayın 6), son iç ses cümlesi
- [ ] Epilog (60-90 sn): kasabanın aynı kamera noktalarından güneşli ve donmuş halleri; yumuşak geçişler
- [x] Epilog için kasabanın iki hali: ışık ve malzeme setleri (sahne düzeni kararı: aynı harita üzerinde durum değişimi)
- [ ] Sinematik ses, müzik ve altyazı entegrasyonu (Faz 7 ile)
- [x] Sinematik atlama/izleme akışı ve oyun durumuna geri dönüş (atlanamaz; Esc duraklatır)

## Çıkış kriterleri

- Üç sinematik de oyun içinde kesintisiz oynuyor ve kullanıcı tarafından onaylı.
- Foto-gerçekçi insan kalitesi kabul edilebilir; olmazsa kamera/siluet çözümü kullanılır (kalite çıtası düşürülmez, çekim planı daraltılır).

## Riskler

- Foto-gerçekçi insan animasyonu projenin en zor üretim parçası. Çekim planı kontrollü tutulur, yakın çekim sayısı sınırlanır.
- Final sürüş tam fizikli yapılmaz; kısa, kontrollü, yarı senaryolu kalır.

## Notlar

- 2026-12-03: Kararlar: MetaHuman yerine kamera/siluet çözümü (yüz görünmez, Blender figürleri); final manzarası geçit ötesinde uzak ova; epilog metni Faz 7 sürümü (GDD güncellendi); konuşmalar altyazılı sessiz yer tutucu; final sürüş kısa yol sinematiği; sinematikler atlanamaz. Adım 0: çekim planı ve replik taslağı `Docs/Sinematik/Cekim-Plani.md` (onaylandı; satırlar `DT_VoiceLines`/`ST_UI`'da, kayıt listesinde).
- 2026-12-03 (8.A): `ABuzCinematicDirector` (L_Town, Town/Cinematics) + `UBuzCinematicDefinition` (`DA_Cine_*`: sekans, zamanlı ipuçları: satır/müzik/ses/bayrak/kararma, bitiş bayrakları, kayıt, sonraki film, ana menü). Film sırasında girdi, eylem tuşları ve envanter kapalı; HUD yalnızca altyazı; hayatta kalma ve hava saati durur; ortam sesi susar. Esc duraklatır (dünya durunca sekans da durur), "Son kayda dön" filmi etkisiz keser. Yeni oyun (ana menü) `Opening`'i oynatır, uyanış film bitene kadar bekler; editörde doğrudan `L_Town` PIE'si açılışı atlar, `BuzCinematic <Id>` ile oynatılır. Yeni satır türü `Dialogue` ve konuşmacılar `Araz`, `Narrator`. PIE'de test filmiyle (`_Test`, sonra silindi) doğrulandı: ipucu sırası, altyazı rengi, girdi kilidi, HUD gizleme, duraklatma, kayıt yükleme, yeni oyun → film → uyanış, kararmadan sonra yumuşak dönüş.
- 2026-12-03 (8.B): Güneşli kasaba aynı haritada `ABuzWeatherActor.SunnyBlend` (0 donmuş, 1 güneşli; Sequencer'da canlandırılır) ve `PresentationHour` ile; ayarlar `DA_WeatherSettings` "Sunny". Blend `MPC_World` SnowAmount/FrozenAmount'u yazar (tüm yüzey malzemeleri karı eritir), kar yağışını keser, güneşi ısıtır, sisi ve bulutu azaltır; `WinterOnly` etiketli 34 aktör ve 7 buz bileşeni (`tag_winter_only.py`) gizlenir, `SummerOnly` çınar yaprak tacları (`plane_leaves.py`, `setup_summer_assets.py`, `SM_N_PlaneLeaves_*`, 1.100-1.440 üçgen) görünür. Arazi malzemesine yaz katmanı: çimen (`T_Grass_D`) ve kuru yol (`T_RoadDry_D`, eski yol dokusunda kar lekesi vardı), `gen_textures.py -- grass road_dry`. Film bitince yönetmen görünümü sıfırlar. Test: `BuzLook <0-1> <saat>`. Kullanıcı kararı: çimen katmanı ve yaprak tacı eklendi.
- 2026-12-03 (8.C): İnsan figürleri Blender'da (`Source_Art/Characters/Figures/figures.py`, `figures_anims.py`, `import_figures.py`): tek ortak iskelet `SK_Figure_Skeleton` (Unreal adlı kemikler), 10 figür (`SK_Fig_Araz`, `ArazWinter`, `Ayse`, `Mehmet`, `Shopkeeper`, `Doctor`, `Mechanic`, `TownsfolkA/B/C`), her biri ~2.100-2.450 üçgen; kimlik kıyafetten (başörtüsü, yelek ve kasket, önlük, beyaz önlük, tulum), yüz detayı yok (çekimlerde yüz görünmez). Boy farkı aktör ölçeğiyle. 12 animasyon (`A_Fig_*`, 30 fps): Walk (131 cm/s, yerinde döngü), Idle, Wave, Phone, Gesture, Sit, SitTable, SitReach, Reach, LiftShutter, Lie ve LieKneesUp (aktör sırt üstü çevrilir). Malzemeler `MI_Fig_<Figür>_<Yuva>` (M_Surface, kar tepkisi 0). Kullanıcı ilk figürü (Araz, yürüyüş) onayladı.
- 2026-12-03 (8.D): Açılış `LS_Opening` + `DA_Cine_Opening` (182 sn, 20 çekim), `Source_Art/Cinematics/build_opening.py` çekim planından kurar (her çekime kendi kamerası, figürler yalnızca kendi çekiminde doğar, yürüyüş 131 cm/sn doğrusal anahtar). Hava aktörü sekansta: `SunnyBlend` (52-84 sn arası güneşliden donmuşa), `PresentationHour` (sabah 9:30 → akşam → gece), yeni `PresentationStorm` (yalnızca görüntü: ışık, bulut, kar; sise %30; oynanış gerçek fırtınayı okur). Replik, müzik ve kararma `DA_Cine_Opening` ipuçları. Aile evi sahnesi sıcak nokta ışıklarıyla, yüzler hiç kadraja girmez (sırt, eller, masa üstünden). Bitişte `OpeningSeen`, uyanış başlar. Tuzaklar: yüklü bir sekansı silmek editör hatası ve engelleyici pencere doğurur; betik yeniden kurarken mevcut sekansı boşaltır, silinen bağlantıların şablonları varlıkta birikir, temizlemek için editör yeni açılmışken `FRESH=True` ile çalıştır. Büyük içe aktarmalar 8 GB makinede belleği bitirdi (`import_figures.py` `ONLY=[...]`). Açık kısımlar figürlerin başörtüsü/saç kabukları için yüzey yönü düzeltmesi (`orient_open_shells`). Kullanıcı onayladı (2026-12-03).
- 2026-12-03 (8.D, kullanıcı geri bildirimi): (1) İpucu bekleme sayacı simülasyon duraklarken (sinematik, uyku) artık ilerlemiyor; açılış biter bitmez ipucu geliyordu. (2) Yataktan kalkma filmi `LS_WakeUp` + `DA_Cine_WakeUp` (11,5 sn, `build_wakeup.py`), açılışın `NextCinematic`'i: Araz'ın gözünden tavan, radyoya dönen baş, yatağın kenarında doğrulma, yatağın yanında ayağa kalkış; Yayın 1 ve "Herkes nerede?" bu sırada başlar. Son kare oyuncunun ilk görüşüyle birebir (göz -21460, 345, 222,8; dönüş 0; görüş açısı 90; sinema şeridi yok), oyuna geçiş dikişsiz. PIE'de doğrulandı: Açılış → WakeUp → oyun, kamera tam piyon gözünde, ipucu sayacı yalnızca oyun süresini sayıyor.
- 2026-12-03 (8.D, ikinci geri bildirim): (1) `PlayerStart` yatak odasının dışında, ana odada masanın yanındaydı (y 345, yatak odasının kuzey duvarı y 295); yatağın doğu yanına (-21450, 185, yön -35°: radyo ve kıyafet dolabı) taşındı, `LS_WakeUp` bu noktada biter. (2) Döngü sesleri hiç duyulmuyordu (Faz 7'den beri: müzik, rüzgâr, kar, oda tonu, nefes, ateş, jeneratör, şarj): `StartLoop` sesi 0 ses çarpanıyla doğuruyor, `RefreshLoop` yalnızca `AdjustVolume` (fader) ile oynuyordu; ikisi çarpılınca 0. Ayrıca motor tam 0'a `AdjustVolume`'u kullanıcı söndürmesi sayıp sesin etkin süresini bitiriyor. Döngüler artık çarpan 1 ile doğar, fader 0,0001'den başlar ve hiç 0'a inmez. `au.Debug.SoundWaves 1` ile doğrulandı: açılışta müzik 0,56, oyunda rüzgâr 0,17, oda tonu 0,48.
