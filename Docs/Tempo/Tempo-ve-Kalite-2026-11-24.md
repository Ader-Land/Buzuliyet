# Faz 4: Tempo testi ve teknik kalite çıtası (2026-11-24)

## 1. Tempo testi (Araz'ın evi, uyanıştan kapıya)

**Yöntem.** PIE'de zincir betikle uçtan uca oynandı (eşya alma, giyme, soba, kar eritme, yemek, sıcak su, kapı). Otomatik süreler (pişirme, buz erimesi, altyazı satırları) gerçek zamanda ölçüldü; oyuncu eylemleri için süre tahmini kullanıldı (yürüme 250 cm/sn, eşya başına ~1 sn). Betik tuşa basmadığı için "ilk kez oynayan" süreleri tahmindir; gerçek sınama kullanıcı elinde kalır.

**Zincir hiçbir yerde tıkanmadı:** radyo, 4 giysi, çakmak, odun, konserve, kap alınıyor; giysiler giyiliyor (koruma %64); soba odun alıp yanıyor; kar kabı sobada 30 sn'de sıcak suya, konserve 20 sn'de sıcak yemeğe dönüşüyor; yeme/içme ölçerleri doluyor; ikinci kap suyla kapı eriyor ve açılıyor, Yayın 2 çalıyor.

### Sabit (ölçülen) süreler

| Süre | Kaynak |
| --- | --- |
| 3,5 sn | Karartmadan açılma |
| ~17 sn | Yayın 1 + "Herkes nerede?" (2,5 sn gecikmeyle başlar, ~19,5 sn'de biter; oyuncu beklemez) |
| 1 sn | Sobayı yakma (basılı tutma) |
| 20 sn | Konserve ısıtma (soba yanarken, yuvada paralel) |
| 30 sn | Kar kabı eritme (soba yanarken) |
| 2,5 sn + 4 sn | Kapıya sıcak su dökme (basılı tutma) + buzun erimesi |
| ~8 sn | Yayın 2'nin ilk satırı başlayana kadar (kapı açıldıktan 2,5 sn sonra) |

Evdeki yürüme mesafeleri: radyo ve giysi sandığı 3 + 1,5 m, tüm eşyalar ~13,6 m (5 sn), soba 4,5 m, kar pervazı 5,3 m, kapı ~5 m.

### Zaman çizelgesi

Kap tek olduğu için su iki kez eritilir (önce içilir, sonra kapıya dökülür): 2 x 30 sn bekleme zorunlu. Bu beklemeler sırasında oyuncu giyinir, yer, radyoyu alır.

| Aşama | GDD (kümülatif) | Usta oyuncu | İlk kez oynayan (tahmin) |
| --- | --- | --- | --- |
| Uyanış, ilk iç ses | 0:30 | 0:20 | 0:20 |
| Giysi + radyo | 2:00 | 0:25 | 1:30 - 2:00 |
| Soba yanıyor | 3:00 | 0:40 | 2:30 - 3:00 |
| Su içildi, yemek yenildi | 4:30 | 1:15 | 4:00 - 4:30 |
| Kapı açılıyor, Yayın 2 | 5:30 | 2:00 | 5:30 - 6:30 |

**Sonuç.** Zorunlu otomatik bekleme toplamı yaklaşık 70 sn'dir; geri kalan süre oyuncunun öğrenmesine bağlı (GDD de süreyi "sabit değil, tahmini 4-5 dk" olarak veriyor). Usta oyuncu 2 dakikada kapıya varır, ilk kez oynayan GDD'nin 5:30 hedefine yakın kalır. Tempoyu bozacak bir kilit ya da gereksiz bekleme yok.

### Bulgular ve kararlar

1. **Isı düşüşü görünmüyor.** Evde giysisiz ısı kaybı 1,5/dk; giysiyle yaklaşık 0,5/dk. İlk 3 dakikada ölçer 100 → 98'e iniyor, uyarı eşiği (25) çok uzakta. GDD tablosu "ısı ölçeri düşmeye başlar, iç ses 'Üşüyorum' der" diyor; "Üşüyorum." satırı 55. sn'de çalarken ölçer neredeyse dolu. Giyinme baskısı oyuncuya ölçerden değil yalnızca iç sesten gelir. **Karar bekliyor:** (a) başlangıç ısısını ~85'e çekmek ya da evdeki başlangıç kaybını yükseltmek, (b) olduğu gibi bırakmak (oyuncu giyinmeden de rahat çıkar; dışarıda 25/dk ile hızla öğrenir).
2. **Envanter doluyor.** Tüm eşyalar toplanınca 10 yuvanın 10'u dolu (odun iki yuva tutuyor: yığın 4); giysiler giyilince yuvalar boşalıyor. İlk 10 dakikada sorun yok, ama kar kabı ve ikinci kap için yuva kalması test edildi (çalışıyor).
3. **Kap sayısı.** Ev tek kap veriyor; su iki kez eritiliyor. İstenirse ikinci kap konabilir (süre ~30 sn kısalır), karar GDD'ye bağlı.

## 2. Teknik kalite çıtası (özet CLAUDE.md'ye işlenir)

### Poligon bütçesi (ölçülen, `L_Town`)

| Parça | Üçgen |
| --- | --- |
| Arazi çekirdek (`SM_Terrain_Town`, Nanite kapalı) | 340.560 |
| Uzak dağ (`SM_Terrain_Far`, Nanite) | 14.415 |
| Bina (kulübe / hastane / apartman) | 1.300 / 2.100 / 5.500 |
| Ladin (Nanite) | ~575 |
| Kaya parçası (Nanite) | 1.300 - 5.000 |
| Mobilya parçası | 50 - 400 |
| Buz engeli | 812 |
| Terk edilmiş araba | ~350 |

Sahne: 511 aktör, ~23.700 örnek (ağaç ~10.300, kaya duvarı parçası ~10.100, mobilya ~1.200, iz ve diğerleri). Kural: tek bina 6.000 üçgeni, tek mobilya 1.000'i, tek prop 2.000'i geçmez; çoğaltılan her parça HISM ile yerleştirilir (`ABuzInstanceActor`).

### Doku çözünürlüğü

PBR seti üçlü (D, N, ORM). Yüzey dokuları: sıva, taş, ahşap, kaya, çatı 2048; beton, zemin, kar, yol 1024; küçük desen ve maske dokuları (iz, tabela) 128 - 512. Dünya dokuları döşemelidir (`M_Surface`, `Tiling` parametresi), bina başına benzersiz doku yoktur. Yeni doku 2048'i geçmez; gereksiz doku kanalı için ORM paketleme kullanılır.

### Işık yaklaşımı

Hedef 1080p, 60 FPS, **yazılım Lumen**, donanım ışın izleme ve Substrate kapalı. Güneş/ay hareketli yönlü ışık, gökyüzü ışığı gerçek zamanlı yakalama. İç mekân aydınlatması gün ışığı + az sayıda sabit nokta ışığıyla (gaz lambası 40 cd, ışık fonksiyonuyla titreşen); iç mekânlar öğlen bile koyu kalıyor (karar: hedef PC'de gözle ayarlanır). Soba ışığı ve fırtına aydınlatması hava aktöründen sürülür.

### Performans (RTX 3070 Ti, 1080p, Epic; `Docs/Perf/Perf-2026-11-17.md`)

73,5 - 112 FPS, takılma yok; en ağır nokta aile evi çevresi (Lumen GI + Nanite). VRAM %92 (7538 / 8192 MiB): yeni büyük doku ya da varlık eklenmeden önce yeniden ölçülür. Bütçe uyarısı: bu ölçümden sonra eklenen ~10.000 kaya parçası ve iz örnekleri yeniden profillenmedi.

## 3. Açık işler

- Kullanıcı gözüyle: HUD, altyazı, nefes bulutu, buzlu kapı ve izlerin görünümü; ev içi karanlığı.
- Isı düşüşü kararı (yukarıda bulgu 1).
- Kaya parçaları + izler sonrası performans ölçümü (hedef PC).
- Öğretimin ekran yazısı olmadan çalıştığının doğrulanması: sistem çalışıyor, gerçek oyuncu testi kullanıcıda.
