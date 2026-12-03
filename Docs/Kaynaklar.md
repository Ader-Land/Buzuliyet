# Olgusal içeriğin kaynak eşlemesi (Faz 7.G taslağı)

CLAUDE.md §4: radyo, epilog ve "Gerçek ve kurgu" ekranındaki her olgusal cümle bir kaynağa bağlıdır. Bu tablo cümle → kaynak eşlemesidir. Künyeler taslaktır; bağlantılar, sayfa ve paragraf numaraları **Faz 9'da birincil kaynaktan yeniden doğrulanır** (yayın öncesi kontrol listesi). Metinlerin kendisi `ST_UI`'dadır (anahtarlar aşağıda).

## Künyeler

- **[AR6-WG1-SPM]** IPCC, 2021: Summary for Policymakers. In: *Climate Change 2021: The Physical Science Basis.* Contribution of Working Group I to the Sixth Assessment Report of the Intergovernmental Panel on Climate Change. Cambridge University Press. doi:10.1017/9781009157896.001
- **[AR6-WG1-Ch9]** Fox-Kemper, B. ve diğ., 2021: Ocean, Cryosphere and Sea Level Change. In: *Climate Change 2021: The Physical Science Basis*, Bölüm 9. Cambridge University Press. doi:10.1017/9781009157896.011
- **[SROCC-Ch6]** Collins, M. ve diğ., 2019: Extremes, Abrupt Changes and Managing Risk. In: *IPCC Special Report on the Ocean and Cryosphere in a Changing Climate*, Bölüm 6. doi:10.1017/9781009157964.008
- **[AR6-WG3-SPM]** IPCC, 2022: Summary for Policymakers. In: *Climate Change 2022: Mitigation of Climate Change.* Contribution of Working Group III to the Sixth Assessment Report. Cambridge University Press. doi:10.1017/9781009157926.001
- **[AR6-SYR]** IPCC, 2023: *Climate Change 2023: Synthesis Report*, Summary for Policymakers. doi:10.59327/IPCC/AR6-9789291691647.001

## Radyo

| Satır | Cümle (kısaltılmış) | Olgusal iddia | Kaynak |
| --- | --- | --- | --- |
| `Radio_B2_1` | Bilim insanları yıllardır ... akıntı sisteminin zayıflayacağını söylüyordu. | AMOC'un ısınmayla zayıflaması beklenir | AR6-WG1-SPM; AR6-WG1-Ch9 ("very likely" zayıflama, 21. yy, tüm senaryolar) |
| `Radio_B2_2` | Ama bu hızda bir kırılmayı kimse beklemiyordu. | Kurgu tonu (tek gecede kırılma gerçek bir beklenti değil) | Kurgu; ani çöküşün bu yüzyılda beklenmediği: AR6-WG1-Ch9 ("medium confidence") |
| `Radio_B5_1` | Bilim insanlarına göre emisyonların hızla azaltılması ... riski azaltma şansı veriyordu. | Emisyon azaltımı çöküş riskini düşürür | SROCC-Ch6 (2300'e kadar çöküş: yüksek emisyonda "about as likely as not", düşük emisyonda "very unlikely"); AR6-WG1-Ch9 |
| `Radio_B5_2` | Yıllarca süren emisyonlar bu tür kırılma risklerini artırıyordu. | Isınma eşik/kırılma risklerini artırır | SROCC-Ch6; AR6-SYR |
| Diğer yayınlar (1, 3, 4, 6) | — | Olgusal iddia yok, kurgunun tonu | — |

## "Gerçek ve kurgu" ekranı (`Facts_*`, metin GDD "Gerçek ve kurgu ekranı")

| Anahtar | İddia | Kaynak |
| --- | --- | --- |
| `Facts_Fiction` | Tek gecede dünyayı kaplayan buzul çağı kurgudur | Kurgu açıklaması; AR6-WG1-Ch9 (AMOC çöküşü küresel buzul çağı değildir) |
| `Facts_Real_1` | AMOC 21. yüzyılda tüm senaryolarda "çok büyük olasılıkla" zayıflayacak | AR6-WG1-SPM; AR6-WG1-Ch9 |
| `Facts_Real_2` | Ani çöküş olmayacağına güven orta düzeyde; belirsizlik var | AR6-WG1-Ch9 |
| `Facts_Real_3` | 2300'e kadar çöküş: yüksek emisyonda "olası olduğu kadar olası olmayan", düşük emisyonda "çok olasılık dışı" | SROCC-Ch6 |
| `Facts_Real_4` | Etkiler bölgesel (Kuzey Atlantik çevresi), küresel buzul çağı değil | SROCC-Ch6; AR6-WG1-Ch9 |
| `Facts_Action` | Emisyon azaltımı, yenilenebilir enerji, verimlilik, doğal alanların korunması; bireysel ve kolektif eylem | AR6-WG3-SPM; AR6-SYR |

## Epilog anlatıcısı (`Epilogue_*`, üretim Faz 8; metin `Docs/Ses/Replik-Taslagi.md` §7)

| Anahtar | İddia | Kaynak |
| --- | --- | --- |
| `Epilogue_1` | Bir gecede donan dünya kurgudur | Kurgu açıklaması |
| `Epilogue_2` | Bilim tek gecelik bir buzul çağı öngörmüyor | AR6-WG1-SPM; AR6-WG1-Ch9 |
| `Epilogue_3` | Yaklaşık 1 °C ısınma; insan etkisi tartışmasız | AR6-WG1-SPM A.1 (2011-2020: 1,09 °C [0,95-1,20], 1850-1900'e göre) |
| `Epilogue_4` | Buzullar eriyor, deniz seviyesi yükseliyor, aşırı olaylar sıklaşıyor | AR6-WG1-SPM A.1-A.3 |
| `Epilogue_5` | AMOC'un bu yüzyılda zayıflaması bekleniyor; ani çöküş için belirsizlik sürüyor | AR6-WG1-SPM; AR6-WG1-Ch9; SROCC-Ch6 |
| `Epilogue_6` | Isınma, salınan sera gazına bağlı | AR6-WG1-SPM D.1 (kümülatif CO2 ile ısınma arasındaki neredeyse doğrusal ilişki) |
| `Epilogue_7` | Emisyon azaltımı, verimlilik, yenilenebilir enerji, doğal alanları korumak riski azaltır | AR6-WG3-SPM |
| `Epilogue_8` | Bireysel tercihler, topluluk çabası ve politikalar birlikte fark yaratır | AR6-WG3-SPM (talep tarafı ve politika bölümleri) |
| `Epilogue_9` | Bu hikâye bir uyarı. Hâlâ seçebiliriz. | Çağrı (olgusal iddia yok) |

## Oyun içi notlar ve kayıtlar

Kasaba halkının notları ve kayıtları (ör. "Raporlar yıllardır aşırı hava olaylarının artacağını söylüyordu") karakterin kendi gözlemidir, olgusal iddia olarak sunulmaz; yine de AR6-WG1-SPM A.3 (aşırı olayların artışı) ile çelişmez.
