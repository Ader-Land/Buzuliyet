# Lisans denetimi (Faz 9.E, 2026-12-04)

| Kalem | Lisans | Durum |
| --- | --- | --- |
| Unreal Engine 5.7 | Epic EULA (gelir eşiğinin üstünde telif payı) | Kredilerde ve `THIRD_PARTY_NOTICES.txt`'de ticari marka bildirimi var (`Credits_Unreal`) |
| Monolith (MCP eklentisi) | Üçüncü taraf | Yalnızca editör (`TargetAllowList: Editor`), oyun paketine girmez |
| Motor eklentileri (Enhanced Input, Niagara, Level Sequence vb.) | Epic EULA | Motorun parçası, ek yükümlülük yok |
| Fab / Megascans | — | Kullanılmıyor (`Content/ThirdParty` boş) |
| Modeller, dokular, animasyonlar | Kendi üretimimiz (Blender betikleri) | Yükümlülük yok |
| Simgeler (game-icons.net) | CC BY 3.0 | Atıf kredilerde (`Credits_Icons`) ve `THIRD_PARTY_NOTICES.txt`'de; "badges" setinin yazarı Delapouite (GitHub geçmişi) |
| Yazı tipleri: Oswald, Barlow | SIL OFL 1.1 | Lisans metinleri oyunla dağıtılıyor (`Content/Licenses/*-OFL.txt`) |
| Tabela yazıları | Barlow SemiBold (OFL) | Arial'den yeniden basıldı: Microsoft'un yazı tipi SSS'si bitmap dönüştürmeyi yasaklıyor, oyunlara gömme için ek hak istiyor |
| Ses efektleri: Kenney, Freesound | CC0 1.0 | Atıf zorunlu değil, yine de kredilerde (`Credits_Sound`); kaynak listesi `Source_Art/Audio/Downloaded/SOURCES.md` |
| Müzik: Andrewkn, xkeril, jcmbo369 (Freesound) | CC0 1.0 | Kredilerde (`Credits_Music`) |
| Kendi sentezimiz (yer tutucu sesler) | — | Yükümlülük yok |
| IPCC raporları (bilimsel kaynak) | Alıntı ve atıf | Künyeler ve DOI'ler kredilerde ve `Docs/Kaynaklar.md`'de; metinler özetlenerek kullanıldı, kopyalanmadı |

Pakette gevşek dosya olarak `Buzuliyet/Content/Licenses/` klasörü bulunur (`DefaultGame.ini` `DirectoriesToAlwaysStageAsNonUFS`); bir sonraki paketlemede doğrulanır.
