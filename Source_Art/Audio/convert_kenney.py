"""Phase 7 (headless Blender, `blender.exe -b --factory-startup --python convert_kenney.py -- <src_root> <dst_dir>`): converts the chosen CC0 Kenney OGG
files to 44.1 kHz WAV (Unreal's importer takes WAV) with the game's own names. Sources and license: Source_Art/Audio/Downloaded/SOURCES.md."""
import sys, os
import aud

src_root, dst = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(dst, exist_ok=True)

# game name -> (pack, file)
MAP = {}
for i in range(5):
    MAP['Step_Snow_%02d' % (i + 1)] = ('impact-sounds', 'footstep_snow_%03d' % i)
for i in range(4):
    MAP['Step_Wood_%02d' % (i + 1)] = ('impact-sounds', 'footstep_wood_%03d' % i)
    MAP['Step_Concrete_%02d' % (i + 1)] = ('impact-sounds', 'footstep_concrete_%03d' % i)
for i in range(3):
    MAP['Step_Ladder_%02d' % (i + 1)] = ('impact-sounds', 'impactMetal_light_%03d' % i)
for i in range(2):
    MAP['Door_Open_%02d' % (i + 1)] = ('rpg-audio', 'doorOpen_%d' % (i + 1))
for i in range(4):
    MAP['Door_Close_%02d' % (i + 1)] = ('rpg-audio', 'doorClose_%d' % (i + 1))
for i in range(3):
    MAP['Creak_Wood_%02d' % (i + 1)] = ('rpg-audio', 'creak%d' % (i + 1))
    MAP['Metal_Clunk_%02d' % (i + 1)] = ('impact-sounds', 'impactMetal_medium_%03d' % i)
    MAP['Metal_Heavy_%02d' % (i + 1)] = ('impact-sounds', 'impactMetal_heavy_%03d' % i)
    MAP['Plank_Knock_%02d' % (i + 1)] = ('impact-sounds', 'impactPlank_medium_%03d' % i)
    MAP['Ice_Smash_%02d' % (i + 1)] = ('impact-sounds', 'impactGlass_heavy_%03d' % i)
    MAP['Pickup_%02d' % (i + 1)] = ('rpg-audio', 'handleSmallLeather' + ('' if i == 0 else '2')) if i < 2 else ('rpg-audio', 'cloth3')
    MAP['Drop_%02d' % (i + 1)] = ('impact-sounds', 'impactSoft_medium_%03d' % i)
    MAP['Part_Fit_%02d' % (i + 1)] = ('impact-sounds', 'impactMetal_light_%03d' % (i + 3 if i < 2 else 0))
for i in range(3):
    MAP['Ui_Select_%02d' % (i + 1)] = ('interface-sounds', 'select_%03d' % (i + 1))
    MAP['Ui_Click_%02d' % (i + 1)] = ('interface-sounds', 'click_%03d' % (i + 1))
MAP['Note_Open'] = ('rpg-audio', 'bookOpen')
MAP['Note_Close'] = ('rpg-audio', 'bookClose')
MAP['Radio_On'] = ('rpg-audio', 'metalClick')
MAP['Radio_Off'] = ('rpg-audio', 'metalLatch')
MAP['Ui_Confirm'] =('interface-sounds', 'confirmation_001')
MAP['Ui_Back'] = ('interface-sounds', 'back_001')
MAP['Ui_Error'] = ('interface-sounds', 'error_001')

done, missing = 0, []
for name, (pack, base) in MAP.items():
    path = os.path.join(src_root, pack, 'Audio', base + '.ogg')
    if not os.path.isfile(path):
        missing.append(path)
        continue
    snd = aud.Sound(path).resample(44100, False).rechannel(1)
    snd.write(os.path.join(dst, name + '.wav'), 44100, 1, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM)
    done += 1
print('converted', done, 'missing', missing)
