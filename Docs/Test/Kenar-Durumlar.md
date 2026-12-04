# Kenar durumlar ve takılma taraması (Faz 9.C, 2026-12-04)

## Kayıt dayanıklılığı (düzeltildi ve doğrulandı)

**Önceki durum:**
- Kayıt doğrudan yuvaya yazılıyordu; yazma sırasında çıkış ya da çökme yarım dosya bırakabiliyordu.
- Bozuk ya da yarım dosya için doğrulama yoktu: ana menüde "Devam et" etkin kalıyor, yükleme başarısız oluyor ve oyuncu açılışsız, kayıtsız bir dünyada kalıyordu.
- Bozuk verinin okunması çökme riski taşıyordu.

**Şimdi (`UBuzSaveSubsystem`):**
- Kayıt bir kap içinde yazılır: `BUZS` imzası, CRC32, boyut ve ardından motorun kayıt baytları.
- Dosya önce `BuzMain.sav.tmp` olarak yazılır, sonra eski dosyanın üzerine taşınır.
- Okumada imza, boyut, CRC ve kayıt sürümü (`UBuzSaveGame.Version` = 3) denetlenir; tutmayan dosya yok sayılır.
- "Devam et" yalnızca geçerli bir kayıt varsa etkindir.
- Menü kurulduktan sonra kayıt bozulursa ya da silinirse "Devam et" yeni oyun gibi başlar: açılış oynar ve ilk kayıt yazılır.

**PIE testi:**

| Dosya | `HasSave` | Yükleme |
| --- | --- | --- |
| Geçerli kayıt | evet | başarılı |
| Yarıda kesilmiş | hayır | reddedildi |
| Sıfır bayt | hayır | — |
| Tek baytı bozuk | hayır | — |
| Eski biçim (kapsız) | hayır | — |

Hiçbir durumda geride `.tmp` dosyası kalmadı.

Geliştirme sürecindeki eski kayıtlar artık okunmaz (yeni kap ve sürüm 3).

## Takılma taraması (kod ve seviye verisi)

| Konu | Durum |
| --- | --- |
| Tek kullanımlık araçlar | Sorun yok. Levye ve kriko kepenkte, kazma atölye yolundaki buz engelinde, sigorta jeneratörde, boş bidon depoda, düz akü şarjda, bıçak gövdesi ve pimi tezgâhta, üç parça araçta harcanır. Her biri tek bir kapı için ve yalnızca bir kez gerekir. |
| Kupa | Sorun yok. Su kapıda da içmede de kullanılınca boş kupa geri gelir. |
| Ateş | Sorun yok. 2 çakmak (40 yakma) ve 32 odun (her biri 180 sn) var; dört sabit soba var. |
| Gaz ocağı ve tüp (aile evi kapısı) | Düzeltildi (aşağıda). Önceki durum: düşük risk. Ocak 720 sn, market tüpü 360 sn; kapıyı eritmek 45 sn sürer. Yedek tüp hastanede, ama hastane aile evinden sonra açılıyor. Oyuncu ocağı kapıdan önce yaklaşık 18 dk boşa yakarsa kapı açılamaz. |
| Çanta dolu iken eşya alma | Düzeltildi (aşağıda). Eşya yerde kalır, kaybolmaz; önceden hiçbir geri bildirim yoktu. |
| Ölüm döngüsü | Düşük risk. Ölüm yalnızca ısı 0'a inince olur. Kayıt yalnızca yanan sobada ya da yatakta (sıcak yerde) alınır, bu yüzden ölümden sonra sıcak bir noktaya dönülür. |
| Sıra dışı bölge gezisi | Sorun yok. Kapılar hikâye bayraklarına bağlı; ipucu adımı bayraklardan hesaplanır (`UBuzHintComponent::GetPendingStep`). |

## Kullanıcı kararları (2026-12-04) ve uygulama

- Çanta dolu: Araz "Çantamda yer kalmadı." der (`Bag_Full`, iç ses, `setup_narration.py`; `ABuzPickupActor` alınamayan eşyada sıraya koyar, üst üste binmez). PIE'de doğrulandı: 10/10 slotla mont alınamadı, satır sıraya girdi, mont yerinde kaldı.
- Gaz ocağı riski: yedek gaz tüpü hastaneden market kasasına taşındı (`Market_Pickup_SpareGas`, `place_market.py`; `place_hospital_interior.py` artık koymaz). Aile evi kapısından önce toplam 720 + 2 x 360 sn gaz erişilebilir. GDD güncellendi.
