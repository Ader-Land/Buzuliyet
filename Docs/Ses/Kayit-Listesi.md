# Gerçek insan kaydı listesi (Faz 7, taslak)

Karar (2026-12-17): seslendirme yapay zeka ile yapılır (2026-12-02 gerçek insan kaydı kararının yerine; güncel yönerge `Seslendirme-Rehberi.md`). Bu liste `setup_narration.py` `LINES` tablosundan üretilir; yeni satır eklenince yeniden üretilir.

## Dosya adlandırma ve teslim

- Her satır **tek bir WAV**: `<Satır kimliği>.wav` (ör. `Cold_25.wav`, `Message_4.wav`), 48 kHz, 24 bit (ya da 16 bit), mono, ses yüksekliği tutarlı (-18 LUFS civarı), baş ve sonda 0,1 sn sessizlik.
- Süre dosyadan okunur (tablodaki saniye yalnızca hedeftir); altyazı o süre kadar kalır.
- İçe aktarma: dosyalar `Source_Art/Audio/Voice/` klasörüne konur, `import_audio.py` (7.B'de) bunları `SoundWave` yapıp `DT_VoiceLines` `Sound` sütununa bağlar.
- Radyo satırları stüdyo temiz kaydedilir; telsiz tonu (alçak geçiren filtre, cızırtı) oyunda eklenir. Kayıt satırları (anne/baba/kasaba halkı) odada, telefonla ya da kayıt cihazı kalitesinde de olabilir; hışırtı oyunda eklenir.

## Satırlar

| Kimlik | Konuşmacı | Hedef süre (sn) | Metin |
| --- | --- | --- | --- |
| `Wake_WhereIsEveryone` | Araz (iç ses) | 2.8 | Herkes nerede? |
| `Cold_Feeling` | Araz (iç ses) | 2.6 | Üşüyorum. |
| `Door_Stuck` | Araz (iç ses) | 3.0 | Bu kapı neden açılmıyor? |
| `FamilyDoor_Stuck` | Araz (iç ses) | 4.2 | Bu buz sıcak suyla çözülmez. Daha güçlü bir ısı lazım. |
| `Sleep_TooCold` | Araz (iç ses) | 2.8 | Burada uyursam donarım. |
| `Radio_Missing` | Araz (iç ses) | 3.2 | Radyoyu almadan çıkmamalıyım. |
| `Radio_B1_1` | Radyo | 3.4 | Bu bir acil durum yayınıdır. |
| `Radio_B1_2` | Radyo | 4.0 | Sıcaklıklar dünya genelinde hızla düşüyor. |
| `Radio_B1_3` | Radyo | 4.4 | Sığınabilecek durumdaysanız içeride kalın. |
| `Radio_B2_1` | Radyo | 8.0 | Bilim insanları yıllardır, ısınan iklimle birlikte Atlantik'teki büyük okyanus akıntı sisteminin zayıflayacağını söylüyordu. |
| `Radio_B2_2` | Radyo | 4.4 | Ama bu hızda bir kırılmayı kimse beklemiyordu. |
| `Radio_B3_1` | Radyo | 3.0 | Meydandayız, kimse var mı? |
| `Radio_B3_2` | Radyo | 4.4 | Çıkış yolu hâlâ açık ama uzun sürmez... |
| `Radio_B5_1` | Radyo | 8.4 | Bilim insanlarına göre emisyonların hızla azaltılması, bu akıntı sisteminin zayıflamasını yavaşlatma ve ani bir kırılma riskini azaltma şansı veriyordu. |
| `Radio_B5_2` | Radyo | 4.8 | Yıllarca süren emisyonlar bu tür kırılma risklerini artırıyordu. |
| `Radio_B5_3` | Radyo | 3.2 | Bunu bir uyarı olarak duyun. |
| `Message_1` | Kayıt / Mother | 5.6 | Araz... oğlum... kapına gittik, yüz kere vurdum. Sesimi duymadın mı? |
| `Message_2` | Kayıt / Father | 3.8 | Sakin ol Ayşe. Uyuyordur, çok derin uyur. |
| `Message_3` | Kayıt / Mother | 3.6 | Bırakıp gidemem Mehmet, bırakamam! |
| `Message_4` | Kayıt / Father | 8.0 | Yol kapanıyor. Duydun radyoyu. Araz... bunu dinliyorsan çıkışın tarafındayız. Ne yapıp yapıp çık oğlum. |
| `Message_5` | Kayıt / Mother | 5.4 | Seni seviyoruz Araz. Sakın üşüme... sakın... |
| `Shutter_Stuck` | Araz (iç ses) | 3.6 | Kepenk buzla kaynamış. Bir şeyle ayırmam lazım. |
| `Shutter_NeedsSupport` | Araz (iç ses) | 3.8 | Tek başıma kaldıramam. Altına bir destek lazım. |
| `Market_FirstEntry` | Araz (iç ses) | 3.6 | Raflar bomboş. Herkes aceleyle toplamış. |
| `FamilyHouse_Call` | Araz (iç ses) | 2.4 | Anne? Baba? |
| `FamilyHouse_Empty` | Araz (iç ses) | 2.2 | Kimse yok. |
| `FamilyHouse_Lamp` | Araz (iç ses) | 4.2 | Lambanın yağı bitmek üzere. Gideli çok olmamış. |
| `Message_After_1` | Araz (iç ses) | 3.2 | Kapıyı çalmışlar. Duymadım. |
| `Message_After_2` | Araz (iç ses) | 4.0 | Çıkışa gidiyorlar. Ben de gideceğim. |
| `Barrier_NeedsTool` | Araz (iç ses) | 3.0 | Bu buzu elle açamam. |
| `Tank_NeedsCan` | Araz (iç ses) | 3.4 | Tankta yakıt var. Ama taşıyacak bir şeyim yok. |
| `Generator_FuseBlown` | Araz (iç ses) | 3.0 | Sigorta yanmış. Yenisi lazım. |
| `Generator_SwitchFirst` | Araz (iç ses) | 3.0 | Önce şalteri açmalıyım. |
| `Generator_Fail_1` | Araz (iç ses) | 3.0 | Tutmadı. Soğuktan olmalı. |
| `Generator_Fail_2` | Araz (iç ses) | 2.6 | Bir daha deneyeyim. |
| `Generator_Running` | Araz (iç ses) | 3.4 | Çalıştı. Hastane artık ısınır. |
| `Hospital_NoPower` | Araz (iç ses) | 3.2 | Elektrik yok. Kapı açılmıyor. |
| `Charger_NoPower` | Araz (iç ses) | 3.2 | Şarj cihazında elektrik yok. |
| `Charger_Charging` | Araz (iç ses) | 3.2 | Şarj oluyor. Biraz beklemeliyim. |
| `Workshop_SideDoorLocked` | Araz (iç ses) | 3.4 | Kilitli. Başka bir yol lazım. |
| `Workshop_GarageFrozen` | Araz (iç ses) | 4.6 | Büyük kapı buzla kaynamış. İçeriden açılan bir yolu olmalı. |
| `Blade_NeedsPin` | Araz (iç ses) | 2.4 | Pimi eksik. |
| `Vehicle_BatteryFitted` | Araz (iç ses) | 2.4 | Akü yerinde. |
| `Vehicle_FuelFitted` | Araz (iç ses) | 2.4 | Yakıt tamam. |
| `Vehicle_BladeFitted` | Araz (iç ses) | 2.4 | Bıçak takıldı. |
| `Vehicle_Ready` | Araz (iç ses) | 3.4 | Hazır. Sıra çıkışta. |
| `Cold_25` | Araz (iç ses) | 3.3 | Parmaklarım uyuştu. Isınmam lazım. |
| `Cold_10` | Araz (iç ses) | 3.7 | Çok üşüyorum. Hemen bir ateş bulmalıyım. |
| `Cold_Recover` | Araz (iç ses) | 2.7 | Biraz daha iyi. Neyse ki. |
| `Hunger_Low` | Araz (iç ses) | 3.6 | Midem kazınıyor. Yiyecek bir şey lazım. |
| `Hunger_Critical` | Araz (iç ses) | 3.6 | Çok acıktım. Dizlerimde derman kalmadı. |
| `Thirst_Low` | Araz (iç ses) | 3.3 | Boğazım kurudu. Bir şey içmeliyim. |
| `Thirst_Critical` | Araz (iç ses) | 3.4 | Dilim damağım kurudu. Su bulmalıyım. |
| `Fatigue_Low` | Araz (iç ses) | 3.4 | Gözlerim kapanıyor. Dinlenmem lazım. |
| `Fatigue_Critical` | Araz (iç ses) | 3.8 | Ayakta duracak halim yok. Bir yatak lazım. |
| `Night_Falls` | Araz (iç ses) | 3.8 | Hava kararıyor. Gece daha da soğuk olacak. |
| `Storm_Warning` | Araz (iç ses) | 3.1 | Rüzgâr değişti. Bir şey geliyor. |
| `Storm_Begin` | Araz (iç ses) | 3.4 | Fırtına! Kapalı bir yer bulmalıyım. |
| `First_Fire` | Araz (iç ses) | 2.9 | Ateş... Sonunda biraz sıcak. |
| `First_Hot_Can` | Araz (iç ses) | 3.1 | Sıcak yemek. Ne kadar özlemişim. |
| `First_Clothing` | Araz (iç ses) | 3.1 | Daha iyi. Rüzgâr geçmiyor artık. |
| `Lighter_Low` | Araz (iç ses) | 2.8 | Çakmağın gazı bitmek üzere. |
| `Square_First` | Araz (iç ses) | 3.7 | Meydan... Hiç bu kadar sessiz olmamıştı. |
| `Hospital_Warm` | Araz (iç ses) | 3.4 | Burası sıcak. Jeneratör işe yarıyor. |
| `Hospital_Beds` | Araz (iç ses) | 2.9 | Yataklar boş. Herkes çıkmış. |
| `Workshop_Inside` | Araz (iç ses) | 4.1 | Traktör yarım kalmış. Biri bitirmeye çalışmış. |
| `Battery_Taken` | Araz (iç ses) | 3.4 | Şarjlı. Bunu bir yere takmam gerek. |
| `Fuel_Taken` | Araz (iç ses) | 3.1 | Bidon doldu. Bu bir araca yarar. |
| `Resolve_1` | Araz (iç ses) | 3.6 | Beklemek yok. Çıkış yolunu açmam lazım. |
| `Resolve_2` | Araz (iç ses) | 4.1 | Buz yığını gitti. Yolun ucunda tamirhane var. |
| `Hint_Home_1` | Araz (iç ses) | 3.4 | Herkes nerede? Dışarı çıkmam lazım. |
| `Hint_Home_2` | Araz (iç ses) | 4.4 | Buz kapıyı tutuyor. Sıcak bir şey işe yarayabilir. |
| `Hint_Market_1` | Araz (iç ses) | 3.4 | Meydanın kuzeyinde bir market vardı. |
| `Hint_Market_2` | Araz (iç ses) | 5.5 | Marketin kepengi donmuş. Sokaktaki arabalarda bir şeyler olabilir. |
| `Hint_FamilyDoor_1` | Araz (iç ses) | 2.6 | Aile evine gitmem lazım. |
| `Hint_FamilyDoor_2` | Araz (iç ses) | 4.9 | O buz için sıcak su yetmez. Çok daha güçlü bir ısı lazım. |
| `Hint_Message_1` | Araz (iç ses) | 2.9 | Evde bir şey bırakmışlar mı? |
| `Hint_Message_2` | Araz (iç ses) | 3.6 | Babamın masasındaki cihaza bakmalıyım. |
| `Hint_Leave_1` | Araz (iç ses) | 2.7 | Burada daha fazla kalamam. |
| `Hint_Leave_2` | Araz (iç ses) | 3.5 | Dışarı çıkmalıyım. Yol beni bekliyor. |
| `Hint_Pickaxe_1` | Araz (iç ses) | 3.7 | Yol buzla kapalı. Babamın kazması vardı. |
| `Hint_Pickaxe_2` | Araz (iç ses) | 3.4 | Kazma, evin güneyindeki kulübedeydi. |
| `Hint_Dig_1` | Araz (iç ses) | 3.1 | Atölye yolundaki buzu açmalıyım. |
| `Hint_Dig_2` | Araz (iç ses) | 3.3 | Kazmayla o buz yığınını kıracağım. |
| `Hint_Parts_1` | Araz (iç ses) | 5.1 | Traktörü çalıştırmak için üç parça lazım: akü, yakıt, bıçak. |
| `Hint_Parts_2` | Araz (iç ses) | 3.5 | Akü hastanede, yakıt markette olmalı. |
| `Hint_Generator_1` | Araz (iç ses) | 4.3 | Hastanenin dışında bir jeneratör kulübesi vardı. |
| `Hint_Generator_2` | Araz (iç ses) | 4.0 | Sigorta yanmış olmalı. Ambulansa bakmalıyım. |
| `Hint_Workshop_1` | Araz (iç ses) | 3.8 | Büyük kapı donmuş. Çatıya çıkabilirsem... |
| `Hint_Workshop_2` | Araz (iç ses) | 3.3 | Cephedeki merdiven çatıya çıkıyor. |
| `Radio_B4_1` | Radyo | 5.2 | Son tahliye çağrısı. Bölgeden çıkabilecek herkes hemen yola çıksın. |
| `Radio_B6_1` | Radyo | 5.4 | Sesinizi duyan var mı? Kurtarma ekibi yoldadır. Yaklaşıyoruz. |
| `Rec_Shop_1` | Şükrü Amca (kayıt) | 5.1 | Kepengi indirdim ama kimse beklemedi. İtip kakıp girdiler. |
| `Rec_Shop_2` | Şükrü Amca (kayıt) | 6.8 | Raflar boşalırken insanın neye dönüştüğünü gördüm. Hırs... buz kadar soğuk bir şey. |
| `Rec_Shop_3` | Şükrü Amca (kayıt) | 4.6 | Son anda arka kapıdan kaçtım. Defteri bile alamadım. |
| `Rec_Customer_1` | Market müşterisi (kayıt) | 4.5 | Gaz tüpü, konserve, ne bulursam! Hepsini alacağım. |
| `Rec_Customer_2` | Market müşterisi (kayıt) | 4.8 | Bir kez daha gelemem. Bir daha gelemem, anlıyor musun? |
| `Rec_Doctor_1` | Dr. Nurhan (kayıt) | 4.8 | Yatakları boşalttık. Son hastayı da arabaya bindirdik. |
| `Rec_Doctor_2` | Dr. Nurhan (kayıt) | 5.3 | Yedek jeneratör çalışır kalsın istedim. Sigortasına bakamadık. |
| `Rec_Doctor_3` | Dr. Nurhan (kayıt) | 4.1 | Kalan varsa çıkışa doğru yürüsün. Vakit yok. |
| `Rec_Nurse_1` | Hemşire (kayıt) | 3.9 | Son hastayı taşıyoruz... nefes alamıyorum. |
| `Rec_Nurse_2` | Hemşire (kayıt) | 5.0 | Yarın sabah geri döneriz. Evet. Yarın sabah geri döneriz. |
| `Rec_Mechanic_1` | Kadir Usta (kayıt) | 2.4 | Bunu bitiremedim. |
| `Rec_Mechanic_2` | Kadir Usta (kayıt) | 4.4 | Kaçmak zorundayım. Yarım kaldı. Birisi bitirsin. |
| `Op_Shop_1` | Şükrü Amca (sinematik) | 4.8 | Hayırlı sabahlar Araz! Ekmekler taze, annene de götür. |
| `Op_Doctor_1` | Dr. Nurhan (sinematik, telefonda) | 4.9 | Jeneratörün bakımı yine mi seneye kaldı? ... Peki. Peki. |
| `Op_Mechanic_1` | Kadir Usta (sinematik) | 4.9 | Araz! Şu traktörü bir bitireyim, seni tarlaya götürürüm. |
| `Op_Araz_1` | Araz (sinematik, sesli) | 2.6 | Sen önce bitir de Usta! |
| `Op_Radio_1` | Radyo (spiker) | 6.0 | Acil durum duyurusu. Bölgede sıcaklıklar beklenmedik bir hızla düşüyor. |
| `Op_Radio_2` | Radyo (spiker) | 6.1 | Meydandaki araçlarla tahliye başladı. Yalnızca gerekli eşyalarınızı alın. |
| `Op_Father_1` | Mehmet (sinematik) | 4.3 | Herkes meydana gidiyor. Biz de hazırlanalım mı? |
| `Op_Mother_1` | Ayşe (sinematik) | 3.8 | Bu soğuk normal değil, Araz. Korkuyorum. |
| `Op_Araz_2` | Araz (sinematik, sesli) | 4.9 | Panik yapmayın. Bu geçer. Yarın sabaha her şey düzelir. |
| `Op_Father_2` | Mehmet (sinematik) | 3.9 | Radyo yolların kapanabileceğini söylüyor. |
| `Op_Araz_3` | Araz (sinematik, sesli) | 5.2 | Gece yolda kalmak daha tehlikeli. Sobanız var, odununuz var. |
| `Op_Mother_2` | Ayşe (sinematik) | 2.8 | O zaman sen de burada kal. |
| `Op_Araz_4` | Araz (sinematik, sesli) | 4.4 | Evim iki adım ötede. Sabah ilk iş buradayım, söz. |
| `Op_Father_3` | Mehmet (sinematik) | 4.0 | ...Tamam. Bu gece kalıyoruz. Sabah bakarız. |
| `Op_Mother_3` | Ayşe (sinematik) | 2.7 | Sıkı giyin oğlum. Üşüme. |
| `Op_Araz_Sleep` | Araz (iç ses) | 2.5 | Yarın her şey düzelir. |
| `Final_Start_1` | Araz (iç ses) | 2.2 | Hadi... hadi. |
| `Final_Start_2` | Araz (iç ses) | 2.6 | Çalıştı. Bitirdim Usta. |
| `Final_Last` | Araz (iç ses) | 4.2 | Çıkışın tarafındayız demiştin baba. Geliyorum. |

Epilog anlatıcısı (`Epilogue_1..9`, konuşmacı Anlatıcı): metin `Docs/Ses/Replik-Taslagi.md` §7; süre satır uzunluğundan (0,07 sn/harf + 1,2).

## Yönergeler

- **Araz (iç ses):** 15-17 yaşında bir genç; sessiz, yakın mikrofon, fısıltıya yakın ama net; telaşlı ya da dramatik değil, içinden geçen düşünce gibi. Isı/açlık satırlarında nefes hafifçe titrer; orta noktadan sonraki satırlarda ton daha kararlı.
- **Spiker / uzman / kurtarma ekibi (radyo):** resmî ve sakin, net diksiyon; Yayın 1 alarmlı ama panik yok; Yayın 2 ve 5 bir uzmanın ölçülü tonu; Yayın 3 kasaba sakini, nefes nefese, telsizden; Yayın 6 sakin ve umutlu.
- **Anne (Ayşe):** `Message_1`, `Message_3`, `Message_5`: ağlamaklı, suçluluk dolu, kısık ve acele; **baba (Mehmet):** `Message_2`, `Message_4`: kendini toparlamaya çalışan, sert ama sevgi dolu.
- **Kasaba halkı kayıtları:** Şükrü Amca yaşlı ve kırgın; müşteri telaşlı; Dr. Nurhan yorgun ve ölçülü; hemşire nefes nefese, kendini avutan; Kadir Usta yorgun ve pişman.
- Twist: orta noktadan önce çalan hiçbir satırın tonu ailenin gittiğini ele vermemeli.
- **Sinematik (Faz 8):** açılışta Araz sesli konuşur (rahat, güven veren, biraz fazla emin); Ayşe endişeli ve yumuşak, Mehmet tereddütlü ve ağır; kasaba halkının sinematik satırları gündelik ve sıcak. Final iç ses satırları yorgun ve kısık, `Final_Last` sakin bir kararlılıkla. Anlatıcı (epilog) sakin, belgesel tonu, dramatik değil.
