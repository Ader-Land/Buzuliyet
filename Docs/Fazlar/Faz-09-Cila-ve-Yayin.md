# Faz 9: Cila ve Yayın

**Amaç:** Optimizasyon, test, kaynak doğrulama ve Steam yayın hazırlığı.
**GDD referansı:** Üretim notları (Performans, Kapsam ilkesi), Sosyal farkındalık amacı (Yanlış bilgi riski), Arayüz (Menü ve ayarlar), Açık noktalar.
**Bağımlılık:** Faz 5-8.

## Görevler

- [ ] Performans: hedef güçlü PC üzerinde profil; Lumen/Nanite/VSM, volumetrik bulut ve kar efektleri için bütçe ve ayar
- [ ] Ölçeklenebilirlik ayarları (grafik seçenekleri) ve kare hızı hedefi kararı
- [ ] Ana menü: yeni oyun, devam, ayarlar (ses, grafik, fare hassasiyeti), çıkış; Türkçe ses ve altyazı. (2026-11-24: menü, duraklatma ve ayarlar Faz 4 UI elden geçirmede yapıldı; burada kalan: son cila, ses kategorileri, gamepad testi)
- [ ] Gamepad ve klavye-fare tam test (gamepad Faz 0'da donanım olmadığı için hiç denenmedi)
- [x] Kayıt sisteminin dayanıklılık testi (bozuk kayıt, çıkış anı, uyku otomatik kaydı)
- [x] Soft-lock ve kenar durum testleri (envanter dolu, kaynak tükenmiş, sıra dışı bölge gezimi)
- [ ] Oyun dengesi: sayısal değerlerin son ayarı ve GDD'nin güncellenmesi; 1-2 saat süre hedefi doğrulaması
- [ ] Dış oyun testi (en az birkaç kişi) ve geri bildirim turu
- [x] Olgusal içerik doğrulaması: radyo, epilog ve "gerçek ve kurgu" ekranındaki tüm cümlelerin kaynak künyeleriyle ve bağlantılarla yeniden kontrolü
- [x] Krediler ve kaynak listesi; Fab/Megascans ve eklenti lisans kontrolü
- [ ] Oyun adının kesinleşmesi ve mağaza materyalleri (kapsül görselleri, fragman, açıklama)
- [ ] Steam entegrasyonu ve paketleme (Windows), temiz makinede kurulum testi
- [ ] Yayın kontrol listesi ve ilk sürüm etiketi

## Çıkış kriterleri

- Paketlenmiş oyun temiz bir makinede baştan sona çökmeden oynanıyor.
- Olgusal içeriğin tamamı doğrulanmış ve kaynakları kredilerde.
- Kullanıcı yayın onayını verir.

## Riskler

- Optimizasyona ayrılacak zaman sürekli ertelenir; bu yüzden performans takibi Faz 2'den itibaren yapılır.
- Kapsam ilkesi: ekstra içerik sonraki sürüme bırakılır.

## Notlar

- 2026-12-03: Kararlar: gamepad testi ertelendi (donanım yok); Steam entegrasyonu ve mağaza materyalleri sonraya; oyun adı "Buzuliyet" kesinleşti; hedef PC (RTX 3070 Ti) ölçümü yapılabilir. Kredi ekranı kullanıcı isteğiyle fazın ilk adımı (9.A).
- 2026-12-03 (9.A): Kredi ekranı `WBP_Credits` + `UBuzCreditsWidget` (`Credits_*`, `Menu_Credits` "Emeği geçenler"; `setup_credits.py`): siyah fon üzerinde yavaş kayan yazı (yapım Ader-Land, araçlar: Unreal Engine 5.7 ve Blender, ses/müzik/simge/yazı tipi atıfları, beş bilimsel kaynak, Epic EULA ticari marka bildirimi), son satır "Oynadığınız için teşekkürler." ortada durur, sonra kararır. Hız ve bekleme `DA_UIStyle` (`CreditsScrollSpeed` 45, `CreditsEndHoldSeconds` 4). Ana menüden açılır (Esc/Enter/tıklama kapatır); oyun sonunda "Gerçek ve kurgu"dan sonra atlanamaz olarak oynar, bitince ana menü. PIE'de doğrulandı: menü girişi, kayma, menüye dönüş, Epilog → Gerçek ve kurgu → Krediler → ana menü.
- 2026-12-04 (9.B): İlk Windows paketi (Development, 1,07 GB, pişirme uyarısız; ayar ve komut `Docs/Yayin/Paketleme.md`). Monolith eklentisi `TargetAllowList: Editor` ile oyundan çıkarıldı; `/Game/Buzuliyet` her zaman pişirilir (veri varlıkları yol ile yükleniyor). Oyun hedefinde birleşik derleme çakışması (`FadeInSeconds`, Facts ve Credits) düzeltildi. Yerel duman testi: ana menü, "Emeği geçenler" aç/kapa, yeni oyun → açılış + uyanış + otomatik kayıt, envanter, "Devam et" ile kayıttan yükleme (açılış yeniden oynamadı), Esc ile duraklatma (kullanıcı gerçek klavyeyle doğruladı; SendKeys ile gönderilen Esc Enhanced Input'a ulaşmıyor). Development paketi ilk açılışta Windows Güvenlik Duvarı izni soruyor (oyunun ağa ihtiyacı yok; Shipping'de yeniden bakılacak). Log uyarıları: Nanite açık araç/otobüs durağı mesh'lerinde saydam cam (9.D'de Nanite kapatılacak), ana menü haritasındaki hava aktörünün ayar varlığı yok (zararsız). Kalan: Shipping paketi ve hedef PC'de temiz makine testi.
- 2026-12-04 (9.B): Shipping paketi (763 MB, uyarısız, `C:\Builds\Buzuliyet\Shipping`): ana menü açılıyor, Güvenlik Duvarı izni sormuyor, yeni oyun açılışı oynatıyor, kayıt `%LOCALAPPDATA%\Buzuliyet\Saved\SaveGames`'e yazılıyor. Temiz makine kontrol listesi `Docs/Yayin/Temiz-Makine-Testi.md` (hedef PC'de kullanıcı tarafından yapılacak).
- 2026-12-04 (9.C): Kayıt kabı (`BUZS` imzası + CRC32 + boyut), geçici dosyaya yazıp taşıma, okumada sürüm denetimi (`UBuzSaveGame.Version` 3); "Devam et" yalnızca geçerli kayıtta etkin, kayıt sonradan bozulursa yeni oyun açılışla başlar. PIE testi: geçerli, yarım, boş, tek baytı bozuk, eski biçim dosyaları; `.tmp` kalmıyor. Takılma taraması ve kararlar `Docs/Test/Kenar-Durumlar.md`: çanta dolu iç ses satırı `Bag_Full`, yedek gaz tüpü markete taşındı (GDD güncellendi). Eski geliştirme kayıtları artık okunmaz.
- 2026-12-04 (9.E): Olgusal içerik birincil kaynaktan doğrulandı (ipcc.ch çevrim içi metinleri, tarayıcıyla; otomatik indirme 403): AR6 WG1 SPM A.1, A.1.2, A.1.5, A.1.7, A.3, C.3.4, D.1.1; SROCC SPM A.2.7, B.2.7; AR6 WG3 SPM C.3, C.4, C.9, C.10; beş DOI doi.org'da çözümlendi. Metin değişikliği gerekmedi (`Docs/Kaynaklar.md` paragraf numaralarıyla güncellendi). Lisans denetimi `Docs/Yayin/Lisanslar.md`: Fab/Megascans yok, Monolith pakete girmez, "badges" simgelerinin yazarı Delapouite, tabelalar Arial'den Barlow SemiBold'a (OFL) yeniden basıldı, OFL metinleri ve `THIRD_PARTY_NOTICES.txt` `Content/Licenses` ile pakete gevşek dosya olarak girer.
- 2026-12-22 (1.0.0): Fare taban hızı yarıya indi (`IMC_Default` fare çarpanı 0,5; oyuncu geri bildirimi). Shipping paketi 1.0.0 (769 MB, zip 514 MB, uyarısız, `C:\Builds\Buzuliyet\Shipping-1.0.0`), GitHub sürümü `v1.0.0`. Duman testi: menü, yeni oyun, açılış, uyanış, otomatik kayıt, "Devam et", envanter; `Content/Licenses` pakette. Açık: temiz makine testi, hedef PC performansı, dış test, seslerin ticari kullanım hakkı. Betikle oyun içi tuş: `SendKeys` çok kısa basar; tarama kodlu `keybd_event` ile ~250 ms basılı tutmak çalışır (Tab ile doğrulandı).
