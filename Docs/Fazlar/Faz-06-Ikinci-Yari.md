# Faz 6: İkinci Yarı (Hastane, Tamirhane, Parça Zinciri)

**Amaç:** Çıkışa hazırlık yarısını tamamlamak: hastane ve tamirhane kapı problemleri ve üç araç parçasının toplanması.
**GDD referansı:** Hikaye akışı (7), Bölgeler ve ilerleme (Parça toplama zinciri, Kapı problemleri), Sayısal başlangıç değerleri.
**Bağımlılık:** Faz 5.

## Görevler

- [ ] Hastane dış mekanı ve jeneratör kulübesi
- [ ] Jeneratör problemi: yanmış sigortayı değiştirme (yedek sigorta kulübe rafında/ambulansta), şalter, marş basılı tutma (ilk denemede çalışmaz, 2-3 denemede çalışır)
- [ ] Hastane otomatik kapısı ve jeneratörle iç mekan ısınması
- [ ] Hastane iç mekanı: tahliye edilmiş yataklar, doktor listeleri, ilk yardım, yatak (uyku noktası), yedek güç odası
- [ ] Akü şarj mini görevi: şarj cihazı, ~60 sn bekleme (oyuncu ısınır ya da ses kaydı dinler)
- [ ] Yakıt bidonu (Faz 5'te marketten alınır) parça zincirine bağlanır; parçaların envanter slotu baskısı dengelenir
- [ ] Tamirhane dış mekanı: donmuş garaj kapısı, kilitli yan kapı, merdiven ve çatı
- [ ] Çatıya tırmanma, çatı penceresi, içeriden zincirle garaj kapısını açma (basılı tutma)
- [ ] Tamirhane iç mekanı: atölye sobası, yarım kalmış traktör/kamyon, buz kırıcı bıçak gövdesi ve bağlantı pimi, tezgâh birleştirme
- [ ] Parça takibi: akü, yakıt, bıçak envanterde birer slot; araca takma etkileşimi
- [ ] Bölge sırası esnekliği: market ve hastane serbest sırada; tamirhane en son
- [ ] Zorluk ve kıtlık geçişi testi: oyuncu yakıt/odun açısından sıkışıp ilerleyemez hale düşebiliyor mu?

## Çıkış kriterleri

- Orta noktadan sonra üç parça toplanıp araca takılabiliyor; oyun finale hazır duruma geliyor.
- İlerleme kilitlenmesi (soft-lock) yok: her durumda kaynak ve çözüm mevcut.
- Hastane orta noktadan önce de erişilebilir ve oynanabilir (GDD: market ve hastane ilk yarıda gezilebilir); yalnızca tamirhane yolu kazmayla açılır.
- İkinci yarının toplam süresi GDD'deki 1-2 saatlik hedefe sığıyor.

## Riskler

- Kapı problemleri tekrar hissi verebilir; her biri farklı mekanik tür (mekanik, elektrik, tırmanış) olarak korunur.

## Notlar

-
