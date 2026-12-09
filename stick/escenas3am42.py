"""Si oyes esto a las 3AM — 42: "El nacimiento". Tu mamá puso doce figuritas en el nacimiento; hoy hay trece: una figurita
pálida, de porcelana, de espaldas al niño Dios y mirando hacia tu cuarto. Cada mañana hay una más. Mamá solo compró doce.
A las tres oyes porcelana arrastrándose hacia tu cama; las cuentas a oscuras: trece, catorce, quince… y tú (16): te vuelves
porcelana. Por la mañana tu cama está vacía y en el nacimiento hay una figurita nueva con tu pijama (verde con estrellas).
Piezas nuevas reutilizables: figurita (figurita de porcelana: 'persona' que mira al pesebre, 'palida' con ojos pintados que
miran a cámara, 'tu' con tu pijama y ojos vivos), animal (buey, mula, oveja), pesebre, belen (el nacimiento completo con
portal, estrella, ángel, luces y mesa; escalable con s y con figuritas de más), salon (pared, guirnalda, reloj y suelo),
pijama (estrellas amarillas sobre el cuerpo de una figura)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, MAMA, pelo_mama, reloj_3am, CASA_A, CASA_B
from escenas3am3 import paredes, PISO
from escenas3am5 import _osc, cama_alta, manta, CAMA_X0, CAMA_X1, COLCHON, HUECO
from escenas3am40 import _pop, _mix
from escenas3am41 import luces

ROJO = (255, 40, 40)
VELA = (255, 196, 120)                    # luz cálida del nacimiento
LUNA = (170, 190, 255)
PIEL_P = (240, 214, 194)                  # piel de porcelana pintada
PORC = (232, 230, 224)                    # porcelana blanca (las de más)
ESTRELLA = (255, 214, 70)
CX, BY = 540, 1080                        # centro del nacimiento y altura de la mesa (donde pisan las figuritas)
FLOOR = 1560
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "s": gradient((34, 26, 30), (12, 9, 12)),
                  "d": gradient((96, 100, 118), (54, 56, 70))}[k]
    return _BG[k]

# ---------- figuritas ----------
def _estrella(F, c, r, col=ESTRELLA, rot=-90.0):
    pts = []
    for i in range(10):
        a = math.radians(rot + i * 36); rr = r if i % 2 == 0 else r * 0.45
        pts.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr))
    F.poly(pts, fill=col)

def figurita(F, x, y, h, manto, velo=None, tipo="persona", dirr=0, mira=(0.0, 0.0), corona=False, cayado=False,
             alas=False, lagrima=0.0, grieta=True, piel=None):
    """figurita de porcelana de pie en (x, y) con altura h. tipo 'persona' (ojos pintados mirando hacia dirr), 'palida'
    (porcelana blanca, ojos pintados abiertos de más que miran a 'mira' y sonrisa fina) o 'tu' (tu pijama, ojos vivos)"""
    piel = piel or (PORC if tipo == "palida" else PIEL_P)
    if alas:
        for s_ in (-1, 1): F.ellipse((x + s_ * h * 0.2, y - h * 0.62), h * 0.16, h * 0.28, fill=(236, 236, 240))
    base = (150, 148, 142) if tipo == "palida" else (70, 96, 60)
    F.ellipse((x, y), h * 0.3, h * 0.075, fill=base)
    w0, w1 = h * 0.28, h * 0.12
    F.poly([(x - w0, y), (x + w0, y), (x + w1, y - h * 0.64), (x - w1, y - h * 0.64)], fill=manto)
    F.poly([(x + w0 * 0.25, y), (x + w0, y), (x + w1, y - h * 0.64), (x + w1 * 0.25, y - h * 0.64)], fill=_osc(manto, 0.82))
    F.ellipse((x, y - h * 0.64), h * 0.17, h * 0.07, fill=manto)
    if tipo == "tu":                                                                            # tu pijama: estrellas
        for k, (dx, dy) in enumerate(((-0.12, 0.12), (0.1, 0.22), (-0.05, 0.36), (0.13, 0.46), (-0.17, 0.5), (0.02, 0.56))):
            _estrella(F, (x + dx * h, y - dy * h), h * 0.045)
    if cayado:
        cxx = x + (dirr or 1) * h * 0.24
        F.line([(cxx, y), (cxx, y - h * 0.95)], (110, 80, 50), h * 0.03)
        F.arc((cxx - (dirr or 1) * h * 0.06, y - h * 0.95), h * 0.06, 180, 360, (110, 80, 50), h * 0.03)
    F.circle((x, y - h * 0.45), h * 0.055, fill=piel)                                           # manos juntas
    r = h * 0.13; hx, hy = x, y - h * 0.8
    if velo:
        F.ellipse((hx, hy + r * 0.25), r * 1.3, r * 1.4, fill=velo)
    F.circle((hx, hy), r, fill=piel)
    if velo:
        F.d.chord([*F.P(hx - r * 1.12, hy - r * 1.25), *F.P(hx + r * 1.12, hy + r * 0.5)], 180, 360, fill=velo)
    if corona:
        F.poly([(hx - r * 0.8, hy - r * 0.7), (hx - r * 0.85, hy - r * 1.4), (hx - r * 0.4, hy - r * 1.05), (hx, hy - r * 1.55),
                (hx + r * 0.4, hy - r * 1.05), (hx + r * 0.85, hy - r * 1.4), (hx + r * 0.8, hy - r * 0.7)], fill=(236, 190, 60))
    if alas:
        F.arc((hx, hy - r * 1.3), r * 0.7, 180, 360, (255, 220, 90), r * 0.18)
    if tipo == "persona":                                                                        # ojitos bajos, hacia el pesebre
        for s_ in (-1, 1):
            F.line([(hx + s_ * r * 0.36 + dirr * r * 0.3 - r * 0.12, hy + r * 0.02), (hx + s_ * r * 0.36 + dirr * r * 0.3 + r * 0.12, hy + r * 0.06)],
                   (60, 40, 34), r * 0.1)
        F.circle((hx + dirr * r * 0.3, hy + r * 0.45), r * 0.08, fill=(200, 90, 90))
    elif tipo == "palida":                                                                       # ojos pintados, fijos
        for s_ in (-1, 1):
            ex, ey = hx + s_ * r * 0.38, hy - r * 0.02
            F.ellipse((ex, ey), r * 0.25, r * 0.3, fill=(250, 250, 246))
            F.circle((ex + mira[0] * r * 0.12, ey + mira[1] * r * 0.12), r * 0.13, fill=(8, 8, 10))
            F.line([(ex - r * 0.26, ey - r * 0.4), (ex + r * 0.22, ey - r * 0.36)], (70, 66, 66), r * 0.05)
        F.line([(hx - r * 0.42, hy + r * 0.42), (hx, hy + r * 0.56), (hx + r * 0.42, hy + r * 0.42)], (130, 30, 34), r * 0.07)
        for s_ in (-1, 1): F.circle((hx + s_ * r * 0.62, hy + r * 0.3), r * 0.13, fill=(236, 196, 196))
        if grieta:
            F.line([(hx + r * 0.2, hy - r * 0.98), (hx + r * 0.32, hy - r * 0.6), (hx + r * 0.2, hy - r * 0.42), (hx + r * 0.3, hy - r * 0.3)],
                   (90, 86, 84), r * 0.04)
    else:                                                                                        # tú: ojos vivos, aterrados
        F.d.chord([*F.P(hx - r * 1.02, hy - r * 1.06), *F.P(hx + r * 1.02, hy + r * 0.3)], 180, 360, fill=(70, 48, 34))   # pelo
        for s_ in (-1, 1):
            ex, ey = hx + s_ * r * 0.36, hy + r * 0.05
            F.ellipse((ex, ey), r * 0.24, r * 0.27, fill=(255, 255, 255))
            F.circle((ex + mira[0] * r * 0.11, ey + mira[1] * r * 0.11), r * 0.1, fill=(40, 26, 20))
            F.line([(ex - r * 0.2, ey - r * 0.42), (ex + r * 0.2, ey - r * 0.52 * (1 if s_ > 0 else 0.8))], (70, 48, 34), r * 0.06)
        F.ellipse((hx, hy + r * 0.55), r * 0.12, r * 0.17, fill=(40, 10, 14))
        if lagrima > 0:
            ly = hy + r * (0.25 + 0.7 * lagrima)
            F.ellipse((hx - r * 0.42, ly), r * 0.07, r * 0.11, fill=(170, 220, 255))
    F.ellipse((hx - r * 0.42, hy - r * 0.5), r * 0.24, r * 0.12, fill=(255, 255, 255))         # brillo de porcelana
    F.line([(x - w0 * 0.55, y - h * 0.05), (x - w1 * 0.6, y - h * 0.58)], _mix(manto, (255, 255, 255), 0.35), h * 0.02)
    return (hx, hy, r)

def animal(F, x, y, h, tipo="buey", dirr=1):
    if tipo == "oveja":
        F.ellipse((x, y), h * 0.45, h * 0.1, fill=(70, 96, 60))
        for dx in (-0.25, 0.25):
            F.line([(x + dx * h, y - h * 0.25), (x + dx * h, y)], (40, 36, 36), h * 0.06)
        for dx, dy, rr in ((-0.18, 0.45, 0.22), (0.05, 0.5, 0.24), (0.22, 0.42, 0.2), (-0.02, 0.35, 0.22)):
            F.circle((x + dx * h, y - dy * h), rr * h, fill=(240, 238, 230))
        F.ellipse((x + dirr * h * 0.4, y - h * 0.55), h * 0.13, h * 0.16, fill=(40, 36, 36))
        return
    col = (120, 80, 50) if tipo == "buey" else (130, 128, 132)
    F.ellipse((x, y), h * 0.55, h * 0.09, fill=(70, 96, 60))
    for dx in (-0.35, -0.2, 0.2, 0.35):
        F.line([(x + dx * h, y - h * 0.4), (x + dx * h, y - h * 0.03)], _osc(col, 0.7), h * 0.07)
    F.ellipse((x, y - h * 0.48), h * 0.48, h * 0.25, fill=col)
    hx, hy = x + dirr * h * 0.5, y - h * 0.62
    if tipo == "buey":
        for s_ in (-1, 1): F.line([(hx + s_ * h * 0.1, hy - h * 0.1), (hx + s_ * h * 0.22, hy - h * 0.26)], (236, 226, 200), h * 0.05)
    else:
        for s_ in (-1, 1): F.ellipse((hx + s_ * h * 0.07, hy - h * 0.24), h * 0.04, h * 0.14, fill=col)
    F.ellipse((hx, hy), h * 0.16, h * 0.14, fill=col)
    F.ellipse((hx + dirr * h * 0.1, hy + h * 0.06), h * 0.1, h * 0.08, fill=_mix(col, (230, 200, 190), 0.4))
    F.circle((hx - dirr * h * 0.02, hy - h * 0.04), h * 0.025, fill=(10, 10, 10))

def pesebre(F, x, y, h):
    F.poly([(x - h * 0.4, y - h * 0.42), (x + h * 0.4, y - h * 0.42), (x + h * 0.26, y - h * 0.12), (x - h * 0.26, y - h * 0.12)], fill=(130, 90, 54))
    for s_ in (-1, 1): F.line([(x - s_ * h * 0.3, y), (x + s_ * h * 0.2, y - h * 0.2)], (100, 68, 40), h * 0.05)
    for k in range(7): F.line([(x - h * 0.36 + k * h * 0.12, y - h * 0.44), (x - h * 0.3 + k * h * 0.1, y - h * 0.52)], (230, 196, 90), h * 0.025)
    F.ellipse((x + h * 0.04, y - h * 0.52), h * 0.24, h * 0.1, fill=(244, 242, 236))
    F.circle((x - h * 0.2, y - h * 0.56), h * 0.1, fill=PIEL_P)

# ---------- el nacimiento ----------
ORIG = [  # (dx, dy, h, qué, color, velo, extra)   dy: profundidad (más grande = más delante)
    (-200, -30, 150, "buey", None, None, dict(dirr=1)),
    (200, -30, 150, "mula", None, None, dict(dirr=-1)),
    (-450, 20, 175, "p", (170, 40, 40), None, dict(corona=True, dirr=1)),
    (450, 20, 160, "p", (90, 110, 80), (160, 170, 130), dict(dirr=-1)),
    (-105, 10, 170, "p", (60, 90, 170), (100, 140, 215), dict(dirr=1)),
    (0, 20, 110, "nino", None, None, {}),
    (110, 10, 185, "p", (120, 80, 50), (150, 110, 70), dict(dirr=-1, cayado=True)),
    (-350, 40, 180, "p", (120, 40, 120), None, dict(corona=True, dirr=1)),
    (350, 40, 165, "p", (140, 110, 70), (186, 174, 140), dict(dirr=-1, cayado=True)),
    (-400, 90, 170, "p", (200, 160, 60), None, dict(corona=True, dirr=1)),
    (400, 95, 80, "oveja", None, None, dict(dirr=-1)),
]

def belen(F, t, cx=CX, by=BY, s=1.0, extras=(), numeros=False, piso=None, estrella_k=1.0):
    """el nacimiento: mesa con musgo, portal de madera, estrella, ángel, luces y 12 figuritas. extras: figuritas de más
    (dict(dx, dy, h, tipo, mira, lagrima, num)). numeros: etiqueta numerada sobre cada una. Devuelve {num: cabeza}"""
    X = lambda d: cx + d * s
    Y = lambda d: by + d * s
    heads = {}
    F.rect(X(-560), Y(180), X(560), max(Y(480), piso or 0), fill=(66, 44, 32))                     # mueble
    F.rect(X(-560), Y(180), X(560), Y(200), fill=(90, 62, 44))
    F.poly([(X(-560), Y(180)), (X(560), Y(180)), (X(520), Y(-80)), (X(-520), Y(-80))], fill=(44, 72, 42))   # musgo
    for k in range(-9, 10):
        F.circle((X(k * 58), Y(176 - (k % 3) * 6)), 22 * s, fill=(52, 84, 48))
    for dx, dy in ((-250, 130), (240, 150), (-60, 160), (500, 120)):
        F.ellipse((X(dx), Y(dy)), 22 * s, 12 * s, fill=(128, 124, 116))                              # piedritas
    # portal
    F.rect(X(-300), Y(-440), X(300), Y(-20), fill=(46, 32, 24))
    for k in range(-5, 6): F.line([(X(k * 55), Y(-440)), (X(k * 55), Y(-20))], (36, 24, 18), 4 * s)
    for xx in (-300, 300): F.rect(X(xx - 18), Y(-460), X(xx + 18), Y(-10), fill=(98, 68, 44))
    F.poly([(X(-390), Y(-430)), (X(0), Y(-570)), (X(390), Y(-430)), (X(390), Y(-395)), (X(0), Y(-530)), (X(-390), Y(-395))], fill=(110, 76, 46))
    for k in range(9):
        q = k / 8; F.line([(X(lerp(-380, 380, q)), Y(-410 - 130 * (1 - abs(q - 0.5) * 2))),
                           (X(lerp(-380, 380, q)), Y(-380 - 130 * (1 - abs(q - 0.5) * 2)))], (210, 180, 90), 4 * s)
    luces(F, [(X(-390), Y(-405)), (X(0), Y(-540)), (X(390), Y(-405))], t, r=9 * s)
    if estrella_k > 0:
        _estrella(F, (X(0), Y(-650)), 46 * s, col=_mix((90, 80, 40), ESTRELLA, estrella_k), rot=-90 + 4 * math.sin(t))
        F.line([(X(0), Y(-610)), (X(0), Y(-570))], (180, 160, 100), 4 * s)
    figurita(F, X(0), Y(-560), 100 * s, (236, 236, 240), tipo="persona", alas=True)                 # ángel en el tejado
    heads[0] = (X(0), Y(-640))
    figs = []
    for i, (dx, dy, h, que, col, velo, ex) in enumerate(ORIG):
        figs.append((dy, "o", i, dx, h, que, col, velo, ex))
    for j, e in enumerate(extras):
        figs.append((e["dy"], "e", j, e["dx"], e["h"], e.get("tipo", "palida"), None, None, e))
    for dy, kind, i, dx, h, que, col, velo, ex in sorted(figs, key=lambda q: q[0]):
        x, y, hh = X(dx), Y(dy), h * s
        if kind == "e":
            sc = ex.get("pop", 1.0)
            if sc <= 0.01: continue
            hh *= sc
            manto = (78, 156, 124) if que == "tu" else PORC
            hx, hy, r = figurita(F, x, y, hh, manto, tipo=que, mira=ex.get("mira", (0, 0)), lagrima=ex.get("lagrima", 0.0),
                                 piel=ex.get("piel"))
            heads[ex.get("num", 13 + i)] = (hx, hy - r)
        elif que in ("buey", "mula", "oveja"):
            animal(F, x, y, hh, que, ex.get("dirr", 1)); heads[i + 1] = (x + ex.get("dirr", 1) * hh * 0.5, y - hh * 0.95)
        elif que == "nino":
            pesebre(F, x, y, hh); heads[i + 1] = (x, y - hh * 0.8)
        else:
            hx, hy, r = figurita(F, x, y, hh, col, velo=velo, tipo="persona", **ex); heads[i + 1] = (hx, hy - r)
    if numeros:
        orden = sorted([k for k in heads if k <= 12], key=lambda k: heads[k][0])
        for n, k in enumerate(orden):
            hx, hy = heads[k]
            F.text((hx, hy - (40 + 34 * (n % 2)) * s), str(n + 1), 36 * s, (255, 255, 255), stroke=6 * s)
    return heads

def salon(F, t, reloj=True):
    F.rect(-900, -200, 2600, FLOOR, fill=(34, 30, 42))
    F.rect(-900, FLOOR, 2600, 3200, fill=(22, 16, 14)); F.line([(-900, FLOOR), (2600, FLOOR)], (60, 46, 40), 6)
    out = luces(F, [(-200, 300), (200, 360), (540, 380), (880, 360), (1280, 300), (1700, 340)], t, r=12)
    if reloj: reloj_3am(F, 990, 650, 0.42)
    return out

def pijama(F, J, sc=1.0, k=1.0):
    """estrellas amarillas sobre el cuerpo de una figura (tu pijama verde)"""
    if k <= 0: return
    col = _mix((60, 50, 20), ESTRELLA, k)
    for a, b, qs in (("hip", "neck", (0.2, 0.5, 0.8)), ("sh", "a1e", (0.5,)), ("hip", "l1k", (0.5,)), ("hip", "l2k", (0.6,))):
        for q in qs:
            x = lerp(J[a][0], J[b][0], q); y = lerp(J[a][1], J[b][1], q)
            _estrella(F, (x, y), 13 * sc, col=col)

# ---------- escenas ----------
def _num_rojo(d, xy, n, p, fs=110, col=ROJO):
    if p <= 0: return
    d.text(xy, str(n), font=font(int(fs * p) + 1), fill=col, anchor="mm", stroke_width=max(1, int(9 * p)), stroke_fill=(0, 0, 0))

def nacimiento(t, D, fi):
    """primer fotograma: el nacimiento entero, cada figurita numerada del 1 al 12 y, delante, la 13: pálida, de espaldas
    al portal, con los ojos pintados mirando a cámara. Zoom lento hacia ella"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("s"), dict(x=540, y=lerp(930, 1000, k), z=lerp(1.3, 1.55, k)))
    salon(F, t)
    heads = belen(F, t, extras=[dict(dx=0, dy=150, h=290, mira=(0, 0.1), num=13)], numeros=t < D * 0.75)
    img = iluminar(F.finish(), F, [], glows=[((CX, BY - 650), 220, 0.7), ((CX, BY - 60), 520, 0.6), (heads[13], 260, 0.9),
                                             ((990, 650), 120, 0.5)], amb=0.34, warm=VELA)
    hx, hy = F.P(*heads[13]); hx, hy = hx / S, hy / S
    p = 1.0 + 0.05 * math.sin(t * 9)
    def ov(im):
        _num_rojo(ImageDraw.Draw(im), (hx, hy - 60), 13, p, fs=120)
        return im
    return img, dict(grain=7, overlay=ov, flash=(ROJO, 0.2 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.03))

DOOR = (1300, 1500)
def mira(t, D, fi):
    """sus ojos pintados se giran hacia la derecha; la cámara se abre: al fondo del pasillo, la puerta de tu cuarto"""
    mx = ease(seg(t, 0.3, 1.1))
    k = ease(seg(t, 1.0, D * 0.75))
    F = Frame(fondo("s"), dict(x=lerp(540, 960, k), y=lerp(1050, 1130, k), z=lerp(1.8, 0.85, k)))
    salon(F, t, reloj=False)
    F.rect(DOOR[0] - 40, FLOOR - 700, DOOR[1] + 40, FLOOR, fill=(50, 40, 34))                       # tu puerta
    F.rect(DOOR[0], FLOOR - 660, DOOR[1], FLOOR, fill=(8, 8, 14))
    F.poly([(DOOR[0] + 60, FLOOR - 660), (DOOR[1], FLOOR - 690), (DOOR[1], FLOOR + 20), (DOOR[0] + 60, FLOOR)], fill=(78, 62, 50))
    F.circle((DOOR[0] + 90, FLOOR - 320), 10, fill=(200, 180, 120))
    heads = belen(F, t, extras=[dict(dx=0, dy=150, h=250, mira=(lerp(0, 1.0, mx), lerp(0.1, -0.2, mx)), num=13)])
    img = iluminar(F.finish(), F, [], glows=[((CX, BY - 650), 220, 0.6), ((CX, BY - 60), 520, 0.5), (heads[13], 240, 0.8),
                                             ((DOOR[0] + 30, FLOOR - 330), 200, 0.25)], amb=0.3, warm=VELA)
    q = seg(t, D * 0.55, D * 0.8)
    a = F.P(heads[13][0] + 30, heads[13][1] + 30); b = F.P(DOOR[0] + 30, FLOOR - 420)
    a = (a[0] / S, a[1] / S); b = (b[0] / S, b[1] / S)
    pp = ease_back(seg(t, D * 0.75, D * 0.85))
    def ov(im):
        d = ImageDraw.Draw(im)
        if q > 0:
            n = 18
            for i in range(int(n * q)):
                u0, u1 = i / n, (i + 0.5) / n
                d.line([(lerp(a[0], b[0], u0), lerp(a[1], b[1], u0)), (lerp(a[0], b[0], u1), lerp(a[1], b[1], u1))], fill=(255, 214, 0), width=7)
        if pp > 0:
            _pop(d, (min(b[0], 820), b[1] - 150), tr("TU CUARTO"), pp, col=(255, 214, 0), fs=78)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.03 + 0.06 * seg(t, D * 0.6, D)))

def cuentas(t, D, fi):
    """cada mañana, una más: aparecen la 14 y la 15 (también pálidas, mirando a cámara); arriba, el contador"""
    t14, t15 = D * 0.4, D * 0.76
    p14 = ease_back(seg(t, t14, t14 + 0.25)); p15 = ease_back(seg(t, t15, t15 + 0.25))
    k = ease(seg(t, 0, D))
    F = Frame(fondo("s"), dict(x=540, y=lerp(1020, 1040, k), z=lerp(1.12, 1.22, k)))
    salon(F, t)
    ex = [dict(dx=0, dy=150, h=250, mira=(0, 0.1), num=13), dict(dx=-235, dy=170, h=240, mira=(0.3, 0.1), num=14, pop=p14),
          dict(dx=235, dy=170, h=240, mira=(-0.3, 0.1), num=15, pop=p15)]
    heads = belen(F, t, extras=ex)
    gl = [((CX, BY - 650), 220, 0.6), ((CX, BY - 60), 520, 0.5), (heads[13], 240, 0.8)]
    for n in (14, 15):
        if n in heads: gl.append((heads[n], 220, 0.7))
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.32, warm=VELA)
    n = 15 if t >= t15 else 14 if t >= t14 else 13
    hit = max(0, 1 - abs(t - t14) / 0.15) + max(0, 1 - abs(t - t15) / 0.15)
    def ov(im):
        d = ImageDraw.Draw(im)
        d.text((540, 250), tr("FIGURITAS"), font=font(54), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        _num_rojo(d, (540, 380), n, 1.0 + 0.25 * min(1, hit), fs=170, col=(255, 214, 0) if n == 13 else ROJO)
        return im
    return img, dict(grain=7, overlay=ov, flash=((255, 255, 255), 0.35 * min(1, hit)), tint=((255, 0, 30), 0.03 + 0.03 * (n - 13)))

def mama(t, D, fi):
    """mamá, en bata, junto al nacimiento: lo cuenta con el dedo y se pone pálida"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("s"), dict(x=lerp(560, 600, k), y=lerp(1290, 1250, k), z=lerp(1.45, 1.6, k)))
    salon(F, t, reloj=False)
    s = 0.32; by = 1300
    ex = [dict(dx=0, dy=150, h=250, mira=(0.9, -0.1), num=13), dict(dx=-235, dy=170, h=240, mira=(0.9, -0.1), num=14),
          dict(dx=235, dy=170, h=240, mira=(0.9, -0.1), num=15)]
    heads = belen(F, t, cx=420, by=by, s=s, extras=ex, piso=FLOOR)
    sc = 0.95
    old = MAMA.scale; MAMA.scale = sc
    ap = ease(seg(t, 0.3, 1.0))
    p = add(pose(body=-4, head=-10, a1u=lerp(30, 120, ap), a1l=lerp(20, 50, ap), a2u=lerp(-20, -150, ease(seg(t, 1.6, 2.2))),
                 a2l=lerp(20, -60, ease(seg(t, 1.6, 2.2))), l1u=7, l1l=-3, l2u=-7, l2l=-3), jitter(t, 0.8 * seg(t, 1.6, 2.2), 7))
    J = MAMA.draw(F, p, 720, FLOOR, f=-1, face="scared", t=t)
    pelo_mama(F, J, sc)
    MAMA.scale = old
    img = iluminar(F.finish(), F, [], glows=[((420, by - 200), 260, 0.6), (J["head"], 200, 0.5)] + [(heads[n], 70, 0.6) for n in (13, 14, 15)],
                   amb=0.3, warm=VELA)
    return img, dict(grain=7, tint=((255, 0, 30), 0.03 + 0.05 * seg(t, 1.6, D)))

def _tu_cama(F, t, fig, sienta=0.0, face="scared", jit=0.3, estrellas=1.0):
    p = mix(pose(a1u=30, a1l=80, a2u=10, a2l=20), pose(l1u=90, l1l=0, l2u=86, l2l=0, a1u=40, a1l=30, a2u=-20), sienta)
    p = add(p, jitter(t, jit, 5))
    J = fig.draw(F, p, lerp(330, 380, sienta), lerp(COLCHON - 12, COLCHON - 6, sienta), f=1, rot=lerp(-90, 0, sienta), snap=False, face=face, t=t)
    pijama(F, J, fig.scale, estrellas)
    return J

def cuarto(F, t, puerta=0.3, dia=False, marcas=0.0):
    paredes(F, col=(70, 72, 92) if dia else (26, 28, 44))
    F.rect(380, 520, 620, 800, fill=(150, 170, 210) if dia else (10, 14, 30), outline=(70, 66, 80), w=12)          # ventana
    F.line([(500, 520), (500, 800)], (70, 66, 80), 8)
    F.rect(940, PISO - 560, 1180, PISO, fill=(30, 28, 30) if dia else (6, 6, 10))                                   # puerta
    if puerta > 0: F.rect(940, PISO - 560, 985, PISO, fill=_osc(VELA, 0.5 * puerta))
    if marcas > 0:                                                                                               # arañazos del arrastre
        for i in range(3):
            F.line([(1000 + i * 30, PISO + 20 + i * 14), (lerp(1000, 640, marcas) + i * 30, PISO + 20 + i * 14)], (60, 58, 66), 4)
    cama_alta(F, t=t)

def _palidas_suelo(F, t, xs, y=PISO + 30, h=95, mira=(0, 0)):
    hs = []
    for i, x in enumerate(xs):
        hx, hy, r = figurita(F, x, y + i * 10, h, PORC, tipo="palida", mira=mira)
        hs.append((hx, hy - r))
    return hs

def arrastre(t, D, fi):
    """a oscuras, desde la puerta entreabierta: tres figuritas pálidas avanzan por el suelo a tirones hacia tu cama.
    La cámara sube hasta ti: despierto, con tu pijama de estrellas"""
    k = ease(seg(t, D * 0.45, D))
    F = Frame(fondo(), dict(x=lerp(900, 400, k), y=lerp(1230, 1080, k), z=lerp(2.2, 1.55, k)))
    cuarto(F, t, puerta=0.5)
    J = _tu_cama(F, t, TU, face="scared", jit=0.4)
    manta(F)
    pasos = math.floor(t * 2.2) + ease(clamp((t * 2.2) % 1 * 2.5))                  # avanzan a tirones
    u = clamp(pasos / (D * 2.2))
    xs = [lerp(1060 + i * 60, 800 + i * 70, u) for i in range(3)]
    hs = _palidas_suelo(F, t, xs, mira=(-0.6, -0.5))
    img = iluminar(F.finish(), F, [], glows=[((960, PISO - 280), 260, 0.45), (J["head"], 160, 0.35)] + [(h_, 90, 0.5) for h_ in hs],
                   amb=0.34, warm=LUNA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.04))

def cuenta(t, D, fi):
    """te sientas en la cama y las cuentas: 13 en el suelo, 14 a los pies de la cama, 15 en la almohada, a tu lado…
    y el 16 sale sobre ti: te vuelves porcelana"""
    ts = [D * 0.32, D * 0.46, D * 0.6, D * 0.85]
    z = lerp(1.3, 1.55, ease(seg(t, ts[3], D)))
    F = Frame(fondo(), dict(x=lerp(390, 380, ease(seg(t, ts[3], D))), y=lerp(1060, 1020, ease(seg(t, ts[3], D))), z=z + 0.3,
                            sx=noise(t * 40) * 10 * max(0, 1 - abs(t - ts[3]) / 0.3)))
    cuarto(F, t, puerta=0.5)
    g = ease(seg(t, ts[3], ts[3] + 0.5))
    fig = Fig(shirt=_mix(TU.shirt, PORC, g), limb=_mix(TU.limb, PORC, g), scale=TU.scale)
    J = _tu_cama(F, t, fig, sienta=1.0, face="scared", jit=0.6 * (1 - g), estrellas=1.0)
    manta(F)
    pos = [(650, PISO + 30, 95), (570, COLCHON + 4, 95), (170, COLCHON + 4, 95)]
    hs = []
    for i, (x, y, h) in enumerate(pos):
        hx, hy, r = figurita(F, x, y, h, PORC, tipo="palida", mira=(-0.8 if x > 400 else 0.9, -0.6))
        hs.append((hx, hy - r))
    img = iluminar(F.finish(), F, [], glows=[(J["head"], 200, 0.5)] + [(h_, 100, 0.55) for h_ in hs], amb=0.34, warm=LUNA)
    scr = [tuple(v / S for v in F.P(*h_)) for h_ in hs] + [tuple(v / S for v in F.P(J["head"][0], J["head"][1] - 40))]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, n in enumerate((13, 14, 15)):
            p = ease_back(seg(t, ts[i], ts[i] + 0.2))
            _num_rojo(d, (scr[i][0], scr[i][1] - 50), n, p, fs=96, col=(255, 255, 255))
        p = ease_back(seg(t, ts[3], ts[3] + 0.25)) * (1 + 0.05 * math.sin(t * 20))
        _num_rojo(d, (scr[3][0], scr[3][1] - 70), 16, p, fs=150)
        return im
    hit = max(0, 1 - abs(t - ts[3]) / 0.2)
    return img, dict(grain=9, overlay=ov, flash=((255, 255, 255), 0.6 * hit), glitch=0.3 if ts[3] < t < ts[3] + 0.25 and fi % 2 else 0.0,
                     tint=((255, 0, 30), 0.04 + 0.1 * g))

def vacia(t, D, fi):
    """de día: tu cama vacía, la manta en el suelo y arañazos desde la cama hasta la puerta; mamá en la puerta"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("d"), dict(x=lerp(620, 640, k), y=lerp(1080, 1060, k), z=lerp(1.2, 1.35, k)))
    cuarto(F, t, puerta=0.0, dia=True, marcas=1.0)
    F.poly([(540, PISO + 10), (760, PISO - 10), (800, PISO + 40), (520, PISO + 50)], fill=(60, 72, 120))        # manta en el suelo
    sc = 0.95
    old = MAMA.scale; MAMA.scale = sc
    p = add(pose(body=-6, head=-6, a1u=150, a1l=40, a2u=-60, a2l=-30, l1u=7, l1l=-3, l2u=-7, l2l=-3), jitter(t, 0.6, 3))
    J = MAMA.draw(F, p, 880, PISO, f=-1, face="scared", t=t)
    pelo_mama(F, J, sc)
    MAMA.scale = old
    img = iluminar(F.finish(), F, [], glows=[((500, 660), 420, 0.7), ((400, COLCHON), 260, 0.4)], amb=0.55, warm=(220, 230, 255))
    return img, dict(grain=7, tint=((255, 0, 30), 0.03))

def pijama_esc(t, D, fi):
    """el nacimiento por la mañana: delante, una figurita nueva con tu pijama verde de estrellas. Zoom a su cara:
    sus ojos se mueven. Le cae una lágrima"""
    k = ease(seg(t, 0.4, D))
    F = Frame(fondo("s"), dict(x=540, y=lerp(1040, 1080, k), z=lerp(1.15, 2.4, k)))
    salon(F, t)
    mv = seg(t, D * 0.7, D * 0.8)
    ex = [dict(dx=-235, dy=110, h=240, mira=(0.5, 0.2), num=14), dict(dx=0, dy=100, h=240, mira=(0, 0.2), num=13),
          dict(dx=235, dy=110, h=240, mira=(-0.5, 0.2), num=15),
          dict(dx=0, dy=190, h=270, tipo="tu", mira=(lerp(-0.9, 0.0, mv), lerp(0.6, 0.0, mv)), lagrima=seg(t, D * 0.82, D), num=16)]
    heads = belen(F, t, extras=ex)
    img = iluminar(F.finish(), F, [], glows=[((CX, BY - 650), 220, 0.5), ((CX, BY - 60), 520, 0.5), (heads[16], 300, 1.0)],
                   amb=0.3, warm=VELA)
    pp = ease_back(seg(t, D * 0.58, D * 0.68))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 330), tr("TU PIJAMA"), pp, col=(255, 214, 0), fs=110)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.03 + 0.08 * seg(t, D * 0.7, D)))

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TU NACIMIENTO"), 200, 64, (255, 255, 255)), (tr("TIENE UNA FIGURITA DE MÁS…"), 280, 64, (255, 255, 255)),
                             (tr("NO LA"), 420, 120, (255, 40, 50)), (tr("CUENTES"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LAS HABRÍAS CONTADO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=(255, 214, 0), anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def final(t, D, fi):
    """el nacimiento a oscuras, con tu figurita delante (los ojos aún se mueven). La regla y la pregunta"""
    k = ease(seg(t, 0, D * 0.35))
    F = Frame(fondo("s"), dict(x=540, y=lerp(1180, 1130, k), z=lerp(2.4, 1.25, k)))
    salon(F, t)
    mv = math.sin(t * 1.3)
    ex = [dict(dx=-235, dy=110, h=240, mira=(0.3, 0.2), num=14), dict(dx=0, dy=100, h=240, mira=(0, 0.2), num=13),
          dict(dx=235, dy=110, h=240, mira=(-0.3, 0.2), num=15),
          dict(dx=0, dy=190, h=270, tipo="tu", mira=(0.8 * mv, 0.1), lagrima=1.0, num=16)]
    heads = belen(F, t, extras=ex)
    img = iluminar(F.finish(), F, [], glows=[((CX, BY - 650), 200, 0.4), ((CX, BY - 60), 480, 0.35), (heads[16], 260, 0.8)],
                   amb=0.2, warm=VELA)
    pp = ease_back(seg(t, D * 0.36, D * 0.46)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(nacimiento=nacimiento, mira=mira, cuentas=cuentas, mama=mama, arrastre=arrastre, cuenta=cuenta, vacia=vacia,
                 pijama=pijama_esc, final=final)
PAUSA = dict(nacimiento=0.25, mira=0.25, cuentas=0.25, mama=0.25, arrastre=0.3, cuenta=0.3, vacia=0.25, pijama=0.3, final=1.2)
