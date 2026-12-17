# Buzuliyet: Seslendirme Rehberi

Tarih: 2026-12-17. Oyunda sesle duyulacak tüm replikler, her biri için duygu ve söyleyiş yönergesiyle. Metinler oyunun kaynağından (`Source_Art/Narration/setup_narration.py`, `setup_credits.py`) alınmıştır; altyazı aynen bu metindir, **kelime değiştirmeden** okunmalıdır. Değiştirmek istenen satır önce betikte/GDD'de güncellenir.

## 1. Genel kurallar

- **Dosya:** her satır tek WAV, adı satır kimliği (`Cold_25.wav`). 48 kHz, 24 bit, mono, yaklaşık -18 LUFS, baş ve sonda 0,1 sn sessizlik. Yer: `Source_Art/Audio/Voice/`.
- **Temiz kaydet:** telsiz tonu (alçak geçiren filtre), cızırtı ve fırtınada kısılma oyunda eklenir. Sese efekt, yankı, müzik ya da hışırtı **basma**.
- **Süre:** "hedef" tablodaki yer tutucu süredir. Gerçek dosya uzunsa altyazı o kadar kalır ve sıradaki satır bekler. "En fazla" yazan satırlar sinematik içindedir; aşılırsa ses görüntünün gerisine düşer.
- **Aynı karakter tek oturumda** kaydedilsin; mikrofon mesafesi ve oda değişmesin. Fısıltı ile bağırma arasında dosyaları sonradan aşırı eşitleme: sessiz satır sessiz kalmalı.
- **Abartma yok.** Oyunun dili sessizlik: duygu büyük ses yerine nefes, duraksama ve sesin kırılmasıyla verilir.
- **Metindeki işaretler:** `...` gerçek bir duraksama (0,3-0,8 sn) ya da sözün sönmesidir; "üç nokta" gibi düz geçilmez.
- **Her satırdan 2-3 deneme** al (sade, biraz daha duygulu, biraz daha kısık) ve oyunda dinleyerek seç.
- **Twist koruması:** boş ev sahnesinden önce duyulan hiçbir satır (iç ses, radyo, kayıtlar) "beni bırakıp gittiler" tınısı taşımamalı. Araz ailesinin evde beklediğine inanıyor.

**Kayıtlar gelince (teknik not):** oyunda `DT_VoiceLines` tablosunun `Sound` sütunu dolunca ses çalar. Dosyaları içe aktarıp bu sütuna bağlayan betik **henüz yazılmadı**; ayrıca `setup_narration.py` tabloyu `Sound` boş olarak yeniden kurduğu için bağlama adımı bunu korumalıdır.

## 2. Karakterler ve oyuncu seçimi

| Karakter | Satır | Ses profili (öneri) |
| --- | --- | --- |
| Araz | 84 | Genç yetişkin erkek (GDD), 20'li yaşların başı. Sade, "kahraman" değil; oyuncu kendini yerine koyabilmeli |
| Ayşe (anne) | 6 | 45-60 yaş kadın. Sıcak, evhamlı; kayıtta dağılmış |
| Mehmet (baba) | 5 | 50-65 yaş erkek. Alçak, ağır, az konuşan |
| Spiker | 6 | 30-50 yaş. Net diksiyon, resmî haber sesi |
| Uzman | 5 | 40-60 yaş. Ölçülü, anlatan, sakin |
| Kasaba sakini (telsiz) | 2 | Yetişkin, herhangi bir cinsiyet; nefes nefese |
| Kurtarma ekibi | 1 | Yetişkin; güven veren, diri |
| Şükrü Amca | 4 | 60+ erkek. Tok, hafif şiveli olabilir |
| Market müşterisi | 2 | 30-45 yaş; telaşlı |
| Dr. Nurhan | 4 | 40-55 yaş, kadın (öneri). Yorgun ama otoriter |
| Hemşire | 2 | 25-35 yaş, kadın (öneri) |
| Kadir Usta | 3 | 50-65 erkek. Kalın, yorgun, az sözlü |
| Anlatıcı (epilog) | 9 | Belgesel anlatıcısı; diğer karakterlerin hiçbirine benzemesin |

Toplam 13 ses. Küçük roller (sakin, kurtarma, müşteri, hemşire) aynı kişilerce farklı tonla okunabilir; Araz, Ayşe, Mehmet ve Anlatıcı ayrı kişiler olmalı.

**Araz'ın sesinin üç hali:** (1) *Sesli* (yalnızca açılış sinematiği, sıcak gün, henüz üşümüyor): rahat, güven veren, biraz fazla emin. (2) *İç ses, ilk yarı:* yakın mikrofon, fısıltıya yakın, merak ve endişe; hâlâ umutlu. (3) *İç ses, ikinci yarı* (aile evinden sonra): aynı mesafe, daha alçak perde, daha az soru tınısı, kararlı. İç ses her zaman "kafasının içinden geçen"dir; karşısında biri varmış gibi konuşulmaz.

## 3. Açılış sinematiği (kayıt sırasıyla, oyundaki ilk sesler)

Sıcak, güneşli bir gün; kasaba halkı burada tanıtılır. Yüzler hiç görünmez, bütün karakter sesle kurulur. Ses temiz ve açık.

#### `Op_Shop_1` · hedef 4.8 sn, en fazla 6.8 sn
> Hayırlı sabahlar Araz! Ekmekler taze, annene de götür.

- **Ne zaman:** Market önünde kepenk açarken Araz geçiyor
- **Duygu:** Neşeli, babacan, sıradan bir sabah
- **Nasıl söylenmeli:** Sokağın karşısına seslenir gibi, yüksek ve sıcak. "Araz!" üzerinde yükselir; "annene de götür" daha alçak, samimi. (Kayıttaki kırgın halinin tam tersi.)

#### `Op_Doctor_1` · hedef 4.9 sn, en fazla 7.4 sn
> Jeneratörün bakımı yine mi seneye kaldı? ... Peki. Peki.

- **Ne zaman:** Hastane merdiveninde telefonda
- **Duygu:** Sabrı tükenmiş, sonunda boyun eğen
- **Nasıl söylenmeli:** İlk cümlede bastırılmış sitem ("yine mi"). Ardından karşıyı dinleyen 0,8-1 sn sessizlik. İlk "Peki" kuru, ikincisi daha kısık ve vazgeçmiş.

#### `Op_Mechanic_1` · hedef 4.9 sn, en fazla 4.0 sn
> Araz! Şu traktörü bir bitireyim, seni tarlaya götürürüm.

- **Ne zaman:** Traktörün altından sesleniyor
- **Duygu:** Keyifli, takılgan
- **Nasıl söylenmeli:** Yatarak bir şeyle uğraşan adam: hafif zorlanmış nefes, boğuk ama neşeli. "Araz!" kısa. Bu söz finalde karşılık bulacağı için akılda kalmalı. Pencere dar: hızlı söyle (aşarsa Araz'ın karşılığı biraz gecikir).

#### `Op_Araz_1` · hedef 2.6 sn, en fazla 5 sn
> Sen önce bitir de Usta!

- **Ne zaman:** Kadir Usta'ya yürürken karşılık veriyor
- **Duygu:** Gülerek takılma
- **Nasıl söylenmeli:** Sesli, hafif bağırarak, gülümseyerek. "Sen önce bitir" üzerinde alaycı vurgu; oyundaki en hafif Araz satırı.

#### `Op_Radio_1` · hedef 6.0 sn
> Acil durum duyurusu. Bölgede sıcaklıklar beklenmedik bir hızla düşüyor.

- **Ne zaman:** Meydanda tahliye; radyo yayını
- **Duygu:** Resmî, ciddi ama henüz panik yok
- **Nasıl söylenmeli:** Haber spikeri temposu. "beklenmedik bir hızla" hafif vurgulu. Düz ve net, cümle sonu aşağı.

#### `Op_Radio_2` · hedef 6.1 sn, en fazla 10 sn
> Meydandaki araçlarla tahliye başladı. Yalnızca gerekli eşyalarınızı alın.

- **Ne zaman:** Araçlar doluyor
- **Duygu:** Resmî, bir tık daha acil
- **Nasıl söylenmeli:** Önceki satırdan hafif hızlı. "Yalnızca gerekli eşyalarınızı" tane tane; talimat tonu.

#### `Op_Father_1` · hedef 4.3 sn, en fazla 6.9 sn
> Herkes meydana gidiyor. Biz de hazırlanalım mı?

- **Ne zaman:** Aile evinde masada, radyoyu kısarken
- **Duygu:** Tereddütlü, sorumluluk hisseden
- **Nasıl söylenmeli:** Alçak, ağır. İlk cümle bilgi verir gibi; "hazırlanalım mı?" gerçekten karar arayan, oğluna soran bir soru.

#### `Op_Mother_1` · hedef 3.8 sn, en fazla 6.4 sn
> Bu soğuk normal değil, Araz. Korkuyorum.

- **Ne zaman:** Çay bardağını sıkarken
- **Duygu:** Sezgisel korku
- **Nasıl söylenmeli:** Kısık, neredeyse kendine. "normal değil, Araz" arasında küçük duraksama; "Korkuyorum" çıplak ve dürüst, dramatik değil.

#### `Op_Araz_2` · hedef 4.9 sn, en fazla 7.4 sn
> Panik yapmayın. Bu geçer. Yarın sabaha her şey düzelir.

- **Ne zaman:** Annesine eğilip elini omzuna koyar
- **Duygu:** Güven veren, fazla emin
- **Nasıl söylenmeli:** Yumuşak ve sakin, gülümseyen ses. "Bu geçer" rahat bir kesinlikle. Oyuncu sonradan bu cümleden utanacak; samimi olmalı, umursamaz değil.

#### `Op_Father_2` · hedef 3.9 sn, en fazla 3.9 sn
> Radyo yolların kapanabileceğini söylüyor.

- **Ne zaman:** Pencere önünde
- **Duygu:** Kaygılı uyarı
- **Nasıl söylenmeli:** Kuru, düz; oğluyla çatışmak istemeyen biri. Sonu havada kalabilir.

#### `Op_Araz_3` · hedef 5.2 sn, en fazla 5.4 sn
> Gece yolda kalmak daha tehlikeli. Sobanız var, odununuz var.

- **Ne zaman:** Babasına karşılık
- **Duygu:** İkna edici, mantıklı
- **Nasıl söylenmeli:** Biraz hızlı, hazır cevap. "Sobanız var, odununuz var" sayar gibi, rahatlatıcı.

#### `Op_Mother_2` · hedef 2.8 sn, en fazla 2.4 sn
> O zaman sen de burada kal.

- **Ne zaman:** Anne ayağa kalkar
- **Duygu:** Yalvarış, ayrılmak istememe
- **Nasıl söylenmeli:** Kısa, yumuşak. "sen de" üzerinde hafif vurgu. Oyunun en önemli ekilen cümlelerinden. Pencere dar: uzun duraksama yok.

#### `Op_Araz_4` · hedef 4.4 sn, en fazla 5.4 sn
> Evim iki adım ötede. Sabah ilk iş buradayım, söz.

- **Ne zaman:** Kapıya yönelirken
- **Duygu:** Sevecen, geçiştiren
- **Nasıl söylenmeli:** Hafif ve sıcak. "söz" küçük bir duraksamadan sonra, gülümseyerek. Bu söz tutulamayacak.

#### `Op_Father_3` · hedef 4.0 sn, en fazla 7.4 sn
> ...Tamam. Bu gece kalıyoruz. Sabah bakarız.

- **Ne zaman:** Babanın eli masada uzun süre durur
- **Duygu:** İsteksiz kabulleniş
- **Nasıl söylenmeli:** Baştaki `...` uzun bir nefes. "Tamam" ağır; "Sabah bakarız" kendini de ikna etmeye çalışır gibi kısık.

#### `Op_Mother_3` · hedef 2.7 sn, en fazla 8 sn
> Sıkı giyin oğlum. Üşüme.

- **Ne zaman:** Kapı eşiğinde atkısını düzeltirken
- **Duygu:** Şefkat
- **Nasıl söylenmeli:** Yakın mesafe, çok yumuşak. "Üşüme" alçalarak. **Sesli mesajdaki "Sakın üşüme" ile aynı melodide** okunmalı; oyuncu bağlantıyı kulaktan kurmalı.

#### `Op_Araz_Sleep` · hedef 2.5 sn, en fazla 5 sn
> Yarın her şey düzelir.

- **Ne zaman:** Yatağa uzanır, uykuya dalar
- **Duygu:** Yorgun huzur
- **Nasıl söylenmeli:** İç ses. Yarı uykuda, kelimeler ağırlaşır, sonu erir.

## 4. Uyanış ve radyo yayınları

Yayın 1-5, otomatik istasyonda dönen **geceden kalma kayıtlardır**; yalnızca Yayın 6 canlıdır. Cızırtı ve telsiz tonu oyunda eklenir.

### Yayın 1 (spiker, uyanışta)

#### `Radio_B1_1` · hedef 3.4 sn
> Bu bir acil durum yayınıdır.

- **Ne zaman:** Araz uyanırken ilk ses
- **Duygu:** Mesafeli, resmî alarm
- **Nasıl söylenmeli:** Döngü kaydı gibi: düz, eşit vurgulu, insani tepki yok.

#### `Radio_B1_2` · hedef 4.0 sn
> Sıcaklıklar dünya genelinde hızla düşüyor.

- **Ne zaman:** Aynı yayın
- **Duygu:** Ciddi
- **Nasıl söylenmeli:** "dünya genelinde" vurgulu; haber tonu korunur.

#### `Radio_B1_3` · hedef 4.4 sn
> Sığınabilecek durumdaysanız içeride kalın.

- **Ne zaman:** Aynı yayın
- **Duygu:** Uyarıcı, sakinleştirici
- **Nasıl söylenmeli:** Bir tık yavaş; "içeride kalın" net ve kesin.

### Yayın 2 (uzman, Araz evden ilk çıktığında)

#### `Radio_B2_1` · hedef 8.0 sn
> Bilim insanları yıllardır, ısınan iklimle birlikte Atlantik'teki büyük okyanus akıntı sisteminin zayıflayacağını söylüyordu.

- **Ne zaman:** Kapı açıldıktan sonra
- **Duygu:** Ölçülü, düşünceli
- **Nasıl söylenmeli:** Röportaj veren bilim insanı; ders anlatır gibi değil, konuşur gibi. Uzun cümle: "Bilim insanları yıllardır" sonrası ve "iklimle birlikte" sonrası iki küçük nefes.

#### `Radio_B2_2` · hedef 4.4 sn
> Ama bu hızda bir kırılmayı kimse beklemiyordu.

- **Ne zaman:** Devamı
- **Duygu:** Sarsılmışlık
- **Nasıl söylenmeli:** "Ama" öncesi duraksama. "kimse beklemiyordu" daha alçak; profesyonel sesin altında şaşkınlık.

### Yayın 3 (kasaba sakini, markete ilk girişte)

#### `Radio_B3_1` · hedef 3.0 sn
> Meydandayız, kimse var mı?

- **Ne zaman:** Market kepengi kalkıp içeri girilince
- **Duygu:** Umutla arayan, yorgun
- **Nasıl söylenmeli:** El telsizine konuşur gibi, nefes nefese. "kimse var mı?" yükselerek; sonunda kısa bir bekleyiş.

#### `Radio_B3_2` · hedef 4.4 sn
> Çıkış yolu hâlâ açık ama uzun sürmez...

- **Ne zaman:** Devamı; yayın kesilir
- **Duygu:** Acele, kaygı
- **Nasıl söylenmeli:** Hızlı. "ama uzun sürmez..." cümle **ortasından kopmuş** gibi; sonu yumuşatma.

### Yayın 4 (spiker, ilk fırtınadan önce)

#### `Radio_B4_1` · hedef 5.2 sn
> Son tahliye çağrısı. Bölgeden çıkabilecek herkes hemen yola çıksın.

- **Ne zaman:** Fırtına uyarısında (yaklaşık 30 sn önce)
- **Duygu:** Acil, kesin
- **Nasıl söylenmeli:** Yayın 1'deki spiker, daha gergin ve hızlı. "Son" ve "hemen" vurgulu. Panik yok.

### Yayın 5 (uzman, boş evden çıkarken)

Araz az önce ailesinin mesajını dinledi; ses teselli etmez ama suçlamaz da. Üç satır tek konuşma gibi aynı oturumda okunmalı.

#### `Radio_B5_1` · hedef 8.4 sn
> Bilim insanlarına göre emisyonların hızla azaltılması, bu akıntı sisteminin zayıflamasını yavaşlatma ve ani bir kırılma riskini azaltma şansı veriyordu.

- **Ne zaman:** Mesajdan sonra, kapıya yaklaşınca
- **Duygu:** Üzgün ama açık
- **Nasıl söylenmeli:** Yavaş, tane tane. "Bilim insanlarına göre" net duyulmalı (belirsizlik ifadesi yutulmaz). Uzun cümlede iki nefes.

#### `Radio_B5_2` · hedef 4.8 sn
> Yıllarca süren emisyonlar bu tür kırılma risklerini artırıyordu.

- **Ne zaman:** Devamı
- **Duygu:** Pişmanlık
- **Nasıl söylenmeli:** Daha kısa, alçak. "Yıllarca" üzerinde hafif ağırlık.

#### `Radio_B5_3` · hedef 3.2 sn
> Bunu bir uyarı olarak duyun.

- **Ne zaman:** Devamı
- **Duygu:** Sade, içten uyarı
- **Nasıl söylenmeli:** Mikrofona yaklaşır gibi; yüksek sesle değil, kişisel. Sonrasında sessizlik.

### Yayın 6 (kurtarma ekibi, finalde, canlı)

#### `Radio_B6_1` · hedef 5.4 sn
> Sesinizi duyan var mı? Kurtarma ekibi yoldadır. Yaklaşıyoruz.

- **Ne zaman:** Buz duvarı kırılıp geçit açılınca
- **Duygu:** Umut, diri insan sesi
- **Nasıl söylenmeli:** Oyundaki ilk **canlı** ses: kayıt tonu yok. "Sesinizi duyan var mı?" gerçekten arayarak; "Yaklaşıyoruz" sıcak ve güven veren.

## 5. Araz iç ses: evde ilk dakikalar

#### `Wake_WhereIsEveryone` · hedef 2.8 sn
> Herkes nerede?

- **Ne zaman:** Yayın 1'in ortasında, uyanınca
- **Duygu:** Sersem, şaşkın
- **Nasıl söylenmeli:** Uykulu, boğuk; ilk kelimede yutkunma olabilir. Henüz korku değil.

#### `Cold_Feeling` · hedef 2.6 sn
> Üşüyorum.

- **Ne zaman:** Uyandıktan kısa süre sonra
- **Duygu:** Fiziksel üşüme
- **Nasıl söylenmeli:** Titrek nefesle tek kelime. Sade.

#### `Radio_Missing` · hedef 3.2 sn
> Radyoyu almadan çıkmamalıyım.

- **Ne zaman:** Radyo alınmadan kapıya gidilince
- **Duygu:** Kendine hatırlatma
- **Nasıl söylenmeli:** Sakin, pratik.

#### `Door_Stuck` · hedef 3.0 sn
> Bu kapı neden açılmıyor?

- **Ne zaman:** Donmuş kapı ilk denemede açılmayınca
- **Duygu:** Şaşkınlık, hafif sinir
- **Nasıl söylenmeli:** Kapıyı zorlamış gibi hafif efor; "neden" vurgulu.

#### `Sleep_TooCold` · hedef 2.8 sn
> Burada uyursam donarım.

- **Ne zaman:** Soğukta yatağa yatmak istenince (tekrarlayabilir)
- **Duygu:** Tedirgin farkındalık
- **Nasıl söylenmeli:** Düz ve kısa. Tekrar duyulacağı için dramatik okuma.

## 6. Araz iç ses: beden durumu

Bu satırlar her an, her yerde çıkabilir. "Low" hafif şikâyet, "Critical" bedenin teslim olmaya yaklaşması. Fark sesin yüksekliğiyle değil **nefes ve güçsüzlükle** verilir.

#### `Cold_25` · hedef 3.3 sn
> Parmaklarım uyuştu. Isınmam lazım.

- **Ne zaman:** Isı ilk kez 25 altında
- **Duygu:** Uyuşma, endişe
- **Nasıl söylenmeli:** Titreyen çene; "Parmaklarım" sonrası ellerine üfler gibi nefes.

#### `Cold_10` · hedef 3.7 sn
> Çok üşüyorum. Hemen bir ateş bulmalıyım.

- **Ne zaman:** Isı 10 altında
- **Duygu:** Acil korku
- **Nasıl söylenmeli:** Dişler çarpışır gibi, kesik kesik. "Çok üşüyorum" zor çıkar; "Hemen" keskin.

#### `Cold_Recover` · hedef 2.7 sn
> Biraz daha iyi. Neyse ki.

- **Ne zaman:** Isınıp 60 üstüne çıkınca
- **Duygu:** Rahatlama
- **Nasıl söylenmeli:** Uzun bir nefes verip söyle; "Neyse ki" yumuşak.

#### `Hunger_Low` · hedef 3.6 sn
> Midem kazınıyor. Yiyecek bir şey lazım.

- **Ne zaman:** Açlık 30 altında
- **Duygu:** Rahatsızlık
- **Nasıl söylenmeli:** Gündelik, hafif sızlanma.

#### `Hunger_Critical` · hedef 3.6 sn
> Çok acıktım. Dizlerimde derman kalmadı.

- **Ne zaman:** Açlık 10 altında
- **Duygu:** Halsizlik
- **Nasıl söylenmeli:** Yavaş, enerjisiz; cümle sonu düşer.

#### `Thirst_Low` · hedef 3.3 sn
> Boğazım kurudu. Bir şey içmeliyim.

- **Ne zaman:** Susuzluk 30 altında
- **Duygu:** Kuruluk
- **Nasıl söylenmeli:** Hafif çatallı, kuru ses; öncesinde yutkunma.

#### `Thirst_Critical` · hedef 3.4 sn
> Dilim damağım kurudu. Su bulmalıyım.

- **Ne zaman:** Susuzluk 10 altında
- **Duygu:** Bitkinlik
- **Nasıl söylenmeli:** Belirgin kuru ve pürüzlü; dudak şapırtısı olabilir.

#### `Fatigue_Low` · hedef 3.4 sn
> Gözlerim kapanıyor. Dinlenmem lazım.

- **Ne zaman:** Yorgunluk 30 altında
- **Duygu:** Uyku basması
- **Nasıl söylenmeli:** Esnemeye yakın, ağır.

#### `Fatigue_Critical` · hedef 3.8 sn
> Ayakta duracak halim yok. Bir yatak lazım.

- **Ne zaman:** Yorgunluk 10 altında
- **Duygu:** Tükeniş
- **Nasıl söylenmeli:** Kelimeler arası boşluk, nefes ağır; neredeyse mırıltı.

## 7. Araz iç ses: dünya, ilkler ve eşyalar

#### `Night_Falls` · hedef 3.8 sn
> Hava kararıyor. Gece daha da soğuk olacak.

- **Ne zaman:** İlk akşam
- **Duygu:** Tedirginlik
- **Nasıl söylenmeli:** Alçak, düşünceli; gökyüzüne bakar gibi.

#### `Storm_Warning` · hedef 3.1 sn
> Rüzgâr değişti. Bir şey geliyor.

- **Ne zaman:** Fırtınadan 30 sn önce
- **Duygu:** Sezgi, gerilim
- **Nasıl söylenmeli:** Kısık. İki cümle arasında dinleyen bir duraksama.

#### `Storm_Begin` · hedef 3.4 sn
> Fırtına! Kapalı bir yer bulmalıyım.

- **Ne zaman:** Fırtına başlarken dışarıdaysa
- **Duygu:** Panik
- **Nasıl söylenmeli:** Oyundaki en yüksek iç ses: "Fırtına!" rüzgâra karşı, ardından hızlı nefesle.

#### `First_Fire` · hedef 2.9 sn
> Ateş... Sonunda biraz sıcak.

- **Ne zaman:** İlk kez ateş başında
- **Duygu:** Huzur, şükür
- **Nasıl söylenmeli:** "Ateş..." uzun nefes verişle; "Sonunda" içten.

#### `First_Hot_Can` · hedef 3.1 sn
> Sıcak yemek. Ne kadar özlemişim.

- **Ne zaman:** İlk sıcak konserve alınınca
- **Duygu:** Küçük mutluluk
- **Nasıl söylenmeli:** Gülümseyerek, sıcak.

#### `First_Clothing` · hedef 3.1 sn
> Daha iyi. Rüzgâr geçmiyor artık.

- **Ne zaman:** İlk giysi giyilince
- **Duygu:** Rahatlama
- **Nasıl söylenmeli:** Kısa bir "oh" nefesinden sonra, sakin.

#### `Lighter_Low` · hedef 2.8 sn
> Çakmağın gazı bitmek üzere.

- **Ne zaman:** Çakmakta 3 kullanım kalınca
- **Duygu:** Endişeli tespit
- **Nasıl söylenmeli:** Çakmağı sallayıp bakar gibi; kısa.

#### `Bag_Full` · hedef 2.4 sn
> Çantamda yer kalmadı.

- **Ne zaman:** Çanta doluyken eşya alınamayınca (tekrarlayabilir)
- **Duygu:** Nötr
- **Nasıl söylenmeli:** Kısa, düz. Sık duyulabilir; renk katma.

#### `Square_First` · hedef 3.7 sn
> Meydan... Hiç bu kadar sessiz olmamıştı.

- **Ne zaman:** Meydana ilk varış
- **Duygu:** Yalnızlık
- **Nasıl söylenmeli:** "Meydan..." sonrası uzun duraksama. Çocukluğunun yerini tanıyamayan biri; sesi hafif kırılır.

## 8. Araz iç ses: market

#### `Shutter_Stuck` · hedef 3.6 sn
> Kepenk buzla kaynamış. Bir şeyle ayırmam lazım.

- **Ne zaman:** Donmuş kepenge ilk dokunuş
- **Duygu:** Problem çözme
- **Nasıl söylenmeli:** İnceleyen ton; "Bir şeyle" üzerinde düşünür.

#### `Shutter_NeedsSupport` · hedef 3.8 sn
> Tek başıma kaldıramam. Altına bir destek lazım.

- **Ne zaman:** Buz kırıldı, kriko yokken kaldırmaya çalışınca
- **Duygu:** Zorlanma
- **Nasıl söylenmeli:** Efor sonrası nefesle.

#### `Market_FirstEntry` · hedef 3.6 sn
> Raflar bomboş. Herkes aceleyle toplamış.

- **Ne zaman:** Markete ilk giriş (Yayın 3'ten hemen önce)
- **Duygu:** Hayret, hüzün
- **Nasıl söylenmeli:** Ağır ağır bakınır gibi. "Herkes" sözü ailesini kapsamaz; kasabalıları kasteder.

#### `Tank_NeedsCan` · hedef 3.4 sn
> Tankta yakıt var. Ama taşıyacak bir şeyim yok.

- **Ne zaman:** Yakıt tankına bidonsuz bakınca
- **Duygu:** Pratik
- **Nasıl söylenmeli:** Düz; "Ama" sonrası hafif hayıflanma.

#### `Fuel_Taken` · hedef 3.1 sn
> Bidon doldu. Bu bir araca yarar.

- **Ne zaman:** Dolu bidon alınınca
- **Duygu:** Memnuniyet
- **Nasıl söylenmeli:** Kısa, işe yarar bir şey bulmuş.

## 9. Araz iç ses: aile evi ve orta nokta

Oyunun duygusal doruğu. Bu bloğu tek oturumda, mümkünse ailenin mesajını **dinledikten sonra** kaydet.

#### `FamilyDoor_Stuck` · hedef 4.2 sn
> Bu buz sıcak suyla çözülmez. Daha güçlü bir ısı lazım.

- **Ne zaman:** Aile evinin kapısı sıcak suyla denenince
- **Duygu:** Hayal kırıklığı, kararlılık
- **Nasıl söylenmeli:** İçeride ailesi olduğuna inanıyor: aceleci, hafif çaresiz.

#### `FamilyHouse_Call` · hedef 2.4 sn
> Anne? Baba?

- **Ne zaman:** Buz eriyip içeri girince
- **Duygu:** Umut ve korku
- **Nasıl söylenmeli:** **Sesli** seslenme (iç ses değil gibi): "Anne?" umutlu, yükselen; 1 sn bekleyiş; "Baba?" daha küçük ve titrek. Hedef süre aşılabilir.

#### `FamilyHouse_Empty` · hedef 2.2 sn
> Kimse yok.

- **Ne zaman:** Hemen ardından
- **Duygu:** Boşluk
- **Nasıl söylenmeli:** Neredeyse sessiz, renksiz. Ağlama yok; inanamama.

#### `FamilyHouse_Lamp` · hedef 4.2 sn
> Lambanın yağı bitmek üzere. Gideli çok olmamış.

- **Ne zaman:** Lambaya bakınca
- **Duygu:** Kendine tutunacak ipucu arama
- **Nasıl söylenmeli:** Toparlanmaya çalışır; "Gideli çok olmamış" küçük bir umutla.

#### `Message_After_1` · hedef 3.2 sn
> Kapıyı çalmışlar. Duymadım.

- **Ne zaman:** Mesaj bittikten sonra, kapıya yönelince
- **Duygu:** Suçluluk
- **Nasıl söylenmeli:** Oyunun en ağır iç ses satırı. İki cümle arasında uzun boşluk; "Duymadım" fısıltı, ses kırılabilir.

#### `Message_After_2` · hedef 4.0 sn
> Çıkışa gidiyorlar. Ben de gideceğim.

- **Ne zaman:** Devamı
- **Duygu:** Acıdan kararlılığa
- **Nasıl söylenmeli:** İlk cümle hâlâ kırık; "Ben de gideceğim" toparlanmış, alçak ve kesin. Ton değişimi bu cümlede başlar.

#### `Resolve_1` · hedef 3.6 sn
> Beklemek yok. Çıkış yolunu açmam lazım.

- **Ne zaman:** Orta noktadan sonra ilk ateş başında
- **Duygu:** Kararlılık
- **Nasıl söylenmeli:** "Beklemek yok" kısa ve sert; ikinci cümle plan yapan ses.

## 10. Araz iç ses: ikinci yarı (yol, hastane, tamirhane, araç)

Buradan sonrası "kararlı Araz": daha az soru, daha az titreme, iş odaklı.

#### `Barrier_NeedsTool` · hedef 3.0 sn
> Bu buzu elle açamam.

- **Ne zaman:** Buz yığınına kazmasız dokununca
- **Duygu:** Tespit
- **Nasıl söylenmeli:** Elini buza vurmuş gibi; düz.

#### `Resolve_2` · hedef 4.1 sn
> Buz yığını gitti. Yolun ucunda tamirhane var.

- **Ne zaman:** Buz yığını kırılınca
- **Duygu:** Başarı, ilerleme
- **Nasıl söylenmeli:** Kazma eforundan sonra soluk soluğa, rahatlamış.

#### `Hospital_NoPower` · hedef 3.2 sn
> Elektrik yok. Kapı açılmıyor.

- **Ne zaman:** Hastane kapısı açılmayınca
- **Duygu:** Engel tespiti
- **Nasıl söylenmeli:** Kısa, pratik.

#### `Generator_FuseBlown` · hedef 3.0 sn
> Sigorta yanmış. Yenisi lazım.

- **Ne zaman:** Jeneratör panelinde sigorta yanık
- **Duygu:** Teşhis
- **Nasıl söylenmeli:** Eğilip bakar gibi.

#### `Generator_SwitchFirst` · hedef 3.0 sn
> Önce şalteri açmalıyım.

- **Ne zaman:** Şalter açılmadan marşa basınca
- **Duygu:** Kendine talimat
- **Nasıl söylenmeli:** Sakin.

#### `Generator_Fail_1` · hedef 3.0 sn
> Tutmadı. Soğuktan olmalı.

- **Ne zaman:** İlk başarısız marş
- **Duygu:** Hafif hayal kırıklığı
- **Nasıl söylenmeli:** Nefes verip; "Tutmadı" kısa.

#### `Generator_Fail_2` · hedef 2.6 sn
> Bir daha deneyeyim.

- **Ne zaman:** Sonraki başarısız marş
- **Duygu:** İnat
- **Nasıl söylenmeli:** Bir öncekinden daha azimli.

#### `Generator_Running` · hedef 3.4 sn
> Çalıştı. Hastane artık ısınır.

- **Ne zaman:** Jeneratör çalışınca
- **Duygu:** Sevinç
- **Nasıl söylenmeli:** Motor gürültüsü varmış gibi biraz yüksek; oyunun ikinci yarısındaki ilk gerçek sevinç.

#### `Hospital_Warm` · hedef 3.4 sn
> Burası sıcak. Jeneratör işe yarıyor.

- **Ne zaman:** Isınan hastaneye ilk giriş
- **Duygu:** Rahatlama
- **Nasıl söylenmeli:** Yumuşak, gevşemiş.

#### `Hospital_Beds` · hedef 2.9 sn
> Yataklar boş. Herkes çıkmış.

- **Ne zaman:** Yatakların arasında
- **Duygu:** Sessiz hüzün
- **Nasıl söylenmeli:** Alçak; hastane sessizliğine uygun.

#### `Battery_Taken` · hedef 3.4 sn
> Şarjlı. Bunu bir yere takmam gerek.

- **Ne zaman:** Şarjlı akü alınınca
- **Duygu:** Pratik
- **Nasıl söylenmeli:** Ağır bir şey kaldırmış gibi hafif efor.

#### `Charger_NoPower` · hedef 3.2 sn
> Şarj cihazında elektrik yok.

- **Ne zaman:** Elektriksiz şarj cihazı
- **Duygu:** Tespit
- **Nasıl söylenmeli:** Kısa, düz.

#### `Charger_Charging` · hedef 3.2 sn
> Şarj oluyor. Biraz beklemeliyim.

- **Ne zaman:** Şarj sürerken
- **Duygu:** Sabır
- **Nasıl söylenmeli:** Sakin, bekleyen.

#### `Workshop_SideDoorLocked` · hedef 3.4 sn
> Kilitli. Başka bir yol lazım.

- **Ne zaman:** Kilitli yan kapı
- **Duygu:** Engel
- **Nasıl söylenmeli:** Kapı kolunu denemiş gibi; kısa.

#### `Workshop_GarageFrozen` · hedef 4.6 sn
> Büyük kapı buzla kaynamış. İçeriden açılan bir yolu olmalı.

- **Ne zaman:** Donmuş garaj kapısı
- **Duygu:** Akıl yürütme
- **Nasıl söylenmeli:** İkinci cümle düşünerek, yavaşlayarak.

#### `Workshop_Inside` · hedef 4.1 sn
> Traktör yarım kalmış. Biri bitirmeye çalışmış.

- **Ne zaman:** Traktörün yanında
- **Duygu:** Saygı, hüzün
- **Nasıl söylenmeli:** Kadir Usta'yı hatırlar: ikinci cümle daha sıcak ve alçak.

#### `Blade_NeedsPin` · hedef 2.4 sn
> Pimi eksik.

- **Ne zaman:** Tezgâhta pim olmadan
- **Duygu:** Teşhis
- **Nasıl söylenmeli:** İki kelime, düz.

#### `Vehicle_BatteryFitted` · hedef 2.4 sn
> Akü yerinde.

- **Ne zaman:** Akü takılınca
- **Duygu:** Kontrol listesi
- **Nasıl söylenmeli:** Tatmin olmuş, kısa. Üç "takıldı" satırı aynı ritimde okunsun.

#### `Vehicle_FuelFitted` · hedef 2.4 sn
> Yakıt tamam.

- **Ne zaman:** Yakıt konunca
- **Duygu:** Kontrol listesi
- **Nasıl söylenmeli:** Aynı ritim.

#### `Vehicle_BladeFitted` · hedef 2.4 sn
> Bıçak takıldı.

- **Ne zaman:** Bıçak takılınca
- **Duygu:** Kontrol listesi
- **Nasıl söylenmeli:** Aynı ritim, bir tık daha heyecanlı.

#### `Vehicle_Ready` · hedef 3.4 sn
> Hazır. Sıra çıkışta.

- **Ne zaman:** Üç parça tamam
- **Duygu:** Kararlı heyecan
- **Nasıl söylenmeli:** "Hazır." sonrası derin nefes; ikinci cümle kesin.

## 11. Araz iç ses: takılma ipuçları

Oyuncu 90 sn (seviye 1) ve 3 dk (seviye 2) ilerleyemezse çalar, **tekrarlanabilir**. Görev anlatıcısı gibi değil, kendi kendine düşünme gibi: sade, sabırsız değil. Seviye 2 biraz daha net ve toparlayıcı. `Hint_Home`, `Market`, `FamilyDoor` satırlarında henüz umutlu ton; `Pickaxe` sonrası kararlı ton.

#### `Hint_Home_1` · hedef 3.4 sn
> Herkes nerede? Dışarı çıkmam lazım.

- **Ne zaman:** Evden çıkılmadıysa
- **Duygu:** Merak, endişe
- **Nasıl söylenmeli:** İki cümle; soru gerçek soru.

#### `Hint_Home_2` · hedef 4.4 sn
> Buz kapıyı tutuyor. Sıcak bir şey işe yarayabilir.

- **Ne zaman:** Aynı durum, 3 dk
- **Duygu:** Fikir arama
- **Nasıl söylenmeli:** "Sıcak bir şey" üzerinde aklına gelir gibi.

#### `Hint_Market_1` · hedef 3.4 sn
> Meydanın kuzeyinde bir market vardı.

- **Ne zaman:** Market açılmadıysa
- **Duygu:** Hatırlama
- **Nasıl söylenmeli:** "vardı" ile anımsayan ton.

#### `Hint_Market_2` · hedef 5.5 sn
> Marketin kepengi donmuş. Sokaktaki arabalarda bir şeyler olabilir.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Gözlem
- **Nasıl söylenmeli:** İkinci cümle tahmin yürütür.

#### `Hint_FamilyDoor_1` · hedef 2.6 sn
> Aile evine gitmem lazım.

- **Ne zaman:** Aile evi kapısı kapalı
- **Duygu:** Özlem, acele
- **Nasıl söylenmeli:** Kısa ve içten.

#### `Hint_FamilyDoor_2` · hedef 4.9 sn
> O buz için sıcak su yetmez. Çok daha güçlü bir ısı lazım.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Kavrayış
- **Nasıl söylenmeli:** "Çok daha güçlü" vurgulu.

#### `Hint_Message_1` · hedef 2.9 sn
> Evde bir şey bırakmışlar mı?

- **Ne zaman:** Boş evde mesaj dinlenmediyse
- **Duygu:** Kırılgan umut
- **Nasıl söylenmeli:** Kısık; cevaptan korkan soru.

#### `Hint_Message_2` · hedef 3.6 sn
> Babamın masasındaki cihaza bakmalıyım.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Çekingen kararlılık
- **Nasıl söylenmeli:** "Babamın" üzerinde yumuşama.

#### `Hint_Leave_1` · hedef 2.7 sn
> Burada daha fazla kalamam.

- **Ne zaman:** Mesaj dinlendi, evden çıkılmadı
- **Duygu:** Ağırlık
- **Nasıl söylenmeli:** Yorgun, kendini kaldıran biri.

#### `Hint_Leave_2` · hedef 3.5 sn
> Dışarı çıkmalıyım. Yol beni bekliyor.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Toparlanma
- **Nasıl söylenmeli:** İkinci cümle sakin kararlılık.

#### `Hint_Pickaxe_1` · hedef 3.7 sn
> Yol buzla kapalı. Babamın kazması vardı.

- **Ne zaman:** Kazma alınmadıysa
- **Duygu:** Hatırlama
- **Nasıl söylenmeli:** "Babamın" sıcak ama güçlü.

#### `Hint_Pickaxe_2` · hedef 3.4 sn
> Kazma, evin güneyindeki kulübedeydi.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Netlik
- **Nasıl söylenmeli:** Anıdan yer hatırlar.

#### `Hint_Dig_1` · hedef 3.1 sn
> Atölye yolundaki buzu açmalıyım.

- **Ne zaman:** Yol kapalı
- **Duygu:** İş odaklı
- **Nasıl söylenmeli:** Düz, kararlı.

#### `Hint_Dig_2` · hedef 3.3 sn
> Kazmayla o buz yığınını kıracağım.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Azim
- **Nasıl söylenmeli:** "kıracağım" sıkılmış dişle.

#### `Hint_Parts_1` · hedef 5.1 sn
> Traktörü çalıştırmak için üç parça lazım: akü, yakıt, bıçak.

- **Ne zaman:** Parçalar eksik
- **Duygu:** Plan
- **Nasıl söylenmeli:** Üç parçayı sayarken her birine küçük duraksama.

#### `Hint_Parts_2` · hedef 3.5 sn
> Akü hastanede, yakıt markette olmalı.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Akıl yürütme
- **Nasıl söylenmeli:** Parmakla sayar gibi.

#### `Hint_Generator_1` · hedef 4.3 sn
> Hastanenin dışında bir jeneratör kulübesi vardı.

- **Ne zaman:** Hastanede elektrik yok
- **Duygu:** Hatırlama
- **Nasıl söylenmeli:** Sakin.

#### `Hint_Generator_2` · hedef 4.0 sn
> Sigorta yanmış olmalı. Ambulansa bakmalıyım.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Teşhis
- **Nasıl söylenmeli:** "Ambulansa" yeni fikir gibi.

#### `Hint_Workshop_1` · hedef 3.8 sn
> Büyük kapı donmuş. Çatıya çıkabilirsem...

- **Ne zaman:** Garaj donmuş
- **Duygu:** Fikir
- **Nasıl söylenmeli:** Son cümle yarıda düşünceye dalar.

#### `Hint_Workshop_2` · hedef 3.3 sn
> Cephedeki merdiven çatıya çıkıyor.

- **Ne zaman:** Aynı, 3 dk
- **Duygu:** Keşif
- **Nasıl söylenmeli:** Gözüne ilişmiş gibi, hafif canlı.

## 12. Ailenin sesli mesajı (babanın kayıt cihazı)

Oyunun en önemli kaydı. Anne ve baba **aynı odada, birlikte** kaydetmeli; mesafe mikrofona yakın-uzak değişebilir (anne konuşurken ağlayıp uzaklaşır, baba cihaza yaklaşır). Gece, kapıda oğullarını bırakmak zorunda kalmışlar; acele ve suçluluk var. Tiyatrovari hıçkırık yok: tutulan ağlama daha etkili. Oyuncu kaydı tekrar dinleyebilir. Cızırtı oyunda eklenir.

#### `Message_1` · hedef 5.6 sn
> Araz... oğlum... kapına gittik, yüz kere vurdum. Sesimi duymadın mı?

- **Ne zaman:** Kayıt başlar (Ayşe)
- **Duygu:** Soluk soluğa, suçluluk, inanamama
- **Nasıl söylenmeli:** Koşup gelmiş gibi nefes. "Araz... oğlum..." iki ayrı yakarış. "yüz kere vurdum" sesi çatlar; son soru gerçekten cevap bekler.

#### `Message_2` · hedef 3.8 sn
> Sakin ol Ayşe. Uyuyordur, çok derin uyur.

- **Ne zaman:** Mehmet araya girer
- **Duygu:** Sakinleştirmeye çalışma, kendisi de korkuyor
- **Nasıl söylenmeli:** Alçak, yumuşak ama gergin. "Uyuyordur" kendini de inandırmaya çalışır gibi.

#### `Message_3` · hedef 3.6 sn
> Bırakıp gidemem Mehmet, bırakamam!

- **Ne zaman:** Ayşe
- **Duygu:** Kopuş, direnme
- **Nasıl söylenmeli:** Mesajın doruğu: ses yükselir, ağlayarak. "bırakamam" kırılır. Mikrofonu patlatma; biraz geri çekilerek söyle.

#### `Message_4` · hedef 8.0 sn
> Yol kapanıyor. Duydun radyoyu. Araz... bunu dinliyorsan çıkışın tarafındayız. Ne yapıp yapıp çık oğlum.

- **Ne zaman:** Mehmet cihaza konuşur
- **Duygu:** Acıyı bastıran sorumluluk
- **Nasıl söylenmeli:** İlk cümleler kısa ve sert (karar vermek zorunda). "Araz..." öncesi duraksama; o noktadan sonra sesi ilk kez titrer. "çık oğlum" hem emir hem yalvarış.

#### `Message_5` · hedef 5.4 sn
> Seni seviyoruz Araz. Sakın üşüme... sakın...

- **Ne zaman:** Ayşe; kayıt kesilir
- **Duygu:** Vedalaşma, tükenmiş şefkat
- **Nasıl söylenmeli:** Kısık, mikrofona çok yakın. Açılıştaki "Üşüme"nin melodisi. Son "sakın..." **tamamlanmadan** kopar; sonrasına nefes bile ekleme.

## 13. Kasaba halkının ses kayıtları

İsteğe bağlı dinlenen cihaz kayıtları; hepsi aceleyle, tek başına, cihaza konuşarak bırakılmış. Cızırtı oyunda eklenir. Her cihazın satırları tek akışta okunup ayrı dosyalara bölünmeli.

### Şükrü Amca (market kasası): yaşlı, kırgın

#### `Rec_Shop_1` · hedef 5.1 sn
> Kepengi indirdim ama kimse beklemedi. İtip kakıp girdiler.

- **Ne zaman:** Market tezgâhındaki cihaz
- **Duygu:** Kırgınlık
- **Nasıl söylenmeli:** Ağır, nefesli. "kimse beklemedi" incinmiş.

#### `Rec_Shop_2` · hedef 6.8 sn
> Raflar boşalırken insanın neye dönüştüğünü gördüm. Hırs... buz kadar soğuk bir şey.

- **Ne zaman:** Devamı
- **Duygu:** Hayal kırıklığı
- **Nasıl söylenmeli:** Düşünerek; "Hırs..." sonrası duraksama, acı bir bilgelik.

#### `Rec_Shop_3` · hedef 4.6 sn
> Son anda arka kapıdan kaçtım. Defteri bile alamadım.

- **Ne zaman:** Devamı
- **Duygu:** Utanç, pişmanlık
- **Nasıl söylenmeli:** Alçak; "Defteri bile" küçük, kişisel bir kayıp.

### Market müşterisi: panik

#### `Rec_Customer_1` · hedef 4.5 sn
> Gaz tüpü, konserve, ne bulursam! Hepsini alacağım.

- **Ne zaman:** Marketin içindeki cihaz
- **Duygu:** Panik, açgözlülük
- **Nasıl söylenmeli:** Hızlı, yüksek, bir yandan eşya topluyor gibi.

#### `Rec_Customer_2` · hedef 4.8 sn
> Bir kez daha gelemem. Bir daha gelemem, anlıyor musun?

- **Ne zaman:** Devamı
- **Duygu:** Korku
- **Nasıl söylenmeli:** İki "gelemem" farklı: ilki söylenen, ikincisi boğazı düğümlenerek. "anlıyor musun?" yalvarır gibi.

### Dr. Nurhan (hastane masası): yorgun, ölçülü

#### `Rec_Doctor_1` · hedef 4.8 sn
> Yatakları boşalttık. Son hastayı da arabaya bindirdik.

- **Ne zaman:** Masadaki cihaz
- **Duygu:** Profesyonel rapor, yorgunluk
- **Nasıl söylenmeli:** Hasta notu okur gibi düz; sonunda hafif bir rahatlama.

#### `Rec_Doctor_2` · hedef 5.3 sn
> Yedek jeneratör çalışır kalsın istedim. Sigortasına bakamadık.

- **Ne zaman:** Devamı
- **Duygu:** Kendine sitem
- **Nasıl söylenmeli:** "Sigortasına bakamadık" pişman. (Açılıştaki "yine mi seneye" telefonunun sonucu.)

#### `Rec_Doctor_3` · hedef 4.1 sn
> Kalan varsa çıkışa doğru yürüsün. Vakit yok.

- **Ne zaman:** Devamı
- **Duygu:** Acil uyarı
- **Nasıl söylenmeli:** Net, otoriter; "Vakit yok" kısa ve sert.

### Hemşire (resepsiyon): kendini avutan

#### `Rec_Nurse_1` · hedef 3.9 sn
> Son hastayı taşıyoruz... nefes alamıyorum.

- **Ne zaman:** Resepsiyondaki cihaz
- **Duygu:** Fiziksel efor, tükeniş
- **Nasıl söylenmeli:** Gerçekten ağır bir şey taşır gibi; `...` sırasında soluk.

#### `Rec_Nurse_2` · hedef 5.0 sn
> Yarın sabah geri döneriz. Evet. Yarın sabah geri döneriz.

- **Ne zaman:** Devamı
- **Duygu:** İnkâr
- **Nasıl söylenmeli:** İlk cümle neşeli olmaya çalışır; "Evet." kendi kendini onaylar; tekrar daha kısık ve inanmadan.

### Kadir Usta (tamirhane): yorgun, pişman

#### `Rec_Mechanic_1` · hedef 2.4 sn
> Bunu bitiremedim.

- **Ne zaman:** Tezgâhtaki cihaz
- **Duygu:** Yenilgi
- **Nasıl söylenmeli:** Tek cümle, ağır. Açılıştaki neşeli sesle keskin zıtlık. Öncesinde uzun bir iç çekiş.

#### `Rec_Mechanic_2` · hedef 4.4 sn
> Kaçmak zorundayım. Yarım kaldı. Birisi bitirsin.

- **Ne zaman:** Devamı
- **Duygu:** Pişmanlık, küçük umut
- **Nasıl söylenmeli:** "Yarım kaldı" üzgün; "Birisi bitirsin" bir vasiyet gibi sıcak.

## 14. Final

#### `Final_Start_1` · hedef 2.2 sn
> Hadi... hadi.

- **Ne zaman:** Marş basılıyken motor ilk öksürünce (her denemede tekrarlayabilir)
- **Duygu:** Yalvarma, gerilim
- **Nasıl söylenmeli:** Dişlerinin arasından, direksiyona eğilmiş. İki "hadi" arasında duraksama; ikincisi daha çaresiz.

#### `Final_Start_2` · hedef 2.6 sn
> Çalıştı. Bitirdim Usta.

- **Ne zaman:** Motor çalışınca
- **Duygu:** Boşalma, gurur
- **Nasıl söylenmeli:** "Çalıştı" titrek bir gülüşle; "Bitirdim Usta" yumuşak, gözleri dolu.

#### `Final_Last` · hedef 4.2 sn, en fazla 7 sn
> Çıkışın tarafındayız demiştin baba. Geliyorum.

- **Ne zaman:** Geçidin ötesinde uzak ışık görünürken
- **Duygu:** Sakin kararlılık, umut
- **Nasıl söylenmeli:** Yorgun, alçak, ağlamaklı değil. "demiştin baba" üzerinde küçük kırılma; "Geliyorum" sade ve kesin. Oyunun son sözü: acele etme.

## 15. Epilog anlatıcısı

Kurgu biter, gerçek başlar: sıcak ama nesnel belgesel sesi. Dramatik ya da suçlayıcı değil. Altında final müziği çalar. Tek oturumda, aynı tempo ve mesafeyle. Aynı noktadaki iki satır peş peşe duyulur.

#### `Epilogue_1` · hedef 5.2 sn, en fazla 6 sn
> Az önce yaşadığınız, bir gecede donan dünya bir kurgudur.

- **Ne zaman:** Meydan
- **Duygu:** Sakin açıklama
- **Nasıl söylenmeli:** Oyuncuyu yumuşakça oyundan çıkarır. "kurgudur" net.

#### `Epilogue_2` · hedef 5.8 sn, en fazla 6 sn
> Bilim, tek bir gecede dünyayı kaplayan bir buzul çağı öngörmüyor.

- **Ne zaman:** Meydan
- **Duygu:** Net, güvenilir
- **Nasıl söylenmeli:** Düz bilgi.

#### `Epilogue_3` · hedef 11.3 sn, en fazla 12.5 sn
> Gerçek olan şu: Dünya, sanayi öncesine göre yaklaşık bir derece ısındı ve bunun insan faaliyetlerinden kaynaklandığı artık tartışma konusu değil.

- **Ne zaman:** Market önü
- **Duygu:** Ciddi ve kesin
- **Nasıl söylenmeli:** "Gerçek olan şu:" sonrası belirgin duraksama. "tartışma konusu değil" vurgulu ama sert değil.

#### `Epilogue_4` · hedef 6.5 sn, en fazla 7.5 sn
> Buzullar eriyor, deniz seviyesi yükseliyor, aşırı hava olayları sıklaşıyor.

- **Ne zaman:** Araz'ın evi
- **Duygu:** Ağırbaşlı
- **Nasıl söylenmeli:** Üç maddeyi eşit aralıkla say.

#### `Epilogue_5` · hedef 12.0 sn, en fazla 12.5 sn
> Atlantik'teki büyük okyanus akıntı sisteminin bu yüzyıl boyunca zayıflaması bekleniyor. Bilim insanlarına göre ani bir çöküş için ise belirsizlik sürüyor.

- **Ne zaman:** Aile evi
- **Duygu:** Dürüst, ölçülü
- **Nasıl söylenmeli:** "bekleniyor" ve "belirsizlik sürüyor" açıkça duyulmalı; korkutma tonu yok.

#### `Epilogue_6` · hedef 5.8 sn, en fazla 16 sn (7 ile toplam)
> Ne kadar ısınacağımız, bugün ne kadar sera gazı saldığımıza bağlı.

- **Ne zaman:** Hastane
- **Duygu:** Sorumluluk
- **Nasıl söylenmeli:** "bugün" hafif vurgulu.

#### `Epilogue_7` · hedef 10.0 sn, en fazla 16 sn (6 ile toplam)
> Emisyonları hızla azaltmak, enerjiyi verimli kullanmak, yenilenebilir enerjiye geçmek ve doğal alanları korumak riski azaltır.

- **Ne zaman:** Hastane
- **Duygu:** Yapıcı
- **Nasıl söylenmeli:** Listeyi aceleye getirme; "riski azaltır" umutlu.

#### `Epilogue_8` · hedef 7.4 sn, en fazla 15 sn (9 ile toplam)
> Bireysel tercihlerimiz, toplulukların çabası ve iklim politikaları birlikte fark yaratır.

- **Ne zaman:** Tamirhane
- **Duygu:** Umut
- **Nasıl söylenmeli:** Daha sıcak; "birlikte" vurgulu.

#### `Epilogue_9` · hedef 3.9 sn, en fazla 15 sn (8 ile toplam)
> Bu hikâye bir uyarı. Hâlâ seçebiliriz.

- **Ne zaman:** Tamirhane; son söz
- **Duygu:** Sade çağrı
- **Nasıl söylenmeli:** İki cümle arasında uzun duraksama. "Hâlâ seçebiliriz" alçak, doğrudan dinleyiciye.

## 16. Replik dışı insan sesleri (isteğe bağlı)

Metni yok, oyunda altyazısı da yok. Nefes ve titreme döngüleri oyunda zaten var (hazır/sentez sesler); Araz'ı seslendiren kişiyle yeniden kaydedilirse tutarlılık artar. Diğerleri **henüz oyuna bağlı değil**; kaydedilirse kod/veri tarafında eklenmesi gerekir.

| Ses | Durum | Nasıl |
| --- | --- | --- |
| Sakin nefes döngüsü (~6 sn) | Var (`Breath_Calm`) | Burundan, düzenli, soğukta |
| Ağır nefes döngüsü (~4 sn) | Var (`Breath_Heavy`) | Yorgun, ağızdan |
| Titreme, diş takırtısı | Var (`Shiver`) | Kesik, istemsiz |
| Efor sesleri (kriko, zincir, kazma, tırmanma) | Yok | Kısa "hıh", 4-6 çeşit |
| Donarak ölme son nefesi | Yok | Yavaşlayan, sönen nefes; abartısız |
| Meydanda tahliye uğultusu (açılış) | Kontrol edilmeli | Anlaşılır söz içermeyen kalabalık, endişeli |

## 17. Seslendirilmeyen metinler (bilgi için)

Menü, HUD, etkileşim etiketleri, eşya açıklamaları, tabelalar, krediler ve "Gerçek ve kurgu" ekranı **okunur**, seslendirilmez (GDD tasarımında sesleri yok). Üç yazılı not da öyle; istenirse sonradan eklenebilir, ama şu an not ekranında ses çalma desteği yoktur:

- **Şükrü Amca, "Veresiye defteri":** "Son yıllarda yazlar hep daha sıcak, kışlar hep daha tuhaftı. Herkes 'bu da geçer' dedi, kimse bir şey hazırlamadı. Şimdi bir günde bütün raflar boşaldı. Veresiye defteri yarım kaldı." *(Okunacaksa: Kırgın, el yazısını mırıldanır gibi.)*
- **Dr. Nurhan, "Rapor":** "Raporlar yıllardır aşırı hava olaylarının artacağını söylüyordu. Hazırlık bütçesi her yıl 'seneye' kaldı, yedek jeneratörün bakımı da. Yarın değil, bugün yapılmalıydı. Yataklar boş, ilaçlar kutuda." *(Okunacaksa: Resmî rapor dili, altında öfke.)*
- **Kadir Usta, "Usta'nın defteri":** "Geçen yıl hiç kar yağmadı, bu yıl bir günde bir metre. Kimse mevsimi artık tahmin edemiyor. Traktörün yarısı yerde duruyor. Birisi bitirsin." *(Okunacaksa: Kısa cümleler, yorgun.)*

---

Toplam: **133 seslendirilecek satır** (84 Araz, gerisi diğer karakterler).

## 18. Üretim durumu (2026-12-17)

Yapay zeka ile üretilip oyuna bağlanan 43 satır: `Cold_Feeling`, `FamilyHouse_Call`, `FamilyHouse_Empty`, `FamilyHouse_Lamp`, `Final_Last`, `Final_Start_1`, `Final_Start_2`, `Message_1`, `Message_2`, `Message_3`, `Message_4`, `Message_5`, `Message_After_1`, `Message_After_2`, `Op_Araz_1`, `Op_Araz_2`, `Op_Araz_3`, `Op_Araz_4`, `Op_Araz_Sleep`, `Op_Doctor_1`, `Op_Father_1`, `Op_Father_2`, `Op_Father_3`, `Op_Mechanic_1`, `Op_Mother_1`, `Op_Mother_2`, `Op_Mother_3`, `Op_Radio_1`, `Op_Radio_2`, `Op_Shop_1`, `Radio_B1_1`, `Radio_B1_2`, `Radio_B1_3`, `Radio_B2_1`, `Radio_B2_2`, `Radio_B3_1`, `Radio_B3_2`, `Radio_B4_1`, `Radio_B5_1`, `Radio_B5_2`, `Radio_B5_3`, `Radio_B6_1`, `Wake_WhereIsEveryone`.

Geri kalan satırlar sessiz altyazılıdır. Önerilen sıra: epilog, kasaba kayıtları, hikâye iç sesleri, beden durumu, ipuçları.

**Kulakla kontrol edilmesi gerekenler** (yerel konuşma tanıma farklı duydu): `Message_2` ("Sakin ol Ayşe" belirsiz), `Op_Father_2` ("kapanabileceğini"), `Op_Doctor_1` ("Jeneratörün"), `Radio_B3_1` ("Meydandayız"), `FamilyHouse_Call` ("Anne?"), `Final_Last` ("demiştin").
