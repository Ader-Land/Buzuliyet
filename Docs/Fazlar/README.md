# Buzuliyet: Faz Planı

Merkez bilgi kaynağı **[GDD](../../Buzuliyet%20Oyun%20Tasarım%20Dokümanı%20%28GDD%29.md)** olarak kalır. Bu dosyalar GDD'yi çoğaltmaz; yalnızca üretim sırasını, görevleri ve çıkış kriterlerini verir. Tasarım kararı gerektiğinde GDD'ye bakılır, çelişki varsa GDD kazanır.

## Faz listesi

| Faz | Dosya | Kısa tanım |
| --- | --- | --- |
| 0 | [Faz-00](Faz-00-Temel-Kurulum.md) | Proje iskeleti, klasör yapısı, pipeline ve araçların doğrulanması |
| 1 | [Faz-01](Faz-01-Cekirdek-Prototip.md) | Gri kutu üzerinde oynanabilir hayatta kalma çekirdeği |
| 2 | [Faz-02](Faz-02-Hava-ve-Zaman.md) | Gün/gece, hava veri tablosu, fırtına |
| 3 | [Faz-03](Faz-03-Ortam-Kiti-ve-Kasaba.md) | Modüler bina kiti ve kasaba blokout (kapandı) |
| 4 | [Faz-04](Faz-04-Dikey-Dilim.md) | Araz'ın evi ve ilk 10 dakika (cilalı dikey dilim) (kapandı) |
| 5 | [Faz-05](Faz-05-Ilk-Yari.md) | Meydan, aile evi, market: ilk yarı ve orta nokta |
| 6 | [Faz-06](Faz-06-Ikinci-Yari.md) | Hastane, tamirhane, parça zinciri |
| 7 | [Faz-07](Faz-07-Anlatim-ve-Ses.md) | Radyo, kayıtlar, notlar, iç ses, altyazı, müzik |
| 8 | [Faz-08](Faz-08-Sinematikler.md) | Açılış, final sürüş, epilog (MetaHuman yerine kamera/siluet figürleri) |
| 9 | [Faz-09](Faz-09-Cila-ve-Yayin.md) | Optimizasyon, test, kaynak doğrulama, Steam |

## Sıra ve bağımlılıklar

Faz 0 → 1 → 2 sırayla gider. Faz 3, Faz 1-2 ile kısmen paralel başlayabilir. Faz 4, oyunun tonunu ve kalite çıtasını belirleyen dikey dilimdir; sonraki bölgeler bu çıtaya göre üretilir. Faz 5 ve 6 bölge bazlı modüler ilerler. Faz 7 içerik olarak Faz 4'ten itibaren beslenir ama toplu entegrasyonu 5-6'dan sonra yapılır. Faz 8, Faz 6 bittikten sonra başlar (final sürüş tamirhane ve araç varlıklarına bağlıdır); açılış sinematiğinin ön görselleştirmesi daha erken yapılabilir.

## Kullanım kuralları

- Bir faza başlarken ilgili dosyayı ve dosyada anılan GDD bölümlerini oku.
- Görev bitince onay kutusunu işaretle (`- [x]`) ve gerekiyorsa fazın "Notlar" bölümüne tarihli kısa bir satır ekle.
- Faz çıkış kriterleri sağlanmadan sonraki faza geçilmez; istisna kullanıcı onayıyla yapılır.
- Faz kapsamına yeni iş eklemek ya da bir işi başka faza taşımak kullanıcıya sorulur.
- GDD'deki sayısal değerler başlangıç tahminidir; prototipte ayarlanan değerler önce GDD'ye işlenir.
