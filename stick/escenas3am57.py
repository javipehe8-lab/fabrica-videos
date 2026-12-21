"""Si oyes esto a las 3AM — 57: "El hermano que volvió de sorpresa". Tu hermano, que hace el servicio militar lejos,
aparece por Navidad sin avisar. Mamá lo abraza llorando: sus manos están heladas. En la cena no come, y la nieve de su
gorra no se derrite. A las tres suena el teléfono de casa: su sargento. Se perdió de guardia en una nevada: "Lo
encontramos hoy… congelado". Unas botas mojadas suben la escalera. Tocan tu puerta: "Hermanito… ábreme. Tengo frío".
Piezas nuevas reutilizables: cara_hermano (chico joven de frente con uniforme verde oliva y gorra militar; nieve en la
gorra y los hombros, escarcha en las cejas, piel que se enfría y se pone gris, sonrisa que se estira), hermano_cuerpo
(de cuerpo entero hasta el suelo), mano_helada (mano azulada con escarcha), telefono_casa (teléfono fijo inalámbrico con
la pantalla que dice quién llama y ondas de timbre), entrada_nieve (la puerta de la calle abierta a la noche nevada, con
luces de Navidad en el marco), mesa_cena (la mesa de Nochebuena con su plato intacto y velas), gorra_nieve (la gorra
medio enterrada en la nieve, con linternas), botas_escalera (botas militares que suben la escalera dejando nieve) y
cuarto_h (tu cuarto visto desde la cama: la puerta cerrada con escarcha que se extiende o abierta con alguien dentro)."""
import math
import numpy as np
from PIL import ImageDraw
from motor import *
from escenas3am1 import reloj_3am
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import _bokeh_luces, GRISP
from escenas3am51 import _luces_multi, _sombra, arbol, nieve
from escenas3am52 import cara_mama, PIELM

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
LUNA = (150, 175, 255)
PIEL_H = (228, 188, 152)
FRIOC = (176, 200, 226)          # la piel helada
PELO_H = (40, 32, 28)
UNIF = (92, 106, 62)             # verde oliva
UNIF_O = (62, 72, 42)
NIEVE = (240, 244, 255)
PARED_C = (44, 46, 72)
COBIJA = (74, 84, 150)
PIEL_TU = (240, 224, 206)
PIJ_L = (176, 150, 214)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- tu hermano ----------
def _copos(F, x0, x1, y, r, n, seed=3, s=1.0):
    """montoncito de nieve (bultos blancos) sobre una línea horizontal"""
    rnd = np.random.default_rng(seed)
    for i in range(n):
        x = lerp(x0, x1, (i + 0.5) / n) + rnd.uniform(-0.3, 0.3) * (x1 - x0) / n
        rr = r * rnd.uniform(0.7, 1.2) * s
        F.ellipse((x, y - rr * 0.3), rr * 1.3, rr * 0.8, fill=NIEVE)

def _escarcha(F, x, y, r, seed=1, n=6, col=(236, 244, 255)):
    """cristales de hielo (asteriscos finos) alrededor de un punto"""
    rnd = np.random.default_rng(seed)
    for i in range(n):
        cx, cy = x + rnd.uniform(-1, 1) * r, y + rnd.uniform(-1, 1) * r
        l = r * rnd.uniform(0.12, 0.25)
        for a in range(3):
            an = a * math.pi / 3 + rnd.uniform(0, 1)
            F.line([(cx - math.cos(an) * l, cy - math.sin(an) * l), (cx + math.cos(an) * l, cy + math.sin(an) * l)], col, max(2, r * 0.025))

def cara_hermano(F, c, r, t, sonrisa=0.6, ancha=0.0, habla=0.0, ojos=0.3, mira=(0.0, 0.0), gris=0.0, frio=0.3,
                 ojos_vivos=True, cuerpo=True, rim=None, nieve_k=1.0):
    """tu hermano de frente: uniforme verde oliva, gorra militar con visera, pelo rapado. frio 0-1: la piel azulada, los
    labios morados y escarcha en las cejas; nieve_k: la nieve que lleva en la gorra y los hombros (no se derrite);
    ancha 0-1: sonrisa demasiado ancha, con dientes; ojos 0-1: de tranquilos a abiertos de más"""
    hx, hy = c
    piel = _mix(_mix(PIEL_H, FRIOC, frio * 0.45), GRISP, gris)
    if rim:
        F.ellipse((hx, hy + r * 2.1), r * 1.86, r * 1.06, fill=rim)
        F.ellipse((hx, hy - r * 0.25), r * 1.02, r * 1.2, fill=rim)
    if cuerpo:
        u = _mix(UNIF, (70, 74, 70), gris * 0.5)
        F.ellipse((hx, hy + r * 2.1), r * 1.8, r * 1.0, fill=u)
        F.rect(hx - r * 0.27, hy + r * 0.72, hx + r * 0.27, hy + r * 1.15, fill=_osc(piel, 0.86))        # cuello
        for s_ in (-1, 1):                                                                             # cuello de la camisa
            F.poly([(hx, hy + r * 1.3), (hx + s_ * r * 0.5, hy + r * 1.02), (hx + s_ * r * 0.62, hy + r * 1.42)], fill=_osc(u, 1.18), outline=_osc(u, 0.6), w=r * 0.015)
        F.line([(hx, hy + r * 1.32), (hx, hy + r * 3.0)], _osc(u, 0.7), r * 0.03)                       # botonadura
        for k in range(2): F.circle((hx + r * 0.06, hy + r * (1.6 + k * 0.35)), r * 0.04, fill=_osc(u, 0.6))
        F.rect(hx + r * 0.35, hy + r * 1.62, hx + r * 0.95, hy + r * 1.78, fill=_osc(u, 0.72))            # cinta del nombre
        F.rect(hx - r * 0.95, hy + r * 1.58, hx - r * 0.55, hy + r * 1.82, fill=(200, 170, 60))           # parche
        F.rect(hx - r * 0.95, hy + r * 1.66, hx - r * 0.55, hy + r * 1.74, fill=(40, 70, 140))
        for s_ in (-1, 1):                                                                             # charreteras
            F.line([(hx + s_ * r * 0.75, hy + r * 1.3), (hx + s_ * r * 1.45, hy + r * 1.55)], _osc(u, 0.8), r * 0.09)
        if nieve_k > 0:                                                                                # nieve en los hombros
            for s_ in (-1, 1):
                _copos(F, hx + s_ * r * (0.75 if s_ > 0 else 1.55), hx + s_ * (r * 1.55 if s_ > 0 else r * 0.75), hy + r * 1.36 + s_ * 0,
                       r * 0.09 * nieve_k, 5, seed=5 + s_)
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.82, hy + r * 0.1), r * 0.14, r * 0.22, fill=_osc(piel, 0.9))   # orejas
    F.ellipse((hx, hy), r * 0.8, r * 0.98, fill=piel)                                                  # cara
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.72, hy - r * 0.3), r * 0.1, r * 0.22, fill=_mix(PELO_H, piel, 0.35))   # rapado
    # gorra militar
    g = _mix(UNIF_O, (60, 62, 60), gris * 0.5)
    F.poly([(hx - r * 0.9, hy - r * 0.42), (hx - r * 0.82, hy - r * 1.22), (hx + r * 0.82, hy - r * 1.22), (hx + r * 0.9, hy - r * 0.42)], fill=g)
    F.line([(hx - r * 0.86, hy - r * 0.55), (hx + r * 0.86, hy - r * 0.55)], _osc(g, 0.7), r * 0.05)
    F.d.chord([*F.P(hx - r * 0.98, hy - r * 0.66), *F.P(hx + r * 0.98, hy - r * 0.18)], 0, 180, fill=_osc(g, 0.62))   # visera
    F.rect(hx - r * 0.1, hy - r * 0.98, hx + r * 0.1, hy - r * 0.74, fill=(200, 170, 60))                # insignia
    if nieve_k > 0:
        _copos(F, hx - r * 0.85, hx + r * 0.85, hy - r * 1.2, r * 0.13 * nieve_k, 7, seed=11)
        F.ellipse((hx - r * 0.55, hy - r * 0.62), r * 0.18 * nieve_k, r * 0.06 * nieve_k, fill=NIEVE)   # en la visera
        F.ellipse((hx + r * 0.4, hy - r * 0.6), r * 0.13 * nieve_k, r * 0.05 * nieve_k, fill=NIEVE)
    # cara
    for s_ in (-1, 1):
        F.circle((hx + s_ * r * 0.5, hy + r * 0.4), r * 0.12, fill=_mix(_mix((236, 150, 140), piel, 0.45), FRIOC, frio * 0.6 + gris))
    up = clamp(ojos)
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.02
        F.line([(hx + s_ * r * 0.14, hy - r * lerp(0.2, 0.3, up)), (hx + s_ * r * 0.52, hy - r * lerp(0.22, 0.32, up))], PELO_H, r * 0.08)   # cejas
        if frio > 0.3:                                                                                 # escarcha en las cejas
            for j in range(4):
                F.circle((hx + s_ * r * (0.18 + j * 0.1), hy - r * lerp(0.24, 0.34, up) + (j % 2) * r * 0.02), r * 0.022 * frio, fill=NIEVE)
        wy = lerp(0.11, 0.2, up)
        F.ellipse((ex, ey), r * 0.16, r * wy, fill=_mix((250, 250, 250), (214, 222, 230), gris + frio * 0.3))
        pr = r * lerp(0.075, 0.05, up)
        px, py = ex + mira[0] * r * 0.07, ey + r * 0.01 + mira[1] * r * 0.04
        F.circle((px, py), pr, fill=(22, 18, 16))
        if ojos_vivos: F.circle((px - pr * 0.35, py - pr * 0.4), pr * 0.3, fill=(255, 255, 255))
        if up < 0.5:
            F.d.arc([*F.P(ex - r * 0.18, ey - r * 0.13), *F.P(ex + r * 0.18, ey + r * 0.11)], 195, 345, fill=(40, 30, 26), width=int(F.k(r * 0.035)))
    F.line([(hx, hy + r * 0.12), (hx - r * 0.06, hy + r * 0.4), (hx + r * 0.05, hy + r * 0.44)], _osc(piel, 0.72), r * 0.05)   # nariz
    my = hy + r * 0.64
    labio = _mix(_mix((176, 80, 84), (120, 96, 150), frio), (90, 80, 96), gris)
    if ancha > 0.05:
        sw = lerp(0.34, 0.74, ancha)
        top = [(hx + q * r * sw, my - r * 0.06 * ancha + r * 0.08 * (1 - q * q)) for q in (-1, -0.5, 0, 0.5, 1)]
        low = [(hx + q * r * sw, my + r * (0.1 + 0.3 * ancha + 0.08 * habla * abs(math.sin(t * 14))) * (1 - q * q)) for q in (1, 0.5, 0, -0.5, -1)]
        F.poly(top + low, fill=(24, 8, 14))
        for k in range(-5, 6):
            a = (hx + k * r * sw / 6.2, my + r * 0.07 * (1 - (k / 6.2) ** 2))
            F.line([a, (a[0], a[1] + r * 0.09 * ancha)], (232, 230, 222), r * 0.045)
        F.line(top, labio, r * 0.05)
    elif habla > 0.02:
        o = habla * (0.5 + 0.5 * math.sin(t * 15) * (0.6 + 0.4 * math.sin(t * 4.7)))
        F.ellipse((hx, my + r * 0.04), r * 0.18, r * (0.04 + 0.12 * o), fill=(70, 24, 40))
    else:
        F.line([(hx - r * 0.26, my - r * 0.05 * sonrisa), (hx, my + r * 0.08 * sonrisa), (hx + r * 0.26, my - r * 0.05 * sonrisa)], labio, r * 0.05)
    return (hx, hy)

def mano_helada(F, x, y, s, frio=1.0, gris=0.0, ang=0.0, seed=2):
    """mano abierta, azulada, con escarcha; ang: giro de los dedos (radianes; 0 = hacia arriba)"""
    p = _mix(_mix(PIEL_H, FRIOC, 0.6 * frio), GRISP, gris)
    ca, sa = math.cos(ang), math.sin(ang)
    def R(dx, dy): return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
    F.ellipse((x, y), 48 * s, 44 * s, fill=p, outline=_osc(p, 0.65), w=3 * s)
    for k in range(4):
        a, b = R(-30 * s + k * 20 * s, -28 * s), R(-28 * s + k * 21 * s, -70 * s + abs(k - 1.5) * 8 * s)
        F.line([a, b], _osc(p, 0.65), 19 * s); F.line([a, b], p, 14 * s)
    a, b = R(40 * s, 0), R(66 * s, -30 * s)
    F.line([a, b], _osc(p, 0.65), 19 * s); F.line([a, b], p, 14 * s)
    if frio > 0.2:
        _escarcha(F, x, y - 20 * s, 50 * s, seed=seed, n=int(5 * frio) + 2)

def hermano_cuerpo(F, c, r, t, piso=1700, gris=0.0, frio=0.3, manos=True, **kw):
    """cara_hermano de cuerpo entero hasta el suelo (chaqueta, brazos y manos azuladas)"""
    hx, hy = c
    u = _mix(UNIF, (70, 74, 70), gris * 0.5)
    sh = hy + r * 2.0
    F.poly([(hx - r * 1.6, sh), (hx + r * 1.6, sh), (hx + r * 1.3, piso), (hx - r * 1.3, piso)], fill=_osc(u, 0.88))
    F.rect(hx - r * 1.32, sh + r * 1.6, hx + r * 1.32, sh + r * 1.78, fill=(40, 36, 30))                 # cinturón
    for sd in (-1, 1):
        F.line([(hx + sd * r * 1.52, sh + r * 0.1), (hx + sd * r * 1.62, sh + r * 1.9)], _osc(u, 0.72), r * 0.42)
        if manos: mano_helada(F, hx + sd * r * 1.62, sh + r * 2.2, r * 0.0047, frio=frio, gris=gris, ang=math.pi, seed=8 + sd)
    cara_hermano(F, c, r, t, gris=gris, frio=frio, **kw)

# ---------- el teléfono de casa ----------
def telefono_casa(F, x, y, s, t, suena=0.0, texto="CUARTEL"):
    """teléfono fijo inalámbrico sobre su base: pantalla verde con quién llama; suena 0-1: vibra y se ilumina"""
    j = suena * 4 * s * math.sin(t * 70)
    F.rect(x - 150 * s, y - 40 * s, x + 150 * s, y + 30 * s, fill=(30, 30, 36), outline=(80, 80, 90), w=4 * s)   # base
    F.circle((x + 110 * s, y - 5 * s), 10 * s, fill=(255, 60, 60) if suena > 0 and int(t * 6) % 2 == 0 else (80, 30, 30))
    hx = x - 20 * s + j
    F.rect(hx - 70 * s, y - 430 * s, hx + 70 * s, y - 30 * s, fill=(40, 40, 48), outline=(90, 90, 100), w=4 * s)  # auricular
    for k in range(5): F.circle((hx - 30 * s + (k % 3) * 30 * s, y - 400 * s + (k // 3) * 22 * s), 5 * s, fill=(20, 20, 24))
    lit = 0.5 + 0.5 * suena
    F.rect(hx - 55 * s, y - 360 * s, hx + 55 * s, y - 250 * s, fill=_mix((40, 60, 40), (170, 240, 160), lit))  # pantalla
    F.text((hx, y - 318 * s), tr(texto), 22 * s, (20, 40, 20))
    F.text((hx, y - 278 * s), "3:00", 26 * s, (20, 40, 20))
    for r_ in range(4):
        for c_ in range(3): F.rect(hx - 48 * s + c_ * 34 * s, y - 225 * s + r_ * 42 * s, hx - 22 * s + c_ * 34 * s, y - 196 * s + r_ * 42 * s, fill=(70, 70, 80))
    if suena > 0:                                                                                      # ondas del timbre
        for k in range(3):
            q = (t * 1.6 + k / 3) % 1
            for sd in (-1, 1):
                F.arc((hx, y - 300 * s), (110 + q * 150) * s, 300 if sd > 0 else 200, 340 if sd > 0 else 240,
                      _mix((255, 230, 150), (40, 40, 50), q), 7 * s * (1 - q) + 1)

# ---------- la entrada abierta a la nieve ----------
DOORO = (150, 260, 930, 1900)

def entrada_nieve(F, t, viento=1.0):
    x0, y0, x1, y1 = DOORO
    F.rect(x0, y0, x1, y1, fill=(36, 46, 86))                                                          # la noche
    F.rect(x0, y0 + 900, x1, y1, fill=(196, 206, 232))                                                 # nieve del jardín
    for i, (cx, w_) in enumerate(((300, 160), (700, 200))):                                            # casas con luces al fondo
        F.rect(cx - w_, y0 + 640, cx + w_, y0 + 900, fill=(22, 26, 46))
        F.poly([(cx - w_ - 20, y0 + 640), (cx, y0 + 540), (cx + w_ + 20, y0 + 640)], fill=(18, 20, 36))
        F.rect(cx - 40, y0 + 720, cx + 10, y0 + 780, fill=(255, 214, 140))
        luces(F, [(cx - w_, y0 + 650), (cx, y0 + 560), (cx + w_, y0 + 650)], t + i, r=8)
    nieve(F, x0, y0, x1, y1, t, n=46)
    # pared y marco
    F.rect(-2000, -2000, 3000, y0, fill=(78, 56, 50)); F.rect(-2000, y0, x0, 4000, fill=(78, 56, 50)); F.rect(x1, y0, 3000, 4000, fill=(78, 56, 50))
    F.rect(x0 - 30, y0 - 30, x1 + 30, y1, outline=(96, 62, 40), w=30)
    luces(F, [(x0 - 20, y1 - 300), (x0 - 20, y0 + 300), (x0 + 120, y0 - 30), ((x0 + x1) / 2, y0 - 10), (x1 - 120, y0 - 30), (x1 + 20, y0 + 300), (x1 + 20, y1 - 300)], t, r=14)

def puerta(t, D, fi):
    """primer fotograma: tu hermano en la puerta de la calle, de uniforme, con nieve en la gorra, sonriendo; mamá lo
    abraza con los ojos cerrados, y su mano azulada le toca la espalda. A la derecha, el teléfono: CUARTEL"""
    k = ease(seg(t, 0, D))
    F = Frame(_bokeh_luces("calido"), dict(x=lerp(540, 550, k), y=lerp(1000, 1010, k), z=lerp(1.0, 1.05, k)))
    entrada_nieve(F, t)
    HC, HR = (570, 990), 262
    hermano_cuerpo(F, HC, HR, t, piso=2200, sonrisa=0.9, frio=0.35, mira=(0.0, 0.2), manos=False)
    # mamá abrazándolo, de lado, con los ojos cerrados
    cara_mama(F, (300, 1250), 150, t, ropa="pijama", dormido=True, sonrisa=1.0)
    F.line([(400, 1500), (640, 1450), (880, 1420)], _osc(PIJ_L, 0.75), 66)                             # su brazo
    F.line([(400, 1500), (640, 1450), (880, 1420)], PIJ_L, 54)
    F.ellipse((895, 1415), 40, 34, fill=PIELM, outline=_osc(PIELM, 0.65), w=3)
    mano_helada(F, 120, 1335, 1.3, frio=1.0, ang=-0.9)                                                 # la mano helada de él, en su espalda
    telefono_casa(F, 975, 1290, 0.7, t, suena=0.6)
    img = _luces_multi(F.finish(), [(*_scr(F, 570, 980), 680 * F.z, 1.0, CALIDO), (*_scr(F, 975, 1080), 280 * F.z, 0.8, (180, 255, 170))], amb=0.62)
    return img, dict(grain=6, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def manos(t, D, fi):
    """mamá de cerca, llorando de alegría; la mano azulada de él en su hombro, y la escarcha que se le extiende por el
    pijama. Mamá tiembla"""
    k = ease(seg(t, 0, D))
    F = Frame(_bokeh_luces("calido"), dict(x=540, y=lerp(990, 1010, k), z=lerp(1.0, 1.12, k)))
    F.ellipse((540, 2100), 1000, 900, fill=UNIF)                                                       # el pecho de él, detrás
    F.line([(540, 1250), (540, 2400)], _osc(UNIF, 0.7), 8)
    sh = 6 * k * noise(t * 30, 4)
    cara_mama(F, (540 + sh, 900), 270, t, ropa="pijama", llora=0.8, sonrisa=0.7, ojos=0.2, mira=(0.0, -0.2))
    fr = seg(t, D * 0.3, D * 0.9)
    _escarcha(F, 860, 1300, 70 + 160 * fr, seed=4, n=int(4 + 14 * fr))
    mano_helada(F, 880, 1270, 2.3, frio=1.0, ang=-0.25, seed=6)
    img = _luces_multi(F.finish(), [(*_scr(F, 540, 900), 700 * F.z, 1.0, CALIDO), (*_scr(F, 880, 1270), 380 * F.z, 0.6, LUNA)], amb=0.6)
    return img, dict(grain=6, tint=((120, 170, 255), 0.06 * fr))

# ---------- la cena ----------
def mesa_cena(F, t, y=1180):
    F.poly([(-200, y), (1280, y), (1500, 2400), (-420, 2400)], fill=(236, 232, 226))                     # mantel
    F.poly([(-200, y), (1280, y), (1300, y + 40), (-220, y + 40)], fill=(200, 40, 50))                   # camino de mesa
    F.ellipse((540, y + 140), 230, 80, fill=(250, 250, 250), outline=(180, 180, 190), w=5)              # su plato, lleno
    F.ellipse((520, y + 120), 110, 40, fill=(176, 104, 60))
    for k in range(4): F.circle((610 + k * 22, y + 150 - (k % 2) * 14), 16, fill=(70, 150, 70))
    F.ellipse((450, y + 160), 50, 18, fill=(240, 200, 120))
    for sd in (-1, 1):                                                                                 # cubiertos sin usar
        F.line([(540 + sd * 270, y + 90), (540 + sd * 270, y + 210)], (190, 190, 200), 10)
    for x in (150, 930):                                                                               # velas
        F.rect(x - 18, y - 150, x + 18, y + 10, fill=(240, 236, 220))
        fl = 1 + 0.12 * math.sin(t * 13 + x)
        F.ellipse((x, y - 175), 14 * fl, 30 * fl, fill=(255, 210, 90))
        F.ellipse((x, y - 168), 7, 14, fill=(255, 250, 220))

def cena(t, D, fi):
    """la mesa de Nochebuena: tu hermano al otro lado, con el plato lleno, mirándote y sonriendo. La cámara se acerca a
    la nieve de su gorra, que no se derrite, junto a las velas"""
    k = ease(seg(t, 0, D))
    zk = seg(t, D * 0.5, D)
    F = Frame(_bokeh_luces("calido"), dict(x=lerp(540, 545, zk), y=lerp(1020, 760, ease(zk)), z=lerp(1.0, 1.55, ease(zk))))
    arbol(F, 980, 1100, 560, t)
    cara_hermano(F, (540, 800), 230, t, sonrisa=0.8, ojos=0.45, ojos_vivos=zk < 0.4, frio=0.5, mira=(0.0, 0.3), gris=0.08 * k)
    mesa_cena(F, t)
    img = _luces_multi(F.finish(), [(*_scr(F, 150, 1000), 520 * F.z, 1.0, CALIDO), (*_scr(F, 930, 1000), 520 * F.z, 1.0, CALIDO),
                                    (*_scr(F, 540, 820), 500 * F.z, 0.8, (255, 220, 180))], amb=0.5)
    gx, gy = _scr(F, 540, 520)
    ps = ease_back(seg(t, D * 0.72, D * 0.86))
    def ov(im):
        d = ImageDraw.Draw(im)
        if ps > 0:                                                                                     # círculo rojo sobre la nieve
            rr = 260 * F.z / 1.55 * 1.2
            d.ellipse((gx - rr, gy - rr * 0.55, gx + rr, gy + rr * 0.55), outline=ROJO, width=max(2, int(10 * ps)))
        return im
    return img, dict(grain=7, overlay=ov)

# ---------- el teléfono a las tres ----------
def telefono(t, D, fi):
    """pasillo a oscuras: el teléfono de casa suena, con la pantalla verde 'CUARTEL'; el reloj 3:00. Tu mano lo coge"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((26, 26, 40), (8, 8, 14)), dict(x=540, y=lerp(1000, 960, k), z=lerp(1.0, 1.18, k)))
    F.rect(-600, 1300, 1700, 3000, fill=(30, 26, 32))
    F.rect(120, 1150, 960, 1210, fill=(84, 60, 44), outline=(44, 30, 22), w=5)                         # mesita del pasillo
    F.rect(160, 1210, 200, 1700, fill=(70, 50, 38)); F.rect(880, 1210, 920, 1700, fill=(70, 50, 38))
    F.rect(560, 380, 980, 760, fill=(40, 38, 48), outline=(70, 56, 40), w=12)                           # foto de él de uniforme
    cara_hermano(F, (770, 560), 110, t, sonrisa=1.0, frio=0.0, nieve_k=0.0)
    F.rect(560, 760, 980, 800, fill=(30, 28, 34))
    reloj_3am(F, 780, 1080, 0.55)
    hold = seg(t, D * 0.62, D * 0.85)
    telefono_casa(F, 360, 1150 - 260 * ease(hold), 1.0, t, suena=1.0 - 0.6 * hold)
    if t > D * 0.5:                                                                                    # tu mano
        m = ease(seg(t, D * 0.5, D * 0.7))
        hand = (lerp(900, 380, m), lerp(1900, 1100 - 260 * ease(hold), m))
        F.line([(1200, 2300), hand], (20, 20, 26), 110); F.line([(1200, 2300), hand], (60, 160, 130), 92)
        F.ellipse(hand, 90, 70, fill=PIEL_TU, outline=(150, 120, 100), w=5)
    img = _luces_multi(F.finish(), [(*_scr(F, 340, 850), 520 * F.z, 1.0, (170, 250, 160)), (*_scr(F, 780, 1080), 300 * F.z, 0.7, (255, 60, 60))], amb=0.38)
    pops = [ease_back(seg(t, q, q + 0.2)) * (1 - seg(t, q + 0.7, q + 0.9)) for q in (0.15, 1.3)]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((300, 760)[i], (330, 1250)[i]), tr("¡RIIING!"), p, col=(255, 255, 255), fs=96)
        return im
    return img, dict(grain=8, overlay=ov)

# ---------- la gorra en la nieve ----------
def gorra_nieve(F, t, k=1.0):
    """campo nevado de noche, la garita del cuartel al fondo, linternas que barren y, delante, la gorra medio enterrada"""
    F.rect(-800, 1050, 1900, 3200, fill=(170, 182, 214))                                               # nieve
    F.poly([(-800, 1050), (200, 990), (700, 1030), (1900, 980), (1900, 1080), (-800, 1100)], fill=(150, 162, 196))
    F.rect(800, 640, 840, 1010, fill=(30, 32, 44)); F.rect(950, 640, 990, 1010, fill=(30, 32, 44))       # garita
    F.rect(770, 560, 1020, 660, fill=(36, 38, 52)); F.poly([(750, 560), (895, 480), (1040, 560)], fill=(28, 30, 42))
    F.rect(860, 590, 930, 630, fill=(255, 220, 140))
    for i in range(16):                                                                                # postes de la valla
        x = -300 + i * 110; F.line([(x, 980), (x, 1060)], (40, 44, 60), 10)
    F.line([(-300, 1000), (1500, 1000)], (60, 64, 80), 4); F.line([(-300, 1030), (1500, 1030)], (60, 64, 80), 4)
    # la gorra, medio enterrada
    cx, cy = 540, 1170
    F.poly([(cx - 190, cy + 20), (cx - 170, cy - 120), (cx + 170, cy - 120), (cx + 190, cy + 20)], fill=UNIF_O)
    F.line([(cx - 180, cy - 20), (cx + 180, cy - 20)], _osc(UNIF_O, 0.7), 10)
    F.d.chord([*F.P(cx - 210, cy - 30), *F.P(cx + 210, cy + 70)], 0, 180, fill=_osc(UNIF_O, 0.62))
    F.rect(cx - 20, cy - 90, cx + 20, cy - 45, fill=(200, 170, 60))
    _copos(F, cx - 170, cx + 170, cy - 118, 24, 7, seed=11)
    F.ellipse((cx, cy + 80), 330, 70, fill=(176, 188, 220))                                            # la nieve que la tapa
    for sd in (-1, 1): F.ellipse((cx + sd * 230, cy + 40), 120, 60, fill=(182, 194, 226))
    nieve(F, -200, 0, 1300, 1900, t, n=60)

def nieve_esc(t, D, fi):
    """'Se perdió de guardia en una nevada': la garita del cuartel, linternas que buscan y la gorra en la nieve.
    Arriba, la llamada en curso"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((14, 18, 40), (40, 50, 86)), dict(x=540, y=lerp(960, 1080, k), z=lerp(1.0, 1.35, k)))
    gorra_nieve(F, t)
    img = F.finish()
    L = [(*_scr(F, 540 + 380 * math.sin(t * 0.9), 1120), 330 * F.z, 1.0, (255, 250, 220)),
         (*_scr(F, 540 - 360 * math.sin(t * 0.7 + 1), 1150), 300 * F.z, 0.8, (255, 250, 220)),
         (*_scr(F, 895, 610), 220 * F.z, 0.8, CALIDO)]
    hit = seg(t, D * 0.55, D * 0.62)
    if hit > 0: L.append((*_scr(F, 540, 1150), 420 * F.z, hit, (255, 255, 240)))                       # la encuentran
    img = _luces_multi(img, L, amb=0.42)
    def ov(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((90, 650, 990, 790), 34, fill=(24, 26, 32), outline=(90, 92, 104), width=4)
        d.ellipse((115, 672, 211, 768), fill=(70, 110, 60))
        d.text((163, 720), "★", font=font(50), fill=(230, 200, 90), anchor="mm")
        d.text((240, 690), tr("CUARTEL"), font=font(44), fill=(255, 255, 255), anchor="lm")
        d.text((240, 748), tr("Llamada en curso") + f" · 0:{int(5 + t):02d}", font=font(32), fill=(150, 220, 160), anchor="lm")
        return im
    return img, dict(grain=8, overlay=ov, tint=((120, 160, 255), 0.06), flash=((255, 255, 255), 0.12 * max(0.0, 1 - abs(t - D * 0.58) / 0.12)))

# ---------- las botas en la escalera ----------
def botas_escalera(t, D, fi):
    """la escalera a oscuras vista de lado: unas botas militares mojadas suben, escalón a escalón, dejando nieve"""
    k = ease(seg(t, 0, D))
    x0, x1, ya, yb, n = 40, 1040, 640, 1500, 10
    u = lerp(0.95, 0.35, ease(seg(t, 0.2, D * 0.95)))
    cxw, cyw = lerp(x0, x1, u), lerp(ya, yb, u)
    F = Frame(gradient((22, 22, 34), (8, 8, 12)), dict(x=cxw - 40, y=cyw - 160, z=1.35))
    F.rect(-800, 0, 1900, 3000, fill=(24, 24, 36))
    F.rect(-800, ya, x0, ya + 40, fill=(40, 40, 54))
    F.rect(x1, yb, 1900, 3000, fill=(18, 18, 24))
    dx, dy = (x1 - x0) / n, (yb - ya) / n
    pts = [(x0, ya)]
    for j in range(n): pts += [(x0 + (j + 1) * dx, ya + j * dy), (x0 + (j + 1) * dx, ya + (j + 1) * dy)]
    F.poly(pts + [(x1, yb + 40), (x0, ya + 40)], fill=(56, 46, 40))
    F.line(pts, (100, 82, 66), 6, round_=False)
    F.line([(x0, ya - 220), (x1, yb - 220)], (90, 70, 56), 12)
    for j in range(0, n + 1, 2):
        bx = x0 + j * dx; F.line([(bx, ya + j * dy - 220), (bx, ya + j * dy)], (80, 64, 50), 7)
    # posición de las botas: suben de abajo (derecha) hacia arriba (izquierda)
    step_i = int(u * n)
    for j in range(step_i + 1, n):                                                                     # nieve derretida en los escalones ya pisados
        sx, sy = x0 + (j + 0.5) * dx, ya + j * dy
        F.ellipse((sx, sy - 6), 34, 9, fill=(200, 214, 240)); _copos(F, sx - 20, sx + 20, sy - 6, 7, 2, seed=j)
    for b, off in ((0, 0.0), (1, 1.0)):
        q = (u * n + off * 0.5) / n
        bj = int(q * n); bx, by = x0 + (bj + 0.5) * dx + (b - 0.5) * 40, ya + bj * dy
        lift = 30 * max(0.0, math.sin((t * 2.2 + b * 0.5) * math.pi)) * (1 if b else 0.6)
        F.rect(bx - 42, by - 520 - lift, bx + 42, by - 110 - lift, fill=UNIF_O)                         # pantalón
        F.poly([(bx - 50, by - 160 - lift), (bx + 48, by - 160 - lift), (bx + 84, by - 40 - lift), (bx + 84, by - lift), (bx - 50, by - lift)], fill=(26, 24, 22))   # bota
        F.line([(bx - 50, by - lift), (bx + 84, by - lift)], (12, 12, 12), 12)
        _copos(F, bx - 46, bx + 40, by - 160 - lift, 10, 3, seed=20 + b)
        for g in range(2):                                                                             # gotas que caen
            gy = by - 40 + ((t * 300 + g * 70 + b * 40) % 140)
            F.circle((bx + 30 - g * 50, gy), 6, fill=(170, 200, 240))
    img = _luces_multi(F.finish(), [(*_scr(F, cxw, cyw - 300), 700 * F.z, 0.9, LUNA), (*_scr(F, x0, ya - 400), 600 * F.z, 0.6, CALIDO)], amb=0.5)
    pops = [ease_back(seg(t, q, q + 0.15)) * (1 - seg(t, q + 0.5, q + 0.7)) for q in (D * 0.35, D * 0.6)]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((820, 300)[i], (620, 520)[i]), tr("crac…"), p, col=(200, 214, 240), fs=70)
        return im
    return img, dict(grain=9, overlay=ov, dark=0.08)

# ---------- tu cuarto, visto desde la cama ----------
O = (340, 420, 780, 1700)

def cuarto_h(t, cam, h=None, hpos=(560, 880), hr=190, abierta=1.0, hall=1.0, escarcha=0.0, pies=0.0, pomo=0.0, cama=True):
    """h: kwargs de hermano_cuerpo (None = no hay nadie); abierta 0-1: la puerta; escarcha 0-1: el hielo que avanza por
    la puerta cerrada desde los bordes; pies 0-1: dos sombras de botas en la rendija de luz; pomo: el pomo que gira"""
    F = Frame(gradient((30, 32, 54), (10, 10, 18)), cam)
    x0, y0, x1, y1 = O
    F.rect(x0, y0, x1, y1, fill=_mix((214, 186, 150), (20, 18, 24), 1 - hall))                          # pasillo
    F.rect(x0 + 90, y0 + 140, x1 - 90, y1 - 200, fill=_mix((190, 160, 126), (16, 14, 20), 1 - hall))
    F.poly([(x0, y1), (x0 + 90, y1 - 200), (x1 - 90, y1 - 200), (x1, y1)], fill=_mix((150, 120, 96), (14, 12, 14), 1 - hall))
    F.poly([(x0, y0), (x0 + 90, y0 + 140), (x1 - 90, y0 + 140), (x1, y0)], fill=_mix((170, 140, 104), (12, 12, 16), 1 - hall))
    if h is not None:
        hermano_cuerpo(F, hpos, hr, t, piso=y1 + 60, **h)
        for j in range(3): F.ellipse((hpos[0] - 120 + j * 120, y1 - 20), 50, 12, fill=(200, 214, 240))   # nieve a sus pies
    F.rect(-1400, -1400, 2500, y0, fill=PARED_C)
    F.rect(-1400, y0, x0, y1, fill=PARED_C); F.rect(x1, y0, 2500, y1, fill=PARED_C)
    F.rect(-1400, y1, 2500, 3400, fill=(42, 34, 42))
    for k in range(-6, 8): F.line([(540 + k * 60, y1), (540 + k * 260, 3400)], (34, 28, 34), 6)
    if abierta < 1:                                                                                    # la hoja, cerrada o entreabierta
        w_ = (x1 - x0) * (1 - ease(abierta))
        F.rect(x0, y0, x0 + w_, y1, fill=(86, 58, 40), outline=(40, 26, 18), w=6)
        if w_ > 200:
            for j in range(2): F.rect(x0 + 50, y0 + 70 + j * 640, x0 + w_ - 50, y0 + 600 + j * 640, outline=(66, 44, 30), w=8)
            if pies > 0:                                                                               # la rendija de luz y dos sombras
                F.rect(x0 + 10, y1 - 14, x0 + w_ - 10, y1, fill=_mix((40, 30, 30), (255, 220, 160), hall))
                for sd in (-1, 1): F.rect(540 + sd * 70 - 45, y1 - 14, 540 + sd * 70 + 45, y1, fill=(10, 10, 12))
            pa = pomo * 0.9 * math.sin(t * 9) if pomo > 0 else 0.0
            px, py = x0 + w_ - 60, 1100
            F.circle((px, py), 22, fill=(200, 170, 80))
            F.line([(px, py), (px + 50 * math.cos(pa), py + 50 * math.sin(pa))], (170, 140, 60), 14)
            if escarcha > 0:                                                                           # el hielo entra por los bordes
                e = ease(escarcha)
                rnd = np.random.default_rng(9)
                for col, dk in (((150, 176, 210), 1.0), ((210, 226, 246), 0.6)):
                    n_ = 26
                    for side in (0, 1):                                                                 # izquierda y derecha
                        xe = x0 if side == 0 else x0 + w_
                        sg = 1 if side == 0 else -1
                        pts = [(xe, y0)]
                        for i in range(n_ + 1):
                            yy = lerp(y0, y1, i / n_)
                            dep = (60 + 170 * e) * dk * (0.55 + 0.45 * rnd.random()) * (0.6 + 0.4 * math.sin(i * 1.7 + side))
                            pts.append((xe + sg * dep, yy))
                        pts.append((xe, y1))
                        F.poly(pts, fill=col)
                    pts = [(x0, y0)]                                                                    # arriba
                    for i in range(n_ + 1):
                        pts.append((lerp(x0, x0 + w_, i / n_), y0 + (80 + 220 * e) * dk * (0.55 + 0.45 * rnd.random())))
                    pts.append((x0 + w_, y0))
                    F.poly(pts, fill=col)
                _escarcha(F, x0 + 90, y0 + 120, 150 * e, seed=3, n=int(10 * e) + 1, col=(250, 252, 255))
                _escarcha(F, x0 + w_ - 90, 900, 150 * e, seed=7, n=int(10 * e) + 1, col=(250, 252, 255))
    F.rect(x0 - 26, y0 - 26, x1 + 26, y1, outline=(96, 66, 44), w=24)
    luces(F, [(-300, 300), (100, 350), (540, 320), (980, 350), (1400, 300)], t, r=13)
    F.rect(800, 1360, 1100, 1720, fill=(64, 46, 38), outline=(36, 24, 20), w=6)                         # mesita y reloj
    reloj_3am(F, 920, 1290, 0.5)
    if cama:
        F.poly([(-400, 1830), (1500, 1880), (1500, 3400), (-400, 3400)], fill=COBIJA)
        F.line([(-400, 1830), (1500, 1880)], (120, 130, 200), 14)
        for k in range(5): F.line([(k * 260 - 200, 1900), (k * 260 - 120, 3000)], _osc(COBIJA, 0.8), 10)
    return F

def toca(t, D, fi):
    """tu puerta cerrada: TOC TOC. La luz de la rendija con dos sombras de botas; la escarcha entra por los bordes de la
    puerta mientras él dice 'tengo frío'. Al final, el pomo empieza a girar"""
    k = ease(seg(t, 0, D))
    F = cuarto_h(t, dict(x=560, y=lerp(1030, 1060, k), z=lerp(1.0, 1.22, k)), h=None, abierta=0.0, hall=0.8,
                 escarcha=seg(t, D * 0.3, D * 0.95), pies=1.0, pomo=seg(t, D * 0.82, D * 0.86))
    img = _luces_multi(F.finish(), [(*_scr(F, 560, 1690), 420 * F.z, 0.8, CALIDO), (*_scr(F, 920, 1290), 330 * F.z, 0.7, (255, 60, 60)),
                                    (*_scr(F, 560, 900), 700 * F.z, 0.35 * seg(t, D * 0.3, D), LUNA)], amb=0.4)
    pops = [ease_back(seg(t, q, q + 0.15)) * (1 - seg(t, q + 0.6, q + 0.8)) for q in (0.05, 0.4)]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((250, 840)[i], (700, 820)[i]), tr("¡TOC!"), p, col=(255, 255, 255), fs=100 + 16 * i)
        return im
    hit = max(0.0, 1 - min(abs(t - q) for q in (0.05, 0.4)) / 0.12)
    return img, dict(grain=9, overlay=ov, flash=((255, 255, 255), 0.14 * hit), tint=((120, 160, 255), 0.05 * k))

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 VUELVE ALGUIEN"), 200, 62, (255, 255, 255)), (tr("QUE NO AVISÓ…"), 280, 62, (255, 255, 255)),
                             (tr("NO LO DEJES"), 420, 112, (255, 40, 50)), (tr("SUBIR A TU CUARTO"), 555, 96, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE ABRIRÍAS?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def final(t, D, fi):
    """la puerta se abre: tu hermano en el umbral, azul y gris, con la nieve en la gorra y la sonrisa demasiado ancha.
    La regla"""
    ab = ease(seg(t, 0.0, D * 0.18))
    F = cuarto_h(t, dict(x=560, y=700, z=1.08), h=dict(sonrisa=0.0, ancha=0.9, ojos=1.0, ojos_vivos=False, gris=0.4, frio=1.0),
                 hpos=(560, 880), hr=190, abierta=ab, hall=0.9)
    img = _luces_multi(F.finish(), [(*_scr(F, 560, 1050), 950 * F.z, 0.9, CALIDO), (*_scr(F, 560, 900), 520 * F.z, 0.8, LUNA),
                                    (*_scr(F, 920, 1290), 330 * F.z, 0.7, (255, 60, 60))], amb=0.36)
    cx, cy = _scr(F, 560, 880)
    img = _sombra(img, cx, cy, 190 * 0.85 * F.z, 190 * 0.95 * F.z, k=0.8)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.16 * pp if pp > 0 else 0.08), dark=0.15,
                     glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(puerta=puerta, manos=manos, cena=cena, telefono=telefono, nieve=nieve_esc, botas=botas_escalera, toca=toca, final=final)
PAUSA = dict(puerta=0.25, manos=0.2, cena=0.3, telefono=0.25, nieve=0.35, botas=0.3, toca=0.35, final=1.2)
