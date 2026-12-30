import os, numpy as np, wave, random

random.seed(2024)
SR = 44100

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.abspath(os.path.join(HERE, '..', 'Assets', 'Resources', 'Audio'))
os.makedirs(AUD, exist_ok=True)


def save_wav(name, samples):
    samples = np.clip(np.asarray(samples, dtype=np.float32), -1.0, 1.0)
    data = (samples * 32767.0).astype(np.int16)
    path = os.path.join(AUD, name)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print('saved', name, '%.2fs' % (len(samples) / SR))


def env(t, rate):
    return np.exp(-t * rate)


def axe_hit(seed):
    rng = np.random.default_rng(seed)
    dur = 0.28
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    thump = np.sin(2 * np.pi * 120 * t) * env(t, 22)
    body = np.sin(2 * np.pi * 210 * t) * env(t, 16) * 0.4
    noise = rng.uniform(-1, 1, len(t)) * env(t, 45)
    s = thump + body + noise * 0.6
    return s / max(1.0, np.max(np.abs(s))) * 0.8


def wood_crack(seed):
    rng = np.random.default_rng(seed)
    dur = 0.55
    n = int(SR * dur)
    s = np.zeros(n)
    for _ in range(9):
        start = rng.uniform(0, dur - 0.06)
        blen = int(SR * rng.uniform(0.03, 0.06))
        idx = int(start * SR)
        if idx + blen > n:
            blen = n - idx
        if blen <= 0:
            continue
        t = np.linspace(0, 1, blen)
        burst = rng.uniform(-1, 1, blen) * np.exp(-t * 6)
        s[idx:idx + blen] += burst * rng.uniform(0.4, 1.0)
    return s / max(1.0, np.max(np.abs(s))) * 0.9


def coin(seed):
    rng = np.random.default_rng(seed)
    dur = 0.4
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    s = (np.sin(2 * np.pi * 900 * t) + 0.5 * np.sin(2 * np.pi * 1350 * t)) * env(t, 18)
    return s / max(1.0, np.max(np.abs(s))) * 0.7


def levelup():
    notes = [523.25, 659.25, 783.99, 1046.5]
    parts = []
    for f in notes:
        t = np.linspace(0, 0.12, int(SR * 0.12), endpoint=False)
        parts.append(np.sin(2 * np.pi * f * t) * env(t, 8))
    s = np.concatenate(parts)
    return s / max(1.0, np.max(np.abs(s))) * 0.6


def wood_fall(seed):
    rng = np.random.default_rng(seed)
    dur = 0.45
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    s = np.sin(2 * np.pi * 90 * t) * env(t, 15) + rng.uniform(-1, 1, len(t)) * env(t, 25) * 0.5
    t2 = np.linspace(0, 0.15, int(SR * 0.15), endpoint=False)
    knock = np.sin(2 * np.pi * 180 * t2) * env(t2, 40)
    i0 = int(SR * 0.1)
    s[i0:i0 + len(knock)] += knock * 0.6
    return s / max(1.0, np.max(np.abs(s))) * 0.7


def bird_chirp(rng):
    dur = rng.uniform(0.06, 0.12)
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f0 = rng.uniform(1800, 3200)
    f1 = f0 * rng.uniform(0.7, 1.3)
    f = np.linspace(f0, f1, len(t))
    phase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * env(t, 25)


def ambient():
    rng = np.random.default_rng(7)
    dur = 8.0
    n = int(SR * dur)
    white = rng.uniform(-1, 1, n)
    kernel = np.ones(60) / 60.0
    lp = np.convolve(white, kernel, mode='same')
    t = np.linspace(0, dur, n, endpoint=False)
    wind = lp * (0.28 + 0.18 * np.sin(2 * np.pi * 0.15 * t))
    s = wind
    for _ in range(6):
        c = bird_chirp(rng)
        start = rng.uniform(0.5, dur - 1.0)
        idx = int(start * SR)
        if idx + len(c) < n:
            s[idx:idx + len(c)] += c * 0.12
    return s / max(1.0, np.max(np.abs(s))) * 0.7


for i in range(1, 4):
    save_wav('hit%d.wav' % i, axe_hit(100 + i))
save_wav('crack.wav', wood_crack(50))
save_wav('wood_fall.wav', wood_fall(60))
save_wav('coin.wav', coin(70))
save_wav('levelup.wav', levelup())
save_wav('ambient.wav', ambient())
print('DONE audio')
