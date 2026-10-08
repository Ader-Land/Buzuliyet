# Faz 0: Temel Kurulum

**Amaç:** Üretime başlamadan önce proje iskeletini, klasör düzenini ve araç hattını doğrulamak.
**GDD referansı:** Temel bilgiler, Üretim notları (Araçlar, Varlıklar).
**Bağımlılık:** Yok.

## Görevler

- [x] Kaynak kontrolü: yerel git deposu (`main`), `.gitignore`, Git LFS (`.gitattributes`). İlk commit kullanıcı onayını bekliyor
- [x] `Content/` klasör yapısını kur (bkz. CLAUDE.md, Adlandırma ve klasörler) ve `Developers`/`Collections` dışındaki test içeriğini (Door testi) temizle ya da `Content/_Test` altına al
- [x] C++ kararı: hibrit (C++ çekirdek + Blueprint içerik). `Source/Buzuliyet` modülü derlendi, CLAUDE.md'ye işlendi
- [x] Enhanced Input kurulumu: klavye-fare ve gamepad için Input Mapping Context ve temel Input Action'lar (hareket, bakış, etkileşim ve basılı tutma, envanter, radyo; GDD koşu/eğilme tanımlamaz, eklenmez)
- [x] Proje ayarları: yazılım Lumen, VSM açık; donanım RT ve Substrate kapalı; hedef RTX 3070 sınıfı / 60 FPS (kararlar CLAUDE.md'de)
- [x] Monolith MCP ve Blender MCP bağlantıları doğrulandı
- [x] Blender → Unreal FBX hattı doğrulandı: ölçek 1.0 (eski "100" notu geçersiz), UCX çarpışma çalışıyor, sınır kutusu birebir; CLAUDE.md §8 güncellendi
- [x] Varlık adlandırma ve ölçü standardı kilitlendi (CLAUDE.md): 1 UE = 1 cm, 50 cm ızgara, kat 250 cm, kapı 90x210, dış duvar 30 cm, iç duvar 15 cm
- [x] Test seviyesi (`/Game/_Test/L_Sandbox`) ve oyun modu/oyuncu denetleyicisi/karakter iskeleti (C++ + `BP_` sınıfları); PIE'de doğduğu ve ileri hareket ettiği doğrulandı

## Çıkış kriterleri

- Proje temiz açılıyor, git'te takip ediliyor.
- Bir Blender varlığı doğru ölçekte ve çarpışmayla Unreal'a hatasız aktarılabiliyor.
- Enhanced Input ile boş seviyede dolaşılabiliyor (klavye-fare doğrulandı; gamepad donanım yokluğunda doğrulanamadı, Faz 9'da test edilecek).

## Riskler

- Ölçek ve birim hataları sonraki tüm fazlara yayılır; bu yüzden ölçü standardı bu fazda kilitlenir.

## Notlar

- 2026-10-08: C++ ilk derleme ~22 dk (Monolith dahil); sonraki ~1 dk. Girdi eşlemesi değiştiricileri `default_key_mappings` dizisi üzerinden atanmalı (`map_key` dönüşü kopyadır).
- 2026-10-08: FBX testi 200x30x250 cm kutu ile yapıldı; test varlıkları silindi.
- 2026-10-08: Kullanıcı L_Sandbox'ta elle test etti: W/A/S/D yönleri, fare bakışı (yukarı = yukarı bak) ve kamera yüksekliği doğru. Gamepad donanımı yok, test edilmedi. Yürüme hızı (250 cm/s) makul; kasaba blokout'una göre Faz 3'te netleşecek.
