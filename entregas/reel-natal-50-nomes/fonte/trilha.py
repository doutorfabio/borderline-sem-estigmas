# Trilha provisoria do Reel de Natal (50 nomes). 75 BPM, sol maior.
# Colcheia = 0,4 s = um nome. Feita por codigo, sem amostra de terceiros.
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile
import pyloudnorm as pyln

SR = 48000
DUR = 35.2
TAIL = 0.0
N = int((DUR + TAIL) * SR)
rng = np.random.default_rng(2412)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def hz(name):
    n, o = name[:-1], int(name[-1])
    midi = 12 * (o + 1) + NOTE[n]
    return 440.0 * 2 ** ((midi - 69) / 12)


def place(buf, sig, t, pan=0.0, gain=1.0):
    i = int(round(t * SR))
    if i >= N:
        return
    sig = sig[: N - i]
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    buf[i : i + len(sig), 0] += sig * l * gain
    buf[i : i + len(sig), 1] += sig * r * gain


def bell(f, dur=2.2, tau=0.75, bright=1.0):
    t = np.arange(int(dur * SR)) / SR
    parts = [(1.0, 1.0, 1.0), (2.0, 0.42 * bright, 0.55), (3.0, 0.16 * bright, 0.36), (4.16, 0.09 * bright, 0.22), (5.43, 0.04 * bright, 0.16)]
    y = np.zeros_like(t)
    for mult, a, k in parts:
        if f * mult > 15000:
            continue
        y += a * np.sin(2 * np.pi * f * mult * t + rng.uniform(0, 0.3)) * np.exp(-t / (tau * k))
    att = np.minimum(1.0, t / 0.004)
    click = rng.standard_normal(len(t)) * np.exp(-t / 0.004) * 0.05
    y = (y + click) * att
    y *= np.minimum(1.0, (dur - t) / 0.05)
    return y


def pad(freqs, dur, att=0.7, rel=1.2):
    n = int((dur + rel) * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f in freqs:
        for det in (-0.004, 0.0, 0.0045):
            ff = f * (1 + det)
            ph = rng.uniform(0, 2 * np.pi)
            for h, a in ((1, 1.0), (2, 0.32), (3, 0.16), (4, 0.07)):
                y += a * np.sin(2 * np.pi * ff * h * t + ph * h)
    env = np.minimum(1.0, t / att) * np.where(t > dur, np.exp(-(t - dur) / (rel / 3)), 1.0)
    y *= env / (len(freqs) * 3)
    b, a = signal.butter(2, 1400 / (SR / 2), "low")
    return signal.lfilter(b, a, y)


def bass(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.1 * np.sin(2 * np.pi * 3 * f * t)
    env = np.minimum(1.0, t / 0.03) * (0.55 + 0.45 * np.exp(-t / 0.5)) * np.minimum(1.0, (dur - t) / 0.12)
    return y * env


BP = signal.butter(2, [4200 / (SR / 2), 11500 / (SR / 2)], "band")


def sleigh(strength=1.0, dur=0.42):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for _ in range(5):
        off = rng.uniform(0, 0.035)
        k = int(off * SR)
        tt = t[: n - k]
        tone = np.zeros(len(tt))
        for f in rng.uniform(2600, 7800, size=4):
            tone += np.sin(2 * np.pi * f * tt + rng.uniform(0, 6.28)) * np.exp(-tt / rng.uniform(0.05, 0.13))
        nz = signal.lfilter(*BP, rng.standard_normal(len(tt))) * np.exp(-tt / 0.03) * 1.6
        y[k:] += (tone * 0.22 + nz) * rng.uniform(0.6, 1.0)
    return y * strength / 5


bells = np.zeros((N, 2))
pads = np.zeros((N, 2))
low = np.zeros((N, 2))
perc = np.zeros((N, 2))

Q = 0.8  # seminima
E = 0.4  # colcheia, um nome

# ---------- introducao (0 a 7,2 s): gancho ----------
pad_plan = [
    (0.0, 3.2, ["G3", "D4", "G4", "B4"]),
    (3.2, 1.6, ["C4", "E4", "G4", "D5"]),
    (4.8, 2.4, ["D4", "F#4", "A4", "D5"]),
]
intro_bells = [
    (0.0, ["G4", "D5"], 0.8), (0.8, ["B5"], 0.55), (1.6, ["D6", "G5"], 0.95), (2.4, ["B5"], 0.5),
    (3.2, ["E5", "C6"], 0.8), (4.0, ["G5"], 0.55), (4.8, ["F#5", "A5", "D6"], 1.0), (5.6, ["A5"], 0.5),
    (6.4, ["D5"], 0.7), (6.8, ["F#5"], 0.8),
]
for t0, names, a in intro_bells:
    for k, nm in enumerate(names):
        place(bells, bell(hz(nm), tau=1.1), t0 + 0.004 * k, pan=rng.uniform(-0.35, 0.35), gain=0.5 * a)
low_plan = [(0.0, 3.2, "G2"), (3.2, 1.6, "C3"), (4.8, 2.4, "D3")]

# ---------- nomes (7,2 a 28,0 s) ----------
ARP = {
    "G": ["G4", "D5", "G5", "B5"],
    "D/F#": ["F#4", "D5", "F#5", "A5"],
    "Em": ["E4", "B4", "E5", "G5"],
    "C": ["E4", "C5", "E5", "G5"],
    "G/B": ["B4", "D5", "G5", "D5"],
    "Am7": ["A4", "C5", "E5", "G5"],
    "D": ["F#4", "A4", "D5", "F#5"],
}
PADS = {
    "G": ["G3", "B3", "D4", "G4"], "D/F#": ["F#3", "A3", "D4", "F#4"], "Em": ["E3", "G3", "B3", "E4"],
    "C": ["C3", "E3", "G3", "C4"], "G/B": ["B3", "D4", "G4"], "Am7": ["A3", "C4", "E4", "G4"],
    "D": ["D3", "F#3", "A3", "D4"],
}
BASS = {"G": "G2", "D/F#": "F#2", "Em": "E2", "C": "C3", "G/B": "B2", "Am7": "A2", "D": "D3"}

# (inicio, duracao, acorde)
chords = [
    (7.2, 1.6, "G"), (8.8, 1.6, "D/F#"), (10.4, 1.6, "Em"), (12.0, 1.6, "C"),
    (13.6, 1.6, "G/B"), (15.2, 1.6, "C"), (16.8, 0.8, "D"), (17.6, 2.4, "G"),
    (20.0, 1.6, "Em"), (21.6, 1.6, "C"), (23.2, 1.6, "G/B"), (24.8, 1.6, "Am7"), (26.4, 1.6, "D"),
]
for t0, d, ch in chords:
    pad_plan.append((t0, d, PADS[ch]))
    low_plan.append((t0, d, BASS[ch]))


def chord_at(t):
    for t0, d, ch in chords:
        if t0 - 1e-6 <= t < t0 + d - 1e-6:
            return ch, t0
    return None, None


# tempos de cada nome: 26 antes da Glau, Glau segura 1,2 s, 23 depois
name_t = [7.2 + E * i for i in range(27)]
name_t += [18.8 + E * i for i in range(23)]
assert len(name_t) == 50 and abs(name_t[-1] + E - 28.0) < 1e-6
GLAU = 26
for i, t in enumerate(name_t):
    ch, t0 = chord_at(t)
    if i == GLAU:
        continue
    step = int(round((t - t0) / E)) % 4
    nm = ARP[ch][step]
    acc = 1.0 if step == 0 else (0.82 if step == 2 else 0.7)
    place(bells, bell(hz(nm), tau=0.8), t, pan=(-0.3 if i % 2 == 0 else 0.3) + rng.uniform(-0.1, 0.1), gain=0.42 * acc)
    if step == 0:  # brilho uma oitava acima no comeco de cada acorde
        place(bells, bell(hz(ARP[ch][3]) * 2, tau=0.5, bright=0.6), t, pan=rng.uniform(-0.5, 0.5), gain=0.12)

# Glau: acorde cheio e uma subida curta de sinos
for k, nm in enumerate(["G4", "B4", "D5", "G5", "B5"]):
    place(bells, bell(hz(nm), dur=3.0, tau=1.5), 17.6 + 0.006 * k, pan=-0.4 + 0.2 * k, gain=0.42)
for k, nm in enumerate(["D6", "G6", "B6", "D7"]):
    place(bells, bell(hz(nm), tau=0.6, bright=0.5), 17.6 + 0.1 + 0.085 * k, pan=-0.5 + 0.33 * k, gain=0.17)

# guizos nas seminimas, entram baixinho no fim do gancho
t = 4.8
while t < 28.0 - 1e-6:
    beat = int(round((t - 7.2) / Q))
    if t < 7.2:
        st = 0.35 + 0.12 * (t - 4.8)
    else:
        st = 0.95 if beat % 2 == 1 else 0.6
    place(perc, sleigh(st), t, pan=0.15, gain=0.5)
    t += Q

# ---------- fecho (28,0 a 35,2 s) ----------
pad_plan += [(28.0, 2.4, PADS["C"]), (30.4, 1.6, PADS["D"]), (32.0, 3.2, ["G3", "D4", "G4", "B4", "D5"])]
low_plan += [(28.0, 2.4, "C3"), (30.4, 1.6, "D3"), (32.0, 3.0, "G2")]
for t0, names, a in [(28.0, ["E5", "G5", "C6"], 0.9), (28.8, ["G5"], 0.5), (29.6, ["E5"], 0.5)]:
    for k, nm in enumerate(names):
        place(bells, bell(hz(nm), tau=1.2), t0 + 0.005 * k, pan=rng.uniform(-0.3, 0.3), gain=0.45 * a)
for k, nm in enumerate(["D5", "F#5", "A5", "D6"]):  # subida enquanto o mural se forma
    place(bells, bell(hz(nm), tau=0.8), 30.4 + E * k, pan=-0.3 + 0.2 * k, gain=0.34 + 0.05 * k)
for k, nm in enumerate(["G4", "D5", "G5", "B5", "D6", "G6"]):  # acorde final
    place(bells, bell(hz(nm), dur=3.2, tau=1.7), 32.0 + 0.007 * k, pan=-0.5 + 0.2 * k, gain=0.42)
for k, nm in enumerate(["B6", "D7", "G7"]):
    place(bells, bell(hz(nm), tau=0.7, bright=0.4), 32.12 + 0.09 * k, pan=-0.3 + 0.3 * k, gain=0.12)
for k in range(4):  # guizos crescendo ate o Feliz Natal
    place(perc, sleigh(0.5 + 0.15 * k), 30.4 + E * k, pan=0.15, gain=0.5)
place(perc, sleigh(1.2, dur=0.6), 32.0, pan=0.0, gain=0.55)
place(perc, sleigh(0.6), 32.8, pan=0.2, gain=0.4)

for t0, d, names in pad_plan:
    p = pad([hz(n) for n in names], d)
    place(pads, p, t0, pan=-0.25, gain=0.5)
    place(pads, np.roll(p, 211), t0, pan=0.25, gain=0.5)
for t0, d, nm in low_plan:
    place(low, bass(hz(nm), d), t0, pan=0.0, gain=1.0)

# reverberacao sintetica
def reverb(x, tau, wet):
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(x)
    for c in range(2):
        ir = rng.standard_normal(n) * np.exp(-t / tau)
        ir[: int(0.012 * SR)] = 0
        b, a = signal.butter(2, [300 / (SR / 2), 6500 / (SR / 2)], "band")
        ir = signal.lfilter(b, a, ir)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = signal.fftconvolve(x[:, c], ir)[: len(x)]
    return x + wet * out


mix = reverb(bells, 0.42, 0.55) * 1.0 + reverb(pads, 0.5, 0.35) * 0.55 + low * 0.2 + reverb(perc, 0.25, 0.25) * 0.5

# corte de graves em 55 Hz, fade final, limitador suave
b, a = signal.butter(2, 55 / (SR / 2), "high")
mix = signal.lfilter(b, a, mix, axis=0)
tt = np.arange(N) / SR
mix *= np.clip((DUR - tt) / 0.9, 0, 1)[:, None] ** 1.5
mix *= np.clip(tt / 0.01, 0, 1)[:, None]

out = sys.argv[1] if len(sys.argv) > 1 else "trilha.wav"
mix /= np.max(np.abs(mix)) * 1.2
wavfile.write(out, SR, (mix * 32767).astype(np.int16))
meter = pyln.Meter(SR)
print("trilha LUFS", round(meter.integrated_loudness(mix), 2), "pico dBFS", round(20 * np.log10(np.max(np.abs(mix))), 2))
