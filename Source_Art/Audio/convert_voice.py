"""Turns the generated voice takes into one clean WAV per line: Voice/<LineId>.wav (48 kHz mono 16 bit, about -18 LUFS, 0.1 s of silence at
both ends). Voice/jobs.json lists the takes; one take may hold several lines of one speaker (cheaper than one request per line), which are cut apart
with the word timestamps of a local speech-to-text pass. Usage: python convert_voice.py [take ...] (no arguments: every take)."""
import ast
import difflib
import io
import json
import os
import re
import subprocess
import sys
import urllib.request
import wave

import numpy as np
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.join(HERE, 'Voice')
RAW = os.path.join(VOICE, 'raw')
NARRATION = os.path.join(HERE, '..', 'Narration')
GUIDE = os.path.join(HERE, '..', '..', 'Docs', 'Ses', 'Seslendirme-Rehberi.md')
RATE = 48000
PAD = int(0.1 * RATE)


def line_texts():
    src = io.open(os.path.join(NARRATION, 'setup_narration.py'), encoding='utf-8').read()
    ns = {}
    exec(src[src.index('LINES = {'):src.index('# ---- Phase 7.F: written notes')], ns)
    texts = {k: v[3] for k, v in ns['LINES'].items()}
    cred = io.open(os.path.join(NARRATION, 'setup_credits.py'), encoding='utf-8').read()
    table = ast.literal_eval(cred[cred.index('TEXTS = {') + 8:cred.index('st = unreal.load_asset')].strip())
    texts.update({k: v for k, v in table.items() if k.startswith('Epilogue_')})
    return texts


def limits():
    """Longest length a line may have inside its cinematic, taken from the voice guide."""
    text = io.open(GUIDE, encoding='utf-8').read()
    return {m[0]: float(m[1]) for m in re.findall(r'^#### `(\w+)`.*en fazla ([\d.]+)', text, re.M)}


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def normalize(s):
    s = s.replace('İ', 'i').replace('I', 'ı').lower()
    return re.sub(r'[^a-zçğıöşü0-9]', '', s.replace('â', 'a'))


def energy(x, frame=480):
    n = len(x) // frame
    return np.sqrt(np.mean(x[:n * frame].reshape(n, frame) ** 2, axis=1) + 1e-12), frame


def boundaries(model, x, texts):
    """Sample index of every cut between neighbouring lines: the quietest stretch between the last word of one and the first word of the next."""
    small = x[::3].astype(np.float32)
    segments, _ = model.transcribe(small, language='tr', beam_size=5, word_timestamps=True)
    words = [w for s in segments for w in s.words]
    heard, owner = '', []
    for i, w in enumerate(words):
        t = normalize(w.word)
        heard += t
        owner += [i] * len(t)
    wanted = ''.join(normalize(t) for t in texts)
    blocks = difflib.SequenceMatcher(None, wanted, heard, autojunk=False).get_matching_blocks()
    mapping = {b.a + k: b.b + k for b in blocks for k in range(b.size)}
    rms, frame = energy(x)
    cuts, pos = [], 0
    for text in texts[:-1]:
        pos += len(normalize(text))
        before = max((a for a in mapping if a < pos), default=None)
        after = min((a for a in mapping if a >= pos), default=None)
        if before is None or after is None:
            raise SystemExit('cannot align the take around: ' + text)
        t0 = words[owner[mapping[before]]].end
        t1 = words[owner[mapping[after]]].start
        lo, hi = int((min(t0, t1) - 0.25) * RATE / frame), int((max(t0, t1) + 0.25) * RATE / frame)
        lo, hi = max(lo, 0), min(max(hi, lo + 1), len(rms))
        quiet = rms[lo:hi] < max(rms[lo:hi].min() * 2.5, rms.max() * 0.01)
        best, start = (0, lo + int(np.argmin(rms[lo:hi]))), None
        for i, q in enumerate(list(quiet) + [False]):
            if q and start is None:
                start = i
            elif not q and start is not None:
                if i - start > best[0]:
                    best = (i - start, lo + (start + i) // 2)
                start = None
        cuts.append(best[1] * frame)
    return cuts


def drop_filler(model, x):
    """The engine may voice the "..." between lines as a hum ("hmm"); no line starts with one, so it is cut off."""
    segments, _ = model.transcribe(x[::3].astype(np.float32), language='tr', beam_size=5, word_timestamps=True)
    words = [w for s in segments for w in s.words]
    n = 0
    while n < len(words) - 1 and re.fullmatch(r'h[ıiuü]*m+', normalize(words[n].word)):
        n += 1
    if not n:
        return x
    # the hum and the line are separated by a clear pause: cut in the middle of the quiet stretch before the first word
    rms, frame = energy(x[:int((words[n].end) * RATE)])
    quiet = np.nonzero(rms[int(0.2 * RATE / frame):] < rms.max() * 0.01)[0] + int(0.2 * RATE / frame)
    return x[quiet[len(quiet) // 2] * frame:] if len(quiet) else x[int(words[n].start * RATE):]


def trim(x):
    rms, frame = energy(x)
    loud = np.nonzero(rms > rms.max() * 0.015)[0]
    a, b = loud[0] * frame, (loud[-1] + 1) * frame
    body = x[max(a - frame, 0):b + frame * 4].copy()
    fade = min(240, len(body) // 2)
    body[:fade] *= np.linspace(0, 1, fade)
    body[-fade:] *= np.linspace(1, 0, fade)
    silence = np.zeros(PAD, dtype=np.float32)
    return np.concatenate([silence, body, silence])


def level(x):
    """Gain to -18 LUFS; measured on the clip repeated a few times so that very short lines still get a reading."""
    reps = np.tile(x, max(1, int(np.ceil(4 * RATE / len(x)))))
    log = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
                         input=reps.tobytes(), capture_output=True, check=True).stderr.decode('utf-8', 'replace')
    measured = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1])
    gain = 10 ** ((-18.0 - measured) / 20)
    return x * min(gain, 0.89 / max(np.abs(x).max(), 1e-6))


def stretch(x, tempo):
    """Speeds a line up (pitch kept) when it has to fit a cinematic window."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-', '-af', 'atempo=%s' % tempo, '-f', 'f32le', '-'],
                         input=x.tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def write(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


def main():
    takes = json.load(io.open(os.path.join(VOICE, 'jobs.json'), encoding='utf-8'))
    texts, longest = line_texts(), limits()
    os.makedirs(RAW, exist_ok=True)
    model = WhisperModel('small', device='cpu', compute_type='int8')
    out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    for name in sys.argv[1:] or takes:
        take = takes[name]
        raw = os.path.join(RAW, name + '.mp3')
        if not os.path.isfile(raw):
            urllib.request.urlretrieve(take['url'], raw)
        x = decode(raw)
        ids = take['lines']
        cuts = [0] + (boundaries(model, x, [texts[i] for i in ids]) if len(ids) > 1 else []) + [len(x)]
        for line, a, b in zip(ids, cuts, cuts[1:]):
            clip = level(trim(drop_filler(model, trim(x[a:b]))))
            if line in take.get('tempo', {}):
                clip = stretch(clip, take['tempo'][line])
            write(os.path.join(VOICE, line + '.wav'), clip)
            seconds = len(clip) / RATE
            over = '  TOO LONG (max %.1f)' % longest[line] if line in longest and seconds > longest[line] + 0.2 else ''
            out.write('%-22s %5.1fs%s\n' % (line, seconds, over))
        out.flush()


if __name__ == '__main__':
    main()
