# Paketleme (Faz 9.B)

Windows paketi Steam'siz üretilir (Steam entegrasyonu sonraya bırakıldı, 2026-12-03).

## Ayarlar

- `Config/DefaultGame.ini`
  - Proje: ad "Buzuliyet", sürüm 0.9.0, şirket "Ader-Land".
  - Paketleme: pak + IoStore, sıkıştırma, prerequisites dahil, varsayılan yapı Shipping.
  - Pişirilen haritalar: `L_MainMenu`, `L_Town`.
  - `/Game/Buzuliyet` her zaman pişirilir. Sebep: veri varlıkları, String Table, widget'lar ve sekanslar yol ile yükleniyor (`DA_UIStyle`, `DA_*Settings`, `DT_VoiceLines`, `DA_Cine_*`), haritalar onlara başvurmuyor.
  - `/Game/_Test`, `/Game/Developers`, `/Game/Collections` pişirilmez.
- `Buzuliyet.uproject`: Monolith eklentisi `TargetAllowList: Editor`. Editörü süren MCP köprüsü oyuna girmez; çalışma zamanı modülü ve eklenti bağımlılıklarını da oyuna taşımaz.
- Editör kapalıyken paketle: 8 GB RAM'de pişirme ve editör birlikte belleği bitirir.

## Komut (PowerShell)

`Development` (ölçüm ve duman testi için; konsol açık):

```powershell
& "C:\Program Files\Epic Games\UE_5.7\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Buzuliyet.uproject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -prereqs -archive "-archivedirectory=C:\Builds\Buzuliyet\Development" -utf8output -unattended
```

`Shipping` (dağıtım): aynı komut, `-clientconfig=Shipping`, arşiv klasörü `C:\Builds\Buzuliyet\Shipping`.

- Çıktı: `<arşiv>\Windows\Buzuliyet.exe`.
- Log: `C:\Builds\Buzuliyet\uat_*.log`.
- Oyun logu: Development'ta `<arşiv>\Windows\Buzuliyet\Saved\Logs`.
- Kayıtlar: Development'ta paket klasöründe (aşağıya bak); Shipping'de `%LOCALAPPDATA%\Buzuliyet\Saved\SaveGames\BuzMain.sav` (doğrulandı, 2026-12-04).
- Shipping: 763 MB, süreç adı `Buzuliyet-Win64-Shipping`, pencere başlığı "Buzuliyet", Güvenlik Duvarı izni sormaz.

## Duman testi notları

- Development paketi ilk açılışta Windows Güvenlik Duvarı izni sorar (uzaktan hata ayıklama araçları ağ dinler). Oyunun ağa ihtiyacı yok; "İptal et" yeterli.
- Development kayıtları paket klasöründe durur: `<arşiv>\Windows\Buzuliyet\Saved\SaveGames\BuzMain.sav`.
- Betikle tuş göndermek (PowerShell `SendKeys`) menüde çalışır, ama oyun içinde Esc Enhanced Input'a ulaşmaz. Duraklatmayı gerçek klavyeyle dene.
