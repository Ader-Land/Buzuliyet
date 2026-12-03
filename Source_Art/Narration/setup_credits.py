"""Phase 7.G (editor, idempotent): the text data of the "fact and fiction" screen, the epilogue narrator and the credits in ST_UI. Only data: the
screens themselves come in Phase 8 (epilogue) and Phase 9 (credits). Texts: GDD "Gercek ve kurgu ekrani" (Facts_*), Docs/Ses/Replik-Taslagi.md
section 7 (Epilogue_*), Docs/Credits.md (Credits_*). Every factual sentence is mapped to a source in Docs/Kaynaklar.md."""
import unreal

TEXTS = {
    # "Gercek ve kurgu" (GDD, approved)
    'Facts_Title': 'Gerçek ve kurgu',
    'Facts_Fiction': 'Oyundaki, tek gecede tüm dünyayı kaplayan buzul çağı kurgudur; bilim insanlarının beklediği bir senaryo değildir.',
    'Facts_Real_1': "Atlantik'teki büyük okyanus akıntı sistemi (AMOC), IPCC'nin Altıncı Değerlendirme Raporu'na göre 21. yüzyılda tüm senaryolarda \"çok büyük olasılıkla\" zayıflayacaktır.",
    'Facts_Real_2': "21. yüzyılda ani bir çöküş yaşanmayacağına dair IPCC'nin güveni orta düzeydedir; bilim insanları bu konuda hemfikir değildir ve belirsizlik vardır.",
    'Facts_Real_3': "IPCC'nin Okyanus ve Kriyosfer Özel Raporu'na göre, yüksek emisyon senaryolarında 2300'e kadar bir çöküş \"olası olduğu kadar olası olmayan\" düzeydedir, düşük emisyonlarda ise \"çok olasılık dışıdır\"; yani çöküş uzun vadede emisyonların azaltılmasıyla önlenebilir.",
    'Facts_Real_4': 'Böyle bir çöküşün etkileri, özellikle Kuzey Atlantik çevresinde bölgesel hava düzenlerinde ani değişimler olarak ortaya çıkar; küresel buzul çağı değildir.',
    'Facts_Action': 'Fosil yakıt emisyonlarını hızla azaltmak, yenilenebilir enerjiye ve enerji verimliliğine geçmek, doğal alanları korumak; bireysel olarak enerji, ulaşım ve tüketim tercihleri, kolektif olarak oy, topluluk ve iklim politikalarını talep etmek.',
    'Facts_Sources': 'Kaynaklar: IPCC AR6 Çalışma Grubu I, Bölüm 9 ve Karar Vericiler İçin Özet (2021); IPCC Okyanus ve Kriyosfer Özel Raporu, Bölüm 6 (2019); IPCC AR6 Çalışma Grubu III, Karar Vericiler İçin Özet (2022); IPCC AR6 Sentez Raporu (2023).',
    # epilogue narrator (Replik-Taslagi section 7; produced in Phase 8)
    'Epilogue_1': 'Az önce yaşadığınız, bir gecede donan dünya bir kurgudur.',
    'Epilogue_2': 'Bilim, tek bir gecede dünyayı kaplayan bir buzul çağı öngörmüyor.',
    'Epilogue_3': 'Gerçek olan şu: Dünya, sanayi öncesine göre yaklaşık bir derece ısındı ve bunun insan faaliyetlerinden kaynaklandığı artık tartışma konusu değil.',
    'Epilogue_4': 'Buzullar eriyor, deniz seviyesi yükseliyor, aşırı hava olayları sıklaşıyor.',
    'Epilogue_5': "Atlantik'teki büyük okyanus akıntı sisteminin bu yüzyıl boyunca zayıflaması bekleniyor. Bilim insanlarına göre ani bir çöküş için ise belirsizlik sürüyor.",
    'Epilogue_6': 'Ne kadar ısınacağımız, bugün ne kadar sera gazı saldığımıza bağlı.',
    'Epilogue_7': 'Emisyonları hızla azaltmak, enerjiyi verimli kullanmak, yenilenebilir enerjiye geçmek ve doğal alanları korumak riski azaltır.',
    'Epilogue_8': 'Bireysel tercihlerimiz, toplulukların çabası ve iklim politikaları birlikte fark yaratır.',
    'Epilogue_9': 'Bu hikâye bir uyarı. Hâlâ seçebiliriz.',
    # credits (Docs/Credits.md)
    'Credits_Sound': 'Ses efektleri: Kenney ve Freesound katkıcıları (CC0)',
    'Credits_Music': 'Müzik: Andrewkn, xkeril ve jcmbo369 (Freesound, CC0)',
    'Credits_Icons': 'Simgeler: Delapouite, Lorc, Guard13007 ve game-icons.net katkıcıları (CC BY 3.0)',
    'Credits_Fonts': 'Yazı tipleri: Oswald ve Barlow (SIL Open Font License 1.1)',
}

st = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
for k, v in TEXTS.items():
    unreal.BuzTextTools.set_string_table_entry(st, k, v)
unreal.EditorAssetLibrary.save_loaded_asset(st)
print('credits and facts texts:', len(TEXTS))
