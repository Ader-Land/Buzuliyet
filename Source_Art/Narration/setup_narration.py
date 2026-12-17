"""Creates the narration content in the editor (idempotent): radio static sound, ST_UI strings, DT_VoiceLines, DA_Item_Radio.
Inner-voice lines were approved 2026-11-25 and the Phase 5 lines (market, family house, voice message, Broadcasts 3 and 5) on 2026-12-01
(GDD "Metin taslaklari"); radio texts come from the GDD broadcast table. LINES is the complete table: the data table is rebuilt from it."""
import unreal

HERE = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Source_Art'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary

# ---- radio static (placeholder crackle, looping)
t = unreal.AssetImportTask()
t.set_editor_property('filename', HERE + r"\Audio\RadioStatic.wav")
t.set_editor_property('destination_path', '/Game/Buzuliyet/Audio')
t.set_editor_property('destination_name', 'SW_RadioStatic')
t.set_editor_property('automated', True)
t.set_editor_property('replace_existing', True)
t.set_editor_property('save', False)
tools.import_asset_tasks([t])
wave = unreal.load_asset('/Game/Buzuliyet/Audio/SW_RadioStatic')
wave.set_editor_property('looping', True)
lib.save_asset('/Game/Buzuliyet/Audio/SW_RadioStatic')

# ---- lines: id -> (kind, seconds, gap, Turkish text)
LINES = {
    'Wake_WhereIsEveryone': ('InnerVoice', 2.8, 1.2, 'Herkes nerede?'),
    'Cold_Feeling': ('InnerVoice', 2.6, 0.5, '\u00dc\u015f\u00fcyorum.'),
    'Door_Stuck': ('InnerVoice', 3.0, 0.5, 'Bu kap\u0131 neden a\u00e7\u0131lm\u0131yor?'),
    'FamilyDoor_Stuck': ('InnerVoice', 4.2, 0.5, 'Bu buz sıcak suyla çözülmez. Daha güçlü bir ısı lazım.'),
    'Sleep_TooCold': ('InnerVoice', 2.8, 0.5, 'Burada uyursam donarım.'),
    'Radio_Missing': ('InnerVoice', 3.2, 0.5, 'Radyoyu almadan \u00e7\u0131kmamal\u0131y\u0131m.'),
    'Radio_B1_1': ('Radio', 3.4, 0.6, 'Bu bir acil durum yay\u0131n\u0131d\u0131r.'),
    'Radio_B1_2': ('Radio', 4.0, 0.6, 'S\u0131cakl\u0131klar d\u00fcnya genelinde h\u0131zla d\u00fc\u015f\u00fcyor.'),
    'Radio_B1_3': ('Radio', 4.4, 0.8, 'S\u0131\u011f\u0131nabilecek durumdaysan\u0131z i\u00e7eride kal\u0131n.'),
    'Radio_B2_1': ('Radio', 8.0, 0.6, 'Bilim insanlar\u0131 y\u0131llard\u0131r, \u0131s\u0131nan iklimle birlikte Atlantik\'teki b\u00fcy\u00fck okyanus ak\u0131nt\u0131 sisteminin zay\u0131flayaca\u011f\u0131n\u0131 s\u00f6yl\u00fcyordu.'),
    'Radio_B2_2': ('Radio', 4.4, 0.8, 'Ama bu h\u0131zda bir k\u0131r\u0131lmay\u0131 kimse beklemiyordu.'),
    # ---- Phase 5 (approved 2026-12-01). Broadcast 3: first market entry; Broadcast 5: leaving the family house after the message
    'Radio_B3_1': ('Radio', 3.0, 0.8, 'Meydandayız, kimse var mı?'),
    'Radio_B3_2': ('Radio', 4.4, 0.6, 'Çıkış yolu hâlâ açık ama uzun sürmez...'),
    'Radio_B5_1': ('Radio', 8.4, 0.8, 'Bilim insanlarına göre emisyonların hızla azaltılması, bu akıntı sisteminin zayıflamasını yavaşlatma ve ani bir kırılma riskini azaltma şansı veriyordu.'),
    'Radio_B5_2': ('Radio', 4.8, 0.8, 'Yıllarca süren emisyonlar bu tür kırılma risklerini artırıyordu.'),
    'Radio_B5_3': ('Radio', 3.2, 0.6, 'Bunu bir uyarı olarak duyun.'),
    # the parents' recorded message (kind Recording, speaker as the 5th element)
    'Message_1': ('Recording', 5.6, 0.7, 'Araz... oğlum... kapına gittik, yüz kere vurdum. Sesimi duymadın mı?', 'Mother'),
    'Message_2': ('Recording', 3.8, 0.7, 'Sakin ol Ayşe. Uyuyordur, çok derin uyur.', 'Father'),
    'Message_3': ('Recording', 3.6, 0.7, 'Bırakıp gidemem Mehmet, bırakamam!', 'Mother'),
    'Message_4': ('Recording', 8.0, 0.8, 'Yol kapanıyor. Duydun radyoyu. Araz... bunu dinliyorsan çıkışın tarafındayız. Ne yapıp yapıp çık oğlum.', 'Father'),
    'Message_5': ('Recording', 5.4, 0.0, 'Seni seviyoruz Araz. Sakın üşüme... sakın...', 'Mother'),
    # inner voice
    'Shutter_Stuck': ('InnerVoice', 3.6, 0.5, 'Kepenk buzla kaynamış. Bir şeyle ayırmam lazım.'),
    'Shutter_NeedsSupport': ('InnerVoice', 3.8, 0.5, 'Tek başıma kaldıramam. Altına bir destek lazım.'),
    'Market_FirstEntry': ('InnerVoice', 3.6, 0.5, 'Raflar bomboş. Herkes aceleyle toplamış.'),
    'FamilyHouse_Call': ('InnerVoice', 2.4, 1.2, 'Anne? Baba?'),
    'FamilyHouse_Empty': ('InnerVoice', 2.2, 0.5, 'Kimse yok.'),
    'FamilyHouse_Lamp': ('InnerVoice', 4.2, 0.5, 'Lambanın yağı bitmek üzere. Gideli çok olmamış.'),
    'Message_After_1': ('InnerVoice', 3.2, 1.0, 'Kapıyı çalmışlar. Duymadım.'),
    'Message_After_2': ('InnerVoice', 4.0, 0.5, 'Çıkışa gidiyorlar. Ben de gideceğim.'),
    'Barrier_NeedsTool': ('InnerVoice', 3.0, 0.5, 'Bu buzu elle açamam.'),
    'Tank_NeedsCan': ('InnerVoice', 3.4, 0.5, 'Tankta yakıt var. Ama taşıyacak bir şeyim yok.'),
    # ---- Phase 6 (approved 2026-12-02): hospital generator, charger, workshop and the vehicle parts
    'Generator_FuseBlown': ('InnerVoice', 3.0, 0.5, 'Sigorta yanmış. Yenisi lazım.'),
    'Generator_SwitchFirst': ('InnerVoice', 3.0, 0.5, 'Önce şalteri açmalıyım.'),
    'Generator_Fail_1': ('InnerVoice', 3.0, 0.5, 'Tutmadı. Soğuktan olmalı.'),
    'Generator_Fail_2': ('InnerVoice', 2.6, 0.5, 'Bir daha deneyeyim.'),
    'Generator_Running': ('InnerVoice', 3.4, 0.5, 'Çalıştı. Hastane artık ısınır.'),
    'Hospital_NoPower': ('InnerVoice', 3.2, 0.5, 'Elektrik yok. Kapı açılmıyor.'),
    'Charger_NoPower': ('InnerVoice', 3.2, 0.5, 'Şarj cihazında elektrik yok.'),
    'Charger_Charging': ('InnerVoice', 3.2, 0.5, 'Şarj oluyor. Biraz beklemeliyim.'),
    'Workshop_SideDoorLocked': ('InnerVoice', 3.4, 0.5, 'Kilitli. Başka bir yol lazım.'),
    'Workshop_GarageFrozen': ('InnerVoice', 4.6, 0.5, 'Büyük kapı buzla kaynamış. İçeriden açılan bir yolu olmalı.'),
    'Blade_NeedsPin': ('InnerVoice', 2.4, 0.5, 'Pimi eksik.'),
    'Vehicle_BatteryFitted': ('InnerVoice', 2.4, 0.5, 'Akü yerinde.'),
    'Vehicle_FuelFitted': ('InnerVoice', 2.4, 0.5, 'Yakıt tamam.'),
    'Vehicle_BladeFitted': ('InnerVoice', 2.4, 0.5, 'Bıçak takıldı.'),
    'Vehicle_Ready': ('InnerVoice', 3.4, 0.5, 'Hazır. Sıra çıkışta.'),
}
# ---- Phase 7 (approved 2026-12-02, Docs/Ses/Replik-Taslagi.md): inner voice states, places, hints, radio 4 and 6. Seconds follow the text length.
P7 = [
    ('Cold_25', 'Parmaklarım uyuştu. Isınmam lazım.'), ('Cold_10', 'Çok üşüyorum. Hemen bir ateş bulmalıyım.'), ('Cold_Recover', 'Biraz daha iyi. Neyse ki.'),
    ('Hunger_Low', 'Midem kazınıyor. Yiyecek bir şey lazım.'), ('Hunger_Critical', 'Çok acıktım. Dizlerimde derman kalmadı.'),
    ('Thirst_Low', 'Boğazım kurudu. Bir şey içmeliyim.'), ('Thirst_Critical', 'Dilim damağım kurudu. Su bulmalıyım.'),
    ('Fatigue_Low', 'Gözlerim kapanıyor. Dinlenmem lazım.'), ('Fatigue_Critical', 'Ayakta duracak halim yok. Bir yatak lazım.'),
    ('Night_Falls', 'Hava kararıyor. Gece daha da soğuk olacak.'), ('Storm_Warning', 'Rüzgâr değişti. Bir şey geliyor.'),
    ('Storm_Begin', 'Fırtına! Kapalı bir yer bulmalıyım.'), ('First_Fire', 'Ateş... Sonunda biraz sıcak.'),
    ('First_Hot_Can', 'Sıcak yemek. Ne kadar özlemişim.'), ('First_Clothing', 'Daha iyi. Rüzgâr geçmiyor artık.'),
    ('Lighter_Low', 'Çakmağın gazı bitmek üzere.'),
    # Phase 9.C (approved 2026-12-04): a pickup refused because every bag slot is taken
    ('Bag_Full', 'Çantamda yer kalmadı.'),
    ('Square_First', 'Meydan... Hiç bu kadar sessiz olmamıştı.'), ('Hospital_Warm', 'Burası sıcak. Jeneratör işe yarıyor.'),
    ('Hospital_Beds', 'Yataklar boş. Herkes çıkmış.'), ('Workshop_Inside', 'Traktör yarım kalmış. Biri bitirmeye çalışmış.'),
    ('Battery_Taken', 'Şarjlı. Bunu bir yere takmam gerek.'), ('Fuel_Taken', 'Bidon doldu. Bu bir araca yarar.'),
    ('Resolve_1', 'Beklemek yok. Çıkış yolunu açmam lazım.'), ('Resolve_2', 'Buz yığını gitti. Yolun ucunda tamirhane var.'),
    ('Hint_Home_1', 'Herkes nerede? Dışarı çıkmam lazım.'), ('Hint_Home_2', 'Buz kapıyı tutuyor. Sıcak bir şey işe yarayabilir.'),
    ('Hint_Market_1', 'Meydanın kuzeyinde bir market vardı.'), ('Hint_Market_2', 'Marketin kepengi donmuş. Sokaktaki arabalarda bir şeyler olabilir.'),
    ('Hint_FamilyDoor_1', 'Aile evine gitmem lazım.'), ('Hint_FamilyDoor_2', 'O buz için sıcak su yetmez. Çok daha güçlü bir ısı lazım.'),
    ('Hint_Message_1', 'Evde bir şey bırakmışlar mı?'), ('Hint_Message_2', 'Babamın masasındaki cihaza bakmalıyım.'),
    ('Hint_Leave_1', 'Burada daha fazla kalamam.'), ('Hint_Leave_2', 'Dışarı çıkmalıyım. Yol beni bekliyor.'),
    ('Hint_Pickaxe_1', 'Yol buzla kapalı. Babamın kazması vardı.'), ('Hint_Pickaxe_2', 'Kazma, evin güneyindeki kulübedeydi.'),
    ('Hint_Dig_1', 'Atölye yolundaki buzu açmalıyım.'), ('Hint_Dig_2', 'Kazmayla o buz yığınını kıracağım.'),
    ('Hint_Parts_1', 'Traktörü çalıştırmak için üç parça lazım: akü, yakıt, bıçak.'), ('Hint_Parts_2', 'Akü hastanede, yakıt markette olmalı.'),
    ('Hint_Generator_1', 'Hastanenin dışında bir jeneratör kulübesi vardı.'), ('Hint_Generator_2', 'Sigorta yanmış olmalı. Ambulansa bakmalıyım.'),
    ('Hint_Workshop_1', 'Büyük kapı donmuş. Çatıya çıkabilirsem...'), ('Hint_Workshop_2', 'Cephedeki merdiven çatıya çıkıyor.'),
]
for _id, _text in P7:
    LINES[_id] = ('InnerVoice', round(max(2.4, 0.07 * len(_text) + 0.9), 1), 0.5, _text)
LINES['Radio_B4_1'] = ('Radio', 5.2, 0.6, 'Son tahliye çağrısı. Bölgeden çıkabilecek herkes hemen yola çıksın.')
LINES['Radio_B6_1'] = ('Radio', 5.4, 0.6, 'Sesinizi duyan var mı? Kurtarma ekibi yoldadır. Yaklaşıyoruz.')
# ---- Phase 7.F (approved 2026-12-02): the townspeople's recordings (kind Recording, speaker Townsperson)
REC = [
    ('Rec_Shop_1', 'Kepengi indirdim ama kimse beklemedi. İtip kakıp girdiler.'),
    ('Rec_Shop_2', 'Raflar boşalırken insanın neye dönüştüğünü gördüm. Hırs... buz kadar soğuk bir şey.'),
    ('Rec_Shop_3', 'Son anda arka kapıdan kaçtım. Defteri bile alamadım.'),
    ('Rec_Customer_1', 'Gaz tüpü, konserve, ne bulursam! Hepsini alacağım.'),
    ('Rec_Customer_2', 'Bir kez daha gelemem. Bir daha gelemem, anlıyor musun?'),
    ('Rec_Doctor_1', 'Yatakları boşalttık. Son hastayı da arabaya bindirdik.'),
    ('Rec_Doctor_2', 'Yedek jeneratör çalışır kalsın istedim. Sigortasına bakamadık.'),
    ('Rec_Doctor_3', 'Kalan varsa çıkışa doğru yürüsün. Vakit yok.'),
    ('Rec_Nurse_1', 'Son hastayı taşıyoruz... nefes alamıyorum.'),
    ('Rec_Nurse_2', 'Yarın sabah geri döneriz. Evet. Yarın sabah geri döneriz.'),
    ('Rec_Mechanic_1', 'Bunu bitiremedim.'),
    ('Rec_Mechanic_2', 'Kaçmak zorundayım. Yarım kaldı. Birisi bitirsin.'),
]
for _id, _text in REC:
    LINES[_id] = ('Recording', round(max(2.4, 0.07 * len(_text) + 1.0), 1), 0.7, _text, 'Townsperson')
# ---- Phase 8 (approved 2026-12-03, Docs/Sinematik/Cekim-Plani.md): cinematic lines. Dialogue = spoken aloud in a film (speaker tints the subtitle)
CINE = [
    ('Op_Shop_1', 'Dialogue', 'Townsperson', 'Hayırlı sabahlar Araz! Ekmekler taze, annene de götür.'),
    ('Op_Doctor_1', 'Dialogue', 'Townsperson', 'Jeneratörün bakımı yine mi seneye kaldı? ... Peki. Peki.'),
    ('Op_Mechanic_1', 'Dialogue', 'Townsperson', 'Araz! Şu traktörü bir bitireyim, seni tarlaya götürürüm.'),
    ('Op_Araz_1', 'Dialogue', 'Araz', 'Sen önce bitir de Usta!'),
    ('Op_Radio_1', 'Radio', 'None', 'Acil durum duyurusu. Bölgede sıcaklıklar beklenmedik bir hızla düşüyor.'),
    ('Op_Radio_2', 'Radio', 'None', 'Meydandaki araçlarla tahliye başladı. Yalnızca gerekli eşyalarınızı alın.'),
    ('Op_Father_1', 'Dialogue', 'Father', 'Herkes meydana gidiyor. Biz de hazırlanalım mı?'),
    ('Op_Mother_1', 'Dialogue', 'Mother', 'Bu soğuk normal değil, Araz. Korkuyorum.'),
    ('Op_Araz_2', 'Dialogue', 'Araz', 'Panik yapmayın. Bu geçer. Yarın sabaha her şey düzelir.'),
    ('Op_Father_2', 'Dialogue', 'Father', 'Radyo yolların kapanabileceğini söylüyor.'),
    ('Op_Araz_3', 'Dialogue', 'Araz', 'Gece yolda kalmak daha tehlikeli. Sobanız var, odununuz var.'),
    ('Op_Mother_2', 'Dialogue', 'Mother', 'O zaman sen de burada kal.'),
    ('Op_Araz_4', 'Dialogue', 'Araz', 'Evim iki adım ötede. Sabah ilk iş buradayım, söz.'),
    ('Op_Father_3', 'Dialogue', 'Father', '...Tamam. Bu gece kalıyoruz. Sabah bakarız.'),
    ('Op_Mother_3', 'Dialogue', 'Mother', 'Sıkı giyin oğlum. Üşüme.'),
    ('Op_Araz_Sleep', 'InnerVoice', 'None', 'Yarın her şey düzelir.'),
    ('Final_Start_1', 'InnerVoice', 'None', 'Hadi... hadi.'),
    ('Final_Start_2', 'InnerVoice', 'None', 'Çalıştı. Bitirdim Usta.'),
    ('Final_Last', 'InnerVoice', 'None', 'Çıkışın tarafındayız demiştin baba. Geliyorum.'),
]
for _id, _kind, _who, _text in CINE:
    LINES[_id] = (_kind, round(max(2.2, 0.07 * len(_text) + 1.0), 1), 0.6, _text, _who)
# the epilogue narrator: the text already lives in ST_UI under Epilogue_N (setup_credits.py, sourced in Docs/Kaynaklar.md); rows only point at it
EPILOGUE_KEYS = ['Epilogue_%d' % i for i in range(1, 10)]

# ---- Phase 7.F: written notes (texts approved in the GDD "Yazili notlar"; titles from Docs/Ses/Replik-Taslagi.md) and their labels
NOTES = {
    'Note_Shop_Title': 'Veresiye defteri',
    'Note_Shop_Body': "Son yıllarda yazlar hep daha sıcak, kışlar hep daha tuhaftı. Herkes 'bu da geçer' dedi, kimse bir şey hazırlamadı. Şimdi bir günde bütün raflar boşaldı. Veresiye defteri yarım kaldı.",
    'Note_Hospital_Title': 'Rapor',
    'Note_Hospital_Body': "Raporlar yıllardır aşırı hava olaylarının artacağını söylüyordu. Hazırlık bütçesi her yıl 'seneye' kaldı, yedek jeneratörün bakımı da. Yarın değil, bugün yapılmalıydı. Yataklar boş, ilaçlar kutuda.",
    'Note_Workshop_Title': "Usta'nın defteri",
    'Note_Workshop_Body': 'Geçen yıl hiç kar yağmadı, bu yıl bir günde bir metre. Kimse mevsimi artık tahmin edemiyor. Traktörün yarısı yerde duruyor. Birisi bitirsin.',
    'Interact_Read': 'Oku',
    'Note_Close': 'Bırakmak için E ya da Esc',
}
st = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
for k, row in LINES.items():
    unreal.BuzTextTools.set_string_table_entry(st, 'Voice_' + k, row[3])
for k, v in NOTES.items():
    unreal.BuzTextTools.set_string_table_entry(st, k, v)
unreal.BuzTextTools.set_string_table_entry(st, 'Subtitle_Radio', '{0}')
unreal.BuzTextTools.set_string_table_entry(st, 'Item_Radio', 'El radyosu')
lib.save_loaded_asset(st)

# ---- DT_VoiceLines
DT = '/Game/Buzuliyet/Narration/DT_VoiceLines'
if not lib.does_asset_exist(DT):
    f = unreal.DataTableFactory()
    f.set_editor_property('struct', unreal.BuzVoiceLineRow.static_struct())
    tools.create_asset('DT_VoiceLines', '/Game/Buzuliyet/Narration', unreal.DataTable, f)
dt = unreal.load_asset(DT)
def sound_of(line):
    # the voice clips are linked by import_voice.py; rebuilding the table must keep them
    path = '/Game/Buzuliyet/Audio/Voice/SW_VO_%s' % line
    return '%s.SW_VO_%s' % (path, line) if lib.does_asset_exist(path) else ''


csv = 'Name,TextKey,Kind,Speaker,Seconds,GapAfter,Sound\n' + '\n'.join(
    '%s,Voice_%s,%s,%s,%s,%s,%s' % (k, k, r[0], r[4] if len(r) > 4 else 'None', r[1], r[2], sound_of(k)) for k, r in LINES.items())
for k in EPILOGUE_KEYS:
    _len = len(str(unreal.StringTableLibrary.get_table_entry_source_string('/Game/Buzuliyet/UI/ST_UI.ST_UI', k)))
    csv += '\n%s,%s,Dialogue,Narrator,%s,0.9,%s' % (k, k, round(max(3.0, 0.07 * _len + 1.2), 1), sound_of(k))
ok = unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, csv)
print('csv ok', ok, [str(n) for n in dt.get_row_names()])
lib.save_asset(DT)

# ---- DA_Item_Radio
IT = '/Game/Buzuliyet/Survival/Items/DA_Item_Radio'
if not lib.does_asset_exist(IT):
    tools.create_asset('DA_Item_Radio', '/Game/Buzuliyet/Survival/Items', unreal.BuzItemDefinition, unreal.DataAssetFactory())
item = unreal.load_asset(IT)
item.set_editor_property('name_key', 'Item_Radio')
item.set_editor_property('item_type', unreal.BuzItemType.GENERIC)
item.set_editor_property('max_stack', 1)
mesh = '/Game/Buzuliyet/Environment/Interiors/SM_I_HandRadio'
if lib.does_asset_exist(mesh):
    item.set_editor_property('world_mesh', unreal.load_asset(mesh))
lib.save_asset(IT)
print('narration content ready')
