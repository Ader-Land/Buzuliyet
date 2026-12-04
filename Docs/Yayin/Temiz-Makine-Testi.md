# Temiz makine testi (Faz 9.B)

Amaç: Unreal Engine ve Visual Studio kurulu olmayan bir Windows makinesinde Shipping paketinin kurulup baştan sona çökmeden çalıştığını görmek. Hedef PC (RTX 3070 Ti) bu testte de kullanılabilir; Unreal kuruluysa sonuç yine geçerlidir, ama "temiz" sayılmaz, not edilir.

## Hazırlık

1. `C:\Builds\Buzuliyet\Shipping\Windows` klasörünü olduğu gibi zip'le ve test makinesine kopyala (yaklaşık 1 GB).
2. Zip'i boşluk ve Türkçe karakter içermeyen bir klasöre aç (ör. `C:\Oyunlar\Buzuliyet`).
3. İlk çalıştırmada "Microsoft Visual C++ Redistributable" eksikse kurulum ister. Kurulum dosyası paketin içindedir: `Engine\Extras\Redist\en-us\vc_redist.x64.exe`.

## Kontrol listesi

Her satır için Evet ya da Hayır yaz; Hayır ise kısa not ve mümkünse ekran görüntüsü ekle.

| # | Adım | Beklenen |
| --- | --- | --- |
| 1 | `Buzuliyet.exe`'yi çift tıkla | Ana menü 30 sn içinde açılır, Türkçe harfler (ğ, ı, İ, ş) doğru |
| 2 | Windows Güvenlik Duvarı penceresi çıktı mı? | Çıkmaması beklenir; çıkarsa not et |
| 3 | Ayarlar → Kalite: Düşük, Orta, Yüksek, Epik | Görüntü değişir, çökme yok |
| 4 | Ayarlar → ses kaydırıcıları | Ses değişir |
| 5 | Emeği geçenler | Yazı kayar, Esc ile menüye dönülür |
| 6 | Yeni oyun | Açılış filmi müzikle oynar, altyazılar görünür |
| 7 | Film sırasında Esc | Duraklatma menüsü açılır, "Oyuna dön" ile film sürer |
| 8 | Uyanış sonrası yürü, eşyaları al, Tab | Envanter açılır, giysi giyilir |
| 9 | Esc → Ana menü → Devam et | Kaldığın yerden yüklenir, açılış yeniden oynamaz |
| 10 | 15-20 dk oyna (soba, market yolu) | Takılma, çökme, kaybolan doku yok |
| 11 | `stat fps` yerine: oyun içi akıcılık izlenimi (Epik, 1080p) | 60 FPS civarı akıcı |
| 12 | Çıkış | Oyun temiz kapanır |

## Toplanacaklar

- Kayıt dosyası konumu: `%LOCALAPPDATA%\Buzuliyet\Saved\SaveGames` altında `BuzMain.sav` var mı?
- Çökme olursa: `%LOCALAPPDATA%\Buzuliyet\Saved\Crashes` klasörünü zip'le gönder.
- Makine bilgisi: işlemci, ekran kartı, bellek, Windows sürümü, Unreal kurulu mu.
