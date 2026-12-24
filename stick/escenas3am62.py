"""Si oyes esto a las 3AM — 62: "Tu hermanita en la escalera". Esa noche a tu hermanita se le cayó un diente (pista). A las
tres te llama desde la escalera, pero duerme abrazada a tu brazo. La de la cama abre los ojos: "No vayas. Esa no soy yo".
Le crees, cierras con llave y afuera alguien llora. Giro: la de tu cama sonríe y no le falta ningún diente.
Piezas nuevas reutilizables: cara_nina (niña de frente con dos coletas y moños rojos: dormida, sonríe con o sin el hueco
del diente, habla, llora, sonrisa demasiado ancha, ojos sin brillo, piel gris), nina_cama (la niña en tu cama, con
almohada y cobija, agarrada a tu brazo), nina_escalera (subiendo, tapada por el borde del piso), cuarto_escalera (tu
cuarto con la puerta abierta a una escalera que baja, con ventana y luna; o con la puerta cerrada, llave, luz por debajo
y la sombra de dos pies), diente (muela de leche que brilla)."""
import math
from PIL import ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi
from escenas3am58 import PIJ, cara_nino
from escenas3am60 import tu_mano

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 205, 150)
LUNA = (160, 190, 255)
PIEL = (246, 214, 190)
PELO = (74, 44, 30)
PIJN = (236, 176, 74)
MONO = (222, 48, 66)
PARED = (74, 66, 104)
COBIJA = (150, 70, 96)
MADERA = (112, 72, 46)
LAGRIMA = (150, 205, 255)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- tu hermanita ----------
def cara_nina(F, c, r, t, ojos=1.0, mira=(0.0, 0.0), sonrisa=0.0, hueco=True, habla=0.0, triste=0.0, ancha=0.0, gris=0.0,
              vivos=True):
    """ojos 0 = cerrados, 1 = abiertos; sonrisa 0-1: enseña los dientes (hueco=True: le falta uno de delante);
    ancha 0-1: la sonrisa se estira de más; triste: cejas y lágrimas; vivos=False: ojos sin brillo con ojeras"""
    hx, hy = c
    piel = _mix(PIEL, GRISP, gris); pelo = _mix(PELO, (50, 46, 52), gris)
    for s_ in (-1, 1):                                                                      # coletas con moño
        sw = math.sin(t * 1.6 + s_) * r * 0.03
        F.ellipse((hx + s_ * r * 1.12 + sw, hy + r * 0.42), r * 0.27, r * 0.62, fill=pelo)
        F.line([(hx + s_ * r * 1.12 + sw, hy - r * 0.05), (hx + s_ * r * 1.16 + sw, hy + r * 0.9)], _osc(pelo, 0.72), r * 0.03)
    F.ellipse((hx, hy - r * 0.12), r * 0.98, r * 0.98, fill=pelo)
    F.rect(hx - r * 0.2, hy + r * 0.7, hx + r * 0.2, hy + r * 1.15, fill=_osc(piel, 0.86))
    F.ellipse((hx, hy + r * 0.04), r * 0.84, r * 0.9, fill=piel)
    F.d.chord([*F.P(hx - r * 0.9, hy - r * 1.02), *F.P(hx + r * 0.9, hy + r * 0.28)], 180, 360, fill=pelo)
    for k in range(-3, 4):                                                                  # fleco
        F.ellipse((hx + k * r * 0.24, hy - r * 0.36), r * 0.15, r * 0.14, fill=pelo)
    for s_ in (-1, 1):
        mx, my = hx + s_ * r * 0.98, hy - r * 0.2
        for q in (-1, 1): F.poly([(mx, my), (mx + q * r * 0.26, my - r * 0.17), (mx + q * r * 0.26, my + r * 0.17)], fill=_mix(MONO, (90, 40, 50), gris * 0.6))
        F.circle((mx, my), r * 0.08, fill=_osc(MONO, 0.7))
        F.circle((hx + s_ * r * 0.52, hy + r * 0.42), r * 0.14, fill=_mix(piel, (236, 110, 120), 0.45 * (1 - gris)))
    pena = max(triste, 0.9 if habla > 0 else 0.0)                                            # cejas de miedo al hablar
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.34, hy + r * 0.12
        F.line([(hx + s_ * r * 0.18, ey - r * (0.27 + 0.1 * pena)), (hx + s_ * r * 0.5, ey - r * (0.28 - 0.06 * pena))], _osc(pelo, 0.8), r * 0.05)
        if not vivos: F.arc((ex, ey + r * 0.05), r * 0.22, 15, 165, _mix(piel, (80, 70, 100), 0.6), r * 0.05)
        if ojos < 0.12:
            F.arc((ex, ey - r * 0.08), r * 0.17, 25, 155, (60, 36, 30), r * 0.045)
            for q in (-1, 0, 1): F.line([(ex + q * r * 0.1, ey + r * 0.08), (ex + q * r * 0.13, ey + r * 0.14)], (60, 36, 30), r * 0.025)
        else:
            F.ellipse((ex, ey), r * 0.17, r * 0.2 * ojos, fill=(252, 252, 252) if vivos else (226, 228, 226))
            pr = min(r * (0.105 if vivos else 0.075), r * 0.19 * ojos)
            px, py = ex + mira[0] * r * 0.06, ey + mira[1] * r * 0.06
            F.circle((px, py), pr, fill=(30, 18, 14))
            if vivos: F.circle((px - pr * 0.3, py - pr * 0.4), pr * 0.34, fill=(255, 255, 255))
        if triste > 0.05:
            F.line([(ex, ey + r * 0.18), (ex + s_ * r * 0.05, ey + r * 0.62)], _mix(piel, LAGRIMA, 0.7 * triste), r * 0.05)
            q = (t * 0.8 + (0.4 if s_ > 0 else 0)) % 1
            F.ellipse((ex + s_ * r * 0.04, ey + r * (0.2 + 0.5 * q)), r * 0.045, r * 0.065, fill=LAGRIMA)
    F.arc((hx, hy + r * 0.26), r * 0.07, 20, 160, _osc(piel, 0.72), r * 0.035)              # nariz
    my = hy + r * 0.5
    if sonrisa > 0.05:                                                                      # sonrisa con dientes
        w_ = r * lerp(0.36, 0.68, ancha) * lerp(0.6, 1, sonrisa); h_ = r * lerp(0.3, 0.36, ancha)
        F.d.chord([*F.P(hx - w_, my - h_), *F.P(hx + w_, my + h_)], 0, 180, fill=(92, 18, 30))
        n = 6 if ancha < 0.5 else 10
        dw = w_ * 1.8 / n; dh = r * 0.15
        for k in range(n):
            if hueco and k == n // 2: continue                                              # el diente que se le cayó
            x0 = hx - w_ * 0.9 + k * dw
            edge = 0.72 if k in (0, n - 1) else 1.0
            F.rect(x0 + dw * 0.05, my, x0 + dw * 0.95, my + dh * edge, fill=_mix((252, 250, 240), (214, 210, 196), gris))
        F.line([(hx - w_, my), (hx + w_, my)], _osc(piel, 0.6), r * 0.03)
    elif habla > 0:
        o = habla * (0.45 + 0.55 * abs(math.sin(t * 11)))
        F.ellipse((hx, my + r * 0.08), r * 0.17, r * (0.07 + 0.13 * o), fill=(92, 18, 30))
        if hueco:                                                                           # dos dientes y, en medio, el hueco
            for q in (-0.115, 0.045): F.rect(hx + r * q, my - r * 0.06 * o, hx + r * (q + 0.07), my + r * (0.02 + 0.03 * o), fill=_mix((252, 250, 240), (214, 210, 196), gris))
    elif triste > 0.05:
        F.arc((hx, my + r * 0.22), r * 0.2, 215, 325, (130, 54, 60), r * 0.05)
    else:
        F.arc((hx, my - r * 0.1), r * 0.16, 40, 140, (150, 70, 74), r * 0.045)

def torso_nina(F, c, r, gris=0.0, largo=5.0):
    hx, hy = c; p = _mix(PIJN, (110, 100, 84), gris)
    F.ellipse((hx, hy + r * 1.75), r * 1.12, r * 0.8, fill=p)
    F.rect(hx - r * 1.12, hy + r * 1.75, hx + r * 1.12, hy + r * largo, fill=p)
    for i in range(-2, 3):
        for j in range(4): F.circle((hx + i * r * 0.42 + (j % 2) * r * 0.2, hy + r * (1.4 + j * 0.5)), r * 0.06, fill=(255, 240, 200) if gris < 0.5 else (170, 164, 150))
    F.poly([(hx - r * 0.4, hy + r * 0.98), (hx + r * 0.4, hy + r * 0.98), (hx, hy + r * 1.32)], fill=_osc(p, 1.15))

def nina_cama(F, c, r, t, gris=0.0, **kw):
    """en tu cama: almohada detrás, cobija hasta el pecho, y tu brazo (manga azul) que ella agarra con las dos manos"""
    hx, hy = c; br = math.sin(t * 1.8) * r * 0.02
    F.ellipse((hx, hy + r * 0.35), r * 1.95, r * 1.15, fill=(226, 224, 238), outline=(176, 174, 196), w=5)
    torso_nina(F, (hx, hy + br), r, gris)
    cara_nina(F, (hx, hy + br), r, t, gris=gris, **kw)
    F.poly([(hx - r * 6, hy + r * 2.25), (hx, hy + r * 2.05 + br), (hx + r * 2.3, hy + r * 2.3), (hx + r * 2.6, hy + r * 9), (hx - r * 6, hy + r * 9)], fill=COBIJA)
    F.line([(hx - r * 6, hy + r * 2.25), (hx, hy + r * 2.05 + br), (hx + r * 2.3, hy + r * 2.3)], _osc(COBIJA, 1.35), r * 0.12)
    for k in range(-4, 3): F.line([(hx + k * r * 0.9, hy + r * 2.5), (hx + k * r * 1.05, hy + r * 9)], _osc(COBIJA, 0.82), r * 0.05)
    a, b = (hx - r * 3.2, hy + r * 2.7), (hx + r * 0.55, hy + r * 1.72)                     # tu brazo
    F.line([a, b], (24, 24, 40), r * 0.56); F.line([a, b], PIJ, r * 0.48)
    F.ellipse((b[0] + r * 0.3, b[1] - r * 0.08), r * 0.27, r * 0.22, fill=(240, 224, 206), outline=(150, 120, 100), w=r * 0.02)
    p = _mix(PIEL, GRISP, gris)
    for q in (0.6, 0.84):                                                                   # sus manos
        x, y = lerp(a[0], b[0], q), lerp(a[1], b[1], q) - r * 0.12
        F.ellipse((x, y), r * 0.2, r * 0.17, fill=p, outline=_osc(p, 0.7), w=r * 0.02)
        for j in range(4): F.line([(x - r * 0.13 + j * r * 0.09, y), (x - r * 0.11 + j * r * 0.09, y + r * 0.22)], p, r * 0.075)

# ---------- tu cuarto, con la escalera al otro lado de la puerta ----------
O = (560, 640, 1040, 1400)          # hueco de la puerta; el piso del pasillo se corta en y = 1400
NC, NR = (285, 1130), 200           # la de la cama
NE, NER = (800, 990), 165           # la de la escalera

def cuarto_escalera(t, cam, abajo=None, epos=NE, er=NER, cerrada=False, pies=True, tiembla=0.0):
    F = Frame(gradient((40, 36, 62), (16, 14, 26)), cam)
    x0, y0, x1, y1 = O
    if not cerrada:
        F.rect(x0, y0, x1, y1 + 60, fill=(52, 66, 108))                                     # hueco de la escalera, con luna
        F.rect(x0 + 70, y0 + 50, x0 + 230, y0 + 250, fill=(120, 150, 214), outline=(34, 40, 66), w=10)
        F.circle((x0 + 175, y0 + 115), 32, fill=(244, 246, 255))
        F.line([(x0 + 150, y0 + 50), (x0 + 150, y0 + 250)], (34, 40, 66), 8)
        for k in range(5):                                                                  # escalones que bajan
            y = y1 - 190 + k * 42; q = 60 - k * 12
            F.rect(x0 + q, y, x1 - q, y + 42, fill=_mix((38, 46, 76), (76, 84, 122), k / 4)); F.line([(x0 + q, y), (x1 - q, y)], (120, 134, 180), 5)
        if abajo is not None:
            kw = dict(abajo); g = kw.get("gris", 0.0)
            torso_nina(F, epos, er, g); cara_nina(F, epos, er, t, **kw)
        for xa, xb in ((x0 + 10, x0 + 120), (x1 - 10, x1 - 60)):                              # barandales
            F.line([(xa, y1 - 210), (xa, y1 + 40)], (46, 34, 40), 22)
            F.circle((xa, y1 - 225), 24, fill=(70, 50, 52))
        F.rect(x0, y1 - 10, x1, y1 + 300, fill=(84, 66, 72)); F.line([(x0, y1 - 10), (x1, y1 - 10)], (150, 150, 190), 9)
    P = PARED
    F.rect(-2000, -2000, 3000, y0, fill=P); F.rect(-2000, y0, x0, 1900, fill=P); F.rect(x1, y0, 3000, 1900, fill=P)
    for i in range(-10, 20):                                                                # papel tapiz de estrellitas
        for j in range(-5, 11):
            x, y = i * 150 + (j % 2) * 75, j * 150
            if x0 - 40 < x < x1 + 40 and y > y0 - 40: continue
            F.circle((x, y), 7, fill=_osc(P, 1.35))
    F.rect(-2000, y1 + 160, 3000, 4000, fill=(70, 50, 48))
    luces(F, [(-600, 250), (-60, 285), (540, 262), (1140, 285), (1700, 250)], t, r=12)
    dx = noise(t * 26, 3) * 5 * tiembla
    if cerrada:
        F.rect(x0 + dx, y0, x1 + dx, y1 + 160, fill=MADERA)
        for yy in (y0 + 60, y0 + 430): F.rect(x0 + 60 + dx, yy, x1 - 60 + dx, yy + 310, fill=_osc(MADERA, 0.84), outline=_osc(MADERA, 0.6), w=6)
        F.rect(x0, y1 + 138, x1, y1 + 162, fill=(170, 196, 255))                              # luz por debajo
        if pies:
            for q in (-70, 50): F.rect(780 + q + dx * 2, y1 + 138, 780 + q + 62 + dx * 2, y1 + 162, fill=(20, 18, 30))
        F.circle((x0 + 60 + dx, y1 - 210), 26, fill=(214, 176, 80), outline=(120, 90, 40), w=5)
        F.rect(x0 + 48 + dx, y1 - 150, x0 + 72 + dx, y1 - 90, fill=(214, 176, 80))
    F.line([(x0 - 14, y1 + 160), (x0 - 14, y0 - 14), (x1 + 14, y0 - 14), (x1 + 14, y1 + 160)], (150, 108, 76), 30, round_=False)
    return F

def luz(img, F, amb=0.5, cama=1.0, esc=1.0, extra=()):
    L = [(*_scr(F, NC[0], NC[1]), 640 * F.z, cama, CALIDO), (*_scr(F, NE[0], NE[1]), 520 * F.z, esc, LUNA),
         (*_scr(F, 540, 270), 800 * F.z, 0.35, (255, 150, 170))]
    return _luces_multi(img, L + list(extra), amb=amb)

def diente(F, x, y, s, t):
    F.poly([(x - 26 * s, y - 24 * s), (x + 26 * s, y - 24 * s), (x + 22 * s, y + 30 * s), (x + 8 * s, y + 14 * s), (x - 8 * s, y + 14 * s), (x - 22 * s, y + 30 * s)], fill=(255, 254, 246), outline=(180, 176, 160), w=4 * s)
    F.ellipse((x, y - 24 * s), 27 * s, 13 * s, fill=(255, 254, 246))
    b = 0.6 + 0.4 * math.sin(t * 6)
    for a in range(4):
        an = a * math.pi / 2
        F.line([(x + 34 * s + math.cos(an) * 5, y - 40 * s + math.sin(an) * 5), (x + 34 * s + math.cos(an) * 26 * s * b, y - 40 * s + math.sin(an) * 26 * s * b)], (255, 244, 170), 6 * s)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 HAY"), 200, 64, (255, 255, 255)), (tr("DOS HERMANITAS…"), 280, 64, (255, 255, 255)),
                             (tr("CUÉNTALES"), 420, 120, (255, 40, 50)), (tr("LOS DIENTES"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE HABRÍAS ABIERTO?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

ESC = dict(gris=0.55, vivos=False, mira=(-0.5, 0.1), triste=0.0)      # pálida por la luna y el frío: parece la falsa

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: tu hermanita dormida, agarrada a tu brazo, y otra igual, pálida, que asoma por la escalera"""
    k = ease(seg(t, 0, D))
    F = cuarto_escalera(t, dict(x=lerp(525, 550, k), y=lerp(960, 975, k), z=lerp(1.0, 1.07, k)), abajo=dict(ESC, habla=1.0))
    nina_cama(F, NC, NR, t, ojos=0.0)
    img = luz(F.finish(), F, amb=0.6)
    return img, dict(grain=5, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def diente_(t, D, fi):
    """el recuerdo, cálido: te enseña el diente que se le cayó; en la sonrisa se ve el hueco"""
    k = ease(seg(t, 0, D))
    F = cuarto_escalera(t, dict(x=540, y=lerp(960, 940, k), z=lerp(1.0, 1.12, k)), cerrada=True, pies=False)
    c, r = (500, 900 + 8 * math.sin(t * 5)), 290
    torso_nina(F, c, r); cara_nina(F, c, r, t, sonrisa=1.0, mira=(0.2, 0.2))
    a = ease_back(seg(t, 0.1, 0.5)); h = (870, lerp(1700, 1190, a))
    F.line([(780, 1750), h], _osc(PIJN, 0.85), 120)
    F.ellipse(h, 66, 60, fill=PIEL, outline=_osc(PIEL, 0.7), w=5)
    diente(F, h[0], h[1] - 105, 2.3, t)
    for q in (-1, 1): F.line([(h[0] + q * 34, h[1] - 10), (h[0] + q * 26, h[1] - 72)], PIEL, 32)
    img = _luces_multi(F.finish(), [(540, 960, 1150, 1.0, CALIDO)], amb=0.72)
    ov = lambda im: (_pop(ImageDraw.Draw(im), (540, 330), tr("ESA NOCHE"), ease_back(seg(t, 0, 0.3)), fs=76), im)[1]
    return img, dict(grain=4, tint=((255, 180, 90), 0.08), overlay=ov)

def llama(t, D, fi):
    """la escalera a oscuras, 3:00: sube despacio, pálida, y te llama"""
    k = ease(seg(t, 0, D)); sube = ease(seg(t, 0, D * 0.55))
    F = cuarto_escalera(t, dict(x=lerp(770, 795, k), y=lerp(1090, 1060, k), z=lerp(1.35, 1.7, k)),
                        abajo=dict(ESC, triste=0.0, habla=1.0 if t > D * 0.55 else 0.0), epos=(800, lerp(1230, 985, sube)))
    img = luz(F.finish(), F, amb=0.36, cama=0.0)
    p = ease_back(seg(t, 0.1, 0.4))
    def ov(im):
        d = ImageDraw.Draw(im)
        if p > 0:
            d.rounded_rectangle((540 - 150 * p, 250, 540 + 150 * p, 350), 26, fill=(0, 0, 0))
            if p > 0.6: d.text((540, 300), "3:00", font=font(76), fill=ROJO, anchor="mm")
        return im
    return img, dict(grain=7, overlay=ov)

def brazo(t, D, fi):
    """de la puerta a tu cama: ella duerme, agarrada a tu brazo"""
    k = ease(seg(t, 0, D * 0.6))
    F = cuarto_escalera(t, dict(x=lerp(560, 300, k), y=lerp(1050, 1190, k), z=lerp(1.05, 1.55, k)), abajo=dict(ESC))
    nina_cama(F, NC, NR, t, ojos=0.0)
    img = luz(F.finish(), F, amb=0.42)
    return img, dict(grain=6)

def abre(t, D, fi):
    """abre los ojos de golpe y te susurra, sin apartar la mirada"""
    te = D * 0.14; o = ease_back(seg(t, te, te + 0.14))
    k = ease(seg(t, 0, D))
    F = cuarto_escalera(t, dict(x=lerp(300, 290, k), y=lerp(1175, 1150, k), z=lerp(1.7, 1.95, k)), abajo=dict(ESC))
    nina_cama(F, NC, NR, t, ojos=max(0.0, o), mira=(0.0, 0.0), habla=1.0 if t > D * 0.36 else 0.0, hueco=False)
    img = luz(F.finish(), F, amb=0.36, esc=0.5)
    return img, dict(grain=7, flash=((255, 255, 255), 0.18 * max(0.0, 1 - abs(t - te) / 0.1)))

def llave(t, D, fi):
    """tu mano gira la llave; la puerta tiembla y por debajo se ven dos pies pequeños"""
    k = ease(seg(t, 0, D)); q = seg(t, D * 0.5, D * 0.56)
    F = cuarto_escalera(t, dict(x=lerp(740, 780, k), y=lerp(1130, 1260, k), z=lerp(1.1, 1.3, k)), cerrada=True, tiembla=q)
    g = ease(seg(t, D * 0.18, D * 0.36))
    fuera = ease(seg(t, D * 0.4, D * 0.5)); yo = ease_out(seg(t, D * 0.46, D * 0.6))
    tu_mano(F, (lerp(680, 300, fuera), lerp(1290 - 14 * g, 1650, fuera)), 0.85, desde=(200, 2100)) if fuera < 1 else None
    if yo > 0: cara_nino(F, (lerp(180, 500, yo), 1450), 150, t, miedo=1.0, mira=(0.9, 0.1), luz=0.0)
    img = luz(F.finish(), F, amb=0.44, cama=0.4, esc=0.55, extra=[(*_scr(F, 800, 1550), 420 * F.z, 0.95, LUNA), (*_scr(F, 500, 1450), 330 * F.z, 0.8 * yo, CALIDO)])
    ov = lambda im: (_pop(ImageDraw.Draw(im), (600, 420), tr("snif…"), ease_back(seg(t, D * 0.62, D * 0.7)), col=(170, 205, 255), fs=100), im)[1]
    return img, dict(grain=7, overlay=ov)

def sonrie(t, D, fi):
    """giro: la de tu cama sonríe; la sonrisa se estira y están TODOS los dientes; se apagan los ojos y se pone gris"""
    g = ease(seg(t, D * 0.3, D * 0.62)); k = ease(seg(t, 0, D))
    F = cuarto_escalera(t, dict(x=lerp(320, 288, k), y=lerp(1160, 1175, k), z=lerp(1.6, 2.35, k)), cerrada=True)
    nina_cama(F, NC, NR, t, sonrisa=max(0.3, seg(t, 0.1, 0.6)), hueco=False, ancha=g, gris=0.6 * g, vivos=g < 0.4)
    fl = 0.45 if t > D * 0.86 and int(t * 14) % 4 == 0 else 0.0
    img = luz(F.finish(), F, amb=0.4 - 0.2 * fl, cama=1.0 - fl)
    return img, dict(grain=8, tint=((255, 0, 30), 0.08 * g))

def final(t, D, fi):
    """penumbra roja: la copia sonríe en tu cama, con la puerta cerrada con llave detrás; la regla en grande"""
    F = cuarto_escalera(t, dict(x=540, y=770, z=1.0), cerrada=True, tiembla=0.8)
    nina_cama(F, (300, 1190), NR, t, sonrisa=1.0, hueco=False, ancha=1.0, gris=0.6, vivos=False)
    img = luz(F.finish(), F, amb=0.42, extra=[(*_scr(F, 800, 1550), 420, 0.95, LUNA)])
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.1, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, diente=diente_, llama=llama, brazo=brazo, abre=abre, llave=llave, sonrie=sonrie, final=final)
PAUSA = dict(dos=0.2, diente=0.15, llama=0.25, brazo=0.15, abre=0.25, llave=0.5, sonrie=0.8, final=1.1)
