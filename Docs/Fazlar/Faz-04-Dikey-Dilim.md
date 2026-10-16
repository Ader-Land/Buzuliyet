# Faz 4: Dikey Dilim (Araz'ın Evi ve İlk 10 Dakika)

**Amaç:** Oyunun kalite çıtasını belirleyen, uçtan uca cilalı ilk bölümü üretmek: uyanıştan aile evinin donmuş kapısına kadar.
**GDD referansı:** Hikaye akışı (2-4), İlk 10 dakika tablosu, Araz'ın evi, Aile yanılgısının kanıtları.
**Bağımlılık:** Faz 1, 2, 3.

## Görevler

- [ ] Araz'ın evi iç mekanı: yatak odası, soba odası, giriş; foto-gerçekçi malzeme, ışık, dekor
- [ ] Araz'ın evi dış cephesi ve sokak (kapıda ailenin donmuş el izleri)
- [ ] Uyanış sekansı: radyo sesi, nefes buharı, ilk iç ses, ısı düşüşü
- [ ] Dolaptan giysi, el radyosu alma (radyo olmadan çıkış engeli)
- [ ] Soba yakma, kar eritme, konserve ısıtma akışı (FPS kolları animasyonlarıyla)
- [ ] Araz'ın kapısının buzla sıkışması: sıcak su dökme ve kapı açılışı
- [ ] Dışarı çıkış anı: donmuş kasaba, ayak izleri (meydan → aile evi), ısı baskısı başlar
- [ ] Meydan ve aile evine giden yolun ilk cilalı geçişi; meydandaki çay ocağı sobası (ara sığınak ve kayıt noktası)
- [ ] Yayın 1 (uyanış) ve Yayın 2 (evden ilk çıkış) ile iç ses satırları, yer tutucu sesle (Faz 7'de son hali)
- [ ] Aile evi dış cephesi: donmuş kapı, pencerede yanan gaz lambası
- [ ] 10 dakikalık tempo testi; tablodaki zamanlarla karşılaştırma ve ayar
- [ ] Teknik kalite çıtası belgesi: poly bütçesi, doku çözünürlüğü, ışık yaklaşımı (CLAUDE.md'ye özetlenir)
- [ ] Öğretimin ekran yazısı olmadan çalıştığının doğrulanması (iç ses, çevre, doğal engel)

## Faz 3'ten devredilenler

- [ ] Kaya ve ağaç kiti (kar kaplı), kasaba çevresi için
- [ ] Terk edilmiş araçlar ve sığınak noktaları (Araz'ın evi çevresinden başlayarak)
- [ ] Türkçe tabela seti (metinler `ST_UI` ya da ayrı String Table'da, anahtar adları İngilizce)
- [ ] İnce (15 cm) iç duvar parçası; kapı kanadı (`SM_Kit_Door_90`) yerleştirme ve açılma mantığı
- [ ] Gündüz/gece/donmuş kasaba görünümünün kullanıcı gözüyle onayı

## Çıkış kriterleri

- Yeni bir oyuncu hiçbir ekran yazısı olmadan ilk 10 dakikayı tamamlayıp aile evi kapısına ulaşabiliyor.
- Görsel kalite hedef kalitede ve hedef donanımda kabul edilebilir kare hızında.
- Kullanıcı dikey dilimi onaylar; sonraki bölgeler bu kaliteye göre üretilir.

## Riskler

- Çıta çok yüksek tutulursa tüm proje yetişemez; dikey dilim "ulaşılabilir en iyi", "ideal en iyi" değildir.

## Notlar

-
