"""Si oyes esto a las 3AM — 54: "El brindis de las 12". Nochevieja: tu familia brinda a las doce y mamá lo graba.
Son seis… y en el video chocan siete copas. Entre los gritos, una voz ronca: "Nos vemos a las tres". A las tres bajas al
comedor y vuelves a ver el video: la séptima copa la sostiene una mano gris detrás de tu silla. Estás sentado en esa
misma silla. Detrás de ti, alguien choca su copa con tu vaso.
Piezas nuevas reutilizables: copa (copa de champán con burbujas), brazo_gris (brazo flaco y gris de dedos largos que
sostiene una copa), mesa_brindis (la familia de seis brindando en Nochevieja, tú delante con tu silla y una mano gris
que asoma por detrás del respaldo), comedor_noche (tú solo en el comedor a las 3, iluminado por el celular, con tu
silla y la oscuridad detrás) y celular_video (el chat de la familia con el video del brindis)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas3am24 import reloj_hora
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am48 import cara_vc, GENTE, _luz, confeti
from escenas3am50 import _bokeh_luces
from escenas3am51 import _luces_multi

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 210, 150)
AZULC = (150, 190, 255)
GRISM = (150, 152, 158)
VIDRIO = (226, 238, 246)
CHAMPAN = (250, 214, 96)
MADERA = (96, 60, 40)
MANTEL = (236, 228, 214)

GENTE.setdefault("tio", dict(pelo=(30, 26, 24), piel=(214, 170, 136), ropa=(40, 120, 90), fondo=((60, 90, 80), (30, 50, 44)), nombre="Tío"))
GENTE.setdefault("prima", dict(pelo=(110, 60, 34), piel=(244, 214, 190), ropa=(240, 170, 40), fondo=((60, 90, 80), (30, 50, 44)), nombre="Prima"))

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- piezas ----------
def copa(F, x, y, s=1.0, lleno=0.6, t=0.0, gris=0.0):
    """copa de champán; (x, y) = centro del cáliz"""
    v = _mix(VIDRIO, (120, 124, 134), gris)
    F.poly([(x - 30 * s, y - 56 * s), (x + 30 * s, y - 56 * s), (x + 20 * s, y + 30 * s), (x - 20 * s, y + 30 * s)], fill=v, outline=_osc(v, 0.7), w=3 * s)
    ly = y + 30 * s - 86 * s * lleno
    q = (ly - (y - 56 * s)) / (86 * s)
    F.poly([(x - lerp(30, 20, q) * s + 4 * s, ly), (x + lerp(30, 20, q) * s - 4 * s, ly), (x + 17 * s, y + 26 * s), (x - 17 * s, y + 26 * s)],
           fill=_mix(CHAMPAN, (110, 100, 80), gris))
    for i in range(4):                                                                                  # burbujas
        by = y + 24 * s - ((t * 60 * s + i * 23 * s) % (y + 24 * s - ly + 1))
        F.circle((x - 8 * s + i * 5 * s, by), 2.6 * s, fill=(255, 250, 220))
    F.line([(x - 20 * s, y - 46 * s), (x - 13 * s, y + 18 * s)], (255, 255, 255), 4 * s)                # brillo
    F.line([(x, y + 30 * s), (x, y + 92 * s)], v, 7 * s)
    F.ellipse((x, y + 94 * s), 26 * s, 7 * s, fill=v, outline=_osc(v, 0.7), w=2 * s)

def mano_copa(F, x, y, s, piel):
    """mano que sujeta el pie de una copa (x, y = el pie)"""
    F.ellipse((x, y + 70 * s), 24 * s, 28 * s, fill=piel, outline=_osc(piel, 0.75), w=2 * s)

def brazo_gris(F, base, codo, mano, s=1.0, con_copa=True, t=0.0):
    """brazo flaco, larguísimo y gris (base → codo → mano). Si con_copa, los dedos largos rodean el pie de una copa"""
    F.line([base, codo, mano], (90, 0, 10), 50 * s); F.line([base, codo, mano], (20, 20, 24), 42 * s); F.line([base, codo, mano], GRISM, 32 * s)
    ang = math.atan2(mano[1] - codo[1], mano[0] - codo[0])
    F.ellipse(mano, 30 * s, 26 * s, fill=GRISM, outline=(20, 20, 24), w=4 * s)
    for j in range(4):                                                                                  # dedos largos
        da = ang + (j - 1.5) * 0.35
        p1 = (mano[0] + math.cos(da) * 44 * s, mano[1] + math.sin(da) * 44 * s)
        p2 = (p1[0] + math.cos(da - 0.9) * 34 * s, p1[1] + math.sin(da - 0.9) * 34 * s)
        F.line([mano, p1, p2], (20, 20, 24), 15 * s); F.line([mano, p1, p2], GRISM, 9 * s)
    if con_copa:
        copa(F, mano[0] + math.cos(ang) * 40 * s, mano[1] + math.sin(ang) * 40 * s - 92 * s, s, lleno=0.6, t=t, gris=0.25)

# coordenadas del brindis (mundo = pantalla con cam 540/960/1)
FAM = [("abuela", 115), ("papa", 325), ("prima", 540), ("mama", 755), ("tio", 965)]
FY, FR = 880, 86
TUX, TUY, TUR = 540, 1250, 210
COPAS = {"tu": 250, "abuela": 330, "papa": 410, "prima": 490, "mama": 570, "tio": 660, "gris": 750}
CY = 740
SILLA = (300, 1060, 780)                    # x0, y de arriba, x1

def copa_pos(quien, t, junta=1.0):
    x = COPAS[quien]
    x = lerp(540 + (x - 540) * 1.5, x, junta)
    return x, CY + 6 * math.sin(t * 3 + x * 0.05)

def mesa_brindis(t, cam, junta=1.0, gris=1.0, fiesta=1.0, tu_kw=None, mano_k=1.0):
    """la familia de seis brindando a medianoche, tú delante con tu silla. fiesta 0-1: risas y luces; mano_k: lo que asoma
    el brazo gris por detrás del respaldo de tu silla"""
    F = Frame(_bokeh_luces("calido"), cam)
    luces(F, [(-120, 200), (300, 250), (760, 190), (1200, 260)], t, r=15)
    for q, x in FAM:                                                                                    # la familia
        cara_vc(F, (x, FY), FR, t, q, ojos=1.0, sonrisa=lerp(0.3, 1.0, fiesta), gorro=q in ("abuela", "tio"), mira=(0, -0.4))
    F.rect(-300, 985, 1400, 1400, fill=MANTEL)                                                          # la mesa
    F.rect(-300, 985, 1400, 1005, fill=_osc(MANTEL, 0.86))
    for x in (120, 330, 750, 960): F.ellipse((x, 1040), 90, 22, fill=(250, 250, 250), outline=(200, 196, 186), w=3)   # platos
    for i in range(12): F.circle((60 + i * 88, 1090 + 10 * (i % 2)), 10, fill=(90, 40, 120))            # uvas
    for q, x in FAM:                                                                                    # sus brazos
        g = GENTE[q]
        cx, cy = copa_pos(q, t, junta)
        sh = (x + (1 if cx > x else -1) * FR * 0.9, FY + FR * 1.6)
        F.line([sh, (cx, cy + 70)], g["ropa"], 30)
        mano_copa(F, cx, cy, 1.0, g["piel"])
    if gris > 0:                                                                                        # el brazo gris, por detrás de tu silla
        cx, cy = copa_pos("gris", t, junta)
        m = ease(mano_k)
        hand = (lerp(790, cx, m), lerp(1200, cy + 110, m))
        brazo_gris(F, (757, 1600), (757, lerp(1250, 1015, m)), hand, 1.25, con_copa=False, t=t)
    x0, y0, x1 = SILLA                                                                                  # el respaldo de tu silla
    F.rect(x0, y0, x0 + 46, 2000, fill=MADERA, outline=_osc(MADERA, 0.6), w=4)
    F.rect(x1 - 46, y0, x1, 2000, fill=MADERA, outline=_osc(MADERA, 0.6), w=4)
    F.rect(x0 - 10, y0 - 10, x1 + 10, y0 + 46, fill=_osc(MADERA, 1.15), outline=_osc(MADERA, 0.6), w=4)
    kw = dict(ojos=1.0, sonrisa=lerp(0.3, 1.0, fiesta), mira=(0, -0.6))
    kw.update(tu_kw or {})
    cara_vc(F, (TUX, TUY), TUR, t, "tu", **kw)                                                          # tú
    cx, cy = copa_pos("tu", t, junta)
    F.line([(TUX - TUR * 1.25, TUY + TUR * 1.5), (cx, cy + 70)], GENTE["tu"]["ropa"], 44)
    mano_copa(F, cx, cy, 1.1, GENTE["tu"]["piel"])
    for q in COPAS:                                                                                     # las siete copas
        if q == "gris" and gris <= 0: continue
        cx, cy = copa_pos(q, t, junta)
        copa(F, cx, cy, 1.0, t=t, gris=0.25 if q == "gris" else 0.0)
    if gris > 0:                                                                                        # los dedos grises, por encima del pie
        cx, cy = copa_pos("gris", t, junta)
        m = ease(mano_k)
        hand = (lerp(790, cx, m), lerp(1200, cy + 110, m))
        for j in range(3):
            F.line([(hand[0] - 20 + j * 8, hand[1]), (cx - 18 + j * 14, cy + 70)], (20, 20, 24), 13)
            F.line([(hand[0] - 20 + j * 8, hand[1]), (cx - 18 + j * 14, cy + 70)], GRISM, 8)
    img = F.finish()
    return img, F

_THUMB = {}
def thumb(w, h):
    key = (int(w), int(h))
    if key not in _THUMB:
        im, _ = mesa_brindis(0.3, dict(x=540, y=860, z=1.0))
        im = im.crop((0, 470, 1080, 1550)).resize(key, Image.BILINEAR)
        _THUMB[key] = im
    return _THUMB[key]

def celular_video(img, cx, cy, w, h, p_vid=1.0, fs=34, hora="0:04"):
    """tu celular con el grupo de la familia: mamá sube el video del brindis"""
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
    d.text((sx1 - 14, sy0 + 14 + hh * 0.36), hora, font=font(fs), fill=(200, 200, 210), anchor="rm")
    d.text((sx0 + hh + 10, sy0 + 14 + hh * 0.74), tr("Mamá"), font=font(int(fs * 0.75)), fill=(240, 120, 170), anchor="lm")
    if p_vid <= 0: return img
    a = ease_back(min(1, p_vid))
    bx0, by0 = sx0 + 18, sy0 + hh + 40
    bw = sx1 - sx0 - 50
    ph = int(bw * 1.0)
    off = (1 - a) * 40
    d.rounded_rectangle((bx0, by0 + off, bx0 + bw, by0 + ph + fs * 2.4 + off), 24, fill=(40, 46, 52))
    if a > 0.5:
        img.paste(thumb(bw - 24, ph - 12), (int(bx0 + 12), int(by0 + 12 + off)))
        pcx, pcy, pr = bx0 + bw / 2, by0 + ph / 2 + off, fs * 1.6
        d.ellipse((pcx - pr, pcy - pr, pcx + pr, pcy + pr), fill=(0, 0, 0, 150))
        d.polygon([(pcx - pr * 0.35, pcy - pr * 0.5), (pcx - pr * 0.35, pcy + pr * 0.5), (pcx + pr * 0.55, pcy)], fill=(255, 255, 255))
        d.text((bx0 + 18, by0 + ph + fs * 1.2 + off), tr("¡Feliz año, familia!"), font=font(fs), fill=(240, 240, 240), anchor="lm")
    return img

def comedor_noche(t, cam, tu_kw=None, mano=0.0, vaso=True, reloj="3:00"):
    """tú solo en el comedor a las 3, sentado en tu silla, iluminado por el celular. Detrás, la oscuridad.
    mano 0-1: el brazo gris sale de detrás del respaldo con su copa hacia tu vaso"""
    F = Frame(gradient((20, 22, 36), (6, 6, 10)), cam)
    F.rect(-400, -400, 1500, 1500, fill=(22, 24, 38))                                                   # pared
    luces(F, [(-120, 300), (300, 360), (760, 290), (1200, 360)], t, r=13, k=0.25)
    if reloj: reloj_hora(F, 860, 640, 0.55, txt=reloj)
    x0, y0, x1 = 290, 900, 790                                                                          # respaldo
    if mano > 0:                                                                                        # el brazo, detrás del respaldo
        m = ease(mano)
        hand = (lerp(830, 805, m), lerp(960, 1300, m))
        brazo_gris(F, (870, 1600), (lerp(900, 930, m), lerp(900, 860, m)), hand, 1.05, con_copa=False)
    F.rect(x0, y0, x0 + 50, 2000, fill=_osc(MADERA, 0.6)); F.rect(x1 - 50, y0, x1, 2000, fill=_osc(MADERA, 0.6))
    F.rect(x0 - 10, y0 - 10, x1 + 10, y0 + 50, fill=_osc(MADERA, 0.7))
    kw = dict(ojos=1.0, miedo=0.2, noche=0.5, mira=(0, 0.9))
    kw.update(tu_kw or {})
    cara_vc(F, (540, 1080), 240, t, "tu", **kw)
    F.rect(-300, 1380, 1400, 2400, fill=_osc(MANTEL, 0.35))                                             # la mesa
    F.rect(470, 1330, 610, 1420, fill=(20, 22, 30), outline=(90, 90, 100), w=5)                         # el celular
    if vaso:                                                                                            # tu vaso de agua
        F.poly([(700, 1250), (780, 1250), (770, 1390), (710, 1390)], fill=(150, 170, 200), outline=(200, 214, 236), w=4)
        F.rect(712, 1300, 768, 1384, fill=(120, 150, 196))
    if mano > 0:
        m = ease(mano)
        hand = (lerp(830, 805, m), lerp(960, 1300, m))
        copa(F, hand[0] - 22, hand[1] - 102, 1.05, lleno=0.6, t=t, gris=0.35)
        F.ellipse(hand, 30 * 1.05, 26 * 1.05, fill=GRISM, outline=(20, 20, 24), w=4)
        for j in range(3): F.line([hand, (hand[0] - 40, hand[1] - 20 + j * 12)], GRISM, 9)
    img = F.finish()
    L = [(*_scr(F, 540, 1300), 560 * F.z, 1.0, AZULC), (*_scr(F, 860, 640), 260 * F.z, 0.6, (255, 60, 60))]
    if mano > 0: L.append((*_scr(F, 830, 1150), 420 * F.z, 0.8, (200, 210, 230)))
    img = _luces_multi(img, L, amb=0.22)
    return img, F

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TU VIDEO"), 200, 64, (255, 255, 255)), (tr("TIENE UNA COPA DE MÁS…"), 280, 64, (255, 255, 255)),
                             (tr("NO MIRES DETRÁS"), 420, 110, (255, 40, 50)), (tr("DE TU SILLA"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ MIRARÍAS?")
    fs = 70
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _pausa_ui(img, prog=0.4, pausa=True):
    d = ImageDraw.Draw(img)
    d.rectangle((60, 1400, 1020, 1410), fill=(90, 90, 96))
    d.rectangle((60, 1400, 60 + 960 * prog, 1410), fill=(255, 40, 60))
    d.ellipse((60 + 960 * prog - 16, 1389, 60 + 960 * prog + 16, 1421), fill=(255, 40, 60))
    if pausa:
        d.rounded_rectangle((70, 1330, 96, 1380), 4, fill=(255, 255, 255)); d.rounded_rectangle((110, 1330, 136, 1380), 4, fill=(255, 255, 255))
    return img

# ---------- escenas ----------
def brindis(t, D, fi):
    """primer fotograma: la familia de seis brindando a medianoche, caras grandes y alegres, tú delante; siete copas
    chocan arriba y la séptima la sostiene un brazo gris que sale de detrás de tu silla"""
    k = ease(seg(t, 0, D))
    img, F = mesa_brindis(t, dict(x=540, y=lerp(960, 930, k), z=lerp(1.0, 1.06, k)), junta=ease(seg(t, 0.0, 0.35)))
    img = confeti(img, t, n=40)
    hit = max(0.0, 1 - abs(t - 0.35) / 0.12)
    return img, dict(grain=5, flash=((255, 255, 255), 0.15 * hit))

def video(t, D, fi):
    """tú en la cama tras la fiesta: el celular con el grupo de la familia; mamá sube el video del brindis"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((40, 30, 50), (12, 10, 18)), dict(x=540, y=960, z=lerp(1.0, 1.04, k)))
    cara_vc(F, (540, 360), 170, t, "tu", ojos=1.0, sonrisa=0.4, gorro=True, noche=0.2, mira=(0.0, 0.9))
    img = _luz(F.finish(), 540, 900, 1000, amb=0.45, col=CALIDO)
    img = celular_video(img, 540, 1130, 640, 860, p_vid=seg(t, D * 0.15, D * 0.4), fs=40)
    return img, dict(grain=6)

def voz(t, D, fi):
    """el video del brindis, reproduciéndose: risas, confeti, la cámara que tiembla. Una voz ronca que nadie reconoce"""
    k = ease(seg(t, 0, D))
    sh = 8 * math.sin(t * 13) * (1 - seg(t, D * 0.5, D * 0.6))
    hb = D * 0.45
    img, F = mesa_brindis(t, dict(x=420 + sh, y=lerp(950, 930, k), z=lerp(1.25, 1.35, k)), fiesta=1.0 if t < hb else 0.6)
    img = confeti(img, t, n=50)
    img = _pausa_ui(img, prog=lerp(0.2, 0.5, t / D), pausa=False)
    if t > hb:
        img = _luz(img, 540, 900, 1300, amb=0.6, col=(255, 60, 60))
    return img, dict(grain=7, tint=((255, 0, 30), 0.05 * seg(t, hb, hb + 0.3)))

def tres(t, D, fi):
    """3:00. El comedor a oscuras; tú, sentado en tu silla, con la cara iluminada por el celular"""
    k = ease(seg(t, 0, D))
    img, F = comedor_noche(t, dict(x=540, y=lerp(1000, 1040, k), z=lerp(1.0, 1.08, k)), tu_kw=dict(miedo=0.1))
    return img, dict(grain=8, dark=0.04)

def cuentas(t, D, fi):
    """el video en pausa, de cerca: las copas. Números que saltan sobre cada una: 1…6 y el 7 en rojo"""
    k = ease(seg(t, 0, D))
    cam = dict(x=lerp(500, 490, k), y=lerp(850, 830, k), z=lerp(1.45, 1.6, k))
    img, F = mesa_brindis(0.3, cam, fiesta=0.7)
    img = _pausa_ui(img, prog=0.5)
    d = ImageDraw.Draw(img)
    orden = sorted(COPAS, key=COPAS.get)
    t0, t1 = D * 0.18, D * 0.8
    for i, q in enumerate(orden):
        ti = lerp(t0, t1, i / 6)
        p = ease_back(seg(t, ti, ti + 0.2))
        x, y = copa_pos(q, 0.3)
        sx, sy = _scr(F, x, y - 130)
        _pop(d, (sx, sy - (40 if i % 2 else 0)), str(i + 1), p, col=ROJO if i == 6 else AMAR, fs=110 if i == 6 else 90)
    return img, dict(grain=7, tint=((255, 0, 30), 0.06 * seg(t, t1, t1 + 0.2)))

def mano(t, D, fi):
    """zoom del video siguiendo el brazo gris hasta detrás del respaldo de tu silla; círculo rojo"""
    z = ease(seg(t, 0, D * 0.6))
    cam = dict(x=lerp(640, 760, z), y=lerp(830, 1060, z), z=lerp(1.6, 2.3, z))
    img, F = mesa_brindis(0.3, cam, fiesta=0.5, tu_kw=dict(sonrisa=0.6))
    img = _pausa_ui(img, prog=0.5)
    pr = seg(t, D * 0.55, D * 0.75)
    if pr > 0:
        d = ImageDraw.Draw(img); q = ease_back(pr)
        cx, cy = _scr(F, 757, 1060)
        d.ellipse((cx - 230 * q, cy - 190 * q, cx + 230 * q, cy + 190 * q), outline=ROJO, width=12)
    return img, dict(grain=8, dark=0.08 * z, tint=((255, 0, 30), 0.05 * pr))

def silla(t, D, fi):
    """tú, en esa misma silla, levantas la vista del celular: ojos abiertos de miedo. Detrás, la oscuridad"""
    k = ease(seg(t, 0, D))
    m = seg(t, D * 0.2, D * 0.7)
    img, F = comedor_noche(t, dict(x=540, y=lerp(1060, 1080, k), z=lerp(1.3, 1.45, k)),
                           tu_kw=dict(miedo=lerp(0.3, 1.0, m), mira=(0, lerp(0.9, 0.0, m)), tiembla=m), reloj=None)
    return img, dict(grain=9, dark=0.06)

def clin(t, D, fi):
    """el brazo gris sale de detrás de tu silla y choca su copa con tu vaso: ¡CLIN!"""
    k = ease(seg(t, 0, D))
    mk = seg(t, D * 0.1, D * 0.6)
    img, F = comedor_noche(t, dict(x=lerp(560, 600, k), y=lerp(1080, 1100, k), z=lerp(1.3, 1.5, k)),
                           tu_kw=dict(miedo=1.0, mira=(0.9, 0.3), tiembla=1.0), mano=mk, reloj=None)
    hit = seg(t, D * 0.6, D * 0.65)
    def ov(im):
        _pop(ImageDraw.Draw(im), (760, 600), tr("¡CLIN!"), ease_back(seg(t, D * 0.6, D * 0.75)), col=(255, 255, 255), fs=130)
        return im
    return img, dict(grain=10, overlay=ov, tint=((255, 0, 30), 0.04 + 0.08 * hit), glitch=0.25 if abs(t - D * 0.62) < 0.05 else 0.0)

def final(t, D, fi):
    """tú en tu silla con el brazo gris y su copa junto a tu vaso. La regla"""
    img, F = comedor_noche(t, dict(x=560, y=900, z=1.0), tu_kw=dict(miedo=1.0, mira=(0.9, 0.3)), mano=1.0, reloj=None)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), dark=0.15, glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(brindis=brindis, video=video, voz=voz, tres=tres, cuentas=cuentas, mano=mano, silla=silla, clin=clin, final=final)
PAUSA = dict(brindis=0.25, video=0.15, voz=0.3, tres=0.2, cuentas=0.3, mano=0.3, silla=0.25, clin=0.35, final=1.2)
