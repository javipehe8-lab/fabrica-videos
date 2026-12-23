"""Si oyes esto a las 3AM — 61: "El reflejo de la abuela". La abuela se queda por Navidad. En la cena de Nochebuena tapó
el espejo del pasillo con una sábana: "Esta noche, no". A las tres oyes un peine: la sábana está en el suelo y la abuela
se peina frente al espejo, llorando. Su reflejo no llora: sonríe y te mira a ti. Le pides que se voltee. Giro: la que se
voltea es la que sonríe… y dentro del espejo tu abuela de verdad golpea el vidrio: "¡Ya salió!".
Piezas nuevas reutilizables: cara_ab (cara de abuela con lentes redondos: pelo suelto o moño; llora con lágrimas,
sonrisa demasiado ancha, ojos sin brillo, piel gris, grita), abuela_cuerpo (con chal y camisón; se peina con un peine
o apoya las manos), pasillo_espejo (pasillo con papel tapiz, luces de Navidad y un espejo ovalado de marco dorado;
lo de dentro del espejo se dibuja aparte y se recorta con la forma del vidrio; sábana encima o tirada en el suelo),
manos_vidrio (dos manos apoyadas o golpeando el vidrio por dentro)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi
from escenas3am55 import chal
from escenas3am58 import cara_nino

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
FRIO = (150, 180, 255)
PIEL = (236, 218, 204)
PELO = (210, 210, 218)
CAMISON = (112, 86, 124)
ORO = (196, 160, 80)
LAGRIMA = (150, 205, 255)
PAPEL = (92, 72, 84)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- la abuela ----------
def cara_ab(F, c, r, t, llora=0.0, ancha=0.0, gris=0.0, ojos_vivos=True, mira=(0.0, 0.0), habla=0.0, grito=0.0,
            sonrisa=0.0, mono=False):
    """cara de la abuela con lentes redondos. llora: cejas tristes, lágrimas y boca hacia abajo que tiembla; ancha 0-1:
    sonrisa demasiado ancha con todos los dientes; ojos_vivos=False: ojos sin brillo con ojeras; gris: piel gris;
    grito: boca muy abierta y ojos asustados; mono: pelo recogido (si no, suelto hasta los hombros)"""
    hx, hy = c
    if llora > 0.3: hx += noise(t * 9, 5) * r * 0.012 * llora
    piel = _mix(PIEL, GRISP, gris)
    pelo = _mix(PELO, (170, 172, 176), gris)
    if not mono:                                                                                        # pelo suelto por detrás
        F.ellipse((hx, hy + r * 0.55), r * 1.08, r * 1.55, fill=_osc(pelo, 0.92))
        for k in range(-4, 5): F.line([(hx + k * r * 0.22, hy - r * 0.6), (hx + k * r * 0.26, hy + r * 1.95)], _osc(pelo, 0.8), r * 0.025)
    else:
        F.ellipse((hx, hy - r * 0.05), r * 0.98, r * 1.1, fill=pelo)
        F.circle((hx + r * 0.05, hy - r * 1.12), r * 0.42, fill=pelo, outline=_osc(pelo, 0.75), w=r * 0.03)
    F.rect(hx - r * 0.24, hy + r * 0.75, hx + r * 0.24, hy + r * 1.35, fill=_osc(piel, 0.88))          # cuello
    F.ellipse((hx, hy), r * 0.8, r * 0.97, fill=piel)                                                  # cara
    F.d.chord([*F.P(hx - r * 0.88, hy - r * 1.02), *F.P(hx + r * 0.88, hy + r * 0.05)], 180, 360, fill=pelo)
    F.line([(hx, hy - r * 0.98), (hx - r * 0.05, hy - r * 0.55)], _osc(pelo, 0.8), r * 0.03)             # raya
    for k in range(3): F.arc((hx, hy - r * 0.2 + k * r * 0.07), r * 0.3, 240, 300, _osc(piel, 0.8), r * 0.02)
    for s_ in (-1, 1):                                                                                 # mejillas
        F.circle((hx + s_ * r * 0.5, hy + r * 0.4), r * 0.12, fill=_mix(piel, (230, 120, 130), 0.35 * (1 - gris) * (1 - ancha * 0.6)))
    m = clamp(grito)
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.04
        # cejas: tristes (el lado de dentro sube), asustadas (arriba) o planas
        yin = -r * (0.24 + 0.14 * llora + 0.1 * m); yout = -r * (0.24 - 0.05 * llora + 0.08 * m)
        F.line([(hx + s_ * r * 0.13, ey + yin), (hx + s_ * r * 0.5, ey + yout)], _osc(pelo, 0.7), r * 0.07)
        if not ojos_vivos:                                                                              # ojeras
            F.arc((ex, ey + r * 0.04), r * 0.2, 20, 160, _mix(piel, (90, 80, 100), 0.6), r * 0.05)
        wy = r * (0.11 - 0.04 * llora * (1 - m) + 0.07 * m + (0.03 if not ojos_vivos else 0))
        F.ellipse((ex, ey), r * 0.17, wy, fill=(250, 250, 250) if ojos_vivos else (222, 224, 220))
        pr = r * (0.075 if ojos_vivos else 0.095) * (1 - 0.35 * m)
        px, py = ex + mira[0] * r * 0.07, ey + mira[1] * r * 0.04
        F.circle((px, py), pr, fill=(20, 16, 14))
        if ojos_vivos: F.circle((px - pr * 0.35, py - pr * 0.4), pr * 0.32, fill=(255, 255, 255))
        if llora > 0.05:                                                                                # lágrimas
            F.line([(ex - s_ * r * 0.02, ey + wy), (ex + s_ * r * 0.04, ey + r * 0.6)], _mix(piel, LAGRIMA, 0.7 * llora), r * 0.045)
            q = (t * 0.7 + (0.4 if s_ > 0 else 0.0)) % 1
            F.ellipse((ex + s_ * r * (0.01 + 0.03 * q), ey + wy + q * r * 0.55), r * 0.04, r * 0.06, fill=_mix(piel, LAGRIMA, llora))
        F.circle((ex, ey), r * 0.25, outline=ORO, w=r * 0.035)                                          # lentes
    F.line([(hx - r * 0.07, hy + r * 0.06), (hx + r * 0.07, hy + r * 0.06)], ORO, r * 0.03)
    F.line([(hx, hy + r * 0.14), (hx - r * 0.06, hy + r * 0.4), (hx + r * 0.04, hy + r * 0.44)], _osc(piel, 0.75), r * 0.05)  # nariz
    my = hy + r * 0.66
    if ancha > 0.05:                                                                                    # la sonrisa de más
        w_ = r * lerp(0.32, 0.82, ancha)
        F.d.chord([*F.P(hx - w_, my - r * 0.2), *F.P(hx + w_, my + r * lerp(0.18, 0.32, ancha))], 0, 180, fill=(80, 18, 28))
        F.rect(hx - w_ * 0.86, my - r * 0.015, hx + w_ * 0.86, my + r * 0.09, fill=(238, 234, 222))     # dientes
        n = int(6 + 8 * ancha)
        for k in range(1, n): F.line([(hx - w_ * 0.86 + k * w_ * 1.72 / n, my - r * 0.01), (hx - w_ * 0.86 + k * w_ * 1.72 / n, my + r * 0.085)], (150, 140, 130), r * 0.012)
        for s_ in (-1, 1): F.arc((hx + s_ * (w_ + r * 0.02), my - r * 0.02), r * 0.09, 90 - s_ * 60, 90 + s_ * 60, _osc(piel, 0.7), r * 0.025)
    elif m > 0.05 or habla > 0.05:                                                                      # grita
        o = max(m, habla * (0.5 + 0.5 * math.sin(t * 16)))
        F.ellipse((hx, my + r * 0.04), r * (0.13 + 0.07 * m), r * (0.05 + 0.18 * o), fill=(70, 20, 28))
    elif llora > 0.05:                                                                                  # boca hacia abajo, temblando
        tr_ = noise(t * 14, 9) * r * 0.012 * llora
        F.arc((hx, my + r * 0.2 + tr_), r * 0.24, 215, 325, (120, 50, 60), r * 0.05)
        F.ellipse((hx, my + r * 0.03), r * 0.08, r * 0.03 + r * 0.03 * max(0, math.sin(t * 5)) * llora, fill=(80, 26, 34))
    elif sonrisa > 0.05:
        F.arc((hx, my - r * 0.2), r * 0.26, 45, 135, (120, 50, 60), r * 0.05)
    else:
        F.arc((hx, my - r * 0.2), r * 0.22, 55, 125, _osc(piel, 0.6), r * 0.04)

def abuela_cuerpo(F, c, r, t, peina=0.0, lado=1, manos_arriba=0.0, **kw):
    """la abuela con camisón morado y chal rojo; peina 0-1: levanta el brazo (lado) y se pasa el peine por el pelo"""
    hx, hy = c
    gris = kw.get("gris", 0.0)
    F.ellipse((hx, hy + r * 2.05), r * 1.65, r * 0.95, fill=CAMISON)
    F.rect(hx - r * 1.65, hy + r * 2.05, hx + r * 1.65, hy + r * 7.0, fill=CAMISON)
    for k in range(-4, 5): F.line([(hx + k * r * 0.34, hy + r * 2.6), (hx + k * r * 0.38, hy + r * 7.0)], _osc(CAMISON, 0.82), r * 0.03)
    cara_ab(F, c, r, t, **kw)
    chal(F, c, r)
    piel = _mix(PIEL, GRISP, gris)
    if peina > 0:
        a = ease(peina)
        st = (math.sin(t * 2.4) + 1) / 2                                                               # el peine baja y sube
        sh = (hx + lado * r * 1.35, hy + r * 1.85)
        el = (hx + lado * r * lerp(1.6, 1.85, a), hy + r * lerp(2.6, 0.9, a))
        hand = (hx + lado * r * lerp(1.5, 0.98, a), hy + r * lerp(2.9, lerp(-0.55, 0.9, st), a))
        F.line([sh, el, hand], _osc(CAMISON, 0.9), r * 0.34)
        F.rect(hand[0] - lado * r * 0.05, hand[1] - r * 0.34, hand[0] - lado * r * 0.2, hand[1] + r * 0.34, fill=(120, 70, 40))   # peine
        for k in range(9):
            yy = hand[1] - r * 0.3 + k * r * 0.075
            F.line([(hand[0] - lado * r * 0.2, yy), (hand[0] - lado * r * 0.33, yy)], (100, 58, 34), r * 0.022)
        F.ellipse(hand, r * 0.17, r * 0.22, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)

def manos_vidrio(F, c, r, t, golpe=0.0):
    """dos manos abiertas apoyadas en el vidrio, a los lados de la cara; golpe 0-1: golpean"""
    hx, hy = c
    for s_ in (-1, 1):
        g = golpe * max(0.0, math.sin(t * 13 + s_ * 1.6))
        p = (hx + s_ * r * 1.15, hy + r * (0.25 - 0.1 * g))
        rr = r * (0.3 + 0.04 * g)
        F.line([(hx + s_ * r * 1.4, hy + r * 2.0), p], _osc(CAMISON, 0.9), r * 0.3)
        for j in range(4):
            fx = p[0] - rr * 0.6 + j * rr * 0.4
            F.line([(fx, p[1]), (fx + s_ * rr * 0.1, p[1] - rr * 1.25)], _osc(PIEL, 0.97), rr * 0.26)
        F.line([(p[0] - s_ * rr * 0.7, p[1] + rr * 0.1), (p[0] - s_ * rr * 1.1, p[1] - rr * 0.5)], _osc(PIEL, 0.97), rr * 0.28)
        F.ellipse(p, rr * 0.8, rr * 0.9, fill=(240, 222, 208), outline=(170, 140, 120), w=r * 0.02)

# ---------- el pasillo con el espejo ----------
MX, MY, MRX, MRY = 790, 960, 230, 340              # el espejo ovalado
AC, AR = (300, 900), 190                           # la abuela, frente al espejo
RC, RR = (800, 930), 175                           # su reflejo

def pasillo_espejo(t, cam, dentro=None, delante=None, sabana=0.0, suelo=False, noche=1.0, bg_luz=1.0):
    """pasillo con papel tapiz y el espejo ovalado de marco dorado. dentro(G): lo que se ve en el espejo (se recorta con
    el óvalo); delante(F): lo que va delante; sabana 0-1: la sábana cubriendo el espejo; suelo: la sábana tirada"""
    F = Frame(gradient((40, 30, 36), (16, 12, 16)), cam)
    pap = _mix(PAPEL, (40, 34, 50), 0.5 * noche)
    F.rect(-2000, -2000, 3000, 1560, fill=pap)
    for k in range(-30, 40):                                                                            # rayas del papel tapiz
        F.rect(k * 90, -2000, k * 90 + 30, 1560, fill=_osc(pap, 1.12))
        for j in range(-20, 18): F.circle((k * 90 + 60, j * 90 + (k % 2) * 45), 7, fill=_osc(pap, 0.85))
    F.rect(-2000, 1560, 3000, 1800, fill=_mix((110, 74, 56), (60, 44, 40), 0.5 * noche))               # lambrín
    F.line([(-2000, 1560), (3000, 1560)], (70, 46, 34), 16)
    F.rect(-2000, 1800, 3000, 4000, fill=_mix((96, 66, 48), (54, 40, 34), 0.5 * noche))                # piso
    for k in range(-20, 30): F.line([(k * 140, 1800), (k * 260 - 1200, 4000)], _osc((96, 66, 48), 0.7), 6)
    luces(F, [(-700, 180), (-100, 240), (540, 220), (1180, 240), (1800, 180)], t, r=12)
    # consola bajo el espejo
    F.rect(560, 1380, 1040, 1420, fill=(86, 56, 40)); F.line([(600, 1420), (600, 1800)], (70, 46, 34), 16); F.line([(1000, 1420), (1000, 1800)], (70, 46, 34), 16)
    F.rect(930, 1300, 960, 1380, fill=(230, 220, 200)); F.ellipse((945, 1290), 9, 16, fill=(255, 200, 90))  # vela
    # el espejo: interior dibujado aparte y recortado con el óvalo
    G = Frame(gradient((50, 58, 78), (18, 20, 30)), dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy))
    G.rect(-2000, -2000, 3000, 1560, fill=_mix((54, 50, 72), (30, 30, 46), noche))
    for k in range(-30, 40): G.rect(k * 90 + 40, -2000, k * 90 + 70, 1560, fill=_mix((62, 58, 82), (36, 36, 54), noche))
    G.rect(620, 600, 760, 1300, fill=(36, 32, 40)); G.rect(640, 620, 740, 1300, fill=_mix((140, 110, 80), (50, 44, 50), noche))  # una puerta, detrás
    if dentro: dentro(G)
    mk = Image.new("L", F.img.size, 0)
    ImageDraw.Draw(mk).ellipse([*F.P(MX - MRX, MY - MRY), *F.P(MX + MRX, MY + MRY)], fill=255)
    F.img.paste(G.img, (0, 0), mk)
    F.d = ImageDraw.Draw(F.img)
    F.arc((MX - MRX * 0.45, MY - MRY * 0.35), MRX * 0.5, 200, 250, (200, 214, 240), 10)                # brillo del vidrio
    for w_, col in ((40, (120, 90, 40)), (28, ORO), (8, (240, 214, 140))):
        F.d.ellipse([*F.P(MX - MRX - w_ / 2, MY - MRY - w_ / 2), *F.P(MX + MRX + w_ / 2, MY + MRY + w_ / 2)], outline=col, width=int(F.k(w_)))
    F.circle((MX, MY - MRY - 30), 26, fill=ORO, outline=(120, 90, 40), w=5)
    if sabana > 0:                                                                                      # la sábana encima
        a = ease(sabana); yb = lerp(MY - MRY - 60, MY + MRY + 90, a)
        F.poly([(MX - MRX - 70, MY - MRY - 70), (MX + MRX + 70, MY - MRY - 70), (MX + MRX + 90, yb), (MX + MRX * 0.3, yb + 30),
                (MX - MRX * 0.4, yb - 10), (MX - MRX - 90, yb + 20)], fill=(232, 230, 224), outline=(180, 176, 170), w=5)
        for k in range(-2, 3): F.line([(MX + k * 90, MY - MRY - 60), (MX + k * 100, yb)], (205, 202, 196), 6)
    if suelo:                                                                                           # la sábana tirada
        F.poly([(560, 1880), (640, 1800), (800, 1790), (980, 1820), (1060, 1900), (900, 1940), (700, 1950)], fill=(214, 212, 206), outline=(160, 156, 150), w=5)
        for k in range(3): F.line([(640 + k * 120, 1830), (700 + k * 120, 1920)], (190, 186, 180), 6)
    if delante: delante(F)
    return F

def luz(img, F, amb=0.45, ab=AC, rf=RC, fa=1.0, fr=1.0, extra=()):
    L = [(*_scr(F, *ab), 520 * F.z, 0.95 * fa, CALIDO), (*_scr(F, *rf), 440 * F.z, 0.9 * fr, FRIO),
         (*_scr(F, 540, 230), 900 * F.z, 0.35, (255, 140, 160)), (*_scr(F, 945, 1290), 300 * F.z, 0.5, (255, 190, 110))]
    return _luces_multi(img, L + list(extra), amb=amb)

def _reflejo(t, **kw):
    """el reflejo: la abuela del espejo con la sonrisa de más (kw para cara_ab)"""
    def f(G):
        d = dict(ancha=0.85, ojos_vivos=False, gris=0.15, mira=(-0.3, 0.1)); d.update(kw)
        abuela_cuerpo(G, RC, RR, t, peina=d.pop("peina", 0.0), lado=-1, **d)
    return f

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 EL REFLEJO"), 200, 64, (255, 255, 255)), (tr("NO LLORA…"), 280, 64, (255, 255, 255)),
                             (tr("NO LE PIDAS"), 420, 110, (255, 40, 50)), (tr("QUE SE VOLTEE"), 560, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE HABRÍAS HABLADO?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def espejo(t, D, fi):
    """primer fotograma: la abuela, grande, llorando y peinándose; en el espejo, su reflejo con la sonrisa demasiado
    ancha y los ojos sin brillo, mirándote a ti"""
    k = ease(seg(t, 0, D))
    F = pasillo_espejo(t, dict(x=lerp(545, 560, k), y=lerp(1010, 990, k), z=lerp(1.0, 1.06, k)), dentro=_reflejo(t),
                       delante=lambda F: abuela_cuerpo(F, AC, AR, t, peina=1.0, lado=1, llora=1.0, mira=(0.6, 0.2)))
    img = luz(F.finish(), F, amb=0.5)
    return img, dict(grain=6, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def cena(t, D, fi):
    """el recuerdo: Nochebuena, luz cálida; la abuela (con moño, sonriendo) cubre el espejo con una sábana. Esta noche no"""
    k = ease(seg(t, 0, D))
    sab = seg(t, D * 0.1, D * 0.55)
    def ab(F):
        abuela_cuerpo(F, AC, AR, t, mono=True, sonrisa=1.0 if t < D * 0.6 else 0.0, mira=(0.5, -0.2))
        hand = (MX - MRX - 60, lerp(MY - MRY - 60, MY + MRY + 90, ease(max(0.05, sab))))
        F.line([(AC[0] + AR * 1.35, AC[1] + AR * 1.85), hand], _osc(CAMISON, 0.9), AR * 0.34)
        F.ellipse(hand, AR * 0.17, AR * 0.22, fill=PIEL, outline=_osc(PIEL, 0.7), w=4)
    F = pasillo_espejo(t, dict(x=560, y=lerp(990, 970, k), z=lerp(1.0, 1.05, k)), noche=0.0, sabana=max(0.05, sab),
                       dentro=lambda G: abuela_cuerpo(G, RC, RR, t, mono=True, sonrisa=1.0, mira=(-0.3, -0.2), lado=-1), delante=ab)
    img = luz(F.finish(), F, amb=0.72)
    b = ease_back(seg(t, D * 0.62, D * 0.74))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 250), tr("NOCHEBUENA"), ease_back(seg(t, 0, 0.3)), col=(255, 255, 255), fs=70)
        if b > 0:
            d.rounded_rectangle((540 - 380 * b, 1150, 540 + 380 * b, 1280), 34, fill=(0, 0, 0))
            if b > 0.6: d.text((540, 1215), tr("ESTA NOCHE, NO"), font=font(70), fill=AMAR, anchor="mm")
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 170, 90), 0.1))

def peine(t, D, fi):
    """a las tres, plano abierto del pasillo a oscuras: la sábana en el suelo; la abuela se peina frente al espejo"""
    k = ease(seg(t, 0, D))
    F = pasillo_espejo(t, dict(x=lerp(600, 580, k), y=lerp(1180, 1120, k), z=lerp(0.68, 0.78, k)), suelo=True,
                       dentro=_reflejo(t, ancha=0.5, mira=(0.3, 0.1), peina=1.0),
                       delante=lambda F: abuela_cuerpo(F, AC, AR, t, peina=1.0, lado=1, llora=1.0, mira=(0.6, 0.2)))
    img = luz(F.finish(), F, amb=0.36)
    p = ease_back(seg(t, 0.1, 0.4))
    def ov(im):
        d = ImageDraw.Draw(im)
        if p > 0:
            d.rounded_rectangle((540 - 150 * p, 230, 540 + 150 * p, 330), 26, fill=(0, 0, 0))
            if p > 0.6: d.text((540, 280), "3:00", font=font(76), fill=ROJO, anchor="mm")
        return im
    return img, dict(grain=8, overlay=ov, dark=0.05)

def llora(t, D, fi):
    """primer plano de la abuela: se peina despacio, llorando"""
    k = ease(seg(t, 0, D))
    F = pasillo_espejo(t, dict(x=lerp(420, 400, k), y=lerp(1000, 980, k), z=lerp(1.55, 1.75, k)), dentro=_reflejo(t),
                       delante=lambda F: abuela_cuerpo(F, AC, AR, t * 0.8, peina=1.0, lado=1, llora=1.0, mira=(0.6, 0.3)))
    img = luz(F.finish(), F, amb=0.42, fr=0.5)
    return img, dict(grain=7, dark=0.04)

def reflejo(t, D, fi):
    """primer plano del espejo: el reflejo no llora; la sonrisa se estira y los ojos giran hacia ti"""
    k = ease(seg(t, 0, D))
    g = seg(t, D * 0.35, D * 0.6)
    F = pasillo_espejo(t, dict(x=lerp(780, 790, k), y=lerp(1000, 980, k), z=lerp(1.6, 1.85, k)),
                       dentro=_reflejo(t, ancha=lerp(0.4, 1.0, g), mira=(lerp(0.6, -0.15, g), lerp(0.2, 0.05, g)), peina=1.0))
    img = luz(F.finish(), F, amb=0.4, fa=0.4)
    return img, dict(grain=8, tint=((255, 0, 30), 0.05 * g), dark=0.05)

def pides(t, D, fi):
    """tú, en primer plano, temblando; detrás, la abuela llorando y el reflejo que te sonríe"""
    k = ease(seg(t, 0, D))
    def yo(F):
        abuela_cuerpo(F, AC, AR, t, peina=1.0, lado=1, llora=1.0, mira=(0.6, 0.2))
        cara_nino(F, (990, 1330), 210, t, miedo=1.0, mira=(-0.5, -0.2), luz=0.0)
    F = pasillo_espejo(t, dict(x=lerp(620, 640, k), y=lerp(1060, 1050, k), z=lerp(0.8, 0.86, k)), dentro=_reflejo(t, mira=(0.6, 0.3)), delante=yo)
    img = luz(F.finish(), F, amb=0.38, extra=[(*_scr(F, 990, 1330), 380 * F.z, 0.6, FRIO)])
    return img, dict(grain=8, dark=0.08)

def voltea(t, D, fi):
    """giro: la abuela del pasillo se voltea y es la que sonríe (gris, ojos sin brillo); dentro del espejo, tu abuela de
    verdad llora y golpea el vidrio"""
    te = D * 0.12
    g = 1.0 if t >= te else 0.0
    k = ease(seg(t, 0, D))
    fl = 0.0
    if t > D * 0.8: fl = 0.5 if int(t * 14) % 4 == 0 else 0.1
    if g:
        afuera = lambda F: abuela_cuerpo(F, AC, AR, t, ancha=1.0, ojos_vivos=False, gris=0.4, mira=(0.0, 0.1))
        def dentro(G):
            abuela_cuerpo(G, RC, RR, t, llora=1.0, grito=0.6 + 0.4 * max(0.0, math.sin(t * 6)), mira=(-0.6, 0.1), lado=-1)
            manos_vidrio(G, RC, RR, t, golpe=seg(t, te, te + 0.4))
    else:
        afuera = lambda F: abuela_cuerpo(F, AC, AR, t, peina=1.0, lado=1, llora=1.0, mira=(0.6, 0.2))
        dentro = _reflejo(t)
    F = pasillo_espejo(t, dict(x=lerp(560, 560, k), y=lerp(1000, 990, k), z=lerp(1.02, 1.12, k)), dentro=dentro, delante=afuera)
    img = luz(F.finish(), F, amb=0.42 - 0.2 * (fl > 0.4), fa=1.0 - fl)
    hit = max(0.0, 1 - abs(t - te) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.08 * g), flash=((255, 255, 255), 0.3 * hit),
                     glitch=0.3 if abs(t - te) < 0.08 else 0.0)

def final(t, D, fi):
    """penumbra roja: la abuela gris sonriendo de más en el pasillo; dentro del espejo, la de verdad golpea el vidrio"""
    def dentro(G):
        abuela_cuerpo(G, RC, RR, t, llora=1.0, grito=0.8, mira=(-0.6, 0.1), lado=-1)
        manos_vidrio(G, RC, RR, t, golpe=1.0)
    F = pasillo_espejo(t, dict(x=560, y=700, z=1.0), dentro=dentro,
                       delante=lambda F: abuela_cuerpo(F, AC, AR, t, ancha=1.0, ojos_vivos=False, gris=0.55, mira=(0.0, 0.1)))
    img = luz(F.finish(), F, amb=0.36)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.16 * pp if pp > 0 else 0.08), dark=0.18,
                     glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(espejo=espejo, cena=cena, peine=peine, llora=llora, reflejo=reflejo, pides=pides, voltea=voltea, final=final)
PAUSA = dict(espejo=0.25, cena=0.2, peine=0.25, llora=0.25, reflejo=0.25, pides=0.3, voltea=0.4, final=1.2)
