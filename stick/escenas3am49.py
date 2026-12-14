"""Si oyes esto a las 3AM — 49: "El villancico del abuelo". El abuelo murió en marzo. Cada Nochebuena entraba por la
puerta de atrás con su gorro de Santa, cantando su villancico. A las tres te llega una nota de voz de su número: es su
voz, cantándolo. Mamá lo oye a tu lado y llora. La canción se corta: "Ya llegué. Ábreme la de atrás". Mamá deja de
llorar y mira la puerta de atrás, que se abre sola… y asoma su gorro: lo que entra tiene que agacharse.
Piezas nuevas reutilizables: cara_abuelo (primer plano del abuelo con gorro de Santa, gafas, bigote blanco; canta,
susurra, mira, se pone gris), gorro_santa, foto_abuelo (su foto de perfil a pantalla completa, cálida o fría),
ui_chat (barra del chat + burbuja de nota de voz con onda), nota_mus (nota musical dibujada), cocina_atras (la cocina con
la puerta de atrás, que se abre a la nieve; con el abuelo de recuerdo o con la cosa alta que se agacha), lagrimas."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU
from escenas3am40 import _pop, _mix
from escenas3am41 import luces, _copos
from escenas3am48 import cara_vc, _luz, _zoom

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
AZUL = (150, 200, 255)
CALIDO = (255, 200, 140)
LUNA = (170, 190, 255)
VERDE = (90, 220, 120)
GORRO = (200, 28, 40)
PIEL_AB = (238, 204, 180)
CANAS = (240, 240, 244)
GRISP = (176, 180, 188)                 # la piel de lo que entra
SUETER = (36, 96, 62)
GAFAS = (70, 54, 40)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- el abuelo ----------
def gorro_santa(F, hx, hy, r, t=0.0, cae=1.0, col=GORRO):
    """gorro de Santa sobre una cabeza de centro (hx, hy) y radio r: cono que cae hacia la derecha, borla y banda blanca"""
    b0, b1 = (hx - r * 0.95, hy - r * 0.62), (hx + r * 0.95, hy - r * 0.62)
    sw = math.sin(t * 2.2) * r * 0.05
    mid = (hx + r * 0.25, hy - r * 1.75)
    tip = (hx + r * (0.25 + 1.05 * cae) + sw, hy - r * (1.75 - 0.95 * cae))
    F.poly([b0, (hx - r * 0.55, hy - r * 1.45), mid, tip, (hx + r * 0.9, hy - r * 1.0), b1], fill=col, outline=_osc(col, 0.55), w=r * 0.02)
    F.line([(hx - r * 0.2, hy - r * 1.5), (hx + r * 0.6, hy - r * 1.2)], _osc(col, 0.8), r * 0.06)       # pliegue
    F.circle(tip, r * 0.2, fill=CANAS, outline=(200, 200, 210), w=r * 0.02)                           # borla
    F.ellipse((hx, hy - r * 0.66), r * 1.02, r * 0.24, fill=CANAS, outline=(200, 200, 210), w=r * 0.02)   # banda
    for k in range(-4, 5): F.circle((hx + k * r * 0.21, hy - r * 0.66 + math.sin(k * 1.7) * r * 0.07), r * 0.05, fill=(222, 222, 230))

def cara_abuelo(F, c, r, t, canta=0.0, susurra=0.0, mira=(0.0, 0.0), gris=0.0, sonrisa=1.0, ojos_vivos=True, gorro=True, cuerpo=True, cosa=0.0):
    """primer plano del abuelo: suéter navideño, calvo con canas a los lados, cejas blancas, gafas, nariz roja, bigote
    blanco y gorro de Santa. canta: boca que se abre al cantar; susurra: boca pequeña que se mueve; gris: la piel se
    apaga; ojos_vivos=False: sin brillo en los ojos"""
    hx, hy = c
    piel = _mix(PIEL_AB, GRISP, gris)
    sueter = _mix(SUETER, (40, 44, 52), gris * 0.7)
    if cuerpo:
        F.ellipse((hx, hy + r * 2.05), r * 1.75, r * 0.95, fill=sueter)                              # suéter
        for k in range(-6, 7):                                                                        # dibujo del suéter
            x = hx + k * r * 0.26
            F.poly([(x, hy + r * 1.55), (x + r * 0.13, hy + r * 1.7), (x, hy + r * 1.85), (x - r * 0.13, hy + r * 1.7)], fill=_mix((236, 236, 240), sueter, 0.2 + gris * 0.4))
        F.ellipse((hx, hy + r * 1.22), r * 0.5, r * 0.2, fill=_mix((170, 34, 44), (60, 60, 66), gris))    # cuello del suéter
        F.rect(hx - r * 0.25, hy + r * 0.75, hx + r * 0.25, hy + r * 1.2, fill=_osc(piel, 0.88))          # cuello
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.8, hy + r * 0.1), r * 0.15, r * 0.22, fill=_osc(piel, 0.92))   # orejas
    F.ellipse((hx, hy), r * 0.8, r * 0.97, fill=piel)                                                 # cara
    for s_ in (-1, 1):                                                                                # canas a los lados
        F.ellipse((hx + s_ * r * 0.74, hy - r * 0.2), r * 0.17, r * 0.36, fill=CANAS)
    for k in range(3): F.arc((hx, hy - r * 0.5 + k * r * 0.08), r * 0.38, 220, 320, _osc(piel, 0.78), r * 0.02)   # arrugas de la frente
    for s_ in (-1, 1):
        F.ellipse((hx + s_ * r * 0.5, hy + r * 0.38), r * 0.18, r * 0.11, fill=_mix(piel, (230, 100, 110), 0.55 * (1 - gris)))   # mejillas
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.04
        F.line([(ex - r * 0.18, ey - r * 0.2 - s_ * r * 0.01), (ex + r * 0.18, ey - r * 0.24 + s_ * r * 0.02)], CANAS, r * 0.1)   # cejas
        if cosa > 0.5:
            F.ellipse((ex, ey), r * 0.18, r * 0.19, fill=(4, 4, 6))                                     # cuencas negras
            F.circle((ex + mira[0] * r * 0.05, ey + mira[1] * r * 0.04), r * 0.028, fill=(236, 236, 226))
        elif sonrisa > 0.5 and mira == (0.0, 0.0) and gris < 0.3:
            F.arc((ex, ey + r * 0.06), r * 0.12, 200, 340, (40, 30, 26), r * 0.045)                    # ojos que ríen
        else:
            F.ellipse((ex, ey), r * 0.15, r * 0.11, fill=_mix((250, 250, 248), (200, 204, 214), gris))
            px, py = ex + mira[0] * r * 0.07, ey + mira[1] * r * 0.04
            F.circle((px, py), r * 0.075, fill=_mix((40, 30, 26), (10, 10, 12), gris))
            if ojos_vivos: F.circle((px - r * 0.025, py - r * 0.03), r * 0.022, fill=(255, 255, 255))
        F.circle((ex, ey), r * 0.25, outline=GAFAS, w=r * 0.04)                                       # gafas
    F.line([(hx - r * 0.07, hy + r * 0.04), (hx + r * 0.07, hy + r * 0.04)], GAFAS, r * 0.035)
    F.circle((hx, hy + r * 0.33), r * 0.14, fill=_mix((236, 140, 130), GRISP, gris))                  # nariz
    my = hy + r * 0.72
    a = 0.0
    if canta > 0.02: a = canta * (0.55 + 0.45 * math.sin(t * 7) * (0.6 + 0.4 * math.sin(t * 2.3)))
    if susurra > 0.02: a = susurra * 0.35 * (0.5 + 0.5 * math.sin(t * 14))
    if cosa > 0.5:
        F.d.chord([*F.P(hx - r * 0.55, my - r * 0.2), *F.P(hx + r * 0.55, my + r * 0.22)], 0, 180, fill=(6, 4, 6))   # sonrisa demasiado ancha
        for k in range(-5, 6): F.line([(hx + k * r * 0.09, my - r * 0.02), (hx + k * r * 0.09, my + r * 0.07)], (214, 210, 196), r * 0.04)
    elif a > 0.03:
        F.ellipse((hx, my), r * (0.17 if susurra > 0.02 else 0.22), r * (0.04 + 0.2 * a), fill=(90, 30, 36))
    elif sonrisa > 0.3:
        F.d.chord([*F.P(hx - r * 0.25, my - r * 0.14), *F.P(hx + r * 0.25, my + r * 0.12)], 0, 180, fill=(110, 36, 42))
    else:
        F.line([(hx - r * 0.16, my), (hx + r * 0.16, my)], (90, 40, 44), r * 0.04)
    for s_ in (-1, 1):                                                                                # bigote blanco
        F.ellipse((hx + s_ * r * 0.2, hy + r * 0.53), r * 0.27, r * 0.12, fill=CANAS, outline=(206, 206, 214), w=r * 0.015)
    if gorro: gorro_santa(F, hx, hy, r, t, col=_mix(GORRO, (110, 30, 36), gris * 0.5))
    return (hx, hy)

_BG = {}
def _bokeh(modo):
    """fondo de la foto: luces de Navidad desenfocadas (cálido) o casi negro azulado (frío)"""
    if modo not in _BG:
        if modo == "calido":
            img = gradient((255, 220, 160), (214, 142, 86), W, H)
            d = ImageDraw.Draw(img); rnd = np.random.default_rng(11)
            cols = [(255, 90, 80), (255, 230, 120), (120, 230, 140), (130, 180, 255), (255, 255, 230)]
            for i in range(26):
                x, y, rr = rnd.uniform(0, W), rnd.uniform(150, 1500), rnd.uniform(40, 110)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=cols[i % 5])
            img = img.filter(ImageFilter.GaussianBlur(30))
        else:
            img = gradient((26, 32, 58), (6, 6, 12), W, H)
        _BG[modo] = img.resize((W * S, H * S), Image.BILINEAR)
    return _BG[modo]

def foto_abuelo(t, frio=0.0, cam=None, **kw):
    """su foto de perfil a pantalla completa (1080x1920). frio 0-1: el fondo se apaga y la cara se enfría"""
    F = Frame(_bokeh("calido"), cam or dict(x=540, y=960, z=1.0))
    cara_abuelo(F, (540, 1080), 300, t, **kw)
    img = F.finish()
    if frio > 0:
        a = np.asarray(img, np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        P = _scr(F, 540, 1080); rr = 300 * F.z
        k = np.clip(1 - np.hypot((xx - P[0]) / 1.3, yy - P[1]) / (rr * 2.2), 0, 1) ** 1.2
        cold = a * np.array([0.55, 0.65, 0.95], np.float32)
        dark = a * 0.12 + np.array([4, 6, 16], np.float32)
        out = cold * k[..., None] + dark * (1 - k[..., None])
        a = a * (1 - frio) + out * frio
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img

_AV = {}
def avatar(sz):
    if sz not in _AV:
        im = foto_abuelo(0.0, cam=dict(x=540, y=960, z=1.0)).crop((140, 600, 940, 1400)).resize((sz, sz), Image.BILINEAR)
        m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).ellipse((0, 0, sz - 1, sz - 1), fill=255)
        _AV[sz] = (im, m)
    return _AV[sz]

def nota_mus(d, x, y, s, col, doble=False):
    """una nota musical dibujada (corchea o dos corcheas unidas)"""
    d.ellipse((x - 16 * s, y - 11 * s, x + 16 * s, y + 11 * s), fill=col, outline=(0, 0, 0), width=max(1, int(3 * s)))
    d.line([(x + 13 * s, y), (x + 13 * s, y - 70 * s)], fill=col, width=max(2, int(7 * s)))
    if doble:
        x2 = x + 50 * s
        d.ellipse((x2 - 16 * s, y - 21 * s, x2 + 16 * s, y + 1 * s), fill=col, outline=(0, 0, 0), width=max(1, int(3 * s)))
        d.line([(x2 + 13 * s, y - 10 * s), (x2 + 13 * s, y - 80 * s)], fill=col, width=max(2, int(7 * s)))
        d.polygon([(x + 10 * s, y - 72 * s), (x2 + 16 * s, y - 84 * s), (x2 + 16 * s, y - 66 * s), (x + 10 * s, y - 54 * s)], fill=col)
    else:
        d.line([(x + 13 * s, y - 70 * s), (x + 40 * s, y - 40 * s)], fill=col, width=max(2, int(8 * s)))

def notas_flotan(img, t, x0, y0, n=6, col=(255, 236, 170), alto=700, seed=2, k=1.0):
    if k <= 0.02: return img
    d = ImageDraw.Draw(img); rnd = np.random.default_rng(seed)
    for i in range(n):
        ph = (t * 0.45 + i / n) % 1
        x = x0 + rnd.uniform(-180, 180) + math.sin(t * 2 + i) * 40
        y = y0 - ph * alto
        s = (0.8 + 0.5 * rnd.random()) * k * min(1, ph * 6) * (1 - ph * 0.5)
        if s > 0.1: nota_mus(d, x, y, s, col, doble=i % 2 == 0)
    return img

# ---------- el chat ----------
def barra_chat(img, linea=True):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 150), fill=(18, 22, 26))
    d.line([(46, 75), (70, 52)], fill=(220, 220, 226), width=7); d.line([(46, 75), (70, 98)], fill=(220, 220, 226), width=7)
    im, m = avatar(96); img.paste(im, (96, 27), m)
    d.text((216, 58), tr("Abuelo"), font=font(48), fill=(240, 240, 244), anchor="lm")
    if linea: d.text((216, 110), tr("en línea"), font=font(34), fill=VERDE, anchor="lm")
    d.text((1040, 75), "3:00", font=font(50), fill=ROJO, anchor="rm")
    return img

def burbuja(img, t, box=(70, 1670, 1010, 1830), prog=0.0, rojo=0.0, plano=0.0, avatar_on=True):
    """la nota de voz: avatar, play, onda (lo reproducido en azul o rojo) y la duración"""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 40, fill=(30, 44, 40), outline=(60, 80, 70), width=3)
    cy = (y0 + y1) / 2; hh = (y1 - y0)
    xa = x0 + 26
    if avatar_on:
        sz = int(hh * 0.72); im, m = avatar(sz); img.paste(im, (int(xa), int(cy - sz / 2)), m); xa += sz + 22
    d.polygon([(xa + 6, cy - 26), (xa + 6, cy + 26), (xa + 46, cy)], fill=(230, 230, 236)) if prog <= 0 else \
        (d.rectangle((xa + 6, cy - 24, xa + 18, cy + 24), fill=(230, 230, 236)), d.rectangle((xa + 30, cy - 24, xa + 42, cy + 24), fill=(230, 230, 236)))
    wx0, wx1 = xa + 80, x1 - 140
    n = 34
    for i in range(n):
        q = i / (n - 1)
        x = lerp(wx0, wx1, q)
        hgt = (10 + 34 * abs(math.sin(i * 1.7) * math.cos(i * 0.6 + 1))) * (1 - plano * (q < 0.85))
        if q > 0.85: hgt = (10 + 40 * abs(math.sin(i * 2.9))) * (1 + rojo)
        col = (120, 196, 255) if q <= prog else (120, 140, 132)
        if q <= prog and rojo > 0 and q > 0.85: col = ROJO
        d.rounded_rectangle((x - 5, cy - hgt / 2, x + 5, cy + hgt / 2), 4, fill=col)
    d.text((x1 - 30, cy - 22), "0:47", font=font(34), fill=(200, 210, 204), anchor="rm")
    d.text((x1 - 30, cy + 26), "3:00", font=font(30), fill=ROJO, anchor="rm")
    return img

# ---------- la cocina y la puerta de atrás ----------
DX0, DX1, DY0, FL = 330, 750, 640, 1560          # hueco de la puerta de atrás y suelo
TECHO = 330

def _afuera(F, t, calido=False):
    """lo que se ve por el hueco: el patio nevado de noche (o con el farol encendido, en el recuerdo)"""
    F.rect(DX0 - 10, DY0 - 400, DX1 + 10, FL, fill=(26, 34, 66) if not calido else (40, 40, 70))
    F.poly([(DX0 - 10, 1300), (DX1 + 10, 1260), (DX1 + 10, FL), (DX0 - 10, FL)], fill=(170, 182, 214) if not calido else (214, 206, 214))
    for k in range(4): F.line([(DX0 + 30 + k * 110, 1100), (DX0 + 40 + k * 110, 1280)], (18, 22, 40), 14)   # valla
    F.line([(DX0, 1150), (DX1, 1140)], (18, 22, 40), 10)
    _copos(F, t, n=34, y0=DY0, y1=FL, seed=6)

def _cosa(F, t, asoma=0.0, mira=0.0):
    """lo que espera afuera: piernas larguísimas y un suéter oscuro; el torso sigue por encima del marco. asoma 0-1:
    se agacha y la cabeza (con el gorro de Santa del abuelo) baja por debajo del marco"""
    x = 625
    F.line([(x - 40, FL - 10), (x - 30, 900)], (10, 10, 14), 46); F.line([(x + 50, FL - 10), (x + 34, 900)], (10, 10, 14), 46)   # piernas
    F.poly([(x - 70, 1000), (x + 80, 1000), (x + 60, DY0 - 300), (x - 50, DY0 - 300)], fill=(8, 10, 12))                       # torso
    F.line([(x + 75, 1010), (x + 100, 760), (x + 60, DY0 - 200)], (8, 10, 12), 34)
    if asoma > 0:
        a = ease(asoma)
        hy = lerp(DY0 - 170, DY0 + 230, a)
        hx = lerp(x, x - 30, a)
        F.line([(x + 10, DY0 - 260), (x + 30, DY0 + 40), (hx + 10, hy - 60)], (14, 14, 18), 62)              # cuello larguísimo, doblado
        F.line([(x + 10, DY0 - 260), (x + 30, DY0 + 40), (hx + 10, hy - 60)], GRISP, 48)
        cara_abuelo(F, (hx, hy), 110, t, gris=1.0, sonrisa=0.0, mira=(mira, 0.6), ojos_vivos=False, cuerpo=False, cosa=1.0)
    return x

def _mano_puerta(F, xe, ye, k=1.0):
    """dedos grises larguísimos agarrando el canto de la puerta"""
    if k <= 0.02: return
    for j in range(4):
        y = ye + j * 46
        x1 = xe + 30 + 70 * k; x2 = xe - 20
        F.line([(x1, y - 20), (xe + 8, y), (x2, y + 18)], (14, 14, 18), 22)
        F.line([(x1, y - 20), (xe + 8, y), (x2, y + 18)], GRISP, 14)
    F.line([(xe + 120 * k, ye + 60), (xe + 40 + 60 * k, ye + 90)], GRISP, 18)

def cocina_atras(F, t, abre=0.0, modo="noche", asoma=0.0, mira=0.0, mano=0.0, fig_t=None):
    """la cocina vista de frente, con la puerta de atrás en el centro. abre 0-1: la puerta se abre hacia dentro (bisagra
    a la izquierda). modo 'recuerdo': luz cálida y el abuelo entrando; 'noche': oscuro, la cosa alta se agacha para entrar.
    Devuelve los puntos de luz"""
    cal = modo == "recuerdo"
    out = []
    _afuera(F, t, calido=cal)
    if cal:
        F.rect(DX1 - 70, 760, DX1 - 30, 830, fill=(255, 220, 150))                                        # farol del patio
        AB = Fig(shirt=(36, 96, 62), limb=(240, 240, 240), scale=2.35)
        tt = t if fig_t is None else fig_t
        J = AB.draw(F, add(pose(a1u=120, a1l=30, a2u=-120, a2l=-30, l1u=8, l2u=-8), pose(a1u=8 * math.sin(tt * 3), a2u=-8 * math.sin(tt * 3))),
                    615, FL - 40, f=1, face="happy", t=tt)
        hx, hy = J["head"]; r = L["head"] * 2.35
        for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.25, hy + r * 0.45), r * 0.3, r * 0.14, fill=CANAS)
        gorro_santa(F, hx, hy, r * 1.05, tt)
        out.append(((hx, hy), CALIDO))
    else:
        _cosa(F, t, asoma=asoma, mira=mira)
    # la pared (tapa lo que sobra de afuera)
    pared = (62, 52, 48) if cal else (30, 30, 42)
    for r_ in ((-900, -900, DX0, 3000), (DX1, -900, 2000, 3000), (DX0, -900, DX1, DY0)):
        F.rect(*r_, fill=pared)
    F.rect(-900, -900, 2000, TECHO, fill=_osc(pared, 0.7)); F.line([(-900, TECHO), (2000, TECHO)], _osc(pared, 1.3), 8)
    for y in range(1060, FL, 60):                                                                       # azulejos
        F.line([(-900, y), (DX0, y)], _osc(pared, 0.82), 3); F.line([(DX1, y), (2000, y)], _osc(pared, 0.82), 3)
    F.rect(-900, FL, 2000, 3000, fill=(40, 30, 28) if cal else (18, 16, 20)); F.line([(-900, FL), (2000, FL)], _osc(pared, 1.4), 6)
    F.rect(DX0 - 30, DY0 - 30, DX1 + 30, DY0, fill=(90, 70, 56)); F.rect(DX0 - 30, DY0, DX0, FL, fill=(90, 70, 56)); F.rect(DX1, DY0, DX1 + 30, FL, fill=(90, 70, 56))
    out += luces(F, [(DX0 - 60, DY0 - 50), ((DX0 + DX1) / 2, DY0 - 110), (DX1 + 60, DY0 - 50)], t, r=12, k=1.0) if cal else []
    # encimera a la izquierda y nevera a la derecha
    F.rect(-900, 1060, DX0 - 80, 1110, fill=(120, 110, 100) if cal else (54, 52, 60)); F.rect(-900, 1110, DX0 - 80, FL, fill=(84, 60, 46) if cal else (34, 28, 30))
    F.rect(DX1 + 110, 700, DX1 + 420, FL, fill=(210, 210, 214) if cal else (70, 74, 86), outline=(40, 40, 46), w=5)
    F.line([(DX1 + 140, 900), (DX1 + 140, 1040)], (40, 40, 46), 10); F.line([(DX1 + 110, 1080), (DX1 + 420, 1080)], (40, 40, 46), 5)
    # la puerta: hoja que gira sobre la bisagra izquierda
    a = ease(abre) * 1.35
    xr = DX0 + (DX1 - DX0) * math.cos(a)
    dy = 120 * math.sin(a)
    hoja = [(DX0, DY0), (xr, DY0 - dy * 0.6), (xr, FL + dy * 0.5), (DX0, FL)]
    col_h = (120, 82, 58) if cal else (56, 42, 36)
    F.poly(hoja, fill=col_h, outline=(20, 14, 12), w=6)
    wx0, wx1 = lerp(DX0, xr, 0.2), lerp(DX0, xr, 0.8)                                                  # ventanita de la puerta
    F.poly([(wx0, DY0 + 90 - dy * 0.15), (wx1, DY0 + 90 - dy * 0.45), (wx1, DY0 + 380 - dy * 0.3), (wx0, DY0 + 380 - dy * 0.05)],
           fill=(255, 220, 160) if cal else (36, 46, 84), outline=(20, 14, 12), w=6)
    F.circle((lerp(DX0, xr, 0.88), 1120), 14, fill=(210, 180, 110))
    if mano > 0 and abre > 0.05: _mano_puerta(F, xr, 980, mano)
    return out

def lagrimas(F, c, r, t, k=1.0):
    if k <= 0.02: return
    hx, hy = c
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.2
        F.line([(ex, ey), (ex + s_ * r * 0.04, ey + r * 0.45 * k)], (180, 214, 255), r * 0.045)
        ph = (t * 0.8 + (s_ + 1) * 0.3) % 1
        F.ellipse((ex + s_ * r * 0.05, ey + r * (0.2 + 0.4 * ph) * k), r * 0.04, r * 0.06, fill=(200, 226, 255))

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TE CANTA"), 200, 64, (255, 255, 255)), (tr("ALGUIEN QUE YA NO ESTÁ…"), 280, 64, (255, 255, 255)),
                             (tr("NO ABRAS LA"), 420, 110, (255, 40, 50)), (tr("PUERTA DE ATRÁS"), 545, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE HABRÍAS ABIERTO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _telefono(img, t, cx, cy, w=420, h=600, prog=0.0, plano=0.0, rojo=0.0):
    """tu celular (en coordenadas de pantalla) con el chat del abuelo y la nota de voz sonando"""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(14, 14, 18), outline=(90, 90, 100), width=6)
    scr = Image.new("RGB", (int(w - 36), int(h - 50)), (12, 18, 20))
    sd = ImageDraw.Draw(scr)
    sd.rectangle((0, 0, scr.size[0], 70), fill=(18, 22, 26))
    im, m = avatar(52); scr.paste(im, (14, 9), m)
    sd.text((80, 24), tr("Abuelo"), font=font(28), fill=(240, 240, 244), anchor="lm")
    sd.text((80, 54), tr("en línea"), font=font(20), fill=VERDE, anchor="lm")
    av = int(scr.size[0] * 0.62); im, m = avatar(av); scr.paste(im, ((scr.size[0] - av) // 2, 100), m)
    big = Image.new("RGB", (W, 300), (12, 18, 20)); burbuja(big, t, box=(10, 10, W - 10, 290), prog=prog, plano=plano, rojo=rojo, avatar_on=False)
    big = big.resize((scr.size[0] - 16, int(300 * (scr.size[0] - 16) / W)), Image.BILINEAR)
    scr.paste(big, (8, 110 + av + 30))
    m = Image.new("L", scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, scr.size[0] - 1, scr.size[1] - 1), 28, fill=255)
    img.paste(scr, (int(x0 + 18), int(y0 + 25)), m)
    d = ImageDraw.Draw(img)
    return img

# ---------- escenas ----------
def nota(t, D, fi):
    """primer fotograma: la foto del abuelo con su gorro de Santa, enorme y cálida, sonriendo. Arriba, su chat 'en línea'
    a las 3:00; abajo, la nota de voz que acaba de llegar"""
    k = ease(seg(t, 0, D))
    img = foto_abuelo(t, cam=dict(x=540, y=lerp(960, 1010, k), z=lerp(1.0, 1.1, k)))
    img = barra_chat(img)
    ent = ease_back(seg(t, D * 0.45, D * 0.6))
    if ent > 0:
        dy = (1 - ent) * 240
        img = burbuja(img, t, box=(70, 1670 + dy, 1010, 1830 + dy))
    vib = 1.0 if t < 0.5 else 0.0
    return img, dict(grain=6, flash=(ROJO, 0.15 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.02))

def recuerdo(t, D, fi):
    """el recuerdo: Nochebuena, la cocina cálida y la puerta de atrás abierta; el abuelo entra con su gorro de Santa,
    los brazos abiertos, cantando. 'LA PUERTA DE ATRÁS'"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((60, 46, 40), (30, 22, 20)), dict(x=540, y=lerp(1080, 1040, k), z=lerp(1.12, 1.2, k)))
    out = cocina_atras(F, t, abre=0.8, modo="recuerdo")
    img = iluminar(F.finish(), F, [], glows=[((540, 1000), 560, 0.85), ((DX1 - 50, 795), 160, 0.7)] + [(p, 70, 0.45) for p, _ in out],
                   amb=0.5, warm=CALIDO)
    a = np.asarray(img, np.float32)                                                                    # tono de recuerdo: sepia suave
    g = a.mean(axis=2, keepdims=True)
    a = a * 0.55 + g * np.array([1.08, 0.92, 0.72], np.float32) * 0.45
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img = notas_flotan(img, t, 600, 760, n=5, col=(255, 240, 180), alto=420)
    pp = ease_back(seg(t, D * 0.25, D * 0.4))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), tr("NOCHEBUENA"), ease_back(seg(t, 0.05, 0.3)), col=(255, 255, 255), fs=70)
        _pop(d, (540, 410), tr("LA PUERTA DE ATRÁS"), pp, col=AMAR, fs=92)
        return im
    return img, dict(grain=9, overlay=ov, dark=0.05)

def canta(t, D, fi):
    """tú, a oscuras, iluminado por el celular: le das play y suena su voz; salen notas del teléfono"""
    tp = D * 0.15
    k = ease(seg(t, 0, D))
    F = Frame(gradient((24, 26, 44), (8, 8, 14)), dict(x=540, y=960, z=lerp(1.0, 1.06, k)))
    F.rect(-900, 1200, 2000, 3000, fill=(16, 16, 26))
    cara_vc(F, (540, 640), 250, t, "tu", ojos=1.0, miedo=lerp(0.2, 0.55, seg(t, tp, D)), noche=0.4, mira=(0.0, 0.8))
    img = F.finish()
    img = _luz(img, 540, 1100, 1000, amb=0.25)
    prog = clamp((t - tp) / 8.0) if t > tp else 0.0
    img = _telefono(img, t, 560, 1180, w=440, h=620, prog=prog)
    img = notas_flotan(img, t, 560, 900, n=6, alto=560, k=seg(t, tp, tp + 0.4))
    return img, dict(grain=8, tint=((255, 0, 30), 0.02))

def mama(t, D, fi):
    """mamá a tu lado, mirando el celular, llorando; tú junto a ella; las notas siguen saliendo"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((24, 26, 44), (8, 8, 14)), dict(x=lerp(520, 480, k), y=900, z=lerp(1.0, 1.1, k)))
    F.rect(-900, 1240, 2000, 3000, fill=(16, 16, 26))
    cara_vc(F, (790, 880), 190, t, "tu", ojos=1.0, miedo=0.4, noche=0.4, mira=(-0.8, 0.6), ladea=-0.15)
    cara_vc(F, (330, 760), 240, t, "mama", ojos=0.7, miedo=0.0, noche=0.3, mira=(0.6, 0.9), ladea=0.1, tiembla=0.6)
    lagrimas(F, (330, 760), 240, t, k=seg(t, 0.2, D * 0.6))
    img = F.finish()
    P = _scr(F, 560, 1300)
    img = _luz(img, P[0], P[1], 900, amb=0.25)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((P[0] - 70, P[1] - 110, P[0] + 70, P[1] + 110), 18, fill=(20, 20, 24), outline=(90, 90, 100), width=4)
    d.rounded_rectangle((P[0] - 58, P[1] - 96, P[0] + 58, P[1] + 96), 12, fill=(170, 210, 240))
    img = notas_flotan(img, t + 1.3, P[0], P[1] - 120, n=5, alto=500, seed=4)
    return img, dict(grain=8, tint=((255, 0, 30), 0.02))

def susurro(t, D, fi):
    """la canción se corta: la foto del abuelo se enfría y se apaga; sus ojos se giran hacia un lado y susurra.
    'LA DE ATRÁS' en rojo"""
    tc = D * 0.22                                       # la canción se corta
    fr = ease(seg(t, tc, tc + 0.6))
    k = ease(seg(t, 0, D))
    img = foto_abuelo(t, frio=fr, cam=dict(x=540, y=lerp(1010, 1080, k), z=lerp(1.1, 1.38, k)),
                      canta=1.0 if t < tc else 0.0, susurra=1.0 if t > D * 0.42 else 0.0,
                      mira=(0.0, 0.0) if fr < 0.3 else (lerp(0, -1.6, seg(t, tc + 0.4, tc + 0.9)), 0.3),
                      gris=fr * 0.8, sonrisa=1.0 - fr, ojos_vivos=fr < 0.5)
    img = barra_chat(img)
    img = burbuja(img, t, prog=lerp(0.6, 1.0, seg(t, 0, D * 0.9)), plano=fr, rojo=seg(t, D * 0.42, D * 0.5))
    if t < tc: img = notas_flotan(img, t, 540, 1500, n=5, alto=700)
    pp = ease_back(seg(t, D * 0.78, D * 0.9))
    hit = max(0, 1 - abs(t - tc) / 0.15)
    return img, dict(grain=9, overlay=lambda im: (_pop(ImageDraw.Draw(im), (540, 330), tr("LA DE ATRÁS"), pp, col=ROJO, fs=120), im)[1],
                     flash=((0, 0, 0), 0.4 * hit), tint=((255, 0, 30), 0.03 + 0.05 * fr), glitch=0.25 if abs(t - tc) < 0.1 else 0.0)

def mira(t, D, fi):
    """mamá en grande: deja de llorar, abre los ojos de golpe y mira a un lado, hacia la puerta de atrás; una luz fría
    le entra por ese lado"""
    tm = D * 0.3
    k = ease(seg(t, 0, D))
    F = Frame(gradient((24, 26, 44), (8, 8, 14)), dict(x=lerp(540, 600, k), y=lerp(900, 880, k), z=lerp(1.0, 1.15, k)))
    m = ease(seg(t, tm, tm + 0.4))
    cara_vc(F, (540, 900), 330, t, "mama", ojos=lerp(0.6, 1.0, m), miedo=m, noche=0.3, mira=(lerp(0.0, -1.8, m), lerp(0.9, 0.0, m)),
            tiembla=1.0 - 0.6 * m)
    lagrimas(F, (540, 900), 330, t, k=1.0)
    img = F.finish()
    img = _luz(img, 540, 1500, 1300, amb=0.3)
    fria = seg(t, tm, D)                                                                               # la luz de la puerta que se abre
    if fria > 0:
        a = np.asarray(img, np.float32)
        xx = np.linspace(1, 0, W, dtype=np.float32)[None, :, None]
        a = a * (1 + 0.6 * fria * xx ** 2) + np.array(LUNA, np.float32) * 0.12 * fria * xx ** 2
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    pp = ease_back(seg(t, D * 0.62, D * 0.76))
    def ov(im):
        d = ImageDraw.Draw(im)
        if pp > 0:
            d.line([(300, 330), (80, 330)], fill=AMAR, width=int(12 * pp) + 1); d.polygon([(60, 330), (110, 300), (110, 360)], fill=AMAR)
            _pop(d, (620, 330), tr("LA PUERTA DE ATRÁS"), pp, col=AMAR, fs=72)
        return im
    hit = max(0, 1 - abs(t - tm) / 0.15)
    return img, dict(grain=9, overlay=ov, flash=((255, 255, 255), 0.25 * hit), tint=((255, 0, 30), 0.03 + 0.04 * fria))

def puerta(t, D, fi):
    """la puerta de atrás, a oscuras: se abre sola hacia dentro, entra la nieve… unos dedos grises agarran el canto y
    asoma el gorro de Santa: lo que hay afuera es tan alto que se agacha para entrar"""
    ta = D * 0.42
    k = ease(seg(t, 0, D))
    F = Frame(gradient((20, 20, 30), (6, 6, 10)), dict(x=lerp(540, 560, k), y=lerp(1060, 900, k), z=lerp(1.0, 1.25, k)))
    ab = seg(t, 0.1, ta) * 0.85
    cocina_atras(F, t, abre=ab, modo="noche", asoma=seg(t, ta, D * 0.85), mira=0.0, mano=seg(t, D * 0.25, ta))
    img = iluminar(F.finish(), F, [], glows=[((540, 1100), 380, 0.55 * clamp(ab * 2)), ((520, 820), 200, 0.5 * seg(t, ta, D))],
                   amb=0.3, warm=LUNA)
    hit = max(0, 1 - abs(t - D * 0.8) / 0.18)
    return img, dict(grain=10, flash=((255, 255, 255), 0.35 * hit), tint=((255, 0, 30), 0.03 + 0.06 * seg(t, ta, D)),
                     glitch=0.3 if abs(t - D * 0.8) < 0.1 else 0.0)

def final(t, D, fi):
    """la cosa agachada en la puerta de atrás, con el gorro del abuelo, mirándote. La regla"""
    F = Frame(gradient((20, 20, 30), (6, 6, 10)), dict(x=560, y=lerp(820, 640, ease(seg(t, 0, D * 0.35))), z=1.25))
    cocina_atras(F, t, abre=0.85, modo="noche", asoma=1.0, mira=0.0, mano=1.0)
    img = iluminar(F.finish(), F, [], glows=[((540, 1100), 380, 0.5), ((520, 820), 200, 0.5)], amb=0.26, warm=LUNA)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), dark=0.25, glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(nota=nota, recuerdo=recuerdo, canta=canta, mama=mama, susurro=susurro, mira=mira, puerta=puerta, final=final)
PAUSA = dict(nota=0.25, recuerdo=0.25, canta=0.25, mama=0.3, susurro=0.3, mira=0.3, puerta=0.35, final=1.2)
