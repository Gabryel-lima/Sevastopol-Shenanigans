"""Gera os sons provisórios do False Contact por síntese, sem material de terceiros.
Uso: python3 gerar.py <pasta de saída>; depois, audio.cmd deixa os WAVs no formato final."""
import array, math, random, sys, wave
from pathlib import Path

R = 48000
out = Path(sys.argv[1]); rnd = random.Random(426)
sin = lambda f, t: math.sin(2 * math.pi * f * t)

def render(name, seconds, f):
    s = [f(i / R) for i in range(int(seconds * R))]; peak = max(map(abs, s))
    with wave.open(str(out / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
        w.writeframes(array.array("h", (int(x / peak * 26000) for x in s)).tobytes())

def noise(smooth):
    # Ruído com passa-baixa simples: quanto maior "smooth", mais abafado
    state = [0.0]
    def n():
        state[0] += (rnd.uniform(-1, 1) - state[0]) / smooth; return state[0]
    return n

def hit(t, base, decay):
    # Chapa metálica: parciais desafinadas entre si
    if t < 0: return 0
    return sum(sin(base * r, t) * math.exp(-t * decay * (1 + k * .5)) / (k + 1) for k, r in enumerate((1, 2.76, 5.4, 8.93)))

thud, air, dust = noise(40), noise(2), noise(6)
def vent(t): return hit(t, 95, 5) + .7 * hit(t - .42, 88, 6) + 3 * thud() * math.exp(-t * 12)
def steps(t):
    s = 0
    for k in range(4):
        u = t - k * .48
        if u >= 0: s += sin(62 - 20 * min(u, .3), u) * math.exp(-u * 16) + .25 * hit(u, 210 + 9 * (k % 2), 22)
    return s
def hiss(t): return air() * min(1, t * 8) * math.exp(-max(0, t - .5) * 3) * (1 + .5 * sin(27, t))
phase = [0.0]
def creak(t):
    phase[0] += (70 + 45 * math.sin(t * 3) + 12 * sin(7, t)) / R
    return ((phase[0] % 1) ** 8) * hit(phase[0] % 1 / 70, 640, 30) * math.sin(math.pi * t / 1.6) + .02 * dust()
def horn(t):
    # O absurdo: buzina de palhaço, dois toques
    s = 0
    for start, f, d in ((0, 370, .22), (.3, 277, .5)):
        u = t - start
        if 0 <= u < d: s += math.tanh(3 * sin(f * (1 - .12 * u / d), u) + 1.2 * sin(2 * f, u)) * min(1, u * 80, (d - u) * 40)
    return s

for args in (("test_01.wav", 1.6, vent), ("test_02.wav", 2.0, steps), ("test_03.wav", 1.6, hiss), ("test_04.wav", 1.6, creak), ("test_05.wav", .8, horn)):
    render(*args)
