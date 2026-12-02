# Faz 7 replik taslağı (onay bekliyor, 2026-12-02)

Bu belge Faz 7 Adım 0'dır: oyuncunun duyacağı/göreceği yeni metinler. Onaydan sonra GDD "Faz 7 metinleri"ne, `setup_narration.py` `LINES`'a ve `ST_UI`'a işlenir. Satır kimlikleri İngilizce, metin Türkçedir. Kayıtlar gerçek insanlar tarafından yapılacak (karar 2026-12-02); kayıt listesi `Kayit-Listesi.md`'de olgunlaşır.

## 1. İç ses: durum ve duygu (Araz)

| Kimlik | Tetik | Metin |
| --- | --- | --- |
| `Cold_25` | Isı ilk kez 25'in altına inince | Parmaklarım uyuştu. Isınmam lazım. |
| `Cold_10` | Isı ilk kez 10'un altına inince | Çok üşüyorum. Hemen bir ateş bulmalıyım. |
| `Cold_Recover` | 25 altından 60 üstüne çıkınca | Biraz daha iyi. Neyse ki. |
| `Hunger_Low` | Açlık eşiği (30) | Midem kazınıyor. Yiyecek bir şey lazım. |
| `Hunger_Critical` | Açlık 10 altı | Çok acıktım. Dizlerimde derman kalmadı. |
| `Thirst_Low` | Susuzluk eşiği (30) | Boğazım kurudu. Bir şey içmeliyim. |
| `Thirst_Critical` | Susuzluk 10 altı | Dilim damağım kurudu. Su bulmalıyım. |
| `Fatigue_Low` | Yorgunluk eşiği | Gözlerim kapanıyor. Dinlenmem lazım. |
| `Fatigue_Critical` | Yorgunluk 10 altı | Ayakta duracak halim yok. Bir yatak lazım. |
| `Night_Falls` | İlk akşam | Hava kararıyor. Gece daha da soğuk olacak. |
| `Storm_Warning` | Fırtınadan 30 sn önce | Rüzgâr değişti. Bir şey geliyor. |
| `Storm_Begin` | Fırtına başlayınca (dışarıdaysa) | Fırtına! Kapalı bir yer bulmalıyım. |
| `First_Fire` | İlk kez ateş yanınca | Ateş... Sonunda biraz sıcak. |
| `First_Hot_Can` | İlk sıcak konserve | Sıcak yemek. Ne kadar özlemişim. |
| `First_Clothing` | İlk giysi giyince | Daha iyi. Rüzgâr geçmiyor artık. |
| `Lighter_Low` | Çakmakta 3 kullanım kalınca | Çakmağın gazı bitmek üzere. |

## 2. İç ses: yer ve an

| Kimlik | Tetik | Metin |
| --- | --- | --- |
| `Square_First` | Meydana ilk varış | Meydan... Hiç bu kadar sessiz olmamıştı. |
| `Hospital_Warm` | Jeneratör çalışırken hastaneye ilk giriş | Burası sıcak. Jeneratör işe yarıyor. |
| `Hospital_Beds` | Hastane iç mekânına ilk giriş (elektrik varken) | Yataklar boş. Herkes çıkmış. |
| `Workshop_Inside` | Tamirhane içine ilk giriş | Traktör yarım kalmış. Biri bitirmeye çalışmış. |
| `Battery_Taken` | Şarjlı aküyü alınca | Şarjlı. Bunu bir yere takmam gerek. |
| `Fuel_Taken` | Dolu bidonu alınca | Bidon doldu. Bu bir araca yarar. |
| `Resolve_1` | Orta noktadan sonraki ilk dinlenme/ateş | Beklemek yok. Çıkış yolunu açmam lazım. |
| `Resolve_2` | `WorkshopRoadOpen` olunca | Buz yığını gitti. Yolun ucunda tamirhane var. |

(Mevcut ve onaylı: `Message_After_1/2`, `FamilyHouse_*`, `Shutter_*`, `Generator_*`, `Vehicle_*` vb.)

## 3. İç ses: takılma ipuçları (90 sn ve 3 dk, bayrak durumuna göre; ekran yazısı kalkar)

İlk seviye (90 sn) yönü söyler, ikinci seviye (3 dk) biraz daha açık olur; hiçbiri çözümü adım adım öğretmez, harita/hedef işareti yok.

| Durum (bekleyen adım) | Seviye 1 (`Hint_<Adım>_1`) | Seviye 2 (`Hint_<Adım>_2`) |
| --- | --- | --- |
| Araz'ın kapısı (`Home`) | Herkes nerede? Dışarı çıkmam lazım. | Buz kapıyı tutuyor. Sıcak bir şey işe yarayabilir. |
| Market kapalı (`Market`) | Meydanın kuzeyinde bir market vardı. | Marketin kepengi donmuş. Sokaktaki arabalarda bir şeyler olabilir. |
| Aile evi kapısı (`FamilyDoor`) | Aile evine gitmem lazım. | O buz için sıcak su yetmez. Çok daha güçlü bir ısı lazım. |
| Evin içi, mesaj dinlenmedi (`Message`) | Evde bir şey bırakmışlar mı? | Babamın masasındaki cihaza bakmalıyım. |
| Mesaj dinlendi, çıkılmadı (`Leave`) | Burada daha fazla kalamam. | Dışarı çıkmalıyım. Yol beni bekliyor. |
| Kazma alınmadı (`Pickaxe`) | Yol buzla kapalı. Babamın kazması vardı. | Kazma, evin güneyindeki kulübedeydi. |
| Kazma var, yol kapalı (`Dig`) | Atölye yolundaki buzu açmalıyım. | Kazmayla o buz yığınını kıracağım. |
| Yol açık, parça eksik (`Parts`) | Traktörü çalıştırmak için üç parça lazım: akü, yakıt, bıçak. | Akü hastanede, yakıt markette olmalı. |
| Hastane, elektrik yok (`Generator`) | Hastanenin dışında bir jeneratör kulübesi vardı. | Sigorta yanmış olmalı. Ambulansa bakmalıyım. |
| Tamirhane, kapı donmuş (`Workshop`) | Büyük kapı donmuş. Çatıya çıkabilirsem... | Cephedeki merdiven çatıya çıkıyor. |

## 4. Radyo (spiker/telsiz)

| Kimlik | Tetik | Metin |
| --- | --- | --- |
| `Radio_B4_1` | Fırtına öncesi (GDD Yayın 4, spiker) | Son tahliye çağrısı. Bölgeden çıkabilecek herkes hemen yola çıksın. |
| `Radio_B6_1` | Final (GDD Yayın 6, kurtarma ekibi, net sinyal) | Sesinizi duyan var mı? Kurtarma ekibi yoldadır. Yaklaşıyoruz. |

Yayın 1, 2, 3, 5 onaylı ve değişmedi. Yayın 2 (okyanus akıntısı, kırılma beklenmiyordu) kaynağı: IPCC AR6 WGI (2021, Ch.9 ve SPM): AMOC'un 21. yüzyılda zayıflaması "very likely"; 2100'den önce ani çöküş olmayacağına "medium confidence". Yayın 5 (emisyon azaltımı yavaşlatma şansı): IPCC SROCC (2019) ve AR6 WGI. Künyeler Faz 9'da yeniden doğrulanır.

## 5. Kasaba halkı kayıtları (5 cihaz, `Recording`, konuşmacı: kasaba halkı)

Tonlar: kayıtlar acelelidir, sesler yorgun, arka planda hışırtı.

**Market kasası, Şükrü Amca** (`Rec_Shop_1..3`)
1. Kepengi indirdim ama kimse beklemedi. İtip kakıp girdiler.
2. Raflar boşalırken insanın neye dönüştüğünü gördüm. Hırs... buz kadar soğuk bir şey.
3. Son anda arka kapıdan kaçtım. Defteri bile alamadım.

**Marketin içi, müşteri** (`Rec_Customer_1..2`)
1. Gaz tüpü, konserve, ne bulursam! Hepsini alacağım.
2. Bir kez daha gelemem. Bir daha gelemem, anlıyor musun?

**Hastane masası, Dr. Nurhan** (`Rec_Doctor_1..3`)
1. Yatakları boşalttık. Son hastayı da arabaya bindirdik.
2. Yedek jeneratör çalışır kalsın istedim. Sigortasına bakamadık.
3. Kalan varsa çıkışa doğru yürüsün. Vakit yok.

**Hastane hemşire istasyonu, hemşire** (`Rec_Nurse_1..2`)
1. Son hastayı taşıyoruz... nefes alamıyorum.
2. Yarın sabah geri döneriz. Evet. Yarın sabah geri döneriz.

**Tamirhane tezgâhı, Kadir Usta** (`Rec_Mechanic_1..2`)
1. Bunu bitiremedim.
2. Kaçmak zorundayım. Yarım kaldı. Birisi bitirsin.

## 6. Yazılı notlar (3, "Oku"; metinler GDD'de onaylı)

- **Market:** Şükrü Amca'nın kasadaki notu, başlık "Veresiye defteri" (`Note_Shop`).
- **Hastane:** Dr. Nurhan'ın masadaki raporu, başlık "Rapor" (`Note_Hospital`).
- **Tamirhane:** Kadir Usta'nın defteri, başlık "Usta'nın defteri" (`Note_Workshop`).

## 7. Epilog anlatıcısı (60-90 sn, ~9 satır) ve "Gerçek ve kurgu" metni (taslak; üretim Faz 8)

Her olgusal satırın sonunda kaynak; belirsizlik "bilim insanlarına göre" ile verilir.

| Kimlik | Metin | Kaynak |
| --- | --- | --- |
| `Epilogue_1` | Az önce yaşadığınız, bir gecede donan dünya bir kurgudur. | Kurgu açıklaması |
| `Epilogue_2` | Bilim, tek bir gecede dünyayı kaplayan bir buzul çağı öngörmüyor. | AR6 WGI SPM (2021): öngörülen değişimler kademeli; böyle bir senaryo yok |
| `Epilogue_3` | Gerçek olan şu: Dünya, sanayi öncesine göre yaklaşık bir derece ısındı ve bunun insan faaliyetlerinden kaynaklandığı artık tartışma konusu değil. | AR6 WGI SPM A.1: 2011-2020 için 1,09 °C [0,95-1,20]; "insan etkisi tartışmasız" |
| `Epilogue_4` | Buzullar eriyor, deniz seviyesi yükseliyor, aşırı hava olayları sıklaşıyor. | AR6 WGI SPM A.1-A.4 |
| `Epilogue_5` | Atlantik'teki büyük okyanus akıntı sisteminin bu yüzyıl boyunca zayıflaması bekleniyor. Bilim insanlarına göre ani bir çöküş için ise belirsizlik sürüyor. | AR6 WGI SPM B.2/Ch.9; SROCC (2019) |
| `Epilogue_6` | Ne kadar ısınacağımız, bugün ne kadar sera gazı saldığımıza bağlı. | AR6 WGI SPM D.1 (kümülatif CO2 - sıcaklık ilişkisi) |
| `Epilogue_7` | Emisyonları hızla azaltmak, enerjiyi verimli kullanmak, yenilenebilir enerjiye geçmek ve doğal alanları korumak riski azaltır. | AR6 WGIII SPM (2022) |
| `Epilogue_8` | Bireysel tercihlerimiz, toplulukların çabası ve iklim politikaları birlikte fark yaratır. | AR6 WGIII SPM C (talep tarafı ve politika) |
| `Epilogue_9` | Bu hikâye bir uyarı. Hâlâ seçebiliriz. | Kurgu / çağrı |

**"Gerçek ve kurgu" ekranı** (epilogun yanında, kısa iki sütun): *Kurgu:* tek gecede donan dünya, kasaba ve karakterler. *Gerçek:* insan kaynaklı ısınma, artan aşırı hava olayları, zayıflaması beklenen okyanus akıntıları, emisyon azaltımının riski düşürdüğü; kaynaklar: IPCC AR6 WGI/WGIII SPM, SROCC.

## 8. Not: ek açıklama

- Yeni 16 + 8 durum satırı, 20 ipucu satırı, 2 radyo satırı ve 12 kasaba halkı kayıt satırı toplam 58 yeni satırdır; epilog 9 satır ayrıdır.
- Twist koruması: hiçbir satır orta noktadan önce ailenin gittiğini ima etmez. `Hospital_Beds` ("Herkes çıkmış") ve `Resolve_*` kasaba/çıkış ile ilgilidir; `Hint_Leave` yalnızca mesaj dinlendikten sonra devreye girer.
