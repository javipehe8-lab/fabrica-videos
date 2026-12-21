"""Si oyes esto a las 3AM — 58: "Santa llama dos veces". A las ocho mamá te pagó una videollamada con Santa (amable, ojos
que brillan, en su taller). Al colgar te dijo: "Santa nunca llama dos veces". A las tres Santa vuelve a llamar: barba
torcida (se le ve el elástico y la piel gris de debajo), no parpadea, y detrás hay nieve y una chimenea: está en un techo.
"¿Cuál ventana es la tuya?". No le dices nada, pero tu cámara sigue encendida: en el cuadrito se ve tu cama y tu ventana,
la de la estrella de luces. Sonríe, cuelga, y algo camina sobre tu techo. Al final, su cara cabeza abajo en tu ventana.
Piezas nuevas reutilizables: cara_santa2 (Papá Noel de frente con traje; brillo, habla, sonrisa ancha y barba torcida con
elástico), feed_techo (la imagen de su videollamada: de noche en un tejado nevado con chimenea y luces del barrio),
feed_taller (la videollamada amable de las 8: el taller con estantes de juguetes y luces cálidas), cara_nino (tú de
frente, en pijama, iluminado por el celular), tu_cuarto (tu cama y tu ventana con la estrella de luces, vista desde los
pies de la cama), pip (pega una imagen en el cuadrito de la videollamada) y ui_llamada (barra de llamada y botones)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas3am1 import reloj_3am
from escenas3am40 import _pop, _mix
from escenas3am41 import luces, SROJO, BLANCO, PIEL_S
from escenas3am50 import _bokeh_luces, GRISP
from escenas3am51 import _luces_multi, nieve
from escenas3am52 import cara_mama

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
VERDE = (70, 210, 110)
CALIDO = (255, 200, 140)
LUNA = (150, 175, 255)
PANT = (170, 200, 255)             # la luz de la pantalla
PIEL_N = (238, 210, 186)
PELO_N = (70, 46, 30)
PIJ = (70, 96, 170)
COBIJA = (150, 50, 60)
PARED = (40, 42, 66)
ESTRELLA = (255, 214, 90)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- Papá Noel ----------
def cara_santa2(F, c, r, t, brillo=False, sonrisa=0.0, ancha=0.0, habla=0.0, torcida=0.0, gris=0.0, mira=(0.0, 0.0),
                cuerpo=True, parpadea=False, saluda=0.0):
    """Papá Noel de frente, con el traje. brillo: ojos amables con brillo (el de las 8); si no, ojos redondos y fijos.
    ancha 0-1: sonrisa demasiado ancha con dientes; habla: la boca se mueve; torcida 0-1: la barba postiza se le corre a
    un lado y deja ver el elástico y la piel gris de la barbilla; saluda: guante que saluda"""
    hx, hy = c
    piel = _mix(PIEL_S, (190, 192, 196), gris)
    if cuerpo:
        F.ellipse((hx, hy + r * 2.25), r * 1.9, r * 1.1, fill=SROJO)                                   # traje
        F.ellipse((hx, hy + r * 2.25), r * 1.9, r * 1.1, outline=_osc(SROJO, 0.6), w=r * 0.02)
        F.rect(hx - r * 0.16, hy + r * 1.3, hx + r * 0.16, hy + r * 3.4, fill=BLANCO)                   # ribete del centro
        for k in range(2): F.circle((hx, hy + r * (1.95 + k * 0.45)), r * 0.06, fill=(30, 26, 26))
        if saluda > 0:
            w = math.sin(t * 5) * 0.35 * saluda
            gx, gy = hx + r * 1.45 + math.sin(w) * r * 0.3, hy + r * 0.9 - abs(math.cos(w)) * r * 0.1
            F.line([(hx + r * 1.3, hy + r * 2.2), (gx, gy + r * 0.3)], SROJO, r * 0.36)
            F.ellipse((gx, gy + r * 0.38), r * 0.26, r * 0.1, fill=BLANCO)
            F.ellipse((gx, gy), r * 0.24, r * 0.3, fill=BLANCO)
            F.ellipse((gx - r * 0.24, gy + r * 0.02), r * 0.08, r * 0.14, fill=BLANCO)
    F.ellipse((hx, hy), r * 0.8, r * 0.88, fill=piel)                                                   # cara
    # la barbilla de verdad, debajo de la barba (gris, sin vida): solo se ve cuando la barba se corre
    F.ellipse((hx, hy + r * 0.72), r * 0.62, r * 0.5, fill=_mix(piel, (150, 154, 160), 0.55 + 0.3 * torcida))
    for s_ in (-1, 1): F.circle((hx + s_ * r * 0.44, hy + r * 0.24), r * 0.17, fill=_mix((228, 140, 140), piel, 0.3 + 0.5 * gris))
    # gorro
    F.poly([(hx - r * 0.92, hy - r * 0.5), (hx - r * 0.2, hy - r * 1.55), (hx + r * 0.55, hy - r * 1.75), (hx + r * 1.15, hy - r * 1.2),
            (hx + r * 0.92, hy - r * 0.5)], fill=SROJO)
    F.poly([(hx + r * 0.55, hy - r * 1.75), (hx + r * 1.15, hy - r * 1.2), (hx + r * 1.25, hy - r * 0.95), (hx + r * 0.9, hy - r * 1.35)],
           fill=_osc(SROJO, 0.7))
    F.circle((hx + r * 1.22, hy - r * 0.92), r * 0.22, fill=BLANCO)
    F.ellipse((hx, hy - r * 0.56), r * 1.02, r * 0.26, fill=BLANCO)
    # ojos y cejas
    blink = parpadea and (t % 2.6) < 0.12
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.3, hy - r * 0.08
        F.line([(ex - r * 0.18, ey - r * 0.22 + (r * 0.04 if brillo else 0)), (ex + r * 0.18, ey - r * 0.24)], BLANCO, r * 0.11)
        if brillo:
            if blink:
                F.line([(ex - r * 0.12, ey), (ex + r * 0.12, ey)], (70, 44, 30), r * 0.035)
            else:
                F.ellipse((ex, ey), r * 0.13, r * 0.09, fill=(250, 250, 250))
                F.circle((ex, ey), r * 0.075, fill=(70, 44, 30)); F.circle((ex - r * 0.025, ey - r * 0.03), r * 0.03, fill=(255, 255, 255))
        else:
            F.ellipse((ex, ey + r * 0.06), r * 0.2, r * 0.19, fill=_mix(piel, (60, 40, 50), 0.45))     # ojeras
            F.ellipse((ex, ey), r * 0.17, r * 0.16, fill=(226, 226, 218))
            F.circle((ex + mira[0] * r * 0.07, ey + r * 0.01 + mira[1] * r * 0.06), r * 0.05, fill=(6, 6, 8))
    F.circle((hx, hy + r * 0.12), r * 0.13, fill=_mix((226, 150, 140), piel, gris))                    # nariz
    # barba (postiza): se corre a la derecha y gira un poco
    dx, ang = torcida * r * 0.38, torcida * 0.32
    ca, sa = math.cos(ang), math.sin(ang)
    def B(px, py):                                                                                     # punto de la barba
        qx, qy = px * r, (py - 0.3) * r
        return (hx + dx + qx * ca - qy * sa, hy + r * 0.3 + qx * sa + qy * ca)
    for bx, by, rr in ((0, 0.78, 0.7), (-0.5, 0.55, 0.42), (0.5, 0.55, 0.42), (-0.3, 1.15, 0.45), (0.3, 1.15, 0.45), (0, 1.38, 0.38),
                       (-0.68, 0.3, 0.26), (0.68, 0.3, 0.26)):
        F.circle(B(bx, by), rr * r, fill=_mix(BLANCO, (214, 214, 220), 0.4 if by > 1 else 0.0))
    if torcida > 0.05:                                                                                 # el elástico
        F.line([(hx - r * 0.78, hy + r * 0.05), B(-0.86, 0.3)], (40, 34, 30), r * 0.03)
    # la boca (la de verdad, en la cara, no donde está la barba)
    my = hy + r * 0.52
    if ancha > 0.05:
        w_ = r * lerp(0.2, 0.56, ancha)
        op = 0.08 * habla * abs(math.sin(t * 13))
        F.poly([(hx - w_, my - r * 0.05 * ancha), (hx, my + r * (0.12 + 0.2 * ancha + op)), (hx + w_, my - r * 0.05 * ancha),
                (hx, my + r * 0.02)], fill=(30, 8, 10))
        for k in range(-4, 5):
            F.line([(hx + k * w_ / 5.5, my + r * 0.02), (hx + k * w_ / 5.5, my + r * 0.08 * ancha)], (232, 228, 214), r * 0.04)
    elif habla > 0.02:
        o = habla * (0.5 + 0.5 * math.sin(t * 15) * (0.6 + 0.4 * math.sin(t * 4.7)))
        F.ellipse((hx, my + r * 0.04), r * 0.16, r * (0.04 + 0.11 * o), fill=(90, 30, 40))
    elif brillo or sonrisa > 0:
        F.d.chord([*F.P(hx - r * 0.18, my - r * 0.1), *F.P(hx + r * 0.18, my + r * 0.14)], 0, 180, fill=(140, 50, 56))
    for s_ in (-1, 1):                                                                                 # bigote (va con la barba)
        F.ellipse(B(s_ * 0.2, 0.34), r * 0.26, r * 0.11, fill=BLANCO)

# ---------- su videollamada ----------
def feed_techo(t, cam=None, hc=(520, 1090), r=240, **kw):
    """lo que enseña su cámara a las tres: noche, tejado nevado, chimenea, luces del barrio abajo y nieve que cae"""
    cam = cam or dict(x=540, y=960, z=1.0)
    F = Frame(gradient((8, 10, 30), (34, 40, 76)), cam)
    F.circle((180, 420), 70, fill=(220, 224, 240)); F.circle((205, 405), 62, fill=(14, 18, 44))          # luna
    rnd = np.random.default_rng(4)
    for i in range(30): F.circle((rnd.uniform(-200, 1300), rnd.uniform(150, 900)), rnd.uniform(2, 4), fill=(200, 206, 240))
    for i, (cx, w_) in enumerate(((60, 220), (480, 170), (900, 240), (1300, 200))):                    # casas de abajo
        F.rect(cx - w_, 1380, cx + w_, 2000, fill=(18, 20, 40))
        F.poly([(cx - w_ - 30, 1380), (cx, 1260), (cx + w_ + 30, 1380)], fill=(14, 16, 32))
        F.rect(cx - 40, 1450, cx + 10, 1520, fill=(255, 214, 140))
        luces(F, [(cx - w_ - 20, 1385), (cx, 1270), (cx + w_ + 20, 1385)], t + i, r=7)
    F.rect(860, 900, 1010, 1520, fill=(96, 50, 44)); F.rect(840, 880, 1030, 940, fill=(80, 40, 36))    # chimenea
    for j in range(6):
        for k in range(2): F.rect(860 + k * 75 + (j % 2) * 37, 960 + j * 90, 860 + k * 75 + (j % 2) * 37 + 70, 1040 + j * 90, outline=(70, 36, 32), w=4)
    F.ellipse((935, 880), 110, 26, fill=(236, 240, 252))
    cara_santa2(F, hc, r, t, **kw)
    F.poly([(-400, 1700), (1500, 1520), (1500, 2600), (-400, 2600)], fill=(40, 30, 40))                  # el tejado, delante
    for k in range(-4, 12): F.line([(k * 130 - 300, 1690 - k * 12), (k * 130 - 250, 2600)], (30, 22, 30), 6)
    F.poly([(-400, 1700), (1500, 1520), (1500, 1580), (-400, 1770)], fill=(226, 232, 248))               # nieve del borde
    nieve(F, -200, 0, 1300, 1900, t, n=70)
    img = F.finish()
    hx, hy = _scr(F, *hc)
    return _luces_multi(img, [(hx, hy + 60 * F.z, 640 * F.z, 1.0, PANT), (*_scr(F, 180, 420), 300 * F.z, 0.6, LUNA)], amb=0.55)

def feed_taller(t, habla=0.0, saluda=0.0):
    """la llamada de las ocho: Santa amable en su taller (estantes con juguetes, luces cálidas)"""
    F = Frame(_bokeh_luces("calido"), dict(x=540, y=960, z=1.0))
    for y in (760, 1120):                                                                              # estantes
        F.rect(-50, y, 1130, y + 30, fill=(110, 70, 40))
        for i in range(7):
            x = 40 + i * 160; c = [(220, 60, 60), (60, 160, 90), (70, 120, 220), (240, 190, 60)][i % 4]
            if i % 2: F.rect(x - 40, y - 90, x + 40, y, fill=c); F.rect(x - 40, y - 55, x + 40, y - 40, fill=(250, 230, 120))
            else: F.circle((x, y - 45), 45, fill=c)
    cara_santa2(F, (540, 1060), 245, t, brillo=True, habla=habla, sonrisa=1.0, parpadea=True, saluda=saluda)
    img = F.finish()
    return _luces_multi(img, [(540, 1000, 800, 1.0, CALIDO)], amb=0.72)

# ---------- tú ----------
def cara_nino(F, c, r, t, miedo=0.5, mira=(0.0, 0.0), sonrisa=0.0, luz=1.0, cuerpo=True):
    """tú de frente, en pijama, pelo revuelto; miedo 0-1: ojos y boca abiertos; luz: azul de la pantalla"""
    hx, hy = c
    piel = _mix(PIEL_N, PANT, 0.35 * luz)
    if cuerpo:
        F.ellipse((hx, hy + r * 2.0), r * 1.6, r * 1.0, fill=_mix(PIJ, PANT, 0.2 * luz))
        for k in range(-3, 4): F.circle((hx + k * r * 0.42, hy + r * 1.7 + (k % 2) * r * 0.25), r * 0.07, fill=_osc(PIJ, 1.5))
        F.rect(hx - r * 0.25, hy + r * 0.7, hx + r * 0.25, hy + r * 1.1, fill=_osc(piel, 0.86))
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.86, hy + r * 0.05), r * 0.14, r * 0.2, fill=_osc(piel, 0.9))
    F.ellipse((hx, hy), r * 0.86, r * 0.92, fill=piel)
    for i in range(7):                                                                                 # pelo revuelto
        a = math.pi * (1.1 + i * 0.13)
        F.circle((hx + math.cos(a) * r * 0.62, hy - r * 0.38 + math.sin(a) * r * 0.5), r * 0.36, fill=PELO_N)
    up = clamp(miedo)
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.06
        F.line([(hx + s_ * r * 0.14, ey - r * lerp(0.22, 0.34, up)), (hx + s_ * r * 0.5, ey - r * lerp(0.26, 0.3, up))], PELO_N, r * 0.07)
        F.ellipse((ex, ey), r * 0.15, r * lerp(0.1, 0.18, up), fill=(250, 250, 255))
        F.circle((ex + mira[0] * r * 0.06, ey + mira[1] * r * 0.05), r * lerp(0.08, 0.06, up), fill=(20, 16, 14))
        F.circle((ex + mira[0] * r * 0.06 - r * 0.025, ey - r * 0.03), r * 0.025, fill=(255, 255, 255))
    F.line([(hx, hy + r * 0.2), (hx - r * 0.05, hy + r * 0.38), (hx + r * 0.04, hy + r * 0.4)], _osc(piel, 0.75), r * 0.04)
    my = hy + r * 0.6
    if sonrisa > 0:
        F.d.chord([*F.P(hx - r * 0.24, my - r * 0.12), *F.P(hx + r * 0.24, my + r * 0.16)], 0, 180, fill=(140, 50, 56))
    else:
        F.ellipse((hx, my), r * 0.1, r * (0.04 + 0.12 * up), fill=(50, 16, 22))

# ---------- tu cuarto (visto desde los pies de la cama) ----------
WIN = (600, 420, 1000, 1000)
def estrella_luces(F, cx, cy, R, t, on=1.0):
    pts = []
    for i in range(11):
        a = -math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else R * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    F.line(pts, (40, 34, 20), 4)
    n = 20
    lit = []
    for i in range(n):
        q = i / n * 10; j = int(q); f = q - j
        x, y = lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f)
        o = on * (0.75 + 0.25 * math.sin(t * 3 + i)) if i / n < on or on >= 1 else 0.0
        F.circle((x, y), 11, fill=_mix((60, 50, 30), ESTRELLA, o))
        if o > 0.3: lit.append((x, y))
    return lit

def tu_cuarto(t, cam, tu=True, miedo=0.6, estrella=1.0, polvo=0.0, telefono=True, mira=(0.0, 0.0), fuera=None):
    """tu cuarto a oscuras: tú sentado en la cama con el celular (iluminándote), detrás la ventana con la estrella de
    luces y la nieve. fuera: función(F) que dibuja algo en la ventana. polvo: nieve que cae del techo"""
    F = Frame(gradient((30, 32, 56), (12, 12, 22)), cam)
    x0, y0, x1, y1 = WIN
    F.rect(x0, y0, x1, y1, fill=(16, 22, 52))                                                          # la noche
    F.rect(x0, y1 - 90, x1, y1, fill=(150, 160, 196))
    nieve(F, x0, y0, x1, y1, t, n=18)
    if fuera: fuera(F)
    F.rect(-1400, -1400, 2500, y0, fill=PARED); F.rect(-1400, y0, x0, 3000, fill=PARED); F.rect(x1, y0, 2500, 3000, fill=PARED)
    F.rect(x0 - 24, y0 - 24, x1 + 24, y1 + 24, outline=(90, 70, 56), w=24)
    F.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], (90, 70, 56), 14); F.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], (90, 70, 56), 14)
    lit = estrella_luces(F, (x0 + x1) / 2, (y0 + y1) / 2 - 10, 230, t, on=estrella)
    F.rect(-1400, 1280, 2500, 3000, fill=(30, 26, 36))                                                  # el suelo
    F.rect(60, 900, 360, 1200, fill=(60, 64, 90)); F.text((210, 1050), "★", 120, (200, 190, 120))     # póster
    F.rect(-300, 1180, 1400, 1300, fill=(230, 226, 236))                                                 # la cabecera / almohada
    F.ellipse((300, 1220), 260, 90, fill=(240, 238, 246))
    if tu:
        cara_nino(F, (300, 1180), 150, t, miedo=miedo, mira=mira)
    F.poly([(-400, 1500), (1500, 1450), (1500, 3000), (-400, 3000)], fill=COBIJA)                          # cobija
    for k in range(6): F.line([(k * 240 - 260, 1500), (k * 240 - 100, 3000)], _osc(COBIJA, 0.8), 12)
    if tu and telefono:                                                                                # el celular, de espaldas
        F.ellipse((240, 1470), 54, 40, fill=_mix(PIEL_N, PANT, 0.3)); F.ellipse((360, 1470), 54, 40, fill=_mix(PIEL_N, PANT, 0.3))
        F.rect(215, 1260, 385, 1500, fill=(24, 24, 30), outline=(70, 70, 80), w=5)
        F.circle((255, 1300), 16, fill=(10, 10, 14)); F.circle((255, 1300), 8, fill=(60, 220, 110) if int(t * 3) % 2 == 0 else (30, 90, 50))
    if polvo > 0:                                                                                      # nieve que cae del techo
        rnd = np.random.default_rng(12)
        for i in range(int(40 * polvo)):
            x = rnd.uniform(-100, 1180); y = -100 + ((rnd.uniform(0, 1500) + t * 260) % 1500)
            F.circle((x, y), rnd.uniform(3, 7), fill=(220, 226, 246))
    img = F.finish()
    L = [(*_scr(F, x, y), 120 * F.z, 0.8, ESTRELLA) for (x, y) in lit[::3]]
    if tu: L.append((*_scr(F, 300, 1200), 420 * F.z, 1.0, PANT))
    L.append((*_scr(F, 800, 700), 420 * F.z, 0.6, LUNA))
    return _luces_multi(img, L, amb=0.45), F

# ---------- la interfaz de la videollamada ----------
def pip(img, src, box, borde=(255, 255, 255), bw=6, rojo=0.0):
    """pega src (1080x1920) recortado al tamaño de box en la imagen, con esquinas redondeadas"""
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    sw, sh = src.size
    ar = w / h
    cw, ch = (sw, int(sw / ar)) if sw / sh < ar else (int(sh * ar), sh)
    cx0, cy0 = (sw - cw) // 2, max(0, int((sh - ch) * 0.42))
    sc = src.crop((cx0, cy0, cx0 + cw, cy0 + ch)).resize((w, h), Image.BILINEAR)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255)
    img.paste(sc, (x0, y0), m)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x1, y1), 26, outline=_mix(borde, ROJO, rojo), width=bw)
    return img

def _check(d, x, y, s, col):
    d.line([(x, y), (x + 10 * s, y + 10 * s), (x + 28 * s, y - 12 * s)], fill=col, width=int(6 * s))

def ui_llamada(img, t, hora="3:00 AM", col_hora=ROJO, entrante=False, historial=False, botones=True, y=660):
    d = ImageDraw.Draw(img)
    d.text((60, y), tr("Santa"), font=font(66), fill=(255, 255, 255), anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0))
    d.text((60, y + 70), hora, font=font(50), fill=col_hora, anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0))
    if historial:
        d.rounded_rectangle((44, y + 112, 330, y + 172), 22, fill=(30, 34, 44))
        _check(d, 64, y + 140, 0.9, VERDE)
        d.text((104, y + 142), tr("8:00 PM"), font=font(36), fill=(200, 230, 210), anchor="lm")
    if botones:
        if entrante:
            for x, col in ((330, (226, 46, 52)), (750, (50, 200, 90))):
                pr = 62 * (1 + (0.08 * math.sin(t * 9) if x == 750 else 0))
                d.ellipse((x - pr, 1800 - pr, x + pr, 1800 + pr), fill=col)
            d.line([(300, 1810), (315, 1795), (345, 1795), (360, 1810)], fill=(255, 255, 255), width=12)
            d.line([(720, 1795), (735, 1810), (765, 1810), (780, 1795)], fill=(255, 255, 255), width=12)
        else:
            d.ellipse((540 - 62, 1800 - 62, 540 + 62, 1800 + 62), fill=(226, 46, 52))
            d.line([(510, 1810), (525, 1795), (555, 1795), (570, 1810)], fill=(255, 255, 255), width=12)
    return img

def _vineta(img, k=0.5):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.clip(np.hypot((xx - w / 2) / (w * 0.62), (yy - h / 2) / (h * 0.6)), 0, 1)[..., None] ** 2
    a = np.asarray(img, np.float32)
    return Image.fromarray(np.clip(a * (1 - m * k), 0, 255).astype(np.uint8))

_TU = {}
def tu_pip(t):
    """lo que ve tu cámara: tú en la cama, la cara azul, y detrás la ventana con la estrella"""
    img, _ = tu_cuarto(t, dict(x=480, y=1050, z=1.15), telefono=False, miedo=0.8)
    return img

def casa_pip(t):
    """la llamada de las 8: tú y mamá en el sofá, sonriendo, con las luces del árbol"""
    F = Frame(_bokeh_luces("calido"), dict(x=540, y=1000, z=1.0))
    cara_mama(F, (330, 900), 200, t, ropa="pijama", sonrisa=1.0)
    cara_nino(F, (760, 1060), 170, t, miedo=0.0, sonrisa=1.0, luz=0.3)
    return _luces_multi(F.finish(), [(540, 1000, 900, 1.0, CALIDO)], amb=0.7)

# ---------- escenas ----------
def llama(t, D, fi):
    """primer fotograma: la videollamada entrante de las 3 a pantalla completa: Santa enorme en un tejado nevado, barba
    torcida, ojos fijos, sonrisa ancha. Arriba: 'Santa · 3:00 AM' y la de las 8:00 PM ya hecha. Abajo a la derecha, tú"""
    k = ease(seg(t, 0, D))
    img = feed_techo(t, dict(x=540, y=lerp(960, 990, k), z=lerp(1.0, 1.06, k)), ancha=0.55, torcida=0.5)
    img = pip(img, tu_pip(t), (770, 1110, 1030, 1470))
    img = ui_llamada(img, t, entrante=True, historial=True)
    return img, dict(grain=6, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def ocho(t, D, fi):
    """la llamada de las 8: Santa amable en su taller, saluda; tú y mamá en el cuadrito. Al final te avisa"""
    habla = seg(t, D * 0.42, D * 0.5) * (1 - seg(t, D * 0.95, D))
    img = feed_taller(t, habla=habla, saluda=1 - seg(t, D * 0.3, D * 0.45))
    img = pip(img, casa_pip(t), (740, 1100, 1030, 1480))
    img = ui_llamada(img, t, hora="8:00 PM", col_hora=VERDE)
    p = ease_back(seg(t, 0.05, 0.3))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 330), tr("A LAS 8:00 PM"), p, col=AMAR, fs=100)
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 180, 90), 0.08))

def barba(t, D, fi):
    """las 3: la cámara se acerca a su cara: la barba torcida, el elástico, la barbilla gris; los ojos no parpadean"""
    k = ease(seg(t, 0, D * 0.8))
    tor = lerp(0.5, 0.85, seg(t, D * 0.2, D * 0.6))
    cam = dict(x=lerp(540, 520, k), y=lerp(960, 1180, k), z=lerp(1.0, 1.7, k))
    img = feed_techo(t, cam, ancha=0.55, torcida=tor)
    F = Frame(gradient((0, 0, 0), (0, 0, 0)), cam)
    bx, by = _scr(F, 520 - 240 * 0.5, 1090 + 240 * 0.65)
    ex, ey = _scr(F, 520, 1090 - 240 * 0.08)
    p1 = ease_back(seg(t, D * 0.35, D * 0.5)); p2 = ease_back(seg(t, D * 0.7, D * 0.85))
    def ov(im):
        d = ImageDraw.Draw(im)
        if p1 > 0:
            rr = 170 * F.z * p1
            d.ellipse((bx - rr, by - rr * 0.8, bx + rr, by + rr * 0.8), outline=ROJO, width=10)
        if p2 > 0:
            rr = 240 * F.z * 0.62
            d.ellipse((ex - rr, ey - rr * 0.32, ex + rr, ey + rr * 0.32), outline=ROJO, width=int(10 * p2))
        return ui_llamada(im, t, botones=False)
    return img, dict(grain=7, overlay=ov)

def techo(t, D, fi):
    """se aleja: está agachado en un tejado, con la chimenea al lado y la nieve detrás. Habla"""
    k = ease(seg(t, 0, D))
    habla = seg(t, D * 0.25, D * 0.3)
    img = feed_techo(t, dict(x=560, y=lerp(1060, 1080, k), z=lerp(0.92, 1.05, k)), ancha=0.75, torcida=0.85, habla=habla, mira=(0.0, 0.4))
    img = pip(img, tu_pip(t), (770, 1110, 1030, 1470))
    return ui_llamada(img, t), dict(grain=7, tint=((120, 150, 255), 0.05))

def callas(t, D, fi):
    """tú en la cama con el celular delante, la cara azul; detrás, tu ventana con la estrella de luces. En el celular,
    el punto verde de la cámara: CÁMARA ENCENDIDA"""
    k = ease(seg(t, 0, D))
    img, F = tu_cuarto(t, dict(x=lerp(540, 420, k), y=lerp(1050, 1200, k), z=lerp(1.0, 1.35, k)), miedo=0.7)
    cx, cy = _scr(F, 255, 1300)
    p = ease_back(seg(t, D * 0.45, D * 0.6))
    def ov(im):
        d = ImageDraw.Draw(im)
        if p > 0:
            rr = 60 * p
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=ROJO, width=8)
            txt = tr("CÁMARA ENCENDIDA")
            fs = int(64 * p) + 1
            tw = d.textlength(txt, font=font(fs))
            x = 540
            yy = 600
            d.rounded_rectangle((x - tw / 2 - 26, yy - 45, x + tw / 2 + 26, yy + 45), 24, fill=(200, 20, 30))
            d.text((x, yy), txt, font=font(fs), fill=(255, 255, 255), anchor="mm")
        return im
    return img, dict(grain=8, overlay=ov, dark=0.05)

def estrella(t, D, fi):
    """la pantalla: tu cuadrito crece y enseña tu cama y tu ventana, la de la estrella. Círculo rojo en la estrella.
    Santa mira hacia el cuadrito"""
    g = ease(seg(t, 0.1, D * 0.45))
    img = feed_techo(t, None, ancha=0.75, torcida=0.85, mira=(lerp(0, 1, g), lerp(0.4, 1, g)))
    box = (lerp(770, 90, g), lerp(1110, 700, g), lerp(1030, 990, g), lerp(1470, 1480, g))
    src = tu_pip(t)
    img = pip(img, src, box, rojo=seg(t, D * 0.55, D * 0.7))
    # dónde queda la estrella dentro del cuadrito
    F = Frame(gradient((0, 0, 0), (0, 0, 0)), dict(x=480, y=1050, z=1.15))
    sx, sy = _scr(F, (WIN[0] + WIN[2]) / 2, (WIN[1] + WIN[3]) / 2 - 10)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    ar = w / h; cw, ch = (1080, 1080 / ar) if 1080 / 1920 < ar else (1920 * ar, 1920)
    cx0, cy0 = (1080 - cw) / 2, max(0, (1920 - ch) * 0.42)
    px, py = x0 + (sx - cx0) / cw * w, y0 + (sy - cy0) / ch * h
    p = ease_back(seg(t, D * 0.55, D * 0.7))
    def ov(im):
        d = ImageDraw.Draw(im)
        if p > 0:
            rr = 0.36 * w * p
            d.ellipse((px - rr, py - rr, px + rr, py + rr), outline=ROJO, width=12)
        return ui_llamada(im, t)
    return img, dict(grain=7, overlay=ov)

def pasos(t, D, fi):
    """tu cuarto: la llamada se corta; nieve que cae del techo; crujidos que cruzan el techo hacia la ventana; al final el
    pompón del gorro asoma colgando por arriba de la ventana"""
    k = ease(seg(t, 0, D))
    pom = ease(seg(t, D * 0.8, D))
    def fuera(F):
        if pom > 0:
            x = 900; yb = lerp(WIN[1] - 60, WIN[1] + 150, pom)
            F.line([(x, WIN[1] - 100), (x, yb - 30)], SROJO, 34)
            F.circle((x, yb), 34, fill=BLANCO)
    img, F = tu_cuarto(t, dict(x=lerp(560, 760, k), y=lerp(1000, 760, k), z=lerp(1.05, 1.4, k)), miedo=1.0, mira=(0.3, -1.0),
                       polvo=seg(t, D * 0.25, D * 0.4), estrella=1.0 - 0.5 * seg(t, D * 0.6, D * 0.9), fuera=fuera)
    pops = [ease_back(seg(t, q, q + 0.15)) * (1 - seg(t, q + 0.5, q + 0.7)) for q in (D * 0.3, D * 0.48, D * 0.66)]
    xs = (200, 520, 840)
    pc = 1 - seg(t, D * 0.25, D * 0.35)
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, (xs[i], 330 + 40 * i), tr("cruj…"), p, col=(220, 226, 246), fs=80)
        if pc > 0:
            d.rounded_rectangle((200, 900, 880, 1010), 30, fill=(30, 30, 38))
            d.text((540, 955), tr("Llamada finalizada"), font=font(int(54 * pc) + 1), fill=(255, 255, 255), anchor="mm")
        return im
    return img, dict(grain=9, overlay=ov, dark=0.08)

WF = (170, 930, 910, 1780)                 # la ventana del final (pantalla)
def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 120, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 SANTA"), 195, 66, (255, 255, 255)), (tr("TE LLAMA OTRA VEZ…"), 280, 66, (255, 255, 255)),
                             (tr("NO"), 420, 120, (255, 40, 50)), (tr("CONTESTES"), 550, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ CONTESTARÍAS?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 715), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

_CABEZA = {}
def cabeza_abajo(t):
    """su cara (render aparte) sobre la noche nevada, para verla a través de la ventana"""
    F = Frame(gradient((34, 40, 76), (8, 10, 30)), dict(x=540, y=960, z=1.0))
    cara_santa2(F, (540, 900), 205, t, ancha=1.0, torcida=0.9, mira=(0.0, 0.5), cuerpo=True)
    nieve(F, 0, 0, 1080, 1920, t, n=50)
    return F.img

def final(t, D, fi):
    """tu ventana desde la cama: la estrella de luces y, colgando del techo, su cara cabeza abajo pegada al vidrio. La regla"""
    baja = ease_out(seg(t, 0.0, D * 0.2))
    F = Frame(gradient((30, 32, 56), (12, 12, 22)), dict(x=540, y=960, z=1.0, sx=noise(t * 30) * 4))
    x0, y0, x1, y1 = WF
    out = cabeza_abajo(t)
    dy = int(lerp(-700, 0, baja) * S)
    # recorte de la ventana (en píxeles del lienzo grande)
    a, b = F.P(x0, y0); c, d_ = F.P(x1, y1)
    a, b, c, d_ = int(a), int(b), int(c), int(d_)
    # la cara (en el render girado) queda centrada en (540, 1020) -> la ponemos en el centro-alto de la ventana
    ox, oy = int((540 - 600) * S), int((900 - (y0 + 420)) * S) - dy
    F.img.paste(out.crop((a + ox, b + oy, c + ox, d_ + oy)), (a, b))
    F.rect(-1400, -1400, 2500, y0, fill=PARED); F.rect(-1400, y0, x0, 3000, fill=PARED); F.rect(x1, y0, 2500, 3000, fill=PARED)
    F.rect(x0 - 28, y0 - 28, x1 + 28, y1 + 28, outline=(90, 70, 56), w=28)
    F.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], (90, 70, 56), 14); F.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], (90, 70, 56), 14)
    lit = estrella_luces(F, x0 + 170, y0 + 200, 130, t, on=1.0)
    F.poly([(-400, 1820), (1500, 1800), (1500, 3000), (-400, 3000)], fill=COBIJA)
    img = F.finish()
    img = _luces_multi(img, [(600, 1360, 560, 1.0, PANT)] + [(x, y, 110, 0.7, ESTRELLA) for (x, y) in lit[::3]], amb=0.5)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.14 * pp if pp > 0 else 0.06), dark=0.1,
                     glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(llama=llama, ocho=ocho, barba=barba, techo=techo, callas=callas, estrella=estrella, pasos=pasos, final=final)
PAUSA = dict(llama=0.25, ocho=0.25, barba=0.25, techo=0.3, callas=0.3, estrella=0.3, pasos=0.35, final=1.2)
