# Faz 5: İlk Yarı (Market, Aile Evi, Orta Nokta)

**Amaç:** Dikey dilimden sonraki ilk yarı içeriğini tamamlamak: market kapı problemi, aile evi ve boş ev kırılması.
**GDD referansı:** Hikaye akışı (4-6), Bölgeler ve ilerleme, Kapı problemleri (Market), Orta noktanın oynanışa etkisi, Metin taslakları (Ailenin sesli mesajı).
**Bağımlılık:** Faz 4.

## Görevler

- [x] Market dış mekanı ve terk edilmiş araç (bagajda levye ve kriko)
- [x] Market kepenk problemi: levye ile buz kırma, kriko ile kaldırma (basılı tutma ~30-40 sn, ısı baskısı)
- [x] Market iç mekanı: boşalmış raflar, yiyecek, giysi, gaz ocak ve tüp, arka depo yakıt tankı ve bidon; panik/hırs tonu
- [x] Market kaynakları ve taşıma dengesi (orta kıtlık)
- [x] Aile evinin kapısını gaz ocakla eritme (~45 sn)
- [x] Aile evi iç mekanı: boş ev, lamba (yağı bitmek üzere), babanın ses kayıt cihazı
- [x] Ailenin sesli mesajı sahnesi (5 satır; seslendirme yöntemi belli değilse yer tutucu ses + altyazı)
- [x] Garajda babanın kazması; tamirhane yolundaki buz yığınının kazmayla açılması (karar 2026-12-01: garaj = aile evinin güneyindeki mevcut kulübe (261,30); çıkıştaki buz duvarı (250,497) finale kalır)
- [x] Orta nokta geçişi: ışık/hava tonu soğur, aile evi yeni üs ve kayıt noktası olur, iç ses/radyo tavrı "kararlılık"a döner
- [x] Yayın 3 (market girişi) ve Yayın 5 (mesajdan sonra, evden çıkarken) tetikleri, yer tutucu sesle
- [ ] Twist koruması denetimi: orta noktadan önce ailenin gittiği ima edilmiyor

## Çıkış kriterleri

- Uyanıştan boş eve ve kazmanın alınışına kadar akış kesintisiz oynanıyor.
- Market kapı problemi ve boş ev sahnesi duygusal etkisini veriyor (kullanıcı onayı).
- Orta noktadan sonra tamirhane yolu açılıyor.

## Riskler

- Boş ev sahnesi oyunun duygusal doruğu; ses ve ışık entegrasyonu Faz 7 ile sıkı eşgüdüm ister.

## Notlar

- **Plan ve kararlar (2026-12-01):** Alt adımlar 0, 5.A-5.G (plan `~/.claude/plans`'te). Metinler (Yayın 3, Yayın 5, ailenin mesajı, yeni iç ses/etiket/eşya açıklamaları) 2026-12-01'de onaylandı ve GDD "Metin taslakları"na işlendi. Yayın 5 CLAUDE.md §4'e uygun yeniden yazıldı (kaynak: IPCC AR6, SROCC; künyeler Faz 9'da doğrulanır).
- **5.A tamam (2026-12-01):** `ABuzuliyetGameState` hikâye bayrakları (`Core/BuzStoryFlags.h`: MarketOpened, FamilyDoorOpen, MessageHeard, Midpoint, PickaxeTaken, WorkshopRoadOpen; `SetStoryFlag/HasStoryFlag`, `OnStoryFlagSet`; konsol `BuzFlag <Ad>`), kayıt sürümü 2 (`StoryFlags`; eski kayıt bayraksız yüklenir), `IBuzInteractable`'a `GetHoldResumeFraction/OnHoldTick/OnHoldCancelled` (kısmi hold ilerlemesi), `EBuzVoiceKind::Recording` + `EBuzVoiceSpeaker` (anne/baba altyazı rengi `DA_UIStyle` `MotherColor/FatherColor`, kayıt için cızırtı ×0,4), `DT_VoiceLines` Faz 5 satırlarıyla (30 satır) yeniden kuruldu (`setup_narration.py`). PIE'de bayrak kaydet/yükle ve baba altyazısı doğrulandı.
- **5.B tamam (2026-12-01):** `ABuzShutter` (`World/BuzShutter.*`): aşama 1 levye ile buzu kır (4 sn basılı tut), aşama 2 kriko ile kaldır (35 sn, kısmi ilerleme korunur: bırakınca kalan süreden devam, halka kaldığı yerden başlar); araçsız denemede iç ses (`Shutter_Stuck`, `Shutter_NeedsSupport`); açılınca `MarketOpened` bayrağı, içeri ilk adımda `Market_FirstEntry` + Yayın 3 (`Radio_B3_1/2`, konum sorgusuyla). Kayıt-yükle doğrulandı. Yeni Blender varlıkları: levye, kriko, kepenk (perde, buz kabuğu, kasa), bagajı açık sedan (`SM_P_Car_Sedan_OpenTrunk`, açık bagajda çarpışma yok); simgeler kendi modellerimizden (`make_item_icons.py`). Yerleşim: `Source_Art/Environment/Town/place_market_shutter.py` (Town/Market/Shutter): kepenk marketin çift kapısının önünde, araç kuzey sokakta (-6,5, -44,5) bagajı markete dönük. PIE'de levye alma, buz kırma, 70% kaldırma görüntüsü, devam etme ve açılış doğrulandı. Açık: oyun testi (kepenk hissi, kriko süresi, araç görünürlüğü).
- **5.C tamam (2026-12-01):** Market içi: iki devrik raf, yerde açılmış konserve/bardak, kasada kredi defteri, üç dolgu ışığı; arka depoda `ABuzFuelTank` (`World/BuzFuelTank.*`, boş bidonla 6 sn basılı tut, tek dolum, kayda yazılır; bidonsuz denemede `Tank_NeedsCan` iç sesi). Yeni varlıklar: `SM_Item_FuelCan/FuelTank/Ledger`, `DA_Item_FuelCanEmpty/Full` (+ST_UI metinleri, simge). Kaynak tablosu GDD'de (Market kaynakları). Betikler: `items_kit.py`, `setup_fuel_items.py`, `place_market.py` (Town/Market/Interior), `furnish_interiors.py` (iki raf çıkarıldı). PIE: iç görünüm, depo, bidon alma/doldurma doğrulandı. Açık: oyun testi (kaynak dengesi, ışık, devrik raf görünümü).
- **5.D tamam (2026-12-01), kayıt cihazı hariç:** `ABuzFrozenDoor` ısı modu (`bHeatThaw`, `HeatThawSeconds` 45, `ThawRadius` 250 cm, `HeatLossRatio` 0,4, `FlagOnOpen`): yanan ateş kaynağı kapıya 2,5 m içindeyken buz incelir, 45 sn'de açılır ve `FamilyDoorOpen` bayrağı set olur; ocak sönünce ilerleme yavaş geri alınır; sıcak su işe yaramaz (`FamilyDoor_Stuck`). Kapı girintisi için rüzgâr korumalı `BuzIndoorVolume` (oyuncu ısı modelini etkilemez) taşınabilir gaz ocağın dışarıda yanmasını sağlar. Yeni `ABuzStoryTrigger` (tek seferlik bölge: ön koşul bayrağı, satırlar, bayrak set eder), `ABuzBed.RequiredFlag` (aile evi yatağı `Midpoint` bayrağına kadar kullanılamaz). Aile evi: soba (kayıt noktası, 8 odun), yatak aktörü (yatak mesh'i yerleşimden çıkarıldı), masada yarım kalmış eşyalar, su ısıtıcı, battaniye, üç dolgu ışığı, pencere lambası kısıldı (22 cd); girişte `FamilyHouse_Call/Empty/Lamp` iç sesleri. Betik: `place_family_house.py` (Town/FamilyHouse/Interior). PIE: ocak yanınca (10x hız) kapı eridi, bayrak set oldu, giriş tetikleyicisi ve yatak bayrağı çalıştı. Twist taraması: orta noktadan önce ailenin gittiğini ima eden yalnızca boş evdeki satırlar var (izinli); tam tarama 5.G'de. Açık: oyun testi (45 sn hissi, ocağı kapı önüne kurma).
- **5.E tamam (2026-12-01):** `ABuzVoiceRecorder` (`World/BuzVoiceRecorder.*`, `SM_Item_Recorder`, aile evinde masada): "Dinle" 5 `Recording` satırını sırayla oynatır (anne/baba tonlu altyazı, yer tutucu cızırtı; seslendirme Faz 7), son satır bitince `MessageHeard` set olur, mesaj tekrar dinlenebilir. Orta nokta: kapı önünde `ABuzStoryTrigger` (`MessageHeard` şartlı) `Midpoint` bayrağını set eder ve `Message_After_1/2` + Yayın 5 (`Radio_B5_1..3`) kuyruğa girer. Hava tonu `UBuzWeatherSettings` Midpoint alanlarıyla (12 sn'de yumuşak geçiş, yüklemede doğrudan bayrağa göre), aile evi sobası/yatağı bayrakla çalışır (yatak `Midpoint` sonrası). Yayın 3 market girişinde 5.B'de bağlanmıştı. PIE: mesaj (8x hız) bitince `MessageHeard`, çıkış bölgesinde `Midpoint` ve satırlar, ton değişimi görüntüsü doğrulandı. Açık: oyun testi (duygusal etki, ton farkı belirginliği, altyazı rengi; kayıt-yükle 5.G'de uçtan uca).
- **5.F tamam (2026-12-01):** Garaj = (261, 30) kulübesi: çift kapı, iç hacim, dolgu ışığı, tezgâh, alet panosu, lastik/kasa; tezgâhta babanın kazması (`SM_Item_Pickaxe`, `DA_Item_Pickaxe`, alım `PickaxeTaken` bayrağı: `ABuzPickupActor.FlagOnPickup`). `ABuzIceBarrier` etkileşim kazandı (`bClearableWithTool`, `ToolItem`, `DigSeconds` 8, `RequiredFlag` Midpoint, `FlagOnOpen` WorkshopRoadOpen, `NeedsToolLine`); yalnızca `IceBarrier_WorkshopRoad` açılabilir, çıkış duvarı kapalı. Betikler: `setup_pickaxe.py`, `place_garage.py`. PIE: kazma alma, orta noktadan önce açılmama (hold 0), sonra 8 sn ile açılma ve bayrak doğrulandı. Açık: oyun testi (kapı ölçüsü/hissi, kazma bulunabilirliği, 8 sn).
