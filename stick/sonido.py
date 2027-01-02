"""Mezcla: narración + música de tensión + efectos sintetizados, sincronizados con timeline.json. Uso: sonido.py voz_dir out_dir"""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(5)
def T(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, r=None):
    e = np.ones(n); na = max(1, int(SR * a)); e[:na] = np.linspace(0, 1, na)
    if r: e *= np.exp(-np.arange(n) / (SR * r))
    return e
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, "highpass", fs=SR, output="sos"), x)

# ---------- efectos ----------
def boom(d=1.6, f0=70):
    t = T(d); f = f0 * np.exp(-t * 2.2) + 28
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4)
    n = lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 6) * 0.6
    return np.tanh((s + n) * 2.2) * 0.9
def impact(): return boom(0.6, 140) * 0.7 + hp(rng.normal(0, 1, int(SR * 0.6)), 2000) * np.exp(-T(0.6) * 30) * 0.4
def whoosh(d=0.45, up=True):
    t = T(d); n = rng.normal(0, 1, len(t)); out = np.zeros_like(n)
    for i, c in enumerate(np.linspace(600, 3500, 12) if up else np.linspace(3500, 600, 12)):
        a, b = int(i * len(t) / 12), int((i + 1) * len(t) / 12)
        out[a:b] = bp(n, c * 0.7, c * 1.3)[a:b]
    return out * np.sin(np.pi * t / d) ** 2 * 0.5
def heartbeat(n=6, bpm=80):
    # 03/12/2026 (Javi): fuera el "pum pum pum" de latidos. Ahora es un dron grave que crece y se apaga, sin golpes.
    d = 60 / bpm * n; t = T(d)
    x = lp(rng.normal(0, 1, len(t)), 140) * 0.6 + np.sin(2 * np.pi * 46 * t) * 0.25
    return x * np.sin(np.pi * t / d) ** 1.5 * 0.5
def static(d=0.6): return bp(rng.normal(0, 1, int(SR * d)), 1500, 7000) * (0.4 + 0.6 * (rng.random(int(SR * d)) > 0.6)) * 0.35
def sting(d=1.4):
    t = T(d); s = sum(np.sin(2 * np.pi * (f + 6 * np.sin(2 * np.pi * 7 * t)) * t) for f in (880, 932, 1245, 1319))
    return np.tanh(s * 0.6) * np.exp(-t * 2.5) * 0.45
def step(): return lp(rng.normal(0, 1, int(SR * 0.08)), 900) * np.exp(-T(0.08) * 60) * 0.8
def gunshot():
    t = T(0.35); n = rng.normal(0, 1, len(t))
    return np.tanh((hp(n, 300) * np.exp(-t * 40) + boom(0.35, 120) * 0.6) * 3) * 0.55
def beep(d=0.12, f=1000): t = T(d); return np.sin(2 * np.pi * f * t) * env(len(t), 0.003) * np.minimum(1, (d - t) * 60) * 0.25
def powerdown(d=1.6):
    t = T(d); f = 380 * np.exp(-t * 2.2) + 30
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    return lp(s, 1600) * np.exp(-t * 1.4)
def buzz(d):
    t = T(d); s = np.sign(np.sin(2 * np.pi * 120 * t)) * (0.5 + 0.5 * (np.sin(2 * np.pi * 7.3 * t) > 0.2))
    return bp(s, 100, 2400) * 0.12
def ding():
    t = T(1.2); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((1568, 3), (2093, 4), (3136, 6))) * 0.18
def scream(d):
    t = T(d); f = 340 + 220 * np.sin(2 * np.pi * 0.7 * t) + 40 * np.sin(2 * np.pi * 23 * t)
    s = 2 * ((np.cumsum(f) / SR) % 1) - 1
    s = s + 0.5 * (2 * ((np.cumsum(f * 1.5) / SR) % 1) - 1) + 0.6 * bp(rng.normal(0, 1, len(t)), 800, 5000)
    return np.tanh(bp(s, 200, 4500) * 2.5) * np.minimum(1, t * 4) * 0.4
def riser(d):
    t = T(d); f = 200 * np.exp(t / d * np.log(8))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + hp(rng.normal(0, 1, len(t)), 3000) * 0.2) * (t / d) ** 2 * 0.6
def shimmer():
    t = T(1.6); return sum(np.sin(2 * np.pi * f * t) for f in (1047, 1319, 1568, 2093)) * np.exp(-t * 2) * 0.12
def chime():
    t = T(2.5); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 1.5) for f in (523, 659, 784, 1047)) * 0.12

# ---------- variedad de sustos (26/11): sting() y boom() largos eligen variante distinta en cada vídeo ----------
import zlib
_vr = np.random.default_rng(zlib.crc32(os.environ.get("EP", "x").encode()))
def _saw(f): return 2 * ((np.cumsum(f) / SR) % 1) - 1
def _cola(x, dec=0.35):                                   # reverberación barata
    out = x.copy()
    for k, g in ((0.031, 0.5), (0.047, 0.4), (0.071, 0.33), (0.113, 0.25), (0.17, 0.18)):
        i = int(SR * k); out[i:] += x[:-i] * g
    return out * 0.8
def sting_cluster(d=1.4):
    t = T(d); s = sum(np.sin(2 * np.pi * (f + 6 * np.sin(2 * np.pi * 7 * t)) * t) for f in (880, 932, 1245, 1319))
    return np.tanh(s * 0.6) * np.exp(-t * 2.5) * 0.45
def violines(d=1.4):                                      # chirrido de cuerdas que cae
    t = T(d); s = sum(_saw((f * (1 - 0.18 * t / d)) * np.ones_like(t) + 9 * np.sin(2 * np.pi * 6.5 * t + f)) for f in (1180, 1250, 1325, 1405))
    return np.tanh(bp(s, 700, 6000) * 0.9) * np.minimum(1, t * 30) * np.exp(-t * 1.8) * 0.35
def inverso(d=1.4):                                       # sonido al revés que se corta en seco
    t = T(d); x = bp(rng.normal(0, 1, len(t)), 300, 5000) * np.exp(-t * 3) + np.sin(2 * np.pi * 220 * t) * np.exp(-t * 2) * 0.6
    return _cola(x)[::-1] * 0.5
def metal(d=1.4):                                         # rascado metálico
    t = T(d); fs = (387, 611, 977, 1433, 2117)
    s = sum(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 31 * t)) for f in fs) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 13 * t)))
    return np.tanh(s * 0.5) * np.minimum(1, t * 20) * np.exp(-t * 2.2) * 0.3
def glitch(d=1.2):                                        # tartamudeo digital
    base = sting_cluster(0.06) + bp(rng.normal(0, 1, int(SR * 0.06)), 1000, 6000) * 0.3
    out = np.zeros(int(SR * d)); i = 0
    while i < len(out) - len(base):
        g = base * (0.4 + 0.6 * _vr.random()); out[i:i + len(g)] += g[::-1] if _vr.random() < 0.3 else g
        i += int(SR * (0.035 + 0.05 * _vr.random()))
    return out * np.linspace(1, 0.2, len(out)) * 0.7
def susurro(d=1.4):                                       # susurro / aliento muy cerca
    t = T(d); n = rng.normal(0, 1, len(t))
    am = np.clip(np.sin(2 * np.pi * (3.1 + 1.7 * np.sin(2 * np.pi * 0.7 * t)) * t), 0, 1) ** 2
    return (bp(n, 900, 2600) * 0.7 + bp(n, 3000, 7000) * 0.4) * am * np.minimum(1, t * 8) * np.exp(-t * 1.2) * 0.7
def coro(d=1.6):                                          # racimo de voces graves
    t = T(d); s = sum(_saw(f * np.ones_like(t) + 3 * np.sin(2 * np.pi * 5 * t + f)) for f in (196, 208, 233, 247, 277))
    return _cola(bp(s, 400, 1400) * np.minimum(1, t * 6) * np.exp(-t * 1.4)) * 0.3
def portazo(d=1.4):
    t = T(d); x = lp(rng.normal(0, 1, len(t)), 500) * np.exp(-t * 18) * 1.4
    x[:int(SR * 0.5)] += _boom_base(0.5, 95)
    return np.tanh(_cola(x) * 1.5) * 0.8
def caida(d=1.8):                                         # sub que se hunde
    t = T(d); f = 130 * np.exp(-t * 1.6) + 22
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2.5 * np.exp(-t * 1.1)) * 0.9
def campana(d=2.4):                                       # campana lejana
    t = T(d); return _cola(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((174, 0.9), (348, 1.2), (418, 1.6), (617, 2.2), (934, 3)))) * 0.18
def golpe_metal(d=1.4):
    t = T(d); return np.tanh(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((153, 3), (247, 4), (529, 6), (861, 8), (1229, 11))) * 1.6) * 0.6
def parada_cinta(d=1.6):                                  # zumbido que se para como una cinta
    t = T(d); f = 110 * np.maximum(0.05, 1 - t / (d * 0.8)) ** 1.5
    return lp(np.tanh(_saw(f) * 1.5), 900) * np.exp(-t * 0.8) * 0.5
_STINGS = [sting_cluster, violines, inverso, metal, glitch, susurro, coro]
_BOOMS = [None, portazo, caida, campana, golpe_metal, parada_cinta]
def sting(d=1.4):
    return _STINGS[_vr.integers(len(_STINGS))](d)
_boom_base = boom
def boom(d=1.6, f0=70):
    if d < 1.2: return _boom_base(d, f0)                  # golpes cortos (impact, latidos) sin cambios
    v = _BOOMS[_vr.integers(len(_BOOMS))]
    x = _boom_base(d, f0) if v is None else v(d)
    return x[:int(SR * d)] if len(x) >= int(SR * d) else np.concatenate([x, np.zeros(int(SR * d) - len(x))])

# ---------- música ----------
def musica(total, cuts):
    t = T(total); out = np.zeros_like(t)
    cs = cuts.get("amanecer") or cuts.get("encerrado") or cuts.get("cinta") or (0.0, 0.0)
    calm_from, calm_to = cs
    calm = ((t >= calm_from) & (t < calm_to)).astype(float)
    calm = lp(calm, 3)  # transición suave
    tense = 1 - calm
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t)
    pad_m = sum(np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.004 * t) for f in (110, 130.8, 164.8, 55))
    pad_M = sum(np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.004 * t) for f in (110, 138.6, 164.8, 220))
    out += lp(pad_m * tense + pad_M * calm, 900) * lfo * 0.05
    beat = 60 / 110; k = boom(0.4, 90) * 0.5; hat = hp(rng.normal(0, 1, int(SR * 0.04)), 6000) * np.exp(-T(0.04) * 90) * 0.12
    nb = int(total / beat * 2)
    for i in range(nb):
        tt = i * beat / 2; j = int(tt * SR)
        if j >= len(out) or calm[min(j, len(calm) - 1)] > 0.5: continue
        if tt > cuts["final"][0]: continue
        s = hat[: len(out) - j]; out[j:j + len(s)] += s * 0.35   # 03/12: sin bombo (el "pum pum" de fondo)
    return out

# ---------- estilos de música (varían por episodio) ----------
def _nota(f, d, kind="pluck", vel=1.0):
    t = T(d)
    if kind == "pluck":    # cuerda pulsada / pizzicato
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7) * vel
    if kind == "piano":    # piano oscuro
        s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in (1, 2, 3, 4))
        return s * np.exp(-t * 2.2) * np.minimum(1, t * 300) * vel
    if kind == "caja":     # caja de música
        s = np.sin(2 * np.pi * f * 2 * t) + 0.3 * np.sin(2 * np.pi * f * 5.4 * t)
        return s * np.exp(-t * 4) * vel
    if kind == "saw":      # sintetizador
        s = 2 * ((f * t) % 1) - 1
        return lp(s, 1800) * np.exp(-t * 5) * vel
    return np.zeros_like(t)

def _reverb(x, dec=0.45):
    out = np.copy(x)
    for d, g in ((0.031, 0.5), (0.053, 0.4), (0.089, 0.32), (0.137, 0.25), (0.21, 0.18)):
        n = int(SR * d); out[n:] += x[:-n] * g * dec * 2
    return out

def musica_estilo(total, cuts, estilo, seed=0):
    if estilo == "ninguna": return np.zeros_like(T(total))   # sin música: la pone Javi con un sonido de Shorts desde la app
    t = T(total); out = np.zeros_like(t); r = np.random.default_rng(seed)
    fin = cuts.get("final", (total, total))[0]
    def put_(x, at, g=1.0):
        i = int(at * SR)
        if 0 <= i < len(out): x = x[: len(out) - i]; out[i:i + len(x)] += x * g
    root = 110 * 2 ** (r.integers(-3, 3) / 12)
    menor = [0, 3, 7, 10, 12, 15]; mayor = [0, 4, 7, 11, 12, 14]
    if estilo == "piano":          # piano lento y disonante + dron grave
        out += lp(np.sin(2 * np.pi * root / 2 * t) + 0.6 * np.sin(2 * np.pi * root / 2 * 1.006 * t), 300) * 0.05
        tt = 0.3
        while tt < total - 1:
            f = root * 2 * 2 ** (r.choice([0, 1, 3, 6, 7, 10, 12]) / 12)
            put_(_nota(f, 3.0, "piano"), tt, 0.09); tt += r.choice([0.8, 1.2, 1.6])
        return _reverb(out)
    if estilo == "caja":           # caja de música desafinada + respiración de ruido
        mel = [r.choice(menor) for _ in range(8)]
        tt, k = 0.2, 0
        while tt < total - 0.5:
            f = root * 4 * 2 ** (mel[k % 8] / 12) * (1 + 0.012 * np.sin(tt))
            put_(_nota(f, 1.2, "caja"), tt, 0.05); tt += 0.42; k += 1
        out += lp(r.normal(0, 1, len(t)), 400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t)) * 0.02
        return _reverb(out, 0.6)
    if estilo == "persecucion":    # arpegio rápido de sintetizador + charles (sin bombo desde el 03/12)
        beat = 60 / 140; arp = [0, 3, 7, 12, 7, 3]
        k = 0; tt = 0.0
        while tt < min(total, fin):
            put_(_nota(root * 2 * 2 ** (arp[k % 6] / 12), 0.2, "saw"), tt, 0.05); k += 1; tt += beat / 2
        for i in range(int(min(total, fin) / beat)):
            if i % 2: put_(hp(r.normal(0, 1, int(SR * 0.08)), 2000) * np.exp(-T(0.08) * 40) * 0.25, i * beat, 1.0)
        out += lp(np.sin(2 * np.pi * root / 2 * t), 200) * 0.04
        return out
    if estilo == "phonk":          # juego de bloques: cencerro en menor con reverb, bajo 808 con glide y charles rápidos. SIN bombo
        beat = 60 / 130; st = beat / 4                                   # semicorcheas a 130 bpm
        def cencerro(f, d=0.22):
            tt = T(d); x = np.sign(np.sin(2 * np.pi * f * tt)) + np.sign(np.sin(2 * np.pi * f * 1.48 * tt))
            return bp(x, f * 0.8, f * 4) * np.exp(-tt * 18) * np.minimum(1, tt * 800)
        mel = [0, None, 0, 3, None, 0, 7, None, 5, None, 3, None, 0, None, -2, None,
               0, None, 0, 3, None, 0, 10, None, 8, None, 7, None, 3, None, 5, None]
        cb = np.zeros_like(out); fb = root * 4
        i = 0; tt = 0.0
        while tt < total - 0.2:
            n_ = mel[i % len(mel)]
            if n_ is not None:
                x = cencerro(fb * 2 ** (n_ / 12)); j = int(tt * SR); x = x[: len(cb) - j]; cb[j:j + len(x)] += x
            i += 1; tt += st
        out += _reverb(cb, 0.7) * 0.05
        bajo = [0, 0, -4, -2]                                             # 808: notas largas que se deslizan a la siguiente
        f_ = np.zeros_like(t); compas = beat * 4
        for k_ in range(int(total / compas) + 1):
            a_, b_ = int(k_ * compas * SR), int((k_ + 1) * compas * SR)
            f0_ = root / 2 * 2 ** (bajo[k_ % 4] / 12); f1_ = root / 2 * 2 ** (bajo[(k_ + 1) % 4] / 12)
            seg_ = np.arange(max(0, min(b_, len(t)) - a_)) / SR
            glide = np.clip((seg_ - compas * 0.85) / (compas * 0.15), 0, 1)
            f_[a_:a_ + len(seg_)] = f0_ * (f1_ / f0_) ** glide
        b808 = np.tanh(np.sin(2 * np.pi * np.cumsum(f_) / SR) * 1.8) * 0.06
        b808 *= np.minimum(1, ((t % compas) / 0.03))                     # ataque suave: no suena a golpe
        out += lp(b808, 400)
        for k_ in range(int(min(total, fin) / st)):                       # charles: semicorcheas con algún redoble
            g_ = 0.16 if k_ % 2 == 0 else 0.09
            put_(hp(r.normal(0, 1, int(SR * 0.03)), 7000) * np.exp(-T(0.03) * 120) * g_, k_ * st)
            if k_ % 32 == 28:
                for q_ in range(3): put_(hp(r.normal(0, 1, int(SR * 0.02)), 7000) * np.exp(-T(0.02) * 150) * 0.08, k_ * st + q_ * st / 3)
        return out
    if estilo == "curioso":        # ligero: pizzicato en mayor + golpes suaves (para curiosidades)
        beat = 60 / 112; prog = [0, 5, 9, 7]
        for i in range(int(total / (beat / 2))):
            tt = i * beat / 2
            ac = prog[(i // 8) % 4]
            f = root * 2 * 2 ** ((ac + mayor[(i * 3) % 4]) / 12)
            put_(_nota(f, 0.4, "pluck"), tt, 0.07 if i % 2 == 0 else 0.045)
            if i % 4 == 2: put_(hp(r.normal(0, 1, int(SR * 0.05)), 3000) * np.exp(-T(0.05) * 60) * 0.18, tt, 1.0)
        return out
    return musica(total, cuts)      # "tension": la de siempre

ESTILOS_TERROR = ["tension", "piano", "caja", "persecucion"]
def elegir_estilo():
    """MUSICA en el guion manda; si no, se elige uno distinto según el episodio (siempre el mismo para ese episodio)"""
    ep = os.environ.get("EP", "")
    if os.environ.get("MUSICA"): return os.environ["MUSICA"]
    try:
        import importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        g = importlib.import_module("guion" + ep + ("_en" if os.environ.get("IDIOMA") == "en" else ""))
        if getattr(g, "MUSICA", None): return g.MUSICA
    except Exception: pass
    if ep.startswith("cur"): return "curioso"
    import zlib
    return ESTILOS_TERROR[zlib.crc32(ep.encode()) % len(ESTILOS_TERROR)]

def main(voz, out):
    tl = json.load(open(os.path.join(out, "timeline.json")))
    total = tl[-1]["start"] + tl[-1]["D"] + 0.3
    N = int(SR * total); mixv = np.zeros(N); sfx = np.zeros(N)
    cuts = {s["name"]: (s["start"], s["start"] + s["D"]) for s in tl}
    def put(buf, x, at, g=1.0):
        i = int(at * SR)
        if i >= N: return
        x = x[: N - i]; buf[i:i + len(x)] += x * g
    for k, s in enumerate(tl):
        a, D, n = s["start"], s["D"], s["name"]
        if n == "gancho":
            put(sfx, boom(1.2, 60), a, 1.2); put(sfx, sting(1.0), a, 1.0); put(sfx, static(D), a, 0.5)
            continue
        sr, w = wavfile.read(os.path.join(voz, f"{s.get('voz', k):02d}.wav"))
        put(mixv, w.astype(np.float64) / (np.abs(w).max() + 1e-9) * 0.9, s["start"] + 0.12)
        if k and not (os.environ.get("EP") == "3am25" and n in ("nada", "mensaje", "pasillo", "puerta", "escribes")): put(sfx, whoosh(0.35), a - 0.12, 0.6)
        # ---- ¿Cuál es el de verdad? · 2 (La abuela llegó dos veces) ----  cena de Año Nuevo: viento de nevada por la puerta
        #      abierta, velas, las 12 campanadas (campanitas agudas, sin golpes graves), el "glup" de B, el gimoteo de Toby y
        #      fuegos artificiales lejanos. Un solo golpe (las dos sonríen); nada repetido grave
        if os.environ.get("EP") == "doble2":
            def viento_(d):                                 # viento de nevada que entra por la puerta
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 250, 1500) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.2 * tt)) * 0.1
            def campanita_(g=1.0):                          # campanada aguda (reloj de Año Nuevo)
                tt = T(1.0); return sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * k) for f, k in ((880, 3), (1320, 4), (1760, 6))) * 0.05 * g
            def glup_():                                    # tragar una uva entera: tono que cae, corto
                tt = T(0.18); f = 420 * np.exp(-tt * 9) + 120
                return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.18) * 0.12
            def gemido_(d=1.0):                             # gimoteo del perrito
                tt = T(d); f = 950 + 320 * np.sin(np.pi * tt / d)
                return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2 * 0.07
            def cohetes_(d):                                # fuegos artificiales lejanos: chisporroteo agudo
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 3000, 9000) * (rng.random(len(tt)) > 0.97) * 0.5
            def parpadeo_(d=0.5):
                return bp(rng.normal(0, 1, int(SR * d)), 1500, 6000) * (rng.random(int(SR * d)) > 0.7) * 0.05
            if n in ("dos", "lentes"): put(sfx, viento_(D), a, 0.8)
            if n == "dos": put(sfx, sting(1.2) * 0.5, a + 0.02, 0.6); put(sfx, chime() * 0.25, a + D * 0.55, 0.35)
            if n == "lentes": put(sfx, chime() * 0.35, a + D * 0.5, 0.4)
            if n == "uvas":
                for i in range(12): put(sfx, campanita_(), a + 0.1 + i * (D * 0.85 / 12), 0.6)
                put(sfx, glup_(), a + D * 0.6, 0.8); put(sfx, glup_(), a + D * 0.75, 0.7)
            if n == "perro": put(sfx, gemido_(1.1), a + D * 0.3, 0.8); put(sfx, gemido_(0.8), a + D * 0.7, 0.6)
            if n == "ven": put(sfx, susurro(1.4) * 0.2, a + D * 0.1, 0.35); put(sfx, riser(D * 0.8) * 0.35, a + D * 0.2, 0.4)
            if n == "luz":
                put(sfx, parpadeo_(D * 0.9), a + 0.3, 0.7); put(sfx, cohetes_(D), a, 0.4)
                put(sfx, sting(1.4), a + D * 0.5, 0.9); put(sfx, boom(1.2, 60), a + D * 0.5, 0.4)
            if n == "final": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.6)
            continue
        # ---- ¿Cuál es el de verdad? · 1 (Dos mamás) ----  casa a las 3: zumbido de las lámparas, reloj de la cocina, la cuchara
        #      en la taza de B, Toby que gimotea al oír "Canela". Un solo golpe (el paso hacia ti); nada repetido
        if os.environ.get("EP") == "doble1":
            def zumb_(d, g=1.0):                            # zumbido agudo de las lámparas de techo
                tt = T(d); return (np.sin(2 * np.pi * 120 * tt) * 0.3 + bp(rng.normal(0, 1, len(tt)), 2500, 6000) * 0.4) * 0.02 * g
            def tic_(d):                                    # reloj de la cocina: clics secos y agudos
                out = np.zeros(int(SR * d)); c = bp(rng.normal(0, 1, int(SR * 0.02)), 3000, 8000) * np.exp(-T(0.02) * 300) * 0.1
                for i in range(int(d)):
                    j = int(SR * (i + 0.1)); out[j:j + len(c)] += c[:max(0, len(out) - j)]
                return out
            def cuchara_(n_=3):                             # la cucharita contra la taza
                out = np.zeros(int(SR * 0.6 * n_))
                for i in range(n_):
                    tt = T(0.25); c = np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt * 40) * 0.08
                    j = int(SR * i * 0.22); out[j:j + len(c)] += c[: len(out) - j]
                return out
            def gemido_(d=1.0):                             # gimoteo del perrito
                tt = T(d); f = 900 + 300 * np.sin(np.pi * tt / d)
                return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2 * 0.07
            def parpadeo_(d=0.5):
                return bp(rng.normal(0, 1, int(SR * d)), 1500, 6000) * (rng.random(int(SR * d)) > 0.7) * 0.06
            if n != "final": put(sfx, zumb_(D), a, 0.7)
            if n in ("dos", "nombre", "perro"): put(sfx, tic_(D), a, 0.6)
            if n == "dos": put(sfx, sting(1.2) * 0.5, a + 0.02, 0.6); put(sfx, cuchara_(3), a + D * 0.6, 0.6)
            if n == "nombre": put(sfx, chime() * 0.3, a + D * 0.55, 0.35)
            if n == "sombra": put(sfx, parpadeo_(0.5), a + D * 0.45, 0.8); put(sfx, riser(D * 0.6) * 0.3, a + D * 0.3, 0.4)
            if n == "perro": put(sfx, gemido_(1.0), a + D * 0.45, 0.8); put(sfx, violines(1.4) * 0.6, a + D * 0.7, 0.35)
            if n == "ven": put(sfx, susurro(1.4) * 0.2, a + D * 0.1, 0.35); put(sfx, riser(D * 0.8) * 0.35, a + D * 0.2, 0.4)
            if n == "luz":
                put(sfx, parpadeo_(D * 0.9), a + 0.3, 0.7)
                put(sfx, sting(1.4), a + D * 0.5, 0.9); put(sfx, boom(1.2, 60), a + D * 0.5, 0.4)
            if n == "final": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.6)
            continue
        # ---- Leyendas · 13 (La Calchona) ----  casa de campo del sur de Chile: viento en los álamos, grillos, la madera que cruje,
        #      el balido-llanto de la oveja negra en la puerta y sus pezuñas en las tablas. Un solo golpe (su voz); nada repetido
        if os.environ.get("EP") == "leyenda13":
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 18 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.2) * 0.022
            viento_ = lambda d, v=0.06: bp(rng.normal(0, 1, int(SR * d)), 250, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * T(d))) * v
            def balido_(d=1.2, f0=330, vol=0.22):          # balido tembloroso, casi un llanto
                tt = T(d); f = f0 * (1 + 0.06 * np.sin(2 * np.pi * 7 * tt)) * (1 - 0.15 * tt / d)
                x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * 0.3
                return bp(x, 300, 2400) * np.sin(np.pi * tt / d) ** 0.6 * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt)) * vol
            def pezunas_(d, vol=0.3):                       # golpecitos sueltos e irregulares en las tablas
                x = np.zeros(int(SR * d))
                for j in range(int(d / 0.5)):
                    tt = T(0.05); c = bp(rng.normal(0, 1, len(tt)), 800, 3000) * np.exp(-tt * 90) * vol
                    i0 = int(SR * (j * 0.5 + 0.25 * rng.random())); x[i0:i0 + len(c)] += c[: len(x) - i0]
                return x
            def cruje_(d=1.0):
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 200, 900) * (np.sin(2 * np.pi * 23 * tt) > 0.6) * np.sin(np.pi * tt / d) * 0.12
            if n not in ("final",): put(sfx, grillos_(D), a, 0.7)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, balido_(1.4, 280, 0.12), a + D * 0.45, 0.6)
            if n == "crema": put(sfx, cruje_(1.2), a + D * 0.3, 0.6); put(sfx, susurro(1.2), a + D * 0.6, 0.2)
            if n == "esconde": put(sfx, viento_(D, 0.08), a, 0.9); put(sfx, cruje_(1.0), a + D * 0.4, 0.6)
            if n == "tres":
                put(sfx, viento_(D), a, 0.8); put(sfx, balido_(1.5, 300), a + D * 0.35, 0.8); put(sfx, balido_(1.3, 290), a + D * 0.75, 0.7)
            if n == "ventana":
                put(sfx, pezunas_(D * 0.4, 0.2), a, 0.6); put(sfx, impact(), a + D * 0.3, 1.0)
                put(sfx, balido_(1.6, 260, 0.18), a + D * 0.55, 0.7); put(sfx, violines(1.4), a + D * 0.6, 0.3)
            if n == "giro": put(sfx, viento_(D, 0.04), a, 0.8); put(sfx, balido_(1.6, 340, 0.12), a + D * 0.55, 0.7); put(sfx, caida(1.8), a + D * 0.6, 0.35)
            if n == "final": put(sfx, balido_(1.4, 280, 0.08), a + 0.4, 0.5)
            continue
        # ---- Leyendas · 12 (La Pisadeira) ----  cuarto de una casa de Minas Gerais en Año Nuevo: fuegos artificiales lejanos, grillos,
        #      la madera del techo que cruje, uñas que arañan, la respiración ahogada de la abuela. Un solo golpe (su voz); nada repetido
        if os.environ.get("EP") == "leyenda12":
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 18 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.7 * T(d)) > -0.2) * 0.025
            def fuegos_(d):
                x = np.zeros(int(SR * d))
                for j in range(int(d / 0.55)):
                    tt = T(0.5); c = lp(rng.normal(0, 1, len(tt)), 700) * np.exp(-tt * 9) * 0.25 + hp(rng.normal(0, 1, len(tt)), 3000) * np.exp(-tt * 5) * 0.05 * (rng.random(len(tt)) > 0.9)
                    i0 = int(SR * (j * 0.55 + 0.3 * rng.random())); x[i0:i0 + len(c)] += c[: len(x) - i0]
                return x
            def unas_(d, vol=0.12):                        # arañazos irregulares en la madera
                x = np.zeros(int(SR * d))
                for j in range(int(d / 0.4)):
                    tt = T(0.25); c = bp(rng.normal(0, 1, len(tt)), 2500, 6000) * np.sin(np.pi * tt / 0.25) * vol * (0.6 + 0.6 * rng.random())
                    i0 = int(SR * (j * 0.4 + 0.15 * rng.random())); x[i0:i0 + len(c)] += c[: len(x) - i0]
                return x
            def cruje_(d=1.0):
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 200, 900) * (np.sin(2 * np.pi * 23 * tt) > 0.6) * np.sin(np.pi * tt / d) * 0.12
            ahogo_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 400, 1800) * np.abs(np.sin(2 * np.pi * 0.9 * T(d))) ** 3 * 0.08
            if n not in ("giro",): put(sfx, grillos_(D), a, 0.8)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, ahogo_(D), a, 0.8); put(sfx, unas_(D * 0.6, 0.08), a + D * 0.3, 0.6)
            if n == "cena": put(sfx, fuegos_(D), a, 0.7); put(sfx, campana(2.4), a + D * 0.4, 0.15)
            if n == "regla": put(sfx, susurro(1.4), a + D * 0.4, 0.35); put(sfx, cruje_(1.2), a + D * 0.5, 0.6)
            if n == "unas": put(sfx, unas_(D), a + D * 0.3, 1.0); put(sfx, cruje_(1.0), a + D * 0.1, 0.7); put(sfx, violines(1.4), a + D * 0.6, 0.25)
            if n == "encima":
                put(sfx, ahogo_(D), a, 1.0); put(sfx, unas_(D * 0.4, 0.06), a, 0.6)
                put(sfx, impact(), a + D * 0.36, 1.0); put(sfx, coro(1.6), a + D * 0.6, 0.4)
            if n == "giro": put(sfx, caida(1.8), a + D * 0.45, 0.4); put(sfx, unas_(1.2, 0.07), a + D * 0.55, 0.6); put(sfx, sting(1.2) * 0.6, a + D * 0.8, 0.7)
            if n == "final": put(sfx, unas_(D, 0.05), a + 0.3, 0.5)
            continue
        # ---- Leyendas · 11 (La Patasola) ----  finca cafetera de noche: grillos y ranas, viento entre los cafetos, el roce de las
        #      hojas cuando ella se mueve, brincos sueltos en la tierra, el fogón que crepita. Un solo golpe (su voz); nada repetido
        if os.environ.get("EP") == "leyenda11":
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 18 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.7 * T(d)) > -0.2) * 0.03
            def rana_(d):
                x = np.zeros(int(SR * d))
                for j in range(int(d / 1.3)):
                    tt = T(0.12); c = np.sin(2 * np.pi * 420 * tt) * (np.sin(2 * np.pi * 60 * tt) > 0) * np.exp(-tt * 18) * 0.08
                    i0 = int(SR * (j * 1.3 + 0.4 * rng.random())); x[i0:i0 + len(c)] += c[: len(x) - i0]
                return x
            hojas_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 1500, 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.7 * T(d))) * 0.05
            def brincos_(d, cada=0.62, vol=0.5):            # golpes sordos sueltos en la tierra (no es un ritmo de fondo: solo cuando brinca)
                x = np.zeros(int(SR * d))
                for j in range(int(d / cada)):
                    s_ = step() * vol * (0.8 + 0.3 * rng.random()); i0 = int(SR * (j * cada + 0.08 * rng.random()))
                    x[i0:i0 + len(s_)] += s_[: len(x) - i0]
                    h_ = hojas_(0.3); x[i0:i0 + len(h_)] += h_[: len(x) - i0]
                return x
            fogon_ = lambda d: hp(rng.normal(0, 1, int(SR * d)), 2500) * (rng.random(int(SR * d)) > 0.9965) * 0.25 + lp(rng.normal(0, 1, int(SR * d)), 300) * 0.02
            if n not in ("final", "cocina", "giro"): put(sfx, grillos_(D), a, 1.0); put(sfx, rana_(D), a, 0.6)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, hojas_(D), a, 0.6); put(sfx, susurro(1.2), a + D * 0.5, 0.35)
            if n == "finca": put(sfx, campana(2.4), a + D * 0.5, 0.2)
            if n == "voz": put(sfx, hojas_(D * 0.5), a + D * 0.4, 0.7); put(sfx, violines(1.4), a + D * 0.55, 0.3)
            if n == "cocina": put(sfx, fogon_(D), a, 1.0); put(sfx, inverso(1.0), a + D * 0.15, 0.35); put(sfx, susurro(1.4), a + D * 0.5, 0.35)
            if n == "contesta":
                put(sfx, brincos_(D * 0.5), a + D * 0.36, 0.9); put(sfx, hojas_(D * 0.5), a + D * 0.36, 0.8)
                put(sfx, impact(), a + D * 0.36, 1.0); put(sfx, coro(1.6), a + D * 0.72, 0.45)
            if n == "giro":
                put(sfx, fogon_(D), a, 0.6)
                put(sfx, brincos_(1.4, cada=0.7, vol=0.35), a + D * 0.4, 0.8); put(sfx, caida(1.8), a + D * 0.45, 0.4); put(sfx, sting(1.2) * 0.6, a + D * 0.78, 0.7)
            if n == "final": put(sfx, grillos_(D), a, 0.7); put(sfx, brincos_(D, cada=0.9, vol=0.2), a + 0.3, 0.5)
            continue
        # ---- Leyendas · 10 (La Santa Compaña) ----  aldea gallega en Nochebuena: viento entre los carballos, un búho, la campanilla
        #      lejana de la procesión, pasos lentos en la tierra, un rezo grave de muchas voces. Un solo golpe (la vela); nada repetido
        if os.environ.get("EP") == "leyenda10":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 160, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * T(d))) * 0.12
            def buho_(f=380):
                tt = T(0.5); x = np.sin(2 * np.pi * f * (1 - 0.08 * tt) * tt) * np.exp(-((tt - 0.18) / 0.1) ** 2) * 0.25
                return np.concatenate([x, np.zeros(int(SR * 0.15)), x * 0.8])
            def campanilla_(d=1.2, f=1560):
                tt = T(d); return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 4) * 0.12
            def pasos_(d, cada=0.9, vol=0.35):
                x = np.zeros(int(SR * d))
                for j in range(int(d / cada)):
                    s_ = step() * vol * (0.7 + 0.3 * rng.random()); i0 = int(SR * (j * cada + 0.1 * rng.random()))
                    x[i0:i0 + len(s_)] += s_[: len(x) - i0]
                return x
            def rezo_(d):                                  # murmullo grave de muchas voces (sin ritmo)
                tt = T(d); x = np.zeros(len(tt))
                for f in (98, 110, 130.8, 146.8):
                    x += np.sin(2 * np.pi * f * tt + 2 * np.sin(2 * np.pi * 0.3 * tt + f)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.21 * tt + f))
                return lp(x, 600) * 0.04 + bp(rng.normal(0, 1, len(tt)), 300, 1200) * 0.015
            if n != "final": put(sfx, viento_(D), a, 0.9 if n not in ("tio", "giro") else 0.6)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, rezo_(D), a, 0.9); put(sfx, campanilla_(), a + D * 0.55, 0.7)
            if n == "aldea": put(sfx, buho_(), a + 0.8, 0.5); put(sfx, campana(2.4), a + D * 0.5, 0.3)
            if n == "velas": put(sfx, campanilla_(), a + D * 0.35, 0.6); put(sfx, campanilla_(), a + D * 0.75, 0.6); put(sfx, pasos_(D * 0.6), a + D * 0.4, 0.8); put(sfx, rezo_(D * 0.6), a + D * 0.4, 0.5)
            if n == "tio":
                put(sfx, pasos_(D * 0.5), a, 1.0); put(sfx, rezo_(D * 0.5), a, 0.8); put(sfx, susurro(1.4), a + 0.3, 0.4)
                put(sfx, violines(1.4), a + D * 0.5, 0.45)
            if n == "llama":
                put(sfx, inverso(1.0), a + D * 0.2, 0.4); put(sfx, campanilla_(1.8, 1200), a + D * 0.3, 0.6)
                put(sfx, impact(), a + D * 0.42, 1.0); put(sfx, coro(1.6), a + D * 0.48, 0.5)
            if n == "giro": put(sfx, caida(1.8), a + D * 0.32, 0.45); put(sfx, rezo_(D * 0.6), a + D * 0.35, 0.8); put(sfx, sting(1.2) * 0.6, a + D * 0.72, 0.7)
            if n == "final": put(sfx, campanilla_(), a + 0.3, 0.6); put(sfx, rezo_(D), a, 0.5)
            continue
        # ---- Leyendas · 9 (El Sombrerón) ----  cuarto colonial de noche: grillos, la vela, una guitarra que rasguea sola (cuerdas pulsadas),
        #      trenzas que se tejen (roce de pelo). Un solo golpe (la voz del Sombrerón); nada de golpes repetidos
        if os.environ.get("EP") == "leyenda9":
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 18 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.7 * T(d)) > -0.2) * 0.035
            def cuerda_(f, d=1.6):                          # cuerda de guitarra pulsada (Karplus-Strong)
                N = int(SR / f); buf = rng.uniform(-1, 1, N); out = np.zeros(int(SR * d))
                for i in range(len(out)):
                    out[i] = buf[i % N]; buf[i % N] = 0.497 * (buf[i % N] + buf[(i + 1) % N])
                return out * 0.3
            def rasgueo_(fs=(82.4, 110, 146.8, 196, 246.9, 329.6), d=1.6, sep=0.025):
                x = np.zeros(int(SR * (d + sep * len(fs))))
                for j, f in enumerate(fs):
                    y = cuerda_(f, d); i0 = int(SR * j * sep); x[i0:i0 + len(y)] += y
                return x * 0.5
            def serenata_(d, a0, vol=0.6):                  # unas notas de serenata, lentas y desafinadas
                for j, f in enumerate([196, 246.9, 293.7, 246.9, 220, 185, 196]):
                    if j * 0.55 > d - 0.3: break
                    put(sfx, cuerda_(f * (1 + 0.012 * rng.normal()), 1.2), a0 + j * 0.55, vol)
            roce_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 2500, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.2 * T(d)) ** 2) * 0.05
            if n not in ("final", "trenzas", "giro"): put(sfx, grillos_(D), a, 0.8 if n != "noche" else 0.3)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, roce_(D), a, 0.9); serenata_(D - 0.5, a + 0.6, 0.35)
            if n == "antigua": put(sfx, rasgueo_(), a + 0.3, 0.45); serenata_(D - 1.0, a + 1.4, 0.3)
            if n == "trenzas": put(sfx, susurro(1.4), a + D * 0.45, 0.4); put(sfx, violines(1.4), a + D * 0.7, 0.4)
            if n == "tijeras": put(sfx, roce_(0.5), a + 0.2, 0.6); put(sfx, caida(1.8), a + D * 0.5, 0.35)
            if n == "noche":
                put(sfx, rasgueo_(), a + 0.15, 0.7); put(sfx, roce_(D), a, 0.9)
                put(sfx, inverso(1.0), a + D * 0.3, 0.4)
                put(sfx, impact(), a + D * 0.42, 1.0); put(sfx, rasgueo_((82.4, 87.3, 116.5, 155.6), 1.4), a + D * 0.43, 0.8); put(sfx, coro(1.6), a + D * 0.5, 0.45)
            if n == "giro": put(sfx, caida(1.8), a + 0.2, 0.4); put(sfx, susurro(1.4), a + D * 0.55, 0.45); put(sfx, sting(1.2) * 0.6, a + D * 0.74, 0.7)
            if n == "final": put(sfx, rasgueo_(), a + 0.3, 0.5); put(sfx, coro(1.6), a + 0.6, 0.35)
            continue
        # ---- En este pueblo… · 11 (Los espejos tapados) ----  sin música y al atardecer: viento suave, grillos lejanos, una campana
        #      lejana en la calle, el "pop" de número del juego, el "tin" del reloj del juego, el roce de la sábana al caer o al tapar,
        #      golpecitos en el vidrio del espejo y un solo golpe (el giro); nada repetido de fondo
        if os.environ.get("EP") == "pueblo11":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * T(d))) * 0.07
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 22 * T(d)) > 0.3) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * T(d)) ** 2) * 0.03
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            def tin_():
                xs = []
                for f, d in ((1567.98, 0.07), (2093.0, 0.22)):
                    tt = T(d); xs.append(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 14) * 0.25)
                return np.concatenate(xs)
            def cristal_():                                                                           # "ting" del espejo del juego
                tt = T(0.9); return sum(np.sin(2 * np.pi * f * tt) for f in (2637, 3520, 4186)) * np.exp(-tt * 6) * 0.06
            tela_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 1200, 6000) * np.sin(np.pi * T(d) / d) ** 0.7 * 0.08
            def toc_(n=3):                                                                            # palmas en el vidrio
                x = np.zeros(int(SR * (0.2 * n + 0.1)))
                for j in range(n):
                    i0 = int(SR * 0.18 * j); tt = T(0.05); y = bp(rng.normal(0, 1, len(tt)), 900, 3500) * np.exp(-tt * 90) * 0.5
                    x[i0:i0 + len(y)] += y
                return x
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n not in ("uno", "final")
            if n != "final": put(sfx, viento_(D), a, 0.3 if dentro else 0.8)
            if n not in ("final", "razon"): put(sfx, grillos_(D), a, 0.3 if dentro else 0.7)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, toc_(2), a + 1.0, 0.35); put(sfx, cristal_(), a + 0.1, 0.6)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno": put(sfx, tin_(), a + 0.9, 0.6); put(sfx, campana(2.4), a + 1.5, 0.25)
            if n == "dos" and len(fr_) > 2:
                put(sfx, tela_(1.2), a + fr_[1], 0.7); put(sfx, susurro(1.2), a + fr_[2] - 0.2, 0.35); put(sfx, pop_(False), a + fr_[2] + 0.3, 0.45)
            if n == "verde" and len(fr_) > 1: put(sfx, cristal_(), a + 0.2, 0.5); put(sfx, toc_(3), a + fr_[1] + 0.3, 0.45); put(sfx, sting(1.4) * 0.5, a + fr_[1] - 0.1, 0.6)
            if n == "tres" and len(fr_) > 2:
                put(sfx, susurro(1.4), a + fr_[1] + 0.8, 0.45); put(sfx, tela_(1.0), a + fr_[2] - 0.2, 0.7); put(sfx, glitch(0.3), a + fr_[2], 0.2)
            if n == "tarde": put(sfx, tela_(1.4), a + 1.2, 0.8); put(sfx, cristal_(), a + 2.6, 0.5)
            if n == "giro" and len(fr_) > 3:
                put(sfx, toc_(3), a + fr_[2], 0.6); put(sfx, toc_(4), a + fr_[3] + 0.2, 0.8)
            if n == "razon":
                put(sfx, tela_(1.2), a + 0.4, 0.8)
                tn = (fr_[2] if len(fr_) > 2 else 4.5) + 0.2
                put(sfx, toc_(3), a + 1.8, 0.3); put(sfx, caida(1.8), a + tn - 1.8, 0.3); put(sfx, susurro(1.4), a + tn - 0.8, 0.5)
                put(sfx, impact(), a + tn, 0.8); put(sfx, sting(1.4) * 0.7, a + tn, 0.8)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.5)
            continue
        # ---- En este pueblo… · 10 (La mamá de la ventana) ----  sin música y de día, a la hora de la siesta: viento suave, cigarras
        #      (siseo propio), la respiración lenta de mamá dormida, el "pop" de número del juego, un "tin" de reloj del juego, unos
        #      golpecitos en el vidrio, el roce de la cortina y un solo golpe (el giro); nada repetido de fondo
        if os.environ.get("EP") == "pueblo10":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * T(d))) * 0.07
            cigarras_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 5200, 7200) * (0.55 + 0.45 * np.sin(2 * np.pi * 38 * T(d))) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * T(d))) * 0.035
            def respira_(d):                                                                          # respiración lenta de alguien dormido
                tt = T(d); env = np.clip(np.sin(2 * np.pi * tt / 3.2), 0, None) ** 2
                return bp(rng.normal(0, 1, len(tt)), 300, 1400) * env * 0.05
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            def tin_():                                                                               # reloj del juego: dos notas agudas
                xs = []
                for f, d in ((1567.98, 0.07), (2093.0, 0.22)):
                    tt = T(d); xs.append(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 14) * 0.25)
                return np.concatenate(xs)
            roce_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 1500, 5000) * np.sin(np.pi * T(d) / d) * 0.06
            def toc_(n=3):                                                                            # palmas/nudillos en el vidrio
                x = np.zeros(int(SR * (0.2 * n + 0.1)))
                for j in range(n):
                    i0 = int(SR * 0.18 * j); tt = T(0.05); y = bp(rng.normal(0, 1, len(tt)), 900, 3500) * np.exp(-tt * 90) * 0.5
                    x[i0:i0 + len(y)] += y
                return x
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n in ("arranque", "siesta", "giro", "razon")
            if n != "final": put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if n not in ("final", "razon"): put(sfx, cigarras_(D), a, 0.35 if dentro else 0.8)
            if n in ("arranque", "siesta", "giro"): put(sfx, respira_(D), a, 0.7)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, toc_(2), a + 1.2, 0.35)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno": put(sfx, tin_(), a + 0.45, 0.6)
            if n == "dos" and len(fr_) > 2: put(sfx, susurro(1.2), a + fr_[2] - 0.1, 0.35); put(sfx, pop_(False), a + fr_[2] + 0.3, 0.45)
            if n == "amarilla" and len(fr_) > 2:
                put(sfx, roce_(0.6), a + fr_[1], 0.4); put(sfx, sting(1.4) * 0.5, a + fr_[2] - 0.1, 0.6)
            if n == "tres" and len(fr_) > 3:
                put(sfx, toc_(2), a + fr_[1] + 0.3, 0.4); put(sfx, susurro(1.4), a + fr_[2] - 0.1, 0.45)
                put(sfx, roce_(0.6), a + fr_[2], 0.6); put(sfx, glitch(0.3), a + fr_[3], 0.2)
            if n == "siesta" and len(fr_) > 1: put(sfx, tin_(), a + fr_[1] - 0.2, 0.6)
            if n == "giro" and len(fr_) > 2:
                put(sfx, toc_(3), a + fr_[1], 0.6); put(sfx, toc_(4), a + fr_[2] + 0.2, 0.8)
            if n == "razon":
                put(sfx, roce_(1.0), a + 0.4, 0.8)
                tn = (fr_[2] if len(fr_) > 2 else 4.7) + 0.3
                put(sfx, caida(1.8), a + tn - 1.8, 0.3); put(sfx, susurro(1.4), a + tn - 0.8, 0.5)
                put(sfx, impact(), a + tn, 0.8); put(sfx, sting(1.4) * 0.7, a + tn, 0.8)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.5)
            continue
        # ---- En este pueblo… · 9 (La sombra del mediodía) ----  sin música y de día: viento suave, pájaros (pitidos propios), dos campanadas
        #      lejanas a las doce, cortinas que se cierran (roce), el "pop" de número del juego, tres toquecitos en el vidrio y un solo golpe (el giro)
        if os.environ.get("EP") == "pueblo9":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * T(d))) * 0.08
            def pajaros_(d):
                x = np.zeros(int(SR * d)); r_ = np.random.default_rng(int(d * 100) + 9)
                for _ in range(max(1, int(d * 1.3))):
                    i0 = int(r_.uniform(0, max(0.01, d - 0.4)) * SR); f0 = r_.uniform(2600, 3800)
                    for j in range(r_.integers(2, 4)):
                        tt = T(0.07); f = f0 + 900 * tt / 0.07 * (1 if j % 2 == 0 else -1)
                        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.07) * 0.05
                        k0 = i0 + int(j * 0.1 * SR); x[k0:k0 + len(y)] += y[:max(0, len(x) - k0)]
                return x
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            roce_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 1500, 5000) * np.sin(np.pi * T(d) / d) * 0.06
            def toc_():                                                                               # nudillos en el vidrio: tres toquecitos
                x = np.zeros(int(SR * 0.6))
                for i0 in (0, int(SR * 0.18), int(SR * 0.36)):
                    tt = T(0.05); y = bp(rng.normal(0, 1, len(tt)), 900, 3500) * np.exp(-tt * 90) * 0.5
                    x[i0:i0 + len(y)] += y
                return x
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n in ("giro", "razon")
            if n != "final": put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if n not in ("final", "razon", "verde"): put(sfx, pajaros_(D), a, 0.25 if dentro else 0.6)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno": put(sfx, campana(2.4), a + 0.4, 0.4); put(sfx, campana(2.4), a + 1.6, 0.3)
            if n == "dos":
                for j in range(4): put(sfx, roce_(0.5), a + D * (0.3 + 0.15 * j), 0.45)
            if n == "verde":
                put(sfx, viento_(D), a, 0.5)
                if len(fr_) > 1: put(sfx, sting(1.4) * 0.5, a + fr_[1] - 0.1, 0.55)
            if n == "tres" and len(fr_) > 1:
                put(sfx, inverso(1.0), a + fr_[0] + 0.9, 0.35); put(sfx, susurro(1.4), a + fr_[1] - 0.1, 0.45); put(sfx, glitch(0.3), a + fr_[1], 0.2)
            if n == "mercado":
                for j in range(3): put(sfx, roce_(0.5), a + D * (0.5 + 0.12 * j), 0.4)
                if len(fr_) > 1: put(sfx, pop_(False), a + fr_[1] + 0.3, 0.5)
            if n == "giro":
                put(sfx, toc_(), a + 0.3, 0.7)
                if len(fr_) > 1: put(sfx, toc_(), a + fr_[1] + 1.3, 0.5)
            if n == "razon":
                tn = (fr_[2] if len(fr_) > 2 else 3.0) + 0.9
                put(sfx, caida(1.8), a + tn - 1.8, 0.35); put(sfx, susurro(1.4), a + tn - 0.8, 0.6)
                put(sfx, impact(), a + tn, 0.8); put(sfx, sting(1.4) * 0.7, a + tn, 0.8)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.5)
            continue
        # ---- En este pueblo… · 8 (Las fotos de grupo) ----  sin música: viento, grillos, campana lejana, el obturador y la carga del
        #      flash de una cámara inventada, el "¡hola!" del juego (dos notas propias), un aliento y un solo golpe (el giro); nada repetido
        if os.environ.get("EP") == "pueblo8":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4300, 5300) * (np.sin(2 * np.pi * 17 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.3) * 0.04
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            def click_():                                                                             # obturador: dos chasquidos secos
                x = np.zeros(int(SR * 0.16))
                for i0 in (0, int(SR * 0.07)):
                    tt = T(0.03); y = hp(rng.normal(0, 1, len(tt)), 2500) * np.exp(-tt * 180) * 0.5
                    x[i0:i0 + len(y)] += y
                return x
            def carga_(d=0.7):                                                                        # carga del flash: pitido que sube, suave
                tt = T(d); f = 1800 + 3200 * tt / d
                return np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / d) * 0.05
            def hola_():
                xs = []
                for f, d in ((783.99, 0.08), (1046.5, 0.2)):
                    tt = T(d); xs.append((np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * 3 * f * tt)) * np.exp(-tt * 10) * 0.3)
                return np.concatenate(xs)
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n in ("cocina", "giro", "razon")
            if n not in ("final", "foto"): put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if not dentro and n not in ("final", "foto"): put(sfx, grillos_(D), a, 0.9)
            if n == "arranque":
                put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7)
                b = fr_[1] if len(fr_) > 1 else 2.9
                put(sfx, carga_(), a + b + 0.2, 0.6); put(sfx, click_(), a + b + 0.9, 0.7)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno":
                b = fr_[1] if len(fr_) > 1 else 0.9
                put(sfx, carga_(), a + b + 1.4, 0.6); put(sfx, click_(), a + b + 2.1, 0.7); put(sfx, whoosh(0.45), a + b + 1.45, 0.3)
            if n == "foto":
                put(sfx, viento_(D), a, 0.4); put(sfx, campana(2.4), a + 0.2, 0.3)
                if len(fr_) > 1: put(sfx, sting(1.4) * 0.5, a + fr_[1] + 1.2, 0.6)
            if n == "dos" and len(fr_) > 3:
                put(sfx, hola_(), a + fr_[2] + 0.1, 0.6); put(sfx, pop_(False), a + fr_[3] + 0.4, 0.5)
                put(sfx, susurro(1.2), a + fr_[3] + 0.2, 0.3)
            if n == "tres" and len(fr_) > 2:
                put(sfx, click_(), a + fr_[1] - 0.1, 0.5); put(sfx, susurro(1.4), a + fr_[2] - 0.1, 0.45); put(sfx, violines(1.4), a + fr_[2] + 0.2, 0.3)
            if n == "cocina":
                b = fr_[1] if len(fr_) > 1 else 2.9
                put(sfx, carga_(1.0), a + b - 0.8, 0.7); put(sfx, click_(), a + b + 0.2, 0.8); put(sfx, glitch(0.3), a + b + 0.2, 0.25)
            if n == "giro":
                put(sfx, caida(1.8), a + 0.2, 0.3)
                if len(fr_) > 1: put(sfx, susurro(1.4), a + fr_[1] - 0.2, 0.35)
            if n == "razon":
                tn = (fr_[2] if len(fr_) > 2 else 3.6) + 0.45
                put(sfx, susurro(1.4), a + tn - 0.9, 0.6); put(sfx, susurro(1.4), a + tn - 0.2, 0.7)
                put(sfx, impact(), a + tn, 0.8); put(sfx, sting(1.4) * 0.7, a + tn, 0.8)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.5)
            continue
        # ---- En este pueblo… · 7 (El pozo) ----  sin música: viento, grillos, campana lejana, agua del pozo, gotas, el "+1" de moneda
        #      del juego (dos notas inventadas) y un solo golpe (el giro); nada de golpes repetidos
        if os.environ.get("EP") == "pueblo7":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4300, 5300) * (np.sin(2 * np.pi * 17 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.3) * 0.04
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            def moneda_(grave=False):                                                                 # "+1" de moneda del juego: dos notas brillantes
                xs = []
                for f, d in (((987.8, 0.07), (1318.5, 0.22)) if not grave else ((659.3, 0.08), (622.3, 0.3))):
                    tt = T(d); xs.append((np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 12) * 0.32)
                return np.concatenate(xs)
            def plof_():                                                                              # moneda que cae al agua, suave
                tt = T(0.35); f = 900 * np.exp(-tt * 9) + 300
                return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14) * 0.25 + bp(rng.normal(0, 1, len(tt)), 600, 3000) * np.exp(-tt * 20) * 0.15)
            def gotas_(d, cada=0.55):
                x = np.zeros(int(SR * (d + 0.3))); j = 0
                while j * cada < d:
                    tt = T(0.12); f = 1400 + 500 * ((j * 7) % 3)
                    y = np.sin(2 * np.pi * (f + 2500 * tt) * tt) * np.exp(-tt * 40) * 0.18
                    i0 = int(SR * (j * cada + 0.13 * (j % 2))); x[i0:i0 + len(y)] += y[: len(x) - i0]; j += 1
                return x
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n in ("casa", "manana", "giro", "tres")
            if n != "final": put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if not dentro and n != "final": put(sfx, grillos_(D), a, 0.9)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, gotas_(D), a + 0.3, 0.6); put(sfx, moneda_(True), a + 0.4, 0.5)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno":
                b0 = fr_[1] if len(fr_) > 1 else 0.9
                for j in range(4):
                    tt = b0 + 0.6 + j * 0.62 + 0.55
                    put(sfx, plof_(), a + tt, 0.5); put(sfx, moneda_(), a + tt + 0.03, 0.5)
            if n == "dos":
                put(sfx, gotas_(D * 0.6, 0.45), a + 0.4, 0.5)
                if len(fr_) > 2: put(sfx, moneda_(True), a + fr_[2] - 0.3, 0.55); put(sfx, susurro(1.2), a + fr_[2] + 0.2, 0.3)
            if n == "casa":
                ta = (fr_[-1] if len(fr_) > 2 else 3.4) + 0.3
                put(sfx, campana(2.4), a + 0.2, 0.25); put(sfx, sting(1.4) * 0.6, a + ta, 0.7); put(sfx, gotas_(max(0.3, D - ta), 0.4), a + ta + 0.1, 0.6)
            if n == "tres":
                put(sfx, gotas_(D, 0.7), a + 0.2, 0.45)
                if len(fr_) > 2: put(sfx, moneda_(True), a + fr_[1] + 0.6, 0.55); put(sfx, susurro(1.4), a + fr_[2], 0.35)
            if n == "manana":
                if len(fr_) > 1: put(sfx, moneda_(True), a + fr_[-1] - 0.05, 0.55)
            if n == "giro":
                tm = (fr_[-1] if len(fr_) > 2 else 2.65) + 0.75
                put(sfx, gotas_(D, 0.5), a + 0.1, 0.6)
                put(sfx, impact(), a + tm, 0.8); put(sfx, sting(1.4) * 0.7, a + tm, 0.8)
            if n == "razon":
                for j in range(7): put(sfx, moneda_(j % 2 == 1), a + 0.3 + j * 0.45 + 0.5, 0.35)
                tg = (fr_[-1] if len(fr_) > 2 else 4.4) + 0.5
                put(sfx, coro(1.6), a + tg, 0.4)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.5)
            continue
        # ---- En este pueblo… · 6 (No se saluda a los que llegan de noche) ----  sin música: viento entre pinos, grillos, campana lejana,
        #      pasos en la grava (suaves, agudos), el "¡hola!" del juego (dos notas inventadas) y un solo golpe (el giro)
        if os.environ.get("EP") == "pueblo6":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4300, 5300) * (np.sin(2 * np.pi * 17 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.3) * 0.04
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            def hola_(grave=False):                                                                   # emote "¡hola!" del juego: dos notas que suben
                xs = []
                for f in ((523.3, 784.0) if not grave else (392.0, 370.0)):
                    tt = T(0.14); xs.append(np.sin(2 * np.pi * f * tt) * (1 + 0.3 * np.sin(2 * np.pi * 6 * tt)) * np.exp(-tt * 9) * 0.35)
                return np.concatenate(xs)
            def pasos_(d, cada=0.5):                                                                  # crujido de grava, suave
                x = np.zeros(int(SR * (d + 0.2))); j = 0
                while j * cada < d:
                    y = bp(rng.normal(0, 1, int(SR * 0.09)), 1800, 6000) * np.exp(-T(0.09) * 35) * 0.18
                    i0 = int(SR * j * cada); x[i0:i0 + len(y)] += y[: len(x) - i0]; j += 1
                return x
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n in ("pozo", "noche", "giro")
            if n != "final": put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if not dentro and n != "final": put(sfx, grillos_(D), a, 0.9)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, hola_(True), a + 0.3, 0.5)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno":
                ts = fr_[-1] if len(fr_) > 2 else 3.3
                put(sfx, pasos_(ts), a + 0.2, 0.7); put(sfx, hola_(True), a + ts + 0.05, 0.6)
            if n == "dos":
                tv = fr_[-1] - 0.1 if len(fr_) > 2 else 2.0
                put(sfx, hola_(), a + 0.5, 0.6); put(sfx, pasos_(max(0.3, D - tv), 0.36), a + tv, 0.8); put(sfx, susurro(1.2), a + tv + 0.4, 0.3)
            if n == "pozo":
                if len(fr_) > 2: put(sfx, campana(2.4), a + fr_[1], 0.3); put(sfx, pop_(False), a + fr_[2] + 0.35, 0.6); put(sfx, susurro(1.2), a + fr_[2] + 0.4, 0.35)
            if n == "tres": put(sfx, campana(2.4), a + 0.3, 0.3); put(sfx, susurro(1.4), a + D * 0.6, 0.35)
            if n == "noche":
                if len(fr_) > 2: put(sfx, hola_(True), a + fr_[-1] - 0.1, 0.55)
            if n == "giro":
                tm = fr_[-1] + 0.15 if len(fr_) > 2 else 2.5
                put(sfx, impact(), a + tm, 0.8); put(sfx, sting(1.4) * 0.7, a + tm, 0.8); put(sfx, hola_(True), a + tm + 0.15, 0.6)
            if n == "razon":
                t0 = fr_[-1] - 0.2 if len(fr_) > 2 else 2.8
                for j in range(6): put(sfx, hola_(j % 2 == 1), a + t0 + j * 0.13, 0.35)
                put(sfx, coro(1.6), a + D * 0.5, 0.35)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.5)
            continue
        # ---- En este pueblo… · 5 (Los perros no ladran) ----  sin música: viento, grillos, campana lejana, ladridos de juego
        #      (inventados, sintetizados), puerta, y sonidos de juego. Un solo golpe (el giro); nada de golpes repetidos
        if os.environ.get("EP") == "pueblo5":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4300, 5300) * (np.sin(2 * np.pi * 17 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.3) * 0.04
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            def guau_(f0=420, d=0.22):                                                                   # ladrido corto (sintético, de juego)
                tt = T(d); f = f0 * (1 + 0.6 * np.exp(-tt * 18)) * (1 - 0.25 * tt / d)
                x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + rng.normal(0, 1, len(tt)) * 0.35
                return bp(x, 300, 2600) * np.minimum(1, tt * 120) * np.exp(-tt * 9) * 0.5
            def ladridos_(d, f0=420, cada=0.39, vol=1.0, a0=0.0):
                x = np.zeros(int(SR * (d + 0.4))); j = 0
                while j * cada < d:
                    y = guau_(f0 * (1 + 0.04 * rng.normal())); i0 = int(SR * j * cada); x[i0:i0 + len(y)] += y[: len(x) - i0] * vol; j += 1
                return x
            def puerta_(d=1.0):
                tt = T(d); f = 300 + 180 * np.sin(np.pi * tt / d) + 25 * np.sin(2 * np.pi * 21 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.4 * rng.normal(0, 1, len(tt))), 250, 2500) * np.sin(np.pi * tt / d) * 0.14
            apaga_ = lambda: bp(rng.normal(0, 1, int(SR * 0.05)), 1500, 5000) * np.exp(-T(0.05) * 60) * 0.25   # clic de interruptor
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n in ("noche", "giro")
            if n != "final": put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if not dentro and n not in ("final", "uno"): put(sfx, grillos_(D), a, 0.9)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, ladridos_(min(D, 2.4), 470), a + 0.05, 0.5)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno": put(sfx, grillos_(D), a, 0.4); put(sfx, susurro(1.4), a + D * 0.6, 0.3)
            if n == "dos":
                put(sfx, ladridos_(D - 0.3, 380, 0.42), a + 0.2, 0.55)
                for j in range(12): put(sfx, apaga_(), a + D * 0.35 + j * 0.16, 0.6)
            if n == "abuela":
                if len(fr_) > 1: put(sfx, puerta_(0.9), a + fr_[1], 0.6)
                if len(fr_) > 3: put(sfx, campana(2.4), a + fr_[2], 0.35); put(sfx, pop_(False), a + fr_[3] + 0.1, 0.6); put(sfx, susurro(1.2), a + fr_[3] + 0.1, 0.35)
            if n == "tres":
                t0 = (fr_[1] + 1.0) if len(fr_) > 1 else 1.9
                put(sfx, ladridos_(max(0.3, D - t0), 440), a + t0, 0.5)
            if n == "noche":
                put(sfx, ladridos_(fr_[1] - 0.3 if len(fr_) > 1 else 1.3, 440), a + 0.15, 0.45)
            if n == "giro":
                tg = fr_[1] + 0.6 if len(fr_) > 1 else 1.7
                tm = fr_[-1] + 0.2 if len(fr_) > 2 else 2.6
                put(sfx, ladridos_(max(0.3, tg - 0.1), 440), a + 0.05, 0.35)
                put(sfx, impact(), a + tm, 0.8); put(sfx, sting(1.4) * 0.7, a + tm, 0.8); put(sfx, ladridos_(max(0.3, D - tm - 0.2), 400), a + tm, 0.55)
            if n == "razon":
                for j, f0 in enumerate((360, 430, 500, 390)): put(sfx, ladridos_(D - 0.4, f0, 0.37 + 0.05 * j), a + 0.1 + 0.11 * j, 0.25)
                put(sfx, coro(1.6), a + D * 0.5, 0.4)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.5)
            continue
        # ---- En este pueblo… · 4 (El censo) ----  sin música: viento, grillos, campana lejana, lápiz, hoja, puerta que se cierra
        #      y sonidos de juego inventados. Un solo golpe (el giro); nada de golpes repetidos
        if os.environ.get("EP") == "pueblo4":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4300, 5300) * (np.sin(2 * np.pi * 17 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.3) * 0.04
            notif_ = lambda: sum(np.pad(np.sin(2 * np.pi * f * T(0.35)) * np.exp(-T(0.35) * 12) * 0.35, (int(SR * k_ * 0.07), int(SR * 0.5)))[:int(SR * 0.5)] for k_, f in enumerate((1567.98, 2093.0)))
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            tic_ = lambda f=1046.5: np.sin(2 * np.pi * f * T(0.12)) * np.exp(-T(0.12) * 30) * 0.3          # "tic" de conteo (juego)
            def lapiz_(d=0.7):                                                                            # lápiz que raya el papel
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 2500, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)) * np.sin(np.pi * tt / d) * 0.12
            def papel_(d=0.35):
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 800, 4000) * np.exp(-tt * 9) * 0.15
            def puerta_(d=1.0):                                                                           # chirrido de bisagra + cierre suave
                tt = T(d); f = 300 + 180 * np.sin(np.pi * tt / d) + 25 * np.sin(2 * np.pi * 21 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.4 * rng.normal(0, 1, len(tt))), 250, 2500) * np.sin(np.pi * tt / d) * 0.14
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n in ("cena", "giro")
            if n != "final": put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if not dentro and n != "final": put(sfx, grillos_(D), a, 0.9)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, campana(2.4), a + 1.2, 0.35)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno":
                put(sfx, puerta_(0.9), a + 0.6, 0.6)
                t0 = fr_[2] if len(fr_) > 2 else 2.4
                for j in range(3): put(sfx, tic_(1046.5 * 2 ** (j * 2 / 12)), a + t0 + 0.35 + j * 0.45, 0.7)
            if n == "dos":
                if len(fr_) > 1: put(sfx, papel_(), a + fr_[1] - 0.1, 0.8); put(sfx, notif_(), a + fr_[1] + 0.2, 0.5)
                if len(fr_) > 3: put(sfx, lapiz_(), a + fr_[3], 0.8)
                put(sfx, puerta_(0.7), a + D - 0.8, 0.7)
            if n == "pozo":
                if len(fr_) > 1: put(sfx, papel_(), a + fr_[1] - 0.1, 0.8)
                if len(fr_) > 2: put(sfx, lapiz_(0.4), a + fr_[2] + 0.35, 1.0); put(sfx, pop_(False), a + fr_[2] + 0.4, 0.6); put(sfx, susurro(1.2), a + fr_[2] + 0.4, 0.35)
            if n == "tres": put(sfx, susurro(1.4), a + D * 0.4, 0.3)
            if n == "cena":
                t0 = fr_[1] if len(fr_) > 1 else 1.9
                for j in range(3): put(sfx, tic_(1046.5 * 2 ** (j * 2 / 12)), a + t0 + 0.05 + j * 0.45, 0.6)
                if len(fr_) > 2: put(sfx, tic_(1046.5 * 2 ** (7 / 12)), a + fr_[2] + 0.05, 0.7)
            if n == "giro":
                tm = fr_[1] if len(fr_) > 1 else 1.7
                put(sfx, susurro(1.2), a + 0.8, 0.3); put(sfx, impact(), a + tm, 0.8); put(sfx, sting(1.4) * 0.7, a + tm, 0.8)
                put(sfx, papel_(), a + tm + 1.0, 0.7); put(sfx, notif_(), a + tm + 1.5, 0.5)
            if n == "razon": put(sfx, coro(1.6), a + 0.3, 0.45); put(sfx, campana(2.4), a + D * 0.6, 0.3)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.5)
            continue
        # ---- En este pueblo… · 3 (Las campanas de las 3:07) ----  sin música: viento, grillos, campanadas lejanas (3 + la cuarta),
        #      campanita de la cosa alta y sonidos de juego inventados. Un solo golpe (el giro); nada de golpes repetidos
        if os.environ.get("EP") == "pueblo3":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4300, 5300) * (np.sin(2 * np.pi * 17 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.3) * 0.04
            def campanita_(d=0.9, f0=2200.0):              # campanita de mano (aguda, metálica, se apaga)
                tt = T(d); return sum(np.sin(2 * np.pi * f0 * r * tt) * g for r, g in ((1, 1), (2.76, 0.5), (5.4, 0.25))) * np.exp(-tt * 6) * 0.1
            def chirrido_(d=0.9):
                tt = T(d); f = 380 + 260 * np.sin(np.pi * tt / d) + 30 * np.sin(2 * np.pi * 23 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.5 * rng.normal(0, 1, len(tt))), 300, 3000) * np.sin(np.pi * tt / d) * 0.18
            notif_ = lambda: sum(np.pad(np.sin(2 * np.pi * f * T(0.35)) * np.exp(-T(0.35) * 12) * 0.35, (int(SR * k_ * 0.07), int(SR * 0.5)))[:int(SR * 0.5)] for k_, f in enumerate((1567.98, 2093.0)))
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            apaga_ = lambda: np.sin(2 * np.pi * 520 * T(0.07)) * np.exp(-T(0.07) * 40) * 0.12          # "clic" de luz que se apaga (juego)
            try: fr_ = [f["start"] + 0.12 for f in json.load(open(os.path.join(voz, "tiempos.json"), encoding="utf-8"))[s.get("voz", k)]["frases"]]
            except Exception: fr_ = []
            dentro = n in ("noche", "giro", "campanas", "tucampana")
            if n != "final": put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if not dentro and n not in ("final", "tres"): put(sfx, grillos_(D), a, 0.9)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, campana(2.4), a + 0.6, 0.5); put(sfx, campanita_(), a + 2.5, 0.5)
            if n in ("uno", "dos", "tres"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno":
                put(sfx, notif_(), a + 0.15, 0.6)
                for j in range(12): put(sfx, apaga_(), a + 0.95 + j * 0.28, 0.7)
            if n == "torre": put(sfx, chirrido_(1.2), a + 0.3, 0.35); put(sfx, campana(2.4), a + D * 0.45, 0.6)
            if n == "dos":
                t0 = fr_[1] if len(fr_) > 1 else 0.95
                for j in range(3): put(sfx, campana(2.4), a + t0 + 0.25 + j * 0.55, 0.7)
                if len(fr_) > 2: put(sfx, violines(1.4), a + fr_[2] + 0.4, 0.5)
            if n == "cuarta":
                for j in range(int(D / 1.1)): put(sfx, campanita_(), a + 0.3 + j * 1.1, 0.5 + 0.12 * j)
            if n == "tres": put(sfx, chirrido_(1.0), a + 0.4, 0.5); put(sfx, notif_(), a + D * 0.55, 0.6)
            if n == "campanas": put(sfx, susurro(1.4), a + 0.3, 0.3); put(sfx, campana(2.4), a + D * 0.48, 0.5); put(sfx, notif_(), a + D * 0.5, 0.5)
            if n == "noche":
                put(sfx, notif_(), a + 0.15, 0.5)
                for x in fr_[2:5]: put(sfx, campana(2.4), a + x, 0.5)
            if n == "giro":
                c4 = fr_[1] if len(fr_) > 1 else 3.85
                put(sfx, susurro(1.4), a + c4 - 1.2, 0.4); put(sfx, campanita_(1.2, 1800.0), a + c4, 0.8)
                put(sfx, impact(), a + c4, 0.9); put(sfx, sting(1.4) * 0.7, a + c4, 0.8)
            if n == "razon": put(sfx, coro(1.6), a + 0.3, 0.5)
            if n == "tucampana": put(sfx, campanita_(1.5, 1500.0), a + D * 0.4, 0.5); put(sfx, notif_(), a + D * 0.45, 0.5)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.6)
            continue
        # ---- En este pueblo… · 2 (El plato de más) ----  sin música: viento, grillos, campanas lejanas, sillas que se arrastran,
        #      cubiertos y sonidos de juego inventados. Un solo golpe (el giro); nada de golpes repetidos
        if os.environ.get("EP") == "pueblo2":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4300, 5300) * (np.sin(2 * np.pi * 17 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.3) * 0.04
            def chirrido_(d=0.9):
                tt = T(d); f = 380 + 260 * np.sin(np.pi * tt / d) + 30 * np.sin(2 * np.pi * 23 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.5 * rng.normal(0, 1, len(tt))), 300, 3000) * np.sin(np.pi * tt / d) * 0.18
            def arrastre_(d=1.0):                          # silla de madera que se arrastra por el suelo
                tt = T(d); x = bp(rng.normal(0, 1, len(tt)), 500, 2600) * (0.55 + 0.45 * np.sin(2 * np.pi * 31 * tt) ** 2)
                return x * np.sin(np.pi * tt / d) ** 0.6 * 0.3
            tin_ = lambda f: np.sin(2 * np.pi * f * T(0.4)) * np.exp(-T(0.4) * 18) * 0.12          # cubierto contra el plato
            grava_ = lambda: bp(rng.normal(0, 1, int(SR * 0.12)), 1800, 6000) * np.exp(-T(0.12) * 30) * 0.25
            pasos_ = lambda n, a0, dt=0.55: [put(sfx, grava_(), a0 + i * dt + rng.uniform(-0.05, 0.05), 0.5) for i in range(n)]
            notif_ = lambda: sum(np.pad(np.sin(2 * np.pi * f * T(0.35)) * np.exp(-T(0.35) * 12) * 0.35, (int(SR * k_ * 0.07), int(SR * 0.5)))[:int(SR * 0.5)] for k_, f in enumerate((1567.98, 2093.0)))
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            dentro = n in ("arranque", "uno", "manana", "cuatro", "nochebuena", "giro")
            if n != "final": put(sfx, viento_(D), a, 0.35 if dentro else 0.8)
            if not dentro and n not in ("final", "sillas", "tusilla"): put(sfx, grillos_(D), a, 0.9)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, notif_(), a + 0.1, 0.8); put(sfx, campana(2.4), a + 1.2, 0.4)
            if n == "llegas": pasos_(5, a + 0.1); put(sfx, pop_(), a + 0.12, 0.8); put(sfx, notif_(), a + D * 0.6, 0.8)
            if n in ("uno", "dos", "tres", "cuatro"): put(sfx, pop_(), a + 0.05, 0.6)
            if n == "uno":
                for i, f in enumerate((2400, 3100, 2700, 3500)): put(sfx, tin_(f), a + 0.6 + i * 1.1 + rng.uniform(0, 0.3), 0.8)
            if n == "manana": put(sfx, notif_(), a + 0.15, 0.6); put(sfx, susurro(1.4), a + D * 0.5, 0.3)
            if n == "dos":
                for i in range(3): put(sfx, campana(2.4), a + 0.3 + i * 1.5, 0.8)
            if n == "tres": put(sfx, chirrido_(1.0), a + D * 0.35, 0.5); put(sfx, susurro(1.4), a + D * 0.6, 0.35)
            if n == "sillas": put(sfx, arrastre_(D * 0.6), a + 0.2, 0.8); put(sfx, notif_(), a + D * 0.45, 0.6)
            if n == "cuatro": put(sfx, arrastre_(1.2), a + D * 0.35, 1.0); put(sfx, violines(1.4), a + D * 0.62, 0.6)
            if n == "nochebuena": put(sfx, notif_(), a + 0.15, 0.6); put(sfx, tin_(2600), a + D * 0.5, 0.8)
            if n == "giro":
                put(sfx, campana(2.4), a + 0.1, 0.7); put(sfx, arrastre_(1.0), a + D * 0.3, 1.0)
                put(sfx, impact(), a + D * 0.55, 0.9); put(sfx, sting(1.4) * 0.7, a + D * 0.55, 0.8)
            if n == "razon": put(sfx, coro(1.6), a + 0.3, 0.5)
            if n == "tusilla": pasos_(int(D / 0.6), a + 0.1, 0.6); put(sfx, arrastre_(D * 0.85), a + 0.1, 0.7); put(sfx, caida(1.8), a + D * 0.8, 0.7)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.7)
            continue
        # ---- En este pueblo… · 1 (Las cortinas abiertas) ----  ambiente de pueblo: viento, grillos, campanas lejanas, puertas. Sin golpes repetidos
        if os.environ.get("EP") == "pueblo1":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4300, 5300) * (np.sin(2 * np.pi * 17 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.6 * T(d)) > -0.3) * 0.04
            def chirrido_(d=0.9):                          # puerta de madera que chirría
                tt = T(d); f = 380 + 260 * np.sin(np.pi * tt / d) + 30 * np.sin(2 * np.pi * 23 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.5 * rng.normal(0, 1, len(tt))), 300, 3000) * np.sin(np.pi * tt / d) * 0.18
            tela_ = lambda d=0.7: bp(rng.normal(0, 1, int(SR * d)), 700, 4000) * np.sin(np.pi * T(d) / d) ** 2 * 0.35   # cortina que se corre
            grava_ = lambda: bp(rng.normal(0, 1, int(SR * 0.12)), 1800, 6000) * np.exp(-T(0.12) * 30) * 0.25   # paso en el empedrado (sin grave)
            pasos_ = lambda n, a0, dt=0.55: [put(sfx, grava_(), a0 + i * dt + rng.uniform(-0.05, 0.05), 0.5) for i in range(n)]
            # (8/12/2026, rehecho en estilo BLOKITOS) sonidos de juego inventados: notificación del chat y "pop" de aviso. Sin música.
            notif_ = lambda: sum(np.pad(np.sin(2 * np.pi * f * T(0.35)) * np.exp(-T(0.35) * 12) * 0.35, (int(SR * k_ * 0.07), int(SR * 0.5)))[:int(SR * 0.5)] for k_, f in enumerate((1567.98, 2093.0)))
            def pop_(sube=True):
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            if n not in ("final", "familia"): put(sfx, viento_(D), a, 0.8); put(sfx, grillos_(D), a, 0.9)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.7); put(sfx, notif_(), a + 0.1, 0.8); put(sfx, campana(2.4), a + 0.9, 0.5)
            if n == "llegas":
                pasos_(int(D * 0.55 / 0.55), a + 0.1); put(sfx, pop_(), a + 0.12, 0.8); put(sfx, notif_(), a + D * 0.62, 0.8)
            if n in ("uno", "dos", "tres", "cuatro"): put(sfx, pop_(), a + 0.05, 0.6)          # el número del bloque entra con un "pop" de juego
            if n in ("familia", "tuvela"): put(sfx, notif_(), a + D * (0.45 if n == "familia" else 0.3), 0.6)
            if n == "uno": pasos_(5, a + 0.4, 0.5); pasos_(4, a + D * 0.4, 0.5); put(sfx, riser(D * 0.4), a + D * 0.55, 0.25)
            if n == "dos":
                for i in range(3): put(sfx, campana(2.4), a + 0.3 + i * 1.6, 0.8)
            if n == "velas": put(sfx, violines(1.4), a + D * 0.56, 0.7)
            if n == "tres": pasos_(8, a + 0.2, 0.35); put(sfx, chirrido_(1.0), a + D * 0.5, 0.6)
            if n == "familia": put(sfx, viento_(D) * 0.5, a, 0.6); put(sfx, parada_cinta(1.6), a + D * 0.6, 0.4)
            if n == "cuatro": put(sfx, susurro(1.4), a + D * 0.5, 0.35)
            if n == "detras": put(sfx, impact(), a + D * 0.55, 1.0); put(sfx, sting(1.4) * 0.7, a + D * 0.55, 0.8)
            if n == "giro": put(sfx, coro(1.6), a + 0.3, 0.5); put(sfx, campana(2.4), a + D * 0.6, 0.5)
            if n == "tuvela": put(sfx, susurro(1.4), a + D * 0.55, 0.4)
            if n == "cortina": put(sfx, chirrido_(0.8), a + 0.3, 0.4); put(sfx, tela_(0.8), a + D * 0.62, 1.0); put(sfx, caida(1.8), a + D * 0.8, 0.8)
            if n == "final": put(sfx, campana(2.4), a + 0.2, 0.7)
            continue
        # ---- Servidor vacío (juego de bloques) · 1 ----  sonidos de juego inventados (BLOKITOS), sin golpes repetidos
        if os.environ.get("EP") == "bloque1":
            def pop_(sube=True):                          # unirse / entrar al servidor: dos notas brillantes
                xs = []
                for f in ((880, 1318.5) if sube else (1318.5, 659.3)):
                    tt = T(0.09); xs.append((np.sin(2 * np.pi * f * tt) + 0.3 * np.sign(np.sin(2 * np.pi * f * tt))) * np.exp(-tt * 25) * 0.4)
                return np.concatenate(xs)
            notif_ = lambda: sum(np.pad(np.sin(2 * np.pi * f * T(0.35)) * np.exp(-T(0.35) * 12) * 0.35, (int(SR * k_ * 0.07), int(SR * 0.5)))[:int(SR * 0.5)] for k_, f in enumerate((1567.98, 2093.0)))
            tecla_ = lambda: bp(rng.normal(0, 1, int(SR * 0.03)), 2000, 6000) * np.exp(-T(0.03) * 160) * 0.5
            def tecleo_(d, a0):
                tt = 0.0
                while tt < d: put(sfx, tecla_(), a0 + tt, 0.8); tt += rng.uniform(0.07, 0.15)
            zumbido_ = lambda d: (np.sin(2 * np.pi * 60 * T(d)) * 0.02 + hp(rng.normal(0, 1, int(SR * d)), 6000) * 0.006)
            if n == "servidor": put(sfx, notif_(), a + 0.15, 0.8); put(sfx, sting(1.4) * 0.5, a + 0.05, 0.6)
            if n == "entra":
                put(sfx, pop_(), a + 0.85, 0.9); put(sfx, pop_(), a + D * 0.45, 1.1); put(sfx, notif_(), a + D * 0.52, 0.7)
            if n == "sincara": put(sfx, susurro(1.4), a + D * 0.55, 0.35)
            if n == "escribes":
                tecleo_(D * 0.22, a + 0.1); put(sfx, notif_(), a + D * 0.32, 0.6)
                put(sfx, notif_(), a + D * 0.55, 0.9); put(sfx, glitch(0.6) * 0.5, a + D * 0.56, 0.5)
            if n == "cerca":
                put(sfx, pop_(False), a + D * 0.38, 0.9); put(sfx, pop_(), a + D * 0.6, 0.9)
                put(sfx, impact(), a + D * 0.6, 1.1); put(sfx, glitch(0.8), a + D * 0.6, 0.6)
            if n == "camara":
                put(sfx, zumbido_(D), a, 0.9); put(sfx, notif_(), a + 0.1, 0.5)
                put(sfx, beep(0.08, 1800), a + D * 0.5, 1.0); put(sfx, sting(1.4) * 0.6, a + D * 0.52, 0.7)
            if n == "cara": put(sfx, glitch(0.9) * 0.6, a + D * 0.12, 0.6); put(sfx, violines(1.4), a + D * 0.3, 0.7); put(sfx, notif_(), a + D * 0.55, 0.6)
            if n == "final": put(sfx, pop_(False), a + 0.1, 0.7); put(sfx, caida(1.8), a + 0.2, 0.6)
            continue
        # ---- Leyendas · 8 (La Siguanaba) ----  río de noche: agua, grillos, ropa que chapotea en la piedra, motor del taxi, celular, relincho. Sin golpes repetidos
        if os.environ.get("EP") == "leyenda8":
            rio_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 300, 1800) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.3 * T(d)) ** 2) * 0.1
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 18 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.7 * T(d)) > -0.2) * 0.04
            lavar_ = lambda: bp(rng.normal(0, 1, int(SR * 0.25)), 500, 3000) * np.exp(-T(0.25) * 14) * 0.3
            motor_ = lambda d: lp(np.sin(2 * np.pi * 38 * T(d)) + 0.5 * np.sin(2 * np.pi * 76 * T(d)) + 0.3 * rng.normal(0, 1, int(SR * d)), 300) * 0.06
            vibra_ = lambda: np.concatenate([np.sin(2 * np.pi * 180 * T(0.22)) * (np.sin(2 * np.pi * 30 * T(0.22)) > 0) * 0.25, np.zeros(int(SR * 0.12))] * 2)
            def relincho_(d=1.3):                           # relincho grave y deformado
                tt = T(d); f = 520 * np.exp(-tt * 1.1) + 140 + 60 * np.sin(2 * np.pi * 11 * tt)
                x = _saw(f) * np.exp(-tt * 1.4) * np.minimum(1, tt / 0.05)
                return bp(x, 300, 3000) * 0.35
            if n not in ("final", "giro"): put(sfx, rio_(D), a, 0.9); put(sfx, grillos_(D), a, 0.8 if n != "llama" else 0.2)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, relincho_(1.2), a + D * 0.5, 0.5)
            if n == "taxi": put(sfx, motor_(D), a, 0.9)
            if n == "rio":
                for i in range(int(D / 0.9)): put(sfx, lavar_(), a + 0.2 + i * 0.9, 0.7)
                put(sfx, susurro(1.4), a + D * 0.5, 0.4)
            if n == "celular": put(sfx, vibra_(), a + 0.1, 0.9); put(sfx, violines(1.4), a + D * 0.6, 0.45)
            if n == "llama":
                put(sfx, inverso(1.0), a + 0.3, 0.4)
                put(sfx, impact(), a + D * 0.45, 1.1); put(sfx, relincho_(1.4), a + D * 0.47, 0.8); put(sfx, coro(1.6), a + D * 0.5, 0.5)
            if n == "giro": put(sfx, caida(1.8), a + 0.2, 0.4); put(sfx, susurro(1.4), a + D * 0.5, 0.45); put(sfx, sting(1.2) * 0.6, a + D * 0.72, 0.7)
            if n == "final": put(sfx, lavar_(), a + 0.3, 0.6); put(sfx, coro(1.6), a + 0.6, 0.4)
            continue
        # ---- Leyendas · borrador La Tunda (EP=tunda; al emitirla, cambia la clave por leyendaK) ----  manglar de Tumaco de noche: agua que lame las raíces, ranas, la palanca en el agua, el celular. Sin golpes repetidos
        if os.environ.get("EP") == "tunda":
            agua_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 300, 1600) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * T(d)) ** 2) * 0.09
            def ranas_(d):                                  # ranas y bichos del manglar
                tt = T(d); x = np.zeros(len(tt))
                for i in range(int(d / 0.45)):
                    f = 600 + 500 * rng.random(); y = np.sin(2 * np.pi * f * T(0.12)) * (np.sin(2 * np.pi * 40 * T(0.12)) > 0) * np.exp(-T(0.12) * 20) * 0.05
                    j = int(SR * (i * 0.45 + 0.2 * rng.random())); x[j:j + len(y)] += y[:len(x) - j]
                return x + bp(rng.normal(0, 1, len(tt)), 4500, 5500) * (np.sin(2 * np.pi * 16 * tt) > 0.4) * 0.025
            chapoteo_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 300, 2500) * np.exp(-T(0.35) * 9) * 0.35
            vibra_ = lambda: np.concatenate([np.sin(2 * np.pi * 180 * T(0.22)) * (np.sin(2 * np.pi * 30 * T(0.22)) > 0) * 0.25, np.zeros(int(SR * 0.12))] * 2)
            def madera_(n=3, gap=0.45):                    # la pata de molinillo en el lodo: toc hueco de madera
                x = np.zeros(int(SR * (n * gap + 0.3)))
                for i in range(n):
                    y = bp(rng.normal(0, 1, int(SR * 0.1)), 500, 1800) * np.exp(-T(0.1) * 45) * 0.6
                    x[int(SR * i * gap):int(SR * i * gap) + len(y)] += y
                return x
            if n != "final": put(sfx, agua_(D), a, 0.9); put(sfx, ranas_(D), a, 0.8 if n not in ("tunda",) else 0.2)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, susurro(1.4), a + D * 0.55, 0.45)
            if n == "manglar":
                for i in range(int(D / 1.3)): put(sfx, chapoteo_(), a + 0.2 + i * 1.3, 0.6)
            if n == "llama": put(sfx, susurro(1.6), a + D * 0.4, 0.5); put(sfx, riser(D * 0.5), a + D * 0.5, 0.3)
            if n == "celular": put(sfx, vibra_(), a + 0.1, 0.9); put(sfx, violines(1.4), a + D * 0.55, 0.45)
            if n == "tunda":
                put(sfx, inverso(1.0), a + D * 0.2, 0.4); put(sfx, madera_(3, 0.45), a + D * 0.5, 0.9)
                put(sfx, impact(), a + D * 0.5, 1.1); put(sfx, coro(1.6), a + D * 0.55, 0.6); put(sfx, susurro(1.6), a + D * 0.6, 0.5)
            if n == "giro": put(sfx, caida(1.8), a + 0.2, 0.4); put(sfx, susurro(1.4), a + D * 0.6, 0.5); put(sfx, sting(1.2) * 0.6, a + D * 0.62, 0.7)
            if n == "final": put(sfx, madera_(2, 0.5), a + 0.3, 0.6); put(sfx, coro(1.6), a + 0.6, 0.4)
            continue
        # ---- Leyendas · 7 (Grýla) ----  granja de Islandia en Nochebuena: viento helado, cascabeles lejanos, nieve crujiendo, golpes en la puerta. Sin golpes repetidos de fondo
        if os.environ.get("EP") == "leyenda7":
            ventisca_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 250, 1400) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.15 * T(d)) ** 2) * 0.13
            def cascabeles_(d=1.6):                         # cascabeles lejanos, desafinados
                x = np.zeros(int(SR * d))
                for i in range(int(d / 0.18)):
                    tt = T(0.25); f = 2900 + 300 * rng.random()
                    y = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.51 * tt)) * np.exp(-tt * 18) * 0.12
                    j = int(SR * (i * 0.18 + 0.04 * rng.random())); x[j:j + len(y)] += y[:len(x) - j]
                return x
            crujido_ = lambda: bp(rng.normal(0, 1, int(SR * 0.16)), 400, 2500) * np.exp(-T(0.16) * 20) * 0.45
            toc_ = lambda: lp(rng.normal(0, 1, int(SR * 0.12)), 600) * np.exp(-T(0.12) * 35) * 1.2
            def risitas_(d=1.4):                            # risitas agudas de los muchachos
                tt = T(d); f = 900 + 200 * np.sin(2 * np.pi * 0.9 * tt)
                return np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * 7 * tt) > 0.2) * np.exp(-tt * 1.2) * 0.12
            if n != "final": put(sfx, ventisca_(D), a, 0.9 if n in ("granja", "gryla") else 0.5)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, susurro(1.4), a + D * 0.55, 0.45)
            if n == "granja":
                put(sfx, cascabeles_(2.0), a + 0.3, 0.5)
                for i in range(int(D / 0.6)): put(sfx, crujido_(), a + 0.1 + i * 0.6, 0.6)
            if n == "caras": put(sfx, risitas_(1.4), a + 0.3, 0.6); put(sfx, risitas_(1.2), a + D * 0.55, 0.5); put(sfx, riser(D * 0.5), a + D * 0.5, 0.3)
            if n == "puerta":
                for i in range(3): put(sfx, toc_(), a + 0.1 + i * 0.32, 0.9)
                for i in range(3): put(sfx, step() * 0.6, a + D * 0.25 + i * 0.5, 0.6)
                put(sfx, inverso(1.0), a + D * 0.6, 0.4)
            if n == "gryla":
                put(sfx, impact(), a + D * 0.45, 1.1); put(sfx, violines(1.4), a + D * 0.45, 0.7); put(sfx, coro(1.6), a + D * 0.5, 0.5)
            if n == "catorce": put(sfx, risitas_(1.6), a + 0.2, 0.5); put(sfx, cascabeles_(1.4), a + D * 0.3, 0.4); put(sfx, sting(1.2) * 0.6, a + D * 0.55, 0.7)
            if n == "final": put(sfx, cascabeles_(1.6), a + 0.3, 0.4); put(sfx, coro(1.6), a + 0.6, 0.4)
            continue
        # ---- Leyendas · 6 (La Xtabay) ----  monte de Yucatán de noche: grillos, viento en la ceiba, el peine, pelo que se arrastra. Sin golpes repetidos
        if os.environ.get("EP") == "leyenda6":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.18 * T(d))) * 0.11
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 18 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.7 * T(d)) > -0.2) * 0.045
            def peine_(n=3, gap=0.75):                      # el peine bajando por el pelo: barrido suave de seda
                x = np.zeros(int(SR * (n * gap + 0.6)))
                for i in range(n):
                    tt = T(0.55); y = bp(rng.normal(0, 1, len(tt)), 2500, 8000) * np.sin(np.pi * tt / 0.55) ** 2 * 0.22
                    x[int(SR * i * gap):int(SR * i * gap) + len(y)] += y
                return x
            def pelo_(d):                                   # pelo que se arrastra y se enreda: roce áspero que va y viene
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 900, 4000) * (0.5 + 0.5 * np.sin(2 * np.pi * 2.7 * tt) * np.sin(2 * np.pi * 0.9 * tt)) * 0.22
            pisada_ = lambda: bp(rng.normal(0, 1, int(SR * 0.09)), 800, 3500) * np.exp(-T(0.09) * 40) * 0.35
            if n != "final": put(sfx, viento_(D), a, 0.8); put(sfx, grillos_(D), a, 0.8 if n not in ("pelo",) else 0.25)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, peine_(4, 0.9), a + 0.3, 0.8); put(sfx, susurro(1.4), a + D * 0.6, 0.45)
            if n == "camino":
                for i in range(int(D / 0.6)): put(sfx, pisada_(), a + 0.1 + i * 0.6, 0.6)
            if n == "ceiba": put(sfx, peine_(3, 0.8), a + 0.1, 0.9); put(sfx, susurro(1.4), a + D * 0.55, 0.5); put(sfx, riser(D * 0.4), a + D * 0.6, 0.3)
            if n == "nombre": put(sfx, violines(1.4), a + D * 0.55, 0.45)
            if n == "pelo":
                put(sfx, pelo_(D), a + 0.1, 1.0); put(sfx, inverso(1.0), a + 0.2, 0.5)
                put(sfx, impact(), a + D * 0.5, 1.1); put(sfx, coro(1.6), a + D * 0.5, 0.6); put(sfx, susurro(1.6), a + D * 0.55, 0.5)
                for i in range(int(D * 0.45 / 0.55)): put(sfx, pisada_(), a + D * 0.52 + i * 0.55, 0.5)
            if n == "espinas": put(sfx, caida(1.8), a + D * 0.3, 0.5); put(sfx, pelo_(1.5), a + D * 0.4, 0.4); put(sfx, sting(1.2) * 0.6, a + D * 0.7, 0.7)
            if n == "final": put(sfx, peine_(2, 0.8), a + 0.3, 0.6); put(sfx, coro(1.6), a + 0.6, 0.4)
            continue
        # ---- Leyendas · 5 (La Misa de las Ánimas) ----  iglesia de noche: viento, rezo de muchas voces, coro grave, campana. Sin golpes repetidos
        if os.environ.get("EP") == "leyenda5":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * T(d))) * 0.12
            def rezo_(d):                                   # murmullo de muchas voces rezando bajito
                x = sum(bp(rng.normal(0, 1, int(SR * d)), 300 + 90 * j, 1400 + 120 * j) * (0.5 + 0.5 * np.sin(2 * np.pi * (2.3 + 0.7 * j) * T(d) + j)) for j in range(4))
                return x * 0.05
            def organo_(d, f0=73.4):                        # acorde de órgano grave, sostenido (dron, sin pulsos)
                tt = T(d); x = sum(np.sin(2 * np.pi * f0 * r * tt) / (1 + i) for i, r in enumerate((1, 1.5, 2, 2.38, 3)))
                return lp(x, 900) * np.minimum(1, tt / 0.8) * np.minimum(1, (d - tt) / 0.8) * 0.07
            vela_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 2500, 7000) * (rng.random(int(SR * d)) > 0.9985) * 0.6
            pisada_ = lambda: bp(rng.normal(0, 1, int(SR * 0.1)), 1500, 5000) * np.exp(-T(0.1) * 35) * 0.3
            if n == "plaza": put(sfx, viento_(D), a, 0.9)
            elif n != "final": put(sfx, rezo_(D), a, 0.8 if n not in ("caras", "mira") else 0.35); put(sfx, vela_(D), a, 0.5)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, coro(1.6), a + 0.2, 0.6); put(sfx, organo_(D), a, 0.8)
            if n == "plaza":
                for i in range(int(D / 0.55)): put(sfx, pisada_(), a + 0.1 + i * 0.55, 0.6)
                put(sfx, campana(2.4), a + 0.4, 0.8); put(sfx, campana(2.4), a + 2.2, 0.6)
            if n == "llena": put(sfx, organo_(D, 65.4), a, 0.8); put(sfx, susurro(1.4), a + D * 0.55, 0.45); put(sfx, riser(D * 0.4), a + D * 0.55, 0.3)
            if n == "caras": put(sfx, coro(1.6), a + D * 0.5, 0.7); put(sfx, violines(1.4), a + D * 0.55, 0.5)
            if n == "mira":
                for i in range(int(D * 0.3 / 0.28)): put(sfx, pisada_(), a + 0.05 + i * 0.28, 0.8)
                put(sfx, inverso(1.0), a + D * 0.3, 0.5); put(sfx, sting(1.4) * 0.7, a + D * 0.33, 0.7)
                put(sfx, impact(), a + D * 0.6, 1.1); put(sfx, portazo(1.4), a + D * 0.62, 0.7); put(sfx, susurro(1.6), a + D * 0.65, 0.5)
            if n == "siguiente": put(sfx, campana(2.4), a + 0.2, 0.5); put(sfx, organo_(D, 61.7), a, 0.9); put(sfx, caida(1.8), a + D * 0.6, 0.5); put(sfx, sting(1.2) * 0.6, a + D * 0.72, 0.7)
            if n == "final": put(sfx, coro(1.6), a + 0.3, 0.5); put(sfx, campana(2.4), a + 0.8, 0.5)
            continue
        # ---- Leyendas · 4 (La Lechuza) ----
        if os.environ.get("EP") == "leyenda4":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * T(d))) * 0.12
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 18 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.7 * T(d)) > -0.2) * 0.045
            def chillido_(d=1.1):                           # el grito ronco de la lechuza: siseo áspero que sube y cae
                tt = T(d); x = bp(rng.normal(0, 1, len(tt)), 1800, 6500) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * tt))
                return x * np.sin(np.pi * tt / d) ** 0.6 * 0.4
            aleteo_ = lambda n=4: np.concatenate([lp(rng.normal(0, 1, int(SR * 0.16)), 700) * np.sin(np.pi * T(0.16) / 0.16) * 0.6 for _ in range(n)])
            def risa_(d=1.6):                               # risa de vieja: "ji-ji-ji" con voz rasposa
                tt = T(d); f = 520 + 90 * np.sin(2 * np.pi * 0.6 * tt)
                x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * bp(rng.normal(0, 1, len(tt)), 1200, 4000)
                return x * (np.sin(2 * np.pi * 6.5 * tt) > 0.1) * np.exp(-tt * 0.9) * 0.25
            garras_ = lambda: bp(rng.normal(0, 1, int(SR * 0.25)), 1500, 5000) * np.exp(-T(0.25) * 18) * 0.5
            if n not in ("final",): put(sfx, viento_(D), a, 0.8); put(sfx, grillos_(D), a, 0.8 if n != "techo" else 0.3)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, chillido_(1.3), a + 0.15, 0.9)
            if n == "origen": put(sfx, chillido_(0.9), a + D * 0.5, 0.5)
            if n == "ramon":
                for i in range(int(D / 0.6)): put(sfx, step() * 0.6, a + 0.1 + i * 0.6, 0.6)
                put(sfx, chillido_(0.8), a + D * 0.7, 0.35)
            if n == "ventana":
                put(sfx, aleteo_(5), a + 0.1, 0.9); put(sfx, garras_(), a + D * 0.4, 0.9)
                put(sfx, susurro(1.4), a + D * 0.6, 0.4); put(sfx, riser(D * 0.45), a + D * 0.55, 0.3)
            if n == "insulto": put(sfx, heartbeat(5, 90), a + 0.2, 0.5); put(sfx, chillido_(0.9), a + D * 0.75, 0.6)
            if n == "techo":
                put(sfx, risa_(1.6), a + 0.1, 1.0); put(sfx, aleteo_(3), a + D * 0.25, 0.8)
                put(sfx, impact(), a + D * 0.62, 1.2); put(sfx, violines(1.4), a + D * 0.62, 0.7)
                for i in range(4): put(sfx, garras_(), a + D * 0.62 + 0.35 * i, 0.7)
                put(sfx, susurro(1.6), a + D * 0.7, 0.5)
            if n == "amanecer": put(sfx, chillido_(1.0), a + D * 0.4, 0.5); put(sfx, caida(1.8), a + D * 0.55, 0.5); put(sfx, sting(1.2) * 0.6, a + D * 0.75, 0.7)
            if n == "final": put(sfx, boom(2.0, 45), a + 0.2, 1.0); put(sfx, risa_(1.2), a + 0.7, 0.5)
            continue
        # ---- Leyendas · 3 (El Hombre del Saco) ----
        if os.environ.get("EP") == "leyenda3":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.22 * T(d))) * 0.13
            mar_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.12 * T(d)) ** 2) * 0.2        # el puerto, abajo
            arpillera_ = lambda d=0.5: bp(rng.normal(0, 1, int(SR * d)), 700, 3500) * np.abs(np.sin(2 * np.pi * 5.5 * T(d))) * np.exp(-T(d) * 2) * 0.35
            sirena_ = lambda d=2.5: lp(np.sin(2 * np.pi * 98 * T(d)) + 0.5 * np.sin(2 * np.pi * 147 * T(d)), 600) * env(int(SR * d), 0.4) * np.minimum(1, (d - T(d)) * 2) * 0.05
            if n not in ("final",): put(sfx, viento_(D), a, 0.8); put(sfx, mar_(D), a, 0.7)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, arpillera_(0.8), a + D * 0.4, 0.8)
            if n == "origen": put(sfx, sirena_(), a + 0.2, 1.0); put(sfx, arpillera_(), a + D * 0.6, 0.5)
            if n == "tomas":
                for i in range(int(D / 0.6)): put(sfx, step() * 0.6, a + 0.1 + i * 0.6, 0.6)
            if n == "saco":
                for i in range(3): put(sfx, step() * 0.6, a + 0.1 + i * 0.6, 0.6)
                put(sfx, arpillera_(0.9), a + D * 0.45, 1.0); put(sfx, arpillera_(0.6), a + D * 0.75, 0.8)
            if n == "voz":
                put(sfx, arpillera_(0.7), a + 0.2, 0.8); put(sfx, susurro(1.6), a + D * 0.35, 0.5)
                put(sfx, heartbeat(5, 90), a + D * 0.5, 0.6); put(sfx, riser(D * 0.5), a + D * 0.5, 0.3)
            if n == "abre":
                put(sfx, arpillera_(1.0), a + 0.1, 1.0); put(sfx, inverso(1.0) * 0.5, a + D * 0.3, 0.6)
                put(sfx, impact(), a + D * 0.48, 1.3); put(sfx, violines(1.4), a + D * 0.48, 0.8); put(sfx, susurro(1.4), a + D * 0.6, 0.5)
            if n == "amanecer": put(sfx, arpillera_(0.8), a + D * 0.3, 0.7); put(sfx, caida(1.8), a + D * 0.55, 0.5); put(sfx, sting(1.2) * 0.6, a + D * 0.7, 0.7)
            if n == "final": put(sfx, boom(2.0, 45), a + 0.2, 1.0); put(sfx, arpillera_(), a + 0.6, 0.5)
            continue
        # ---- Leyendas · 2 (La Pascualita) ----
        if os.environ.get("EP") == "leyenda2":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 180, 800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * T(d))) * 0.12
            zumbido_ = lambda d: (np.sin(2 * np.pi * 120 * T(d)) * 0.025 + hp(rng.normal(0, 1, int(SR * d)), 5000) * 0.012) * (1 - 0.6 * (np.sin(2 * np.pi * 1.3 * T(d)) > 0.93))
            crujido_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 600, 2600) * np.exp(-T(0.35) * 9) * (np.sin(2 * np.pi * 38 * T(0.35)) > 0) * 0.6   # porcelana / madera
            clac_ = lambda: lp(rng.normal(0, 1, int(SR * 0.12)), 900) * np.exp(-T(0.12) * 40) * 0.9                                  # el foco se apaga
            if n not in ("final",): put(sfx, viento_(D), a, 0.8); put(sfx, zumbido_(D), a, 0.9)
            if n == "arranque": put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8); put(sfx, boom(1.3, 55), a, 0.8); put(sfx, crujido_(), a + D * 0.75, 0.7)
            if n == "tienda": put(sfx, susurro(1.4), a + D * 0.5, 0.25)
            if n == "velador":
                for i in range(int(D / 0.55)): put(sfx, step() * 0.6, a + 0.1 + i * 0.55, 0.6)
            if n == "regla": put(sfx, heartbeat(4, 80), a + D * 0.3, 0.5); put(sfx, crujido_(), a + D * 0.6, 0.5)
            if n == "mirada":
                put(sfx, crujido_(), a + 0.3, 0.8); put(sfx, crujido_(), a + D * 0.25, 0.6)
                put(sfx, heartbeat(6, 96), a + D * 0.45, 0.7); put(sfx, riser(D * 0.5), a + D * 0.5, 0.35)
            if n == "parpadeo":
                put(sfx, crujido_(), a + D * 0.15, 1.0); put(sfx, clac_(), a + D * 0.28, 1.2); put(sfx, static(D * 0.1) * 0.5, a + D * 0.28, 0.6)
                put(sfx, boom(1.2, 50), a + D * 0.38, 0.7); put(sfx, susurro(1.6), a + D * 0.5, 0.5)
                put(sfx, impact(), a + D * 0.68, 1.3); put(sfx, violines(1.4), a + D * 0.68, 0.8); put(sfx, boom(1.5, 50), a + D * 0.92, 1.0)
            if n == "nuevo": put(sfx, caida(1.8), a + D * 0.4, 0.5); put(sfx, crujido_(), a + D * 0.7, 0.8); put(sfx, sting(1.2) * 0.6, a + D * 0.75, 0.7)
            if n == "final": put(sfx, boom(2.0, 45), a + 0.2, 1.1); put(sfx, crujido_(), a + 0.6, 0.6)
            continue
        # ---- Leyendas · 1 (El Silbón) ----
        if os.environ.get("EP") == "leyenda1":
            def silbido_(lejos=False):                      # do-re-mi… silbado, con vibrato (lejos: flojo, apagado y con eco)
                out_ = []
                for f0 in (1046.5, 1174.7, 1318.5, 1396.9, 1568.0, 1760.0):
                    tt = T(0.36); f = f0 * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt)) * (0.97 + 0.03 * np.minimum(1, tt * 20))
                    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.03) * np.minimum(1, (0.36 - tt) * 12)
                    x += bp(rng.normal(0, 1, len(tt)), 900, 2500) * 0.08
                    out_.append(x)
                x = np.concatenate(out_) * 0.32
                return _cola(lp(x, 1400) * 0.35, 0.6) if lejos else x
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * T(d))) * 0.16
            grillos_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4200, 5200) * (np.sin(2 * np.pi * 18 * T(d)) > 0.3) * (np.sin(2 * np.pi * 0.9 * T(d)) > -0.2) * 0.05
            huesos_ = lambda: sum(np.roll(bp(rng.normal(0, 1, int(SR * 0.9)), 1500, 5000) * (np.exp(-T(0.9) * 40)) * 0.5, int(SR * k_ * 0.11)) for k_ in range(6))
            if n not in ("final",): put(sfx, viento_(D), a, 0.9); put(sfx, grillos_(D), a, 0.8)
            if n == "arranque": put(sfx, silbido_(True), a + 0.1, 1.0); put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8)
            if n == "llano": put(sfx, huesos_(), a + D * 0.5, 0.5)
            if n == "arriero":
                for i in range(int(D / 0.55)): put(sfx, step() * 0.6, a + 0.1 + i * 0.55, 0.6)
            if n == "cerca": put(sfx, silbido_(), a + 0.15, 1.1); put(sfx, susurro(1.2), a + 0.2, 0.4)
            if n == "lejos":
                put(sfx, silbido_(True), a + 0.2, 0.8); put(sfx, heartbeat(5, 90), a + D * 0.3, 0.7)
                put(sfx, sting(1.3), a + D * 0.55, 0.9); put(sfx, boom(1.4, 55), a + D * 0.55, 0.8)
            if n == "detras":
                put(sfx, impact(), a + D * 0.35, 1.3); put(sfx, violines(1.4), a + D * 0.35, 0.8)
                put(sfx, huesos_(), a + D * 0.5, 0.9); put(sfx, boom(1.5, 50), a + D * 0.85, 1.1)
            if n == "sombrero":
                put(sfx, silbido_(True), a + 0.2, 0.6); put(sfx, huesos_(), a + D * 0.6, 1.0); put(sfx, caida(1.8), a + D * 0.6, 0.7)
            if n == "final": put(sfx, boom(2.0, 45), a + 0.2, 1.1); put(sfx, silbido_(True), a + 0.6, 0.5)
            continue
        # ---- Turno de noche · 12 (final de temporada) ----
        if os.environ.get("EP") == "noche12":
            def zumbido_(d): t_ = T(d); return np.sin(2 * np.pi * 100 * t_) * 0.03 + hp(rng.normal(0, 1, len(t_)), 6000) * 0.02   # fluorescentes
            def rasgueo_(d):                                                                           # bolígrafo sobre papel
                x = bp(rng.normal(0, 1, int(SR * d)), 2500, 8000) * 0.12
                return x * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.2 * T(d))))
            def pasos_(d, cada=0.5):
                for i in range(int(d / cada)): put(sfx, lp(rng.normal(0, 1, int(SR * 0.08)), 450) * np.exp(-T(0.08) * 45) * 0.7, a + i * cada, 1.0)
            def puerta_():
                x = lp(rng.normal(0, 1, int(SR * 0.4)), 300) * np.exp(-T(0.4) * 9); x[:int(SR * 0.2)] += bp(rng.normal(0, 1, int(SR * 0.2)), 1500, 4000) * np.exp(-T(0.2) * 30) * 0.4; return x
            if n == "arranque": put(sfx, boom(1.4, 55), a, 1.2); put(sfx, sting(1.2) * 0.6, a + 0.1, 0.7); put(sfx, zumbido_(D), a, 1.0)
            if n == "mano": put(sfx, zumbido_(D), a, 1.0); put(sfx, heartbeat(4, 96), a, 0.6); put(sfx, impact(), a + D * 0.45, 0.9); put(sfx, sting(1.2) * 0.7, a + D * 0.5, 0.8)
            if n == "hoja": put(sfx, bp(rng.normal(0, 1, int(SR * 0.25)), 1500, 7000) * np.exp(-T(0.25) * 14) * 0.5, a + 0.1, 0.8); put(sfx, heartbeat(4, 86), a + D * 0.3, 0.5)
            if n == "escribo": put(sfx, rasgueo_(D * 0.65), a + D * 0.25, 1.0); put(sfx, riser(D * 0.7), a + D * 0.3, 0.35)
            if n == "nuevo": put(sfx, puerta_(), a + 0.1, 0.9); put(sfx, ding() * 0.5, a + 0.15, 0.6); pasos_(D * 0.8); put(sfx, zumbido_(D), a, 0.8)
            if n == "lista": put(sfx, bp(rng.normal(0, 1, int(SR * 0.25)), 1500, 7000) * np.exp(-T(0.25) * 14) * 0.5, a + 0.1, 0.8); put(sfx, riser(D * 0.5), a + D * 0.45, 0.45); put(sfx, sting(1.2) * 0.7, a + D * 0.85, 0.8)
            if n == "camara": put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.05, 0.5); put(sfx, heartbeat(5, 90), a + D * 0.2, 0.5)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, static(D) * 0.25, a, 0.5); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 11 ----
        if os.environ.get("EP") == "noche11":
            def viento_(d): return lp(rng.normal(0, 1, int(SR * d)), 350) * 0.22                       # viento en la niebla
            def zumbido_(d): t_ = T(d); return np.sin(2 * np.pi * 100 * t_) * 0.03 + hp(rng.normal(0, 1, len(t_)), 6000) * 0.02   # fluorescentes
            def pasos_(d, cada=0.5):                                                                   # pasos sobre tierra
                for i in range(int(d / cada)): put(sfx, lp(rng.normal(0, 1, int(SR * 0.1)), 500) * np.exp(-T(0.1) * 40) * 0.7, a + i * cada, 1.0)
            def clac_(): return lp(rng.normal(0, 1, int(SR * 0.15)), 900) * np.exp(-T(0.15) * 35) * 0.9  # interruptor/fluorescente que muere
            if n == "arranque": put(sfx, boom(1.4, 55), a, 1.2); put(sfx, sting(1.2) * 0.6, a + 0.1, 0.7); put(sfx, zumbido_(D), a, 1.0)
            if n == "cruzo": put(sfx, viento_(D), a, 1.0); pasos_(D * 0.5); put(sfx, buzz(D * 0.25) * 0.5, a + D * 0.35, 0.6); put(sfx, clac_(), a + D * 0.6, 1.0); put(sfx, boom(1.2, 45), a + D * 0.6, 0.8)
            if n == "otra": put(sfx, viento_(D) * 0.7, a, 1.0); put(sfx, zumbido_(D) * 0.6, a + D * 0.3, 1.0); put(sfx, riser(D * 0.6), a + D * 0.4, 0.35)
            if n == "dentro": put(sfx, zumbido_(D), a, 1.0); put(sfx, heartbeat(4, 80), a + D * 0.2, 0.5)
            if n == "saludo": put(sfx, zumbido_(D), a, 1.0); put(sfx, sting(1.4), a + D * 0.45, 0.9); put(sfx, heartbeat(5, 98), a, 0.6)
            if n == "monitor": put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.05, 0.5); put(sfx, riser(D * 0.6), a + D * 0.4, 0.5); put(sfx, sting(1.2) * 0.7, a + D * 0.8, 0.8)
            if n == "hoja": put(sfx, bp(rng.normal(0, 1, int(SR * 0.25)), 1500, 7000) * np.exp(-T(0.25) * 14) * 0.5, a + 0.1, 0.8); put(sfx, heartbeat(4, 90), a + D * 0.3, 0.6); put(sfx, sting(1.2) * 0.6, a + D * 0.55, 0.8)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, viento_(D) * 0.5, a, 1.0); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 10 ----
        if os.environ.get("EP") == "noche10":
            def zumbido_(d): t_ = T(d); return (np.sin(2 * np.pi * 15734 / 100 * t_) * 0.04 + hp(rng.normal(0, 1, len(t_)), 6000) * 0.03)   # zumbido del monitor CRT
            def tic_(d):                                                                       # segundero del reloj
                for i in range(int(d)): put(sfx, beep(0.03, 2200) * 0.5, a + i + 0.2, 0.5)
            def pasos_(d, cada=0.22):
                for i in range(int(d / cada)): put(sfx, lp(rng.normal(0, 1, int(SR * 0.08)), 400) * np.exp(-T(0.08) * 50) * 0.8, a + i * cada, 1.0)
            def puerta_():
                x = lp(rng.normal(0, 1, int(SR * 0.4)), 300) * np.exp(-T(0.4) * 9); x[:int(SR * 0.2)] += bp(rng.normal(0, 1, int(SR * 0.2)), 1500, 4000) * np.exp(-T(0.2) * 30) * 0.4; return x
            if n == "arranque": put(sfx, boom(1.4, 55), a, 1.2); put(sfx, sting(1.2) * 0.6, a + 0.1, 0.7); put(sfx, static(D) * 0.3, a, 0.6); put(sfx, zumbido_(D), a, 1.0)
            if n == "premisa": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6)
            if n == "reloj": put(sfx, zumbido_(D), a, 1.0); tic_(D); put(sfx, riser(D * 0.5), a + D * 0.5, 0.4)
            if n == "entra": put(sfx, zumbido_(D), a, 1.0); put(sfx, lp(rng.normal(0, 1, int(SR * D * 0.6)), 500) * 0.2, a, 1.0); put(sfx, sting(1.0) * 0.6, a + D * 0.58, 0.7)
            if n == "detras": put(sfx, zumbido_(D), a, 1.0); put(sfx, heartbeat(4, 90), a, 0.6); put(sfx, riser(D * 0.6), a, 0.5); put(sfx, sting(1.4), a + D * 0.6, 0.9)
            if n == "nuca": put(sfx, heartbeat(5, 104), a, 0.7); put(sfx, hp(rng.normal(0, 1, int(SR * 1.2)), 2500) * np.hanning(int(SR * 1.2)) * 0.25, a + D * 0.15, 1.0); put(sfx, sting(1.6), a + D * 0.6, 1.0)
            if n == "huyo": pasos_(D * 0.4); put(sfx, puerta_(), a + D * 0.3, 1.0); put(sfx, static(D * 0.55) * 0.4, a + D * 0.45, 0.7); put(sfx, impact(), a + D * 0.45, 0.8)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.15, a, 1.0); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 9 ----
        if os.environ.get("EP") == "noche9":
            def golpe_():                                                                       # nudillos/palma contra el cristal
                return (lp(rng.normal(0, 1, int(SR * 0.12)), 700) * np.exp(-T(0.12) * 40) * 0.9
                        + bp(rng.normal(0, 1, int(SR * 0.12)), 2000, 5000) * np.exp(-T(0.12) * 60) * 0.25)
            def golpes_(d, cada=0.43, g=1.0):
                for i in range(int(d / cada)): put(sfx, golpe_() * g * (0.8 + 0.2 * (i % 2)), a + i * cada, 1.0)
            def lluvia_(d): return hp(rng.normal(0, 1, int(SR * d)), 3000) * 0.05
            if n == "arranque": put(sfx, boom(1.4, 55), a, 1.2); put(sfx, sting(1.2) * 0.6, a + 0.1, 0.7); put(sfx, lluvia_(D), a, 1.0); golpes_(0.9, 0.3, 0.7)
            if n == "premisa": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6); put(sfx, lluvia_(D) * 0.6, a, 1.0)
            if n == "golpes":
                put(sfx, static(D * 0.45) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.05, 0.5)
                golpes_(D, 0.45, 1.0); put(sfx, lluvia_(D), a, 1.0)
            if n == "habla": golpes_(D * 0.4, 0.5, 0.6); put(sfx, heartbeat(4, 84), a + D * 0.2, 0.5); put(sfx, lluvia_(D), a, 1.0)
            if n == "placa": put(sfx, riser(D * 0.6), a + D * 0.2, 0.45); put(sfx, sting(1.2) * 0.7, a + D * 0.45, 0.7); put(sfx, lluvia_(D), a, 1.0)
            if n == "noabro": put(sfx, heartbeat(5, 96), a, 0.7); put(sfx, sting(1.6), a + D * 0.35, 1.0); put(sfx, lluvia_(D), a, 1.0)
            if n == "cam1": put(sfx, static(D) * 0.4, a, 0.7); put(sfx, beep(0.08, 1000), a + 0.05, 0.5); golpes_(D, 0.45, 0.5); put(sfx, riser(D * 0.6), a + D * 0.4, 0.5)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, static(D) * 0.3, a, 0.6); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 8 ----
        if os.environ.get("EP") == "noche8":
            def diesel_(d, f=38):                                                               # motor diésel del camión al ralentí
                t_ = T(d); return (np.sin(2 * np.pi * f * t_) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 9 * t_))) * 0.22 + lp(rng.normal(0, 1, len(t_)), 160) * 0.45)
            def freno_(d=0.7):                                                                  # freno de aire: siseo
                t_ = T(d); return hp(rng.normal(0, 1, len(t_)), 2500) * np.exp(-t_ * 4) * 0.4
            def papel_(): return bp(rng.normal(0, 1, int(SR * 0.25)), 1500, 7000) * np.exp(-T(0.25) * 14) * 0.5
            def carton_(d=0.5):                                                                 # solapas de cartón
                t_ = T(d); return bp(rng.normal(0, 1, len(t_)), 400, 2500) * np.exp(-t_ * 7) * 0.5
            if n == "arranque": put(sfx, boom(1.4, 55), a, 1.2); put(sfx, diesel_(D) * 0.6, a, 0.7); put(sfx, sting(1.2) * 0.6, a + 0.1, 0.7)
            if n == "premisa": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6); put(sfx, diesel_(D) * 0.2, a, 0.6)
            if n == "llega":
                put(sfx, static(D * 0.55) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.05, 0.5)
                put(sfx, diesel_(D) * np.linspace(0.4, 1.0, int(SR * D)), a, 0.8); put(sfx, freno_(), a + D * 0.48, 0.9)
                put(sfx, heartbeat(3, 70), a + D * 0.6, 0.5)
            if n == "albaran": put(sfx, papel_(), a + 0.1, 1.0); put(sfx, diesel_(D) * 0.3, a, 0.5); put(sfx, riser(D * 0.5), a + D * 0.5, 0.45); put(sfx, sting(1.2) * 0.7, a + D * 0.7, 0.7)
            if n == "nofirmo": put(sfx, papel_(), a + D * 0.1, 0.8); put(sfx, heartbeat(4, 84), a + D * 0.2, 0.6); put(sfx, sting(1.4), a + D * 0.45, 0.8)
            if n == "caja": put(sfx, carton_(), a + D * 0.4, 1.0); put(sfx, carton_(), a + D * 0.5, 0.8); put(sfx, lp(rng.normal(0, 1, int(SR * D * 0.5)), 600) * 0.25, a + D * 0.5, 1.0); put(sfx, riser(D * 0.5), a + D * 0.5, 0.4)
            if n == "placa": put(sfx, heartbeat(5, 96), a, 0.7); put(sfx, riser(D * 0.6), a + D * 0.2, 0.5); put(sfx, sting(1.6), a + D * 0.75, 1.0)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, diesel_(D) * np.linspace(0.5, 0, int(SR * D)), a, 0.6); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 7 ----
        if os.environ.get("EP") == "noche7":
            def pagina_(): return bp(rng.normal(0, 1, int(SR * 0.25)), 1500, 7000) * np.exp(-T(0.25) * 14) * 0.5
            def boli_(d):                                                                       # bolígrafo rascando el papel, a tirones
                t_ = T(d); return bp(rng.normal(0, 1, len(t_)), 2500, 8000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 5 * t_))) * 0.18
            if n == "arranque": put(sfx, boom(1.4, 55), a, 1.2); put(sfx, boli_(D), a, 0.8); put(sfx, sting(1.2) * 0.6, a + 0.1, 0.7)
            if n == "premisa": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6)
            if n == "abro": put(sfx, pagina_(), a + D * 0.45, 1.0); put(sfx, heartbeat(3, 70), a + D * 0.2, 0.4)
            if n == "noches":
                for i in range(5): put(sfx, pagina_(), a + i * D / 5, 0.8)
                put(sfx, riser(D * 0.5), a + D * 0.5, 0.4)
            if n == "sola": put(sfx, boli_(D * 0.6), a + D * 0.25, 1.0); put(sfx, heartbeat(4, 84), a + D * 0.2, 0.6)
            if n == "cam": put(sfx, static(D) * 0.4, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.05, 0.5); put(sfx, boli_(D), a, 0.6); put(sfx, sting(1.4), a + D * 0.55, 0.9)
            if n == "giro": put(sfx, boli_(D * 0.65), a + D * 0.1, 0.9); put(sfx, riser(D * 0.6), a + D * 0.3, 0.5); put(sfx, sting(1.6), a + D * 0.75, 1.0)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 120) * np.linspace(0.1, 0.6, int(SR * D)), a, 0.8); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 6 ----
        if os.environ.get("EP") == "noche6":
            def motor_(d, f=46):                                                                # motor de coche al ralentí
                t_ = T(d); return (np.sin(2 * np.pi * f * t_) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t_)) * 0.25 + lp(rng.normal(0, 1, len(t_)), 180) * 0.4)
            def ventanilla_(d=0.9):                                                             # ventanilla eléctrica bajando
                t_ = T(d); return bp(rng.normal(0, 1, len(t_)), 300, 1400) * 0.35 * np.minimum(1, t_ * 8) * np.minimum(1, (d - t_) * 8)
            def pagina_(): return bp(rng.normal(0, 1, int(SR * 0.25)), 1500, 7000) * np.exp(-T(0.25) * 14) * 0.5
            if n == "arranque": put(sfx, boom(1.4, 55), a, 1.2); put(sfx, motor_(D) * 0.7, a, 0.6); put(sfx, sting(1.2) * 0.6, a + 0.1, 0.7)
            if n == "premisa": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 500) * 0.2, a, 1.0)
            if n == "coche": put(sfx, motor_(D), a, 0.9); put(sfx, ventanilla_(), a + D * 0.3, 0.8); put(sfx, heartbeat(3, 68), a + D * 0.6, 0.5)
            if n == "niego": put(sfx, motor_(D) * np.linspace(1, 0.2, int(SR * D)), a, 0.9); put(sfx, riser(D * 0.5), a + D * 0.4, 0.4)
            if n == "vuelve":
                put(sfx, static(D) * 0.35, a, 0.6)
                for i in range(3): put(sfx, beep(0.08, 1000), a + i * D / 3 + 0.05, 0.5); put(sfx, motor_(0.8) * 0.6, a + i * D / 3, 0.6)
            if n == "nina": put(sfx, motor_(D) * 0.5, a, 0.6); put(sfx, ventanilla_(), a + D * 0.4, 0.9); put(sfx, heartbeat(4, 84), a + D * 0.3, 0.6); put(sfx, riser(D * 0.6), a + D * 0.4, 0.5)
            if n == "giro":
                put(sfx, pagina_(), a + D * 0.3, 0.9); put(sfx, pagina_(), a + D * 0.35, 0.7)
                put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.3)), 2000, 6000) * 0.1, a + D * 0.45, 1.0); put(sfx, sting(1.6), a + D * 0.6, 1.0)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, motor_(D) * np.linspace(0.6, 0, int(SR * D)), a, 0.6); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 5 ----
        if os.environ.get("EP") == "noche5":
            def siseo_(d):                                                                      # la niebla colándose: siseo que crece
                return bp(rng.normal(0, 1, int(SR * d)), 300, 2500) * np.linspace(0.05, 0.35, int(SR * d))
            def clac_():                                                                        # interruptor general
                t_ = T(0.3); return bp(rng.normal(0, 1, len(t_)), 800, 5000) * np.exp(-t_ * 60) * 0.9 + boom(0.3, 70)[: len(t_)] * 0.5
            if n == "llegada": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 500) * 0.25, a, 1.0); put(sfx, buzz(D) * 0.5, a, 0.6)
            if n == "lista": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6); put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.35)), 2000, 6000) * 0.12, a + D * 0.45, 1.0)
            if n == "niebla": put(sfx, siseo_(D), a, 0.9); put(sfx, buzz(D) * 0.5, a, 0.6); put(sfx, riser(D * 0.5), a + D * 0.5, 0.4)
            if n == "apago":
                put(sfx, clac_(), a + D * 0.12, 1.2); put(sfx, siseo_(D) * 0.6, a, 0.6)
                for i in range(int(D * 0.7 / 0.75)): put(sfx, step() * 0.55, a + D * 0.28 + i * 0.75, 0.7)
            if n == "voz":
                for i in range(3): put(sfx, step() * 0.6, a + 0.1 + i * 0.6, 0.7)
                put(sfx, heartbeat(3, 70), a + D * 0.3, 0.6); put(sfx, riser(D * 0.5), a + D * 0.45, 0.5)
            if n == "aguanto": put(sfx, heartbeat(5, 96), a, 0.9); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.3, a, 0.8); put(sfx, sting(1.3) * 0.6, a + D * 0.7, 0.7)
            if n == "giro":
                put(sfx, clac_(), a, 1.0); put(sfx, buzz(D) * 0.6, a + 0.05, 0.7); put(sfx, siseo_(D * 0.3)[::-1] * 0.6, a, 0.6)
                put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.4)), 1500, 5000) * 0.1, a + D * 0.45, 1.0); put(sfx, sting(1.6), a + D * 0.6, 1.0)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, siseo_(0.8) * 0.5, a + D * 0.35, 0.6); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 4 ----
        if os.environ.get("EP") == "noche4":
            def moneda_(f=3200):                                                                # moneda que cae sobre el mostrador
                t_ = T(0.25); return (np.sin(2 * np.pi * f * t_) + 0.6 * np.sin(2 * np.pi * f * 1.48 * t_)) * np.exp(-t_ * 22) * 0.3
            def cajon_():                                                                       # timbre y golpe del cajón de la caja
                t_ = T(0.6); c = np.sin(2 * np.pi * 1760 * t_) * np.exp(-t_ * 8) * 0.35
                c[int(SR * 0.12):] += lp(rng.normal(0, 1, len(c) - int(SR * 0.12)), 400) * np.exp(-T(0.6 - 0.12)[: len(c) - int(SR * 0.12)] * 14) * 0.9
                return c
            if n == "llegada": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 500) * 0.25, a, 1.0); put(sfx, buzz(D) * 0.5, a, 0.6)
            if n == "lista": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6)
            if n == "anciano":
                put(sfx, ding() * 0.9, a + 0.1, 1.0); put(sfx, chime(), a + 0.35, 0.6)
                for i in range(int(D * 0.8 / 0.6)): put(sfx, step() * 0.6, a + 0.4 + i * 0.6, 0.7)
            if n == "monedas":
                for i in range(4): put(sfx, moneda_(3000 + 260 * i), a + D * (0.15 + 0.11 * i), 0.8)
                put(sfx, buzz(D) * 0.4, a, 0.5)
            if n == "niego":
                for i in range(4): put(sfx, moneda_(2600 + 200 * i) * 0.6, a + D * 0.08 + i * 0.06, 0.6)
                put(sfx, heartbeat(3, 66), a + D * 0.3, 0.6); put(sfx, riser(D * 0.5), a + D * 0.45, 0.5)
            if n == "camara": put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.2, 0.5); put(sfx, sting(1.3) * 0.7, a + D * 0.65, 0.8)
            if n == "giro":
                put(sfx, cajon_(), a + D * 0.08, 1.1)
                for i in range(6): put(sfx, moneda_(2400 + 300 * (i % 3)) * 0.5, a + D * 0.2 + i * 0.07, 0.6)
                put(sfx, sting(1.6), a + D * 0.55, 1.0)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, static(0.5) * 0.4, a + D * 0.1, 0.6); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 3 ----
        if os.environ.get("EP") == "noche3":
            def gota_(): t_ = T(0.12); return np.sin(2 * np.pi * (1400 - 5000 * t_) * t_) * np.exp(-t_ * 45) * 0.35       # gota de agua
            def pomo_(d):                                                                       # pomo que alguien sacude desde dentro
                x = np.zeros(int(SR * d))
                for i in range(int(d / 0.11)):
                    j = int(i * 0.11 * SR); c = bp(rng.normal(0, 1, int(SR * 0.05)), 1200, 4000) * np.exp(-T(0.05) * 70)
                    x[j:j + len(c)] += c[: len(x) - j] * 0.9
                return x
            if n == "llegada": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 500) * 0.25, a, 1.0); put(sfx, buzz(D) * 0.5, a, 0.6)
            if n == "lista": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6); put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.35)), 2000, 6000) * 0.12, a + D * 0.5, 1.0)
            if n == "nina":
                put(sfx, ding() * 0.9, a + 0.1, 1.0); put(sfx, chime(), a + 0.35, 0.6)
                for i in range(int(D * 0.75 / 0.4)): put(sfx, step() * 0.7, a + 0.3 + i * 0.4, 0.8)
                for i in range(int(D / 0.35)): put(sfx, gota_(), a + 0.2 + i * 0.35 + rng.uniform(0, 0.1), 0.6)
            if n == "pide":
                for i in range(int(D / 0.5)): put(sfx, gota_(), a + 0.2 + i * 0.5, 0.5)
                for i in range(4): put(sfx, step() * 0.7, a + D * 0.75 + i * 0.35, 0.8)
                put(sfx, ding() * 0.5, a + D * 0.98, 0.7)
            if n == "puerta": put(sfx, pomo_(D * 0.2), a + D * 0.25, 0.7); put(sfx, pomo_(D * 0.45), a + D * 0.52, 1.0); put(sfx, buzz(D) * 0.4, a, 0.6); put(sfx, riser(D * 0.6), a + D * 0.4, 0.5)
            if n == "camara": put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.2, 0.5); put(sfx, sting(1.3) * 0.7, a + D * 0.65, 0.8)
            if n == "giro":
                for i in range(int(D / 0.28)): put(sfx, gota_(), a + 0.1 + i * 0.28, 0.8)
                put(sfx, heartbeat(4, 80), a + 0.2, 0.6); put(sfx, sting(1.6), a + D * 0.55, 1.0)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, pomo_(0.4), a + D * 0.4, 0.5); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Turno de noche · 2 ----
        if os.environ.get("EP") == "noche2":
            def ring_(d):                                                                      # timbre de teléfono antiguo: 1,2 s de ciclo
                x = (np.sin(2 * np.pi * 440 * T(d)) + np.sin(2 * np.pi * 480 * T(d))) * 0.18 * (np.sin(2 * np.pi * 20 * T(d)) > 0)
                return x * ((T(d) % 1.2) < 0.7)
            if n == "llegada": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 500) * 0.25, a, 1.0); put(sfx, buzz(D) * 0.5, a, 0.6)
            if n == "lista": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6)
            if n == "suena": put(sfx, lp(ring_(D * 0.8), 2500), a, 0.7); put(sfx, heartbeat(4, 64), a + D * 0.5, 0.6)
            if n == "tienda": put(sfx, ring_(D), a, 1.0); put(sfx, sting(1.3) * 0.6, a + D * 0.5, 0.9)
            if n == "voz": put(sfx, beep(0.05, 600), a + 0.1, 0.6); put(sfx, static(D) * 0.15, a, 0.8); put(sfx, riser(D * 0.6), a + D * 0.4, 0.6)
            if n == "camara": put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.2, 0.5)
            if n == "giro": put(sfx, static(D) * 0.4, a, 0.6); put(sfx, riser(D * 0.6), a, 0.5); put(sfx, sting(1.6), a + D * 0.6, 1.1)
            if n == "final": put(sfx, boom(2.0, 50), a + 0.15, 1.3); put(sfx, impact(), a + 0.15, 1.0); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Reglas · 5 (almacén de paquetería, el paquete con tu dirección) ----
        if os.environ.get("EP") == "reglas5":
            nave_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 300) * 0.22                    # zumbido de la nave
            cinta_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 90, 400) * (0.7 + 0.3 * np.sin(2 * np.pi * 6 * T(d))) * 0.35
            golpe_ = lambda: bp(rng.normal(0, 1, int(SR * 0.12)), 120, 900) * np.exp(-T(0.12) * 35) * 0.9   # golpe dentro de la caja
            cuter_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 2500, 7000) * np.exp(-T(d) * 2) * 0.35
            if n == "arranque":
                put(sfx, nave_(D), a, 0.8); put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8)
                for i in range(int(D / 0.7)): put(sfx, golpe_(), a + 0.3 + i * 0.7, 0.6)
            if n == "turno":
                put(sfx, nave_(D), a, 0.6); put(sfx, cinta_(D), a, 0.8)
                for i in range(int(D / 0.55)): put(sfx, step() * 0.7, a + 0.1 + i * 0.55, 0.7)
            if n == "etiqueta": put(sfx, cinta_(D * 0.4), a, 0.6); put(sfx, beep(0.1, 1800), a + 0.3, 0.6); put(sfx, heartbeat(4, 72), a + D * 0.3, 0.6); put(sfx, sting(1.3) * 0.6, a + D * 0.55, 0.8)
            if n == "voz":
                put(sfx, nave_(D), a, 0.5)
                for i in range(6): put(sfx, golpe_(), a + D * 0.35 + i * 0.22, 0.9)
                put(sfx, riser(D * 0.6), a + D * 0.3, 0.4)
            if n == "abre": put(sfx, cuter_(D * 0.35), a + D * 0.15, 0.9); put(sfx, whoosh(0.4), a + D * 0.5, 0.8); put(sfx, sting(1.5), a + D * 0.5, 1.0)
            if n == "dentro":
                put(sfx, heartbeat(5, 110), a + 0.1, 0.7); put(sfx, scream(1.0) * 0.3, a + D * 0.55, 0.5)
                put(sfx, impact(), a + D * 0.72, 1.4); put(sfx, boom(1.5, 60), a + D * 0.72, 1.1)
                for i in range(3): put(sfx, golpe_(), a + D * 0.8 + i * 0.18, 0.8)
            if n == "camara":
                put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.2, 0.5); put(sfx, cinta_(D), a, 0.6)
                put(sfx, golpe_(), a + D * 0.58, 0.8); put(sfx, golpe_(), a + D * 0.63, 0.8); put(sfx, boom(1.5, 50), a + D * 0.88, 1.1)
            if n == "final":
                put(sfx, ding() * 0.6, a + 0.2, 0.7); put(sfx, boom(2.0, 45), a + 0.4, 1.2); put(sfx, impact() * 0.7, a + 1.4, 1.0)
            continue
        # ---- Reglas · 4 (piscina, no mires el fondo) ----
        if os.environ.get("EP") == "reglas4":
            gota_ = lambda: np.sin(2 * np.pi * (1400 - 900 * T(0.08) / 0.08) * T(0.08)) * np.exp(-T(0.08) * 45) * 0.45
            eco_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 400) * 0.18                   # zumbido de la nave y el agua
            chap_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 400, 3000) * np.exp(-T(0.35) * 9) * 0.7
            plaf_ = lambda: bp(rng.normal(0, 1, int(SR * 1.2)), 150, 2500) * np.exp(-T(1.2) * 3.5)
            sub_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 220) * 0.6                   # bajo el agua
            if n == "arranque":
                put(sfx, eco_(D), a, 0.8); put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8)
                for i in range(int(D / 0.6)): put(sfx, gota_(), a + 0.2 + i * 0.6, 0.6)
            if n == "cierre":
                put(sfx, eco_(D), a, 0.6); put(sfx, buzz(D) * 0.4, a, 0.5)
                for i in range(int(D / 0.6)): put(sfx, step() * 0.7, a + 0.2 + i * 0.6, 0.7)
            if n == "grito":
                put(sfx, impact() * 0.6, a + 0.1, 0.8); put(sfx, eco_(D), a, 0.5)                 # el interruptor
                for i in range(5): put(sfx, chap_(), a + D * 0.3 + i * 0.28, 0.9)
                put(sfx, riser(D * 0.5), a + D * 0.4, 0.4)
            if n == "mira": put(sfx, heartbeat(5, 70), a + 0.2, 0.6); put(sfx, sting(1.5) * 0.8, a + D * 0.5, 0.9)
            if n == "salta":
                for i in range(3): put(sfx, step(), a + D * 0.05 + i * 0.25, 0.8)
                put(sfx, plaf_(), a + D * 0.62, 1.3); put(sfx, sub_(D * 0.35), a + D * 0.65, 0.8)
            if n == "fondo":
                put(sfx, sub_(D), a, 0.9); put(sfx, heartbeat(5, 110), a + 0.2, 0.7)
                put(sfx, impact(), a + D * 0.5, 1.3); put(sfx, boom(1.5, 60), a + D * 0.5, 1.0); put(sfx, scream(1.0) * 0.3, a + D * 0.52, 0.5)
            if n == "camara":
                put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.2, 0.5)
                put(sfx, chap_() * 0.6, a + D * 0.32, 0.7); put(sfx, riser(D * 0.6), a + D * 0.2, 0.4); put(sfx, boom(1.5, 50), a + D * 0.88, 1.1)
            if n == "final":
                put(sfx, boom(2.0, 45), a + 0.1, 1.2); put(sfx, impact() * 0.7, a + 1.4, 1.0)
                for i in range(4): put(sfx, gota_(), a + 0.5 + i * 0.7, 0.5)
            continue
        # ---- Reglas · 3 (metro, el tren de las 2:40) ----
        if os.environ.get("EP") == "reglas3":
            rumor_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 180) * 0.5                     # zumbido grave del túnel
            puertas_ = lambda: bp(rng.normal(0, 1, int(SR * 0.9)), 300, 1800) * np.exp(-T(0.9) * 2.5) * 0.5
            if n == "arranque": put(sfx, rumor_(D), a, 0.9); put(sfx, buzz(D) * 0.5, a, 0.6); put(sfx, sting(1.4) * 0.6, a + 0.05, 0.8)
            if n == "anden": put(sfx, rumor_(D), a, 0.6); put(sfx, buzz(D) * 0.4, a, 0.5); [put(sfx, step() * 0.6, a + 0.3 + i * 0.7, 0.6) for i in range(3)]
            if n == "puertas": put(sfx, beep(0.25, 880), a + 0.05, 0.6); put(sfx, puertas_(), a + D * 0.08, 1.0); put(sfx, riser(D * 0.6), a + D * 0.35, 0.5)
            if n == "carteles": put(sfx, whoosh(0.4) * 0.6, a + 0.1, 0.7); put(sfx, heartbeat(4, 72), a + D * 0.3, 0.6); put(sfx, sting(1.3) * 0.6, a + D * 0.55, 0.8)
            if n == "hermano": put(sfx, rumor_(D), a, 0.5); put(sfx, riser(D * 0.6), a, 0.4); put(sfx, sting(1.5) * 0.8, a + D * 0.6, 0.9)
            if n == "sube":
                for i in range(4): put(sfx, step(), a + 0.2 + i * 0.5, 0.8)
                put(sfx, beep(0.25, 880), a + D * 0.58, 0.6); put(sfx, puertas_(), a + D * 0.62, 1.0)
                put(sfx, impact(), a + D * 0.8, 1.4); put(sfx, boom(1.5, 60), a + D * 0.8, 1.1)
            if n == "camara": put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.2, 0.5); put(sfx, riser(D * 0.8), a + D * 0.1, 0.4)
            if n == "final": put(sfx, boom(2.0, 45), a + 0.1, 1.2); put(sfx, impact() * 0.7, a + 1.4, 1.0)
            continue
        # ---- Reglas · 2 (hotel, habitación 0) ----
        if os.environ.get("EP") == "reglas2":
            gota_ = lambda: np.sin(2 * np.pi * (1400 - 900 * T(0.08) / 0.08) * T(0.08)) * np.exp(-T(0.08) * 45) * 0.45
            lluvia_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 2500) * 0.08
            if n == "arranque":
                put(sfx, buzz(D) * 0.5, a, 0.6); put(sfx, sting(1.3) * 0.6, a + 0.05, 0.8)
                for i in range(int(D / 0.45)): put(sfx, gota_(), a + 0.2 + i * 0.45, 0.7)
            if n == "entra":
                put(sfx, lluvia_(D), a, 1.0); put(sfx, chime(), a + 0.2, 0.6)
                for i in range(int(D * 0.9 / 0.6)): put(sfx, step(), a + 0.3 + i * 0.6, 0.8)
            if n == "pide":
                for i in range(int(D / 0.4)): put(sfx, gota_(), a + 0.1 + i * 0.4, 0.6)
                put(sfx, riser(D * 0.5), a, 0.4); put(sfx, sting(1.4) * 0.7, a + D * 0.48, 0.9)
            if n == "libro": put(sfx, whoosh(0.4) * 0.6, a + 0.1, 0.7); put(sfx, heartbeat(4, 70), a + D * 0.3, 0.6); put(sfx, sting(1.3) * 0.6, a + D * 0.7, 0.8)
            if n == "llave":
                put(sfx, ding() * 0.7, a + D * 0.3, 0.7)
                for i in range(4): put(sfx, gota_(), a + 0.2 + i * 0.7, 0.6)
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.25)), 3000, 8000) * 0.25, a + D * 0.6, 0.8)    # tintineo de la llave
            if n == "camara":
                put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.2, 0.5); put(sfx, riser(D * 0.7), a + D * 0.1, 0.5)
                put(sfx, impact(), a + D * 0.82, 1.4); put(sfx, boom(1.5, 60), a + D * 0.82, 1.1)
            if n == "manana": put(sfx, ding() * 0.5, a + 0.2, 0.6); put(sfx, sting(1.6), a + D * 0.55, 1.0)
            if n == "final":
                put(sfx, boom(2.0, 45), a + 0.1, 1.2)
                for i in range(3): put(sfx, impact() * 0.5, a + D * 0.35 + i * 0.35, 0.7)             # alguien golpea la puerta de la 0
            continue
        # ---- Hilos Malditos · 8 (el reflejo de mamá en la tele apagada) ----
        if os.environ.get("EP") == "hilo8":
            crt_ = lambda d: np.sin(2 * np.pi * 15734 * T(d)) * 0.006 + bp(rng.normal(0, 1, int(SR * d)), 3000, 8000) * 0.01   # zumbido de tele vieja
            ronca_ = lambda: lp(rng.normal(0, 1, int(SR * 1.3)), 300) * (np.sin(np.pi * T(1.3) / 1.3) ** 2) * 0.5             # ronquido
            click_ = lambda: hp(rng.normal(0, 1, int(SR * 0.02)), 2000) * 0.5                                                   # botón del control
            apaga_ = lambda: np.sin(2 * np.pi * (900 * np.exp(-T(0.5) * 6)) * T(0.5)) * np.exp(-T(0.5) * 5) * 0.4               # la tele se apaga (fiuuu)
            if n not in ("apagar", "reflejo", "mano", "habla"): put(sfx, crt_(D), a, 0.5)
            if n == "titulo": put(sfx, inverso(1.4), a, 1.0); put(sfx, violines(1.4) * 0.6, a + 0.1, 0.8); put(sfx, ronca_(), a + 1.6, 0.5)
            if n == "costumbre":
                put(sfx, ronca_(), a + 0.4, 0.6); put(sfx, ronca_(), a + 2.2, 0.6)
            if n == "apagar":
                put(sfx, crt_(D * 0.25), a, 0.5); put(sfx, click_(), a + D * 0.2, 1.0); put(sfx, apaga_(), a + D * 0.22, 0.9)
                put(sfx, riser(D * 0.6), a + D * 0.35, 0.3)
            if n == "reflejo":
                put(sfx, ronca_(), a + 0.2, 0.6); put(sfx, susurro(1.6) * 0.6, a + D * 0.4, 0.7); put(sfx, coro(1.8) * 0.6, a + D * 0.45, 0.7)
            if n == "mano": put(sfx, riser(D * 0.6), a, 0.4); put(sfx, inverso(1.4) * 0.8, a + D * 0.66, 1.0); put(sfx, violines(1.4), a + D * 0.68, 1.0)
            if n == "habla": put(sfx, ronca_(), a + 0.1, 0.5); put(sfx, susurro(1.6) * 0.8, a + D * 0.4, 0.8)
            if n == "abuela": put(sfx, click_(), a + 0.05, 1.0); put(sfx, campana(2.4) * 0.5, a + D * 0.35, 0.7)
            if n == "final":
                put(sfx, boom(2.0, 45), a + 0.1, 1.1); put(sfx, parada_cinta(1.6) * 0.7, a + 0.5, 0.8)
                put(sfx, coro(1.8) * 0.7, a + D * 0.62, 0.9)
            continue
        # ---- Hilos Malditos · 7 (la foto familiar: mamá sale dos veces) ----
        if os.environ.get("EP") == "hilo7":
            calle_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 220) * 0.18                                               # rumor de la calle de noche
            obtur_ = lambda: np.concatenate([hp(rng.normal(0, 1, int(SR * 0.025)), 2500) * 0.5, np.zeros(int(SR * 0.04)),
                                             hp(rng.normal(0, 1, int(SR * 0.035)), 1800) * 0.4]) * 0.8                     # obturador de la cámara
            flash_ = lambda: np.sin(2 * np.pi * (2500 + 4000 * T(0.5)) * T(0.5)) * np.exp(-T(0.5) * 6) * 0.06               # carga del flash
            ladra_ = lambda: bp(rng.normal(0, 1, int(SR * 0.16)), 400, 1400) * np.exp(-T(0.16) * 18) * 0.7                   # perro lejos
            toc_ = lambda: bp(rng.normal(0, 1, int(SR * 0.06)), 1500, 4500) * np.exp(-T(0.06) * 70) * 0.9                    # nudillos en el vidrio
            put(sfx, calle_(D), a, 0.6)
            if n == "titulo": put(sfx, obtur_(), a + 0.02, 1.0); put(sfx, glitch(1.2), a + 0.1, 0.9); put(sfx, caida(1.8), a + 0.2, 1.0)
            if n == "fotografo":
                put(sfx, flash_(), a, 0.8); put(sfx, obtur_(), a + 0.1, 1.0)
                put(sfx, obtur_(), a + D * 0.55, 0.8); put(sfx, obtur_(), a + D * 0.8, 0.8)
            if n == "cortina":
                for i in range(4): put(sfx, ladra_(), a + D * 0.45 + i * 0.32, 0.7)
                put(sfx, metal(1.4) * 0.5, a + D * 0.2, 0.6)
            if n == "fotos": put(sfx, whoosh(0.4) * 0.5, a + 0.1, 0.6); put(sfx, riser(D * 0.5), a + D * 0.2, 0.3); put(sfx, golpe_metal(1.4), a + D * 0.64, 1.0)
            if n == "llamada": put(sfx, beep(0.4, 425) * 0.5, a + 0.05, 0.6); put(sfx, beep(0.4, 425) * 0.5, a + 0.9, 0.6); put(sfx, static(D) * 0.15, a, 0.4)
            if n == "cerca":
                for i in range(3): put(sfx, obtur_(), a + i * D / 3, 0.9); put(sfx, whoosh(0.3) * 0.4, a + i * D / 3, 0.5)
                put(sfx, metal(1.4) * 0.6, a + D * 0.7, 0.7)
            if n == "ultima": put(sfx, riser(D * 0.6), a, 0.4); put(sfx, glitch(1.2), a + D * 0.65, 1.0); put(sfx, caida(1.8), a + D * 0.67, 1.0)
            if n == "final":
                put(sfx, boom(2.0, 45), a + 0.1, 1.1)
                for i in range(3): put(sfx, ladra_(), a + D * 0.3 + i * 0.35, 0.6)
                for i in range(3): put(sfx, toc_(), a + D * 0.72 + i * 0.28, 1.0)
                put(sfx, portazo(1.4) * 0.6, a + D * 0.9, 0.7)
            continue
        # ---- Hilos Malditos · 6 (el video navideño de la abuela) ----
        if os.environ.get("EP") == "hilo6":
            tele_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 5000, 11000) * 0.015 + np.sin(2 * np.pi * 50 * T(d)) * 0.01   # zumbido de la tele
            cascabel_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 4000, 9000) * np.exp(-T(0.35) * 9) * 0.35               # cascabeles lejanos
            click_ = lambda: hp(rng.normal(0, 1, int(SR * 0.02)), 2000) * 0.5                                                  # clic del USB / del control
            put(sfx, tele_(D), a, 0.6)
            if n == "titulo": put(sfx, inverso(1.4), a, 1.0); put(sfx, campana(2.4) * 0.6, a + 0.1, 0.8); put(sfx, violines(1.4) * 0.5, a + 1.5, 0.7)
            if n == "usb":
                put(sfx, cascabel_(), a + 0.3, 0.6); put(sfx, cascabel_(), a + 0.7, 0.5)
                put(sfx, whoosh(0.5) * 0.5, a + D * 0.5, 0.6); put(sfx, click_(), a + D * 0.62, 0.9)
            if n == "etiqueta": put(sfx, campana(2.4) * 0.4, a + D * 0.3, 0.6); put(sfx, riser(D * 0.6), a + D * 0.2, 0.3)
            if n == "saluda":
                put(sfx, click_(), a + 0.1, 0.9); put(sfx, coro(1.8) * 0.4, a + D * 0.3, 0.5)
                for i in range(3): put(sfx, cascabel_(), a + 0.6 + i * 1.4, 0.4)
            if n == "mantel": put(sfx, susurro(1.4) * 0.5, a + D * 0.4, 0.6); put(sfx, campana(2.4) * 0.5, a + D * 0.7, 0.6)
            if n == "silla":
                put(sfx, parada_cinta(1.6), a + D * 0.2, 1.0); put(sfx, riser(D * 0.4), a + D * 0.2, 0.4)
                put(sfx, violines(1.4), a + D * 0.4, 1.0); put(sfx, susurro(1.6) * 0.7, a + D * 0.55, 0.7)
            if n == "hija": put(sfx, coro(1.8) * 0.7, a + 0.1, 0.8); put(sfx, inverso(1.4) * 0.6, a + D * 0.55, 0.8)
            if n == "final":
                put(sfx, boom(2.0, 45), a + 0.1, 1.1); put(sfx, parada_cinta(1.6) * 0.6, a + D * 0.68, 0.7)
                put(sfx, campana(2.4) * 0.8, a + D * 0.72, 0.9)
            continue
        # ---- Hilos Malditos · 5 (la hermana sonámbula) ----
        if os.environ.get("EP") == "hilo5":
            siseo_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 4000, 9000) * 0.03 + np.sin(2 * np.pi * 60 * T(d)) * 0.012   # micro del celular grabando
            pie_ = lambda: lp(rng.normal(0, 1, int(SR * 0.12)), 500) * np.exp(-T(0.12) * 40) * 0.7                          # pie descalzo
            put(sfx, siseo_(D), a, 0.6)
            if n == "titulo": put(sfx, glitch(1.2), a, 1.0); put(sfx, caida(1.8), a + 0.1, 1.0); put(sfx, metal(1.4) * 0.5, a + 1.5, 0.7)
            if n == "lucia":
                for i in range(1, 4): put(sfx, pie_(), a + D * i / 4, 0.9)
            if n == "tierra": put(sfx, whoosh(0.4) * 0.5, a + 0.1, 0.6); put(sfx, metal(1.4) * 0.5, a + D * 0.6, 0.7)
            if n == "graba": put(sfx, beep(0.08, 1200), a + 0.25, 0.6); put(sfx, beep(0.08, 1200), a + 0.4, 0.6); put(sfx, riser(D * 0.6), a + D * 0.3, 0.3)
            if n == "mira":
                for i in range(2): put(sfx, pie_(), a + 0.2 + i * 0.45, 0.8)
                put(sfx, riser(D * 0.55), a + D * 0.1, 0.4); put(sfx, sting_cluster(1.4) * 0.7, a + D * 0.62, 0.8)
            if n == "vacia": put(sfx, glitch(1.2) * 0.5, a + 0.1, 0.6); put(sfx, caida(1.8), a + D * 0.5, 1.0)
            if n == "voltea": put(sfx, static(D) * 0.3, a, 0.5); put(sfx, glitch(1.2), a + D * 0.33, 0.9); put(sfx, sting(1.5) * 0.8, a + D * 0.45, 0.9)
            if n == "final": put(sfx, boom(2.0, 45), a + 0.1, 1.1); put(sfx, metal(1.4), a + D * 0.7, 0.9); put(sfx, glitch(1.2) * 0.6, a + D * 0.72, 0.7)
            continue
        # ---- Hilos Malditos · 4 (el espejo del velorio) ----
        if os.environ.get("EP") == "hilo4":
            tunel_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 140) * 0.35 + np.sin(2 * np.pi * 55 * T(d)) * 0.02   # rumor del túnel
            tic_ = lambda: beep(0.03, 1700) * 0.6                                                    # reloj de pared
            tela_ = lambda: bp(rng.normal(0, 1, int(SR * 0.5)), 600, 4000) * np.exp(-T(0.5) * 7) * 0.6   # tela que cae de golpe
            put(sfx, tunel_(D), a, 0.6)
            if n == "titulo": put(sfx, inverso(1.4), a, 1.0); put(sfx, coro(1.8) * 0.7, a + 0.2, 0.8); put(sfx, boom(1.8, 50), a + 1.4, 0.9)
            if n == "pueblo": put(sfx, coro(1.6) * 0.4, a + 0.2, 0.5); put(sfx, tela_(), a + D * 0.45, 1.0)
            if n == "olvido":
                for i in range(3): put(sfx, tic_(), a + 0.1 + i * 0.5, 0.7)
                put(sfx, parada_cinta(1.6), a + 1.4, 0.9); put(sfx, whoosh(0.5) * 0.5, a + D * 0.55, 0.6)
            if n == "reflejo": put(sfx, heartbeat(5, 70), a + 0.2, 0.6); put(sfx, violines(1.4), a + D * 0.55, 1.0)
            if n == "abuela":
                put(sfx, susurro(1.4) * 0.8, a + 0.1, 0.8); put(sfx, tela_(), a + D * 0.3, 1.2); put(sfx, portazo(1.4) * 0.7, a + D * 0.31, 0.8)
            if n == "tunel": put(sfx, riser(D * 0.5), a + D * 0.1, 0.4); put(sfx, susurro(1.6), a + D * 0.42, 0.9); put(sfx, golpe_metal(1.4), a + D * 0.56, 1.0)
            if n == "final": put(sfx, boom(2.0, 45), a + 0.1, 1.1); put(sfx, coro(1.8), a + D * 0.7, 0.9); put(sfx, parada_cinta(1.6) * 0.6, a + D * 0.72, 0.6)
            continue
        # ---- Hilos Malditos · 3 (las fotos del ático) ----
        if os.environ.get("EP") == "hilo3":
            obturador_ = lambda: np.concatenate([hp(rng.normal(0, 1, int(SR * 0.03)), 2500) * 0.5, np.zeros(int(SR * 0.05)),
                                                 hp(rng.normal(0, 1, int(SR * 0.04)), 1800) * 0.4]) * 0.8    # clic de cámara instantánea
            crujido_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 300, 1200) * (rng.random(int(SR * d)) > 0.97) * 0.6   # madera del ático
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 120) * 0.25, a, 0.5)               # aire del hueco de la escalera
            if n == "titulo": put(sfx, obturador_(), a + 0.05, 1.0); put(sfx, caida(1.8), a + 0.1, 1.0); put(sfx, metal(1.4) * 0.6, a + 1.6, 0.7)
            if n == "barata": put(sfx, whoosh(0.4) * 0.5, a + 0.1, 0.6); put(sfx, campana(2.4) * 0.5, a + D * 0.62, 0.7)
            if n == "trampilla": put(sfx, crujido_(D), a, 0.8); put(sfx, metal(1.4) * 0.5, a + D * 0.6, 0.7)
            if n == "zapatos":
                for i in range(4): put(sfx, step() * 0.7, a + 0.1 + i * 0.4, 0.7)
                put(sfx, whoosh(0.5) * 0.6, a + D * 0.4, 0.7); put(sfx, heartbeat(4, 72), a + D * 0.6, 0.6)
            if n == "fechas": put(sfx, obturador_(), a + 0.1, 0.9); put(sfx, obturador_(), a + D * 0.32, 0.9); put(sfx, glitch(1.2) * 0.6, a + D * 0.78, 0.7)
            if n == "ultima": put(sfx, riser(D * 0.6), a, 0.4); put(sfx, obturador_(), a + 0.1, 0.9); put(sfx, sting(1.5) * 0.8, a + D * 0.75, 0.9)
            if n == "angulo": put(sfx, crujido_(D), a, 1.0); put(sfx, heartbeat(5, 64), a + D * 0.35, 0.6); put(sfx, caida(1.8), a + D * 0.7, 1.0)
            if n == "final":
                put(sfx, boom(2.0, 45), a + 0.1, 1.1); put(sfx, metal(1.2) * 0.5, a + 0.3, 0.6)     # el candado
                put(sfx, obturador_(), a + D * 0.72, 1.1); put(sfx, glitch(1.2) * 0.7, a + D * 0.74, 0.8)
            continue
        # ---- Hilos Malditos · 2 (el padre que llama a las 3:07) ----
        if os.environ.get("EP") == "hilo2":
            ring_ = lambda: (np.sin(2 * np.pi * 440 * T(1.0)) + np.sin(2 * np.pi * 480 * T(1.0))) * (np.sin(2 * np.pi * 20 * T(1.0)) > 0) * 0.12   # timbre del fijo
            ronq_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 220) * np.maximum(0, np.sin(2 * np.pi * 0.4 * T(d))) ** 3 * 1.2
            zumbido_ = lambda d: np.sin(2 * np.pi * 50 * T(d)) * 0.03 + np.sin(2 * np.pi * 100 * T(d)) * 0.02       # fluorescentes del pasillo
            put(sfx, zumbido_(D), a, 0.8)
            if n == "titulo": put(sfx, inverso(1.4), a, 1.0); put(sfx, ring_(), a + 0.1, 0.6); put(sfx, boom(1.8, 55), a + 1.4, 0.9)
            if n == "regla":
                for i in range(int(D * 0.45 / 2.0) + 1): put(sfx, ring_(), a + 0.1 + i * 2.0, 0.8)
                put(sfx, beep(0.08, 900), a + D * 0.45, 0.6)
            if n == "ronca": put(sfx, ronq_(D * 0.8), a + D * 0.2, 0.9)
            if n == "numero":
                for i in range(int(D / 2.0)): put(sfx, ring_(), a + 0.1 + i * 2.0, 0.8)
                put(sfx, violines(1.4) * 0.6, a + D * 0.62, 0.8)
            if n == "contesto": put(sfx, static(D) * 0.3, a, 0.6); put(sfx, susurro(1.6), a + D * 0.5, 0.9); put(sfx, sting(1.4) * 0.6, a + D * 0.72, 0.8)
            if n == "llave": put(sfx, golpe_metal(1.2) * 0.7, a + D * 0.55, 0.8); put(sfx, heartbeat(4, 70), a + D * 0.65, 0.6)
            if n == "anoche":
                for i in range(int(D / 1.0)): put(sfx, beep(0.04, 1500) * 0.5, a + 0.2 + i * 1.0, 0.5)      # tic del reloj
                put(sfx, parada_cinta(1.6), a + D * 0.6, 1.0)
            if n == "puerta":
                for i in range(int(D * 0.5 / 0.35)): put(sfx, step(), a + 0.1 + i * 0.35, 0.9)
                put(sfx, portazo(1.4), a + D * 0.55, 1.0); put(sfx, riser(D * 0.4), a + D * 0.5, 0.4)
            if n == "final": put(sfx, coro(1.8), a + 0.1, 0.9); put(sfx, ring_(), a + D * 0.62, 0.9); put(sfx, ring_(), a + D * 0.62 + 2.0, 0.8)
            continue
        # ---- Reglas · 1 ----
        if os.environ.get("EP") == "hilo1":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 160) * 0.5, a, 0.35)          # rodadura del coche, de fondo
            if n == "titulo": put(sfx, boom(1.8, 55), a, 1.1); put(sfx, sting(1.4) * 0.5, a, 0.6)
            if n == "pinar": put(sfx, whoosh(0.6), a + D * 0.8, 0.8)
            if n == "coche": put(sfx, heartbeat(4, 70), a + D * 0.3, 0.6)
            if n == "puerta": put(sfx, riser(D * 0.7), a, 0.5); put(sfx, sting(1.6), a + D * 0.62, 1.0)
            if n == "movil":
                for i in range(int(D / 1.2)):
                    put(sfx, buzz(0.7) * 0.6, a + 0.1 + i * 1.2, 0.7); put(sfx, beep(0.25, 880), a + 0.1 + i * 1.2, 0.6); put(sfx, beep(0.25, 1100), a + 0.4 + i * 1.2, 0.6)
            if n == "llamada": put(sfx, static(D) * 0.5, a, 0.6); put(sfx, sting(1.6) * 0.7, a + D * 0.55, 0.8)
            if n == "final": put(sfx, boom(2.2, 45), a + 0.1, 1.2); put(sfx, impact() * 0.5, a + D * 0.7, 0.6)
            continue
        if os.environ.get("EP") == "reglas1":
            if n == "arranque": put(sfx, buzz(D) * 0.7, a, 0.8); [put(sfx, beep(0.12, 660), a + 0.2 + i * 0.5, 0.6) for i in range(int(D / 0.5))]
            if n == "panel": [put(sfx, beep(0.12, 660), a + 0.1 + i * 0.5, 0.7) for i in range(int(D / 0.5))]; put(sfx, buzz(D) * 0.5, a, 0.6)
            if n == "voz": put(sfx, static(D) * 0.4, a, 0.7); put(sfx, sting(1.4) * 0.6, a + D * 0.45, 0.8)
            if n == "camina":
                for i in range(int(D / 0.55)): put(sfx, step(), a + 0.1 + i * 0.55, 0.8)
                for i in range(5): put(sfx, impact() * 0.25, a + 0.5 + i * D / 6, 0.5)
            if n == "cama": [put(sfx, beep(0.08, 1000), a + 0.2 + i * 0.8, 0.5) for i in range(int(D / 0.8))]; put(sfx, riser(D), a, 0.4)
            if n == "cara": put(sfx, boom(2.0, 50), a + D * 0.55, 1.3); put(sfx, sting(1.6), a + D * 0.55, 1.1); put(sfx, scream(1.0) * 0.4, a + D * 0.58, 0.6)
            if n == "puerta":
                put(sfx, impact(), a + D * 0.1, 1.4); put(sfx, boom(1.2, 70), a + D * 0.1, 1.0)
                put(sfx, beep(min(2.5, D * 0.8), 1000) * 0.8, a + D * 0.25, 0.9)
                for i in range(6): put(sfx, impact() * 0.3, a + D * (0.3 + i * 0.08), 0.5)
            if n == "final": put(sfx, boom(2.0, 45), a + 0.1, 1.2); put(sfx, beep(0.12, 660), a + 0.8, 0.6); put(sfx, beep(0.12, 660), a + 1.3, 0.6)
            continue
        # ---- Turno de noche · 1 ----
        if os.environ.get("EP") == "noche1":
            if n == "llegada": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 500) * 0.25, a, 1.0); put(sfx, buzz(D) * 0.5, a, 0.6)
            if n == "lista": put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, whoosh(0.3) * 0.5, a + 0.1, 0.6)
            if n == "entra":
                put(sfx, ding() * 0.9, a + 0.1, 1.0); put(sfx, chime(), a + 0.35, 0.6)
                for i in range(int(D * 0.55 / 0.5)): put(sfx, step(), a + 0.3 + i * 0.5, 0.8)
                put(sfx, lp(rng.normal(0, 1, int(SR * D)), 2500) * 0.08, a, 1.0)          # goteo/lluvia
            if n == "ventana": put(sfx, riser(D * 0.6), a + D * 0.35, 0.6); put(sfx, sting(1.5) * 0.7, a + D * 0.8, 0.9)
            if n == "niego":
                put(sfx, heartbeat(3, 70), a, 0.6)
                for i in range(3): put(sfx, step(), a + D * 0.78 + i * 0.4, 0.8)
                put(sfx, ding() * 0.6, a + D * 0.98, 0.8)
            if n == "camara": put(sfx, static(D) * 0.35, a, 0.6); put(sfx, beep(0.08, 1000), a + 0.2, 0.5); put(sfx, riser(D), a, 0.4)
            if n == "nota": put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.5)), 2000, 6000) * 0.15, a + D * 0.25, 1.0); put(sfx, sting(1.6), a + D * 0.8, 1.0)
            if n == "final": put(sfx, boom(2.0, 50), a + D * 0.3, 1.3); put(sfx, impact(), a + D * 0.3, 1.0); put(sfx, ding() * 0.6, a + D * 0.6, 0.7)
            continue
        # ---- Curiosidades · 1 ----
        if os.environ.get("EP") == "cur1":
            if n == "agujero": put(sfx, riser(D * 0.45), a, 0.7); put(sfx, impact(), a + D * 0.48, 1.2); put(sfx, boom(1.2, 90), a + D * 0.48, 0.9)
            if n == "picor": put(sfx, riser(D * 0.6), a + D * 0.3, 0.4)
            if n == "tapa": put(sfx, whoosh(0.3), a + D * 0.15, 0.8); put(sfx, whoosh(0.3), a + D * 0.45, 0.8); put(sfx, lp(rng.normal(0, 1, int(SR * D * 0.3)), 200) * 0.6, a + D * 0.7, 1.0)
            if n == "presion": put(sfx, riser(D), a, 0.9); put(sfx, heartbeat(4, 130), a + 0.3, 0.6)
            if n == "pop": put(sfx, impact(), a + D * 0.1, 1.3); put(sfx, sting(1.2) * 0.7, a + D * 0.1, 0.8)
            if n == "hinchado": put(sfx, heartbeat(4, 110), a, 0.7)
            if n == "hospital":
                for i in range(int(D / 0.6)): put(sfx, beep(0.1, 1200), a + 0.2 + i * 0.6, 0.8)
            if n == "sonda":
                for i in range(7): put(sfx, beep(0.06, 900 + i * 60), a + 0.2 + i * D * 0.11, 0.7)
            if n == "final": put(sfx, whoosh(0.5), a + D * 0.42, 1.0); put(sfx, ding(), a + D * 0.65, 0.8)
            continue
        # ---- Si oyes esto a las 3AM · 26 ----
        # ---- Si oyes esto a las 3AM · 28 ----
        # ---- Si oyes esto a las 3AM · 56 (El perro sabe) ----  gruñido grave y continuo (sin golpes), gemidos del perro,
        #      el celular que vibra y un solo golpe cuando ella entra
        # ---- 3AM · 60 (Vino tu mamá por ti) ----  viento de nevada que entra por la puerta abierta (sin golpes), la
        #      sábana al sacudirte, el celular que vibra, pasos descalzos en la madera y un solo golpe (te aprieta la mano)
        # ---- 3AM · 61 (El reflejo de la abuela) ----  el peine raspando el pelo (agudo, a tirones), sollozos, la sábana
        #      que cae, golpecitos agudos en el vidrio (sin graves) y un solo golpe cuando se voltea
        # ---- 3AM · 63 (La ronda de Año Nuevo) ----  cohetes lejanos (agudos, sin graves), una niña tarareando la ronda
        #      afuera (melodía aguda), el vidrio que cruje bajo su mano y un solo golpe cuando la sombra abre los ojos
        # ---- 3AM · 64 (Papá llegó seco) ----  lluvia continua contra el vidrio (agudo, sin golpes), un trueno lejano
        #      grave pero suelto (uno solo), la puerta que se abre, el clic metálico de la cadena, el celular que vibra y un
        #      solo golpe en el giro (la cadena sigue puesta)
        # ---- 3AM · 65 (El reflejo de tu hermanito) ----  el agua de la llave (agudo, continuo), el cepillo raspando los
        #      dientes a tirones, el zumbido del fluorescente, la toalla, un "shh" y un solo golpe en el giro (tu reflejo)
        # ---- 3AM · 67 (Papá ronca) ----  ronquidos lejanos al otro lado del pasillo (ruido medio, sin golpes), el colchón
        #      que cruje al hundirse, un susurro cerca, el pie que toca la madera y un solo golpe en el giro (la mano)
        # ---- 3AM · 68 (Papá maneja) ----  motor y ruedas en la carretera (ruido medio, continuo, sin golpes), el
        #      celular que vibra y suena, la estática de la llamada, un susurro y un solo golpe en el giro (nadie maneja)
        # ---- 3AM · 69 (La sombra de mamá se ríe) ----  el tic-tac suave de un reloj de pared (agudo, sin golpes), el
        #      zumbido de la lamparita, la risita bajita que no sale de mamá, un susurro y un solo golpe en el giro (tu sombra)
        # ---- 3AM · 75 (Mamá cuenta hasta diez) ----  la respiración tranquila de mamá dormida (aire suave, sin graves), tu
        #      respiración rápida (soplidos agudos), el roce de la cobija, el chirrido de la puerta del armario y un solo golpe
        #      en el giro (te encontré)
        if os.environ.get("EP") == "3am75":
            def respira_(d, f=0.3, g=1.0):                 # respiración: aire filtrado, sin graves
                tt = T(d); e = np.clip(np.sin(2 * np.pi * f * tt), 0, 1) ** 2
                return bp(rng.normal(0, 1, len(tt)), 500, 2500) * e * 0.06 * g
            def roce_(d=0.8):                              # la cobija que se arrastra
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 1500, 6000) * np.sin(np.pi * tt / d) * 0.12
            def chirria_(d=1.6):                           # bisagra del armario (agudo, sin golpe)
                tt = T(d); f = 700 + 250 * np.sin(2 * np.pi * 0.7 * tt)
                return bp(_saw(f) * (0.5 + 0.5 * (rng.random(len(tt)) > 0.5)), 600, 3000) * np.sin(np.pi * tt / d) * 0.12
            if n in ("dos", "cuenta", "sacude", "bajo", "diez"):
                put(sfx, respira_(D, 0.25), a, 0.7)
            if n in ("sacude", "bajo", "diez"): put(sfx, respira_(D, 1.1, 0.8), a, 0.6)
            if n == "dos": put(sfx, sting(1.2) * 0.5, a + 0.02, 0.6); put(sfx, susurro(1.4) * 0.12, a + 2.2, 0.3)
            if n == "cuenta": put(sfx, riser(D * 0.8) * 0.25, a + 0.2, 0.3)
            if n == "juego": put(sfx, chime() * 0.35, a + 0.2, 0.3); put(sfx, chime() * 0.3, a + D * 0.5, 0.3)
            if n == "sacude": put(sfx, roce_(1.0), a + 0.2, 0.6); put(sfx, sting(1.0) * 0.5, a + D * 0.5, 0.6)
            if n == "bajo": put(sfx, roce_(1.2), a + D * 0.15, 0.8); put(sfx, whoosh(0.35), a + D * 0.4, 0.4)
            if n == "diez": put(sfx, riser(D * 0.45) * 0.3, a, 0.35); put(sfx, chirria_(1.6), a + D * 0.5, 0.9)
            if n == "giro":
                put(sfx, riser(1.6) * 0.3, a + 0.2, 0.35); put(sfx, susurro(1.2) * 0.2, a + D * 0.45, 0.4)
                put(sfx, sting(1.4), a + D * 0.5, 0.95); put(sfx, boom(1.4, 60), a + D * 0.5, 0.45)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7)
            continue
        # ---- 3AM · 74 (El retrato del abuelo) ----  tic-tac agudo del reloj de la sala, ronquido suave del abuelo, el
        #      vidrio del cuadro que cruje, palmas contra el vidrio (toques secos y agudos) y un solo golpe en el giro final
        if os.environ.get("EP") == "3am74":
            def tictac_(d, g=1.0):                         # reloj de pared de la sala (agudo, sin graves)
                out = np.zeros(int(SR * d)); k = 0
                while k * 0.5 < d - 0.05:
                    c = bp(rng.normal(0, 1, int(SR * 0.03)), 2500 if k % 2 else 3200, 6000) * np.exp(-T(0.03) * 160) * 0.12 * g
                    i = int(k * 0.5 * SR); out[i:i + len(c)] += c[:len(out) - i]; k += 1
                return out
            def ronca_(d, g=1.0):                          # ronquido suave del abuelo: aire nasal, sin graves
                tt = T(d); e = np.clip(np.sin(2 * np.pi * 0.38 * tt), 0, 1) ** 2
                return bp(rng.normal(0, 1, len(tt)), 380, 1500) * e * 0.07 * g
            def cruje_(d=0.7):                             # el vidrio del cuadro que se agrieta
                tt = T(d); x = hp(rng.normal(0, 1, len(tt)), 3000) * (rng.random(len(tt)) > 0.93)
                return x * np.exp(-tt * 5) * 0.5
            def toc_(g=1.0):                               # palma contra el vidrio (toque seco y agudo, no grave)
                return bp(rng.normal(0, 1, int(SR * 0.09)), 900, 5000) * np.exp(-T(0.09) * 55) * 0.5 * g
            if n in ("dos", "sigue", "serio", "muneca", "espalda"):
                put(sfx, tictac_(D), a, 0.6)
                put(sfx, ronca_(D), a, {"dos": 0.9, "sigue": 0.7, "serio": 0.4, "muneca": 0.6, "espalda": 0.5}[n])
            if n == "dos": put(sfx, sting(1.2) * 0.5, a + 0.02, 0.6)
            if n == "sigue": put(sfx, chime() * 0.35, a + 0.1, 0.3); put(sfx, riser(1.6) * 0.25, a + 1.9, 0.3)
            if n == "serio": put(sfx, sting(1.0) * 0.6, a + D * 0.86, 0.7)
            if n == "muneca": put(sfx, whoosh(0.3), a + 0.9, 0.5); put(sfx, susurro(1.6) * 0.12, a + 2.8, 0.3)
            if n == "espalda": put(sfx, riser(D * 0.6) * 0.3, a + 1.2, 0.35); put(sfx, cruje_(0.9), a + 4.1, 0.9)
            if n == "giro":
                put(sfx, whoosh(0.35), a + 0.15, 0.7); put(sfx, sting(1.3), a + 0.4, 0.8)
                for i in range(4): put(sfx, toc_(), a + 3.0 + i * 0.6, 0.8)
                put(sfx, cruje_(0.6), a + 3.6, 0.6)
            if n == "sillon":
                put(sfx, riser(1.8) * 0.3, a + 0.2, 0.35)
                for i in range(3): put(sfx, toc_(0.6), a + 0.3 + i * 0.6, 0.5)
                put(sfx, sting(1.4), a + 2.05, 0.95); put(sfx, boom(1.4, 60), a + 2.05, 0.45)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, tictac_(D), a, 0.4)
            continue
        # ---- 3AM · 73 (Tu hermana canta en la ducha) ----  la ducha corriendo (ruido agudo, continuo), una voz de chica
        #      que canta sin pausas para respirar (melodía ligada, sin graves), el dedo que chirría en el vidrio empañado,
        #      la palma que se pega, el roce de tu mano al limpiar y un solo golpe en el giro (ella detrás de ti)
        if os.environ.get("EP") == "3am73":
            def ducha_(d, g=1.0):                          # agua de la regadera: ruido agudo continuo
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 1800, 7000) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.7 * tt)) * 0.05 * g
            def canta_(d, g=1.0):                          # "la-la-la" ligado, sin ninguna pausa para tomar aire
                notas = [659, 784, 880, 784, 659, 587, 659, 523]
                dn = 0.42; tt = T(d)
                idx = (tt / dn).astype(int) % len(notas)
                f = np.array(notas, float)[idx]
                f = (lp(f - f[0], 12) + f[0]) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt))         # glissando y vibrato
                ph = 2 * np.pi * np.cumsum(f) / SR
                v = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
                return bp(v, 400, 3200) * 0.05 * g
            def chirrido_(d=0.9):                          # el dedo arrastrándose en el vidrio mojado
                tt = T(d); f = 1500 + 400 * np.sin(2 * np.pi * 3 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (rng.random(len(tt)) > 0.25), 900, 4000) * np.sin(np.pi * tt / d) * 0.06
            def roce_(d, g=1.0):                           # la mano que limpia el vidrio (roce agudo)
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 1500, 6000) * np.sin(np.pi * tt / d) * 0.1 * g
            if n in ("dos", "aire", "letras", "nosoy", "susurro", "mano"):
                put(sfx, ducha_(D), a, 0.7)
                put(sfx, canta_(D), a, {"dos": 0.8, "aire": 1.0, "letras": 0.55, "nosoy": 0.5, "susurro": 0.3, "mano": 0.45}[n])
            if n == "dos": put(sfx, sting(1.2) * 0.55, a + 0.02, 0.6); put(sfx, chirrido_(1.2), a + 0.3, 0.5)
            if n == "aire": put(sfx, chime() * 0.35, a + 0.1, 0.3)
            if n == "letras":
                for i in range(3): put(sfx, chirrido_(0.8), a + D * (0.15 + i * 0.24), 0.7)
            if n == "nosoy": put(sfx, riser(D * 0.6) * 0.3, a + D * 0.2, 0.35)
            if n == "susurro": put(sfx, chirrido_(0.4) * 0.6, a + D * 0.3, 0.5); put(sfx, susurro(1.4) * 0.12, a + D * 0.45, 0.3)
            if n == "mano": put(sfx, roce_(D * 0.5), a + D * 0.35, 0.9)
            if n == "giro":
                tb = a + D * 0.62
                put(sfx, ducha_(D), a, 0.8); put(sfx, canta_(D), a, 0.9)
                put(sfx, riser(D * 0.55) * 0.3, a + D * 0.05, 0.35)
                put(sfx, sting(1.4), tb, 0.95); put(sfx, boom(1.4, 60), tb, 0.45)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, canta_(D) * 0.5, a, 0.5)
            continue
        if os.environ.get("EP") == "3am72":
            def ronquido_(d, g=1.0):                        # ronquido suave: aire nasal, sin graves
                tt = T(d); env = np.clip(np.sin(2 * np.pi * 0.41 * tt), 0, 1) ** 2
                return bp(rng.normal(0, 1, len(tt)), 350, 1400) * env * 0.08 * g
            def shh_(d=1.2):                                # "shhh" que sale del vidrio
                tt = T(d); return hp(rng.normal(0, 1, len(tt)), 2800) * np.sin(np.pi * tt / d) ** 0.7 * 0.12
            def reloj_(d, g=1.0):                           # tic-tac de la sala (agudo)
                x = np.zeros(int(SR * d))
                for i in range(int(d)):
                    k = int(SR * i); n_ = min(len(x) - k, int(SR * 0.02))
                    if n_ > 0: x[k:k + n_] += hp(rng.normal(0, 1, n_), 4000) * np.exp(-np.arange(n_) / SR * 300) * 0.12 * g
                return x
            if n == "dos": put(sfx, sting(1.2) * 0.55, a + 0.02, 0.6); put(sfx, ronquido_(D, 0.6), a, 0.6); put(sfx, shh_(1.0) * 0.5, a + 0.5, 0.4)
            if n == "dijo": put(sfx, chime() * 0.4, a + 0.1, 0.35); put(sfx, shh_(0.8) * 0.4, a + D * 0.5, 0.35)
            if n == "ronca":
                put(sfx, ronquido_(D), a, 0.9); put(sfx, reloj_(D), a, 0.4)
                put(sfx, sting(1.2) * 0.6, a + D * 0.56, 0.6)
            if n == "shhh": put(sfx, ronquido_(D, 0.4), a, 0.5); put(sfx, riser(D * 0.6) * 0.3, a, 0.35); put(sfx, shh_(1.4), a + D * 0.72, 0.8)
            if n == "mensaje": put(sfx, ding(), a + 0.3, 0.6); put(sfx, ronquido_(D, 0.4), a, 0.5)
            if n == "vacio": put(sfx, reloj_(D, 1.3), a, 0.6); put(sfx, whoosh(0.5) * 0.5, a + 0.1, 0.3)
            if n == "giro":
                tf, tg = a + D * 0.24, a + D * 0.6
                put(sfx, reloj_(D * 0.24), a, 0.5); put(sfx, riser(D * 0.24) * 0.3, a, 0.35)
                put(sfx, sting(1.4), tf, 0.9); put(sfx, boom(1.4, 60), tf, 0.45)
                put(sfx, sting(1.2) * 0.7, tg, 0.8); put(sfx, shh_(1.4), tg + 0.2, 0.6)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, shh_(1.5) * 0.5, a + D * 0.5, 0.4)
            continue
        if os.environ.get("EP") == "3am71":
            def zumbido_(d, g=1.0):                         # el foco del pasillo (agudo, continuo)
                tt = T(d); return (np.sin(2 * np.pi * 120 * tt) * 0.25 + bp(rng.normal(0, 1, len(tt)), 2500, 6000) * 0.4) * 0.025 * g
            def roce_(d, g=1.0):                            # la cobija que se arrastra: roce de tela, sin graves
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 1500, 6000) * np.sin(np.pi * tt / d) * 0.09 * g
            def clic_():                                    # el interruptor: clic seco y agudo
                tt = T(0.08); return bp(rng.normal(0, 1, len(tt)), 2500, 9000) * np.exp(-tt * 120) * 0.35
            if n in ("dos", "nunca", "brazos", "arropa", "ojos"): put(sfx, zumbido_(D), a, 0.6)
            if n == "apaga": put(sfx, zumbido_(D * 0.62), a, 0.6)
            if n == "dos": put(sfx, sting(1.2) * 0.5, a + 0.02, 0.6)
            if n == "nunca": put(sfx, chime() * 0.4, a + 0.1, 0.35)
            if n == "brazos": put(sfx, ding() * 0.5, a + 0.12, 0.3); put(sfx, riser(D * 0.7) * 0.35, a + D * 0.15, 0.4)
            if n == "arropa": put(sfx, roce_(D * 0.5), a + D * 0.1, 0.8)
            if n == "ojos": put(sfx, susurro(1.4) * 0.18, a + D * 0.3, 0.35); put(sfx, roce_(D * 0.6, 0.5), a + D * 0.1, 0.5)
            if n == "apaga": put(sfx, clic_(), a + D * 0.62, 0.9)
            if n == "giro":
                tg = a + D * 0.42
                put(sfx, riser(D * 0.4) * 0.3, a, 0.35)
                put(sfx, sting(1.4), tg, 0.95); put(sfx, boom(1.4, 60), tg, 0.45)
                put(sfx, susurro(1.6) * 0.2, tg + 0.3, 0.4)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7)
            continue
        if os.environ.get("EP") == "3am70":
            def reza_(d, g=1.0):                           # rezo en susurros (ruido de voz, sin tono grave)
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 900, 3200) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * tt) ** 2) * 0.035 * g
            def uva_():                                    # la uva que cae en el plato: tintineo corto de loza
                tt = T(0.4); return (np.sin(2 * np.pi * 2600 * tt) + 0.6 * np.sin(2 * np.pi * 4100 * tt)) * np.exp(-tt * 18) * 0.1
            def mastica_(d):                               # masticar húmedo (agudo, sin graves)
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 1200, 5000) * np.clip(np.sin(2 * np.pi * 1.45 * tt), 0, 1) ** 3 * 0.09
            def cohetes_(d):                               # fuegos artificiales lejanos: chisporroteo suave
                x = hp(rng.normal(0, 1, int(SR * d)), 3000) * (rng.random(int(SR * d)) > 0.97) * 0.12
                return x
            if n == "ventana": put(sfx, sting(1.2) * 0.6, a + 0.02, 0.7); put(sfx, reza_(D), a, 0.8)
            if n == "doce": put(sfx, chime(), a + 0.1, 0.3); put(sfx, cohetes_(D), a, 0.6); put(sfx, whoosh(0.5), a + D * 0.6, 0.4)
            if n == "bajas": put(sfx, reza_(D), a, 0.9); put(sfx, ding() * 0.5, a + 0.15, 0.3)
            if n == "cuenta":
                put(sfx, reza_(D, 0.7), a, 0.6)
                for q in (0.62, 0.75, 0.88): put(sfx, uva_() * 0.6, a + D * q, 0.4)
            if n == "trece": put(sfx, susurro(1.2) * 0.12, a + D * 0.2, 0.3); put(sfx, sting(1.3) * 0.6, a + D * 0.73, 0.7)
            if n == "plato": put(sfx, uva_(), a + D * 0.4, 0.8); put(sfx, reza_(D, 0.5), a, 0.5)
            if n == "giro":
                put(sfx, reza_(D, 0.5), a, 0.5); put(sfx, riser(D * 0.4), a, 0.35)
                put(sfx, sting(1.4), a + D * 0.42, 0.9); put(sfx, boom(1.4, 60), a + D * 0.42, 0.45)
                put(sfx, mastica_(D * 0.55), a + D * 0.45, 0.8)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, mastica_(D), a, 0.5)
            continue
        if os.environ.get("EP") == "3am69":
            def risita_(d=1.4, g=1.0, f0=430):              # risa bajita de mujer: "ji-ji-ji" ahogado, con aire
                tt = T(d); f = f0 + 60 * np.sin(2 * np.pi * 0.5 * tt)
                x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + 0.5 * bp(rng.normal(0, 1, len(tt)), 900, 3800)
                return x * (np.sin(2 * np.pi * 5.5 * tt) > 0.2) * np.sin(np.pi * tt / d) * 0.22 * g
            def zumbido_(d, g=1.0):                         # la bombilla de la lamparita (agudo, continuo)
                tt = T(d); return (np.sin(2 * np.pi * 120 * tt) * 0.3 + bp(rng.normal(0, 1, len(tt)), 2500, 6000) * 0.4) * 0.025 * g
            def tictac_(d):                                 # reloj de pared: clics agudos y secos, nada grave
                out = np.zeros(int(SR * d)); c = bp(rng.normal(0, 1, int(SR * 0.02)), 3000, 8000) * np.exp(-T(0.02) * 300) * 0.12
                for i in range(int(d)):
                    j = int(SR * (i + 0.1)); out[j:j + len(c)] += c[:max(0, len(out) - j)]
                return out
            if n != "final": put(sfx, zumbido_(D), a, 0.6)
            if n in ("dos", "risa", "ladea", "levanta"): put(sfx, tictac_(D), a, 0.5)
            if n == "dos": put(sfx, sting(1.2) * 0.5, a + 0.02, 0.6); put(sfx, risita_(1.6), a + 1.9, 0.6)
            if n == "dice": put(sfx, chime() * 0.4, a + 0.1, 0.4)
            if n == "risa": put(sfx, risita_(D * 0.7, 0.8), a + D * 0.25, 0.7)
            if n == "ladea": put(sfx, riser(D * 0.6) * 0.35, a + D * 0.4, 0.4); put(sfx, risita_(1.0, 0.6), a + D * 0.1, 0.4)
            if n == "levanta": put(sfx, riser(D * 0.8) * 0.4, a + D * 0.2, 0.45)
            if n == "gira": put(sfx, susurro(1.4) * 0.18, a + D * 0.35, 0.35); put(sfx, risita_(1.2, 0.7, 380), a + 0.1, 0.5)
            if n == "giro":
                tg = a + D * 0.45
                put(sfx, sting(1.4), tg, 0.95); put(sfx, boom(1.4, 60), tg, 0.45)
                put(sfx, risita_(D * 0.5, 1.2, 330), tg + 0.1, 0.85)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, risita_(1.6, 0.8), a + D * 0.3, 0.5)
            continue
        if os.environ.get("EP") == "3am68":
            def ruta_(d, g=1.0):                           # el carro rodando: rumor de ruedas medio-agudo, continuo
                tt = T(d); x = bp(rng.normal(0, 1, len(tt)), 250, 1400) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * tt))
                return x / (np.abs(x).max() + 1e-9) * 0.12 * g
            def vibra_(d, g=1.0):                          # el celular vibrando en la mano (zumbido a ráfagas)
                tt = T(d); on = (np.sin(2 * np.pi * 0.9 * tt) > -0.2).astype(float)
                return bp(np.sin(2 * np.pi * 180 * tt) * (1 + 0.5 * rng.normal(0, 1, len(tt))), 150, 900) * on * 0.12 * g
            def tono_(d):                                  # tono de llamada suave (agudo, sin graves)
                tt = T(d); on = ((tt % 1.2) < 0.5).astype(float)
                return (np.sin(2 * np.pi * 880 * tt) + 0.5 * np.sin(2 * np.pi * 1320 * tt)) * on * 0.05
            if n == "dos": put(sfx, sting(1.2) * 0.5, a + 0.02, 0.6); put(sfx, ruta_(D), a, 0.7); put(sfx, vibra_(D), a, 0.8); put(sfx, tono_(D), a, 0.5)
            if n == "recoge": put(sfx, ruta_(D), a, 0.8); put(sfx, chime() * 0.4, a + 0.1, 0.35)
            if n == "espejo": put(sfx, ruta_(D, 0.8), a, 0.7); put(sfx, riser(D * 0.8) * 0.4, a + D * 0.2, 0.4)
            if n == "vibra": put(sfx, ruta_(D, 0.6), a, 0.6); put(sfx, vibra_(D, 1.3), a, 1.0); put(sfx, tono_(D), a, 0.7)
            if n == "llamada": put(sfx, ruta_(D, 0.6), a, 0.6); put(sfx, beep(0.06, 1400), a + 0.1, 0.4); put(sfx, static(D) * 0.12, a + 0.3, 0.3)
            if n == "sonrie": put(sfx, ruta_(D, 0.7), a, 0.6); put(sfx, susurro(1.4) * 0.15, a + D * 0.45, 0.35)
            if n == "giro":
                tg = a + D * 0.4
                put(sfx, ruta_(D, 0.6), a, 0.6); put(sfx, whoosh(0.4) * 0.6, tg - 0.3, 0.5)
                put(sfx, sting(1.4), tg, 0.95); put(sfx, boom(1.4, 60), tg, 0.45)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, ruta_(D, 0.7), a, 0.6)
            continue
        if os.environ.get("EP") == "3am67":
            def ronca_(d, g=1.0):                          # ronquidos detrás de una puerta (ruido medio, en ciclos, sin golpes)
                tt = T(d); ciclo = np.clip(np.sin(2 * np.pi * tt / 2.4), 0, 1) ** 1.5
                x = bp(rng.normal(0, 1, len(tt)) * (1 + 0.6 * np.sin(2 * np.pi * 36 * tt)), 200, 900)
                return x / (np.abs(x).max() + 1e-9) * ciclo * 0.3 * g
            def colchon_(d=1.0):                           # muelles del colchón que crujen al hundirse
                tt = T(d); f = 900 + 300 * np.sin(2 * np.pi * 7 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.6 * rng.normal(0, 1, len(tt))), 600, 3500) * np.sin(np.pi * tt / d) * 0.12
            if n == "dos": put(sfx, sting(1.2) * 0.5, a + 0.02, 0.6); put(sfx, ronca_(D), a, 0.6)
            if n == "promesa": put(sfx, chime() * 0.4, a + 0.1, 0.4)
            if n == "ronca": put(sfx, ronca_(D, 1.3), a, 0.9)
            if n == "hunde": put(sfx, ronca_(D), a, 0.5); put(sfx, colchon_(1.0), a + D * 0.1, 0.9)
            if n == "mira": put(sfx, ronca_(D, 0.8), a, 0.5); put(sfx, riser(D * 0.8) * 0.4, a + D * 0.2, 0.4)
            if n == "pide": put(sfx, ronca_(D, 0.6), a, 0.4); put(sfx, susurro(1.4) * 0.15, a + D * 0.4, 0.35)
            if n == "giro":
                tg = a + D * 0.42
                put(sfx, step() * 0.6, tg - 0.25, 0.6)
                put(sfx, sting(1.4), tg, 0.95); put(sfx, boom(1.4, 60), tg, 0.45)
                put(sfx, ronca_(D * 0.55, 1.2), tg + D * 0.12, 0.8)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, ronca_(D), a, 0.5)
            continue
        if os.environ.get("EP") == "3am66":
            def cruje_(d, g=1.0):                          # crujido de madera de la mecedora (suelto, a ratos)
                tt = T(d); env = np.clip(np.sin(2 * np.pi * 0.37 * tt), 0, 1) ** 8
                return bp(rng.normal(0, 1, len(tt)), 300, 1400) * env * 0.12 * g
            def agujas_(d, g=1.0):                         # clic-clic de las agujas
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 3000, 8000) * (np.sin(2 * np.pi * 3.0 * tt) > 0.92) * 0.12 * g
            def tararea_(d, g=1.0):                        # tarareo lejano, una melodía lenta de cuna
                tt = T(d); notas_ = [392, 440, 392, 330, 349, 330, 294, 262]
                f = np.array([notas_[int(x * 1.3) % len(notas_)] for x in tt])
                ph = np.cumsum(2 * np.pi * f / SR)
                return lp(np.sin(ph) * 0.5 + np.sin(2 * ph) * 0.15, 1200) * 0.035 * g
            def rueda_(d=1.6):                             # la aguja rodando por las tablas
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 2000, 6000) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * tt)) * np.exp(-tt * 0.8) * 0.06
            if n == "teje": put(sfx, sting(1.2) * 0.6, a + 0.02, 0.7); put(sfx, agujas_(D), a, 0.9); put(sfx, cruje_(D), a, 0.8); put(sfx, tararea_(D), a, 0.8)
            if n == "ensena": put(sfx, chime(), a + 0.1, 0.3); put(sfx, beep(0.06, 1200), a + D * 0.35, 0.3)
            if n == "audio": put(sfx, beep(0.08, 1500), a + 0.15, 0.5); put(sfx, beep(0.08, 1800), a + 0.3, 0.4)
            if n == "mece": put(sfx, cruje_(D, 1.4), a, 1.0); put(sfx, tararea_(D, 1.3), a, 1.0); put(sfx, agujas_(D, 0.6), a, 0.6)
            if n == "aguja": put(sfx, beep(0.04, 2600), a + D * 0.1, 0.4); put(sfx, rueda_(), a + D * 0.12, 0.9); put(sfx, cruje_(D, 0.8), a, 0.7)
            if n == "pide": put(sfx, cruje_(D, 0.6), a, 0.6); put(sfx, susurro(1.4) * 0.12, a + D * 0.2, 0.3)
            if n == "giro":
                put(sfx, riser(3.4), a + 0.2, 0.4); put(sfx, cruje_(D, 1.5), a, 0.9)
                put(sfx, sting(1.4), a + 3.4, 0.9); put(sfx, boom(1.4, 60), a + 3.4, 0.45)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, cruje_(D), a, 0.8)
            continue
        if os.environ.get("EP") == "3am65":
            def agua_(d, g=1.0): return (hp(rng.normal(0, 1, int(SR * d)), 3000) * 0.04 + bp(rng.normal(0, 1, int(SR * d)), 800, 2500) * 0.02) * g
            def cepillo_(d, g=1.0):                        # raspado rápido del cepillo (agudo, sin graves)
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 2500, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 4.8 * tt) ** 2) * 0.09 * g
            def tubo_(d, g=1.0):                           # zumbido del fluorescente
                tt = T(d); return (np.sin(2 * np.pi * 120 * tt) * 0.3 + np.sin(2 * np.pi * 240 * tt) * 0.15) * 0.04 * g
            def toalla_(d=1.2):                            # roce de la toalla
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 600, 3000) * np.sin(np.pi * tt / d) * 0.06
            if n == "espejo": put(sfx, sting(1.2) * 0.6, a + 0.02, 0.7); put(sfx, cepillo_(D), a, 0.8); put(sfx, tubo_(D), a, 1.0)
            if n == "muecas": put(sfx, chime(), a + 0.1, 0.3); put(sfx, whoosh(0.4), a + D * 0.15, 0.3); put(sfx, beep(0.08, 1500), a + D * 0.62, 0.4)
            if n == "agua": put(sfx, agua_(D), a, 1.0); put(sfx, cepillo_(D, 0.7), a, 0.7); put(sfx, tubo_(D, 1.4), a, 1.0); put(sfx, static(0.1), a + 0.9, 0.3)
            if n == "seca": put(sfx, cepillo_(D, 0.8), a, 0.8); put(sfx, toalla_(), a + D * 0.25, 0.9); put(sfx, tubo_(D), a, 1.0)
            if n == "saluda": put(sfx, cepillo_(D, 0.5), a, 0.6); put(sfx, sting(1.2) * 0.5, a + D * 0.4, 0.6); put(sfx, tubo_(D), a, 1.0)
            if n == "contestas": put(sfx, cepillo_(D, 0.4), a, 0.5); put(sfx, susurro(1.4) * 0.12, a + D * 0.3, 0.3); put(sfx, tubo_(D), a, 1.0)
            if n == "giro":
                put(sfx, whoosh(0.4), a, 0.5); put(sfx, riser(3.4), a + 0.2, 0.4)
                put(sfx, sting(1.4), a + 3.55, 0.9); put(sfx, boom(1.4, 60), a + 3.55, 0.45)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, tubo_(D), a, 1.0)
            continue
        if os.environ.get("EP") == "3am64":
            def lluvia_(d, g=1.0): return (hp(rng.normal(0, 1, int(SR * d)), 2500) * 0.045 + lp(rng.normal(0, 1, int(SR * d)), 900) * 0.03) * g
            def trueno_(d=2.2):                            # retumbo lejano que se apaga (un solo trueno, no rítmico)
                tt = T(d); return lp(rng.normal(0, 1, len(tt)), 260) * (1 - np.exp(-tt * 18)) * np.exp(-tt * 1.6) * 0.5
            def cadena_():                                 # eslabones metálicos y un clic al entrar en el riel
                x = bp(rng.normal(0, 1, int(SR * 0.35)), 2500, 7000) * (rng.random(int(SR * 0.35)) > 0.85) * 0.25
                return np.concatenate([x, beep(0.03, 2400) * 1.4, beep(0.02, 3200)])
            def vibra_(d=0.6):                             # el celular que vibra
                tt = T(d); return np.sin(2 * np.pi * 180 * tt) * (np.sin(2 * np.pi * 6 * tt) > 0) * 0.06
            if n == "dos": put(sfx, sting(1.2) * 0.6, a + 0.02, 0.7); put(sfx, lluvia_(D), a, 1.0); put(sfx, static(0.12), a + 0.35, 0.3)
            if n == "sale": put(sfx, lluvia_(D, 1.4), a, 1.0); put(sfx, whoosh(0.4), a + 0.1, 0.4); put(sfx, trueno_(), a + 3.1, 0.7)
            if n == "cadena": put(sfx, lluvia_(D, 0.6), a, 1.0); put(sfx, cadena_(), a + D * 0.35, 0.9)
            if n == "entra": put(sfx, lluvia_(D), a, 1.0); put(sfx, susurro(1.4) * 0.12, a + D * 0.45, 0.3)
            if n == "mensaje": put(sfx, lluvia_(D, 0.7), a, 1.0); put(sfx, vibra_(), a + 0.15, 0.9); put(sfx, ding(), a + 0.3, 0.4)
            if n == "abrazo": put(sfx, lluvia_(D, 0.6), a, 1.0); put(sfx, sting(1.2) * 0.5, a + D * 0.15, 0.5)
            if n == "giro":
                put(sfx, lluvia_(D, 0.4), a, 1.0); put(sfx, riser(D * 0.55), a, 0.4); put(sfx, metal(1.0) * 0.4, a + D * 0.15, 0.4)
                put(sfx, sting(1.4), a + D * 0.6, 0.9); put(sfx, boom(1.4, 60), a + D * 0.6, 0.45)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, lluvia_(D, 0.5), a, 1.0)
            continue
        if os.environ.get("EP") == "3am63":
            def tararea_(d, g=1.0):                       # "la, la, la…": voz de niña aguda, melodía de ronda en bucle
                notas = [784, 659, 784, 659, 698, 784, 880, 784]
                x = np.zeros(int(SR * d)); dn = 0.32
                for i in range(int(d / dn)):
                    tt = T(dn * 0.9); f = notas[i % len(notas)] * (1 + 0.004 * np.sin(2 * np.pi * 5 * tt))
                    v = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * tt / (dn * 0.9)) ** 0.6
                    j = int(SR * i * dn); x[j:j + len(v)] += v[:len(x) - j]
                return lp(x, 2500) * 0.08 * g
            def cohete_():                                 # silbido que sube y chasquido lejano
                tt = T(0.9); f = 1800 + 2200 * tt
                x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.5) * 0.05
                return np.concatenate([x, hp(rng.normal(0, 1, int(SR * 0.4)), 1500) * np.exp(-T(0.4) * 14) * 0.25])
            def vidrio_(d=0.7):                            # mano que se arrastra en el vidrio (chirrido agudo)
                tt = T(d); f = 1300 + 300 * np.sin(2 * np.pi * 2 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (rng.random(len(tt)) > 0.3), 900, 3500) * np.sin(np.pi * tt / d) * 0.08
            if n == "dos": put(sfx, sting(1.2) * 0.6, a + 0.02, 0.7); put(sfx, tararea_(D), a, 0.8)
            if n == "ronda":
                for q in (0.05, 0.35, 0.65): put(sfx, cohete_(), a + D * q, 0.6)
                put(sfx, tararea_(D, 0.6), a, 0.6); put(sfx, chime(), a + 0.1, 0.3)
            if n == "sombras":
                for i in range(5): put(sfx, beep(0.05, 700 + i * 50), a + D * (0.03 + 0.065 * i), 0.35)
                put(sfx, sting(1.3), a + D * 0.45, 0.8); put(sfx, susurro(1.4) * 0.12, a + D * 0.6, 0.3)
            if n == "canta": put(sfx, tararea_(D), a, 0.9); put(sfx, whoosh(0.4), a, 0.3)
            if n == "duerme": put(sfx, tararea_(D, 0.5), a, 0.6); put(sfx, susurro(1.4) * 0.1, a + D * 0.4, 0.3)
            if n == "llama": put(sfx, sting(1.2) * 0.6, a + D * 0.05, 0.6); put(sfx, vidrio_(), a + D * 0.45, 0.9)
            if n == "mano":
                put(sfx, riser(D * 0.6), a, 0.4)
                put(sfx, sting(1.4), a + D * 0.62, 0.9); put(sfx, boom(1.4, 60), a + D * 0.62, 0.45)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, tararea_(D * 0.8, 0.4), a + D * 0.15, 0.4)
            continue
        if os.environ.get("EP") == "3am62":
            def solloza_(d):                               # una niña que llora detrás de la puerta (agudo, entrecortado)
                tt = T(d); f = 620 + 60 * np.sin(2 * np.pi * 5.5 * tt) - 90 * ((tt * 1.3) % 1)
                x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 + bp(rng.normal(0, 1, len(tt)), 900, 3000) * 0.5
                return lp(x, 1800) * np.clip(np.sin(2 * np.pi * 1.3 * tt), 0, 1) ** 1.5 * 0.09
            def cruje_(d=0.5):                             # escalón de madera que cruje
                tt = T(d); f = 420 + 160 * np.sin(2 * np.pi * 3 * tt)
                return bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (rng.random(len(tt)) > 0.4), 500, 2500) * np.sin(np.pi * tt / d) * 0.07
            def llave_():                                  # la llave gira: dos clics metálicos
                x = np.zeros(int(SR * 0.4))
                for q, f0 in ((0.0, 2400), (0.18, 1700)):
                    tt = T(0.12); i = int(SR * q); x[i:i + len(tt)] += (np.sin(2 * np.pi * f0 * tt) + 0.6 * rng.normal(0, 1, len(tt))) * np.exp(-tt * 70) * 0.35
                return x
            if n == "dos": put(sfx, sting(1.2) * 0.6, a + 0.02, 0.7); put(sfx, cruje_(), a + D * 0.65, 0.7)
            if n == "diente": put(sfx, chime(), a + 0.15, 0.35); put(sfx, ding(), a + 0.45, 0.35)
            if n == "llama":
                for q in (0.05, 0.22, 0.4): put(sfx, cruje_(0.45), a + D * q, 0.9)
            if n == "brazo": put(sfx, whoosh(0.5), a, 0.3); put(sfx, susurro(1.4) * 0.12, a + D * 0.4, 0.3)
            if n == "abre": put(sfx, sting(1.3), a + D * 0.14, 0.8); put(sfx, susurro(1.4) * 0.12, a + D * 0.45, 0.3)
            if n == "llave":
                put(sfx, whoosh(0.4), a, 0.35); put(sfx, llave_(), a + D * 0.26, 0.8)
                put(sfx, solloza_(D * 0.55), a + D * 0.45, 0.9)
            if n == "sonrie":
                put(sfx, solloza_(D * 0.35), a, 0.5)
                put(sfx, sting(1.4), a + D * 0.42, 0.9); put(sfx, boom(1.4, 60), a + D * 0.42, 0.45); put(sfx, buzz(D * 0.14) * 0.3, a + D * 0.86, 0.5)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.7); put(sfx, solloza_(D * 0.8), a + D * 0.1, 0.4)
            continue
        if os.environ.get("EP") == "3am61":
            def peine_(d):                                 # púas del peine por el pelo: raspado agudo que va y viene
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 2500, 7000) * np.clip(np.sin(2 * np.pi * 0.38 * tt), 0, 1) ** 2 * 0.09
            def solloza_(d):                               # sollozos entrecortados (ruido de respiración, sin tono grave)
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 700, 2600) * (np.sin(2 * np.pi * 1.6 * tt) > 0.4) * 0.05
            def vidrio_(f0=3200):                          # golpecito en el vidrio: tintineo corto
                tt = T(0.35); return (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 1.7 * tt)) * np.exp(-tt * 22) * 0.12
            if n == "espejo": put(sfx, peine_(D), a, 0.7); put(sfx, solloza_(D), a, 0.5); put(sfx, sting(1.2) * 0.6, a + 0.02, 0.7)
            if n == "cena": put(sfx, chime(), a + 0.1, 0.3); put(sfx, whoosh(0.6), a + D * 0.15, 0.4)
            if n == "peine": put(sfx, peine_(D), a, 0.8); put(sfx, ding() * 0.5, a + 0.15, 0.3)
            if n == "llora": put(sfx, solloza_(D), a, 0.8); put(sfx, peine_(D), a, 0.5)
            if n == "reflejo": put(sfx, peine_(D) * 0.6, a, 0.4); put(sfx, sting(1.3) * 0.5, a + D * 0.4, 0.6)
            if n == "pides": put(sfx, susurro(1.2) * 0.1, a + 0.1, 0.3); put(sfx, solloza_(D), a, 0.4)
            if n == "voltea":
                put(sfx, sting(1.4), a + D * 0.12, 0.9); put(sfx, boom(1.4, 60), a + D * 0.12, 0.45)
                for j, q in enumerate((0.25, 0.33, 0.45, 0.55, 0.68, 0.78)): put(sfx, vidrio_(3000 + 250 * (j % 3)), a + D * q, 0.6)
                put(sfx, buzz(D * 0.18) * 0.3, a + D * 0.8, 0.5)
            if n == "final":
                put(sfx, sting(1.4), a + D * 0.05, 0.8)
                for q in (0.3, 0.42, 0.6): put(sfx, vidrio_(2800), a + D * q, 0.5)
            continue
        if os.environ.get("EP") == "3am60":
            def viento_(d):                                # viento frío por la puerta abierta
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 300, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * tt)) * 0.16
            def sabana_(d):                                # roce de sábana a tirones
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 1500, 5000) * (np.sin(2 * np.pi * 8 * tt) > 0) * 0.08
            def vibra_(d=0.5):                             # el celular que vibra
                tt = T(d); return np.sin(2 * np.pi * 180 * tt) * (np.sin(2 * np.pi * 12 * tt) > 0) * 0.12
            if n == "puerta": put(sfx, viento_(D), a, 0.7); put(sfx, sting(1.2) * 0.6, a + 0.02, 0.7)
            if n == "tarde": put(sfx, chime(), a + D * 0.45, 0.35)
            if n == "despierta": put(sfx, sabana_(D * 0.4), a, 0.7); put(sfx, susurro(1.2) * 0.12, a + D * 0.46, 0.3)
            if n == "umbral":
                put(sfx, viento_(D), a, 0.8)
                for q in (0.1, 0.32, 0.54): put(sfx, step() * 0.5, a + D * q, 0.4)          # bajas la escalera
                put(sfx, sting(1.3) * 0.5, a + D * 0.76, 0.6)
            if n == "mensaje": put(sfx, vibra_(), a, 0.8); put(sfx, ding(), a + D * 0.24, 0.5); put(sfx, viento_(D) * 0.6, a, 0.5)
            if n == "novoy":
                for q in (0.1, 0.35): put(sfx, step() * 0.6, a + D * q, 0.4)
                put(sfx, viento_(D), a, 0.6)
            if n == "mano":
                put(sfx, sting(1.4), a + D * 0.3, 0.9); put(sfx, boom(1.4, 60), a + D * 0.3, 0.45)
                put(sfx, susurro(1.4) * 0.15, a + D * 0.35, 0.35); put(sfx, buzz(D * 0.14) * 0.3, a + D * 0.86, 0.5)
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.8); put(sfx, viento_(D), a, 0.6)
            continue
        # ---- 3AM · 59 (La tía que no se fue) ----  platos de loza que chocan (agudo), el rechinido de la esponja en un
        #      plato seco, el motor del taxi, el aviso del mensaje y un solo golpe (la mano gris en la muñeca de mamá)
        if os.environ.get("EP") == "3am59":
            def clinc_(f0=2600):                           # loza contra loza: campanita corta, sin graves
                tt = T(0.5); x = sum(np.sin(2 * np.pi * f0 * m * tt) / (i + 1) for i, m in enumerate((1, 1.52, 2.31)))
                return x * np.exp(-tt * 14) * 0.12
            def rechina_(d):                               # la esponja frotando loza seca (chirrido a tirones)
                tt = T(d); f = 1800 + 500 * np.sin(2 * np.pi * 3.5 * tt)
                x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * 3.5 * tt) > 0.2)
                return bp(x + rng.normal(0, 0.3, len(tt)), 1200, 4000) * 0.05
            def motor_(d):                                 # motor del taxi alejándose
                tt = T(d); return lp(rng.normal(0, 1, len(tt)), 300) * np.exp(-tt * 0.8) * 0.25
            if n == "cocina":
                for j, q in enumerate((0.05, 0.42, 0.7)): put(sfx, clinc_(2400 + 300 * j), a + D * q, 0.8)
                put(sfx, ding(), a + 0.05, 0.35)
            if n == "taxi": put(sfx, motor_(D), a, 0.6); put(sfx, chime(), a + 0.2, 0.25)
            if n == "platos": put(sfx, rechina_(D * 0.6), a, 0.7); put(sfx, sting(1.3) * 0.6, a + D * 0.62, 0.7)
            if n == "mensaje": put(sfx, ding(), a + D * 0.06, 0.5); put(sfx, rechina_(D * 0.8), a + 0.3, 0.3)
            if n == "trapo": put(sfx, whoosh(0.4), a + 0.1, 0.4); put(sfx, susurro(1.2) * 0.12, a + D * 0.36, 0.3)
            if n == "atras":
                put(sfx, step(), a + 0.1, 0.5)
                for q in (0.58, 0.72, 0.86): put(sfx, step() * 0.6, a + D * q, 0.4)    # pasos de mamá (pantuflas)
            if n == "mama":
                put(sfx, sting(1.4), a + D * 0.76, 0.9); put(sfx, boom(1.4, 60), a + D * 0.76, 0.45)
                put(sfx, buzz(D * 0.14) * 0.3, a + D * 0.88, 0.5)                       # la luz que parpadea
            if n == "final": put(sfx, sting(1.4), a + D * 0.05, 0.8); put(sfx, clinc_(1900), a + D * 0.5, 0.5)
            continue
        # ---- 3AM · 58 (Santa llama dos veces) ----  tono de videollamada (agudo), cascabeles, viento del tejado, el pitido
        #      de la cámara, crujidos agudos sobre el techo (sin golpes graves) y un solo golpe en el final
        if os.environ.get("EP") == "3am58":
            def tono_(d):                                  # tono de videollamada: tres notas agudas que se repiten
                tt = T(d); f = np.where((tt % 1.2) < 0.2, 880, np.where((tt % 1.2) < 0.4, 1175, 1320))
                x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.14 * ((tt % 1.2) < 0.6)
                return x * np.exp(-((tt % 0.2) * 8))
            def cascabel_(d):                              # cascabeles (ruido agudo a ráfagas)
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 4000, 9000) * (np.sin(2 * np.pi * 7 * tt) > 0.6) * 0.18
            def viento_(d):
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 200, 1400) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.2 * tt)) * 0.11
            def cruje_(f0=700):                            # crujido de teja/madera (agudo, sin golpe)
                tt = T(0.35); f = f0 * (1 + 0.4 * np.sin(2 * np.pi * 9 * tt))
                x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (rng.random(len(tt)) > 0.55)
                return bp(x.astype(float), 500, 3000) * np.sin(np.pi * tt / 0.35) * 0.12
            if n == "llama": put(sfx, sting(1.2) * 0.5, a, 0.6); put(sfx, tono_(D), a, 0.7)
            if n == "ocho": put(sfx, cascabel_(1.5), a + 0.1, 0.5); put(sfx, chime(), a + 0.3, 0.3)
            if n == "barba": put(sfx, viento_(D), a, 0.7); put(sfx, sting(1.3) * 0.5, a + D * 0.4, 0.6)
            if n == "techo": put(sfx, viento_(D), a, 1.0); put(sfx, static(D) * 0.15, a, 0.5)
            if n == "callas": put(sfx, beep(0.08, 1400) * 0.5, a + D * 0.48, 0.5); put(sfx, susurro(1.2) * 0.1, a + D * 0.2, 0.3)
            if n == "estrella": put(sfx, whoosh(0.5), a + 0.1, 0.6); put(sfx, sting(1.4) * 0.7, a + D * 0.58, 0.8)
            if n == "pasos":
                put(sfx, beep(0.3, 425) * 0.4, a + 0.05, 0.4)                  # se corta la llamada
                for j, q in enumerate((0.3, 0.48, 0.66)): put(sfx, cruje_(620 + 70 * j), a + D * q, 0.9)
                put(sfx, cascabel_(0.8), a + D * 0.82, 0.4)
            if n == "final": put(sfx, viento_(D), a, 0.6); put(sfx, sting(1.4), a + D * 0.05, 0.9); put(sfx, boom(1.4, 55), a + D * 0.05, 0.45)
            continue
        # ---- 3AM · 57 (El hermano que volvió de sorpresa) ----  viento de nevada, el timbre del fijo, la línea del cuartel,
        #      crujidos de escalera (agudos, sin golpes graves), tres toques en la puerta y hielo que cruje. Un solo golpe (el giro)
        if os.environ.get("EP") == "3am57":
            def viento_(d):                                # viento de nevada que entra por la puerta
                tt = T(d); return bp(rng.normal(0, 1, len(tt)), 200, 1400) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.17 * tt + 0.7)) * 0.12
            def ring_(d):                                  # timbre del teléfono de casa (dos tonos, 0,7 s de cada 1,4 s)
                tt = T(d); x = (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * 0.16 * (np.sin(2 * np.pi * 20 * tt) > 0)
                return x * ((tt % 1.4) < 0.7)
            def cruje_(f0=700):                            # crujido de escalón de madera (agudo, sin golpe)
                tt = T(0.35); f = f0 * (1 + 0.4 * np.sin(2 * np.pi * 9 * tt))
                x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (rng.random(len(tt)) > 0.55)
                return bp(x.astype(float), 500, 3000) * np.sin(np.pi * tt / 0.35) * 0.12
            def toc_():                                    # toque de nudillos en la puerta (madera, medio-agudo)
                tt = T(0.12); return bp(rng.normal(0, 1, len(tt)), 700, 2600) * np.exp(-tt * 55) * 0.6
            def hielo_(d):                                 # el hielo que cruje y se extiende
                tt = T(d); x = bp(rng.normal(0, 1, len(tt)), 2500, 9000) * (rng.random(len(tt)) > 0.985)
                return x * np.minimum(1, tt / d * 2) * 1.4
            if n == "puerta": put(sfx, sting(1.2) * 0.5, a, 0.6); put(sfx, viento_(D), a, 0.8); put(sfx, lp(ring_(1.4), 2500), a + 0.2, 0.25)
            if n == "manos": put(sfx, hielo_(D * 0.8), a + D * 0.25, 0.5); put(sfx, chime(), a + 0.2, 0.2)
            if n == "cena": put(sfx, susurro(1.2) * 0.12, a + D * 0.4, 0.4); put(sfx, sting(1.3) * 0.5, a + D * 0.75, 0.6)
            if n == "telefono": put(sfx, ring_(D * 0.62), a + 0.1, 0.9); put(sfx, beep(0.05, 600), a + D * 0.8, 0.5)
            if n == "nieve":
                put(sfx, static(D) * 0.25, a, 0.7); put(sfx, viento_(D), a, 1.0)
                put(sfx, sting(1.4) * 0.7, a + D * 0.58, 0.8)
            if n == "botas":
                for j in range(5): put(sfx, cruje_(650 + 60 * j), a + 0.5 + j * D * 0.17, 0.8)
                put(sfx, beep(0.3, 425) * 0.4, a + 0.05, 0.4)          # tono de colgado
            if n == "toca":
                for j, q in enumerate((0.05, 0.25, 0.4)): put(sfx, toc_(), a + q, 0.9)
                put(sfx, hielo_(D * 0.7), a + D * 0.3, 0.7); put(sfx, susurro(D * 0.4) * 0.15, a + D * 0.45, 0.4)
                put(sfx, sting(1.4), a + D * 0.84, 1.0); put(sfx, boom(1.4, 55), a + D * 0.84, 0.5)
            if n == "final": put(sfx, cruje_(420), a + 0.05, 0.8); put(sfx, cruje_(380), a + 0.35, 0.7); put(sfx, viento_(D), a, 0.6); put(sfx, sting(1.4), a + D * 0.2, 0.9)
            continue
        if os.environ.get("EP") == "3am56":
            def gruñido_(d, vol=1.0):                      # gruñido: ruido medio-grave con aspereza irregular, sin pulsos de bombo
                tt = T(d); x = bp(rng.normal(0, 1, len(tt)), 140, 900)
                rug = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * (27 + 4 * np.sin(2 * np.pi * 0.6 * tt)) * tt))
                sw = 0.7 + 0.3 * np.sin(2 * np.pi * 0.35 * tt + 1.3)
                x = x * rug * sw / (np.abs(x).max() + 1e-9)
                return x * np.minimum(1, tt * 3) * np.minimum(1, (d - tt) * 3) * 0.32 * vol
            def gemido_(d=0.9, f0=1050, f1=680):           # gemido agudo de perro asustado
                tt = T(d); f = np.linspace(f0, f1, len(tt)) * (1 + 0.03 * np.sin(2 * np.pi * 7 * tt))
                ph = 2 * np.pi * np.cumsum(f) / SR
                x = bp(np.sin(ph) + 0.3 * np.sin(2 * ph) + rng.normal(0, 0.15, len(tt)), 500, 3500)
                return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * tt / d) ** 1.5 * 0.16
            def guau_(f0=520, d=0.22):                     # ladrido corto
                tt = T(d); f = f0 * (1 + 0.6 * np.exp(-tt * 18)) * (1 - 0.25 * tt / d)
                x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + rng.normal(0, 1, len(tt)) * 0.35
                return bp(x, 300, 2600) * np.minimum(1, tt * 120) * np.exp(-tt * 9) * 0.5
            def vibra_(d=0.5):
                tt = T(d); return bp(np.sin(2 * np.pi * 170 * tt) * (np.sin(2 * np.pi * 6 * tt) > 0), 120, 900) * 0.25
            if n == "puerta": put(sfx, sting(1.2) * 0.5, a, 0.6); put(sfx, gruñido_(D), a, 0.9)
            if n == "nunca": put(sfx, guau_(560), a + 0.4, 0.35); put(sfx, guau_(600), a + 0.75, 0.3); put(sfx, chime(), a + 0.2, 0.25)
            if n == "tres":
                put(sfx, gruñido_(D * 0.7, 0.5), a, 0.5); put(sfx, riser(D * 0.5) * 0.4, a + D * 0.35, 0.5)
                put(sfx, sting(1.4) * 0.6, a + D * 0.8, 0.7)
            if n == "cama": put(sfx, gemido_(0.9), a + 0.2, 0.9); put(sfx, gemido_(1.1, 980, 620), a + 1.3, 0.8)
            if n == "mensaje": put(sfx, vibra_(0.5), a + 0.05, 0.9); put(sfx, beep(0.09, 1320), a + D * 0.12, 0.6); put(sfx, beep(0.12, 1760), a + D * 0.12 + 0.1, 0.6)
            if n == "calla":
                put(sfx, gruñido_(D * 0.5, 0.8), a, 0.7); put(sfx, guau_(480), a + D * 0.2, 0.4)
                put(sfx, susurro(D * 0.5) * 0.15, a + D * 0.45, 0.4); put(sfx, sting(1.2) * 0.4, a + D * 0.85, 0.5)
            if n == "entra":
                put(sfx, gemido_(0.8, 900, 560), a + 0.1, 0.7)               # y después, silencio: el perro ya no gruñe
                put(sfx, static(0.5), a + D * 0.5, 0.25)
                put(sfx, sting(1.4), a + D * 0.74, 1.0); put(sfx, boom(1.4, 55), a + D * 0.74, 0.6)
            if n == "final": put(sfx, sting(1.4), a + D * 0.2, 1.0); put(sfx, gemido_(1.2, 900, 520), a + D * 0.4, 0.5)
            continue
        if os.environ.get("EP") == "3am55":
            def nana_(d, lejos=0.0):                       # la nana tarareada por el altavoz del monitor (sin golpes)
                mel = [392, 330, 392, 330, 349, 294, 262, 294, 330, 262]
                tt = T(d); f = np.zeros(len(tt))
                for i in range(len(tt)): f[i] = mel[int(tt[i] / 0.55) % len(mel)]
                f = f * (1 + 0.012 * np.sin(2 * np.pi * 5.2 * tt))
                ph = 2 * np.pi * np.cumsum(f) / SR
                x = np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
                x = bp(x, 350, 2600 if lejos < 0.5 else 1200) * (0.6 + 0.4 * np.abs(np.sin(np.pi * tt / 0.55)))
                x = x / (np.abs(x).max() + 1e-9) * np.minimum(1, tt * 4) * np.minimum(1, (d - tt) * 4)
                return x * 0.22 + bp(rng.normal(0, 1, len(tt)), 2000, 6000) * 0.015
            def ronquido_(d=1.6):                          # un ronquido suave (ruido grave que sube y baja)
                tt = T(d); x = lp(rng.normal(0, 1, len(tt)), 260) * (1 + 0.6 * np.sin(2 * np.pi * 32 * tt))
                return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * tt / d) ** 2 * 0.18
            if n == "dos": put(sfx, nana_(D), a, 0.8); put(sfx, ronquido_(1.4), a + 0.2, 0.6); put(sfx, ronquido_(1.4), a + 2.8, 0.6)
            if n == "nana": put(sfx, nana_(D), a, 1.0)
            if n == "sacudes": put(sfx, nana_(D), a, 0.5); put(sfx, ronquido_(1.4), a + D * 0.4, 0.8)
            if n == "boca": put(sfx, ronquido_(1.2), a, 0.6); put(sfx, nana_(D * 0.7), a + D * 0.3, 0.9); put(sfx, susurro(D * 0.6) * 0.15, a + D * 0.35, 0.4)
            if n == "cara":
                put(sfx, nana_(D * 0.55), a, 0.7); put(sfx, riser(D * 0.6) * 0.4, a, 0.5)
                put(sfx, sting(1.2) * 0.6, a + D * 0.58, 0.8); put(sfx, static(0.3), a + D * 0.58, 0.5)
            if n == "voz": put(sfx, susurro(D) * 0.12, a, 0.3); put(sfx, sting(1.4) * 0.5, a + D * 0.42, 0.6)
            if n == "pasillo":
                put(sfx, static(0.4), a, 0.4); put(sfx, nana_(D * 0.65, lejos=1.0), a + D * 0.35, 0.9)
                put(sfx, sting(1.4) * 0.9, a + D * 0.55, 1.0); put(sfx, boom(1.4, 55), a + D * 0.55, 0.6)
            if n == "final": put(sfx, sting(1.4), a + D * 0.2, 1.0); put(sfx, nana_(D * 0.7, lejos=1.0) * 0.6, a + D * 0.25, 0.6)
            continue
        if os.environ.get("EP") == "3am54":
            def clin_(f0=2600, d=1.2):                     # copas de cristal que chocan (parciales agudos que se apagan)
                tt = T(d); x = sum(np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * (4 + 3 * i)) / (i + 1) for i, m in enumerate((1, 1.51, 2.27, 3.1)))
                return x * env(len(tt), 0.002) * 0.35
            def fiesta_(d):                                # gente riendo de fondo (murmullo, sin golpes)
                tt = T(d); x = bp(rng.normal(0, 1, len(tt)), 300, 2500)
                return x / (np.abs(x).max() + 1e-9) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * tt * 1.7))) * 0.18
            if n == "brindis":
                put(sfx, fiesta_(D), a, 0.6)
                for j in range(7): put(sfx, clin_(2300 + j * 140, 1.0), a + 0.3 + j * 0.03, 0.5)
            if n == "video": put(sfx, beep(0.09, 1320), a + D * 0.2, 0.5); put(sfx, beep(0.12, 1760), a + D * 0.2 + 0.1, 0.5)
            if n == "voz":
                put(sfx, fiesta_(D * 0.5), a, 0.7)
                put(sfx, susurro(1.0) * 0.3, a + D * 0.45, 0.4); put(sfx, sting(1.2) * 0.4, a + D * 0.45, 0.5)
            if n == "tres": put(sfx, susurro(D) * 0.05, a, 0.2)
            if n == "cuentas":
                for i in range(7): put(sfx, beep(0.07, 700 + i * 90), a + D * (0.18 + 0.62 * i / 6), 0.5 if i < 6 else 0.8)
            if n == "mano": put(sfx, riser(D * 0.6) * 0.4, a, 0.5); put(sfx, ding(), a + D * 0.6, 0.6)
            if n == "silla": put(sfx, susurro(D) * 0.08, a, 0.3)
            if n == "clin":
                put(sfx, riser(D * 0.6) * 0.5, a, 0.5); put(sfx, clin_(2600, 1.6), a + D * 0.6, 1.0)
                put(sfx, sting(1.4) * 0.9, a + D * 0.62, 1.0); put(sfx, boom(1.4, 55), a + D * 0.62, 0.6)
            if n == "final": put(sfx, sting(1.4), a + D * 0.2, 1.0); put(sfx, clin_(2400, 1.4) * 0.6, a + D * 0.25, 0.6)
            continue
        if os.environ.get("EP") == "3am53":
            toc_ = lambda: bp(rng.normal(0, 1, int(SR * 0.07)), 1400, 5200) * np.exp(-T(0.07) * 70) * 0.9   # palmas en el vidrio
            def cruje_(d=1.0):                             # el colchón que cruje (muelles), sin golpes
                tt = T(d); f = 180 + 90 * np.sin(np.pi * tt / d) + 30 * np.sin(2 * np.pi * 11 * tt)
                x = bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.7 * rng.normal(0, 1, len(tt))), 250, 2600)
                return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * tt / d) * 0.3
            def viento_(d):                                # viento frío detrás del vidrio
                tt = T(d); x = bp(rng.normal(0, 1, len(tt)), 300, 1200)
                return x / (np.abs(x).max() + 1e-9) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 2.7)) * 0.2
            if n == "dos":
                put(sfx, sting(1.2) * 0.4, a + 0.05, 0.6)
                put(sfx, beep(0.09, 1320), a + 1.9, 0.5); put(sfx, beep(0.12, 1760), a + 2.0, 0.5)
            if n == "ventana":
                put(sfx, viento_(D), a, 0.6)
                for q in (0.05, 0.25):
                    for j in range(3): put(sfx, toc_(), a + D * q + j * 0.12, 0.9)
            if n == "colchon": put(sfx, cruje_(0.8), a + 0.3, 0.4); put(sfx, susurro(D) * 0.05, a, 0.2)
            if n == "grupo": put(sfx, beep(0.09, 1320), a + D * 0.3, 0.6); put(sfx, beep(0.12, 1760), a + D * 0.3 + 0.1, 0.6)
            if n == "foto": put(sfx, ding(), a + D * 0.75, 0.6); put(sfx, riser(D * 0.6) * 0.3, a + D * 0.4, 0.4)
            if n == "cruje": put(sfx, cruje_(1.4), a + D * 0.15, 1.0); put(sfx, sting(1.2) * 0.5, a + D * 0.2, 0.6)
            if n == "pregunta": put(sfx, susurro(0.8) * 0.3, a + D * 0.4, 0.4)
            if n == "eres":
                put(sfx, riser(D * 0.6) * 0.5, a, 0.5); put(sfx, sting(1.4) * 0.9, a + D * 0.62, 1.0); put(sfx, boom(1.4, 55), a + D * 0.62, 0.7)
            if n == "final": put(sfx, sting(1.4), a + D * 0.2, 1.0)
            continue
        if os.environ.get("EP") == "3am52":
            def respira_(d):                               # respiración lenta de alguien dormido (ruido suave, sin golpes)
                tt = T(d); ciclo = np.clip(np.sin(2 * np.pi * tt / 3.2), 0, 1) ** 2
                x = bp(rng.normal(0, 1, len(tt)), 400, 1600)
                return x / (np.abs(x).max() + 1e-9) * ciclo * 0.25
            toc_ = lambda: bp(rng.normal(0, 1, int(SR * 0.07)), 1400, 5200) * np.exp(-T(0.07) * 70) * 0.9   # palmas en el vidrio
            if n == "dos":
                put(sfx, sting(1.2) * 0.4, a + 0.05, 0.6)
                put(sfx, beep(0.09, 1320), a + 2.05, 0.6); put(sfx, beep(0.12, 1760), a + 2.15, 0.6)
                put(sfx, respira_(D), a, 0.4)
            if n == "clave": put(sfx, beep(0.08, 1500), a + D * 0.55, 0.5); put(sfx, susurro(D) * 0.05, a, 0.2)
            if n == "villancico": put(sfx, beep(0.09, 1320), a + 0.05, 0.6); put(sfx, ding(), a + D * 0.5, 0.6)
            if n == "cuarto": put(sfx, respira_(D), a, 0.7)
            if n == "despierta": put(sfx, sting(1.2) * 0.7, a + D * 0.25, 0.8); put(sfx, susurro(0.8) * 0.3, a + D * 0.5, 0.4)
            if n == "vidrio":
                for q in (0.1, 0.4):
                    for j in range(3): put(sfx, toc_(), a + D * q + j * 0.12, 0.9)
                put(sfx, beep(0.09, 1320), a + D * 0.6, 0.5)
            if n == "sonrie":
                put(sfx, riser(D * 0.6) * 0.5, a, 0.5); put(sfx, sting(1.4) * 0.9, a + D * 0.7, 1.0); put(sfx, boom(1.4, 55), a + D * 0.7, 0.7)
            if n == "final": put(sfx, sting(1.4), a + D * 0.2, 1.0)
            continue
        if os.environ.get("EP") == "3am51":
            def ronca_(d):                                 # ronquidos lejanos, detrás de una puerta (ruido medio, sin golpes)
                tt = T(d); ciclo = np.clip(np.sin(2 * np.pi * tt / 2.6), 0, 1) ** 1.5
                x = bp(rng.normal(0, 1, len(tt)) * (1 + 0.6 * np.sin(2 * np.pi * 38 * tt)), 220, 900)
                return x / (np.abs(x).max() + 1e-9) * ciclo * 0.35
            toc_ = lambda: bp(rng.normal(0, 1, int(SR * 0.07)), 1400, 5200) * np.exp(-T(0.07) * 70) * 0.9   # nudillos en el vidrio
            def chirrido_(d=1.2):                          # la puerta del cuarto que se abre
                tt = T(d); f = 320 + 200 * np.sin(np.pi * tt / d) + 25 * np.sin(2 * np.pi * 17 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.5 * rng.normal(0, 1, len(tt))), 300, 3000) * np.sin(np.pi * tt / d) * 0.2
            if n == "dos":
                put(sfx, sting(1.2) * 0.4, a + 0.05, 0.6)
                put(sfx, beep(0.09, 1320), a + 2.1, 0.6); put(sfx, beep(0.12, 1760), a + 2.2, 0.6)
                put(sfx, ronca_(D * 0.4), a + D * 0.6, 0.5)
            if n == "puerta": put(sfx, chime() * 0.4, a + 0.1, 0.5); put(sfx, susurro(D) * 0.05, a, 0.2)
            if n == "pasillo": put(sfx, chirrido_(D * 0.4), a + D * 0.22, 0.7)
            if n == "susurro": put(sfx, susurro(0.8) * 0.3, a + 0.1, 0.5); put(sfx, sting(1.2) * 0.4, a + D * 0.38, 0.5)
            if n == "golpes":
                for q in (0.08, 0.35, 0.6):
                    for j in range(2): put(sfx, toc_(), a + D * q + j * 0.13, 0.9)
            if n == "ronquido":
                put(sfx, ronca_(D * 0.7), a + D * 0.3, 0.8); put(sfx, riser(D * 0.4) * 0.5, a + D * 0.55, 0.5)
            if n == "sonrie":
                put(sfx, ronca_(D), a, 0.4); put(sfx, sting(1.4) * 0.9, a + D * 0.45, 1.0); put(sfx, boom(1.4, 55), a + D * 0.45, 0.7)
            if n == "final": put(sfx, sting(1.4), a + D * 0.2, 1.0)
            continue
        if os.environ.get("EP") == "3am50":
            def dale_(n_=3):                               # "dale, dale, dale" tarareado lejos, en el patio vacío
                out_ = np.zeros(int(SR * 0.75 * n_ + SR)); pos = 0.0
                for i in range(n_):
                    for f0, d_ in ((440, 0.16), (392, 0.16) if i < n_ - 1 else (330, 0.45)):
                        tt = T(d_); f = f0 * 0.5 * (1 + 0.015 * np.sin(2 * np.pi * 5.5 * tt))
                        ph = 2 * np.pi * np.cumsum(f) / SR
                        v = sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 8)) * np.minimum(1, tt / 0.03) * np.minimum(1, (d_ - tt) / 0.05)
                        j = int(pos * SR); out_[j:j + len(v)] += v; pos += d_
                    pos += 0.75 - 0.32
                out_ = bp(out_ + rng.normal(0, 0.02, len(out_)), 300, 2600)
                return out_ / (np.abs(out_).max() + 1e-9) * 0.5
            tela_ = lambda d=0.35: bp(rng.normal(0, 1, int(SR * d)), 800, 5000) * np.sin(np.pi * T(d) / d) * 0.25   # roce de tela
            if n == "ventana": put(sfx, sting(1.2) * 0.4, a + 0.05, 0.6); put(sfx, susurro(D) * 0.06, a, 0.2)
            if n == "posada":
                put(sfx, chime() * 0.5, a + 0.1, 0.6); put(sfx, tela_(0.4), a + D * 0.2, 0.6)
                for i in range(3): put(sfx, whoosh(0.3), a + D * (0.45 + 0.13 * i), 0.5)
            if n == "canto":
                tp = a + D * 0.49
                put(sfx, dale_(3), tp, 0.55); put(sfx, susurro(D) * 0.05, a, 0.2)
            if n == "celular":
                put(sfx, beep(0.05, 1400), a + 0.15, 0.4)
                for q in (0.3, 0.72): put(sfx, beep(0.09, 1320), a + D * q, 0.6); put(sfx, beep(0.12, 1760), a + D * q + 0.1, 0.6)
                put(sfx, riser(D * 0.28) * 0.4, a + D * 0.72, 0.5)
            if n == "vuelve": put(sfx, sting(1.2) * 0.6, a + 0.05, 0.7); put(sfx, susurro(D * 0.6) * 0.15, a + D * 0.35, 0.4)
            if n == "cortina": put(sfx, tela_(D * 0.4) * 1.4, a + 0.1, 0.8)
            if n == "venda":
                tb = a + D * 0.12
                put(sfx, tela_(0.5), tb, 0.9); put(sfx, sting(1.4) * 0.9, tb + 0.5, 1.0); put(sfx, boom(1.4, 55), tb + 0.5, 0.8)
                put(sfx, susurro(D * 0.45) * 0.2, a + D * 0.55, 0.5)
            if n == "final": put(sfx, sting(1.4), a + D * 0.2, 1.0)
            continue
        if os.environ.get("EP") == "3am49":
            def chirrido_(d=1.2):                          # la puerta de atrás que se abre despacio
                tt = T(d); f = 300 + 220 * np.sin(np.pi * tt / d) + 25 * np.sin(2 * np.pi * 19 * tt)
                return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.5 * rng.normal(0, 1, len(tt))), 300, 3000) * np.sin(np.pi * tt / d) * 0.2
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * T(d))) * 0.14
            def canto_(dur):                               # el abuelo "cantando" (tarareo de "Noche de paz", 1818), como por el altavoz
                mel = [(392, 3), (440, 1), (392, 2), (330, 6), (392, 3), (440, 1), (392, 2), (330, 6), (587, 4), (587, 2), (494, 6),
                       (523, 4), (523, 2), (392, 6), (440, 4), (440, 2), (523, 3), (494, 1), (440, 2), (392, 3), (440, 1), (392, 2), (330, 6)]
                out_ = np.zeros(int(SR * dur) + 3 * SR); pos = 0.0
                for f0, n8 in mel:
                    d_ = n8 * 0.27
                    if pos >= dur: break
                    tt = T(d_); f = f0 * 0.5 * (1 + 0.012 * np.sin(2 * np.pi * 5.2 * tt))
                    ph = 2 * np.pi * np.cumsum(f) / SR
                    v = sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 9))
                    v = v * np.minimum(1, tt / 0.05) * np.minimum(1, (d_ - tt) / 0.06)
                    i = int(pos * SR); out_[i:i + len(v)] += v; pos += d_
                out_ = bp(out_[:int(SR * dur)] + rng.normal(0, 0.02, int(SR * dur)), 350, 3200)
                return out_ / (np.abs(out_).max() + 1e-9) * 0.5
            if n == "nota":
                put(sfx, buzz(0.5) * 0.35, a, 0.5); put(sfx, beep(0.09, 1320), a + D * 0.45, 0.6); put(sfx, beep(0.12, 1760), a + D * 0.45 + 0.1, 0.6)
                put(sfx, sting(1.2) * 0.4, a + 0.05, 0.6)
            if n == "recuerdo": put(sfx, chime() * 0.5, a + 0.1, 0.6); put(sfx, chirrido_(0.9) * 0.6, a + 0.2, 0.5); put(sfx, viento_(D * 0.6), a, 0.5)
            if n == "canta":
                tp = a + D * 0.15
                put(sfx, beep(0.04, 900), tp - 0.05, 0.4)
                fin_ = cuts["susurro"][0] + 0.22 * (cuts["susurro"][1] - cuts["susurro"][0])
                put(sfx, canto_(fin_ - tp), tp, 0.55)
            if n == "mama": put(sfx, susurro(D) * 0.06, a, 0.2)
            if n == "susurro":
                tc = a + D * 0.22
                put(sfx, glitch(0.35) * 0.7, tc, 0.7); put(sfx, susurro(D * 0.6) * 0.18, tc + 0.3, 0.4)
                put(sfx, sting(1.2) * 0.6, a + D * 0.8, 0.7)
            if n == "mira": put(sfx, riser(D * 0.6) * 0.45, a + D * 0.3, 0.5); put(sfx, viento_(D * 0.5), a + D * 0.4, 0.5)
            if n == "puerta":
                put(sfx, chirrido_(D * 0.4), a + 0.1, 0.9); put(sfx, viento_(D), a + 0.2, 0.8)
                put(sfx, riser(D * 0.4) * 0.5, a + D * 0.42, 0.6)
                put(sfx, sting(1.4) * 0.9, a + D * 0.8, 1.0); put(sfx, boom(1.4, 55), a + D * 0.8, 0.9)
            if n == "final": put(sfx, viento_(D * 0.6), a, 0.4); put(sfx, sting(1.4), a + D * 0.2, 1.0)
            continue
        if os.environ.get("EP") == "3am48":
            ping_ = lambda: np.concatenate([beep(0.09, 1320), np.zeros(int(SR * 0.01)), beep(0.12, 1760)])   # alguien se une a la llamada
            if n == "llamada": put(sfx, sting(1.2) * 0.45, a, 0.7); put(sfx, susurro(D) * 0.08, a, 0.25)
            if n == "brindis":
                put(sfx, chime() * 0.35, a + 0.1, 0.6)
                for i in range(4): put(sfx, beep(0.06, 900 + 120 * i), a + D * (0.42 + 0.13 * i), 0.35)
            if n == "tres": put(sfx, beep(0.05, 600), a + D * 0.1, 0.3); put(sfx, susurro(D) * 0.1, a + D * 0.4, 0.3)
            if n == "cinco":
                put(sfx, ping_(), a + D * 0.58, 0.7); put(sfx, sting(1.2) * 0.7, a + D * 0.58 + 0.2, 0.8)
            if n == "cama": put(sfx, susurro(D) * 0.14, a, 0.35); put(sfx, sting(1.0) * 0.5, a + D * 0.55, 0.6)
            if n == "mama": put(sfx, riser(D * 0.5) * 0.35, a + D * 0.3, 0.5)
            if n == "mano":
                for i in range(int(D * 0.86 / 0.7)): put(sfx, step() * 0.5, a + 0.2 + i * 0.7, 0.5)
                put(sfx, riser(D * 0.6) * 0.5, a + D * 0.25, 0.6); put(sfx, sting(1.4) * 0.9, a + D * 0.86, 1.0)
                put(sfx, boom(1.4, 55), a + D * 0.86, 0.9)
            if n == "final": put(sfx, susurro(D * 0.5) * 0.15, a, 0.3); put(sfx, sting(1.4), a + D * 0.1, 1.0)
            continue
        if os.environ.get("EP") == "3am47":
            papel_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 2000, 6000) * np.clip(np.sin(2 * np.pi * 3 * T(d)), 0, 1) * 0.3   # la carta que se desliza
            if n == "reyes": put(sfx, sting(1.2) * 0.5, a, 0.8); put(sfx, chime() * 0.4, a + 0.2, 0.6)
            if n == "zapatos": put(sfx, chime() * 0.3, a + D * 0.3, 0.5); put(sfx, papel_(0.5), a + D * 0.6, 0.4)
            if n == "pasos":
                for i in range(int(D / 0.6)): put(sfx, step() * 0.7, a + 0.15 + i * 0.6, 0.6)
                put(sfx, susurro(D) * 0.1, a, 0.3)
            if n == "tres":
                for i in range(3): put(sfx, step() * 0.5, a + 0.3 + i * 0.5, 0.5)
                put(sfx, riser(D * 0.5) * 0.4, a + D * 0.5, 0.5); put(sfx, sting(1.0) * 0.6, a + D * 0.75, 0.7)
            if n == "cuenta":
                for i in range(3): put(sfx, beep(0.06, 700), a + 0.15 + i * D * 0.09, 0.4)
                put(sfx, sting(1.2) * 0.8, a + 0.2 + 3 * D * 0.09, 0.9)
            if n == "cuarto": put(sfx, susurro(D) * 0.15, a, 0.35); put(sfx, sting(1.0) * 0.5, a + D * 0.3, 0.6)
            if n == "carta":
                put(sfx, papel_(0.8), a + D * 0.3, 0.6); put(sfx, riser(D * 0.4) * 0.5, a + D * 0.2, 0.6)
                put(sfx, sting(1.4) * 0.9, a + D * 0.6, 1.0); put(sfx, boom(1.4, 55), a + D * 0.6, 0.9)
            if n == "final": put(sfx, susurro(D * 0.5) * 0.15, a, 0.3); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        if os.environ.get("EP") == "3am46":
            def obtur_():                                                                     # el obturador y el zumbido del flash
                x = T(0.5)
                clic = bp(rng.normal(0, 1, len(x)), 2000, 7000) * (np.exp(-x * 90) + 0.7 * np.exp(-np.clip(x - 0.08, 0, None) * 90) * (x > 0.08))
                return clic * 0.8 + np.sin(2 * np.pi * (3000 + 3000 * x) * x) * np.exp(-x * 6) * 0.08
            zumbido_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 90, 180) * 0.25            # el motor del refri
            if n == "foto": put(sfx, sting(1.2) * 0.45, a, 0.7)
            if n == "guante": put(sfx, susurro(D) * 0.1, a, 0.3); put(sfx, sting(1.0) * 0.5, a + D * 0.5, 0.6)
            if n == "agua": put(sfx, zumbido_(D), a, 0.5); put(sfx, whoosh(0.4), a + 0.1, 0.4)
            if n == "cambio": put(sfx, zumbido_(D), a, 0.3); put(sfx, glitch(0.5) * 0.4, a + D * 0.5 - 0.4, 0.5); put(sfx, sting(1.2) * 0.7, a + D * 0.5, 0.8)
            if n == "pijama": put(sfx, riser(D * 0.6) * 0.4, a, 0.5); put(sfx, sting(1.0) * 0.6, a + D * 0.65, 0.7)
            if n == "sala": put(sfx, susurro(D) * 0.14, a, 0.35)
            if n == "hombro":
                put(sfx, riser(D * 0.7) * 0.5, a + D * 0.15, 0.6); put(sfx, sting(1.4) * 0.9, a + D * 0.92, 1.0)
                put(sfx, obtur_(), a + D * 0.92, 1.0); put(sfx, boom(1.4, 55), a + D * 0.92, 0.8)
            if n == "final": put(sfx, susurro(D * 0.5) * 0.15, a, 0.3); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        if os.environ.get("EP") == "3am45":
            tela_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 900, 4000) * np.clip(np.sin(2 * np.pi * 1.4 * T(d)), 0, 1) * 0.35   # la manta que roza
            if n == "arropa": put(sfx, sting(1.2) * 0.45, a, 0.7); put(sfx, tela_(0.8), a + 0.3, 0.5)
            if n == "siempre": put(sfx, tela_(0.6), a + D * 0.6, 0.4)
            if n == "noche": put(sfx, susurro(D) * 0.12, a, 0.3); put(sfx, tela_(0.9), a + D * 0.3, 0.6)
            if n == "cuenta": put(sfx, susurro(D) * 0.15, a, 0.35); put(sfx, sting(1.2) * 0.8, a + D * 0.74, 0.9)
            if n == "cuatro": put(sfx, riser(D * 0.8) * 0.4, a + D * 0.2, 0.5)
            if n == "movil": put(sfx, glitch(0.25) * 0.3, a + D * 0.2, 0.4); put(sfx, sting(1.0) * 0.6, a + D * 0.64, 0.7)
            if n == "manta":
                put(sfx, tela_(D * 0.8), a, 0.6); put(sfx, riser(D * 0.6) * 0.5, a + D * 0.2, 0.6)
                put(sfx, sting(1.4) * 0.9, a + D * 0.8, 1.0); put(sfx, boom(1.4, 55), a + D * 0.8, 0.9)
            if n == "final": put(sfx, susurro(D * 0.5) * 0.15, a, 0.3); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        if os.environ.get("EP") == "3am44":
            def cascabel_(f0=3100):                                                           # el cascabel del gorro del duende
                x = T(0.5); return sum(np.sin(2 * np.pi * f0 * m * x) * (0.6 ** i) for i, m in enumerate((1, 1.52, 2.31))) * np.exp(-x * 9) * 0.22
            tela_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 900, 4000) * np.clip(np.sin(2 * np.pi * 1.7 * T(d)), 0, 1) * 0.35
            if n == "almohada": put(sfx, sting(1.2) * 0.5, a, 0.8); put(sfx, cascabel_(), a + 0.15, 0.6)
            if n == "titere": put(sfx, tela_(0.5), a + 0.2, 0.4); put(sfx, cascabel_(3300), a + D * 0.45, 0.5)
            if n == "confiesa": put(sfx, susurro(D) * 0.12, a, 0.3); put(sfx, sting(1.0) * 0.6, a + D * 0.45, 0.7)
            if n == "cerca":
                for q in (0.0, 0.33, 0.66): put(sfx, cascabel_(2900 + 300 * q), a + D * q + 0.05, 0.6)
                put(sfx, riser(D * 0.4) * 0.4, a + D * 0.6, 0.5)
            if n == "peso": put(sfx, tela_(0.6), a + D * 0.55, 0.6); put(sfx, cascabel_(2700), a + D * 0.7, 0.5); put(sfx, susurro(D) * 0.12, a, 0.3)
            if n == "pregunta": put(sfx, riser(D * 0.5) * 0.4, a, 0.5); put(sfx, tela_(0.4), a + D * 0.57, 0.6)
            if n == "pesa": put(sfx, tela_(0.5), a + 0.1, 0.5); put(sfx, sting(1.2) * 0.7, a + D * 0.64, 0.8)
            if n == "brazo":
                put(sfx, sting(1.4) * 0.9, a + D * 0.45, 1.0); put(sfx, boom(1.4, 55), a + D * 0.45, 0.9); put(sfx, susurro(D) * 0.18, a + D * 0.5, 0.4)
            if n == "final": put(sfx, cascabel_(2600), a + 0.2, 0.5); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        if os.environ.get("EP") == "3am43":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            viento_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 500) * 0.35
            if n == "abuela":
                put(sfx, sting(1.2) * 0.5, a, 0.7); put(sfx, vibra_(0.45), a + 0.05, 0.8); put(sfx, vibra_(0.45), a + 1.25, 0.8)
            if n == "nieve": put(sfx, viento_(D), a, 0.45)
            if n == "abreme": put(sfx, viento_(D), a, 0.35); put(sfx, sting(1.0) * 0.5, a + D * 0.8, 0.6)
            if n == "sofa": put(sfx, susurro(D) * 0.12, a, 0.3); put(sfx, riser(1.6) * 0.4, a + D * 0.5, 0.5)
            if n == "ventana":
                put(sfx, whoosh(0.3), a + D * 0.3 - 0.25, 0.9); put(sfx, glitch(0.3) * 0.4, a + D * 0.3, 0.5); put(sfx, viento_(D * 0.7), a + D * 0.3, 0.3)
            if n == "vacio": put(sfx, sting(1.2) * 0.7, a + D * 0.45, 0.8); put(sfx, viento_(D), a, 0.25)
            if n == "detras":
                put(sfx, riser(D * 0.6) * 0.5, a, 0.6); put(sfx, sting(1.4) * 0.9, a + D * 0.6, 1.0); put(sfx, boom(1.4, 55), a + D * 0.6, 0.9)
            if n == "final": put(sfx, viento_(D * 0.5) * 0.4, a, 0.4); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        if os.environ.get("EP") == "3am42":
            def clink_(f0=2600):                                                              # porcelana que tintinea
                x = T(0.4); return (np.sin(2 * np.pi * f0 * x) + 0.6 * np.sin(2 * np.pi * f0 * 1.47 * x)) * np.exp(-x * 14) * 0.3
            def arrastre_(d):                                                                 # porcelana arrastrándose, a tirones
                x = bp(rng.normal(0, 1, int(SR * d)), 700, 3200)
                return x * np.clip(np.sin(2 * np.pi * 2.2 * T(d)), 0, 1) ** 2 * 0.5
            if n == "nacimiento":
                put(sfx, sting(1.2) * 0.5, a, 0.8); put(sfx, clink_(), a + 0.1, 0.6)
            if n == "mira":
                put(sfx, arrastre_(0.6) * 0.5, a + 0.3, 0.4); put(sfx, riser(1.6) * 0.4, a + D * 0.5, 0.5)
            if n == "cuentas":
                put(sfx, clink_(2400), a + D * 0.5, 0.7); put(sfx, clink_(2900), a + D * 0.72, 0.7)
            if n == "mama":
                put(sfx, susurro(D) * 0.15, a, 0.3); put(sfx, sting(1.0) * 0.6, a + 1.6, 0.7)
            if n == "arrastre":
                put(sfx, arrastre_(D), a, 0.75); put(sfx, susurro(D) * 0.15, a, 0.3)
            if n == "cuenta":
                for k_ in range(3): put(sfx, clink_(2300 + 300 * k_), a + D * (0.3 + 0.12 * k_), 0.6)
                put(sfx, sting(1.3) * 0.8, a + D * 0.86, 0.9); put(sfx, boom(1.4, 55), a + D * 0.86, 0.9)
            if n == "vacia":
                put(sfx, chime() * 0.3, a + 0.2, 0.3)
            if n == "pijama":
                put(sfx, clink_(), a + 0.3, 0.5); put(sfx, sting(1.2) * 0.7, a + D * 0.6, 0.8)
            if n == "final": put(sfx, arrastre_(D * 0.4) * 0.4, a, 0.4); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        if os.environ.get("EP") == "3am41":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            def dingdong_():                                                                   # el timbre: dos notas
                a_ = T(0.5); b_ = T(0.9)
                return np.concatenate([np.sin(2 * np.pi * 784 * a_) * np.exp(-a_ * 5), np.sin(2 * np.pi * 622 * b_) * np.exp(-b_ * 3.5)]) * 0.35
            def cascabeles_(d):                                                                # cascabeles lejanos, lentos
                x = bp(rng.normal(0, 1, int(SR * d)), 5000, 9000)
                return x * (np.sin(2 * np.pi * 3.2 * T(d)) > 0.55) * 0.25
            viento_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 500) * 0.35
            if n == "timbre":
                put(sfx, dingdong_(), a, 0.9); put(sfx, sting(1.2) * 0.5, a + 0.05, 0.7)
            if n == "saluda":
                put(sfx, cascabeles_(D), a, 0.35); put(sfx, viento_(D), a, 0.3)
            if n == "foto":
                put(sfx, chime() * 0.4, a + 0.2, 0.4)
            if n == "mensaje":
                put(sfx, beep(0.06, 1200) * 0.4, a + 0.3, 0.5)
                put(sfx, vibra_(0.4), a + 1.55, 0.8); put(sfx, vibra_(0.4), a + 3.7, 0.8); put(sfx, sting(1.0) * 0.6, a + 3.75, 0.8)
            if n == "traje":
                put(sfx, susurro(D) * 0.15, a, 0.3); put(sfx, sting(1.2) * 0.6, a + 4.2, 0.8)
            if n == "vacio":
                put(sfx, glitch(0.6) * 0.5, a, 0.6); put(sfx, viento_(D), a, 0.35); put(sfx, riser(2.0) * 0.4, a + 1.6, 0.5)
            if n == "abre":
                put(sfx, portazo(1.2) * 0.4, a + 0.2, 0.5); put(sfx, viento_(D), a + 0.3, 0.5); put(sfx, cascabeles_(D - 0.5), a + 0.8, 0.5)
            if n == "mira":
                put(sfx, cascabeles_(1.6), a, 0.4); put(sfx, sting(1.3) * 0.8, a + 2.2, 0.9); put(sfx, boom(1.4, 55), a + 2.25, 0.9)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, dingdong_(), a + 0.3, 0.6); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        if os.environ.get("EP") == "3am40":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            pagina_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 1500, 6000) * np.exp(-T(0.35) * 9) * 0.35   # pasar página
            if n == "cuento":
                put(sfx, sting(1.2) * 0.5, a, 0.9); put(sfx, pagina_(), a + 1.3, 0.5); put(sfx, pagina_(), a + 3.2, 0.5)
            if n == "pared":
                put(sfx, susurro(D) * 0.25, a + 0.2, 0.4)
            if n == "mensaje":
                put(sfx, beep(0.06, 1200) * 0.4, a + 0.3, 0.5)
                put(sfx, vibra_(0.4), a + 2.2, 0.8); put(sfx, vibra_(0.4), a + 4.3, 0.8); put(sfx, sting(1.0) * 0.6, a + 4.35, 0.8)
            if n == "hermano":
                put(sfx, susurro(1.5) * 0.3, a, 0.4); put(sfx, sting(1.0) * 0.7, a + 2.45, 0.8)
            if n == "pasillo":
                for i in range(5): put(sfx, step() * 0.35, a + 0.4 + i * 0.85, 0.4)
                put(sfx, pagina_(), a + 1.4, 0.4); put(sfx, pagina_(), a + 2.6, 0.4)
            if n == "asoma":
                put(sfx, beep(0.25, 440) * 0.3, a + 1.0, 0.4); put(sfx, sting(0.9) * 0.6, a + 2.0, 0.7)
            if n == "mira":
                put(sfx, riser(1.6) * 0.4, a + 0.3, 0.4); put(sfx, sting(1.3) * 0.8, a + 1.9, 0.9)
            if n == "voz":
                put(sfx, susurro(1.2) * 0.4, a + 0.4, 0.5); put(sfx, boom(1.4, 55), a + D - 0.55, 1.0)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am39":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            def bip_(): t_ = T(0.16); return np.sin(2 * np.pi * 2600 * t_) * np.exp(-t_ * 14) * 0.3          # el rastreador
            tierra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 900) * (rng.random(int(SR * d)) > 0.97) * 0.8   # tierra que cae
            if n == "app":
                put(sfx, sting(1.2) * 0.5, a, 0.9); put(sfx, vibra_(0.4), a + 0.1, 0.8)
                put(sfx, beep(0.08, 900) * 0.4, a + 2.6, 0.5); put(sfx, sting(1.0) * 0.6, a + 4.5, 0.8)
            if n == "mochila":
                put(sfx, tierra_(D), a, 0.6); put(sfx, sting(0.9) * 0.6, a + 2.1, 0.7)
            if n == "camina":
                for i in range(8): put(sfx, beep(0.04, 700) * 0.25, a + 0.6 + i * 0.6, 0.4)
                put(sfx, heartbeat(D, 70) * 0.35, a + 0.3, 0.4)
            if n == "casa":
                for i in range(3): put(sfx, beep(0.04, 800 + 150 * i) * 0.3, a + 0.3 + i * 0.4, 0.4)
                put(sfx, sting(1.2) * 0.8, a + 1.6, 0.9); put(sfx, boom(1.6, 55), a + 1.6, 1.0)
            if n == "alerta":
                put(sfx, vibra_(0.9), a + 0.1, 0.9); put(sfx, beep(0.12, 1200) * 0.4, a + 0.2, 0.5)
                put(sfx, vibra_(0.6), a + 3.9, 0.9); put(sfx, sting(1.0) * 0.6, a + 4.2, 0.8)
            if n == "sonar":
                put(sfx, beep(0.05, 1500) * 0.4, a + 1.0, 0.5)
                for tt in (0.15, 0.75, 1.35, 1.95, 2.55): put(sfx, bip_(), a + 1.95 + tt, 0.9)
                put(sfx, riser(2.4) * 0.4, a + 2.0, 0.4)
            if n == "mano":
                put(sfx, tierra_(2.6), a + 0.4, 0.6); put(sfx, bp(rng.normal(0, 1, int(SR * 1.6)), 200, 700) * 0.2, a + 1.4, 0.5)
                for tt in (0.5, 1.7, 2.9, 4.1): put(sfx, bip_() * 0.6, a + tt, 0.7)
                put(sfx, sting(0.9) * 0.6, a + 3.0, 0.7)
            if n == "voz": put(sfx, sting(1.4) * 0.8, a, 0.9); put(sfx, susurro(1.2) * 0.4, a + 0.8, 0.5)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am38":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            def gota_(): t_ = T(0.12); return np.sin(2 * np.pi * (1400 - 5000 * t_) * t_) * np.exp(-t_ * 45) * 0.35
            def riic_(): t_ = T(0.22); return np.sin(2 * np.pi * (2300 + 900 * np.sin(t_ * 40)) * t_) * np.exp(-t_ * 9) * 0.25   # suela que rechina
            if n == "entrada":
                put(sfx, sting(1.2) * 0.5, a, 0.9)
                for i in range(6): put(sfx, gota_(), a + 0.3 + i * 0.75, 0.5)
                for i in range(3): put(sfx, beep(0.05, 800 + 120 * i) * 0.5, a + 2.1 + 0.3 * i, 0.5)
                put(sfx, sting(1.0) * 0.7, a + 3.3, 0.8)
            if n == "mojados":
                for i in range(6): put(sfx, gota_(), a + 0.2 + i * 0.7, 0.5)
                put(sfx, step() * 0.5, a + 2.3, 0.5); put(sfx, sting(0.9) * 0.6, a + 3.75, 0.7)
            if n == "tuyos":
                for tt in (0.7, 1.6, 2.5): put(sfx, riic_(), a + tt, 0.8)
                put(sfx, sting(1.0) * 0.7, a + 3.85, 0.8)
            if n == "rechinan":
                for tt in (1.2, 2.55, 3.25, 4.2, 4.9): put(sfx, step() * 0.4, a + tt - 0.03, 0.4); put(sfx, riic_(), a + tt, 0.8)
                put(sfx, heartbeat(D, 80) * 0.4, a + 0.5, 0.4)
            if n == "mama": put(sfx, vibra_(0.3), a + 0.7, 0.8); put(sfx, vibra_(0.3), a + 2.9, 0.8)
            if n == "cierra":
                for i in range(3): put(sfx, riic_() * 0.7, a + 2.1 + i * 0.55, 0.6)
                put(sfx, riser(1.5) * 0.5, a + 2.8, 0.4); put(sfx, portazo(1.2), a + 4.28, 1.0); put(sfx, boom(1.6, 55), a + 4.28, 1.0)
            if n == "giran":
                put(sfx, bp(rng.normal(0, 1, int(SR * 2.2)), 300, 1400) * 0.25, a + 0.4, 0.5); put(sfx, riser(2.4) * 0.5, a + 0.4, 0.4)
                put(sfx, sting(1.0) * 0.7, a + 3.1, 0.8)
            if n == "tuvoz": put(sfx, sting(1.4) * 0.8, a, 0.9); put(sfx, susurro(1.2) * 0.4, a + 0.9, 0.5)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am37":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            toc_ = lambda: np.concatenate([lp(rng.normal(0, 1, int(SR * 0.05)), 400) * np.linspace(1, 0, int(SR * 0.05)), np.zeros(int(SR * 0.02))]) * 1.4   # nudillos en la puerta
            gota_ = lambda: beep(0.04, 1500) * 0.4
            manija_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 900, 2600) * np.linspace(0.3, 1, int(SR * d)) * 0.6
            if n == "puerta":
                put(sfx, sting(1.2) * 0.5, a, 0.9); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.08, a, 0.5)   # vapor / extractor
                for tt in (0.15, 0.45, 0.75, 2.3, 2.6): put(sfx, toc_(), a + tt, 0.9)
            if n == "letra":
                for i in range(5): put(sfx, gota_(), a + 0.4 + i * 0.8, 0.5)
                put(sfx, riser(D * 0.4) * 0.4, a + D * 0.55, 0.4)
            if n == "voz":
                for tt in (0.1, 0.35, 2.1, 2.35): put(sfx, toc_(), a + tt, 0.9)
            if n == "celular": put(sfx, beep(0.06, 1100) * 0.5, a + 0.25, 0.5); put(sfx, vibra_(0.35), a + 1.8, 0.8)
            if n == "dudas": put(sfx, sting(0.8) * 0.5, a + 0.15, 0.6); put(sfx, beep(0.08, 900) * 0.5, a + 1.65, 0.5)
            if n == "vapor":
                put(sfx, lp(rng.normal(0, 1, int(SR * 2.6)), 500) * 0.2, a, 0.5); put(sfx, riser(2.4) * 0.5, a + 2.6, 0.4)
                for i in range(4): put(sfx, gota_(), a + 0.5 + i * 0.6, 0.5)
                put(sfx, sting(1.2) * 0.8, a + 4.95, 0.9)
            if n == "sombra":
                for i in range(8): put(sfx, beep(0.02, 2400) * 0.25, a + 0.9 + i * 0.32, 0.3)   # teclea
                put(sfx, heartbeat(D, 90) * 0.5, a + 0.5, 0.5); put(sfx, sting(1.0) * 0.6, a + 4.15, 0.8)
            if n == "manija":
                put(sfx, vibra_(0.4), a + 0.1, 0.8); put(sfx, susurro(1.0) * 0.4, a + 2.4, 0.5)
                put(sfx, manija_(0.5), a + 2.25 + 1.9, 0.9)
                put(sfx, boom(1.8, 50), a + 2.25 + 2.0, 1.2); put(sfx, sting(1.4), a + 2.25 + 2.0, 1.0); put(sfx, scream(1.0) * 0.3, a + 2.27 + 2.0, 0.5)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am36":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            chime_ = lambda: np.concatenate([beep(0.08, 880), beep(0.08, 1320), beep(0.12, 1760)]) * 0.6           # el asistente se activa
            cruje_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 300, 1200) * np.linspace(0.3, 1, int(SR * d)) * 0.4   # bisagra / madera
            if n == "puerta":
                put(sfx, sting(1.2) * 0.5, a, 0.9); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.12, a, 0.5)   # viento de la calle
                put(sfx, cruje_(0.8), a + 0.1, 0.6)
            if n == "asistente": put(sfx, vibra_(0.4), a, 0.8); put(sfx, chime_(), a + 0.2, 0.6)
            if n == "historial":
                for i in range(3): put(sfx, beep(0.05, 900), a + 0.2 + 0.35 * i, 0.4)
                put(sfx, sting(1.0) * 0.7, a + D * 0.56, 0.8); put(sfx, riser(D * 0.5) * 0.5, a + D * 0.5, 0.4)
            if n == "mensaje": put(sfx, vibra_(0.3), a + 0.05, 0.8); put(sfx, vibra_(0.3), a + D * 0.55, 0.8); put(sfx, heartbeat(D, 80) * 0.5, a + D * 0.5, 0.5)
            if n == "escalera":
                for i in range(5): put(sfx, step() * 0.45, a + 0.4 + i * 0.7, 0.5); put(sfx, cruje_(0.3) * 0.6, a + 0.45 + i * 0.7, 0.4)
            if n == "pregunta": put(sfx, chime_(), a + 0.1, 0.6); put(sfx, riser(D) * 0.5, a, 0.4)
            if n == "gritas":
                put(sfx, whoosh(0.3) * 0.5, a + 0.15, 0.5); put(sfx, susurro(1.0) * 0.5, a + D * 0.62, 0.6)
                put(sfx, sting(1.2) * 0.8, a + D * 0.8, 0.9)
            if n == "abraza":
                put(sfx, cruje_(0.9), a + 0.05, 0.6); put(sfx, heartbeat(D, 100) * 0.5, a + 0.3, 0.5)
                put(sfx, boom(1.8, 50), a + D * 0.65, 1.2); put(sfx, sting(1.4), a + D * 0.65, 1.0); put(sfx, scream(1.0) * 0.3, a + D * 0.66, 0.5)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am35":
            cruje_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 1800, 6000) * (0.4 + 0.6 * (rng.random(int(SR * d)) > 0.7)) * 0.45   # chasquido de walkie
            pip_ = lambda: np.concatenate([beep(0.06, 1400), beep(0.06, 1000)])                                                     # pitido de fin de transmisión
            tela_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 500, 2500) * np.linspace(0.2, 1, int(SR * d)) * np.exp(-T(d) * 0.5) * 0.35   # sábana que roza
            if n == "colchones":
                put(sfx, sting(1.2) * 0.5, a, 0.9); put(sfx, lp(rng.normal(0, 1, int(SR * 2.0)), 150) * 0.15, a, 0.5)
                put(sfx, cruje_(0.35), a + D * 0.72, 0.9)
            if n == "walkie": put(sfx, cruje_(0.3), a, 0.9); put(sfx, cruje_(0.2), a + 2.45, 0.8); put(sfx, pip_(), a + 2.55, 0.7); put(sfx, riser(D) * 0.5, a, 0.4)
            if n == "mesa":
                for i in range(5): put(sfx, beep(0.05, 1200 + 90 * i) * 0.6, a + 0.3 + i * 0.12, 0.5)
                put(sfx, heartbeat(D, 80) * 0.5, a + 0.6, 0.5)
            if n == "bultos":
                for i in range(5): put(sfx, beep(0.05, 700) * 0.5, a + 0.45 + i * 0.42, 0.5)
                put(sfx, sting(1.2) * 0.8, a + 3.15, 0.9); put(sfx, susurro(0.8) * 0.4, a + 3.3, 0.5)
            if n == "nombres":
                put(sfx, cruje_(0.3), a + 0.15, 0.8)
                for i in range(4): put(sfx, susurro(0.45) * 0.35, a + 2.0 + i * 0.8, 0.5)
            if n == "tunombre": put(sfx, riser(D) * 0.5, a, 0.4); put(sfx, susurro(0.6) * 0.4, a + 1.3, 0.4)
            if n == "sexto":
                put(sfx, tela_(1.9), a + 0.1, 0.8); put(sfx, susurro(1.2) * 0.5, a + 2.0, 0.6); put(sfx, heartbeat(D, 120) * 0.5, a + 0.5, 0.5)
                put(sfx, boom(1.8, 50), a + 4.4, 1.2); put(sfx, sting(1.4), a + 4.4, 1.0); put(sfx, scream(1.0) * 0.3, a + 4.42, 0.5)
            if n == "cinco": put(sfx, cruje_(0.3), a + 0.05, 0.9); put(sfx, pip_(), a + 2.05, 0.7); put(sfx, riser(D * 0.5) * 0.5, a + D * 0.5, 0.4)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am34":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            clac_ = lambda: np.concatenate([bp(rng.normal(0, 1, int(SR * 0.03)), 1500, 6000), np.zeros(int(SR * 0.04)), lp(rng.normal(0, 1, int(SR * 0.2)), 300) * np.linspace(1, 0, int(SR * 0.2))]) * 1.1   # cerrojo
            chirrido_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 700, 1600) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * T(d))) * np.linspace(0.3, 1, int(SR * d)) * 0.5   # palanca/bisagra
            if n == "alerta":
                put(sfx, sting(1.2) * 0.5, a, 0.9); put(sfx, vibra_(1.2), a + 0.05, 0.8)
                for i in range(3): put(sfx, beep(0.07, 1300 + 200 * i), a + 0.1 + i * 0.12, 0.5)     # pitidos del teclado
            if n == "escribes": put(sfx, whoosh(0.2) * 0.4, a + 0.25, 0.5); put(sfx, vibra_(0.3), a + D * 0.55, 0.8); put(sfx, beep(0.08, 900), a + D * 0.56, 0.5)
            if n == "codigo": put(sfx, vibra_(0.3), a + 0.05, 0.8); put(sfx, riser(D) * 0.6, a, 0.5); put(sfx, heartbeat(D, 80) * 0.5, a + 0.4, 0.5)
            if n == "dos":
                put(sfx, clac_(), a + 0.55, 1.2); put(sfx, beep(0.12, 520), a + 0.62, 0.6); put(sfx, vibra_(0.4), a + 0.7, 0.8)
                put(sfx, sting(1.0) * 0.6, a + 0.7, 0.7)
                for i in range(5): put(sfx, step() * 0.4, a + 1.0 + i * 0.35, 0.5)                      # pisadas mojadas
            if n == "cocina": put(sfx, riser(D * 0.55) * 0.5, a, 0.4); put(sfx, clac_() * 0.5, a + D * 0.42, 0.7); put(sfx, lp(rng.normal(0, 1, int(SR * D * 0.55)), 200) * 0.15, a + D * 0.42, 0.5)
            if n == "voz": put(sfx, heartbeat(D, 90) * 0.5, a, 0.5); put(sfx, sting(1.2), a + D * 0.83, 0.9); put(sfx, susurro(0.8) * 0.5, a + D * 0.84, 0.5)
            if n == "llegamos":
                put(sfx, riser(D) * 0.5, a, 0.4)
                for i in range(2): put(sfx, step() * 0.6, a + D * 0.7 + i * 0.3, 0.7)
            if n == "pomo":
                put(sfx, chirrido_(D * 0.37), a + D * 0.25, 0.7); put(sfx, susurro(1.0) * 0.5, a + 0.2, 0.5)
                put(sfx, boom(1.8, 50), a + D * 0.87, 1.2); put(sfx, sting(1.4), a + D * 0.87, 1.0); put(sfx, scream(1.0) * 0.3, a + D * 0.88, 0.5)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am33":
            clac_ = lambda: np.concatenate([bp(rng.normal(0, 1, int(SR * 0.02)), 2000, 7000), np.zeros(int(SR * 0.03)), lp(rng.normal(0, 1, int(SR * 0.25)), 150) * np.linspace(1, 0, int(SR * 0.25))]) * 1.0   # interruptor + zumbido que muere
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9
            if n == "apagon":
                put(sfx, sting(1.2) * 0.5, a, 0.9); put(sfx, lp(rng.normal(0, 1, int(SR * 1.5)), 120) * 0.25, a, 0.5)
                put(sfx, clac_(), a + 1.55, 1.2); put(sfx, boom(1.6, 50), a + 1.57, 1.0)
            if n == "calle": put(sfx, riser(D) * 0.5, a, 0.4); put(sfx, whoosh(0.6) * 0.5, a + 0.1, 0.5)
            if n == "audio": put(sfx, vibra_(0.4), a + 0.05, 0.8); put(sfx, beep(0.08, 900), a + 2.5, 0.6); put(sfx, static(2.3) * 0.08, a + 2.6, 0.4)
            if n == "oscuras": put(sfx, heartbeat(4, 80) * 0.6, a + 0.3, 0.6); put(sfx, susurro(1.0) * 0.4, a + D * 0.6, 0.4)
            if n == "senala": put(sfx, riser(D * 0.45), a, 0.5); put(sfx, boom(1.4, 55), a + D * 0.44, 1.0); put(sfx, sting(1.0) * 0.6, a + D * 0.44, 0.7)
            if n == "audio2": put(sfx, vibra_(0.4), a + 0.05, 0.8); put(sfx, beep(0.08, 900), a + 1.25, 0.6); put(sfx, static(2.1) * 0.1, a + 1.35, 0.5); put(sfx, heartbeat(5, 120), a + 1.4, 0.7)
            if n == "reflejo": put(sfx, riser(D), a, 0.5); put(sfx, susurro(1.2), a + D * 0.72, 0.7)
            if n == "cara":
                put(sfx, boom(2.0, 45), a + 1.7, 1.3); put(sfx, sting(1.4), a + 1.7, 1.0); put(sfx, scream(1.0) * 0.3, a + 1.72, 0.5)
                put(sfx, heartbeat(5, 140), a + 2.2, 0.7)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am32":
            rasga_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 900, 5000) * (rng.random(int(SR * d)) > 0.55) * np.linspace(1, 0.3, int(SR * d)) * 1.1   # cartón rasgándose
            carton_ = lambda: lp(rng.normal(0, 1, int(SR * 0.12)), 900) * np.linspace(1, 0, int(SR * 0.12)) * 0.9                                     # solapa que se abre
            click_ = lambda: np.concatenate([bp(rng.normal(0, 1, int(SR * 0.03)), 1500, 6000), np.zeros(int(SR * 0.05)), bp(rng.normal(0, 1, int(SR * 0.04)), 800, 4000)]) * 0.8  # obturador
            if n == "calendario": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, rasga_(0.5), a + 0.1, 0.8); put(sfx, carton_(), a + 0.15, 0.8)
            if n == "cosas": put(sfx, riser(D) * 0.6, a, 0.5); put(sfx, heartbeat(3, 80) * 0.5, a + D * 0.5, 0.5)
            if n == "pelo":
                for f_ in (0.0, 0.3, 0.55): put(sfx, carton_(), a + D * f_ + 0.02, 0.9); put(sfx, whoosh(0.25) * 0.5, a + D * f_, 0.5)
                put(sfx, sting(1.0) * 0.5, a + D * 0.56, 0.6)
            if n == "abuela": put(sfx, beep(0.08, 900), a + 0.1, 0.6); put(sfx, static(D) * 0.08, a + 1.5, 0.4); put(sfx, boom(1.6, 55), a + D * 0.62, 0.9)
            if n == "rasga":
                for i in range(int(D / 1.0)): put(sfx, beep(0.03, 2200) * 0.4, a + 0.1 + i * 1.0, 0.4)                         # el reloj
                put(sfx, riser(D * 0.6), a, 0.4); put(sfx, rasga_(0.9), a + D * 0.62, 1.2)
                put(sfx, boom(1.8, 50), a + D * 0.66, 1.2); put(sfx, sting(1.4), a + D * 0.66, 1.0)
            if n == "foto":
                put(sfx, beep(0.05, 1400) * 0.6, a + 0.15, 0.6); put(sfx, heartbeat(4, 110), a + 0.2, 0.7)
                put(sfx, whoosh(0.4), a + D * 0.38, 0.7); put(sfx, sting(1.0) * 0.6, a + D * 0.4, 0.7)
            if n == "esta": put(sfx, click_(), a + 0.02, 1.2); put(sfx, susurro(1.4), a + D * 0.5, 0.8); put(sfx, heartbeat(4, 130), a + 0.4, 0.7)
            if n == "cinco":
                for i in range(6): put(sfx, carton_() * 0.5, a + 0.1 + i * D * 0.06, 0.6)                                       # tiembla
                put(sfx, riser(D * 0.7), a, 0.5); put(sfx, rasga_(1.2) * 0.7, a + D * 0.35, 0.8)
                put(sfx, boom(1.8, 50), a + D * 0.73, 1.3); put(sfx, sting(1.4), a + D * 0.73, 1.0); put(sfx, scream(1.0) * 0.3, a + D * 0.74, 0.5)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am31":
            pop_ = lambda: np.concatenate([beep(0.05, 1200), beep(0.07, 1800)]) * 0.7                                    # el filtro se pone
            conecta_ = lambda: np.concatenate([beep(0.09, 660), beep(0.09, 990), beep(0.12, 1320)]) * 0.6                 # videollamada
            risa_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 400, 1800) * np.maximum(0, np.sin(2 * np.pi * 4.5 * T(d))) ** 2 * 0.25
            if n == "llamada":
                put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, glitch(0.8) * 0.5, a + 0.05, 0.7)
                put(sfx, conecta_(), a + D * 0.5, 0.7); put(sfx, pop_(), a + D * 0.63, 0.9)
            if n == "risa": put(sfx, risa_(D * 0.6), a + D * 0.4, 0.8)
            if n == "armario": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.3, a, 0.6); put(sfx, riser(D), a, 0.4)
            if n == "otras": put(sfx, pop_(), a + D * 0.4, 1.0); put(sfx, boom(1.6, 55), a + D * 0.42, 1.1); put(sfx, sting(1.2) * 0.7, a + D * 0.43, 0.8)
            if n == "calla": put(sfx, heartbeat(4, 90), a + D * 0.2, 0.7)
            if n == "susurra": put(sfx, static(D) * 0.12, a, 0.5); put(sfx, heartbeat(4, 120), a, 0.6)
            if n == "parpadea":
                put(sfx, riser(D * 0.7), a, 0.5); put(sfx, susurro(1.2), a + D * 0.5, 0.8)
                put(sfx, boom(1.8, 50), a + D * 0.73, 1.2); put(sfx, sting(1.4), a + D * 0.73, 1.0)
            if n == "negro":
                put(sfx, glitch(1.2) * 0.7, a + D * 0.15, 0.8); put(sfx, beep(0.3, 420) * 0.6, a + D * 0.28, 0.8)
                put(sfx, boom(2.0, 45), a + D * 0.62, 1.3); put(sfx, scream(1.0) * 0.35, a + D * 0.63, 0.5); put(sfx, susurro(1.4), a + D * 0.66, 0.9)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am30":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9   # móvil vibrando
            tono_ = lambda: np.concatenate([beep(1.0, 425), np.zeros(int(SR * 0.6))]) * 0.35                               # tono de llamada
            if n == "portal": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, vibra_(0.5), a + 0.05, 0.9); put(sfx, ding() * 0.7, a + 0.1, 0.8)
            if n == "cama": put(sfx, heartbeat(4, 80) * 0.5, a + D * 0.2, 0.5); put(sfx, beep(0.06, 1200), a + D * 0.47, 0.6)
            if n == "mapa": put(sfx, beep(0.08, 900), a + 0.1, 0.6); put(sfx, beep(0.08, 1350), a + 0.2, 0.6)
            if n == "mueve":
                put(sfx, riser(D), a, 0.6)
                for i in range(int(D / 0.55)): put(sfx, step() * 0.6, a + 0.2 + i * 0.55, 0.6)
            if n == "llamas":
                for i in range(int(D * 0.55 / 1.6) + 1): put(sfx, tono_(), a + 0.1 + i * 1.6, 0.8)
                put(sfx, beep(0.4, 300) * 0.5, a + D * 0.56, 0.7); put(sfx, vibra_(0.4), a + D * 0.8, 0.9)
            if n == "mirilla":
                put(sfx, static(D) * 0.1, a, 0.5); put(sfx, heartbeat(5, 120), a + 0.2, 0.7)
                put(sfx, boom(1.6, 50), a + D * 0.58, 1.1); put(sfx, sting(1.2) * 0.8, a + D * 0.59, 0.8)
            if n == "espejo": put(sfx, riser(D), a, 0.6); put(sfx, whoosh(0.4), a + D * 0.25, 0.5)
            if n == "vacia":
                put(sfx, boom(1.8, 50), a + 0.02, 1.2); put(sfx, sting(1.4), a + 0.02, 1.0)
                put(sfx, beep(0.1, 600), a + D * 0.42, 0.7); put(sfx, boom(2.0, 45), a + D * 0.75, 1.2); put(sfx, scream(1.0) * 0.3, a + D * 0.76, 0.5)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am29":
            aro_ = lambda: np.concatenate([beep(0.07, 880), beep(0.09, 1320)]) * 0.6                                       # el altavoz se activa
            ronq_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 220) * np.maximum(0, np.sin(2 * np.pi * 0.42 * T(d))) ** 3 * 1.4   # ronquidos
            click_ = lambda: np.pad(hp(rng.normal(0, 1, int(SR * 0.03)), 1800) * np.exp(-T(0.03) * 120), (0, int(SR * 0.1))) * 1.3
            if n == "luz": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, aro_(), a + 0.1, 0.9)
            if n == "orden": put(sfx, aro_(), a, 0.6); put(sfx, ding() * 0.6, a + D * 0.5, 0.8); put(sfx, beep(0.15, 600), a + D * 0.52, 0.5)
            if n == "solo": put(sfx, click_(), a + D * 0.35, 1.0); put(sfx, heartbeat(4, 80) * 0.5, a + D * 0.4, 0.5)
            if n == "preguntas": put(sfx, aro_(), a + D * 0.55, 0.8); put(sfx, static(D * 0.3) * 0.15, a + D * 0.7, 0.6)
            if n == "voz": put(sfx, static(D) * 0.1, a, 0.5); put(sfx, ronq_(D * 0.6), a + D * 0.4, 1.0); put(sfx, riser(D * 0.6), a + D * 0.4, 0.4)
            if n == "ronca":
                put(sfx, ronq_(D), a, 0.9); put(sfx, static(D) * 0.12, a, 0.5)
                put(sfx, boom(1.6, 50), a + D * 0.56, 1.1); put(sfx, sting(1.2) * 0.8, a + D * 0.57, 0.8)
            if n == "clic":
                put(sfx, click_(), a + D * 0.1, 1.4); put(sfx, click_(), a + D * 0.14, 1.0)
                for i in range(int(D * 0.55 / 0.5)): put(sfx, step(), a + D * 0.45 + i * 0.5, 1.0)
            if n == "apaga":
                put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.35)), 400, 1200) * 0.35, a + D * 0.05, 0.8)                      # bisagra
                put(sfx, aro_(), a + D * 0.5, 0.8); put(sfx, click_(), a + D * 0.84, 1.4)
                put(sfx, boom(2.0, 50), a + D * 0.84, 1.3); put(sfx, sting(1.6), a + D * 0.84, 1.1)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am28":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9   # móvil vibrando
            llanto_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 500, 2200) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 1.7 * T(d)))) * 0.12
            click_ = lambda: np.pad(hp(rng.normal(0, 1, int(SR * 0.03)), 1800) * np.exp(-T(0.03) * 120), (0, int(SR * 0.1))) * 1.2
            cruje_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 400, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * T(d))) * 0.45   # bisagra
            if n == "llamada":
                put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, vibra_(0.5), a + 0.05, 0.9); put(sfx, vibra_(0.5), a + 0.8, 0.9)
                put(sfx, llanto_(D * 0.5), a + D * 0.5, 0.8)
            if n == "llaves": put(sfx, static(D) * 0.12, a, 0.5); put(sfx, llanto_(D), a, 1.0)
            if n == "palabra": put(sfx, chime() * 0.5, a + 0.1, 0.6); put(sfx, bp(rng.normal(0, 1, int(SR * 1.0)), 2000, 6000) * 0.08, a + D * 0.4, 0.8)   # susurro
            if n == "pides":
                for i in range(7): put(sfx, beep(0.05, 700 + i * 40), a + D * 0.3 + i * D * 0.043, 0.5)
                put(sfx, ding(), a + D * 0.7, 0.9)
            if n == "abrir":
                for i in range(int(D * 0.42 / 0.4)): put(sfx, step(), a + 0.1 + i * 0.4, 0.8)
                put(sfx, heartbeat(5, 120), a + D * 0.45, 0.8); put(sfx, buzz(D * 0.4) * 0.3, a + D * 0.55, 0.5)
            if n == "mensaje":
                put(sfx, vibra_(0.6), a + 0.05, 1.0); put(sfx, ding() * 0.8, a + D * 0.22, 1.0)
                put(sfx, boom(1.6, 50), a + D * 0.75, 1.0); put(sfx, sting(1.2) * 0.8, a + D * 0.76, 0.8)
            if n == "armario": put(sfx, riser(D), a, 0.5); put(sfx, heartbeat(4, 90) * 0.6, a + D * 0.3, 0.6)
            if n == "susurro":
                put(sfx, cruje_(D * 0.3), a + D * 0.05, 0.9); put(sfx, llanto_(D * 0.35), a, 0.8)
                put(sfx, boom(2.0, 55), a + D * 0.42, 1.3); put(sfx, sting(1.6), a + D * 0.42, 1.1); put(sfx, scream(1.0) * 0.4, a + D * 0.44, 0.6)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am27":
            fluo_ = lambda d: (np.sin(2 * np.pi * 100 * T(d)) * 0.05 + bp(rng.normal(0, 1, int(SR * d)), 2000, 6000) * 0.02)   # zumbido del fluorescente
            golpe_ = lambda: lp(rng.normal(0, 1, int(SR * 0.12)), 500) * np.exp(-T(0.12) * 40) * 1.2                          # palmada en el cristal
            gas_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 300, 1400) * 0.12                                               # gasolina corriendo
            resp_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 400, 2000) * np.sin(np.pi * T(d) / d) ** 2 * 0.45
            if n == "senas":
                put(sfx, boom(1.4, 50), a, 1.1); put(sfx, sting(1.2) * 0.6, a + 0.05, 0.7); put(sfx, fluo_(D), a, 1.0)
                for i in range(int(D / 0.45)): put(sfx, golpe_(), a + 0.1 + i * 0.45, 0.6)
            if n == "saluda": put(sfx, gas_(D), a, 1.0); put(sfx, fluo_(D), a, 0.8)
            if n == "vaho":
                put(sfx, gas_(D) * 0.5, a, 1.0)
                for i in range(int(D / 1.05)): put(sfx, resp_(0.9), a + 0.1 + i * 1.05, 0.8)
                put(sfx, golpe_(), a + D * 0.75, 1.4); put(sfx, sting(1.2), a + D * 0.76, 0.8)
            if n == "pagar": put(sfx, fluo_(D), a, 1.0); put(sfx, ding(), a + 0.05, 0.5); put(sfx, heartbeat(4, 90) * 0.5, a + D * 0.5, 0.5)
            if n == "papel":
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.6)), 2000, 6000) * 0.25, a + D * 0.05, 0.8)                            # papel que roza
                put(sfx, boom(1.6, 50), a + D * 0.48, 1.1); put(sfx, sting(1.3), a + D * 0.5, 0.9)
            if n == "monitor":
                put(sfx, static(D) * 0.25, a, 0.6)
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.4)), 200, 900) * np.exp(-T(0.4) * 6) * 0.7, a + D * 0.3, 0.9)           # clac de la puerta
                put(sfx, riser(D * 0.6), a + D * 0.4, 0.4)
            if n == "sale":
                put(sfx, static(D) * 0.3, a, 0.6); put(sfx, bp(rng.normal(0, 1, int(SR * 0.5)), 300, 1500) * np.exp(-T(0.5) * 4) * 0.8, a + D * 0.3, 0.9)
                put(sfx, boom(1.8, 45), a + D * 0.73, 1.2); put(sfx, sting(1.4), a + D * 0.73, 1.0); put(sfx, scream(0.8) * 0.4, a + D * 0.75, 0.6)
            if n == "volante":
                put(sfx, impact(), a + D * 0.27, 1.0); put(sfx, beep(0.9, 330) * 3, a + D * 0.3, 0.8); put(sfx, beep(0.9, 415) * 2, a + D * 0.3, 0.8)   # claxon
                put(sfx, heartbeat(5, 120) * 0.6, a + D * 0.4, 0.6)
            if n == "final": put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        if os.environ.get("EP") == "3am26":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9   # móvil vibrando
            tele_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 400, 3000) * 0.05                                     # murmullo de la tele
            cruje_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 200, 900) * np.exp(-T(0.35) * 8) * 0.5             # el sofá cede
            aliento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 500, 2500) * np.sin(np.pi * T(d) / d) ** 2 * 0.5
            if n == "camara": put(sfx, static(D) * 0.3, a, 0.6); put(sfx, boom(1.4, 50), a, 1.1); put(sfx, sting(1.2) * 0.6, a + 0.05, 0.7)
            if n == "mensaje": put(sfx, vibra_(0.4), a, 1.2); put(sfx, vibra_(0.4), a + D * 0.45, 1.2)
            if n == "solo": put(sfx, tele_(D), a, 1.0)
            if n == "cojin": put(sfx, tele_(D) * 0.6, a, 1.0); put(sfx, cruje_(), a + D * 0.3, 1.0); put(sfx, heartbeat(4, 80) * 0.5, a + D * 0.4, 0.5)
            if n == "miras":
                put(sfx, tele_(D) * 0.5, a, 1.0)
                for i in range(3): put(sfx, aliento_(0.9), a + D * 0.45 + i * 1.0, 0.5)
                put(sfx, riser(D * 0.6), a + D * 0.4, 0.35)
            if n == "nolomires":
                put(sfx, vibra_(0.5), a + D * 0.1, 1.3); put(sfx, vibra_(0.6), a + D * 0.55, 1.5)
                put(sfx, boom(1.6, 50), a + D * 0.6, 1.0); put(sfx, sting(1.3), a + D * 0.62, 0.9)
            if n == "captura": put(sfx, static(0.4) * 0.5, a, 0.8); put(sfx, impact(), a + 0.05, 0.9); put(sfx, heartbeat(5, 100) * 0.6, a + D * 0.3, 0.6)
            if n == "oreja": put(sfx, aliento_(1.4), a + 0.1, 1.0); put(sfx, boom(1.8, 45), a + D * 0.47, 1.2); put(sfx, sting(1.4), a + D * 0.47, 1.0)
            if n == "final": put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 25 ----
        if os.environ.get("EP") == "3am25":
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9   # móvil vibrando
            tic_ = lambda: hp(rng.normal(0, 1, int(SR * 0.03)), 2500) * np.exp(-T(0.03) * 150) * 0.6
            nevera_ = lambda d: (np.sin(2 * np.pi * 60 * T(d)) * 0.5 + np.sin(2 * np.pi * 120 * T(d)) * 0.3) * 0.12
            coche_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 500) * np.sin(np.pi * T(d) / d) * 0.5
            chirr_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 700, 2200) * (np.sin(2 * np.pi * 11 * T(d)) * 0.5 + 0.5) * np.exp(-T(d) * 1.5) * 0.4
            cruje_ = lambda: bp(rng.normal(0, 1, int(SR * 0.25)), 300, 1400) * np.exp(-T(0.25) * 12) * 0.4
            tecla_ = lambda: hp(rng.normal(0, 1, int(SR * 0.02)), 3000) * np.exp(-T(0.02) * 200) * 0.25
            if n == "reloj":                                           # la casa suena… y se corta en seco
                corte = D * 0.12
                put(sfx, nevera_(corte), a, 1.0); put(sfx, coche_(corte + 0.05), a, 0.9)
                for i in range(int(corte / 0.5) + 1): put(sfx, tic_(), a + i * 0.5, 1.0)
                put(sfx, boom(1.6, 40) * 0.6, a + corte, 0.8); put(sfx, sting(1.0) * 0.4, a + corte, 0.6)
            if n == "nada":
                for i in range(3):
                    tl0 = a + i * D / 3
                    put(sfx, nevera_(0.35) if i == 0 else (np.concatenate([tic_(), np.zeros(int(SR * 0.3))]) if i == 1 else coche_(0.35)), tl0, 0.9)
            if n == "mensaje": put(sfx, vibra_(1.0), a, 1.2)
            if n == "pasillo":
                for i in range(5): put(sfx, step() * 0.6, a + 0.2 + i * 0.45, 0.7); put(sfx, cruje_(), a + 0.25 + i * 0.45, 0.5)
            if n == "puerta": put(sfx, cruje_(), a + D * 0.15, 0.8); put(sfx, heartbeat(4, 70) * 0.6, a + D * 0.3, 0.6)
            if n == "escribes":
                for i in range(12): put(sfx, tecla_(), a + D * 0.1 + i * D * 0.045, 0.6)
                put(sfx, heartbeat(3, 80) * 0.5, a, 0.5)
            if n == "vibra":
                put(sfx, vibra_(2.2), a + D * 0.12, 1.6); put(sfx, boom(1.8, 50), a + D * 0.12, 1.0); put(sfx, sting(1.4), a + D * 0.14, 0.9)
            if n == "abre": put(sfx, chirr_(2.0), a + D * 0.05, 1.0); put(sfx, boom(2.0, 50), a + D * 0.5, 1.3); put(sfx, sting(1.5), a + D * 0.5, 1.1)
            if n == "final": put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 24 ----
        if os.environ.get("EP") == "3am24":
            zumb_ = lambda d: (np.sin(2 * np.pi * 50 * T(d)) * 0.5 + np.sin(2 * np.pi * 100 * T(d)) * 0.25) * 0.1
            vibra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 120, 260) * (np.sin(2 * np.pi * 9 * T(d)) > 0) * 0.9   # móvil vibrando
            chirr_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 700, 2200) * (np.sin(2 * np.pi * 11 * T(d)) * 0.5 + 0.5) * np.exp(-T(d) * 1.5) * 0.4
            cruje_ = lambda: bp(rng.normal(0, 1, int(SR * 0.25)), 300, 1400) * np.exp(-T(0.25) * 12) * 0.5
            if n == "aviso": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, vibra_(1.4), a, 0.8); put(sfx, ding() * 0.5, a + 0.1, 0.7)
            if n == "video": put(sfx, zumb_(D), a, 0.6); put(sfx, static(D) * 0.25, a, 0.5)
            if n == "rapido":
                put(sfx, static(D) * 0.4, a, 0.6); put(sfx, riser(D) * 0.5, a, 0.5)
                for i in range(int(D / 0.5)): put(sfx, beep(0.04, 1800), a + 0.3 + i * 0.5, 0.4)
            if n == "cuarenta": put(sfx, zumb_(D), a, 0.6); put(sfx, heartbeat(4, 95), a, 0.7); put(sfx, riser(D * 0.8) * 0.5, a, 0.6)
            if n == "abierta": put(sfx, impact(), a, 1.1); put(sfx, boom(1.8, 55), a, 1.2); put(sfx, zumb_(D), a, 0.5)
            if n == "hora": put(sfx, zumb_(D), a, 0.5); put(sfx, boom(2.0, 50), a + D * 0.62, 1.2); put(sfx, sting(1.5), a + D * 0.62, 1.0)
            if n == "escalera":
                for i in range(6): put(sfx, step(), a + 0.3 + i * 0.6, 0.9); put(sfx, cruje_(), a + 0.32 + i * 0.6, 0.6)
                put(sfx, sting(1.2) * 0.7, a + D * 0.86, 0.9)
            if n == "cuarto": put(sfx, chirr_(1.8), a + D * 0.05, 1.0); put(sfx, boom(2.0, 50), a + D * 0.52, 1.3); put(sfx, sting(1.5), a + D * 0.52, 1.1)
            if n == "final": put(sfx, zumb_(D), a, 0.5); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 23 ----
        if os.environ.get("EP") == "3am23":
            toc_ = lambda: lp(rng.normal(0, 1, int(SR * 0.12)), 380) * np.exp(-T(0.12) * 40) * 2.2 + np.sin(2 * np.pi * 110 * T(0.12)) * np.exp(-T(0.12) * 35) * 0.5   # golpe en la pared
            hueco_ = lambda: bp(rng.normal(0, 1, int(SR * 0.16)), 150, 900) * np.exp(-T(0.16) * 30) * 2.0 + np.sin(2 * np.pi * 150 * T(0.16)) * np.exp(-T(0.16) * 25) * 0.5   # golpe en madera
            zumb_ = lambda d: (np.sin(2 * np.pi * 50 * T(d)) * 0.5 + np.sin(2 * np.pi * 100 * T(d)) * 0.25) * 0.1
            chirr_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 700, 2200) * (np.sin(2 * np.pi * 11 * T(d)) * 0.5 + 0.5) * np.exp(-T(d) * 1.5) * 0.4
            tres = lambda t0, f, gap=0.3, g=1.0: [put(sfx, f(), a + t0 + i * gap, g) for i in range(3)]
            if n == "golpes": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, zumb_(D), a, 0.6); tres(1.25, toc_, g=1.1)
            if n == "senal": tres(D * 0.3, toc_, 0.25, 0.6); tres(D * 0.62, toc_, 0.25, 0.6)
            if n == "contestas": tres(1.15, toc_, g=1.0)
            if n == "manana": put(sfx, step(), a + 0.2, 0.6); put(sfx, step(), a + 0.6, 0.6); put(sfx, impact(), a + D * 0.8, 0.7); put(sfx, whoosh(0.3), a + D * 0.78, 0.5)
            if n == "vacio":
                put(sfx, zumb_(D), a, 0.6); tres(D * 0.25, toc_, 0.32, 0.9)
                put(sfx, boom(2.0, 50), a + D * 0.73, 1.3); put(sfx, sting(1.5), a + D * 0.73, 1.1)
            if n == "noche": put(sfx, zumb_(D), a, 0.6); put(sfx, heartbeat(3, 80), a, 0.5); tres(1.55, toc_, g=1.1)
            if n == "armario":
                put(sfx, zumb_(D), a, 0.6); put(sfx, riser(D * 0.5) * 0.4, a, 0.5); tres(D * 0.5, hueco_, 0.34, 1.3)
                put(sfx, boom(1.4, 60), a + D * 0.5 + 0.68, 0.9)
            if n == "toca":
                put(sfx, chirr_(1.4), a + D * 0.05, 1.0); put(sfx, boom(2.0, 50), a + D * 0.44, 1.3); put(sfx, sting(1.5), a + D * 0.44, 1.1)
                tres(D * 0.72, hueco_, 0.3, 0.7)
            if n == "final":
                put(sfx, zumb_(D), a, 0.5); tres(0.3, hueco_, 0.3, 0.6)
                put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 22 ----
        if os.environ.get("EP") == "3am22":
            arrastra_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 90, 700) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 2.3 * T(d)))) * (0.6 + 0.4 * rng.random(int(SR * d)) ** 4) * 0.9   # mueble arrastrado
            chirr_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 700, 2200) * (np.sin(2 * np.pi * 11 * T(d)) * 0.5 + 0.5) * np.exp(-T(d) * 1.5) * 0.4   # madera que chirría
            zumb_ = lambda d: (np.sin(2 * np.pi * 50 * T(d)) * 0.5 + np.sin(2 * np.pi * 100 * T(d)) * 0.25) * 0.1
            tamborileo_ = lambda: lp(rng.normal(0, 1, int(SR * 0.05)), 700) * np.exp(-T(0.05) * 70)                                         # pasos sobre el techo
            if n == "techo": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, arrastra_(D * 0.85), a, 1.0); put(sfx, chirr_(1.2), a + D * 0.3, 0.6)
            if n == "vecina":
                put(sfx, step(), a + 0.1, 0.6); put(sfx, step(), a + 0.4, 0.6)
                put(sfx, impact(), a + D * 0.6, 0.6); put(sfx, whoosh(0.3), a + D * 0.55, 0.5)
            if n == "solo": put(sfx, zumb_(D), a, 0.7); put(sfx, riser(D * 0.5) * 0.4, a + D * 0.5, 0.5)
            if n == "encima":
                for i in range(int(D * 0.65 / 0.22)): put(sfx, tamborileo_(), a + D * 0.05 + i * 0.22, 0.7)
                put(sfx, arrastra_(D * 0.6), a + D * 0.05, 0.6)
                put(sfx, boom(1.6, 55), a + D * 0.72, 1.1); put(sfx, heartbeat(3, 80), a + D * 0.75, 0.6)
            if n == "trampilla":
                put(sfx, zumb_(D), a, 0.6)
                put(sfx, chirr_(1.2), a + D * 0.4, 1.0); put(sfx, arrastra_(0.8) * 0.6, a + D * 0.4, 0.6)
                put(sfx, sting(1.2) * 0.7, a + D * 0.85, 0.8)
            if n == "brazo":
                put(sfx, whoosh(0.4, up=False), a + 0.05, 0.6); put(sfx, impact() * 0.5, a + D * 0.3, 0.6)
                put(sfx, arrastra_(D * 0.55), a + D * 0.35, 1.3); put(sfx, chirr_(D * 0.55), a + D * 0.35, 0.8)
                put(sfx, boom(1.0, 80) * 0.7, a + D * 0.92, 0.9)
            if n == "aranazos": put(sfx, zumb_(D), a, 0.6); put(sfx, heartbeat(4, 90), a + 0.2, 0.7); put(sfx, riser(D * 0.6) * 0.5, a + D * 0.4, 0.6)
            if n == "voz":
                put(sfx, riser(D * 0.45) * 0.5, a, 0.6); put(sfx, boom(2.0, 50), a + D * 0.46, 1.3); put(sfx, sting(1.5), a + D * 0.46, 1.1)
            if n == "final":
                put(sfx, zumb_(D), a, 0.5); put(sfx, arrastra_(1.2) * 0.5, a + 0.1, 0.6)
                put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 21 ----
        if os.environ.get("EP") == "3am21":
            vibra_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 220) * (np.sin(2 * np.pi * 50 * T(d)) * 0.5 + 0.5) * 1.3   # móvil vibrando
            pop_ = lambda: np.concatenate([beep(0.05, 880), beep(0.07, 1175)])                                            # mensaje entrante
            tecla_ = lambda: hp(rng.normal(0, 1, int(SR * 0.025)), 2500) * np.exp(-T(0.025) * 150) * 0.7
            zumb_ = lambda d: (np.sin(2 * np.pi * 50 * T(d)) * 0.5 + np.sin(2 * np.pi * 100 * T(d)) * 0.25) * 0.1           # silencio del cuarto
            if n == "grupo": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, vibra_(0.7), a, 0.9); put(sfx, pop_(), a + 0.05, 0.8)
            if n == "nadie": put(sfx, zumb_(D), a, 0.7); put(sfx, heartbeat(3, 70), a + D * 0.5, 0.5)
            if n == "portatil": put(sfx, zumb_(D), a, 0.8); put(sfx, riser(D * 0.7) * 0.4, a + D * 0.3, 0.5)
            if n == "contestas":
                for i in range(2): put(sfx, tecla_(), a + D * 0.2 + i * 0.25, 0.9)
                put(sfx, whoosh(0.25), a + D * 0.6, 0.6)
            if n == "privado":
                put(sfx, vibra_(0.5), a + D * 0.38, 0.9); put(sfx, pop_(), a + D * 0.4, 0.8)
                put(sfx, vibra_(0.6), a + D * 0.62, 1.0); put(sfx, boom(1.6, 55), a + D * 0.7, 1.2); put(sfx, sting(1.4), a + D * 0.7, 1.0)
            if n == "luz":
                put(sfx, zumb_(D), a, 0.6); put(sfx, heartbeat(3, 90), a, 0.5)
                put(sfx, beep(0.04, 2400), a + D * 0.38, 0.6); put(sfx, boom(1.6, 60), a + D * 0.42, 1.1)
            if n == "foto":
                put(sfx, vibra_(0.6), a + D * 0.12, 1.0); put(sfx, pop_(), a + D * 0.15, 0.8)
                put(sfx, hp(rng.normal(0, 1, int(SR * 0.06)), 1800) * np.exp(-T(0.06) * 60), a + D * 0.22, 1.0)   # clic de cámara
                put(sfx, riser(D * 0.6) * 0.5, a + D * 0.35, 0.6)
            if n == "esquina":
                c_ = D * 0.42
                put(sfx, boom(0.8, 90) * 0.8, a + c_ * 0.75, 1.0); put(sfx, impact(), a + c_ * 0.75, 0.9)        # tapa cerrada de golpe
                put(sfx, vibra_(0.6), a + c_ + 0.05, 1.0); put(sfx, pop_(), a + c_ + 0.1, 0.8)
                put(sfx, boom(2.0, 50), a + c_ + 0.22, 1.3); put(sfx, sting(1.6), a + c_ + 0.22, 1.1)
            if n == "final":
                put(sfx, zumb_(D), a, 0.5); put(sfx, riser(D * 0.4) * 0.5, a, 0.6)
                put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 20 ----
        if os.environ.get("EP") == "3am20":
            motor_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 130) * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * T(d))) * 0.45   # motor del coche
            aviso_ = lambda: np.concatenate([beep(0.09, 988), np.zeros(int(SR * 0.04)), beep(0.12, 1319)])                    # aviso del GPS
            tic_ = lambda: hp(rng.normal(0, 1, int(SR * 0.02)), 2500) * np.exp(-T(0.02) * 160) * 0.8                           # intermitente
            if n == "gps": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, aviso_(), a + 0.1, 1.0); put(sfx, motor_(D), a, 0.8)
            if n == "camino": put(sfx, motor_(D), a, 0.8); put(sfx, aviso_(), a + 0.2, 0.7); put(sfx, heartbeat(3, 75), a + D * 0.55, 0.6)
            if n == "detras": put(sfx, motor_(D), a, 0.8); put(sfx, riser(D * 0.8) * 0.5, a + D * 0.2, 0.5)
            if n == "insiste":
                put(sfx, motor_(D), a, 0.8); tt, k = 1.4, 0
                while tt < D - 0.1:
                    put(sfx, aviso_(), a + tt, 0.8); tt += max(0.12, 0.66 - 0.09 * k); k += 1
                put(sfx, static(D * 0.3) * 0.4, a + D * 0.7, 0.6)
            if n == "gira":
                put(sfx, motor_(D), a, 0.6); put(sfx, heartbeat(5, 95), a + 0.3, 0.6)
                tt = D * 0.22 - (D * 0.22) % (1 / 2.6) + 1 / 2.6
                while tt < D * 0.92: put(sfx, tic_(), a + tt, 1.0); tt += 1 / 2.6
            if n == "apagan":
                put(sfx, motor_(D * 0.68), a, 0.5); put(sfx, riser(D * 0.6) * 0.6, a + D * 0.08, 0.6)
                put(sfx, boom(2.0, 55), a + D * 0.68, 1.3); put(sfx, sting(1.6), a + D * 0.68, 1.1)
            if n == "completa":
                put(sfx, static(2.9) * 0.15, a, 0.5); put(sfx, aviso_(), a + 2.95, 0.9); put(sfx, boom(1.6, 45), a + 3.1, 0.9)
            if n == "otra":
                put(sfx, motor_(D), a, 0.8)
                for i in range(int(D / 0.8)): put(sfx, aviso_(), a + 0.3 + i * 0.8, 0.6)
                put(sfx, boom(2.0, 55), a + D * 0.78, 1.3); put(sfx, sting(1.6), a + D * 0.78, 1.1)
            if n == "final":
                put(sfx, aviso_(), a + 0.2, 0.7)
                put(sfx, boom(2.2, 45), a + D * 0.38, 1.3); put(sfx, sting(1.4), a + D * 0.38, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 19 ----
        if os.environ.get("EP") == "3am19":
            def vibra_(d):                                                                     # móvil vibrando sobre el sofá
                tt = T(d); return lp(rng.normal(0, 1, len(tt)), 220) * (np.sin(2 * np.pi * 50 * tt) * 0.5 + 0.5) * ((tt % 0.9) < 0.5) * 1.4
            zumbido_ = lambda d: (np.sin(2 * np.pi * 50 * T(d)) * 0.5 + np.sin(2 * np.pi * 100 * T(d)) * 0.25) * 0.12   # nevera / tele
            clic_ = lambda: hp(rng.normal(0, 1, int(SR * 0.03)), 2000) * np.exp(-T(0.03) * 110)
            if n == "llama":
                put(sfx, vibra_(1.9), a, 1.0); put(sfx, sting(1.2) * 0.5, a, 0.9)
                put(sfx, clic_(), a + 1.9, 0.9); put(sfx, zumbido_(D - 1.9), a + 1.9, 0.6)
            if n == "susurra": put(sfx, zumbido_(D), a, 0.9); put(sfx, static(D) * 0.12, a, 0.7); put(sfx, heartbeat(3, 70), a + D * 0.6, 0.5)
            if n == "sofa": put(sfx, zumbido_(D), a, 0.6); put(sfx, whoosh(0.5), a, 0.5)
            if n == "ronca": put(sfx, zumbido_(D) * 0.5, a, 0.5); put(sfx, beep(0.08, 900), a + D * 0.5, 0.5)
            if n == "insiste": put(sfx, static(D) * 0.18, a, 0.8); put(sfx, zumbido_(D), a, 0.8); put(sfx, heartbeat(4, 90), a + 0.4, 0.6)
            if n == "pecho": put(sfx, heartbeat(5, 120), a, 0.8)
            if n == "ojos":
                put(sfx, heartbeat(2, 130), a, 0.6)
                put(sfx, boom(2.0, 55), a + 1.55, 1.3); put(sfx, sting(1.6), a + 1.55, 1.1); put(sfx, whoosh(0.5), a + 2.4, 0.6)
            if n == "final":
                for i in range(3): put(sfx, beep(0.12, 480), a + 0.15 + i * 0.25, 0.7)
                put(sfx, boom(2.2, 45), a + 1.5, 1.3); put(sfx, sting(1.4), a + 1.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 18 ----
        if os.environ.get("EP") == "3am18":
            def chirr_(d=0.42):                                                              # cadena oxidada del columpio
                tt = T(d); f = 1500 + 500 * np.sin(np.pi * tt / d) + 60 * np.sin(2 * np.pi * 31 * tt)
                return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * bp(rng.normal(0, 1, len(tt)), 1200, 3000)) * np.sin(np.pi * tt / d) ** 2 * 0.22
            toc_ = lambda: lp(rng.normal(0, 1, int(SR * 0.25)), 500) * np.exp(-T(0.25) * 20) * 1.0 + np.sin(2 * np.pi * 150 * T(0.25)) * np.exp(-T(0.25) * 15) * 0.4
            clank_ = lambda: bp(rng.normal(0, 1, int(SR * 0.3)), 600, 4000) * np.exp(-T(0.3) * 18) * 0.8
            clic_ = lambda: hp(rng.normal(0, 1, int(SR * 0.03)), 2000) * np.exp(-T(0.03) * 110)
            def chirridos(a, t0, t1, g):
                k = 0
                while 0.683 + k * 1.366 < t1:
                    tc = 0.683 + k * 1.366
                    if tc >= t0: put(sfx, chirr_(), a + tc - 0.2, g)
                    k += 1
            if n == "reloj":
                put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, beep(0.1, 880), a + 0.05, 1.0); put(sfx, beep(0.1, 880), a + 0.3, 1.0)
                chirridos(a, 0.0, D, 0.8)
            if n == "chirrido": chirridos(a, 0.0, D, 1.0)
            if n == "oscuro": chirridos(a, 0.0, D, 0.45); put(sfx, heartbeat(3, 80), a + 1.0, 0.5)
            if n == "llamas":
                for i in range(3): put(sfx, beep(0.05, 700 + i * 120), a + 0.1 + i * 0.12, 0.6)
                put(sfx, beep(0.9, 425), a + 0.6, 0.35)                                              # tono de llamada
                put(sfx, clic_(), a + 1.35, 0.9); chirridos(a, 1.4, D, 0.45)
            if n == "para":
                chirridos(a, 0.0, 1.4, 0.9); put(sfx, clank_(), a + 1.4, 1.2); put(sfx, sting(1.0) * 0.6, a + 1.4, 0.8)
                put(sfx, heartbeat(3, 120), a + 1.6, 0.7)
                put(sfx, boom(2.0, 55), a + 2.9, 1.3); put(sfx, sting(1.6), a + 2.9, 1.1)
            if n == "cuelgas":
                put(sfx, clic_(), a + 0.1, 1.0); chirridos(a, 0.0, 3.5, 0.9)
                put(sfx, boom(2.0, 55), a + 3.6, 1.3); put(sfx, sting(1.6), a + 3.6, 1.1); put(sfx, scream(1.0) * 0.4, a + 3.62, 0.6)
            if n == "voz": put(sfx, heartbeat(5, 120), a, 0.7); put(sfx, whoosh(0.6), a + 2.4, 0.7)
            if n == "final":
                for g in (0.55, 0.85, 1.15): put(sfx, toc_(), a + g, 1.2)
                chirridos(a, 0.0, 1.8, 0.35)
                put(sfx, boom(2.2, 45), a + 1.8, 1.3); put(sfx, sting(1.4), a + 1.8, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 17 ----
        if os.environ.get("EP") == "3am17":
            cruje_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 300, 1100) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * T(0.35))) * np.exp(-T(0.35) * 6) * 0.5   # madera que cruje
            blando_ = lambda: lp(rng.normal(0, 1, int(SR * 0.5)), 180) * np.exp(-T(0.5) * 5) * 1.2                      # pisada sobre algo blando
            aliento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 250, 1400) * np.sin(np.pi * T(d) / d) ** 2 * 0.45     # respiración
            clic_ = lambda: hp(rng.normal(0, 1, int(SR * 0.03)), 2000) * np.exp(-T(0.03) * 110)
            if n == "reloj":
                put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, beep(0.1, 880), a + 0.05, 1.0); put(sfx, beep(0.1, 880), a + 0.3, 1.0)
                for i in range(3): put(sfx, step(), a + D * 0.5 + i * 0.55, 0.7); put(sfx, cruje_(), a + D * 0.5 + i * 0.55, 0.5)
            if n == "trece":
                for i in range(9): put(sfx, step(), a + 0.05 + i * D * 0.92 / 8.8, 0.8); put(sfx, cruje_(), a + 0.05 + i * D * 0.92 / 8.8, 0.35)
            if n == "catorce":
                put(sfx, step(), a + 0.95, 0.9); put(sfx, cruje_(), a + 0.95, 0.6)
                put(sfx, riser(1.2) * 0.6, a + 1.7, 0.6); put(sfx, blando_(), a + 2.87, 1.2)
                put(sfx, boom(1.8, 50), a + 2.87, 1.2); put(sfx, sting(1.4), a + 2.87, 1.0)
            if n == "blando": put(sfx, blando_(), a + 0.25, 1.0); put(sfx, heartbeat(4, 90), a + 0.6, 0.7)
            if n == "respira":
                put(sfx, heartbeat(5, 110), a, 0.6)
                put(sfx, aliento_(1.1), a + 1.75, 1.0); put(sfx, aliento_(1.2), a + 2.95, 0.9)
            if n == "movil":
                put(sfx, clic_(), a + 0.35, 1.0); put(sfx, aliento_(1.0), a + 0.8, 0.7)
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.4)), 300, 1500) * np.exp(-T(0.4) * 4) * 0.8, a + 2.6, 1.0)   # cuello que cruje
                put(sfx, boom(2.0, 55), a + 3.0, 1.3); put(sfx, sting(1.6), a + 3.0, 1.1); put(sfx, scream(1.0) * 0.5, a + 3.02, 0.7)
            if n == "subes":
                for i in range(int(D * 0.55 / 0.17)): put(sfx, step(), a + i * 0.17, 0.9)
                put(sfx, heartbeat(4, 160), a, 0.8); put(sfx, whoosh(0.4), a + D * 0.55, 0.8)
            if n == "cuenta":
                put(sfx, heartbeat(6, 120), a + 0.3, 0.6)
                for c in (2.51, 3.54, 4.63): put(sfx, cruje_(), a + c - 0.1, 0.9); put(sfx, step(), a + c - 0.1, 0.7)
            if n == "final":
                put(sfx, aliento_(1.2), a + 1.2, 0.8)
                put(sfx, boom(2.0, 55), a + 2.62, 1.3); put(sfx, sting(1.6), a + 2.62, 1.1)
                put(sfx, boom(2.2, 45), a + 4.1, 1.3); put(sfx, sting(1.4), a + 4.1, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 16 ----
        if os.environ.get("EP") == "3am16":
            motor_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 140) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * T(d))) * 0.45   # motor del taxi
            aviso_ = lambda: np.concatenate([beep(0.07, 1320), np.zeros(int(SR * 0.05)), beep(0.09, 1760)])                     # notificación
            tecla_ = lambda: hp(rng.normal(0, 1, int(SR * 0.015)), 3000) * np.exp(-T(0.015) * 200) * 0.5
            gota_ = lambda: np.sin(2 * np.pi * 1600 * T(0.05) * (1 - T(0.05) * 8)) * np.exp(-T(0.05) * 70) * 0.3
            rio_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 500) * 0.25
            if n == "taxi":
                put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, motor_(D), a, 0.8)
                for i in range(3): put(sfx, gota_(), a + 0.8 + i * 0.9, 0.7)
            if n == "ojos": put(sfx, motor_(D), a, 0.7); put(sfx, heartbeat(5, 85), a + 0.3, 0.7); put(sfx, beep(0.1, 900) * 0.5, a + D * 0.75, 0.6)
            if n == "numero":
                put(sfx, motor_(D), a, 0.6)
                for i in range(10): put(sfx, tecla_(), a + 0.3 + i * 0.16, 0.8)
                put(sfx, whoosh(0.3), a + D * 0.8, 0.5)
            if n == "respuesta":
                put(sfx, motor_(D), a, 0.6); put(sfx, aviso_(), a + 0.3, 0.9)
                put(sfx, sting(1.4) * 0.8, a + D * 0.75, 1.0); put(sfx, heartbeat(3, 110), a + D * 0.7, 0.7)
            if n == "puente": put(sfx, motor_(D), a, 0.9); put(sfx, rio_(D), a, 0.6); put(sfx, riser(D * 0.8) * 0.6, a + D * 0.2, 0.5)
            if n == "flores":
                put(sfx, motor_(D * 0.5) * np.linspace(1, 0, int(SR * D * 0.5)), a, 0.8)
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.9)), 1500, 5000) * np.linspace(0.5, 0, int(SR * 0.9)), a + 0.2, 0.5)   # frenazo
                put(sfx, rio_(D), a, 0.6); put(sfx, heartbeat(4, 100), a + D * 0.5, 0.7)
            if n == "habla":
                put(sfx, rio_(D), a, 0.5)
                put(sfx, bp(rng.normal(0, 1, int(SR * 1.0)), 200, 900) * np.exp(-T(1.0) * 1.5) * 0.35, a + D * 0.25, 0.8)   # cuello que cruje
                put(sfx, boom(2.0, 55), a + D * 0.42, 1.3); put(sfx, sting(1.6), a + D * 0.42, 1.1)
            if n == "puerta":
                put(sfx, impact() * 0.5, a + D * 0.05, 0.8); put(sfx, rio_(D), a, 1.0)
                put(sfx, riser(D * 0.5) * 0.6, a + D * 0.35, 0.6); put(sfx, boom(1.8, 45), a + D * 0.8, 1.1); put(sfx, scream(1.0) * 0.35, a + D * 0.82, 0.6)
            if n == "final":
                put(sfx, rio_(D * 0.8), a, 0.5)
                for i in range(3): put(sfx, gota_(), a + 0.3 + i * 0.6, 0.7)
                put(sfx, boom(2.2, 45), a + D * 0.4, 1.3); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 15 ----
        if os.environ.get("EP") == "3am15":
            clic_ = lambda: hp(rng.normal(0, 1, int(SR * 0.03)), 2000) * np.exp(-T(0.03) * 110) * 1.0                    # interruptor de la radio
            sintonia_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 900, 4000) * (0.3 + 0.7 * np.abs(np.sin(2 * np.pi * 7 * T(d)))) * 0.35   # dial buscando
            zumbido_ = lambda d: (np.sin(2 * np.pi * 50 * T(d)) + 0.5 * np.sin(2 * np.pi * 100 * T(d))) * 0.06            # válvulas calientes
            if n == "radio":
                put(sfx, clic_(), a + 0.25, 1.3); put(sfx, static(0.7) * 0.6, a + 0.27, 0.8); put(sfx, zumbido_(D), a + 0.3, 1.0)
                put(sfx, sting(1.2) * 0.5, a + 0.25, 0.9)
            if n == "tiempo":
                put(sfx, zumbido_(D), a, 1.0); put(sfx, static(D * 0.7) * 0.15, a, 0.5)
                put(sfx, static(0.8) * 0.9, a + 3.1, 1.0); put(sfx, beep(0.3, 1000) * 0.6, a + 3.3, 0.7)
            if n == "aviso":
                put(sfx, zumbido_(D), a, 1.0); put(sfx, sintonia_(0.7), a + 0.5, 1.0); put(sfx, beep(0.25, 1000), a + 1.15, 0.7)
                put(sfx, heartbeat(4, 80), a + 2.8, 0.6)
            if n == "casa": put(sfx, zumbido_(D), a, 0.8); put(sfx, impact() * 0.6, a + 1.45, 0.9); put(sfx, heartbeat(5, 110), a + 1.6, 0.8)
            if n == "abrigo": put(sfx, zumbido_(D), a, 1.0); put(sfx, riser(D * 0.6), a + D * 0.4, 0.5)
            if n == "rincon": put(sfx, zumbido_(D), a, 0.8); put(sfx, heartbeat(5, 95), a + 0.2, 0.7)
            if n == "perchero": put(sfx, heartbeat(3, 70), a, 0.5); put(sfx, sting(1.4) * 0.8, a + 1.0, 1.0); put(sfx, boom(1.4, 60) * 0.6, a + 1.0, 0.8)
            if n == "gira":
                put(sfx, clic_(), a + 0.7, 1.3); put(sfx, powerdown(0.5) * 0.6, a + 0.7, 0.7)
                put(sfx, bp(rng.normal(0, 1, int(SR * 1.3)), 200, 900) * np.exp(-T(1.3) * 1.2) * 0.35, a + 1.6, 0.8)   # crujido de cuello, lento
                put(sfx, boom(2.0, 50), a + 3.0, 1.3); put(sfx, sting(1.6), a + 3.0, 1.1); put(sfx, scream(1.0) * 0.4, a + 3.05, 0.6)
            if n == "final":
                put(sfx, clic_(), a + 0.2, 1.2); put(sfx, static(D * 0.8) * 0.4, a + 0.22, 0.6)
                put(sfx, boom(2.2, 45), a + D * 0.4, 1.3); put(sfx, sting(1.4), a + D * 0.4, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 14 ----
        if os.environ.get("EP") == "3am14":
            gota_ = lambda: np.sin(2 * np.pi * 1800 * T(0.05) * (1 - T(0.05) * 8)) * np.exp(-T(0.05) * 70) * 0.35       # gota en la pila
            agua_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 800, 5000) * np.exp(-T(d) * 4) * 0.45                    # agua en la cara
            golpe_ = lambda: lp(rng.normal(0, 1, int(SR * 0.12)), 700) * np.exp(-T(0.12) * 40) * 1.0                       # palma en el cristal
            clic_ = lambda: hp(rng.normal(0, 1, int(SR * 0.025)), 2500) * np.exp(-T(0.025) * 120) * 0.9                   # interruptor
            if n == "reloj":
                put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, buzz(D) * 0.35, a, 0.6)
                for i in range(3): put(sfx, gota_(), a + 0.6 + i * 1.1, 0.8)
            if n == "agua": put(sfx, buzz(D) * 0.3, a, 0.5); put(sfx, agua_(0.7), a + 0.3, 1.0); put(sfx, heartbeat(3, 80), a + 1.6, 0.6)
            if n == "mano": put(sfx, buzz(D) * 0.3, a, 0.5); put(sfx, beep(0.08, 900) * 0.5, a + 1.0, 0.6); put(sfx, sting(1.2) * 0.8, a + 1.85, 0.9)
            if n == "acercas":
                put(sfx, buzz(D) * 0.3, a, 0.5); put(sfx, heartbeat(5, 95), a + 0.3, 0.7)
                for i in range(4): put(sfx, step() * 0.8, a + 0.5 + i * 0.6, 0.8)
            if n == "sonrisa": put(sfx, riser(2.2), a + 0.2, 0.6); put(sfx, boom(2.0, 50), a + 2.4, 1.3); put(sfx, sting(1.6), a + 2.4, 1.1)
            if n == "voz": put(sfx, golpe_(), a + 0.35, 1.1); put(sfx, golpe_(), a + 0.42, 1.0); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.2, a, 0.8)
            if n == "luz":
                put(sfx, buzz(0.9) * 0.8, a, 0.9); put(sfx, powerdown(0.8), a + 0.5, 0.9)
                put(sfx, boom(2.0, 55), a + 1.3, 1.3); put(sfx, scream(1.0) * 0.4, a + 1.35, 0.6)
                for i in range(int((D - 1.6) / 0.35)): put(sfx, golpe_(), a + 1.6 + i * 0.35, 1.0)
            if n == "fuera": put(sfx, heartbeat(4, 120), a, 0.6); put(sfx, clic_(), a + D * 0.78, 1.3); put(sfx, boom(1.8, 45), a + D * 0.79, 1.0)
            if n == "final":
                for i in range(3): put(sfx, golpe_() * 0.5, a + 0.3 + i * 0.5, 0.6)
                put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 13 ----
        if os.environ.get("EP") == "3am13":
            obtu_ = lambda: np.concatenate([hp(rng.normal(0, 1, int(SR * 0.03)), 2500) * np.exp(-T(0.03) * 90) * 0.9, np.zeros(int(SR * 0.06)),
                                            bp(rng.normal(0, 1, int(SR * 0.05)), 1500, 6000) * np.exp(-T(0.05) * 60) * 0.7])     # clic de la cámara
            def vibra_(d):                                                                       # móvil vibrando
                x = np.sin(2 * np.pi * 160 * T(d)) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * T(d)))
                return lp(x, 400) * ((T(d) % 0.33) < 0.2) * 0.5
            calle_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 150, 600) * 0.12                    # rumor de la calle de noche
            if n == "ventana": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, calle_(D), a, 1.0); put(sfx, heartbeat(3, 70), a + D * 0.5, 0.6)
            if n == "devuelves": put(sfx, calle_(D), a, 0.8)
            if n == "cerca":
                for i in range(3): put(sfx, impact() * 0.5, a + i * D / 3, 0.7); put(sfx, sting(0.8) * (0.3 + 0.25 * i), a + i * D / 3, 0.8)
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.4)), 300, 1200) * np.exp(-T(0.4) * 5) * 0.5, a + D * 0.7, 0.9)   # manos en el cristal
            if n == "vacia": put(sfx, buzz(D) * 0.4, a, 0.6); put(sfx, riser(D * 0.8), a + D * 0.2, 0.4)
            if n == "movil": put(sfx, vibra_(D * 0.42), a, 1.0); put(sfx, beep(0.06, 1500), a + D * 0.42, 0.8); put(sfx, heartbeat(4, 110), a + D * 0.5, 0.7)
            if n == "clic":
                put(sfx, obtu_(), a, 1.3); put(sfx, boom(2.0, 50), a + 0.05, 1.3); put(sfx, sting(1.6), a + 0.05, 1.1); put(sfx, heartbeat(4, 140), a + D * 0.5, 0.7)
            if n == "detras": put(sfx, boom(2.0, 55), a + D * 0.05, 1.3); put(sfx, scream(1.0) * 0.5, a + D * 0.07, 0.7); put(sfx, static(D * 0.4) * 0.3, a, 0.5)
            if n == "voz": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.2, a, 0.8); put(sfx, riser(D * 0.5), a + D * 0.5, 0.5)
            if n == "final": put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 12 ----
        if os.environ.get("EP") == "3am12":
            obtu_ = lambda: np.concatenate([hp(rng.normal(0, 1, int(SR * 0.03)), 2500) * np.exp(-T(0.03) * 90) * 0.9, np.zeros(int(SR * 0.06)),
                                            bp(rng.normal(0, 1, int(SR * 0.05)), 1500, 6000) * np.exp(-T(0.05) * 60) * 0.7])     # clic de la cámara
            carga_ = lambda d: np.sin(2 * np.pi * np.cumsum(2500 + 5000 * T(d) / d) / SR) * np.minimum(1, T(d) * 10) * 0.05          # pitido del flash cargando
            roce_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 600) * np.exp(-T(d) * 3) * 0.6                                      # manta
            if n == "corte": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, powerdown(1.2), a + D * 0.22, 1.0); put(sfx, beep(0.08, 1200) * 0.6, a + D * 0.42, 0.8)
            if n == "foto1": put(sfx, carga_(0.3), a - 0.3, 0.8); put(sfx, obtu_(), a, 1.2); put(sfx, heartbeat(3, 80), a + D * 0.5, 0.6)
            if n == "oscuro": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.15, a, 1.0); put(sfx, step() * 1.4, a + D * 0.7, 1.2); put(sfx, heartbeat(4, 110), a + D * 0.3, 0.7)
            if n == "foto2": put(sfx, carga_(0.3), a - 0.3, 0.8); put(sfx, obtu_(), a, 1.2); put(sfx, sting(1.4) * 0.8, a + 0.05, 0.9); put(sfx, step(), a + D * 0.8, 0.9)
            if n == "foto3":
                put(sfx, carga_(0.3), a - 0.3, 0.8); put(sfx, obtu_(), a, 1.2)
                put(sfx, boom(2.0, 55), a + 0.05, 1.3); put(sfx, sting(1.6), a + 0.05, 1.1); put(sfx, scream(1.0) * 0.5, a + 0.1, 0.6)
            if n == "tapas": put(sfx, roce_(0.6), a + 0.05, 1.0); put(sfx, heartbeat(5, 130), a + D * 0.3, 0.8)
            if n == "clic": put(sfx, riser(D * 0.6), a + D * 0.3, 0.5); put(sfx, roce_(0.3) * 0.6, a + D * 0.62, 0.8)
            if n == "galeria":
                put(sfx, carga_(0.35), a - 0.35, 1.0); put(sfx, obtu_(), a, 1.4)
                put(sfx, boom(2.0, 50), a + 0.05, 1.3); put(sfx, sting(1.6), a + 0.05, 1.1); put(sfx, heartbeat(4, 140), a + D * 0.5, 0.7)
            if n == "final": put(sfx, obtu_(), a + 0.02, 1.0); put(sfx, boom(2.2, 45), a + D * 0.45, 1.3); put(sfx, sting(1.4), a + D * 0.45, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 11 ----
        if os.environ.get("EP") == "3am11":
            def vibra_(d):                                                                       # móvil vibrando
                x = np.sin(2 * np.pi * 160 * T(d)) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * T(d)))
                return lp(x, 400) * ((T(d) % 0.9) < 0.55) * 0.5
            aviso_ = lambda: np.concatenate([beep(0.07, 1320), np.zeros(int(SR * 0.05)), beep(0.09, 1760)])   # notificación
            tecla_ = lambda: bp(rng.normal(0, 1, int(SR * 0.04)), 2000, 6000) * np.exp(-T(0.04) * 80) * 0.5
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 700) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * T(d))) * 0.22
            if n == "mensaje": put(sfx, aviso_(), a + 0.02, 1.0); put(sfx, vibra_(D * 0.5), a, 0.9); put(sfx, sting(1.2) * 0.6, a, 0.9)
            if n == "ayer": put(sfx, viento_(D), a, 0.9); put(sfx, aviso_() * 0.5, a + D * 0.35, 0.6); put(sfx, heartbeat(3, 80), a + D * 0.5, 0.5)
            if n == "leido": put(sfx, beep(0.05, 2000), a + D * 0.25, 0.7); put(sfx, riser(D * 0.5), a + D * 0.5, 0.6)
            if n == "calle": put(sfx, viento_(D), a, 0.8); put(sfx, heartbeat(4, 100), a + D * 0.4, 0.7); put(sfx, sting(1.2) * 0.7, a + D * 0.75, 0.8)
            if n == "escribe":
                put(sfx, aviso_(), a + D * 0.4, 1.0); put(sfx, boom(1.8, 55), a + D * 0.4, 1.2); put(sfx, sting(1.6), a + D * 0.4, 1.0)
                put(sfx, vibra_(D * 0.3), a + D * 0.4, 0.8)
            if n == "manta": put(sfx, lp(rng.normal(0, 1, int(SR * 0.5)), 600) * np.exp(-T(0.5) * 6) * 0.6, a + 0.1, 1.0); put(sfx, heartbeat(5, 120), a + D * 0.3, 0.7)
            if n == "pulgares":
                put(sfx, beep(0.12, 900) * 0.6, a + D * 0.1, 0.8)
                for i in range(9): put(sfx, tecla_(), a + D * 0.3 + i * D * 0.045, 0.9)
                put(sfx, whoosh(0.4), a + D * 0.82, 1.0); put(sfx, sting(1.4), a + D * 0.84, 1.0)
            if n == "bajas":
                for i in range(int(D * 0.95 / 0.9)): put(sfx, step(), a + 0.2 + i * 0.9, 0.9)
                put(sfx, riser(D), a, 0.6)
            if n == "final": put(sfx, lp(rng.normal(0, 1, int(SR * 0.8)), 300) * np.exp(-T(0.8) * 3) * 0.7, a + 0.1, 1.0); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 10 ----
        if os.environ.get("EP") == "3am10":
            zumbido_ = lambda d: (np.sin(2 * np.pi * 100 * T(d)) * 0.5 + np.sin(2 * np.pi * 200 * T(d)) * 0.25) * 0.08     # fluorescente
            puertas_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 300, 1200) * np.minimum(1, T(d) * 8) * np.minimum(1, (d - T(d)) * 8) * 0.35
            golpe_ = lambda: lp(rng.normal(0, 1, int(SR * 0.25)), 500) * np.exp(-T(0.25) * 20) * 1.0 + np.sin(2 * np.pi * 180 * T(0.25)) * np.exp(-T(0.25) * 15) * 0.4
            llave_ = lambda: bp(rng.normal(0, 1, int(SR * 0.12)), 2500, 7000) * np.exp(-T(0.12) * 30) * 0.6
            if n == "panel": put(sfx, ding(), a + 0.05, 1.0); put(sfx, sting(1.2) * 0.6, a, 0.9); put(sfx, zumbido_(D), a, 0.8)
            if n == "abre": put(sfx, puertas_(D * 0.6), a + D * 0.05, 1.0); put(sfx, zumbido_(D), a, 1.0)
            if n == "puerta": put(sfx, zumbido_(D), a, 1.0); put(sfx, heartbeat(3, 90), a + D * 0.5, 0.6)
            if n == "llaves":
                for i in range(5): put(sfx, llave_(), a + D * (0.5 + i * 0.09), 0.8)
            if n == "sales":
                for i in range(int(D * 0.6 / 0.5)): put(sfx, step(), a + 0.1 + i * 0.5, 0.8)
                put(sfx, riser(D * 0.4), a + D * 0.6, 0.6)
            if n == "cara": put(sfx, boom(2.0, 55), a + D * 0.05, 1.3); put(sfx, sting(1.6), a + D * 0.05, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.08, 0.6)
            if n == "voz":
                for i in range(int(D * 0.4 / 0.25)): put(sfx, step(), a + i * 0.25, 0.9)
                put(sfx, heartbeat(4, 120), a + D * 0.3, 0.7)
            if n == "cierra":
                put(sfx, puertas_(D * 0.4), a, 1.0); put(sfx, ding(), a + D * 0.55, 0.8)
                for i in range(5): put(sfx, golpe_(), a + D * 0.42 + i * 0.35, 1.0)
            if n == "final": put(sfx, zumbido_(D), a, 0.8); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 9 ----
        if os.environ.get("EP") == "3am9":
            viento_ = lambda d: bp(rng.normal(0, 1, int(SR * d)), 200, 700) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * T(d))) * 0.25
            cruje_ = lambda: bp(rng.normal(0, 1, int(SR * 0.22)), 900, 3500) * np.exp(-T(0.22) * 14) * 0.7      # pisada en la nieve
            gota_ = lambda: np.sin(2 * np.pi * (1400 - 900 * T(0.08)) * T(0.08)) * np.exp(-T(0.08) * 50) * 0.5   # plic
            clank_ = lambda: bp(rng.normal(0, 1, int(SR * 0.3)), 1500, 5000) * np.exp(-T(0.3) * 18) + np.sin(2 * np.pi * 2200 * T(0.3)) * np.exp(-T(0.3) * 12) * 0.4
            if n == "ventana": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, viento_(D), a, 0.9)
            if n == "ninguna":
                put(sfx, viento_(D), a, 0.7)
                for i in range(int(D / 0.5)): put(sfx, cruje_(), a + 0.2 + i * 0.5, 0.6)
                put(sfx, heartbeat(3, 90), a + D * 0.65, 0.6)
            if n == "bajas":
                for i in range(int(D * 0.5 / 0.42)): put(sfx, step(), a + 0.1 + i * 0.42, 0.8)
                for i in range(4): put(sfx, gota_(), a + D * (0.45 + i * 0.13), 0.8)
            if n == "cerrojo": put(sfx, clank_(), a + D * 0.32, 1.0); put(sfx, boom(1.4, 60), a + D * 0.33, 0.9); put(sfx, heartbeat(4, 110), a + D * 0.5, 0.7)
            if n == "charcos":
                for i in range(6): put(sfx, gota_(), a + 0.3 + i * D * 0.14, 0.8)
                put(sfx, riser(D), a, 0.5); put(sfx, heartbeat(4, 130), a + D * 0.4, 0.7)
            if n == "cuarto":
                put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.25, a, 1.0)
                for i in range(int(D / 0.6)): put(sfx, gota_(), a + 0.2 + i * 0.6, 0.7)
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.4)), 300, 1500) * np.exp(-T(0.4) * 4) * 0.8, a + D * 0.62, 1.0)   # crujido del cuello
                put(sfx, sting(1.2) * 0.7, a + D * 0.7, 0.8)
            if n == "voz":
                put(sfx, boom(2.0, 55), a + D * 0.08, 1.3); put(sfx, sting(1.6), a + D * 0.08, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.1, 0.6)
                put(sfx, viento_(D) * 0.6, a, 0.6)
            if n == "final": put(sfx, gota_(), a + 0.4, 0.8); put(sfx, gota_(), a + 1.0, 0.8); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 8 ----
        if os.environ.get("EP") == "3am8":
            def vibra_(d):                                                                       # móvil vibrando sobre madera
                x = np.sin(2 * np.pi * 160 * T(d)) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * T(d)))
                return lp(x, 400) * ((T(d) % 0.9) < 0.55) * 0.5
            def tono_(d, f=440):                                                                 # tono de llamada (tuuu… tuuu…)
                return np.sin(2 * np.pi * f * T(d)) * ((T(d) % 1.6) < 0.8) * 0.18
            def timbre_(d):                                                                      # politono de móvil
                x = np.zeros(int(SR * d)); notas = (988, 1319, 988, 1319, 1175, 0)
                for i in range(int(d / 0.16)):
                    f = notas[i % len(notas)]
                    if f: tn = T(0.13); y = np.sign(np.sin(2 * np.pi * f * tn)) * np.exp(-tn * 8) * 0.12; i0 = int(i * 0.16 * SR); x[i0:i0 + len(y)] += y[: len(x) - i0]
                return lp(x, 3500)
            if n == "entrante": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, vibra_(D), a, 0.9)
            if n == "contestas": put(sfx, static(D) * 0.3, a, 0.5); put(sfx, heartbeat(4, 90), a + D * 0.5, 0.6)
            if n == "broma": put(sfx, beep(0.1, 600), a + D * 0.5, 0.9); put(sfx, beep(0.1, 450), a + D * 0.56, 0.9)
            if n == "devuelves": put(sfx, tono_(D * 0.9), a + 0.2, 0.9)
            if n == "suena":
                put(sfx, tono_(D * 0.3), a, 0.8)
                put(sfx, lp(timbre_(D * 0.7), 1800), a + D * 0.3, 1.0); put(sfx, vibra_(D * 0.7), a + D * 0.3, 0.7)
                put(sfx, boom(1.4, 60), a + D * 0.3, 1.0); put(sfx, sting(1.2), a + D * 0.3, 0.8)
            if n == "coge":
                put(sfx, lp(timbre_(D * 0.45), 1800), a, 0.9)
                put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.3)), 200, 800) * 0.35, a + D * 0.1, 0.7); put(sfx, beep(0.08, 900), a + D * 0.47, 0.8)
                put(sfx, heartbeat(4, 120), a + D * 0.5, 0.8)
            if n == "abajo":
                put(sfx, boom(2.0, 55), a + D * 0.12, 1.3); put(sfx, sting(1.6), a + D * 0.12, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.14, 0.6)
                put(sfx, static(D * 0.8) * 0.4, a, 0.5)
            if n == "espera": put(sfx, heartbeat(5, 110), a, 0.8); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 160) * 0.2, a, 1.0)
            if n == "final": put(sfx, lp(timbre_(D * 0.4), 1500), a + D * 0.4, 0.6); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 7 ----
        if os.environ.get("EP") == "3am7":
            cruje_ = lambda: bp(rng.normal(0, 1, int(SR * 0.5)), 180, 900) * np.sin(np.pi * T(0.5) / 0.5) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * T(0.5)))
            tono_ = lambda: (np.sin(2 * np.pi * 425 * T(0.4)) * 0.25) * np.minimum(1, (0.4 - T(0.4)) * 40)       # tono de llamada
            def risa_(n=5, f0=520):                                                                              # risita de payaso, apagada
                out_ = np.zeros(int(SR * (0.16 * n + 0.3)))
                for i in range(n):
                    d = 0.12; x = np.sin(2 * np.pi * (f0 - i * 25) * T(d) * (1 + 0.08 * np.sin(T(d) * 60))) * np.sin(np.pi * T(d) / d)
                    i0 = int(i * 0.16 * SR); out_[i0:i0 + len(x)] += x
                return bp(out_, 300, 2500) * 0.4
            if n == "salon": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, boom(1.6, 50), a, 0.6)
            if n == "cocina":
                for i in range(int(D * 0.4 / 0.4)): put(sfx, step() * 0.7, a + 0.1 + i * 0.4, 0.7)
                put(sfx, sting(1.0) * 0.6, a + D * 0.45, 0.9); put(sfx, heartbeat(4, 100), a + D * 0.5, 0.6)
            if n == "llamas":
                for i in range(2): put(sfx, tono_(), a + D * 0.35 + i * 0.9, 0.8)
                put(sfx, cruje_(), a + D * 0.6, 0.5)
            if n == "padre": put(sfx, static(D) * 0.4, a, 0.5); put(sfx, boom(1.2, 70), a + D * 0.5, 0.8); put(sfx, heartbeat(4, 120), a + D * 0.5, 0.7)
            if n == "vacia": put(sfx, whoosh(0.4), a, 0.8); put(sfx, boom(1.6, 60), a + D * 0.45, 1.1); put(sfx, sting(1.2), a + D * 0.45, 0.9)
            if n == "escalera":
                for i in range(int(D / 0.2)): put(sfx, step(), a + 0.05 + i * 0.2, 0.8)
                for fr in (0.35, 0.55, 0.75, 0.9): put(sfx, cruje_(), a + D * fr, 0.9)
            if n == "detras":
                put(sfx, risa_(), a + D * 0.15, 0.5); put(sfx, heartbeat(3, 130), a, 0.6)
                put(sfx, boom(2.0, 55), a + D * 0.5, 1.3); put(sfx, sting(1.6), a + D * 0.5, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.52, 0.7)
            if n == "final": put(sfx, risa_(4, 440), a + D * 0.2, 0.4); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 6 ----
        if os.environ.get("EP") == "3am6":
            def nana_(d, g=1.0, f0=440):                     # nana tarareada por el altavoz del vigilabebés (Brahms, dominio público)
                mel = [(4, .5), (4, .5), (7, 1.5), (4, .5), (4, .5), (7, 1.5), (4, .5), (7, .5), (12, 1), (11, 1), (9, 1), (9, 1), (7, 1)]
                out_ = np.zeros(int(SR * d)); tt, k = 0.0, 0
                while tt < d - 0.3:
                    st, du = mel[k % len(mel)]; du *= 0.42
                    tn = T(min(du * 1.3, d - tt)); f = f0 * 2 ** (st / 12) * (1 + 0.01 * np.sin(tt * 3))
                    x = (np.sin(2 * np.pi * f * tn) + 0.25 * np.sin(4 * np.pi * f * tn)) * np.minimum(1, tn * 30) * np.exp(-tn * 1.5)
                    i0 = int(tt * SR); out_[i0:i0 + len(x)] += x[: len(out_) - i0]; tt += du; k += 1
                return (bp(out_, 400, 3000) * 0.35 + static(d)[: len(out_)] * 0.25) * g
            if n == "vigila": put(sfx, sting(1.2) * 0.5, a, 1.0); put(sfx, nana_(D), a, 0.9)
            if n == "solos": put(sfx, nana_(D, f0=415), a, 0.8); put(sfx, heartbeat(3, 80), a + D * 0.3, 0.5)
            if n == "contestas":
                put(sfx, nana_(D * 0.62, f0=440), a, 0.8); put(sfx, beep(0.08, 1500), a + D * 0.27, 1.0)
                put(sfx, static(0.5), a + D * 0.3, 0.6); put(sfx, beep(0.08, 900), a + D * 0.62, 0.8)
            if n == "pasillo":
                for i in range(int(D / 0.3)): put(sfx, step(), a + 0.05 + i * 0.3, 0.8)
                put(sfx, whoosh(0.6, False), a + D * 0.5, 1.2); put(sfx, sting(0.8) * 0.6, a + D * 0.55, 0.8)
            if n == "cuna":
                put(sfx, heartbeat(4, 90), a, 0.6)
                for i in range(int(D / 0.9)): put(sfx, _nota(880 * 2 ** ((0, 4, 7, 4)[i % 4] / 12), 1.0, "caja"), a + 0.2 + i * 0.9, 0.05)   # el móvil de la cuna
            if n == "suena": put(sfx, static(0.6), a + D * 0.45, 0.8); put(sfx, boom(1.4, 70), a + D * 0.5, 0.9); put(sfx, riser(D * 0.5), a + D * 0.5, 0.4)
            if n == "entiendes": put(sfx, impact() * 0.7, a, 0.9); put(sfx, nana_(D, f0=330), a + 0.2, 0.7); put(sfx, heartbeat(4, 130), a + D * 0.2, 0.8)
            if n == "tucama":
                put(sfx, nana_(D * 0.55, f0=300), a, 0.6); put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.3)), 200, 800) * 0.3, a + D * 0.3, 0.6)
                put(sfx, boom(2.0, 55), a + D * 0.55, 1.3); put(sfx, sting(1.6), a + D * 0.55, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.57, 0.7)
            if n == "final": put(sfx, nana_(D * 0.5, f0=300), a, 0.6); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 5 ----
        if os.environ.get("EP") == "3am5":
            lame_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 250, 1200) * np.sin(np.pi * T(0.35) / 0.35) * 0.7   # lametón húmedo
            gota_ = lambda: np.sin(2 * np.pi * (1400 - 900 * T(0.09) / 0.09) * T(0.09)) * np.exp(-T(0.09) * 40) * 0.5
            if n == "cama":
                put(sfx, sting(1.2) * 0.6, a, 1.0)
                for f_ in (0.52, 0.68, 0.84): put(sfx, lame_(), a + D * f_, 1.0)
            if n == "siempre":
                for f_ in (0.1, 0.35, 0.6): put(sfx, lame_(), a + D * f_, 0.8)
                put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.15, a, 1.0)
            if n == "gotea":
                for i in range(int(D / 0.55)): put(sfx, gota_(), a + 0.2 + i * 0.55, 1.0)
                put(sfx, heartbeat(3, 80), a + D * 0.4, 0.6)
            if n == "pasillo":
                for i in range(int(D / 0.42)): put(sfx, step() * 0.7, a + 0.1 + i * 0.42, 0.7); put(sfx, gota_(), a + 0.3 + i * 0.42, 0.8)
                put(sfx, buzz(D) * 0.5, a, 0.6)
            if n == "ducha":
                for i in range(int(D / 0.6)): put(sfx, gota_(), a + 0.1 + i * 0.6, 0.9)
                put(sfx, boom(1.4, 70), a + D * 0.25, 0.9); put(sfx, heartbeat(5, 110), a + D * 0.35, 0.8)
            if n == "espejo":
                put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.45)), 2000, 6000) * 0.12, a + D * 0.2, 0.8)   # dedo en el cristal
                put(sfx, riser(D * 0.4), a + D * 0.5, 0.5)
            if n == "entiendes":
                put(sfx, impact() * 0.7, a, 0.9); put(sfx, lame_(), a + D * 0.3, 1.1); put(sfx, lame_(), a + D * 0.55, 1.1)
                put(sfx, heartbeat(4, 130), a + D * 0.2, 0.8)
            if n == "sale":
                put(sfx, bp(rng.normal(0, 1, int(SR * D * 0.4)), 200, 800) * 0.4, a + D * 0.08, 0.8)   # arrastre
                put(sfx, boom(2.0, 55), a + D * 0.45, 1.3); put(sfx, sting(1.6), a + D * 0.45, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.47, 0.7)
                for i in range(6): put(sfx, step(), a + D * 0.5 + i * 0.14, 0.9)
            if n == "final": put(sfx, lame_(), a + D * 0.2, 0.8); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 4 ----
        if os.environ.get("EP") == "3am4":
            if n == "pasos":
                put(sfx, sting(1.2) * 0.6, a, 1.0)
                for i in range(6): put(sfx, step(), a + D * 0.3 + i * 0.32, 0.6 + 0.08 * i)
                put(sfx, heartbeat(3, 80), a + D * 0.75, 0.6)
            if n == "mirilla":
                for i in range(int(D * 0.4 / 0.45)): put(sfx, step() * 0.6, a + 0.1 + i * 0.45, 0.6)
                put(sfx, boom(1.6, 60), a + D * 0.5, 1.1); put(sfx, sting(1.4), a + D * 0.5, 0.9)
            if n == "punto": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 160) * 0.25, a, 1.0); put(sfx, heartbeat(5, 90), a + 0.3, 0.8)
            if n == "llamas":
                for i in range(2): put(sfx, beep(0.4, 440) * 0.8, a + 0.6 + i * 0.9, 0.8)
            if n == "recepcion": put(sfx, static(D) * 0.2, a, 0.4); put(sfx, riser(D * 0.6), a + D * 0.4, 0.5)
            if n == "entiendes": put(sfx, powerdown(0.8) * 0.5, a + 0.1, 0.6); put(sfx, heartbeat(5, 120), a + D * 0.3, 0.8)
            if n == "parpadea":
                put(sfx, riser(D * 0.45), a, 0.5)
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.15)), 200, 900) * np.exp(-T(0.15) * 20), a + D * 0.42, 1.0)   # chasquido húmedo
                put(sfx, boom(2.0, 55), a + D * 0.5, 1.3); put(sfx, sting(1.6), a + D * 0.5, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.52, 0.7)
            if n == "rendija":
                put(sfx, lp(rng.normal(0, 1, int(SR * D * 0.42)), 120) * 0.2, a, 1.0)
                put(sfx, boom(1.6, 60), a + D * 0.42 + 0.7, 1.2); put(sfx, sting(1.2), a + D * 0.42 + 0.7, 0.9)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 1 ----
        if os.environ.get("EP") == "3am2":
            motor_ = lambda d: lp(rng.normal(0, 1, int(SR * d)), 140) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * T(d))) * 0.5
            largas_ = lambda: np.pad(hp(rng.normal(0, 1, int(SR * 0.05)), 2500) * np.exp(-T(0.05) * 80) * 0.9, (0, int(SR * 0.45))) + boom(0.5, 110) * 0.35
            cruj_ = lambda: bp(rng.normal(0, 1, int(SR * 0.35)), 300, 1400) * np.exp(-T(0.35) * 5) * (rng.random(int(SR * 0.35)) > 0.7) * 1.6
            if n == "carretera":
                put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, motor_(D), a, 0.8)
                for f_ in (0.55, 0.72, 0.86): put(sfx, largas_(), a + D * f_, 1.0)
            if n == "largas":
                put(sfx, motor_(D), a, 0.8); put(sfx, heartbeat(5, 110), a + 0.3, 0.6)
                for f_ in (0.04, 0.3, 0.53, 0.76): put(sfx, largas_(), a + D * f_, 1.1)
            if n == "cruje":
                put(sfx, motor_(D), a, 0.8)
                for f_ in (0.12, 0.42, 0.7): put(sfx, largas_(), a + D * f_, 1.0); put(sfx, cruj_(), a + D * f_ + 0.08, 1.0)
            if n == "paras":
                put(sfx, motor_(D * 0.5) * np.linspace(1, 0, int(SR * D * 0.5)), a, 0.8)
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.9)), 1500, 5000) * np.linspace(0.6, 0, int(SR * 0.9)), a + 0.3, 0.5)   # frenazo
                put(sfx, impact() * 0.5, a + D * 0.8, 0.6); put(sfx, heartbeat(4, 120), a + D * 0.5, 0.7)
            if n == "conductor":
                put(sfx, impact() * 0.6, a + 0.1, 0.7)   # portazo
                for i in range(int(D * 0.38 / 0.17)): put(sfx, step(), a + 0.3 + i * 0.17, 0.9)
                put(sfx, sting(1.2), a + D * 0.42, 0.7)
                for i in range(3): put(sfx, impact() * 0.5, a + D * (0.5 + i * 0.12), 0.6)   # golpes en el cristal
            if n == "entiendes":
                put(sfx, riser(D * 0.7), a, 0.4); put(sfx, powerdown(0.8) * 0.5, a + D * 0.62, 0.7)
                put(sfx, cruj_(), a + D * 0.75, 1.1); put(sfx, heartbeat(3, 70), a + D * 0.7, 0.8)
            if n == "retrovisor":
                put(sfx, cruj_(), a + D * 0.25, 1.0)
                put(sfx, boom(2.0, 55), a + D * 0.38, 1.3); put(sfx, sting(1.6), a + D * 0.38, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.4, 0.7)
            if n == "final": put(sfx, static(D * 0.5) * 0.4, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.55, 1.3); put(sfx, sting(1.4), a + D * 0.55, 1.0)
            continue
        # ---- Si oyes esto a las 3AM · 3 ----
        if os.environ.get("EP") == "3am3":
            def jingle_():
                o = np.zeros(int(SR * 0.5)); m_ = int(SR * 0.04)
                for i in range(8):
                    j = int(SR * i * 0.05); o[j:j + m_] += hp(rng.normal(0, 1, m_), 5000) * np.exp(-T(0.04)[:m_] * 90)
                return o * 0.9
            click_ = lambda: np.pad(hp(rng.normal(0, 1, int(SR * 0.03)), 1800) * np.exp(-T(0.03) * 120), (0, int(SR * 0.1))) * 1.2
            if n == "timbre":
                put(sfx, sting(1.2) * 0.6, a, 1.0)
                for f_ in (0.3, 0.5, 0.75): put(sfx, ding() * 0.9, a + D * f_, 1.0); put(sfx, ding() * 0.7, a + D * f_ + 0.35, 0.8)
            if n == "recibidor":
                for i in range(int(D * 0.45 / 0.42)): put(sfx, step(), a + 0.1 + i * 0.42, 0.8)
                put(sfx, riser(D * 0.5), a + D * 0.45, 0.4)
            if n == "movil":
                for i in range(3): put(sfx, bp(rng.normal(0, 1, int(SR * 0.25)), 120, 300) * 0.8, a + 0.05 + i * 0.3, 1.0)
                for f_ in (0.2, 0.38, 0.56, 0.74): put(sfx, ding() * 0.5, a + D * f_, 0.8)
                put(sfx, heartbeat(4, 100), a + D * 0.5, 0.7)
            if n == "cuarto":
                for i in range(int(D / 0.13)): put(sfx, click_() * 0.35, a + 0.1 + i * 0.13 + rng.uniform(0, 0.05), 0.6)   # teclea
            if n == "silencio": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 120) * 0.2, a, 1.0); put(sfx, heartbeat(5, 70), a + D * 0.4, 0.8)
            if n == "llavero":
                put(sfx, jingle_(), a + D * 0.32, 1.0); put(sfx, jingle_(), a + D * 0.45, 0.8)
                put(sfx, click_(), a + D * 0.66, 1.0); put(sfx, riser(D * 0.4), a + D * 0.6, 0.5)
            if n == "cerradura":
                for f_ in (0.15, 0.25, 0.38): put(sfx, click_(), a + D * f_, 1.1)
                put(sfx, impact() * 0.5, a + D * 0.4, 0.7); put(sfx, heartbeat(4, 140), a + D * 0.45, 0.8)
            if n == "asoma":
                cr = bp(rng.normal(0, 1, int(SR * D * 0.4)), 400, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * T(D * 0.4))) * 0.5
                put(sfx, cr, a, 0.8)   # chirrido de la puerta
                put(sfx, boom(2.0, 55), a + D * 0.4, 1.3); put(sfx, sting(1.6), a + D * 0.4, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.42, 0.7)
            if n == "final": put(sfx, static(D * 0.5) * 0.3, a, 0.4); put(sfx, boom(2.2, 45), a + D * 0.5, 1.3); put(sfx, sting(1.4), a + D * 0.5, 1.0)
            continue
        if os.environ.get("EP") == "3am1":
            if n == "llama": put(sfx, sting(1.2) * 0.6, a, 1.0); put(sfx, beep(0.1, 880), a + 0.05, 1.0); put(sfx, beep(0.1, 880), a + 0.3, 1.0)
            if n == "bajas":
                for i in range(int(D / 0.42)): put(sfx, step(), a + 0.1 + i * 0.42, 0.9)
                put(sfx, buzz(D) * 0.6, a, 0.7)
            if n == "movil":
                for i in range(3): put(sfx, bp(rng.normal(0, 1, int(SR * 0.25)), 120, 300) * 0.8, a + 0.05 + i * 0.3, 1.0)
                put(sfx, ding() * 0.7, a + D * 0.25, 1.0); put(sfx, heartbeat(4, 100), a + D * 0.5, 0.7)
            if n == "espalda": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0); put(sfx, riser(D * 0.9), a, 0.5)
            if n == "cabeza":
                put(sfx, bp(rng.normal(0, 1, int(SR * 0.4)), 300, 1500) * np.exp(-T(0.4) * 4) * 0.8, a + D * 0.3, 1.0)   # crujido
                put(sfx, boom(2.0, 55), a + D * 0.42, 1.3); put(sfx, sting(1.6), a + D * 0.42, 1.1); put(sfx, scream(1.0) * 0.5, a + D * 0.45, 0.7)
            if n == "subes":
                for i in range(int(D / 0.17)): put(sfx, step(), a + i * 0.17, 0.9)
                put(sfx, heartbeat(4, 160), a, 0.8)
            if n == "abrazo": put(sfx, impact() * 0.7, a, 0.8); put(sfx, heartbeat(3, 120), a + 0.3, 0.6)
            if n == "tuvoz": put(sfx, static(D) * 0.3, a, 0.5); put(sfx, riser(D), a, 0.4)
            if n == "final": put(sfx, step(), a + 0.5, 1.0); put(sfx, step(), a + 1.1, 1.0); put(sfx, boom(2.2, 45), a + D * 0.62, 1.3); put(sfx, sting(1.4), a + D * 0.62, 1.0)
            continue
        if n == "ventana": put(sfx, heartbeat(5, 75), a, 0.9); put(sfx, static(0.8), a + 1.3, 0.7); put(sfx, sting(1.2), a + 1.35, 0.5)
        if n == "cara": put(sfx, boom(), a, 1.0); put(sfx, sting(1.6), a, 0.9); put(sfx, static(D), a, 0.5)
        if n == "nora":
            for i in range(7): put(sfx, step(), a + i * 0.19, 0.8)
            put(sfx, riser(1.0), a + D * 0.72 - 1.0, 0.6); put(sfx, impact(), a + D * 0.72, 0.6)
        if n == "ciudad":
            put(sfx, powerdown(1.8), a + D * 0.3, 0.8)
            for i in range(6): put(sfx, impact() * 0.4, a + D * (0.3 + i * 0.1), 0.5)
        if n == "ejercito":
            for i in range(int(D / 0.31)): put(sfx, boom(0.3, 80), a + i * 0.31, 0.45)
        if n == "doctor":
            fl = a + D * 0.58; tt = a + 0.2
            while tt < fl: put(sfx, beep(), tt, 1.0); tt += 0.625
            put(sfx, beep(a + D - fl, 1000) * 0.9, fl, 1.0)
        if n == "leo_ojos": put(sfx, boom(), a + 0.45, 1.0); put(sfx, static(0.5), a + 0.45, 0.8); put(sfx, heartbeat(4, 150), a + 0.6, 0.8)
        if n == "pasillo":
            put(sfx, buzz(D * 0.78), a, 1.0)
            for i in range(int(D / 0.55)): put(sfx, boom(0.4, 50), a + 0.2 + i * 0.55, 0.5)
            put(sfx, impact(), a + D * 0.78, 0.8)
        if n == "disparos":
            tt = a + 0.1; r = np.random.default_rng(2)
            while tt < a + D * 0.66: put(sfx, gunshot(), tt, 0.7); tt += r.uniform(0.09, 0.2)
            put(sfx, whoosh(0.4), a + D * 0.66, 1.0); put(sfx, boom(), a + D * 0.7, 0.9)
            for i in range(3): put(sfx, whoosh(0.5, False), a + D * 0.72 + i * 0.06, 0.5)
        if n == "idea": put(sfx, ding(), a + D * 0.3, 1.0); put(sfx, whoosh(0.3), a + D * 0.6, 0.8); put(sfx, impact(), a + D * 0.62, 0.7)
        if n == "espejo": put(sfx, riser(D * 0.42), a, 0.8); put(sfx, shimmer(), a + D * 0.42, 1.2); put(sfx, boom(), a + D * 0.42, 0.8)
        if n == "estallido": put(sfx, scream(D * 0.5), a, 0.9); put(sfx, boom(2.5, 55), a + D * 0.5, 1.2); put(sfx, static(1.0), a + D * 0.5, 0.6)
        if n == "amanecer": put(sfx, chime(), a, 1.0)
        if n == "giro" and os.environ.get("EP", "") in ("", "1"): put(sfx, static(D * 0.8) * np.linspace(0, 1, int(SR * D * 0.8)), a, 0.6); put(sfx, sting(1.4), a + D * 0.82, 1.0); put(sfx, boom(), a + D * 0.82, 1.0)
        if n == "final": put(sfx, boom(2.0, 45), a, 0.9); put(sfx, impact(), a + 1.2, 0.6)
        # ---- episodio 2 ----
        if n == "caja":
            for i in range(3): put(sfx, impact() * 0.5, a + D * (0.5 + 0.12 * i), 0.7); put(sfx, beep(0.05, 2400), a + D * (0.5 + 0.12 * i) + 0.02, 0.8)
        if n == "golpes":
            for h in (0.25, 0.75, 1.15, 1.45, 1.7, 1.9, 2.05): put(sfx, boom(0.5, 90), a + h, 1.0)
        if n == "grieta":
            for i in range(6): put(sfx, hp(rng.normal(0, 1, int(SR * 0.06)), 2500) * np.exp(-T(0.06) * 50) * 0.6, a + 0.15 + i * 0.22, 1.0)
            put(sfx, sting(1.4), a + D * 0.55, 1.0); put(sfx, static(0.8), a + D * 0.55, 0.6)
        if n == "libro": put(sfx, whoosh(0.5, False), a + 0.2, 0.8); put(sfx, impact() * 0.5, a + D * 0.62, 0.6)
        if n == "faro": put(sfx, chime() * 0.6, a + D * 0.4, 1.0)
        if n in ("convoy", "revienta"):
            t_ = T(D); put(sfx, lp(rng.normal(0, 1, len(t_)), 180) * 0.35 * (1 if n == "convoy" else (t_ < D * 0.33)), a, 1.0)
        if n == "revienta": put(sfx, boom(2.2, 60), a + D * 0.33, 1.3); put(sfx, scream(1.6) * 0.7, a + D * 0.45, 0.8)
        if n == "ataque":
            for i in range(4): put(sfx, whoosh(0.5), a + D * (0.3 + 0.14 * i), 1.0); put(sfx, scream(0.5) * 0.5, a + D * (0.3 + 0.14 * i) + 0.1, 0.6)
            tt = a + 0.1; r = np.random.default_rng(4)
            while tt < a + D * 0.75: put(sfx, gunshot(), tt, 0.45); tt += r.uniform(0.12, 0.3)
        if n == "carrera":
            for i in range(int(D / 0.19)): put(sfx, step(), a + i * 0.19, 0.9)
            put(sfx, heartbeat(5, 140), a, 0.7)
        if n == "escalera":
            for i in range(int(D / 0.16)): put(sfx, step() * 1.2, a + i * 0.16, 0.8)
            put(sfx, riser(D), a, 0.5)
        if n == "palanca":
            for i in range(6): put(sfx, impact() * 0.35, a + D * 0.35 + i * 0.12, 0.7)
        if n == "frente": put(sfx, heartbeat(6, 90), a, 1.0); put(sfx, riser(D * 0.9), a, 0.6); put(sfx, static(0.8), a + D * 0.8, 0.6)
        if n == "luz": put(sfx, impact(), a + D * 0.45 - 0.1, 1.0); put(sfx, boom(2.0, 50), a + D * 0.45, 1.2); put(sfx, shimmer() * 2, a + D * 0.45, 1.0); put(sfx, scream(D * 0.4), a + D * 0.48, 0.8)
        if n == "encerrado": put(sfx, chime(), a + 0.1, 1.0)
        # ---- episodio 3 ----
        if n == "sonrisa": put(sfx, sting(1.2) * 0.6, a + D * 0.5, 1.0); put(sfx, static(0.4), a + D * 0.5, 0.5)
        if n == "pared":
            for i in range(int(D / 0.5)): put(sfx, beep(0.03, 1800) * 0.6, a + i * 0.5, 1.0)
        if n == "espejos":
            for i in range(3): put(sfx, impact() * 0.6, a + 0.25 + i * 0.35, 0.8); put(sfx, hp(rng.normal(0, 1, int(SR * 0.3)), 3000) * np.exp(-T(0.3) * 12) * 0.5, a + 0.25 + i * 0.35, 1.0)
        if n == "rayos": put(sfx, buzz(D * 0.8), a + 0.2, 1.0); put(sfx, sting(1.2), a + D * 0.55, 0.8)
        if n == "prohibido": put(sfx, impact(), a + D * 0.55, 0.9); put(sfx, heartbeat(3, 90), a, 0.6)
        if n == "mirada": put(sfx, heartbeat(5, 120), a, 0.9); put(sfx, riser(D * 0.7), a, 0.7); put(sfx, boom(2.0, 40), a + D * 0.75, 1.1)
        if n in ("mundo", "jaula"): put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0)
        if n == "gigante": put(sfx, boom(2.5, 45), a + 0.2, 1.1); put(sfx, scream(1.5) * 0.6, a + D * 0.5, 0.7)
        if n == "linterna": put(sfx, beep(0.05, 3000), a + D * 0.65, 1.0); put(sfx, shimmer(), a + D * 0.65, 1.0)
        if n == "destellos":
            for h in (0.3, 0.55, 0.8): put(sfx, boom(0.8, 90), a + D * h, 1.0); put(sfx, shimmer() * 0.8, a + D * h, 1.0)
            put(sfx, scream(D * 0.6) * 0.6, a + D * 0.32, 0.6)
        if n == "rescate": put(sfx, impact(), a + D * 0.15, 1.0); put(sfx, whoosh(0.5, False), a + D * 0.18, 0.8); put(sfx, chime() * 0.5, a + D * 0.6, 1.0)
        if n == "puerta":
            for i in range(int(D / 0.19)): put(sfx, step(), a + i * 0.19, 0.9)
            put(sfx, riser(D), a, 0.6)
        if n == "giro" and os.environ.get("EP") == "3":
            t_ = T(D * 0.6); put(sfx, lp(rng.normal(0, 1, len(t_)), 1500) * 0.15, a, 1.0)
            put(sfx, sting(1.4), a + D * 0.68, 1.1); put(sfx, boom(), a + D * 0.68, 1.0)
        # ---- episodio 3 ----
        if n == "sonrisa": put(sfx, sting(1.2) * 0.6, a + D * 0.5, 1.0); put(sfx, static(0.4), a + D * 0.5, 0.5)
        if n == "pared":
            for i in range(int(D / 0.5)): put(sfx, beep(0.03, 1800) * 0.6, a + i * 0.5, 1.0)
        if n == "espejos":
            for i in range(3): put(sfx, impact() * 0.6, a + 0.25 + i * 0.35, 0.8); put(sfx, hp(rng.normal(0, 1, int(SR * 0.3)), 3000) * np.exp(-T(0.3) * 12) * 0.5, a + 0.25 + i * 0.35, 1.0)
        if n == "rayos": put(sfx, buzz(D * 0.8), a + 0.2, 1.0); put(sfx, sting(1.2), a + D * 0.55, 0.8)
        if n == "prohibido": put(sfx, impact(), a + D * 0.55, 0.9); put(sfx, heartbeat(3, 90), a, 0.6)
        if n == "mirada": put(sfx, heartbeat(5, 120), a, 0.9); put(sfx, riser(D * 0.7), a, 0.7); put(sfx, boom(2.0, 40), a + D * 0.75, 1.1)
        if n in ("mundo", "jaula"): put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0)
        if n == "gigante": put(sfx, boom(2.5, 45), a + 0.2, 1.1); put(sfx, scream(1.5) * 0.6, a + D * 0.5, 0.7)
        if n == "linterna": put(sfx, beep(0.05, 3000), a + D * 0.65, 1.0); put(sfx, shimmer(), a + D * 0.65, 1.0)
        if n == "destellos":
            for h in (0.3, 0.55, 0.8): put(sfx, boom(0.8, 90), a + D * h, 1.0); put(sfx, shimmer() * 0.8, a + D * h, 1.0)
            put(sfx, scream(D * 0.6) * 0.6, a + D * 0.32, 0.6)
        if n == "rescate": put(sfx, impact(), a + D * 0.15, 1.0); put(sfx, whoosh(0.5, False), a + D * 0.18, 0.8); put(sfx, chime() * 0.5, a + D * 0.6, 1.0)
        if n == "puerta":
            for i in range(int(D / 0.19)): put(sfx, step(), a + i * 0.19, 0.9)
            put(sfx, riser(D), a, 0.6)
        if n == "giro" and os.environ.get("EP") == "3":
            t_ = T(D * 0.6); put(sfx, lp(rng.normal(0, 1, len(t_)), 1500) * 0.15, a, 1.0)
            put(sfx, sting(1.4), a + D * 0.68, 1.1); put(sfx, boom(), a + D * 0.68, 1.0)
        if n == "giro" and os.environ.get("EP") == "2":
            tt = a + 0.2
            while tt < a + D * 0.2: put(sfx, beep(), tt, 1.0); tt += 0.625
            put(sfx, beep(D * 0.42, 1000) * 0.9, a + D * 0.2, 1.0)
            put(sfx, sting(1.4), a + D * 0.62, 1.1); put(sfx, boom(), a + D * 0.62, 1.0)
        # ---- episodio 4 ----
        if n == "camara": put(sfx, heartbeat(5, 110), a, 0.8); put(sfx, beep(0.08, 1400), a + D * 0.45, 1.0); put(sfx, static(0.4), a + D * 0.55, 0.6)
        if n == "grabando": put(sfx, buzz(D), a, 0.7); put(sfx, static(D) * 0.3, a, 0.5)
        if n == "sala":
            for i in range(int(D * 0.42 / 0.3)): put(sfx, step(), a + i * 0.3, 0.8)
            put(sfx, boom(1.2, 80), a + D * 0.6, 1.1); put(sfx, impact(), a + D * 0.6, 0.8)
            for i in range(3): put(sfx, beep(0.04, 3200 + 500 * i), a + D * 0.72 + i * 0.07, 0.8)
        if n == "cinta": put(sfx, chime() * 0.5, a, 1.0)
        if n == "tele": put(sfx, static(D * 0.4), a, 0.9); put(sfx, beep(0.05, 600), a + D * 0.4, 1.0); put(sfx, buzz(D * 0.6), a + D * 0.4, 0.6)
        if n == "mensaje": put(sfx, buzz(D) * 0.7, a, 0.6)
        if n == "brigida":
            t_ = T(D); put(sfx, hp(rng.normal(0, 1, len(t_)), 2500) * 0.12, a, 1.0)
            put(sfx, boom(2.4, 40), a + D * 0.3, 1.2)
        if n == "habitacion":
            t_ = T(D * 0.5); f_ = 180 + 120 * np.sin(2 * np.pi * 0.8 * t_)
            put(sfx, bp(np.sign(np.sin(2 * np.pi * np.cumsum(f_) / SR)), 300, 2000) * 0.15 * np.sin(np.pi * t_ / (D * 0.5)), a + D * 0.15, 1.0)
            put(sfx, sting(1.4), a + D * 0.55, 1.0); put(sfx, static(0.5), a + D * 0.55, 0.6)
        if n == "numero": put(sfx, impact(), a + 0.05, 1.0); put(sfx, ding(), a + D * 0.4, 1.0)
        if n == "fallo":
            put(sfx, static(D), a, 0.9)
            for i in range(5): put(sfx, impact() * 0.4, a + D * (0.15 + 0.17 * i), 0.6)
        if n == "ojos": put(sfx, heartbeat(5, 100), a, 0.9); put(sfx, riser(D * 0.9), a, 0.6)
        if n == "apagar":
            for i in range(int(D * 0.75 * 2.2)): put(sfx, beep(0.025, 420), a + i / 2.2, 1.2); put(sfx, static(0.15), a + i / 2.2, 0.5)
        if n == "cable": put(sfx, sting(1.4), a + D * 0.3, 1.0); put(sfx, heartbeat(4, 130), a + D * 0.3, 0.8)
        if n == "voz": put(sfx, static(D), a, 0.6); put(sfx, boom(2.5, 40), a + D * 0.3, 1.2); put(sfx, scream(1.6) * 0.6, a + D * 0.35, 0.7)
        # ---- episodio 5 ----
        if n == "verja":
            t_ = T(D); put(sfx, hp(rng.normal(0, 1, len(t_)), 2500) * 0.12, a, 1.0)
            put(sfx, boom(2.4, 40), a + D * 0.25, 1.2)
            for i in range(int(D * 0.85 / 0.4)): put(sfx, step() * 0.6, a + i * 0.4, 0.7)
        if n == "linternas":
            put(sfx, beep(0.03, 2600), a + 0.05, 0.8); put(sfx, beep(0.03, 2600), a + 0.25, 0.8)
            for i in range(int(D / 0.45)): put(sfx, step() * 0.7, a + i * 0.45, 0.7)
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 250) * 0.2, a, 1.0)
        if n == "camillas": put(sfx, buzz(D * 0.7), a, 0.7); put(sfx, sting(1.2) * 0.7, a + D * 0.65, 1.0)
        if n == "silla":
            t_ = T(D * 0.75); f_ = 900 + 300 * np.sin(2 * np.pi * 2.2 * t_)
            put(sfx, bp(np.sin(2 * np.pi * np.cumsum(f_) / SR) * (np.sin(2 * np.pi * 2.2 * t_) > 0.3), 600, 3000) * 0.2, a + D * 0.1, 1.0)
            put(sfx, heartbeat(4, 120), a + D * 0.4, 0.8); put(sfx, impact(), a + D * 0.85, 0.8)
        if n == "huida":
            for i in range(int(D / 0.19)): put(sfx, step(), a + i * 0.19, 0.9)
            put(sfx, heartbeat(5, 150), a, 0.7); put(sfx, sting(1.2), a + D * 0.3, 0.9); put(sfx, static(0.5), a + D * 0.3, 0.5)
        if n == "cartel":
            for i in range(int(D * 0.8 / 0.42)): put(sfx, step() * 0.7, a + i * 0.42, 0.7)
            put(sfx, buzz(D) * 0.6, a, 0.6); put(sfx, riser(D * 0.9), a, 0.5)
        if n == "abierta":
            t_ = T(D * 0.5); f_ = 140 + 90 * np.sin(2 * np.pi * 0.9 * t_)
            put(sfx, bp(np.sign(np.sin(2 * np.pi * np.cumsum(f_) / SR)), 300, 2000) * 0.15 * np.sin(np.pi * t_ / (D * 0.5)), a + D * 0.15, 1.0)
            put(sfx, impact() * 0.5, a + D * 0.62, 0.7)
        if n == "dibujos": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0); put(sfx, shimmer() * 0.6, a + 0.3, 0.8)
        if n == "fecha": put(sfx, sting(1.4), a + D * 0.45, 1.0); put(sfx, boom(1.5, 60), a + D * 0.45, 0.9)
        if n == "ultimo": put(sfx, heartbeat(4, 110), a, 0.8); put(sfx, boom(2.2, 45), a + D * 0.4, 1.1); put(sfx, static(0.6), a + D * 0.4, 0.6)
        if n == "pasos":
            for i in range(int(D / 0.7)): put(sfx, boom(0.4, 70) * (0.4 + 0.6 * i / max(1, D / 0.7)), a + 0.2 + i * 0.7, 0.8)
        if n == "escondite":
            for i in range(int(D * 0.5 / 0.19)): put(sfx, step(), a + i * 0.19, 0.8)
            put(sfx, beep(0.03, 2600), a + D * 0.62, 1.0); put(sfx, beep(0.03, 2400), a + D * 0.66, 1.0)
            put(sfx, heartbeat(3, 130), a + D * 0.65, 0.8)
        if n == "sombra":
            put(sfx, heartbeat(6, 140), a, 0.9); put(sfx, riser(D * 0.9), a, 0.6)
            for i in range(3): put(sfx, boom(0.4, 70) * 0.5, a + 0.2 + i * 0.6, 0.7)
        if n == "anciana": put(sfx, impact(), a, 1.0); put(sfx, boom(2.0, 50), a, 1.1); put(sfx, sting(1.4) * 0.7, a + D * 0.05, 0.9); put(sfx, chime() * 0.4, a + D * 0.5, 1.0)
        # ---- episodio 6 ----
        if n == "superviviente": put(sfx, impact(), a, 0.9); put(sfx, heartbeat(5, 90), a + 0.3, 0.7); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 250) * 0.2, a, 1.0)
        if n == "quedan": put(sfx, beep(0.03, 2600), a + D * 0.45, 0.8); put(sfx, chime() * 0.35, a + D * 0.5, 1.0)
        if n == "foto": put(sfx, whoosh(0.4), a + 0.05, 0.8); put(sfx, sting(1.2) * 0.6, a + D * 0.5, 0.9)
        if n == "ninya":
            put(sfx, static(D) * 0.25, a, 0.6); put(sfx, shimmer() * 0.5, a + 0.2, 0.8)
            put(sfx, sting(1.2) * 0.7, a + D * 0.5, 0.9)
        if n == "festin": put(sfx, riser(D * 0.85), a, 0.8); put(sfx, heartbeat(6, 150), a, 0.8); put(sfx, scream(1.4) * 0.6, a + D * 0.7, 0.8); put(sfx, boom(2.2, 45), a + D * 0.85, 1.1)
        if n == "tiembla": put(sfx, heartbeat(6, 130), a, 0.9); put(sfx, buzz(D) * 0.7, a, 0.6); put(sfx, riser(D * 0.8), a + D * 0.2, 0.5)
        if n == "calma": put(sfx, whoosh(0.8, False), a + D * 0.45, 0.8); put(sfx, chime() * 0.5, a + D * 0.6, 1.0)
        if n == "secreto": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.2, a, 1.0); put(sfx, shimmer(), a + D * 0.55, 1.0)
        if n == "nombre_luz": put(sfx, riser(D * 0.55), a, 0.6); put(sfx, scream(1.2) * 0.7, a + D * 0.6, 0.8); put(sfx, boom(2.0, 55), a + D * 0.7, 1.0); put(sfx, shimmer(), a + D * 0.72, 1.0)
        if n == "olvido": put(sfx, whoosh(1.0, False), a + D * 0.25, 0.7); put(sfx, sting(1.4) * 0.5, a + D * 0.6, 0.8)
        if n == "movil":
            for i in range(3): put(sfx, buzz(0.35) * 2.5, a + 0.1 + i * 0.5, 1.0)
            put(sfx, beep(0.1, 1300), a + D * 0.3, 1.0); put(sfx, impact() * 0.6, a + D * 0.32, 0.8)
        if n == "sala_vacia":
            for i in range(int(D * 0.6 / 0.3)): put(sfx, step(), a + i * 0.3, 0.8)
            put(sfx, buzz(D) * 0.8, a, 0.7); put(sfx, boom(1.2, 80), a + D * 0.4, 0.9)
        if n == "llave": put(sfx, heartbeat(4, 120), a, 0.8); put(sfx, sting(1.4), a + D * 0.62, 1.0); put(sfx, boom(2.2, 45), a + D * 0.65, 1.1)
        if n == "huella": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0); put(sfx, boom(2.4, 40), a + D * 0.55, 1.2); put(sfx, static(0.7), a + D * 0.55, 0.7); put(sfx, scream(1.4) * 0.5, a + D * 0.6, 0.6)
        # ---- episodio 7 ----
        if n == "busqueda": put(sfx, impact(), a, 0.9); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 250) * 0.2, a, 1.0); put(sfx, sting(1.2) * 0.6, a + D * 0.4, 0.8)
        if n == "sotano":
            for i in range(int(D * 0.75 / 0.3)): put(sfx, step(), a + i * 0.3, 0.8)
            put(sfx, buzz(D) * 0.5, a, 0.6); put(sfx, whoosh(0.9, False), a + D * 0.5, 0.7)
        if n == "estanterias": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 400) * 0.25, a, 1.0); put(sfx, heartbeat(3, 80), a + 0.3, 0.6)
        if n == "carpeta": put(sfx, whoosh(0.5), a + D * 0.35, 0.9); put(sfx, ding(), a + D * 0.6, 0.8); put(sfx, impact() * 0.5, a + D * 0.6, 0.7)
        if n == "ficha": put(sfx, whoosh(0.4), a + 0.05, 0.8); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.2, a, 1.0)
        if n == "tachado":
            for i in range(10): put(sfx, bp(rng.normal(0, 1, int(SR * 0.09)), 1500, 5000) * np.exp(-T(0.09) * 20) * 0.5, a + D * 0.15 + i * 0.11, 1.0)
            put(sfx, sting(1.2) * 0.5, a + D * 0.7, 0.8)
        if n == "letra": put(sfx, riser(D * 0.4), a, 0.6); put(sfx, shimmer(), a + D * 0.45, 1.2); put(sfx, boom(1.4, 70), a + D * 0.45, 0.8)
        if n == "foto_nino": put(sfx, static(D) * 0.25, a, 0.6); put(sfx, chime() * 0.4, a + 0.3, 1.0); put(sfx, chime() * 0.3, a + D * 0.6, 1.0)
        if n == "apagon":
            for i in range(5): put(sfx, buzz(0.12) * 2, a + D * 0.25 + i * 0.16, 1.0)
            put(sfx, powerdown(1.2), a + D * 0.6, 0.9); put(sfx, heartbeat(4, 120), a + D * 0.65, 0.8)
        if n == "sabe": put(sfx, boom(2.2, 45), a, 1.2); put(sfx, sting(1.6), a, 1.0); put(sfx, riser(D * 0.6), a + 0.2, 0.6); put(sfx, static(0.6), a + D * 0.75, 0.6)
        if n == "huida" and os.environ.get("EP") == "7":
            for i in range(8): put(sfx, whoosh(0.3, i % 2 == 0), a + 0.2 + i * D / 9, 0.5)
        if n == "vuelta114":
            for i in range(int(D * 0.7 / 0.19)): put(sfx, step(), a + i * 0.19, 0.8)
            put(sfx, impact() * 0.6, a + D * 0.72, 0.8)
        if n == "tachados":
            for i in range(14): put(sfx, bp(rng.normal(0, 1, int(SR * 0.08)), 1500, 5000) * np.exp(-T(0.08) * 20) * 0.45, a + D * 0.1 + i * 0.12, 1.0)
            put(sfx, sting(1.4), a + D * 0.5, 1.0); put(sfx, heartbeat(5, 140), a + D * 0.4, 0.8)
        if n == "menos": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0); put(sfx, boom(2.4, 40), a + D * 0.72, 1.2); put(sfx, scream(1.4) * 0.5, a + D * 0.75, 0.6); put(sfx, static(0.7), a + D * 0.72, 0.7)
        # ---- episodio 8 ----
        if n == "dormidos": put(sfx, impact(), a, 0.9); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 250) * 0.25, a, 1.0); put(sfx, chime() * 0.3, a + D * 0.4, 1.0)
        if n == "corren":
            for i in range(int(D / 0.16)): put(sfx, step(), a + i * 0.16, 0.9)
            put(sfx, heartbeat(4, 130), a, 0.6)
        if n == "cabezas":
            for i in range(6): put(sfx, bp(rng.normal(0, 1, int(SR * 0.12)), 300, 1500) * np.exp(-T(0.12) * 25) * 0.6, a + D * 0.2 + i * D * 0.11, 1.0)
            put(sfx, sting(1.2) * 0.5, a + D * 0.7, 0.8)
        if n == "persigue":
            put(sfx, boom(2.2, 45), a, 1.2); put(sfx, sting(1.6), a + 0.1, 1.0); put(sfx, riser(D * 0.7), a + 0.2, 0.6)
            for i in range(int(D / 0.3)): put(sfx, boom(0.3, 55) * 0.6, a + i * 0.3, 0.9)
        if n == "placa":
            for i in range(int(D * 0.6 / 0.2)): put(sfx, step(), a + i * 0.2, 0.8)
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.2, a, 1.0)
        if n == "tomas":
            for i in range(6): put(sfx, bp(rng.normal(0, 1, int(SR * 0.15)), 800, 3000) * np.sin(np.pi * T(0.15) / 0.15) * 0.3, a + D * 0.05 + i * 0.13, 1.0)
            put(sfx, riser(D * 0.4), a + D * 0.2, 0.6); put(sfx, shimmer(), a + D * 0.6, 1.2); put(sfx, boom(1.4, 70), a + D * 0.6, 0.8)
        if n == "coche":
            for i in range(int(D * 0.8 / 0.17)): put(sfx, step(), a + i * 0.17, 0.8)
            put(sfx, impact() * 0.5, a + D * 0.8, 0.8)
        if n == "vacio": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0); put(sfx, boom(2.4, 40), a + D * 0.6, 1.2); put(sfx, scream(1.2) * 0.4, a + D * 0.62, 0.6); put(sfx, static(0.6), a + D * 0.6, 0.7)
        # ---- episodio 9 ----
        if n == "faro_lejos": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0); put(sfx, powerdown(1.0)[::-1].copy(), a + D * 0.4 - 1.0, 0.6); put(sfx, boom(1.6, 60), a + D * 0.4, 1.1); put(sfx, shimmer(), a + D * 0.42, 0.8)
        if n == "puerta_faro":
            for i in range(int(D * 0.6 / 0.3)): put(sfx, step(), a + i * 0.3, 0.8)
            for i in range(5): put(sfx, bp(rng.normal(0, 1, int(SR * 0.1)), 1500, 5000) * np.exp(-T(0.1) * 20) * 0.4, a + D * 0.05 + i * 0.13, 1.0)
            put(sfx, lp(rng.normal(0, 1, int(SR * 1.2)), 500) * np.linspace(0, 0.5, int(SR * 1.2)), a + D * 0.55, 0.8); put(sfx, sting(1.2) * 0.5, a + D * 0.6, 0.8)
        if n == "escalones":
            for i in range(int(D * 0.95 / 0.17)): put(sfx, step(), a + i * 0.17, 0.85)
            put(sfx, heartbeat(5, 130), a, 0.6)
        if n == "voz_arriba": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0); put(sfx, riser(D * 0.6), a + 0.2, 0.5)
        if n == "sala_faro":
            for i in range(int(D * 0.75 / 0.4)): put(sfx, step(), a + i * 0.4, 0.7)
            put(sfx, buzz(D) * 0.4, a, 0.6); put(sfx, heartbeat(4, 90), a + D * 0.4, 0.6)
        if n == "hombro": put(sfx, heartbeat(5, 120), a, 0.8); put(sfx, sting(1.2) * 0.6, a + D * 0.72, 0.9); put(sfx, static(0.4), a + D * 0.72, 0.5)
        if n == "giro" and os.environ.get("EP") == "9":
            put(sfx, boom(2.4, 40), a + D * 0.25, 1.2); put(sfx, sting(1.6), a + D * 0.25, 1.0); put(sfx, scream(1.4) * 0.5, a + D * 0.3, 0.6)
            put(sfx, riser(D * 0.5), a + D * 0.35, 0.6); put(sfx, static(0.7), a + D * 0.8, 0.7)
        # ---- episodio 10 ----
        if n == "acorralados":
            put(sfx, heartbeat(5, 120), a, 0.7); put(sfx, sting(1.2) * 0.6, a + 0.1, 0.8)
            for i in range(int(D * 0.5 / 0.17)): put(sfx, step(), a + D * 0.45 + i * 0.17, 0.85)
        if n == "atascada":
            for i in range(6): put(sfx, impact() * 0.35, a + 0.15 + i * D * 0.14, 0.8)
            put(sfx, riser(D * 0.9), a, 0.6); put(sfx, heartbeat(4, 140), a, 0.6)
        if n == "luz_faro":
            put(sfx, impact(), a + D * 0.4, 1.0); put(sfx, boom(2.2, 55), a + D * 0.42, 1.2); put(sfx, shimmer(), a + D * 0.42, 1.2)
            put(sfx, scream(1.4) * 0.6, a + D * 0.45, 0.7)
        if n == "tomas_grito": put(sfx, buzz(D) * 0.4, a, 0.6); put(sfx, riser(D * 0.6), a, 0.6); put(sfx, boom(1.6, 70), a + D * 0.65, 1.1); put(sfx, shimmer(), a + D * 0.65, 1.2)
        if n == "encoge": put(sfx, scream(D * 0.8) * 0.6, a, 0.7); put(sfx, whoosh(D * 0.8, up=False), a + 0.1, 0.8); put(sfx, chime(), a + D * 0.85, 1.0)
        if n == "nino": put(sfx, shimmer() * 0.7, a, 0.8); put(sfx, chime() * 0.6, a + D * 0.5, 0.7)
        if n == "giro" and os.environ.get("EP") == "10":
            put(sfx, heartbeat(4, 80), a, 0.6); put(sfx, static(0.5) * 0.6, a + D * 0.6, 0.6); put(sfx, sting(1.4) * 0.7, a + D * 0.75, 0.9)
        # ---- episodio 11 (final de temporada 1) ----
        if n == "descansa": put(sfx, buzz(D) * 0.25, a, 0.5); put(sfx, chime() * 0.5, a + D * 0.55, 0.7)
        if n == "hacia_luz":
            for i in range(int(D * 0.5 / 0.35)): put(sfx, step() * 0.5, a + D * 0.15 + i * 0.35, 0.6)
            put(sfx, riser(D * 0.5), a + D * 0.2, 0.5); put(sfx, shimmer(), a + D * 0.66, 1.2); put(sfx, chime(), a + D * 0.7, 1.0)
        if n == "despiertan":
            put(sfx, shimmer() * 0.6, a, 0.8)
            for i in range(8): put(sfx, bp(rng.normal(0, 1, int(SR * 0.12)), 300, 1500) * np.exp(-T(0.12) * 25) * 0.4, a + D * (0.22 + 0.07 * i), 0.8)
        if n == "galeria":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 400) * 0.25, a, 1.0)    # mar
            for i in range(int(D * 0.5 / 0.17)): put(sfx, step(), a + D * 0.25 + i * 0.17, 0.8)
        if n == "carmen_vive": put(sfx, chime() * 0.7, a + D * 0.3, 0.8); put(sfx, shimmer() * 0.5, a + D * 0.35, 0.6)
        if n == "otra_ciudad": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 250) * 0.25, a, 1.0); put(sfx, heartbeat(4, 70), a + D * 0.4, 0.5)
        if n == "giro" and os.environ.get("EP") == "11":
            put(sfx, heartbeat(5, 110), a, 0.6); put(sfx, riser(D * 0.5), a + D * 0.1, 0.6)
            put(sfx, boom(2.4, 40), a + D * 0.58, 1.2); put(sfx, sting(1.6), a + D * 0.58, 1.0); put(sfx, static(0.7), a + D * 0.75, 0.7)
        # ---- episodio 12 (temporada 2: el Asomado) ----
        def tap_(): return bp(rng.normal(0, 1, int(SR * 0.05)), 1800, 6000) * np.exp(-T(0.05) * 90) * 0.9   # uña contra el cristal
        if n == "asomado": put(sfx, sting(1.2) * 0.8, a, 1.0); put(sfx, heartbeat(3, 90), a + 0.3, 0.6)
        if n == "llegada":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0)   # viento
            for i in range(int(D * 0.85 / 0.4)): put(sfx, step() * 0.6, a + i * 0.4, 0.7)
        if n == "lucia": put(sfx, buzz(D) * 0.2, a, 0.5); put(sfx, heartbeat(3, 70), a + D * 0.3, 0.5)
        if n == "dedos":
            for i in range(9): put(sfx, tap_(), a + D * 0.2 + i * 0.13 + (i % 3) * 0.05, 0.9)
            put(sfx, riser(D * 0.7), a + D * 0.2, 0.5)
        if n == "muecas":
            put(sfx, static(D) * 0.5, a, 0.6); put(sfx, heartbeat(6, 140), a, 0.7); put(sfx, sting(1.2), a + D * 0.45, 1.0)
            put(sfx, impact() * 0.6, a + D * 0.48, 0.9)
        if n == "aguanta": put(sfx, whoosh(D * 0.6, up=False) * 0.5, a + D * 0.2, 0.6); put(sfx, heartbeat(3, 60), a + D * 0.5, 0.4)
        if n == "giro" and os.environ.get("EP") == "12":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 500) * 0.3, a, 1.0)    # viento por la ventana abierta
            put(sfx, riser(D * 0.5), a + D * 0.15, 0.6); put(sfx, boom(2.2, 45), a + D * 0.62, 1.2); put(sfx, sting(1.4), a + D * 0.62, 1.0)
        # ---- episodio 13 (la fábrica de cristal) ----
        if n == "vaho": put(sfx, sting(1.2) * 0.8, a, 1.0); put(sfx, heartbeat(3, 100), a + 0.3, 0.6)
        if n == "rastro":
            for i in range(int(D * 0.9 / 0.17)): put(sfx, step(), a + i * 0.17, 0.8)
            for i in range(5): put(sfx, tap_(), a + D * (0.1 + i * 0.13), 0.7)
        if n == "fabrica": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0); put(sfx, buzz(D * 0.6) * 0.3, a + D * 0.35, 0.5); put(sfx, boom(1.4, 60), a + D * 0.4, 0.8)
        if n == "reflejos":
            for i in range(3): put(sfx, impact() * 0.5, a + i * D / 3.2, 0.9); put(sfx, shimmer() * 0.5, a + i * D / 3.2, 0.7)
            put(sfx, heartbeat(5, 130), a, 0.6)
        if n == "huyen_cristal":
            for i in range(int(D * 0.95 / 0.17)): put(sfx, step(), a + i * 0.17, 0.85)
            put(sfx, riser(D * 0.6), a, 0.5); put(sfx, sting(1.0) * 0.6, a + D * 0.45, 0.8)
        if n == "sala_paneles":
            for i in range(int(D * 0.6 / 0.35)): put(sfx, step() * 0.6, a + i * 0.35, 0.7)
            put(sfx, buzz(D) * 0.25, a, 0.5)
        if n == "giro" and os.environ.get("EP") == "13":
            for i in range(4): put(sfx, beep(0.06, 120) * 2, a + D * (0.1 + 0.05 * i), 0.7)   # fluorescentes
            put(sfx, buzz(D * 0.7) * 0.4, a + D * 0.3, 0.6); put(sfx, riser(D * 0.4), a + D * 0.35, 0.6)
            put(sfx, boom(2.2, 45), a + D * 0.72, 1.2); put(sfx, sting(1.4), a + D * 0.72, 1.0)
        # ---- episodio 14 (sin cristal) ----
        def cristal_(): return hp(rng.normal(0, 1, int(SR * 0.9)), 2500) * np.exp(-T(0.9) * 6) * 0.9  # cristal que estalla
        if n == "rompe":
            put(sfx, heartbeat(3, 120), a, 0.6); put(sfx, whoosh(0.4), a + D * 0.42 - 0.4, 0.7)
            put(sfx, cristal_(), a + D * 0.42, 1.1); put(sfx, shimmer() * 0.4, a + D * 0.42, 1.0); put(sfx, impact(), a + D * 0.42, 1.0)
        if n == "libre": put(sfx, heartbeat(3, 80), a, 0.5); put(sfx, chime() * 0.4, a + D * 0.65, 0.5)
        if n == "sale":
            for i in range(6): put(sfx, tap_() * 0.6, a + D * (0.1 + i * 0.1), 0.7)
            put(sfx, riser(D * 0.7), a, 0.6); put(sfx, sting(1.2), a + D * 0.75, 1.0)
        if n == "ciego": put(sfx, lp(rng.normal(0, 1, int(SR * D)), 400) * 0.3, a, 0.8); put(sfx, heartbeat(4, 70), a + 0.2, 0.5)
        if n == "aliento":
            for i in range(4): put(sfx, lp(rng.normal(0, 1, int(SR * 0.5)), 700) * np.sin(np.pi * T(0.5) / 0.5) * 0.3, a + i * 0.6, 0.6)  # respiraciones
            put(sfx, sting(1.0) * 0.7, a + D * 0.55, 0.9)
        if n == "aguantan": put(sfx, heartbeat(6, 120), a, 0.8); put(sfx, riser(D * 0.8) * 0.6, a + D * 0.1, 0.5)
        if n == "giro" and os.environ.get("EP") == "14":
            put(sfx, buzz(D * 0.5) * 0.3, a, 0.5); put(sfx, riser(D * 0.5), a + D * 0.1, 0.6)
            put(sfx, boom(2.2, 45), a + D * 0.58, 1.2); put(sfx, sting(1.4), a + D * 0.58, 1.0); put(sfx, static(0.6), a + D * 0.62, 0.6)
        # ---- episodio 15 (el cristalero) ----
        if n == "escapan":
            for i in range(int(D * 0.95 / 0.17)): put(sfx, step(), a + i * 0.17, 0.85)
            put(sfx, sting(1.2) * 0.8, a, 1.0); put(sfx, heartbeat(4, 130), a + 0.3, 0.6)
        if n == "portal":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0)
            put(sfx, bp(rng.normal(0, 1, int(SR * 0.6)), 200, 900) * np.exp(-T(0.6) * 5) * 0.5, a + D * 0.12, 0.7)   # puerta que cruje
            put(sfx, chime() * 0.5, a + D * 0.15, 0.6)
        if n == "ventanas":
            for i in range(4): put(sfx, shimmer() * 0.35, a + D * (0.1 + 0.2 * i), 0.5)
        if n == "marcas":
            for i in range(6): put(sfx, tap_(), a + D * (0.12 + 0.13 * i), 0.8)
            put(sfx, riser(D * 0.7) * 0.6, a + D * 0.2, 0.5); put(sfx, sting(1.0) * 0.6, a + D * 0.7, 0.8)
        if n == "pacto": put(sfx, buzz(D) * 0.25, a, 0.5); put(sfx, heartbeat(5, 90), a + 0.2, 0.6); put(sfx, sting(1.2) * 0.7, a + D * 0.5, 0.8)
        if n == "encerrados":
            put(sfx, impact(), a + D * 0.25, 1.1); put(sfx, beep(0.05, 300) * 2, a + D * 0.25 + 0.15, 0.8)   # portazo y llave
            for i in range(5): put(sfx, impact() * 0.4, a + D * 0.3 + i * 0.32, 0.6); put(sfx, shimmer() * 0.4, a + D * (0.35 + 0.08 * i), 0.6)
            put(sfx, riser(D * 0.5), a + D * 0.3, 0.6); put(sfx, sting(1.4), a + D * 0.8, 1.0)
        if n == "giro" and os.environ.get("EP") == "15":
            put(sfx, whoosh(0.5, up=False), a + D * 0.15, 0.7); put(sfx, heartbeat(4, 60), a + D * 0.2, 0.5)
            put(sfx, boom(2.2, 45), a + D * 0.45, 1.2); put(sfx, sting(1.4), a + D * 0.45, 1.0); put(sfx, tap_(), a + D * 0.65, 0.9)
        # ---- episodio 16 (el primer cristal) ----
        if n == "fabricado":
            put(sfx, sting(1.2) * 0.8, a, 1.0); put(sfx, buzz(D) * 0.25, a, 0.5)
            for i in range(4): put(sfx, shimmer() * 0.4, a + D * (0.1 + 0.2 * i), 0.6)
        if n == "confesion":
            put(sfx, bp(rng.normal(0, 1, int(SR * 0.6)), 200, 900) * np.exp(-T(0.6) * 5) * 0.5, a + D * 0.05, 0.7)   # puerta que cruje
            put(sfx, heartbeat(4, 80), a + D * 0.3, 0.5)
        if n == "feria":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 300) * 0.25, a, 1.0)
            for i in range(3): put(sfx, bp(rng.normal(0, 1, int(SR * 0.7)), 120, 500) * np.exp(-T(0.7) * 3) * 0.4, a + D * (0.15 + 0.3 * i), 0.6)   # noria que chirría
            put(sfx, chime() * 0.4, a + D * 0.6, 0.5)
        if n == "casa_risa":
            for i in range(int(D * 0.95 / 0.4)): put(sfx, step(), a + i * 0.4, 0.6)
            for i in range(3): put(sfx, shimmer() * 0.4, a + D * (0.2 + 0.25 * i), 0.5)
        if n == "sonrien":
            put(sfx, sting(1.0) * 0.7, a + D * 0.28, 0.9); put(sfx, riser(D * 0.6) * 0.6, a + D * 0.2, 0.5)
            put(sfx, static(0.4), a + D * 0.72, 0.7); put(sfx, impact() * 0.6, a + D * 0.72, 0.8)
        if n == "primero":
            put(sfx, whoosh(0.5, up=False), a + D * 0.2, 0.7); put(sfx, heartbeat(4, 70), a + D * 0.3, 0.5)
            for i in range(3): put(sfx, tap_(), a + D * (0.6 + 0.1 * i), 0.8)
        if n == "giro" and os.environ.get("EP") == "16":
            for i in range(6): put(sfx, bp(rng.normal(0, 1, int(SR * 0.25)), 2000, 6000) * np.exp(-T(0.25) * 6) * 0.25, a + D * 0.08 * i, 0.5)   # dedo en el cristal
            put(sfx, riser(D * 0.5), a + D * 0.05, 0.6)
            put(sfx, boom(2.2, 45), a + D * 0.55, 1.2); put(sfx, sting(1.4), a + D * 0.55, 1.0); put(sfx, static(0.5), a + D * 0.6, 0.6)
        # ---- episodio 17 (la trampa) ----
        if n == "cebo":
            put(sfx, sting(1.2) * 0.8, a, 1.0); put(sfx, buzz(D) * 0.2, a, 0.5)
            for i in range(3): put(sfx, static(0.2), a + D * (0.35 + 0.2 * i), 0.5)
        if n == "tapan":
            for i in range(6): put(sfx, whoosh(0.4, up=False), a + D * (0.05 + 0.13 * i), 0.5)
            for i in range(int(D * 0.95 / 0.3)): put(sfx, step(), a + i * 0.3, 0.5)
        if n == "espera":
            put(sfx, heartbeat(5, 70), a + 0.2, 0.7); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.2, a, 1.0)
        if n == "llega":
            put(sfx, riser(D * 0.5) * 0.7, a, 0.5); put(sfx, sting(1.2), a + D * 0.5, 1.0); put(sfx, impact() * 0.7, a + D * 0.5, 0.9)
        if n == "aporrea":
            for i in range(int(D / 0.35)): put(sfx, impact() * 0.5, a + i * 0.35, 0.6)            # golpes en el cristal
            put(sfx, heartbeat(6, 140), a, 0.5)
        if n == "feliz":
            put(sfx, chime() * 0.6, a + D * 0.3, 0.7); put(sfx, shimmer() * 0.5, a + D * 0.35, 0.5)
        if n == "giro" and os.environ.get("EP") == "17":
            put(sfx, chime() * 0.4, a, 0.5); put(sfx, whoosh(0.6), a + D * 0.28, 0.8)
            put(sfx, boom(2.2, 45), a + D * 0.3, 1.2); put(sfx, sting(1.4), a + D * 0.3, 1.0); put(sfx, scream(0.8) * 0.5, a + D * 0.7, 0.7)
        # ---- episodio 18 (el último cristal, final de temporada 2) ----
        if n == "agarrada":
            put(sfx, sting(1.2) * 0.8, a, 1.0); put(sfx, heartbeat(6, 130), a, 0.6)
            for i in range(3): put(sfx, static(0.2), a + D * (0.2 + 0.25 * i), 0.5)
        if n == "alba":
            put(sfx, riser(D * 0.6) * 0.7, a, 0.6); put(sfx, shimmer() * 0.6, a + D * 0.2, 0.6)
            put(sfx, whoosh(0.5), a + D * 0.5, 0.8)
        if n == "raja":
            put(sfx, impact(), a, 1.1); put(sfx, hp(rng.normal(0, 1, int(SR * 0.8)), 3000) * np.exp(-T(0.8) * 5) * 0.4, a + 0.05, 0.8)
            put(sfx, scream(0.7) * 0.5, a + D * 0.2, 0.6); put(sfx, whoosh(0.4, up=False), a + D * 0.4, 0.6)
        if n == "estalla":
            put(sfx, whoosh(0.4), a, 0.7); put(sfx, boom(2.2, 45), a + D * 0.2, 1.3); put(sfx, impact(), a + D * 0.2, 1.1)
            for i in range(10): put(sfx, bp(rng.normal(0, 1, int(SR * 0.15)), 3000, 8000) * np.exp(-T(0.15) * 20) * 0.4, a + D * (0.25 + 0.05 * i), 0.6)
        if n == "despiertos":
            put(sfx, impact() * 0.6, a + D * 0.3, 0.8); put(sfx, chime() * 0.6, a + D * 0.45, 0.7); put(sfx, shimmer() * 0.5, a + D * 0.5, 0.5)
        if n == "casa_lucia":
            put(sfx, chime() * 0.5, a + D * 0.2, 0.6)
            for i in range(int(D * 0.6 / 0.17)): put(sfx, step(), a + i * 0.17, 0.6)
        if n == "su_sombra":
            put(sfx, beep(0.05, 600), a + D * 0.24, 0.6); put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.2, a + D * 0.25, 1.0)
            put(sfx, sting(1.4), a + D * 0.55, 1.0); put(sfx, boom(2.0, 45), a + D * 0.55, 1.1); put(sfx, static(0.5), a + D * 0.6, 0.6)
        # ---- episodio 19 (Lucía no tiene sombra, inicio de la temporada 3) ----
        if n == "sombra_viva":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 200) * 0.25, a, 1.0); put(sfx, whoosh(0.6, up=False), a + D * 0.15, 0.6)
            put(sfx, sting(1.2), a + D * 0.55, 1.0); put(sfx, static(0.4), a + D * 0.6, 0.5)
        if n == "llamada":
            for i in range(3): put(sfx, beep(0.4, 440), a + 0.1 + i * 0.7, 0.5)
            put(sfx, heartbeat(5, 120), a, 0.5)
        if n == "viaje":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 140) * 0.5, a, 0.8)
            for i in range(4): put(sfx, buzz(0.25) * 0.6, a + D * (0.2 + 0.2 * i), 0.5); put(sfx, beep(0.04, 300), a + D * (0.22 + 0.2 * i), 0.5)
        if n == "sombras_calle":
            put(sfx, lp(rng.normal(0, 1, int(SR * D)), 180) * 0.3, a, 0.9)
            for i in range(int(D / 0.5)): put(sfx, step() * 0.7, a + i * 0.5, 0.5)
            for i in range(3): put(sfx, whoosh(0.3, up=False) * 0.6, a + D * (0.25 + 0.15 * i), 0.5)
        if n == "cuarto19":
            put(sfx, chime() * 0.4, a + D * 0.2, 0.5)
        if n == "sin_sombra":
            put(sfx, riser(D * 0.55) * 0.6, a, 0.6); put(sfx, impact() * 0.7, a + D * 0.58, 0.9); put(sfx, heartbeat(4, 110), a + D * 0.6, 0.6)
        if n == "nora_sombra":
            put(sfx, sting(1.4), a + D * 0.28, 1.0); put(sfx, boom(2.2, 45), a + D * 0.3, 1.2)
            put(sfx, whoosh(0.6), a + D * 0.55, 0.8); put(sfx, static(0.5), a + D * 0.6, 0.6)
    # voz con más pegada: compresión, presencia y algo de cuerpo (ffmpeg)
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as td:
        wavfile.write(os.path.join(td, "v.wav"), SR, (mixv / (np.abs(mixv).max() + 1e-9) * 0.9 * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(td, "v.wav"), "-af",
                        "highpass=f=75,acompressor=threshold=-24dB:ratio=4:attack=3:release=80:makeup=4,"
                        "equalizer=f=170:t=q:w=1:g=2,equalizer=f=3000:t=q:w=1.2:g=4,deesser=i=0.35,"
                        "aecho=0.9:0.4:28:0.12,alimiter=limit=0.95", os.path.join(td, "v2.wav")], check=True)
        _, v2 = wavfile.read(os.path.join(td, "v2.wav"))
        v2 = v2.astype(np.float64) / 32767
        mixv = np.zeros(N); mixv[:min(N, len(v2))] = v2[:N]
    estilo = elegir_estilo(); import zlib
    mus = musica_estilo(total, cuts, estilo, seed=zlib.crc32(os.environ.get('EP', '').encode()) % 1000)
    print('música:', estilo)
    if os.environ.get("EP") == "3am25" and "reloj" in cuts and "vibra" in cuts:   # el silencio: la música se corta con la casa
        a0, a1 = cuts["reloj"][0] + 0.45, cuts["vibra"][0] + (cuts["vibra"][1] - cuts["vibra"][0]) * 0.12
        tt = np.arange(len(mus)) / SR
        m = np.clip(np.maximum((a0 - tt) / 0.08, (tt - a1) / 0.05), 0, 1)
        mus = mus * (0.12 + 0.88 * m)
    # ducking de música y efectos bajo la voz
    vol = np.convolve(np.abs(mixv), np.ones(2400) / 2400, mode="same")
    duck = 1 - 0.7 * np.clip(vol / 0.04, 0, 1)
    duck = np.convolve(duck, np.ones(4800) / 4800, mode="same")   # sin cortes bruscos
    if os.environ.get("EP", "").startswith("pueblo"): sfx = sfx * 0.85     # sin música: Javi añade un sonido de Shorts; la voz manda
    mix = mixv * 1.25 + sfx * 0.45 * (0.45 + 0.55 * duck) + mus * duck * 0.45
    mix = np.tanh(mix * 0.8) / np.tanh(0.8)
    st = np.stack([mix, mix], 1)
    wavfile.write(os.path.join(out, "audio.wav"), SR, (st / max(1e-9, np.abs(st).max()) * 0.95 * 32767).astype(np.int16))
    print("audio", round(total, 2))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
