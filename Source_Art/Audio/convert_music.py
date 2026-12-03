"""Phase 7.G (headless Blender, `blender.exe -b --factory-startup --python convert_music.py -- <raw_dir> <dst_dir>`): the three CC0 Freesound music
pieces (ids in Downloaded/SOURCES.md) as 44.1 kHz stereo WAVs with the game's names, peak-normalised, with a short fade at both ends."""
import sys, os, glob
import numpy as np
import aud

raw, dst = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(dst, exist_ok=True)
RATE = 44100

TRACKS = {
    'Music_Opening': '496204',     # Daylight (Andrewkn): warm, sad pad
    'Music_EmptyHouse': '686660',  # The slow music of our breakup (xkeril): sparse piano in a lot of reverb
    'Music_Final': '819108',       # TheEternalLighthouse (jcmbo369): slow piano with rising chords
}

for name, sound_id in TRACKS.items():
    path = glob.glob(os.path.join(raw, sound_id + '__*'))[0]
    snd = aud.Sound(path).resample(RATE, False).rechannel(2)
    data = np.asarray(snd.data(), dtype=np.float32).reshape(-1, 2)
    peak = float(np.max(np.abs(data))) or 1.0
    data = data / peak * 0.85
    for seconds, at_start in ((0.6, True), (2.5, False)):
        n = min(int(seconds * RATE), len(data) // 4)
        ramp = np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]
        if at_start:
            data[:n] *= ramp
        else:
            data[-n:] *= ramp[::-1]
    out = aud.Sound.buffer(np.ascontiguousarray(data, dtype=np.float32), RATE)
    out.write(os.path.join(dst, name + '.wav'), RATE, 2, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM)
    print('wrote', name, round(len(data) / RATE, 1), 's')
