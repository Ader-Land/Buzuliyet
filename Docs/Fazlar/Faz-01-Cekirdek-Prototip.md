# Faz 1: Çekirdek Prototip

**Amaç:** Gri kutu (blockout) üzerinde, görselden bağımsız oynanabilir hayatta kalma çekirdeğini kurmak ve hissi doğrulamak.
**GDD referansı:** Oynanış ve hayatta kalma sistemleri, Sayısal başlangıç değerleri, Arayüz ve geri bildirim.
**Bağımlılık:** Faz 0.

## Görevler

- [ ] Birinci şahıs karakter: yürüme (~2,5 m/s), bakış, etkileşim izi (line trace), el/kol yuvası
- [ ] Ölçer sistemi (modüler bileşen): ısı, açlık, susuzluk, yorgunluk; GDD'deki oranlar ve çarpanlar veri varlığından okunur
- [ ] Isı modeli: dışarıda/içeride, gece/fırtına çarpanı, giysi koruması, ateş başında toparlanma, eşikler (25 / 10 / 0)
- [ ] Giysi sistemi: 4 slot, koruma yüzdeleri, giy/çıkar
- [ ] Envanter: 10-12 slot, her eşya bir slot, yığın kuralları (konserve 3, odun 4)
- [ ] Ateş sistemi: soba (kapalı mekan, yakıt, yanma süresi), taşınabilir gaz ocak (rüzgarda söner), sabit ateş noktaları
- [ ] Yemek ve su: konserve ısıtma, kar toplama ve eritme (ateş gerektirir)
- [ ] Yorgunluk ve uyku: yatakta uyku, zaman atlaması, ısıtılmış sığınak şartı
- [ ] Kayıt ve ölüm: ateş noktası/yatak ile kayıt, ısı 0'da ölüm ve son kayıttan devam
- [ ] Basılı tutma etkileşimi (kapı eritme, kriko, marş ve zincir için ortak altyapı)
- [ ] Minimum HUD: dört çubuk, etkileşim istemi (yalnızca simge/kısa eylem etiketi; öğretici metin değil, GDD "ekran yazısıyla öğretim yok"), envanter ve giysi ekranı (gri kutu seviyesi)
- [ ] Eşik geri bildirimleri: nefes buharı, titreme, buzlanan ekran kenarı (basit sürüm)
- [ ] İpucu sistemi: 90 sn ve 3 dk takılma zamanlayıcıları (içerik yer tutucu)

## Çıkış kriterleri

- Gri kutu bir odada ve dışarıda ısı döngüsü (giy → çık → üşü → ateşe dön → ısın) oynanabiliyor ve GDD'deki 5-8 dakikalık güvenli aralığı veriyor.
- Kayıt, ölüm ve devam akışı hatasız çalışıyor.
- Tüm oranlar kod içinde sabitlenmeden veri varlığından ayarlanabiliyor.

## Riskler

- Sistemler hikayenin önüne geçmemeli; "orta derinlik" ilkesi korunur, gereksiz mekanik eklenmez.

## Notlar

-
