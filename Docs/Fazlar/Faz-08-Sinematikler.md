# Faz 8: Sinematikler

**Amaç:** Açılış sinematiğini, final sürüş sekansını ve epilog sinematiğini üretmek; MetaHuman karakterleri hazırlamak.
**GDD referansı:** Açılış sinematiği, Final sürüş, Final epilog sinematiği, Karakterler, Üretim notları (İnsanlar, Final sürüş).
**Bağımlılık:** Faz 6 (araç ve kasaba varlıkları). Açılış sinematiğinin ön görselleştirmesi daha erken yapılabilir.

## Görevler

- [ ] MetaHuman: Araz, Ayşe, Mehmet (yalnızca üç ana karakter); yüz ve konuşma animasyonu
- [ ] Kasaba halkı: 4-6 düşük detaylı siluet; uzak plan, sırtı dönük, yüz animasyonu yok (Şükrü Amca, Dr. Nurhan, Kadir Usta tanıtımı dahil)
- [ ] Açılış sinematiği (3-4 dk): (1) güneşli kasaba ~1 dk, (2) ani soğuk ~1 dk, (3) aile evinde ikna sahnesi ~1-1,5 dk; Araz'ın uykuya dalışıyla biter
- [ ] Twist koruması: ailenin Araz'ın kapısına gelişi gösterilmez
- [ ] Final sürüş: aracın ilk çalışma anı, tek basılı tutma etkileşimi, buz kırma sekansı tamamen sinematik
- [ ] Final: ufka kadar donmuş dünya, uzakta ışık, net radyo sinyali (Yayın 6), son iç ses cümlesi
- [ ] Epilog (60-90 sn): kasabanın aynı kamera noktalarından güneşli ve donmuş halleri; yumuşak geçişler
- [ ] Epilog için kasabanın iki hali: ışık ve malzeme setleri (sahne düzeni kararı: aynı harita üzerinde durum değişimi)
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
