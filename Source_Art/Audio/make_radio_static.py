"""Generates the placeholder radio crackle (Phase 4) as a seamless 8 s mono loop: band-limited noise, slow level drift, random pops.
No external service; the real radio audio replaces it in Phase 7. Output: RadioStatic.wav next to this script."""
import wave, struct, random, math, os

RATE, SECONDS = 22050, 8
N = RATE * SECONDS
R = random.Random(404)
hp_prev_in = hp_prev_out = lp = 0.0
out = []
drift = 0.0
for i in range(N):
    x = R.uniform(-1, 1)
    # high-pass about 300 Hz, low-pass about 3.2 kHz: thin telephone-like hiss
    hp_out = 0.88 * (hp_prev_out + x - hp_prev_in)
    hp_prev_in, hp_prev_out = x, hp_out
    lp += 0.55 * (hp_out - lp)
    drift += 0.0004 * (R.uniform(-1, 1) - drift * 4)
    level = 0.22 + 0.10 * math.sin(i / RATE * 2.3) + 0.08 * drift * 20
    y = lp * level
    if R.random() < 0.00045:                       # crackle pop
        y += R.uniform(-0.6, 0.6)
    out.append(y)
# crossfade the tail into the head so the loop point is silent of clicks
F = int(0.25 * RATE)
for k in range(F):
    t = k / F
    out[k] = out[k] * t + out[N - F + k] * (1 - t)
out = out[:N - F]
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'RadioStatic.wav')
with wave.open(path, 'wb') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v)) * 32000)) for v in out))
print(path, len(out) / RATE, 's')
