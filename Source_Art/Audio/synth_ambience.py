"""Phase 7.B: the town's own sounds, synthesised from scratch (runs headless in Blender, which ships numpy). Prototype quality by decision (2026-12-02);
the same cue names take better recordings later. Writes WAV files (44.1 kHz, 16 bit, mono) into Ambience/ next to this script.
Run: blender.exe -b --factory-startup --python synth_ambience.py
Loops are built in the frequency domain, so they are periodic by construction and need no crossfade."""
import numpy as np, wave, os

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Ambience')
os.makedirs(OUT, exist_ok=True)


def write(name, x, peak=0.5):
    x = np.asarray(x, dtype=np.float64)
    m = np.max(np.abs(x)) or 1.0
    y = np.clip(x / m * peak, -1, 1)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((y * 32000).astype('<i2').tobytes())
    print(name, round(len(y) / RATE, 2), 's')


def band_noise(n, lo, hi, seed, slope=0.0):
    """Periodic noise whose spectrum is flat between lo and hi (Hz) with soft edges and an optional tilt (power-law slope)."""
    rng = np.random.default_rng(seed)
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    amp = np.zeros_like(f)
    amp[:] = 1.0 / (1.0 + (np.maximum(lo, 1) / np.maximum(f, 1e-3)) ** 4) * 1.0 / (1.0 + (f / max(hi, 1)) ** 4)
    amp *= (np.maximum(f, 1.0) / 1000.0) ** slope
    spec = amp * np.exp(1j * rng.uniform(0, 2 * np.pi, len(f)))
    spec[0] = 0
    x = np.fft.irfft(spec, n)
    return x / (np.max(np.abs(x)) or 1.0)


def gust(n, cycles, phases, depth):
    """Slow periodic level modulation made of integer numbers of cycles per loop (so the loop stays seamless)."""
    t = np.arange(n) / n
    g = np.zeros(n)
    for c, p in zip(cycles, phases):
        g += np.sin(2 * np.pi * c * t + p)
    g = g / len(cycles)
    return 1.0 - depth + depth * (0.5 + 0.5 * g)


def decay(n, ms):
    t = np.arange(n) / RATE
    return np.exp(-t / (ms / 1000.0))


def bandpass(x, lo, hi):
    n = len(x)
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    m = 1.0 / (1.0 + (lo / np.maximum(f, 1e-3)) ** 4) * 1.0 / (1.0 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * m, n)


# ------------------------------------------------------------------ wind
def wind(name, seconds, lo_cut, mid_hi, gust_cycles, depth, whistle, peak, seed):
    n = RATE * seconds
    low = band_noise(n, 40, 260, seed) * gust(n, gust_cycles[0], (0.3, 1.7, 3.1), depth)
    mid = band_noise(n, 180, mid_hi, seed + 1) * gust(n, gust_cycles[1], (2.2, 0.4, 5.0), depth)
    hi = band_noise(n, 900, 4200, seed + 2, slope=-1.0) * gust(n, gust_cycles[2], (4.1, 1.1, 2.6), min(depth + 0.15, 0.95))
    x = 1.0 * low + 0.8 * mid + (0.25 if whistle else 0.05) * hi
    if whistle:
        w = band_noise(n, 620, 940, seed + 3) * gust(n, (3, 5, 2), (0.9, 2.7, 4.4), 0.9)
        x += whistle * w
    write(name, x, peak)


wind('Wind_Calm', 24, 60, 900, ((2, 3, 5), (3, 4, 7), (2, 6, 9)), 0.55, 0.12, 0.42, 11)
wind('Wind_Storm', 24, 50, 2600, ((4, 7, 11), (5, 9, 13), (6, 11, 17)), 0.7, 0.28, 0.8, 21)

# ------------------------------------------------------------------ snowfall and room tone
n = RATE * 16
snow = band_noise(n, 2200, 7500, 31, slope=0.3) * gust(n, (3, 5), (0.2, 1.4), 0.25)
rng = np.random.default_rng(32)
ticks = np.zeros(n)
for k in rng.integers(0, n, 260):
    ticks[k] = rng.uniform(0.3, 1.0)
ticks = bandpass(ticks, 3500, 9000)
write('Snowfall', snow + 0.6 * ticks, 0.18)

n = RATE * 16
t = np.arange(n) / RATE
hum = np.zeros(n)
for h, a in ((55, 1.0), (110, 0.35), (165, 0.18), (220, 0.08)):
    hum += a * np.sin(2 * np.pi * h * t + h)
air = band_noise(n, 30, 420, 41) * gust(n, (2, 3), (0.5, 2.0), 0.2)
write('RoomTone_Indoor', 0.5 * hum + 1.2 * air, 0.16)


# ------------------------------------------------------------------ ice creaks (stick-slip train through a gliding resonance)
def creak(seed, seconds, f0, f1, rate0, rate1):
    rng = np.random.default_rng(seed)
    n = int(RATE * seconds)
    x = np.zeros(n)
    t_pos = 0.0
    while t_pos < seconds:
        frac = t_pos / seconds
        rate = rate0 + (rate1 - rate0) * frac + rng.uniform(-6, 6)
        f = f0 + (f1 - f0) * frac + rng.uniform(-20, 20)
        i = int(t_pos * RATE)
        ring = int(0.03 * RATE)
        if i + ring < n:
            tt = np.arange(ring) / RATE
            x[i:i + ring] += rng.uniform(0.3, 1.0) * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.009)
        t_pos += 1.0 / max(rate, 8.0)
    env = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    rumble = bandpass(np.random.default_rng(seed + 1).standard_normal(n), 40, 180) * 0.4
    return (x + rumble) * env


for k, (sec, f0, f1, r0, r1) in enumerate(((2.6, 420, 230, 34, 18), (3.2, 300, 520, 22, 40), (1.8, 640, 360, 50, 26), (3.8, 220, 160, 14, 30)), 1):
    write('IceCreak_%02d' % k, creak(50 + k, sec, f0, f1, r0, r1), 0.55)


# ------------------------------------------------------------------ footsteps
def burst(n, lo, hi, ms, seed, start=0.0):
    rng = np.random.default_rng(seed)
    x = np.zeros(n)
    i0 = int(start * RATE)
    m = n - i0
    if m <= 0:
        return x
    noise = bandpass(rng.standard_normal(m), lo, hi)
    x[i0:] = noise * decay(m, ms)
    return x


def thump(n, f, ms, start=0.0):
    t = np.arange(n) / RATE
    i0 = int(start * RATE)
    x = np.zeros(n)
    x[i0:] = (np.sin(2 * np.pi * f * (t[:n - i0])) * decay(n - i0, ms))
    return x


for k in range(1, 6):
    n = int(RATE * 0.45)
    rng = np.random.default_rng(100 + k)
    x = thump(n, 85 + 10 * k, 70)
    for g in range(rng.integers(3, 7)):                              # the crunch: several short grains of snow
        x += rng.uniform(0.25, 0.7) * burst(n, 900 + 200 * g, 3800, rng.uniform(25, 70), 200 + k * 10 + g, rng.uniform(0.0, 0.12))
    write('Step_Snow_%02d' % k, x, 0.5)
for k in range(1, 5):
    n = int(RATE * 0.35)
    rng = np.random.default_rng(300 + k)
    x = thump(n, 110 + 14 * k, 60) + 0.5 * burst(n, 500, 2400, 14, 310 + k) + 0.15 * burst(n, 200, 900, 90, 320 + k, 0.03)
    write('Step_Wood_%02d' % k, x, 0.5)
for k in range(1, 5):
    n = int(RATE * 0.3)
    x = 0.6 * thump(n, 140 + 12 * k, 35) + burst(n, 1500, 5200, 20, 400 + k)
    write('Step_Concrete_%02d' % k, x, 0.5)
for k in range(1, 4):
    n = int(RATE * 0.7)
    x = thump(n, 95, 50)
    for fr, a, ms in ((740 + 30 * k, 0.5, 160), (1210 + 40 * k, 0.35, 110), (1830 + 60 * k, 0.2, 80)):   # the ringing rung
        x += a * thump(n, fr, ms)
    x += 0.4 * burst(n, 1200, 6000, 10, 500 + k)
    write('Step_Ladder_%02d' % k, x, 0.5)


# ------------------------------------------------------------------ breath and shiver (loops)
def breath(name, seconds, cycles, lo, hi, depth, peak, seed):
    n = int(RATE * seconds)
    base = band_noise(n, lo, hi, seed)
    t = np.arange(n) / n
    env = np.zeros(n)
    for c in range(cycles):
        centre = (c + 0.5) / cycles
        w = 0.32 / cycles
        env += np.exp(-((t - centre) / w) ** 2)
        env += 0.55 * np.exp(-((t - (centre - 0.5 / cycles)) / (w * 0.7)) ** 2)      # the short in-breath before each out-breath
    env = env / (np.max(env) or 1.0)
    write(name, base * (1.0 - depth + depth * env), peak)


breath('Breath_Calm', 6, 1, 280, 2200, 0.88, 0.5, 61)
breath('Breath_Heavy', 4, 2, 250, 2800, 0.8, 0.7, 62)
n = RATE * 4
chat = band_noise(n, 1100, 4800, 63)
tt = np.arange(n) / n
chatter = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 44 * tt))) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * tt + 1.0)) ** 2
write('Shiver', chat * chatter + 0.35 * band_noise(n, 300, 1800, 64) * (0.5 + 0.5 * np.sin(2 * np.pi * 2 * tt)), 0.5)
print('ambience synthesised into', OUT)
