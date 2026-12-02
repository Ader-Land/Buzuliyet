"""Phase 7 (headless Blender, `blender.exe -b --factory-startup --python convert_freesound.py -- <raw_dir> <dst_dir>`): turns the CC0 Freesound downloads
(Downloaded/Freesound/Raw, ids in SOURCES.md) into 44.1 kHz mono WAVs with the game's names. Loops are trimmed and made seamless with an equal-power
cross-fade of the tail into the head; ice creak one-shots are the loudest windows of the long ice recording."""
import sys, os, glob
import numpy as np
import aud

raw, dst = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(dst, exist_ok=True)
RATE = 44100


def load(sound_id):
    path = glob.glob(os.path.join(raw, sound_id + '__*'))[0]
    snd = aud.Sound(path).resample(RATE, False).rechannel(1)
    data = np.asarray(snd.data(), dtype=np.float32).reshape(-1)
    return data


def write(name, data):
    peak = float(np.max(np.abs(data))) or 1.0
    data = np.clip(data / peak * 0.9, -1.0, 1.0)
    # Sound.buffer builds a sound from numpy samples (shape: frames x channels)
    snd = aud.Sound.buffer(data.reshape(-1, 1).astype(np.float32), RATE)
    snd.write(os.path.join(dst, name + '.wav'), RATE, 1, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM)
    print('wrote', name, round(len(data) / RATE, 1), 's')


def loop(data, seconds, fade=1.5):
    """Trims to `seconds` (centered) and cross-fades the last `fade` seconds into the first so the wrap-around is seamless."""
    n = int(seconds * RATE)
    if len(data) > n:
        s = (len(data) - n) // 2
        data = data[s:s + n]
    f = min(int(fade * RATE), len(data) // 3)
    t = np.linspace(0.0, np.pi / 2, f, dtype=np.float32)
    head, tail = data[:f].copy(), data[-f:].copy()
    mixed = head * np.sin(t) + tail * np.cos(t)
    return np.concatenate([mixed, data[f:-f]])


def windows(data, count, seconds):
    """The `count` loudest non-overlapping windows, each with a short fade in/out."""
    w = int(seconds * RATE)
    energy = np.array([np.sqrt(np.mean(data[i:i + w] ** 2)) for i in range(0, max(len(data) - w, 1), w // 4)])
    taken, out = [], []
    for idx in np.argsort(-energy):
        start = idx * (w // 4)
        if all(abs(start - t) >= w for t in taken):
            taken.append(start)
            seg = data[start:start + w].copy()
            fade = int(0.08 * RATE)
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            seg[:fade] *= ramp
            seg[-fade:] *= ramp[::-1]
            out.append(seg)
        if len(out) == count:
            break
    return out


write('Wind_Calm', loop(load('697217'), 40))
if glob.glob(os.path.join(raw, '875997__*')):  # the original WAVs were deleted after conversion (size); the converted files stay
    write('Wind_Storm', loop(load('875997'), 38))
write('Snowfall', loop(load('551118'), 45))
if glob.glob(os.path.join(raw, '641306__*')):
    write('RoomTone_Indoor', loop(load('641306'), 40))
write('Breath_Heavy', loop(load('452698'), 13))
write('Shiver', loop(load('641217'), 10, 1.0))
write('Fire_Loop', loop(load('797669'), 60))
write('Generator_Run', loop(load('876887'), 50))
write('Tractor_Idle', loop(load('186939'), 5, 0.6))
write('Charger_Hum', loop(load('677736'), 30))
write('Consume_Drink', load('517173')[:int(5.5 * RATE)])
write('Consume_Food', load('235905')[:int(4.5 * RATE)])
write('Fuel_Pour', load('336386')[:int(6.0 * RATE)])
write('Auto_Door', load('369500'))
for i, seg in enumerate(windows(load('735401'), 4, 3.5)):
    write('IceCreak_%02d' % (i + 1), seg)
