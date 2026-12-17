"""Checks generated voice clips before they go into the game: duration, median pitch (catches a wrong-gender preset) and a local speech-to-text
pass (catches misread words and audio tags spoken aloud). Usage: python check_voice.py <file-or-id> [...] ; without arguments checks every WAV."""
import glob
import io
import os
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.join(HERE, 'Voice')
RATE = 16000


def samples(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def median_pitch(x):
    size, hop = 640, 320
    lo, hi = RATE // 400, RATE // 65
    loud = np.sqrt(np.mean(x ** 2)) * 0.6
    found = []
    for i in range(0, len(x) - size, hop):
        frame = x[i:i + size] - x[i:i + size].mean()
        if np.sqrt(np.mean(frame ** 2)) < loud:
            continue
        corr = np.correlate(frame, frame, 'full')[size - 1:]
        lag = lo + int(np.argmax(corr[lo:hi]))
        if corr[lag] > 0.4 * corr[0]:
            found.append(RATE / lag)
    return float(np.median(found)) if found else 0.0


def resolve(name):
    for p in (name, os.path.join(VOICE, name + '.wav'), os.path.join(VOICE, 'raw', name + '.mp3')):
        if os.path.isfile(p):
            return p
    raise SystemExit('no clip for ' + name)


def main():
    paths = [resolve(a) for a in sys.argv[1:]] or sorted(glob.glob(os.path.join(VOICE, '*.wav')))
    model = WhisperModel('small', device='cpu', compute_type='int8')
    out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    for p in paths:
        x = samples(p)
        segments, _ = model.transcribe(x, language='tr', beam_size=5)
        heard = ' '.join(s.text.strip() for s in segments)
        out.write('%-22s %5.1fs %4.0fHz  %s\n' % (os.path.splitext(os.path.basename(p))[0], len(x) / RATE, median_pitch(x), heard))
        out.flush()


if __name__ == '__main__':
    main()
