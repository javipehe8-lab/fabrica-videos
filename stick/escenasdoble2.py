"""¿Cuál es el de verdad? — 2: "La abuela llegó dos veces". Cena de Año Nuevo: la abuela ya está en el comedor (A) y
tocan la puerta: es la abuela otra vez, con el mismo chal (B, con nieve encima). Pistas contra B: sus lentes no se
empañan al entrar del frío; se traga las 12 uvas sin masticar; el perro se esconde de ella. Real: A.
Piezas reutilizables para la serie:
  abuela_pie(F, c, r, t, ...)  la abuela de cuerpo entero con vestido morado, chal rojo y moño (cara_ab de la 3AM 61):
                               uva 0-1 (se lleva una uva a la boca), mastica, traga, alcanza (te estira la mano),
                               nieve (copos en el moño y los hombros), lentes_brillo (lentes limpísimos que brillan)
  perrito(F, cx, cy, s, t, f)  perrito blanco con manchas (Toby), sentado, mirando a un lado; tiembla, orejas gachas
  comedor_dos(t, cam, a, b)    comedor de Año Nuevo luminoso: ventana empañada con nieve, la puerta de la calle abierta
                               (noche y nieve), mesita con uvas y velas, guirnalda, lámpara; a / b: kwargs de abuela_pie"""
import math, random
from PIL import ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am51 import _luces_multi
from escenas3am55 import chal
from escenas3am61 import cara_ab, PIEL
from escenas3am70 import uva, frutero
from escenasdoble1 import letra_ab, bocadillo, tarjeta_doble, AZUL_A, ROJO_B

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 214, 150)
PARED = (238, 222, 190)
ZOCALO = (150, 96, 70)
PISO = (176, 122, 82)
MARCO = (246, 242, 232)
VESTIDO = (120, 84, 150)
MANTEL = (248, 246, 240)
NOCHE = (36, 52, 104)

FLOOR = 1430
PA, PB, MR = (250, 700), (835, 700), 88          # cabezas de A (junto a su silla) y B (en la puerta)
WX0, WY0, WX1, WY1 = 420, 520, 640, 860          # ventana del fondo
DX0, DX1, DY0 = 660, 1010, 440                    # puerta de la calle
TX0, TX1, TY = 412, 672, 1190                     # mesita

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- la abuela de pie ----------
def abuela_pie(F, c, r, t, piso=FLOOR, uva=0.0, mastica=0.0, traga=0.0, alcanza=0.0, lado=1, nieve=0.0,
               lentes_brillo=0.0, **kw):
    """uva 0-1: sube una uva a la boca con la mano del lado 'lado'; mastica 0-1: mejillas que se inflan por turnos;
    traga 0-1: echa la cabeza un poco atrás con la boca muy abierta (la uva entera); alcanza 0-1: te estira la mano
    hacia el centro (lado: +1 hacia la derecha de la pantalla)"""
    hx, hy = c
    if traga > 0: hy -= r * 0.08 * traga
    sh = hy + r * 2.05
    hem = piso - r * 0.42
    gris = kw.get("gris", 0.0)
    piel = _mix(PIEL, (186, 190, 192), gris)
    for sd in (-1, 1):                                                                                # medias y zapatos
        F.rect(hx + sd * r * 0.5 - r * 0.18, hem - 10, hx + sd * r * 0.5 + r * 0.18, piso - r * 0.1, fill=(200, 176, 160))
        F.ellipse((hx + sd * r * 0.58, piso - r * 0.08), r * 0.42, r * 0.16, fill=(40, 30, 36))
    F.poly([(hx - r * 1.5, sh), (hx + r * 1.5, sh), (hx + r * 1.75, hem), (hx - r * 1.75, hem)], fill=VESTIDO, outline=_osc(VESTIDO, 0.7), w=r * 0.04)
    F.ellipse((hx, sh + r * 0.05), r * 1.55, r * 0.55, fill=VESTIDO)
    for k in range(-3, 4): F.line([(hx + k * r * 0.4, sh + r * 1.6), (hx + k * r * 0.5, hem)], _osc(VESTIDO, 0.84), r * 0.03)
    F.rect(hx - r * 1.58, hy + r * 3.6, hx + r * 1.58, hy + r * 3.8, fill=_osc(VESTIDO, 0.75))          # cinturón
    kw.setdefault("mono", True)
    if traga > 0.05: kw["grito"] = max(kw.get("grito", 0.0), traga)
    cara_ab(F, (hx, hy), r, t, **kw)
    if mastica > 0.02:                                                                                # mejillas llenas, por turnos
        for sd in (-1, 1):
            q = max(0.0, math.sin(t * 13 + (0 if sd < 0 else math.pi))) * mastica
            F.ellipse((hx + sd * r * 0.56, hy + r * 0.5), r * (0.16 + 0.1 * q), r * (0.14 + 0.08 * q), fill=_osc(piel, 0.98))
    if lentes_brillo > 0.02:                                                                          # lentes limpísimos, brillan
        for sd in (-1, 1):
            ex, ey = hx + sd * r * 0.32, hy + r * 0.04
            F.line([(ex - r * 0.14, ey + r * 0.04), (ex - r * 0.02, ey - r * 0.12)], (255, 255, 255), r * 0.045 * lentes_brillo)
            F.line([(ex + r * 0.02, ey + r * 0.1), (ex + r * 0.12, ey - r * 0.02)], (255, 255, 255), r * 0.03 * lentes_brillo)
        sx, sy = hx + r * 0.5, hy - r * 0.2; e = r * 0.22 * lentes_brillo * (0.8 + 0.2 * math.sin(t * 9))
        F.poly([(sx, sy - e), (sx + e * 0.25, sy - e * 0.25), (sx + e, sy), (sx + e * 0.25, sy + e * 0.25), (sx, sy + e),
                (sx - e * 0.25, sy + e * 0.25), (sx - e, sy), (sx - e * 0.25, sy - e * 0.25)], fill=(255, 255, 255))
    chal(F, (hx, hy), r)
    if nieve > 0.02:                                                                                  # copos sobre el moño y los hombros
        rnd = random.Random(5)
        for i in range(int(16 * nieve)):
            if i < 5: x, y = hx + rnd.uniform(-0.35, 0.45) * r, hy - r * rnd.uniform(1.15, 1.45)
            else: x, y = hx + rnd.choice((-1, 1)) * r * rnd.uniform(0.5, 1.4), hy + r * rnd.uniform(1.35, 1.75)
            F.circle((x, y), r * rnd.uniform(0.05, 0.09), fill=(255, 255, 255))
    # brazos
    a = ease(alcanza)
    for sd in (-1, 1):
        s0 = (hx + sd * r * 1.42, sh + r * 0.15)
        if sd == lado and a > 0.01:                                                                   # te estira la mano
            el = (hx + sd * r * lerp(1.75, 1.5, a), sh + r * lerp(1.1, 1.45, a))
            hand = (hx + sd * r * lerp(1.7, 2.25, a), sh + r * lerp(2.2, 1.0, a))
            F.line([s0, el, hand], _osc(VESTIDO, 0.88), r * 0.4)
            rr = r * lerp(0.22, 0.32, a)
            for j in range(4):
                fx = hand[0] + sd * rr * 0.6 + 0 * j
                F.line([(hand[0], hand[1] - rr * 0.55 + j * rr * 0.38), (hand[0] + sd * rr * 1.6, hand[1] - rr * 0.75 + j * rr * 0.5)], _osc(piel, 0.95), rr * 0.3)
            F.ellipse(hand, rr, rr * 0.95, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)
        elif sd == lado and uva > 0.01:                                                              # la uva a la boca
            q = ease(uva)
            hand = (hx + sd * lerp(r * 1.2, r * 0.42, q), lerp(sh + r * 1.6, hy + r * 0.78, q))
            el = (hx + sd * r * 1.75, lerp(sh + r * 1.5, sh + r * 0.9, q))
            F.line([s0, el, hand], _osc(VESTIDO, 0.88), r * 0.38)
            F.ellipse(hand, r * 0.2, r * 0.22, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)
            if q < 0.93: globals()["uva"](F, (hand[0] - sd * r * 0.05, hand[1] - r * 0.24), r * 0.15)
        else:                                                                                         # manos juntas delante
            hand = (hx + sd * r * 0.35, sh + r * 1.75)
            F.line([s0, (hx + sd * r * 1.55, sh + r * 1.2), hand], _osc(VESTIDO, 0.88), r * 0.38)
            F.ellipse(hand, r * 0.22, r * 0.24, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)

# ---------- el perrito ----------
def perrito(F, cx, cy, s=1.0, t=0.0, f=1, tiembla=0.0, orejas=0.0):
    """Toby sentado, blanco con manchas, mirando hacia f (+1 derecha); tiembla 0-1; orejas 0-1: gachas"""
    cx += math.sin(t * 60) * 4 * s * tiembla
    bl, mn = (250, 248, 242), (100, 72, 54)
    F.ellipse((cx, cy), 54 * s, 44 * s, fill=bl, outline=(150, 140, 130), w=3 * s)                     # cuerpo sentado
    F.ellipse((cx - f * 14 * s, cy - 10 * s), 20 * s, 16 * s, fill=mn)
    F.line([(cx - f * 48 * s, cy + 20 * s), (cx - f * 74 * s, cy + 30 * s)], bl, 10 * s)               # cola entre las patas
    for k in (-1, 1): F.ellipse((cx + f * 20 * s + k * 14 * s, cy + 40 * s), 12 * s, 8 * s, fill=bl, outline=(150, 140, 130), w=2 * s)
    hx, hy = cx + f * 34 * s, cy - 50 * s
    F.ellipse((hx, hy), 36 * s, 32 * s, fill=bl, outline=(150, 140, 130), w=3 * s)
    F.ellipse((hx + f * 26 * s, hy + 10 * s), 16 * s, 12 * s, fill=bl, outline=(150, 140, 130), w=2 * s)  # hocico
    F.circle((hx + f * 40 * s, hy + 6 * s), 6 * s, fill=(20, 16, 16))
    F.ellipse((hx - f * 10 * s, hy - 4 * s), 14 * s, 12 * s, fill=mn)
    F.circle((hx + f * 12 * s, hy - 6 * s), 6 * s, fill=(20, 16, 16))
    F.circle((hx + f * 14 * s, hy - 8 * s), 2 * s, fill=(255, 255, 255))
    oy = lerp(-30, 4, orejas)
    F.ellipse((hx - f * 18 * s, hy + oy * s), 11 * s, 22 * s, fill=mn)

# ---------- el comedor ----------
def _nieve(F, x0, y0, x1, y1, t, n=40, seed=2, s=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        sp = rnd.uniform(60, 120); x = rnd.uniform(x0, x1) + math.sin(t * 1.5 + i) * 12
        y = y0 + (rnd.uniform(0, y1 - y0) + t * sp) % (y1 - y0)
        F.circle((x, y), rnd.uniform(3, 7) * s, fill=(255, 255, 255))

def _fuegos(F, t, k, x0, y0, x1, y1):
    for j, (fx, fy, col) in enumerate(((x0 + 60, y0 + 90, (255, 120, 160)), (x1 - 60, y0 + 150, (140, 220, 255)), ((x0 + x1) / 2, y0 + 60, (255, 220, 90)))):
        q = (t * 0.7 + j * 0.33) % 1
        for i in range(12):
            ang = i * math.pi / 6; x = fx + math.cos(ang) * 70 * q; y = fy + math.sin(ang) * 70 * q + 20 * q * q
            if x0 < x < x1 and y0 < y < y1: F.circle((x, y), 5 * (1 - q) + 1, fill=_mix(NOCHE, col, k * (1 - q * 0.6)))

def comedor_dos(t, cam, a=None, b=None, pa=PA, pb=PB, r=MR, perro=None, fuegos=0.0, lamp=1.0, vaho=1.0):
    """perro: dict(x, y, s, f, tiembla, orejas, detras) o None. detras=True: se dibuja detrás de A (se asoma)"""
    F = Frame(gradient(PARED, _osc(PARED, 0.92)), cam)
    F.rect(-2000, -2000, 3000, FLOOR, fill=PARED)
    for k in range(-20, 30): F.line([(k * 90, -2000), (k * 90, FLOOR)], _osc(PARED, 0.95), 18)            # papel de rayas
    F.rect(-2000, 1100, 3000, FLOOR, fill=_osc(PARED, 0.88))
    F.rect(-2000, 1090, 3000, 1110, fill=MARCO)
    F.rect(-2000, FLOOR - 36, 3000, FLOOR, fill=ZOCALO)
    F.rect(-2000, FLOOR, 3000, 4000, fill=PISO)
    for j in range(8): F.line([(-2000, FLOOR + 60 + j * 80), (3000, FLOOR + 60 + j * 80)], _osc(PISO, 0.86), 4)
    # ventana del fondo: noche con nieve y el vidrio empañado por los bordes
    F.rect(WX0, WY0, WX1, WY1, fill=NOCHE)
    for i in range(6): F.rect(WX0 + i * 38, WY1 - 60 - (i * 37 % 80), WX0 + i * 38 + 30, WY1, fill=(26, 34, 70))
    _fuegos(F, t, fuegos, WX0, WY0, WX1, WY1)
    _nieve(F, WX0 + 6, WY0, WX1 - 6, WY1, t, n=18, seed=4, s=0.8)
    if vaho > 0:
        for i in range(22):                                                                          # vaho blanco en los bordes
            ang = i / 22 * 2 * math.pi
            x = (WX0 + WX1) / 2 + math.cos(ang) * (WX1 - WX0) * 0.5; y = (WY0 + WY1) / 2 + math.sin(ang) * (WY1 - WY0) * 0.5
            F.circle((min(max(x, WX0 + 30), WX1 - 30), min(max(y, WY0 + 30), WY1 - 30)), 46, fill=_mix(NOCHE, (230, 236, 246), 0.55 * vaho))
    F.rect(WX0 - 14, WY0 - 14, WX1 + 14, WY1 + 14, outline=MARCO, w=16)
    F.line([((WX0 + WX1) / 2, WY0), ((WX0 + WX1) / 2, WY1)], MARCO, 10)
    F.rect(WX0 - 30, WY1 + 6, WX1 + 30, WY1 + 26, fill=MARCO)
    # la puerta de la calle, abierta: noche, nieve y la luz del porche
    F.rect(DX0, DY0, DX1, FLOOR, fill=NOCHE)
    F.rect(DX0, FLOOR - 120, DX1, FLOOR, fill=(226, 234, 246))                                          # nieve del porche
    for i in range(5): F.poly([(DX0 + 40 + i * 70, FLOOR - 120), (DX0 + 75 + i * 70, FLOOR - 300 - (i % 2) * 80), (DX0 + 110 + i * 70, FLOOR - 120)], fill=(24, 60, 56))
    _nieve(F, DX0, DY0, DX1, FLOOR - 40, t, n=40, seed=9)
    F.rect(DX0 - 24, DY0 - 24, DX1 + 24, DY0, fill=MARCO)
    for x in (DX0 - 24, DX1): F.rect(x, DY0 - 24, x + 24, FLOOR, fill=MARCO)
    F.poly([(DX1 + 24, DY0 - 10), (DX1 + 150, DY0 - 80), (DX1 + 150, FLOOR + 60), (DX1 + 24, FLOOR)], fill=(150, 60, 50), outline=(90, 36, 30), w=5)  # la hoja abierta
    F.circle((DX1 + 120, 960), 12, fill=(230, 200, 90))
    # guirnalda, letrero y lámpara
    luces(F, [(-120, 360), (200, 420), (540, 390), (880, 420), (1200, 360)], t, r=13)
    F.rect(680, 290, 990, 366, fill=(200, 40, 60), outline=(120, 20, 30), w=4)
    F.text((835, 328), tr("¡FELIZ AÑO!"), 50, (255, 236, 150))
    F.line([(540, -400), (540, 110)], (60, 50, 44), 6)
    F.poly([(470, 180), (610, 180), (576, 110), (504, 110)], fill=(250, 236, 200), outline=(140, 110, 70), w=4)
    F.ellipse((540, 184), 44, 12, fill=_mix((140, 110, 70), (255, 250, 210), lamp))
    # la silla de A (detrás de ella)
    F.rect(pa[0] - 150, 980, pa[0] + 150, 1000, fill=(120, 72, 44))
    for x in (pa[0] - 150, pa[0] + 130): F.rect(x, 980, x + 20, FLOOR, fill=(120, 72, 44))
    # el perro detrás de A
    if perro and perro.get("detras"): perrito(F, perro["x"], perro["y"], perro.get("s", 1.0), t, perro.get("f", 1), perro.get("tiembla", 0), perro.get("orejas", 0))
    if a is not None: abuela_pie(F, pa, r, t, lado=1, **a)
    if b is not None: abuela_pie(F, pb, r, t, lado=-1, **b)
    # la mesita: mantel hasta el suelo, uvas, velas, copas
    F.rect(TX0, TY, TX1, FLOOR, fill=MANTEL, outline=(190, 186, 176), w=4)
    F.rect(TX0, TY + 30, TX1, TY + 90, fill=(200, 40, 60))
    for i in range(5): F.arc(((TX0 + TX1) / 2, FLOOR + 10), 40 + i * 30, 200, 340, (220, 216, 206), 3)
    frutero(F, ((TX0 + TX1) / 2, TY - 10), 0.6, n=10)
    for x in (TX0 + 30, TX1 - 30):                                                                   # velas
        F.rect(x - 9, TY - 80, x + 9, TY, fill=(250, 246, 230))
        fl = 1 + 0.15 * math.sin(t * 17 + x)
        F.ellipse((x, TY - 96), 8, 16 * fl, fill=(255, 200, 80)); F.ellipse((x, TY - 92), 4, 8 * fl, fill=(255, 250, 220))
    if perro and not perro.get("detras"): perrito(F, perro["x"], perro["y"], perro.get("s", 1.0), t, perro.get("f", 1), perro.get("tiembla", 0), perro.get("orejas", 0))
    return F

def luz(img, F, amb=0.8, lamp=1.0):
    L_ = [(*_scr(F, 540, 480), 1100 * F.z, 0.7 * lamp, CALIDO), (*_scr(F, (TX0 + TX1) / 2, TY - 100), 420 * F.z, 0.35, (255, 200, 120))]
    return _luces_multi(img, L_, amb=amb)

def letras(img, F, pa=PA, pb=PB, r=MR, s=1.0):
    """A y B junto a la cabeza; si no caben al lado (plano cerrado), encima de la cabeza"""
    for L, c, sd, col in (("A", pa, -1, AZUL_A), ("B", pb, 1, ROJO_B)):
        x, y = _scr(F, c[0] + sd * r * 2.05, c[1] - r * 0.3)
        if 30 <= x <= 1050: letra_ab(img, L, min(max(x, 76), 1004), y, s, col)
        else:
            x, y = _scr(F, c[0], c[1] - r * 2.05)
            letra_ab(img, L, min(max(x, 70), 1010), y, s, col)
    return img

# ---------- escenas ----------
NORMAL = dict(sonrisa=0.6)
BAJO_MESA = dict(x=TX0 + 20, y=FLOOR - 50, s=0.9, f=1, tiembla=1.0, orejas=1.0)   # asomado bajo el mantel, mirando a B
ESCONDIDO = dict(x=PA[0] - 150, y=FLOOR - 52, s=1.05, f=1, tiembla=1.0, orejas=1.0)  # pegado a los pies de A, temblando

def dos(t, D, fi):
    """primer fotograma: las dos abuelas iguales, con el mismo chal y A / B. Pistas visibles: B con nieve encima y los
    lentes brillando, limpísimos; Toby escondido bajo el mantel, temblando y mirando a B"""
    k = ease(seg(t, 0, D))
    MIRA = dict(sonrisa=0.0, mira=(0.0, 0.3))
    F = comedor_dos(t, dict(x=540, y=lerp(960, 940, k), z=lerp(1.0, 1.04, k)), a=dict(MIRA),
                    b=dict(MIRA, nieve=1.0, lentes_brillo=1.0), perro=BAJO_MESA)
    img = luz(F.finish(), F, amb=0.8)
    def ov(im):                                                  # A / B encima del "punch" de zoom del corte (no se recortan)
        letras(im, F, s=ease_back(seg(t, 0.0, 0.25)) if t > 0.01 else 1.0)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((380, 1770, 700, 1880), 28, fill=(0, 0, 0))
        d.text((540, 1825), "00:00", font=font(84), fill=ROJO, anchor="mm")
        return im
    return img, dict(grain=4, overlay=ov, tint=((255, 0, 30), 0.04), flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def lentes(t, D, fi):
    """pista 1: la cámara se acerca a B: nieve en el chal, la ventana empañada… y sus lentes limpísimos"""
    k = ease(seg(t, 0.1, D * 0.6))
    F = comedor_dos(t, dict(x=lerp(540, 800, k), y=lerp(950, 760, k), z=lerp(1.0, 2.0, k)), a=NORMAL,
                    b=dict(NORMAL, nieve=1.0, lentes_brillo=lerp(0.6, 1.3, k)), perro=BAJO_MESA)
    img = luz(F.finish(), F)
    if k < 0.3: letras(img, F)
    p = ease_back(seg(t, D * 0.45, D * 0.62))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), tr("NI SE EMPAÑAN"), p, col=AMAR, fs=104)
        if p > 0.5:
            bx, by = _scr(F, PB[0], PB[1] + MR * 0.04)
            xx = bx - MR * F.z * 0.62 - 20 - 10 * math.sin(t * 8)
            d.polygon([(xx - 70, by - 40), (xx - 70, by + 40), (xx, by)], fill=AMAR, outline=(0, 0, 0))
        return im
    return img, dict(grain=4, overlay=ov)

def uvas(t, D, fi):
    """pista 2: las campanadas: A se lleva cada uva a la boca y mastica; B se las traga enteras, una tras otra"""
    campana = int(seg(t, 0.1, D * 0.95) * 11.99) + 1
    ph = (t * 2.2) % 1                                                                           # una uva cada ~0,45 s
    ua = seg(ph, 0.0, 0.45) if ph < 0.5 else 1 - seg(ph, 0.5, 0.8)
    ub = seg(ph, 0.0, 0.3) if ph < 0.35 else 1 - seg(ph, 0.35, 0.6)
    k = ease(seg(t, 0, D))
    F = comedor_dos(t, dict(x=540, y=lerp(930, 900, k), z=lerp(1.06, 1.14, k)),
                    a=dict(NORMAL, uva=ua, mastica=1.0 if t > 0.5 else 0.0, habla=0.6 if ua < 0.5 and t > 0.5 else 0.0),
                    b=dict(uva=ub, traga=seg(ub, 0.7, 1.0) * (1 if t > D * 0.35 else 0.4), ojos_vivos=False, mira=(0.0, -0.4)),
                    perro=BAJO_MESA)
    img = luz(F.finish(), F)
    letras(img, F)
    pb_ = ease_back(seg(t, D * 0.55, D * 0.7))
    def ov(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((340, 40, 740, 160), 30, fill=(0, 0, 0))
        d.text((540, 100), f"{campana} / 12", font=font(84), fill=AMAR, anchor="mm")
        ax, ay = _scr(F, PA[0], PA[1] - MR * 2.0); bx, by = _scr(F, PB[0], PB[1] - MR * 2.0)
        if t > 0.5: bocadillo(d, ax, ay, tr("ÑAM, ÑAM"), min(1.0, seg(t, 0.5, 0.8)), fs=54)
        bocadillo(d, bx, by, tr("¡GLUP!"), pb_, fs=60)
        _pop(d, (540, 1480), tr("SIN MASTICAR"), pb_, col=ROJO, fs=96)
        return im
    return img, dict(grain=4, overlay=ov)

def perro(t, D, fi):
    """pista 3: Toby sale de debajo de la mesa, mira a B, tiembla y corre a esconderse detrás de A"""
    q = ease(seg(t, D * 0.25, D * 0.55))
    px = lerp(TX0 + 20, ESCONDIDO["x"], q)
    pr = dict(ESCONDIDO, x=px, s=lerp(0.9, 1.05, q))
    k = ease(seg(t, 0, D))
    F = comedor_dos(t, dict(x=lerp(520, 500, k), y=lerp(1000, 1030, k), z=lerp(1.05, 1.16, k)), a=dict(NORMAL, mira=(0.6, 0.6)),
                    b=dict(NORMAL, mira=(-0.8, 0.8), ancha=0.25 * seg(t, D * 0.6, D)), perro=pr)
    img = luz(F.finish(), F)
    letras(img, F)
    p = ease_back(seg(t, D * 0.5, D * 0.68))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 1500), tr("SE ESCONDE DE B"), p, col=AMAR, fs=96)
        if p > 0.5:
            sx, sy = _scr(F, px + 30, FLOOR - 110)
            yy = sy - 60 + 10 * math.sin(t * 8)
            d.polygon([(sx - 34, yy - 50), (sx + 34, yy - 50), (sx, yy)], fill=AMAR, outline=(0, 0, 0))
        return im
    return img, dict(grain=5, overlay=ov)

def ven(t, D, fi):
    """el pico: las dos te estiran la mano a la vez, hacia la silla de en medio: 'Siéntate conmigo'"""
    k = ease(seg(t, 0, D)); al = ease(seg(t, D * 0.1, D * 0.45))
    h = 1.0 if D * 0.5 < t < D * 0.85 else 0.0
    F = comedor_dos(t, dict(x=540, y=lerp(940, 900, k), z=lerp(1.1, 1.22, k)),
                    a=dict(NORMAL, alcanza=al, habla=h, mira=(0.5, 0.4)),
                    b=dict(NORMAL, alcanza=al, habla=h, mira=(-0.5, 0.4), lentes_brillo=0.6), perro=ESCONDIDO)
    img = luz(F.finish(), F)
    letras(img, F)
    return img, dict(grain=5, tint=((255, 0, 30), 0.03 + 0.04 * k))

def luzesc(t, D, fi):
    """la guirnalda parpadea, fuegos en la ventana; las dos con la misma sonrisa, cada vez más ancha; la cámara se
    acerca de golpe. 'SOLO UNA ES LA ABUELA'"""
    k = ease(seg(t, D * 0.45, D * 0.75))
    fl = 0.5 if (int(t * 9) % 4 == 0 and t > 0.4) else 1.0
    an = lerp(0.0, 0.6, seg(t, D * 0.4, D * 0.9))
    F = comedor_dos(t, dict(x=540, y=lerp(900, 870, k), z=lerp(1.1, 1.3, k)),
                    a=dict(alcanza=1.0, ancha=an, mira=(0.3, 0.6)),
                    b=dict(alcanza=1.0, ancha=an, mira=(-0.3, 0.6)), perro=ESCONDIDO,
                    fuegos=1.0, lamp=fl)
    img = luz(F.finish(), F, amb=0.8 if fl == 1.0 else 0.55, lamp=fl)
    letras(img, F)
    p = ease_back(seg(t, 0.1, 0.4))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 1500), tr("SOLO UNA ES LA ABUELA"), p, col=ROJO, fs=84)
        return im
    sh = 1.0 if abs(t - D * 0.5) < 0.08 else 0.0
    return img, dict(grain=6, overlay=ov, tint=((255, 0, 30), 0.05 + 0.06 * k), flash=((255, 255, 255), 0.25 * sh))

def _fondo_final(t):
    F = comedor_dos(t, dict(x=540, y=870, z=1.12), a=dict(alcanza=1.0, ancha=0.35, mira=(0.3, 0.6)),
                    b=dict(alcanza=1.0, ancha=0.35, mira=(-0.3, 0.6)), perro=ESCONDIDO, fuegos=1.0)
    return luz(F.finish(), F)

def TARJETA(t, D, fi):
    import importlib, os
    g = importlib.import_module("guion" + os.environ.get("EP", "doble2"))
    return tarjeta_doble(t, D, fi, _fondo_final(t), g.ELECCION[0], getattr(g, "ANTERIOR", None))

def final(t, D, fi):
    return _fondo_final(t), dict(grain=6)

ESCENA_FN = dict(dos=dos, lentes=lentes, uvas=uvas, perro=perro, ven=ven, luz=luzesc, final=final)
PAUSA = dict(dos=0.2, lentes=0.2, uvas=0.25, perro=0.25, ven=0.25, luz=0.5, final=1.0)
