"""Si oyes esto a las 3AM — 35: "Los walkies de los primos". Nochebuena: duermes en el suelo con tus cuatro primos, en cinco
colchones. A las tres, una vocecita por el walkie: "¿Cuántos somos? Yo cuento seis". Los cinco walkies están en la mesa. Cuentas los
bultos: seis. La voz pide nombres; tus primos contestan dormidos. Dices el tuyo. El sexto bulto se sienta y lo repite con tu voz.
"Listo. Ya somos cinco". Tu colchón está vacío.
Piezas nuevas reutilizables: suelo_primos (vista cenital: cinco colchones en el suelo, primos dormidos, el sexto bulto envuelto en
una sábana gris con el pelo negro asomando, guirnalda de Navidad y la mesita con los walkies y el reloj), walkie_arriba / walkie_lado
(walkie de juguete visto desde arriba y de frente, con LED y ondas), burbuja (bocadillo con texto o con un garabato = "tu nombre"),
numero_pop (número que salta encima de un bulto)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am2 import cara_palida, PIEL
from escenas3am24 import ojos_ir, reloj_hora

ROJO = (255, 40, 40)
CALIDA = (255, 196, 140)
PIELC = (240, 232, 222)
SABANA = (176, 176, 172)
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient((30, 24, 30), (14, 10, 14)), "m": gradient((16, 12, 18), (4, 4, 6))}[k]
    return _BG[k]

# ---------- disposición (vista cenital) ----------
COL_Y0, COL_Y1 = 640, 1240                  # colchones
MW = 160
XS = [140, 314, 572, 746, 920]               # 4 primos + tú (índice 2)
TU_I = 2
SX = 443                                     # el hueco donde está el sexto
PRIMOS = [("Sofi", (230, 90, 110), (60, 40, 30)), ("Mateo", (70, 120, 210), (30, 26, 24)), (None, (60, 160, 130), (90, 56, 36)),
          ("Lucas", (230, 170, 50), (150, 90, 40)), ("Vale", (160, 100, 220), (40, 30, 26))]
WALKIE_C = [(230, 170, 40), (220, 60, 60), (60, 150, 230), (90, 190, 90), (240, 120, 40)]
TAB_Y = 1355
WX = [340, 420, 500, 580, 660]
RELOJ = (820, TAB_Y)

def _osc(c, k): return tuple(int(v * k) for v in c)

def walkie_arriba(F, x, y, s=1.0, col=(230, 170, 40), led=0.0):
    """walkie de juguete visto desde arriba: cuerpo, rejilla, antena y LED"""
    F.rect(x - 8 * s, y - 92 * s, x + 8 * s, y - 50 * s, fill=(24, 24, 28))                     # antena
    F.rect(x - 28 * s, y - 56 * s, x + 28 * s, y + 56 * s, fill=col, outline=_osc(col, 0.5), w=3 * s)
    F.rect(x - 20 * s, y - 20 * s, x + 20 * s, y + 40 * s, fill=(30, 30, 34))
    for k in range(5): F.line([(x - 14 * s, y - 12 * s + k * 11 * s), (x + 14 * s, y - 12 * s + k * 11 * s)], (70, 70, 76), 3 * s)
    F.circle((x, y - 38 * s), 7 * s, fill=ROJO if led > 0.5 else (70, 20, 20))
    return (x, y - 38 * s)

def walkie_lado(F, x, y, s=1.0, col=(230, 170, 40), led=0.0, onda=0.0, t=0.0):
    """walkie de juguete de frente (de pie): y = base. Devuelve el LED"""
    F.rect(x + 40 * s, y - 640 * s, x + 66 * s, y - 380 * s, fill=(26, 26, 30))                 # antena
    F.circle((x + 53 * s, y - 640 * s), 16 * s, fill=(26, 26, 30))
    F.rect(x - 110 * s, y - 420 * s, x + 110 * s, y, fill=col, outline=_osc(col, 0.45), w=6 * s)
    F.rect(x - 130 * s, y - 330 * s, x - 110 * s, y - 220 * s, fill=_osc(col, 0.6))           # botón de hablar
    F.rect(x - 80 * s, y - 300 * s, x + 80 * s, y - 70 * s, fill=(28, 28, 32))
    for k in range(7): F.line([(x - 62 * s, y - 280 * s + k * 32 * s), (x + 62 * s, y - 280 * s + k * 32 * s)], (70, 70, 78), 7 * s)
    F.circle((x - 60 * s, y - 370 * s), 16 * s, fill=ROJO if led > 0.5 else (70, 20, 20))
    F.rect(x + 0 * s, y - 392 * s, x + 80 * s, y - 348 * s, fill=(30, 40, 36))
    if onda > 0:
        for k in range(3):
            ph = (t * 1.6 + k / 3) % 1
            F.arc((x, y - 185 * s), (140 + 260 * ph) * s, 200, 340, _osc((255, 120, 120), onda * (1 - ph)), 10 * s)
    return (x - 60 * s, y - 370 * s)

def burbuja(F, x, y, txt=None, p=1.0, rojo=False, w=170, garabato=False, t=0.0):
    """bocadillo; txt=None + garabato -> una palabra ilegible (tu nombre)"""
    if p <= 0: return
    q = ease_back(min(1, p))
    hw, hh = w / 2 * q, 46 * q
    fill = (255, 230, 230) if rojo else (250, 250, 252)
    F.poly([(x - 16 * q, y + hh - 4), (x + 12 * q, y + hh - 4), (x - 20 * q, y + hh + 30 * q)], fill=fill)
    F.rect(x - hw, y - hh, x + hw, y + hh, fill=fill, outline=(200, 30, 40) if rojo else (40, 40, 50), w=4)
    if q < 0.8: return
    if garabato:
        pts = [(x - hw + 22 + i * (2 * hw - 44) / 24, y + 14 * math.sin(i * 1.7 + (t * 6 if rojo else 0)) * (1 if i % 3 else 0.4)) for i in range(25)]
        F.line(pts, (200, 20, 30) if rojo else (30, 30, 40), 6)
    elif txt:
        F.text((x, y), txt, 40, (200, 20, 30) if rojo else (30, 30, 40))

def numero_pop(img, F, x, y, n, p, rojo=False):
    """número grande que salta encima de un bulto (pintado después de la luz, nítido)"""
    if p <= 0: return img
    d = ImageDraw.Draw(img)
    px, py = F.P(x, y); px, py = px / S, py / S
    fs = int((130 if rojo else 96) * ease_back(min(1, p)) * F.z) + 1
    d.text((px, py), str(n), font=font(fs), fill=(255, 40, 50) if rojo else (255, 255, 255), anchor="mm",
           stroke_width=max(2, int(9 * F.z)), stroke_fill=(0, 0, 0))
    return img

def cabeza(F, x, y, pelo, cara="closed", r=40, gira=0.0):
    F.circle((x, y), r + 4, fill=(10, 10, 14))
    F.circle((x, y), r, fill=PIELC)
    F.d.chord([*F.P(x - r - 2, y - r - 4), *F.P(x + r + 2, y + r * 0.6)], 180, 360, fill=pelo)
    ex = gira * 10
    if cara == "closed":
        for dx in (-13, 13): F.line([(x + ex + dx - 7, y + 6), (x + ex + dx + 7, y + 6)], (30, 26, 30), 4)
    else:
        for dx in (-13, 13):
            F.circle((x + ex + dx, y + 4), 8, fill=(20, 20, 26)); F.circle((x + ex + dx + 2, y + 2), 2.5, fill=(255, 255, 255))
        if cara in ("scared", "talk"):
            o = 6 + (5 * abs(math.sin(gira * 40)) if cara == "talk" else 3)
            F.ellipse((x + ex, y + 24), 8, o, fill=(20, 20, 26))

def colchon(F, x, t, i, primo=True, cara="closed", pelo=(60, 40, 30), col=(200, 80, 90), vacio=False, gira=0.0, resp=1.0):
    F.rect(x - MW / 2, COL_Y0, x + MW / 2, COL_Y1, fill=(132, 134, 152), outline=(70, 70, 86), w=4)
    F.rect(x - MW / 2 + 10, COL_Y0 + 14, x + MW / 2 - 10, COL_Y0 + 104, fill=(214, 214, 222), outline=(150, 150, 166), w=3)   # almohada
    if vacio:
        F.ellipse((x, COL_Y0 + 62), 34, 20, fill=(180, 180, 192))                                    # hueco en la almohada
        F.poly([(x - MW / 2 + 6, 980), (x + MW / 2 - 6, 1010), (x + MW / 2 - 6, COL_Y1 - 6), (x - MW / 2 + 6, COL_Y1 - 6)],
               fill=_osc(col, 0.55))                                                                 # cobija tirada, plana
        return None
    b = 1 + 0.025 * math.sin(t * 2.2 + i * 1.3) * resp
    F.ellipse((x, 990), 74, 232 * b, fill=_osc(col, 0.75))
    F.rect(x - 74, 800, x + 74, 1180, fill=_osc(col, 0.75))
    F.ellipse((x, 960), 62, 190 * b, fill=col)
    F.rect(x - 76, 778, x + 76, 812, fill=tuple(min(255, int(v * 1.25 + 30)) for v in col))         # doblez de la cobija
    if primo:
        cabeza(F, x, COL_Y0 + 62, pelo, cara=cara, gira=gira)
        F.rect(x - 76, 790, x + 76, 812, fill=tuple(min(255, int(v * 1.25 + 30)) for v in col))
    return (x, COL_Y0 + 62)

def sexto_bulto(F, t, x=SX, sube=0.0, destapa=0.0, verde=False):
    """el sexto: más largo que los demás, envuelto en una sábana gris, sin moverse; asoma pelo negro por arriba.
    sube: la cabeza se levanta bajo la sábana; destapa: la sábana resbala y deja ver la cara"""
    col = (60, 160, 130) if verde else SABANA
    top = COL_Y0 - 60
    for k in range(6):                                                                              # pelo negro por el suelo
        a = -0.9 + k * 0.36
        F.line([(x + k * 6 - 15, top + 30), (x + math.sin(a) * 70, top - 60 - 20 * (k % 2)), (x + math.sin(a) * 90 + 10, top - 110)], (12, 12, 16), 10)
    # cuerpo bajo la sábana: cabeza, hombros, cadera y pies (más largo que un niño)
    hy = top + 46
    F.poly([(x - 30, hy + 40), (x - 58, hy + 110), (x - 52, 1000), (x - 40, 1180), (x - 30, COL_Y1 + 20), (x + 30, COL_Y1 + 20),
            (x + 40, 1180), (x + 52, 1000), (x + 58, hy + 110), (x + 30, hy + 40)], fill=_osc(col, 0.72))
    F.poly([(x - 22, hy + 46), (x - 46, hy + 116), (x - 40, 1000), (x - 30, 1170), (x - 20, COL_Y1 + 8), (x + 16, COL_Y1 + 8),
            (x + 26, 1170), (x + 36, 1000), (x + 40, hy + 116), (x + 18, hy + 46)], fill=col)
    for yy in (COL_Y1 + 4,):                                                                         # los pies, de punta
        for s_ in (-1, 1): F.ellipse((x + s_ * 20, yy), 16, 22, fill=_osc(col, 0.9))
    for k in range(5):                                                                              # pliegues
        F.line([(x - 34, 760 + k * 100), (x + 10, 800 + k * 100), (x + 34, 790 + k * 100)], _osc(col, 0.8), 4)
    sh = 1 - ease(destapa)
    r = 46 + 70 * ease(sube)
    if sh > 0.02:                                                                                   # la cabeza tapada
        F.ellipse((x, hy), r * 0.95 * (0.4 + 0.6 * sh), r * 1.12 * (0.4 + 0.6 * sh), fill=_osc(col, 0.75))
        F.ellipse((x - r * 0.12, hy - r * 0.1), r * 0.82 * (0.4 + 0.6 * sh), r * 1.0 * (0.4 + 0.6 * sh), fill=col)
        if sube > 0:
            for k in range(6):
                a = math.pi * (0.2 + 0.12 * k)
                F.line([(x + math.cos(a) * r * 0.5, hy + math.sin(a) * r * 0.5), (x + math.cos(a) * r * 1.4, hy + math.sin(a) * r * 1.8)], _osc(col, 0.82), 5)
    if destapa > 0:
        rr = r * 0.62
        cara_palida(F, (x, hy + 10 * (1 - destapa)), rr, abre=0.3 + 0.5 * destapa)
        yy = hy + rr * (1.8 - 0.4 * ease(destapa))
        F.ellipse((x, yy + r * 0.75), r * 1.05, r * 0.8, fill=_osc(col, 0.72))
        F.ellipse((x, yy + r * 0.7), r * 0.95, r * 0.7, fill=col)                                       # sábana caída en los hombros
        for s_ in (-1, 1): F.line([(x + s_ * r * 0.25, yy + r * 0.1), (x + s_ * r * 0.6, yy + r * 1.1)], _osc(col, 0.8), 5)
        return [(x - rr * 0.3, hy + 10 * (1 - destapa)), (x + rr * 0.3, hy + 10 * (1 - destapa))], r
    return [], 46

def suelo_primos(F, t, sexto=True, tu_cara="open", tu_gira=0.0, sube=0.0, destapa=0.0, vacio=False, leds=0.0, luces=1.0):
    """vista cenital del cuarto de los primos. Devuelve dict con posiciones útiles"""
    F.rect(-800, 560, 1900, 2600, fill=(56, 42, 34))
    for k in range(-6, 14): F.line([(k * 110, 560), (k * 110, 2600)], (44, 32, 26), 4)                 # tablas del suelo
    F.rect(-800, -400, 1900, 560, fill=(26, 22, 32)); F.rect(-800, 530, 1900, 560, fill=(18, 14, 20))
    # árbol de Navidad en la esquina (desde arriba) y guirnalda
    for r, c in ((150, (20, 60, 34)), (110, (26, 76, 42)), (66, (34, 92, 52))):
        F.circle((-40, 620), r, fill=c)
    F.circle((-40, 620), 18, fill=(255, 214, 80))
    luz = []
    for k in range(26):
        x = -60 + k * 46; y = 548 + 16 * math.sin(k * 0.9)
        on = 0.5 + 0.5 * math.sin(t * 3 + k * 1.7)
        c = [(255, 70, 70), (255, 214, 80), (90, 200, 255), (110, 230, 120)][k % 4]
        F.circle((x, y), 9, fill=_osc(c, 0.4 + 0.6 * on * luces))
        if k % 3 == 0: luz.append(((x, y), 90, 0.35 * on * luces))
    F.line([(-60 + k * 46, 548 + 16 * math.sin(k * 0.9)) for k in range(26)], (20, 30, 20), 3, round_=False)
    caras = {}
    for i, (x, (nom, col, pelo)) in enumerate(zip(XS, PRIMOS)):
        if i == TU_I:
            caras[i] = colchon(F, x, t, i, cara=tu_cara, pelo=pelo, col=col, vacio=vacio, gira=tu_gira, resp=0.4)
        else:
            caras[i] = colchon(F, x, t, i, cara="closed", pelo=pelo, col=col)
    ojos, r6 = ([], 46)
    if sexto: ojos, r6 = sexto_bulto(F, t, sube=sube, destapa=destapa, verde=vacio)
    # mesita con los cinco walkies y el reloj
    F.rect(270, TAB_Y - 90, 930, TAB_Y + 90, fill=(96, 66, 46), outline=(56, 38, 26), w=6)
    led_pts = [walkie_arriba(F, x, TAB_Y + 20, 0.72, WALKIE_C[k], led=leds) for k, x in enumerate(WX)]
    reloj_hora(F, RELOJ[0], RELOJ[1], 0.5, txt="3:00")
    return dict(caras=caras, ojos=ojos, r6=r6, leds=led_pts, luz=luz)

def _gl(info, leds=0.0, extra=()):
    g = list(info["luz"]) + [((-40, 620), 200, 0.35), (RELOJ, 130, 0.5)]
    if leds > 0: g += [(p, 70, 0.8 * leds) for p in info["leds"]]
    return g + list(extra)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 ALGUIEN"), 200, 64, (255, 255, 255)), (tr("CUENTA UNO DE MÁS…"), 280, 64, (255, 255, 255)),
                             (tr("NO DIGAS"), 420, 120, (255, 40, 50)), (tr("TU NOMBRE"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def colchones(t, D, fi):
    """primer fotograma: cinco colchones… y seis bultos (el sexto, gris y largo, junto a ti); los walkies en la mesita.
    Al final los LED de los walkies se encienden"""
    k = ease(seg(t, 1.6, D))
    leds = 1.0 if t > D * 0.72 else 0.0
    F = Frame(fondo("a"), dict(x=lerp(540, 520, k), y=lerp(980, 1060, k), z=lerp(0.98, 1.12, k)))
    info = suelo_primos(F, t, tu_cara="open", leds=leds)
    img = iluminar(F.finish(), F, [], glows=_gl(info, leds, [((540, 940), 520, 0.25)]), amb=0.34, warm=CALIDA)
    return img, dict(grain=8, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.03 + 0.08 * leds))

def walkie(t, D, fi):
    """el walkie amarillo de frente, sobre la mesita: LED rojo y ondas mientras habla la vocecita"""
    habla = 1.0 if 0.1 < t < 2.5 else 0.0
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540 + noise(t * 30) * 4 * habla, y=lerp(900, 860, k), z=lerp(1.0, 1.18, k)))
    for k_ in range(9):                                                                                # luces de Navidad desenfocadas
        c = [(255, 70, 70), (255, 214, 80), (90, 200, 255), (110, 230, 120)][k_ % 4]
        F.circle((60 + k_ * 130, 380 + 60 * math.sin(k_)), 26, fill=_osc(c, 0.35))
    F.rect(-400, 1240, 1500, 2400, fill=(80, 56, 40)); F.line([(-400, 1240), (1500, 1240)], (110, 80, 56), 8)
    walkie_lado(F, 900, 1240, 0.5, WALKIE_C[2]); walkie_lado(F, 200, 1240, 0.5, WALKIE_C[1])
    led = walkie_lado(F, 540, 1240, 1.0, WALKIE_C[0], led=1.0 if t > 0.2 else 0.0, onda=habla, t=t)
    reloj_hora(F, 900, 1120, 0.55, txt="3:00")
    img = iluminar(F.finish(), F, [], glows=[(led, 120, 0.9), ((540, 1000), 420, 0.45), ((900, 1120), 140, 0.5)], amb=0.28, warm=CALIDA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.1 * habla))

def mesa(t, D, fi):
    """los cinco walkies de pie en la mesita, todos con el LED encendido a la vez; detrás, en la penumbra, la fila de bultos.
    Nadie tiene uno en la mano"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(1020, 980, k), z=lerp(1.0, 1.1, k)))
    F.rect(-600, 700, 1700, 1240, fill=(30, 24, 26))
    for i, x in enumerate((40, 220, 380, 560, 740, 920)):                                             # seis montículos al fondo
        gris = i == 3
        F.d.chord([*F.P(x - 84, 990 - (78 if gris else 58)), *F.P(x + 84, 990 + (78 if gris else 58))], 180, 360,
                  fill=(92, 92, 92) if gris else (54, 52, 62))
    F.rect(-600, 990, 1700, 1010, fill=(22, 18, 20))
    F.rect(-600, 1240, 1700, 2400, fill=(80, 56, 40)); F.line([(-600, 1240), (1700, 1240)], (110, 80, 56), 8)
    leds = []
    blink = 1.0 if (math.sin(t * 9) > -0.2) else 0.0
    for kk, x in enumerate((150, 345, 540, 735, 930)):
        leds.append(walkie_lado(F, x, 1240, 0.5, WALKIE_C[kk], led=blink))
    img = iluminar(F.finish(), F, [], glows=[(p, 70, 0.9 * blink) for p in leds] + [((540, 1100), 560, 0.4)], amb=0.28, warm=CALIDA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.06))

def bultos(t, D, fi):
    """vista cenital: cuentas los bultos de izquierda a derecha (1-5); el 6, en rojo, cae sobre el bulto gris de tu lado"""
    k = ease(seg(t, 0, D * 0.6)); k2 = ease(seg(t, 3.05, 3.5))
    F = Frame(fondo("a"), dict(x=lerp(lerp(540, 540, k), SX, k2), y=lerp(lerp(1000, 960, k), 860, k2), z=lerp(lerp(1.0, 1.05, k), 1.6, k2),
                               sx=noise(t * 40) * 8 * max(0, 1 - abs(t - 3.2) / 0.3)))
    info = suelo_primos(F, t, tu_cara="open", leds=1.0)
    img = iluminar(F.finish(), F, [], glows=_gl(info, 1.0), amb=0.32, warm=CALIDA)
    orden = [XS[0], XS[1], XS[2], XS[3], XS[4]]
    for n, x in enumerate(orden):
        img = numero_pop(img, F, x, 1000, n + 1, seg(t, 0.35 + n * 0.42, 0.55 + n * 0.42))
    img = numero_pop(img, F, SX, 960, 6, seg(t, 3.1, 3.35), rojo=True)
    hit = t > 3.1
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 if hit else 0.05), flash=(ROJO, 0.4 * max(0, 1 - abs(t - 3.15) / 0.15)))

def nombres(t, D, fi):
    """la voz pide nombres (LED de los walkies); los primos, dormidos, contestan uno a uno. El sexto no dice nada"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=540, y=lerp(900, 880, k), z=lerp(1.0, 1.06, k)))
    leds = 1.0 if t < 1.7 else 0.0
    info = suelo_primos(F, t, tu_cara="open", leds=leds)
    for n, i in enumerate((0, 1, 3, 4)):
        nom = PRIMOS[i][0]
        burbuja(F, XS[i], COL_Y0 - 30, tr(nom), seg(t, 2.0 + n * 0.8, 2.25 + n * 0.8), w=160)
    burbuja(F, 540, 1200, tr("¿NOMBRES?"), seg(t, 0.2, 0.45) * (1 - seg(t, 1.8, 2.0)), rojo=True, w=250)
    img = iluminar(F.finish(), F, [], glows=_gl(info, leds), amb=0.32, warm=CALIDA)
    return img, dict(grain=9)

def tunombre(t, D, fi):
    """zoom a ti (ojos abiertos, la cara girada hacia el sexto): dices tu nombre (un garabato) y el sexto escucha"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(540, 520, k), y=lerp(820, 760, k), z=lerp(1.55, 2.0, k)))
    info = suelo_primos(F, t, tu_cara="talk" if 1.2 < t < 3.2 else "open", tu_gira=-0.6 + 0.02 * t)
    burbuja(F, XS[TU_I] + 40, COL_Y0 - 40, None, seg(t, 1.2, 1.5), w=190, garabato=True)
    img = iluminar(F.finish(), F, [], glows=_gl(info, 0.0, [(info["caras"][TU_I], 160, 0.5)]), amb=0.3, warm=CALIDA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.08 * seg(t, 2.5, D)))

def sexto(t, D, fi):
    """el sexto bulto se sienta (hacia la cámara): la sábana se tensa, resbala y asoma la cara pálida; repite tu nombre en rojo"""
    sube = seg(t, 0.1, 1.9); destapa = seg(t, 1.9, 2.6)
    hit = seg(t, 4.35, 4.5)
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(500, SX, k), y=lerp(780, 640, k), z=lerp(1.6, 2.2 + 0.4 * hit, k),
                               sx=noise(t * 40) * 10 * hit * (1 - seg(t, 4.7, D))))
    info = suelo_primos(F, t, tu_cara="scared", tu_gira=-0.6, sube=sube, destapa=destapa)
    burbuja(F, SX + 100, COL_Y0 - 170, None, seg(t, 2.0, 2.3), rojo=True, w=170, garabato=True, t=t)
    img = iluminar(F.finish(), F, [], glows=_gl(info, 0.0, [((SX, COL_Y0 - 20), 220, 0.4)]), amb=0.28, warm=CALIDA)
    img = ojos_ir(img, F, info["ojos"], k=destapa * (0.6 + 0.4 * hit), r=4)
    return img, dict(grain=10, tint=((255, 0, 30), 0.06 + 0.2 * hit), flash=((255, 255, 255), 0.6 * max(0, 1 - abs(t - 4.4) / 0.15)),
                     glitch=0.35 if 0 < t - 4.4 < 0.3 and fi % 2 else 0.0)

def cinco(t, D, fi):
    """'Listo. Ya somos cinco': cinco bultos contados (el sexto, ahora bajo tu cobija verde) y tu colchón vacío"""
    k = ease(seg(t, 2.2, D))
    F = Frame(fondo("a"), dict(x=lerp(540, XS[TU_I] - 30, k), y=lerp(980, 900, k), z=lerp(1.0, 1.7, k)))
    leds = 1.0 if t < 2.0 else 0.0
    info = suelo_primos(F, t, vacio=True, leds=leds)
    img = iluminar(F.finish(), F, [], glows=_gl(info, leds, [((XS[TU_I], 900), 260, 0.35 * seg(t, 2.2, 3.0))]), amb=0.3, warm=CALIDA)
    for n, x in enumerate((XS[0], XS[1], SX, XS[3], XS[4])):
        img = numero_pop(img, F, x, 1000, n + 1, seg(t, 0.75 + n * 0.22, 0.9 + n * 0.22) * (1 - seg(t, 2.1, 2.3)), rojo=(x == SX))
    return img, dict(grain=10, tint=((255, 0, 30), 0.05 + 0.12 * seg(t, 3.9, D)))

def final(t, D, fi):
    """el cuarto con tu colchón vacío y el sexto en tu cobija. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo("a"), dict(x=lerp(500, 540, k), y=lerp(880, 1060, k), z=lerp(1.6, 1.0, k)))
    info = suelo_primos(F, t, vacio=True, leds=1.0 if math.sin(t * 7) > 0 else 0.0)
    img = iluminar(F.finish(), F, [], glows=_gl(info, 1.0), amb=0.28, warm=CALIDA)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(colchones=colchones, walkie=walkie, mesa=mesa, bultos=bultos, nombres=nombres, tunombre=tunombre, sexto=sexto,
                 cinco=cinco, final=final)
PAUSA = dict(colchones=0.2, walkie=0.3, mesa=0.2, bultos=0.4, nombres=0.2, tunombre=0.2, sexto=0.5, cinco=0.4, final=1.6)
