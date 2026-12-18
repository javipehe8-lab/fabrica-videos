"""Si oyes esto a las 3AM — 53: "El primo que se quedó". Después de la cena de Navidad tu primo se fue a las once con su
mamá. A medianoche toca tu ventana: "Se me olvidó algo". Le abres y se acuesta en el colchón, de cara a la pared.
A las tres tu tía manda al grupo una foto: tu primo, dormido en el carro… desde las once. El colchón cruje.
Le preguntas cómo volvió: "Vine por lo que se me olvidó". Lo que se le olvidó eres tú.
Piezas nuevas reutilizables: cara_primo (niño de frente con suéter navideño rojo: dormido, ojos abiertos de más, sin
brillo, sonrisa demasiado ancha, gris), cuarto_primo (tu cuarto con luces de Navidad, la ventana nevada y el colchón en el
suelo con alguien sentado o acostado de espaldas), ventana_primo (la ventana de tu cuarto vista desde dentro con alguien
pegado al vidrio, nieve y manos en el cristal), foto_carro (foto de un niño dormido en la sillita del carro, con fecha)
y celular_grupo (el chat del grupo de la familia con la foto)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas3am24 import reloj_hora
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am48 import cara_vc, _luz
from escenas3am50 import _mano, _bokeh_luces, GRISP
from escenas3am51 import _luces_multi, _sombra, nieve

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
LUNA = (150, 180, 255)
VERDE = (90, 220, 120)
PIELN = (240, 200, 164)
PELON = (58, 40, 30)
SUETER = (200, 40, 52)
COLCH = (150, 150, 172)
COBIJA = (60, 110, 170)
PARED = (60, 44, 66)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- el primo ----------
def cara_primo(F, c, r, t, ojos=0.3, dormido=False, sonrisa=0.4, ancha=0.0, habla=0.0, gris=0.0, ojos_vivos=True,
               mira=(0.0, 0.0), rim=None, cuerpo=True, cinturon=False):
    """niño de frente con suéter navideño rojo (franja blanca de picos y un arbolito). ojos 0-1: de normales a abiertos
    de más; ojos_vivos=False: sin brillo; ancha 0-1: sonrisa demasiado ancha con dientes; gris: piel gris;
    cinturon: el cinturón de seguridad cruzado (la foto del carro)"""
    hx, hy = c
    piel = _mix(PIELN, GRISP, gris)
    pelo = _mix(PELON, (40, 38, 40), gris * 0.6)
    if rim:
        F.ellipse((hx, hy + r * 2.05), r * 1.66, r * 1.02, fill=rim)
        F.ellipse((hx, hy - r * 0.08), r * 1.02, r * 1.1, fill=rim)
    if cuerpo:
        su = _mix(SUETER, (80, 70, 74), gris * 0.6)
        F.ellipse((hx, hy + r * 2.05), r * 1.58, r * 0.96, fill=su)
        F.rect(hx - r * 0.26, hy + r * 0.7, hx + r * 0.26, hy + r * 1.15, fill=_osc(piel, 0.86))
        F.ellipse((hx, hy + r * 1.2), r * 0.5, r * 0.2, fill=_osc(su, 0.8))                                # cuello del suéter
        by = hy + r * 1.62
        F.rect(hx - r * 1.5, by - r * 0.12, hx + r * 1.5, by + r * 0.12, fill=_mix((246, 246, 246), (150, 150, 150), gris * 0.5))
        for k in range(-7, 8):                                                                          # franja de picos
            x = hx + k * r * 0.2
            F.poly([(x - r * 0.08, by - r * 0.12), (x + r * 0.08, by - r * 0.12), (x, by + r * 0.04)], fill=su)
        tx, ty = hx + r * 0.62, hy + r * 2.05                                                           # arbolito
        F.poly([(tx - r * 0.18, ty + r * 0.2), (tx + r * 0.18, ty + r * 0.2), (tx, ty - r * 0.26)], fill=_mix((40, 150, 80), (70, 80, 74), gris))
        F.circle((tx, ty - r * 0.28), r * 0.04, fill=AMAR)
        if cinturon:
            F.poly([(hx - r * 1.2, hy + r * 1.1), (hx - r * 0.95, hy + r * 0.95), (hx + r * 1.3, hy + r * 2.9), (hx + r * 1.0, hy + r * 3.0)], fill=(40, 42, 48))
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.8, hy + r * 0.1), r * 0.16, r * 0.22, fill=_osc(piel, 0.92))     # orejas
    F.ellipse((hx, hy), r * 0.8, r * 0.94, fill=piel)                                                  # cara
    F.d.chord([*F.P(hx - r * 0.86, hy - r * 1.06), *F.P(hx + r * 0.86, hy - r * 0.02)], 180, 360, fill=pelo)    # pelo corto
    for k in range(-3, 4):
        F.poly([(hx + k * r * 0.22 - r * 0.13, hy - r * 0.78), (hx + k * r * 0.22 + r * 0.04, hy - r * 1.14), (hx + k * r * 0.22 + r * 0.13, hy - r * 0.76)], fill=pelo)
    F.poly([(hx - r * 0.5, hy - r * 0.55), (hx + r * 0.1, hy - r * 0.62), (hx - r * 0.2, hy - r * 0.3)], fill=pelo)   # mechón
    for s_ in (-1, 1): F.circle((hx + s_ * r * 0.48, hy + r * 0.4), r * 0.13, fill=_mix((240, 150, 150), piel, 0.45 + 0.55 * gris))
    up = clamp(ojos)
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.06
        F.line([(hx + s_ * r * 0.16, hy - r * lerp(0.2, 0.34, up)), (hx + s_ * r * 0.48, hy - r * lerp(0.18, 0.3, up))], _osc(pelo, 0.9), r * 0.07)
        if dormido:
            F.arc((ex, ey - r * 0.04), r * 0.14, 20, 160, (60, 40, 34), r * 0.045)
            continue
        wy = lerp(0.13, 0.22, up)
        F.ellipse((ex, ey), r * 0.18, r * wy, fill=_mix((250, 250, 250), (226, 228, 224), gris))
        pr = r * lerp(0.095, 0.055, up)
        px, py = ex + mira[0] * r * 0.07, ey + r * 0.01 + mira[1] * r * 0.04
        F.circle((px, py), pr, fill=(20, 16, 14))
        if ojos_vivos: F.circle((px - pr * 0.35, py - pr * 0.4), pr * 0.32, fill=(255, 255, 255))
    F.ellipse((hx, hy + r * 0.36), r * 0.07, r * 0.05, fill=_osc(piel, 0.8))                             # nariz
    my = hy + r * 0.6
    if ancha > 0.05:                                                                                   # sonrisa demasiado ancha
        sw = lerp(0.3, 0.7, ancha)
        top = [(hx + q * r * sw, my - r * 0.05 * ancha + r * 0.07 * (1 - q * q)) for q in (-1, -0.5, 0, 0.5, 1)]
        low = [(hx + q * r * sw, my + r * (0.1 + 0.28 * ancha + 0.08 * habla * abs(math.sin(t * 14))) * (1 - q * q)) for q in (1, 0.5, 0, -0.5, -1)]
        F.poly(top + low, fill=(24, 8, 12))
        for k in range(-5, 6):
            a = (hx + k * r * sw / 6.2, my + r * 0.06 * (1 - (k / 6.2) ** 2))
            F.line([a, (a[0], a[1] + r * 0.08 * ancha)], (232, 228, 216), r * 0.045)
        F.line(top, _mix((180, 80, 86), (80, 40, 44), gris), r * 0.045)
    elif habla > 0.02:
        o = habla * (0.5 + 0.5 * math.sin(t * 15) * (0.6 + 0.4 * math.sin(t * 4.7)))
        F.ellipse((hx, my + r * 0.04), r * 0.15, r * (0.04 + 0.11 * o), fill=(90, 24, 34))
    elif dormido:
        F.ellipse((hx, my + r * 0.03), r * 0.07, r * 0.06, fill=(110, 40, 46))
    else:
        F.line([(hx - r * 0.2, my - r * 0.03 * sonrisa), (hx, my + r * 0.06 * sonrisa), (hx + r * 0.2, my - r * 0.03 * sonrisa)], (170, 70, 80), r * 0.05)
    return (hx, hy)

# ---------- tu cuarto ----------
WIN2 = (700, 620, 1060, 1180)             # ventana del cuarto (a la derecha)
PX, PY, PR = 330, 1010, 250               # el primo sentado en el colchón
COL_Y = 1560                              # borde del colchón

def cuarto_primo(t, cam, pk=None, py=PY, acostado=False, reloj=None, ventana=True):
    """pk: kwargs de cara_primo (sentado en el colchón); acostado: tapado, de espaldas, de cara a la pared"""
    F = Frame(gradient((70, 52, 76), (26, 20, 34)), cam)
    if ventana:
        x0, y0, x1, y1 = WIN2
        F.rect(x0, y0, x1, y1, fill=(24, 34, 74))
        F.circle((x1 - 90, y0 + 110), 46, fill=(230, 236, 255))                                         # luna
        nieve(F, x0, y0, x1, y1, t, n=26)
        F.rect(x0 - 20, y0 - 20, x1 + 20, y1 + 20, outline=(40, 30, 40), w=26)
        F.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], (40, 30, 40), 16)
        F.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], (40, 30, 40), 16)
        F.rect(x0 - 50, y1 + 10, x1 + 50, y1 + 50, fill=(54, 40, 50))
    luces(F, [(-160, 600), (300, 690), (760, 570), (1240, 660)], t, r=14)
    F.rect(-600, COL_Y + 40, 1700, 3000, fill=(70, 48, 40))                                            # suelo
    for k in range(-6, 16): F.line([(k * 120, COL_Y + 40), (k * 160 - 400, 3000)], (56, 38, 32), 5)
    F.rect(-400, COL_Y - 120, 900, COL_Y + 70, fill=COLCH, outline=(90, 90, 110), w=6)                  # colchón
    if reloj:
        F.rect(880, 1400, 1180, COL_Y + 60, fill=(84, 58, 44), outline=(50, 34, 26), w=5)                # mesita
        reloj_hora(F, 1000, 1340, 0.42, txt=reloj)
    if acostado:                                                                                       # bulto de espaldas
        F.ellipse((-60, COL_Y - 160), 160, 70, fill=(226, 226, 236))                                    # almohada
        F.ellipse((380, COL_Y - 150), 420, 120, fill=_osc(COBIJA, 0.8))
        F.ellipse((380, COL_Y - 170), 400, 100, fill=COBIJA)
        for k in range(4): F.line([(120 + k * 160, COL_Y - 250), (160 + k * 160, COL_Y - 60)], _osc(COBIJA, 0.75), 8)
        F.circle((40, COL_Y - 230), 104, fill=PELON)                                                   # la nuca: solo pelo
        for k in range(5): F.poly([(-40 + k * 40, COL_Y - 320), (-20 + k * 40, COL_Y - 360), (0 + k * 40, COL_Y - 318)], fill=PELON)
        F.ellipse((140, COL_Y - 210), 30, 44, fill=_osc(PIELN, 0.85))                                  # una oreja
        F.ellipse((160, COL_Y - 150), 120, 60, fill=_osc(SUETER, 0.9))                                 # el suéter asomando
        return F
    F.ellipse((60, COL_Y - 150), 200, 70, fill=(226, 226, 236))                                        # almohada
    if pk is not None:
        cara_primo(F, (PX, py), PR, t, **pk)
    F.poly([(-400, COL_Y - 60), (-50, COL_Y - 100), (300, COL_Y - 70), (700, COL_Y - 110), (900, COL_Y - 60), (900, 3000), (-400, 3000)],
           fill=COBIJA)                                                                                # cobija sobre las piernas
    for k in range(5): F.line([(-250 + k * 220, COL_Y - 60), (-200 + k * 220, 2200)], _osc(COBIJA, 0.8), 10)
    return F

def luz_cuarto(img, F, amb=0.5, cara=1.0, ventana=0.6, extra=()):
    L = [(*_scr(F, 330, 700), 900 * F.z, 0.8, CALIDO)]
    if cara > 0: L.append((*_scr(F, PX, PY), 620 * F.z, cara, (255, 220, 170)))
    if ventana > 0: L.append((*_scr(F, 880, 900), 520 * F.z, ventana, LUNA))
    return _luces_multi(img, L + list(extra), amb=amb)

# ---------- la ventana, desde dentro ----------
VW = (90, 560, 990, 1500)

def ventana_primo(t, cam, pk, golpe=0.0, hy=1020, r=300):
    F = Frame(_bokeh_luces("frio"), cam)
    x0, y0, x1, y1 = VW
    nieve(F, x0, y0, x1, y1, t, n=50)
    cara_primo(F, (540, hy), r, t, rim=(120, 140, 200), **pk)
    off = 14 * abs(math.sin(t * 9)) * golpe
    for s_ in (-1, 1): _mano(F, 540 + s_ * 330, y1 - 120 - off, 1.7, piel=PIELN, gris=pk.get("gris", 0.0))
    for r_ in ((-900, -900, x0, 3000), (x1, -900, 2000, 3000), (x0, -900, x1, y0), (x0, y1, x1, 3000)):
        F.rect(*r_, fill=PARED)
    mc = (44, 34, 44)
    F.rect(x0 - 34, y0 - 34, x1 + 34, y0, fill=mc); F.rect(x0 - 34, y0, x0, y1, fill=mc); F.rect(x1, y0, x1 + 34, y1, fill=mc)
    F.rect(x0 - 70, y1, x1 + 70, y1 + 44, fill=_osc(mc, 1.3))                                           # repisa
    for k in range(2): F.line([(x0 + 30, y0 + 200 + k * 70), (x0 + 150 + k * 50, y0 + 40)], (220, 230, 255), 5)   # reflejos
    for cx_, cy_ in ((x0, y1), (x1, y1)):                                                              # escarcha en las esquinas
        F.ellipse((cx_, cy_), 130, 90, fill=(200, 214, 240))
    luces(F, [(x0 - 40, y0 - 50), (540, y0 + 10), (x1 + 40, y0 - 50)], t, r=15)
    return F

# ---------- la foto del carro ----------
_FOTO = {}
def foto_carro():
    """tu primo dormido en la sillita del carro, con la fecha de la cámara: 24/12 23:04 (cacheada)"""
    if "img" not in _FOTO:
        F = Frame(gradient((30, 30, 44), (12, 12, 18)), dict(x=540, y=960, z=1.0))
        F.rect(-200, 300, 640, 900, fill=(20, 30, 60))                                                 # ventanilla
        for i, (x, y, rr, col) in enumerate(((120, 520, 90, (255, 170, 70)), (420, 640, 60, (255, 200, 120)), (560, 420, 40, (255, 150, 60)))):
            F.circle((x, y), rr, fill=col)
        F.rect(-200, 280, 660, 300, fill=(10, 10, 14)); F.rect(640, 280, 660, 960, fill=(10, 10, 14))
        F.ellipse((540, 900), 520, 640, fill=(46, 46, 54))                                             # respaldo de la sillita
        F.ellipse((540, 900), 440, 560, fill=(62, 62, 72))
        cara_primo(F, (560, 960), 250, 0.0, dormido=True, cinturon=True)
        img = F.finish()
        d = ImageDraw.Draw(img)
        d.text((1010, 1250), "24/12  23:04", font=font(76), fill=(255, 150, 40), anchor="rm", stroke_width=4, stroke_fill=(60, 20, 0))
        _FOTO["img"] = img
    return _FOTO["img"]

def foto_mini(w, h):
    key = (int(w), int(h))
    if key not in _FOTO:
        im = foto_carro().crop((60, 560, 1060, 1510))
        _FOTO[key] = im.resize(key, Image.BILINEAR)
    return _FOTO[key]

def celular_grupo(img, cx, cy, w, h, p_foto=1.0, p_txt=1.0, fs=34):
    """tu celular (coordenadas de pantalla) con el grupo de la familia: la foto de la tía y su mensaje"""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(14, 14, 18), outline=(100, 100, 112), width=6)
    sx0, sy0, sx1, sy1 = x0 + 16, y0 + 20, x1 - 16, y1 - 20
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 28, fill=(12, 20, 22))
    hh = fs * 2.4
    d.rectangle((sx0, sy0 + 14, sx1, sy0 + 14 + hh), fill=(22, 28, 32))
    d.ellipse((sx0 + 16, sy0 + 24, sx0 + 16 + hh - 20, sy0 + 4 + hh), fill=(40, 120, 70))
    d.text((sx0 + 6 + hh / 2, sy0 + 14 + hh / 2), "F", font=font(int(fs * 1.1)), fill=(255, 255, 255), anchor="mm")
    d.text((sx0 + hh + 10, sy0 + 14 + hh * 0.36), tr("Familia"), font=font(fs), fill=(240, 240, 244), anchor="lm")
    d.text((sx1 - 14, sy0 + 14 + hh * 0.36), "3:00", font=font(fs), fill=ROJO, anchor="rm")
    d.text((sx0 + hh + 10, sy0 + 14 + hh * 0.74), tr("Tía Rosa"), font=font(int(fs * 0.75)), fill=VERDE, anchor="lm")
    if p_foto <= 0: return img
    a = ease_back(min(1, p_foto))
    bx0, by0 = sx0 + 18, sy0 + hh + 34
    bw = sx1 - sx0 - 60
    ph = int(bw * 0.95)
    th = ph + fs * 3.6
    off = (1 - a) * 40
    d.rounded_rectangle((bx0, by0 + off, bx0 + bw, by0 + th + off), 24, fill=(40, 46, 52))
    if a > 0.5:
        img.paste(foto_mini(bw - 24, ph - 12), (int(bx0 + 12), int(by0 + 12 + off)))
        if p_txt > 0:
            d.text((bx0 + 18, by0 + ph + fs * 0.9 + off), tr("Ya llegamos."), font=font(fs), fill=(240, 240, 240), anchor="lm")
            d.text((bx0 + 18, by0 + ph + fs * 2.3 + off), tr("Se durmió en el carro"), font=font(fs), fill=(240, 240, 240), anchor="lm")
    return img

def _pulgar(img, cx, cy, s=1.0):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - 70 * s, cy - 40 * s, cx + 50 * s, cy + 160 * s), fill=(150, 116, 96))
    return img

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: tu primo sentado en el colchón, mirándote, iluminado por las luces de Navidad; en tu mano, el
    celular con la foto que manda tu tía: el mismo primo, dormido en el carro"""
    k = ease(seg(t, 0, D))
    F = cuarto_primo(t, dict(x=lerp(530, 520, k), y=lerp(1100, 1090, k), z=lerp(1.25, 1.3, k)),
                     pk=dict(ojos=0.55, sonrisa=0.15, ojos_vivos=True, mira=(0.6, 0.0)))
    img = luz_cuarto(F.finish(), F, amb=0.62)
    img = celular_grupo(img, 825, 1010, 400, 610, fs=30)
    img = _pulgar(img, 640, 1220, 0.9)
    return img, dict(grain=6, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def ventana(t, D, fi):
    """medianoche: tu primo pegado al vidrio de tu ventana, con nieve, tocando con las palmas. 'Se me olvidó algo'"""
    k = ease(seg(t, 0, D))
    hb = D * 0.45
    F = ventana_primo(t, dict(x=540, y=lerp(1000, 1020, k), z=lerp(1.0, 1.1, k)),
                      dict(ojos=0.6, sonrisa=0.3, habla=0.8 if t > hb else 0.0, ojos_vivos=False, mira=(0, 0)), golpe=1.0 if t < hb else 0.0)
    img = _luces_multi(F.finish(), [(*_scr(F, 540, 1000), 700 * F.z, 1.0, LUNA)], amb=0.5)
    pops = [ease_back(seg(t, D * q, D * q + 0.18)) for q in (0.05, 0.25)]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((230, 850)[i], (1150, 1080)[i]), tr("¡TOC!"), p, col=(255, 255, 255), fs=100 + 20 * i)
        return im
    return img, dict(grain=8, overlay=ov, tint=((60, 90, 255), 0.05))

def colchon(t, D, fi):
    """le abriste: se acostó en el colchón de espaldas, de cara a la pared, sin moverse. El reloj marca las 12:04"""
    k = ease(seg(t, 0, D))
    F = cuarto_primo(t, dict(x=lerp(260, 300, k), y=lerp(1260, 1290, k), z=lerp(1.15, 1.25, k)), acostado=True, reloj="12:04")
    img = luz_cuarto(F.finish(), F, amb=0.5, cara=0.0, extra=[(*_scr(F, 60, 1330), 500 * F.z, 0.8, CALIDO)])
    return img, dict(grain=8, dark=0.06)

def grupo(t, D, fi):
    """tú en la cama, a oscuras, iluminado por el celular: entra la foto de tu tía en el grupo de la familia"""
    k = ease(seg(t, 0, D))
    pf = seg(t, D * 0.3, D * 0.5)
    F = Frame(gradient((24, 26, 44), (8, 8, 14)), dict(x=540, y=960, z=lerp(1.0, 1.04, k)))
    cara_vc(F, (540, 360), 170, t, "tu", ojos=1.0, miedo=lerp(0.1, 0.5, pf), noche=0.4, mira=(0.0, 0.9))
    img = _luz(F.finish(), 540, 900, 900, amb=0.25)
    img = celular_grupo(img, 540, 1110, 600, 840, p_foto=pf, p_txt=seg(t, D * 0.5, D * 0.6), fs=40)
    return img, dict(grain=8)

def foto(t, D, fi):
    """la foto a pantalla completa: tu primo dormido en la sillita del carro; zoom a la fecha: 23:04"""
    k = ease(seg(t, 0, D))
    zt = ease(seg(t, D * 0.45, D * 0.95))
    base = foto_carro()
    z = lerp(1.0, 1.12, k) + 0.5 * zt
    cx, cy = lerp(540, 790, zt), lerp(960, 1250, zt)
    w_, h_ = W / z, H / z
    x0 = min(max(cx - w_ / 2, 0), W - w_); y0 = min(max(cy - h_ / 2, 0), H - h_)
    img = base.crop((int(x0), int(y0), int(x0 + w_), int(y0 + h_))).resize((W, H), Image.BILINEAR)
    pr = seg(t, D * 0.75, D * 0.9)
    def ov(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((60, 250, 1020, 350), 30, fill=(20, 22, 28), outline=(90, 92, 104), width=4)
        d.text((100, 300), tr("Tía Rosa · Familia"), font=font(44), fill=(240, 240, 244), anchor="lm")
        if pr > 0:                                                                                     # círculo rojo alrededor de la hora
            q = ease_back(pr)
            cxs, cys = (800 - x0) * W / w_, (1250 - y0) * H / h_
            d.ellipse((cxs - 260 * q * z, cys - 80 * q * z, cxs + 260 * q * z, cys + 80 * q * z), outline=ROJO, width=10)
        return im
    return img, dict(grain=7, overlay=ov, dark=0.05)

def cruje(t, D, fi):
    """detrás de ti, el colchón cruje: tu primo se incorpora despacio en la oscuridad, sin parpadear. 3:00"""
    k = ease(seg(t, 0, D))
    st = ease(seg(t, D * 0.15, D * 0.85))
    F = cuarto_primo(t, dict(x=lerp(440, 380, st), y=lerp(1250, 1100, st), z=lerp(1.2, 1.4, k)),
                     pk=dict(ojos=1.0, sonrisa=0.0, ojos_vivos=False, gris=0.2 * st), py=lerp(1560, PY, st), reloj="3:00")
    img = luz_cuarto(F.finish(), F, amb=0.32, cara=0.5 * st, ventana=0.8)
    hit = max(0.0, 1 - abs(t - D * 0.18) / 0.1)
    return img, dict(grain=10, tint=((60, 90, 255), 0.06), flash=((255, 255, 255), 0.1 * hit), dark=0.08)

def pregunta(t, D, fi):
    """de cerca: tu primo sentado en el colchón, ojos abiertos de más y sin brillo: 'Vine por lo que se me olvidó'"""
    k = ease(seg(t, 0, D))
    hb = D * 0.38
    F = cuarto_primo(t, dict(x=PX + 20, y=lerp(1180, 1150, k), z=lerp(1.6, 1.8, k)),
                     pk=dict(ojos=1.0, sonrisa=0.0, habla=0.8 if t > hb else 0.0, ojos_vivos=False, gris=0.25 + 0.15 * k), ventana=False)
    img = luz_cuarto(F.finish(), F, amb=0.34, cara=0.9, ventana=0.0)
    return img, dict(grain=10, tint=((255, 0, 30), 0.03 + 0.04 * k))

def eres(t, D, fi):
    """la sonrisa se le estira y una mano gris se acerca a la cámara (a ti): lo que se le olvidó eres tú"""
    k = ease(seg(t, 0, D))
    sm = seg(t, D * 0.1, D * 0.6)
    F = cuarto_primo(t, dict(x=PX + 20, y=lerp(1150, 1120, k), z=lerp(1.8, 2.0, k)),
                     pk=dict(ojos=1.0, ancha=sm, ojos_vivos=False, gris=0.4 + 0.3 * sm, sonrisa=0.0), ventana=False)
    mk = ease(seg(t, D * 0.45, D))
    _mano(F, lerp(560, 480, mk), lerp(1700, 1480, mk), lerp(1.6, 3.2, mk), piel=PIELN, gris=0.75)
    img = luz_cuarto(F.finish(), F, amb=0.3, cara=0.9, ventana=0.0)
    return img, dict(grain=11, tint=((255, 0, 30), 0.05 + 0.1 * sm), glitch=0.2 if abs(t - D * 0.62) < 0.06 else 0.0)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 DUERME CONTIGO"), 200, 64, (255, 255, 255)), (tr("ALGUIEN QUE SE FUE…"), 280, 64, (255, 255, 255)),
                             (tr("NO LE PREGUNTES"), 420, 100, (255, 40, 50)), (tr("CÓMO VOLVIÓ"), 545, 110, (255, 40, 50))):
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

def final(t, D, fi):
    """tu primo sentado en el colchón, gris, con la sonrisa demasiado ancha, y la foto del carro en tu celular. La regla"""
    F = cuarto_primo(t, dict(x=560, y=780, z=1.0), pk=dict(ojos=1.0, ancha=0.9, gris=0.6, ojos_vivos=False, sonrisa=0.0), reloj=None)
    img = luz_cuarto(F.finish(), F, amb=0.36, cara=0.9, ventana=0.5)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    img = celular_grupo(img, 860, 1360, 330, 500, fs=24)
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), dark=0.2, glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, ventana=ventana, colchon=colchon, grupo=grupo, foto=foto, cruje=cruje, pregunta=pregunta, eres=eres, final=final)
PAUSA = dict(dos=0.25, ventana=0.25, colchon=0.2, grupo=0.15, foto=0.3, cruje=0.3, pregunta=0.3, eres=0.35, final=1.2)
