# Sinematik çekim planı ve replikler (Faz 8, Adım 0 taslağı)

Kararlar (2026-12-03): MetaHuman yok, **kamera/siluet çözümü**: yüz hiçbir çekimde görünmez (eller, omuz üstü, sırttan, pencere ardı, gölge, ters ışık). Konuşmalar gerçek kayıt gelene kadar altyazılı sessiz yer tutucu. Sinematikler atlanamaz (Esc yalnızca duraklatır). Kasaba adı geçmez. Kamera konumları 8.D-8.F'de haritada kesinleşir; süreler hedeftir.

Satır kimlikleri `DT_VoiceLines` ve `ST_UI` anahtarı `Voice_<Kimlik>` olur. Konuşmacı renkleri: Araz iç ses (italik), anne/baba (mevcut renkler), kasaba halkı (`TownspersonColor`), radyo (buz mavisi).

## 1. Açılış sinematiği (`LS_Opening`, ~3,5 dk)

### Perde 1: Güneşli kasaba (~1 dk, yaz öğleden sonrası, `music_opening` girer)

| # | Çekim | Süre | Ses / satır |
| --- | --- | --- | --- |
| 1.1 | Havzanın üstünden geniş plan: güneşli kasaba, dağlar, yeşil ağaçlar; kamera yavaşça meydana iner | 10 sn | Rüzgar sakin, kuşlar, uzakta köpek; müzik |
| 1.2 | Sokak, Araz'ın sırtı; omuz üstü takip, elinde file | 6 sn | Adımlar |
| 1.3 | Market önü: Şükrü Amca kepengi kaldırıyor (sırtı dönük, önlüklü), Araz geçerken el sallıyor | 8 sn | `Op_Shop_1` |
| 1.4 | Hastane önü: Dr. Nurhan merdivende telefonla konuşuyor, sırtı kameraya | 8 sn | `Op_Doctor_1` |
| 1.5 | Tamirhane: açık garaj kapısında traktörün altından uzanan bacaklar, bir el sallanır | 8 sn | `Op_Mechanic_1`, `Op_Araz_1` |
| 1.6 | Araz aile evine yürüyor; pencerede sıcak ışık, perde ardında iki gölge | 8 sn | Adımlar, kapı |

### Perde 2: Ani soğuk (~1 dk)

| # | Çekim | Süre | Ses / satır |
| --- | --- | --- | --- |
| 2.1 | Aynı geniş plan: gökyüzü hızla kararıyor, güneş bulutun ardında kayboluyor | 8 sn | Müzik incelir, rüzgar yükselir |
| 2.2 | Yakın: çatı kenarında ilk kar taneleri, saçağa kırağı yayılıyor (kasaba durumu geçişi) | 8 sn | Buz çatırtısı |
| 2.3 | Sokak zemini: buz yerden yayılıyor, araç camı donuyor | 8 sn | Çatırtı |
| 2.4 | Meydan: tahliye araçları, sırtı dönük kalabalık siluetleri araçlara biniyor, kar artıyor | 12 sn | Motorlar, kalabalık uğultusu, `Op_Radio_1`, `Op_Radio_2` |
| 2.5 | Aile evi penceresi dışarıdan: içeride radyonun ışığı, kar camı kaplıyor | 8 sn | Radyo içeriden, boğuk |

### Perde 3: Aile evinde ikna (~1,5 dk, akşam, sıcak iç ışık)

Kamera yüz göstermez: masadaki eller, çay bardağı, sobanın ışığında sırtlar, buğulu camda yansıma, duvardaki gölgeler.

| # | Çekim | Süre | Ses / satır |
| --- | --- | --- | --- |
| 3.1 | Masada babanın eli radyonun sesini kısıyor | 6 sn | `Op_Father_1` |
| 3.2 | Annenin elleri çay bardağını sıkıca tutuyor | 6 sn | `Op_Mother_1` |
| 3.3 | Araz'ın sırtı, annesine doğru eğiliyor; elini omzuna koyuyor | 8 sn | `Op_Araz_2` |
| 3.4 | Pencere camında üç bulanık yansıma, dışarıda kar | 8 sn | `Op_Father_2`, `Op_Araz_3` |
| 3.5 | Duvarda gölgeler; anne ayağa kalkar | 6 sn | `Op_Mother_2`, `Op_Araz_4` |
| 3.6 | Babanın eli uzun bir süre masada durur, sonra radyoyu kapatır | 8 sn | `Op_Father_3` |
| 3.7 | Kapı eşiği, içeriden: Araz'ın sırtı, annenin eli atkısını düzeltiyor | 8 sn | `Op_Mother_3` |
| 3.8 | Dışarı: gece, kar; Araz'ın sırtı kendi evine yürüyor, ayak izleri | 10 sn | Rüzgar |
| 3.9 | Araz'ın odası: soba sönük, yatağa uzanan siluet; kamera pencereye kayar, kar | 10 sn | `Op_Araz_Sleep` |
| 3.10 | Kararma | 4 sn | Sessizlik, uyanışa geçiş (Yayın 1) |

**Twist kontrolü:** ailenin Araz'ın kapısına gelişi, kapıyı çalması ya da gidişi hiçbir çekimde yok. Son kare Araz'ın uykuya dalışı.

### Açılış replikleri (onayınıza)

| Kimlik | Konuşan | Metin |
| --- | --- | --- |
| `Op_Shop_1` | Şükrü Amca | Hayırlı sabahlar Araz! Ekmekler taze, annene de götür. |
| `Op_Doctor_1` | Dr. Nurhan (telefonda) | Jeneratörün bakımı yine mi seneye kaldı? ... Peki. Peki. |
| `Op_Mechanic_1` | Kadir Usta | Araz! Şu traktörü bir bitireyim, seni tarlaya götürürüm. |
| `Op_Araz_1` | Araz | Sen önce bitir de Usta! |
| `Op_Radio_1` | Spiker (radyo) | Acil durum duyurusu. Bölgede sıcaklıklar beklenmedik bir hızla düşüyor. |
| `Op_Radio_2` | Spiker (radyo) | Meydandaki araçlarla tahliye başladı. Yalnızca gerekli eşyalarınızı alın. |
| `Op_Father_1` | Mehmet | Herkes meydana gidiyor. Biz de hazırlanalım mı? |
| `Op_Mother_1` | Ayşe | Bu soğuk normal değil, Araz. Korkuyorum. |
| `Op_Araz_2` | Araz | Panik yapmayın. Bu geçer. Yarın sabaha her şey düzelir. |
| `Op_Father_2` | Mehmet | Radyo yolların kapanabileceğini söylüyor. |
| `Op_Araz_3` | Araz | Gece yolda kalmak daha tehlikeli. Sobanız var, odununuz var. |
| `Op_Mother_2` | Ayşe | O zaman sen de burada kal. |
| `Op_Araz_4` | Araz | Evim iki adım ötede. Sabah ilk iş buradayım, söz. |
| `Op_Father_3` | Mehmet | ...Tamam. Bu gece kalıyoruz. Sabah bakarız. |
| `Op_Mother_3` | Ayşe | Sıkı giyin oğlum. Üşüme. |
| `Op_Araz_Sleep` | Araz (iç ses) | Yarın her şey düzelir. |

Notlar: Dr. Nurhan'ın satırı hastane notundaki ertelenen bakımı, Kadir Usta'nınki yarım kalan traktörü önceden tanıtır. Ayşe'nin "Üşüme" sözü sesli mesajdaki "Sakın üşüme"ye bağlanır. Radyo satırlarında olgusal iklim iddiası yok (kurgunun tonu).

## 2. Final sürüş ve çıkış (`LS_FinalDrive`, ~75 sn + manzara)

| # | Çekim | Süre | Ses / satır |
| --- | --- | --- | --- |
| F.0 | **Oynanış:** tamirhanede traktörde "Çalıştır" basılı tutulur; motor iki kez öksürür, üçüncüde tutar | oyuncuya bağlı | `Final_Start_1` (öksürünce), `Final_Start_2` (çalışınca) |
| F.1 | Kararma ve açılma: garaj kapısından çıkan traktörün farları, kar savruluyor | 8 sn | Motor |
| F.2 | Yol boyunca alçak yan çekim, tekerlekler karı eziyor (rayda) | 8 sn | Motor, rüzgar |
| F.3 | Çıkış koridoru: buz duvarı farların ışığında, traktör yaklaşıyor | 8 sn | Motor yükselir |
| F.4 | Bıçak buza giriyor: parçalar dağılıyor, kar tozu (iki açı) | 10 sn | `ice_smash` ard arda |
| F.5 | Toz dağılır, geçit açık; `ExitOpen` set edilir | 6 sn | Yayın 6 (`Radio_B6_1`) net, final müziği girer |
| F.6 | Kamera traktörün üstünden geçidin ötesine yükselir: ufka kadar donmuş ova, sis, uzakta tek sıcak ışık | 15 sn | Müzik |
| F.7 | Araz'ın eli el radyosunu tutuyor (silüet), ışığa doğru | 8 sn | `Final_Last` |
| F.8 | Kararma, epiloga geçiş | 4 sn | Müzik sürer |

| Kimlik | Konuşan | Metin |
| --- | --- | --- |
| `Final_Start_1` | Araz (iç ses) | Hadi... hadi. |
| `Final_Start_2` | Araz (iç ses) | Çalıştı. Bitirdim Usta. |
| `Final_Last` | Araz (iç ses) | Çıkışın tarafındayız demiştin baba. Geliyorum. |

Kurtulup kurtulmadığı açık kalır (GDD).

## 3. Epilog (`LS_Epilogue`, ~80 sn) ve "Gerçek ve kurgu"

Altı nokta, her biri ~12 sn: meydan, market önü, Araz'ın evi, aile evi, hastane, tamirhane. Her noktada sabit kare: önce güneşli hal, aynı karede yumuşak geçişle donmuş hal (kar yayılır, ışık soğur). Anlatıcı `Epilogue_1..9` (Faz 7 sürümü, `Docs/Kaynaklar.md`), final müziği sürer. Ardından "Gerçek ve kurgu" ekranı (`Facts_*`), sonra ana menü. Kredi ekranı Faz 9.

| Nokta | Satırlar |
| --- | --- |
| Meydan | `Epilogue_1`, `Epilogue_2` |
| Market önü | `Epilogue_3` |
| Araz'ın evi | `Epilogue_4` |
| Aile evi | `Epilogue_5` |
| Hastane | `Epilogue_6`, `Epilogue_7` |
| Tamirhane | `Epilogue_8`, `Epilogue_9` |

## 4. Figür listesi (8.C)

Araz (mont, atkı), Ayşe (uzun hırka, eşarp), Mehmet (yelek, kasket), Şükrü Amca (önlük), Dr. Nurhan (beyaz önlük), Kadir Usta (iş tulumu), 2-3 yoldan geçen / tahliye kalabalığı (montlu siluetler, renk varyantları). Animasyonlar: yürüme, bekleme, el sallama, kepenk kaldırma, telefonla konuşma, traktör altında uzanma, oturma ve el hareketleri, ayağa kalkma, yatağa uzanma, araca binme.
