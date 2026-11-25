"""Creates/updates DA_UIStyle, the UI strings and the item icons and descriptions (editor). Idempotent.
Item descriptions are flavour lines in Araz's voice (approved 2026-11-25, GDD "Metin taslaklari"); they never explain how to
solve anything (GDD: no teaching by screen text)."""
import unreal

lib = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
UI = '/Game/Buzuliyet/UI/'
ICON = UI + 'Icons/T_Icon_'
L = lambda p: unreal.load_asset(p)

# ---- style asset
P = UI + 'DA_UIStyle'
if not lib.does_asset_exist(P):
    tools.create_asset('DA_UIStyle', '/Game/Buzuliyet/UI', unreal.BuzUIStyle, unreal.DataAssetFactory())
s = L(P)
s.set_editor_property('display_font', L(UI + 'Fonts/F_Oswald'))
s.set_editor_property('body_font', L(UI + 'Fonts/F_Barlow'))
s.set_editor_property('ring_material', L(UI + 'Materials/M_UI_Ring'))
s.set_editor_property('scrim_material', L(UI + 'Materials/M_UI_Scrim'))
s.set_editor_property('frost_material', L(UI + 'Materials/M_PP_Frost'))
for prop, icon in (('heat_icon', 'Heat'), ('hunger_icon', 'Hunger'), ('thirst_icon', 'Thirst'), ('fatigue_icon', 'Fatigue'),
                   ('radio_icon', 'Radio'), ('save_icon', 'Save'), ('trend_up_icon', 'ArrowUp'), ('trend_down_icon', 'ArrowDown')):
    s.set_editor_property(prop, L(ICON + icon))
lib.save_asset(P)

# ---- strings
st = L(UI + 'ST_UI')
STR = {
    'Toast_Saved': 'Kaydedildi',
    'Subtitle_Radio': '{0}',          # radio lines are marked by the radio icon, not a prefix
    'Inv_Selected': 'Seçili',
    'Inv_Capacity': '{0} / {1}',
    'Inv_Percent': '%{0}',
    'Inv_TotalProtection': 'Koruma %{0}',
    'Inv_Footer': 'Tab · Kapat',
    # menus (working title; the town is never named)
    'Menu_Title': 'BUZULİYET',
    'Menu_Tagline': 'BİR GECEDE DONAN DÜNYA',
    'Menu_Continue': 'Devam et',
    'Menu_NewGame': 'Yeni oyun',
    'Menu_Settings': 'Ayarlar',
    'Menu_Quit': 'Çıkış',
    'Menu_Resume': 'Oyuna dön',
    'Menu_LoadLast': 'Son kayda dön',
    'Menu_MainMenu': 'Ana menü',
    'Menu_Paused': 'DURAKLATILDI',
    'Menu_Hint': 'Enter · Seç      Esc · Geri',
    'Set_Title': 'AYARLAR',
    'Set_Hint': 'Yön tuşları · Değiştir      Esc · Kaydet ve dön',
    'Set_Quality': 'Grafik kalitesi',
    'Set_WindowMode': 'Ekran modu',
    'Set_VSync': 'Dikey eşitleme',
    'Set_Volume': 'Ses düzeyi',
    'Set_Sensitivity': 'Fare hassasiyeti',
    'Set_InvertY': 'Dikey bakışı ters çevir',
    'Set_Subtitles': 'Altyazı boyutu',
    'Set_Low': 'Düşük', 'Set_Medium': 'Orta', 'Set_High': 'Yüksek', 'Set_Epic': 'En yüksek',
    'Set_Fullscreen': 'Tam ekran', 'Set_Borderless': 'Çerçevesiz pencere', 'Set_Windowed': 'Pencere',
    'Set_On': 'Açık', 'Set_Off': 'Kapalı',
    'Set_Small': 'Küçük', 'Set_Normal': 'Normal', 'Set_Large': 'Büyük',
}
DESC = {   # item asset -> (icon, description)
    'DA_Item_Coat': ('Coat', 'Kalın, eski bir mont. Rüzgârı keser.'),
    'DA_Item_CoatThick': ('Coat', 'Kaz tüyü dolgulu, ağır bir mont.'),
    'DA_Item_Pants': ('Pants', 'Yün astarlı kalın pantolon.'),
    'DA_Item_Gloves': ('Gloves', 'Yün eldiven. Parmaklarım bunlarsız uyuşuyor.'),
    'DA_Item_HatBoots': ('HatBoots', 'Bere ve kar botu.'),
    'DA_Item_Lighter': ('Lighter', 'Eski bir çakmak. Gazı ne kadar kaldı, bilmiyorum.'),
    'DA_Item_Wood': ('Wood', 'Kuru odun.'),
    'DA_Item_CannedFood': ('CannedFood', 'Donmuş bir konserve.'),
    'DA_Item_CannedFoodHot': ('CannedFoodHot', 'Sıcak konserve. Kokusu bile iyi geliyor.'),
    'DA_Item_CupEmpty': ('Cup', 'Boş bir kap.'),
    'DA_Item_CupSnow': ('CupSnow', 'Bir kap dolusu kar.'),
    'DA_Item_CupWater': ('Cup', 'Buğusu tütüyor.'),
    'DA_Item_GasStove': ('GasStove', 'Küçük, katlanır bir gaz ocağı.'),
    'DA_Item_GasCanister': ('GasCanister', 'Gaz tüpü.'),
    'DA_Item_Radio': ('Radio', 'El radyosu. Hâlâ çekiyor.'),
}
for k, v in STR.items():
    unreal.BuzTextTools.set_string_table_entry(st, k, v)
for asset, (icon, text) in DESC.items():
    key = asset.replace('DA_Item_', 'Item_') + '_Desc'
    unreal.BuzTextTools.set_string_table_entry(st, key, text)
    p = '/Game/Buzuliyet/Survival/Items/' + asset
    if not lib.does_asset_exist(p):
        print('missing item', asset)
        continue
    it = L(p)
    it.set_editor_property('icon', L(ICON + icon))
    it.set_editor_property('description_key', key)
    lib.save_asset(p)
lib.save_loaded_asset(st)
print('ui style ready')
