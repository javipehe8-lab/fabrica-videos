"""Si oyes esto a las 3AM — 65: "El reflejo de tu hermanito". Cada noche tu hermanito le hace muecas al espejo y dice que
el niño de adentro las copia… tarde (pista). A las tres el agua te despierta: está en el baño cepillándose. Él sigue
cepillándose, pero su reflejo ya terminó: se seca la boca, te mira a ti y te saluda. Sin pensar, le devuelves el saludo.
Giro: tu hermanito se voltea, con la boca llena de espuma: "¡No le contestes!". Bajas la mano… y tu reflejo sigue
saludando: lo del espejo ahora está en el tuyo.
Piezas nuevas reutilizables: nino_frente (niño en pijama de frente: se cepilla con espuma, se seca con una toalla,
saluda, hace muecas con la lengua y las manos en las orejas; sonrisa demasiado ancha, ojos en blanco, piel gris, grita),
nino_espalda (el mismo de espaldas, cepillándose o con las manos en las orejas), bano_espejo (baño de azulejos con un
espejo grande sobre el lavabo; lo de dentro del espejo se dibuja aparte y se recorta con el vidrio; dentro se ve la puerta
del baño abierta al pasillo), mano_pov (tu mano en pijama que sube desde abajo y saluda)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 206, 150)
FRIO = (190, 220, 255)
PIEL_N = (240, 212, 188)
PELO_H = (124, 80, 44)             # tu hermanito: pelo castaño claro, pijama verde de rayas
PIJ_H = (84, 168, 116)
PELO_T = (52, 34, 24)              # tú: pelo oscuro, pijama azul
PIJ_T = (72, 98, 176)
AZULEJO = (150, 184, 190)
TOALLA = (240, 140, 150)
ESPUMA = (250, 252, 255)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- el niño ----------
def _pelo(F, hx, hy, r, col):
    for i in range(8):                                                                                  # pelo revuelto
        a = math.pi * (1.08 + i * 0.12)
        F.circle((hx + math.cos(a) * r * 0.62, hy - r * 0.36 + math.sin(a) * r * 0.5), r * 0.36, fill=col)
    F.circle((hx + r * 0.1, hy - r * 0.95), r * 0.14, fill=col)                                         # remolino

def _mano_abierta(F, p, r, piel, ang=0.0):
    """mano abierta con 4 dedos y el pulgar; ang en grados (0 = dedos hacia arriba)"""
    x, y = p
    a0 = math.radians(ang)
    for j in range(4):
        aa = a0 + math.radians(-24 + j * 16)
        F.line([(x + math.sin(aa) * r * 0.2, y - math.cos(aa) * r * 0.2), (x + math.sin(aa) * r * 0.62, y - math.cos(aa) * r * 0.62)], piel, r * 0.17)
    aa = a0 + math.radians(-70)
    F.line([(x, y), (x + math.sin(aa) * r * 0.48, y - math.cos(aa) * r * 0.48)], piel, r * 0.18)
    F.circle((x, y), r * 0.3, fill=piel)

def _brazo(F, sh, hand, col, r, lado, piel, mano=True, ang=0.0):
    el = (lerp(sh[0], hand[0], 0.5) + lado * r * 0.45, lerp(sh[1], hand[1], 0.5) + r * 0.25)
    F.line([sh, el, hand], col, r * 0.36)
    if mano: _mano_abierta(F, hand, r * 0.55, piel, ang)

def nino_frente(F, c, r, t, pij=PIJ_H, pelo=PELO_H, cepilla=0.0, espuma=0.0, ancha=0.0, blancos=0.0, gris=0.0,
                saluda=0.0, seca=0.0, lengua=0.0, orejas=0.0, miedo=0.0, grito=0.0, mira=(0.0, 0.0), lado=1):
    """niño en pijama de rayas, de frente. cepilla: mueve el cepillo en la boca (con espuma); seca 0-1: la toalla en la
    boca; saluda 0-1: levanta la mano y saluda; ancha 0-1: sonrisa demasiado ancha; blancos: ojos en blanco;
    lengua + orejas: la mueca (lengua afuera y manos en las orejas); grito/miedo: asustado"""
    hx, hy = c
    piel = _mix(PIEL_N, GRISP, gris)
    # cuerpo
    F.ellipse((hx, hy + r * 2.15), r * 1.5, r * 1.05, fill=pij)
    F.rect(hx - r * 1.5, hy + r * 2.15, hx + r * 1.5, hy + r * 6.0, fill=pij)
    for k in range(6): F.line([(hx - r * 1.5, hy + r * (1.55 + k * 0.5)), (hx + r * 1.5, hy + r * (1.55 + k * 0.5))], _osc(pij, 0.8), r * 0.12)
    F.rect(hx - r * 0.25, hy + r * 0.72, hx + r * 0.25, hy + r * 1.2, fill=_osc(piel, 0.86))
    F.d.chord([*F.P(hx - r * 0.5, hy + r * 0.95), *F.P(hx + r * 0.5, hy + r * 1.5)], 0, 180, fill=_osc(pij, 0.7))  # cuello del pijama
    # cabeza
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.86, hy + r * 0.05), r * 0.15, r * 0.21, fill=_osc(piel, 0.9))
    F.ellipse((hx, hy), r * 0.86, r * 0.92, fill=piel)
    _pelo(F, hx, hy, r, pelo)
    for s_ in (-1, 1):                                                                                  # mejillas
        F.circle((hx + s_ * r * 0.5, hy + r * 0.38), r * 0.12, fill=_mix(piel, (240, 120, 130), 0.35 * (1 - gris) * (1 - blancos)))
    up = clamp(max(miedo, grito))
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.06
        if blancos > 0.5:                                                                               # ojos en blanco, sin pupila
            F.line([(hx + s_ * r * 0.13, ey - r * 0.2), (hx + s_ * r * 0.5, ey - r * 0.27)], pelo, r * 0.07)
            F.ellipse((ex, ey), r * 0.17, r * 0.15, fill=(252, 252, 250), outline=_mix(piel, (40, 30, 30), 0.6), w=r * 0.025)
            F.arc((ex, ey + r * 0.02), r * 0.22, 20, 160, _mix(piel, (90, 80, 110), 0.55), r * 0.04)     # ojeras
            continue
        F.line([(hx + s_ * r * 0.14, ey - r * lerp(0.22, 0.36, up)), (hx + s_ * r * 0.5, ey - r * lerp(0.26, 0.3, up))], pelo, r * 0.07)
        F.ellipse((ex, ey), r * 0.15, r * lerp(0.11, 0.18, up), fill=(250, 250, 255))
        px, py = ex + mira[0] * r * 0.06, ey + mira[1] * r * 0.05
        F.circle((px, py), r * lerp(0.085, 0.06, up), fill=(20, 16, 14))
        F.circle((px - r * 0.025, py - r * 0.03), r * 0.026, fill=(255, 255, 255))
    F.line([(hx, hy + r * 0.2), (hx - r * 0.05, hy + r * 0.38), (hx + r * 0.04, hy + r * 0.4)], _osc(piel, 0.75), r * 0.04)
    my = hy + r * 0.6
    if ancha > 0.05:                                                                                    # la sonrisa de más
        w_ = r * lerp(0.3, 0.78, ancha)
        F.d.chord([*F.P(hx - w_, my - r * 0.18), *F.P(hx + w_, my + r * lerp(0.16, 0.3, ancha))], 0, 180, fill=(80, 18, 28))
        F.rect(hx - w_ * 0.86, my - r * 0.01, hx + w_ * 0.86, my + r * 0.085, fill=(240, 236, 226))
        n = int(6 + 8 * ancha)
        for k in range(1, n): F.line([(hx - w_ * 0.86 + k * w_ * 1.72 / n, my), (hx - w_ * 0.86 + k * w_ * 1.72 / n, my + r * 0.08)], (150, 140, 130), r * 0.012)
        for s_ in (-1, 1): F.arc((hx + s_ * (w_ + r * 0.02), my - r * 0.02), r * 0.09, 90 - s_ * 60, 90 + s_ * 60, _osc(piel, 0.7), r * 0.025)
    elif grito > 0.05:
        o = grito * (0.75 + 0.25 * math.sin(t * 18))
        F.ellipse((hx, my + r * 0.05), r * 0.17, r * (0.06 + 0.2 * o), fill=(70, 20, 28))
    elif lengua > 0.05:
        F.ellipse((hx, my), r * 0.16, r * 0.08, fill=(70, 20, 28))
        F.ellipse((hx, my + r * 0.1 * lengua), r * 0.11, r * 0.13 * lengua, fill=(236, 110, 130))
    elif cepilla > 0.05:
        F.ellipse((hx, my), r * 0.13, r * 0.07, fill=(70, 20, 28))
    else:
        F.arc((hx, my - r * 0.16), r * 0.2, 50, 130, (130, 60, 64), r * 0.045)
    if espuma > 0.05:                                                                                   # espuma de la pasta
        rnd = random.Random(5)
        for i in range(9):
            a = rnd.uniform(0, math.pi * 2)
            F.circle((hx + math.cos(a) * r * 0.2, my + math.sin(a) * r * 0.08 + r * 0.03), r * rnd.uniform(0.04, 0.07) * espuma, fill=ESPUMA)
        F.ellipse((hx + r * 0.05, my + r * 0.18), r * 0.03, r * 0.05 * espuma, fill=ESPUMA)             # una gota que cae
    # brazos
    shs = {s_: (hx + s_ * r * 1.2, hy + r * 1.75) for s_ in (-1, 1)}
    if orejas > 0.02:
        o = ease(orejas)
        for s_ in (-1, 1):
            hnd = (hx + s_ * r * lerp(1.4, 1.05, o), hy + lerp(r * 2.8, -r * 0.05, o))
            _brazo(F, shs[s_], hnd, pij, r, s_, piel, ang=s_ * (20 + 15 * math.sin(t * 14)))
    elif seca > 0.02:
        s = ease(seca); dx = math.sin(t * 2.2) * r * 0.12 * s
        for s_ in (-1, 1): _brazo(F, shs[s_], (hx + s_ * r * 0.55 + dx, lerp(hy + r * 2.8, my + r * 0.05, s)), pij, r, s_, piel, mano=False)
        if s > 0.3:
            y0 = lerp(hy + r * 2.4, my - r * 0.2, s)
            F.poly([(hx - r * 0.6 + dx, y0), (hx + r * 0.6 + dx, y0 - r * 0.05), (hx + r * 0.7 + dx, y0 + r * 1.3), (hx - r * 0.55 + dx, y0 + r * 1.35)],
                   fill=TOALLA, outline=_osc(TOALLA, 0.75), w=r * 0.02)
            for k in range(3): F.line([(hx - r * 0.5 + dx, y0 + r * (0.4 + k * 0.3)), (hx + r * 0.6 + dx, y0 + r * (0.38 + k * 0.3))], _osc(TOALLA, 0.85), r * 0.03)
        for s_ in (-1, 1): F.circle((hx + s_ * r * 0.55 + dx, lerp(hy + r * 2.8, my + r * 0.05, s)), r * 0.2, fill=piel)
    else:
        if saluda > 0.02:
            s = ease(saluda)
            hnd = (hx + lado * r * lerp(1.4, 1.55, s), hy + lerp(r * 2.9, -r * 0.35, s))
            _brazo(F, shs[lado], hnd, pij, r, lado, piel, ang=lado * 25 * math.sin(t * 8) * s)
        elif cepilla > 0.02:
            dx = math.sin(t * 15) * r * 0.1 * cepilla
            hnd = (hx + lado * r * 0.62 + dx, my + r * 0.3)
            F.line([(hnd[0] - lado * r * 0.05, hnd[1] - r * 0.12), (hx + lado * r * 0.05 + dx, my + r * 0.02)], (90, 200, 230), r * 0.09)  # cepillo
            _brazo(F, shs[lado], hnd, pij, r, lado, piel, mano=False)
            F.ellipse(hnd, r * 0.19, r * 0.17, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)       # puño
        # el otro brazo, abajo
        o_ = -lado if (saluda > 0.02 or cepilla > 0.02) else None
        for s_ in ((o_,) if o_ else (-1, 1)):
            F.line([shs[s_], (hx + s_ * r * 1.55, hy + r * 2.8), (hx + s_ * r * 1.45, hy + r * 3.7)], pij, r * 0.36)

def nino_espalda(F, c, r, t, pij=PIJ_H, pelo=PELO_H, cepilla=0.0, orejas=0.0, lado=1, gira=0.0):
    """el mismo niño de espaldas: la nuca, las orejas y el codo que se mueve al cepillarse (lado = mano del cepillo)"""
    hx, hy = c
    F.ellipse((hx, hy + r * 2.15), r * 1.5, r * 1.05, fill=pij)
    F.rect(hx - r * 1.5, hy + r * 2.15, hx + r * 1.5, hy + r * 6.0, fill=pij)
    for k in range(6): F.line([(hx - r * 1.5, hy + r * (1.55 + k * 0.5)), (hx + r * 1.5, hy + r * (1.55 + k * 0.5))], _osc(pij, 0.8), r * 0.12)
    F.rect(hx - r * 0.28, hy + r * 0.6, hx + r * 0.28, hy + r * 1.2, fill=_osc(PIEL_N, 0.8))
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.86, hy + r * 0.08), r * 0.15, r * 0.21, fill=_osc(PIEL_N, 0.85))
    F.ellipse((hx, hy), r * 0.88, r * 0.94, fill=pelo)
    _pelo(F, hx, hy, r, pelo)
    for k in range(-2, 3): F.arc((hx + k * r * 0.2, hy + r * 0.3), r * 0.5, 60, 120, _osc(pelo, 0.8), r * 0.03)
    if orejas > 0.02:
        o = ease(orejas)
        for s_ in (-1, 1):
            hnd = (hx + s_ * r * lerp(1.4, 1.1, o), hy + lerp(r * 2.8, -r * 0.05, o))
            el = (hx + s_ * r * 1.75, hy + r * lerp(2.3, 1.2, o))
            F.line([(hx + s_ * r * 1.2, hy + r * 1.75), el, hnd], pij, r * 0.36)
            F.circle(hnd, r * 0.18, fill=PIEL_N)
    if cepilla > 0.02:                                                                                  # el codo se mueve
        dy = math.sin(t * 15) * r * 0.1 * cepilla
        el = (hx + lado * r * 1.75, hy + r * 1.15 + dy)
        F.line([(hx + lado * r * 1.2, hy + r * 1.75), el, (hx + lado * r * 0.85, hy + r * 0.55 + dy)], pij, r * 0.38)
        F.line([(hx - lado * r * 1.2, hy + r * 1.75), (hx - lado * r * 1.55, hy + r * 2.8), (hx - lado * r * 1.45, hy + r * 3.7)], pij, r * 0.36)

def mano_pov(F, x, y, r, t, saluda=1.0, pij=PIJ_T):
    """tu mano (en primera persona): la manga sube desde abajo y la mano saluda"""
    s = ease(saluda)
    hy = lerp(y + r * 6, y, s)
    F.line([(x + r * 1.6, hy + r * 6), (x + r * 0.5, hy + r * 2.4), (x, hy + r * 0.4)], pij, r * 1.1)
    F.ellipse((x + r * 0.05, hy + r * 0.55), r * 0.62, r * 0.25, fill=_osc(pij, 0.8))                   # puño de la manga
    _mano_abierta(F, (x, hy), r * 1.5, PIEL_N, ang=22 * math.sin(t * 7) * s)

# ---------- el baño ----------
MX0, MY0, MX1, MY1 = 430, 600, 1050, 1300          # el espejo
ENC = 1340                                         # la encimera
AC, AR = (300, 1160), 225                          # tu hermanito, delante del espejo (de espaldas)
RC, RR = (740, 930), 165                           # su reflejo
YC, YR = (880, 1010), 95                           # tú, reflejado en la puerta del fondo
PUERTA = (790, 760, 975, 1300)                    # la puerta del baño, vista dentro del espejo

def _azulejos(F, x0, y0, x1, y1, col=AZULEJO, paso=110):
    F.rect(x0, y0, x1, y1, fill=col)
    for x in range(int(x0 // paso) * paso, int(x1) + paso, paso): F.line([(x, y0), (x, y1)], _osc(col, 0.82), 5)
    for y in range(int(y0 // paso) * paso, int(y1) + paso, paso): F.line([(x0, y), (x1, y)], _osc(col, 0.82), 5)

def bano_espejo(t, cam, dentro=None, delante=None, noche=1.0, agua=0.0, tubo=1.0):
    """el baño: azulejos, un espejo grande sobre el lavabo con su fluorescente, la llave del agua. dentro(G) dibuja lo
    reflejado (se recorta con el vidrio); dentro siempre se ve la puerta del baño abierta al pasillo oscuro"""
    F = Frame(gradient((40, 50, 56), (18, 22, 26)), cam)
    az = _mix(AZULEJO, (70, 88, 96), 0.55 * noche)
    _azulejos(F, -2000, -2000, 3000, 2000, az)
    F.rect(-2000, 1900, 3000, 4000, fill=_mix((200, 196, 186), (90, 88, 84), 0.5 * noche))
    # el reflejo
    G = Frame(gradient((40, 50, 56), (18, 22, 26)), dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy))
    _azulejos(G, -2000, -2000, 3000, 2000, _osc(az, 0.8), paso=90)
    x0, y0, x1, y1 = PUERTA
    G.rect(x0 - 22, y0 - 22, x1 + 22, y1, fill=(230, 226, 214) if noche < 0.5 else (120, 118, 112))      # marco
    G.rect(x0, y0, x1, y1, fill=_mix((120, 100, 80), (8, 8, 12), noche))                               # el pasillo, oscuro
    G.rect(470, 1120, 680, 1300, fill=_osc(az, 0.6))                                                   # toallero reflejado
    if dentro: dentro(G)
    mk = Image.new("L", F.img.size, 0)
    ImageDraw.Draw(mk).rectangle([*F.P(MX0, MY0), *F.P(MX1, MY1)], fill=255)
    F.img.paste(G.img, (0, 0), mk)
    F.d = ImageDraw.Draw(F.img)
    F.line([(MX0 + 60, MY0 + 120), (MX0 + 160, MY0 + 30)], (220, 236, 245), 6)                         # brillos del vidrio
    F.line([(MX1 - 120, MY1 - 40), (MX1 - 40, MY1 - 120)], (220, 236, 245), 4)
    F.rect(MX0 - 16, MY0 - 16, MX1 + 16, MY1 + 16, outline=(170, 176, 180), w=16)
    F.rect(MX0 + 90, MY0 - 76, MX1 - 90, MY0 - 40, fill=_mix((90, 96, 100), (236, 248, 255), tubo), outline=(80, 86, 90), w=4)  # fluorescente
    F.rect(MX0 - 80, ENC, MX1 + 80, ENC + 50, fill=(210, 210, 204))                                    # encimera y lavabo
    F.rect(MX0 - 60, ENC + 50, MX1 + 60, 1900, fill=(70, 66, 64))
    for k in range(2): F.rect(MX0 + k * 330, ENC + 110, MX0 + k * 330 + 290, 1840, outline=(52, 50, 48), w=6)
    F.ellipse(((MX0 + MX1) / 2 + 60, ENC + 22), 200, 24, fill=(150, 156, 160))
    gx = (MX0 + MX1) / 2 + 60
    F.line([(gx, ENC), (gx, ENC - 70), (gx - 60, ENC - 70)], (176, 182, 186), 16)                       # la llave
    if agua > 0:
        F.line([(gx - 60, ENC - 62), (gx - 60, ENC + 10)], (170, 210, 240), 7 * agua)
    F.rect(MX0 - 20, ENC - 70, MX0 + 40, ENC, fill=(240, 240, 240)); F.rect(MX0 - 8, ENC - 110, MX0 + 6, ENC - 70, fill=(90, 200, 230))  # vaso
    if delante: delante(F)
    return F

def luz(img, F, amb=0.5, tubo=1.0, extra=()):
    L = [(*_scr(F, (MX0 + MX1) / 2, MY0 - 60), 900 * F.z, 0.9 * tubo, FRIO),
         (*_scr(F, *RC), 380 * F.z, 0.5 * tubo, FRIO), (*_scr(F, *AC), 420 * F.z, 0.5 * tubo, FRIO)]
    return _luces_multi(img, L + list(extra), amb=amb)

def tubo_falla(t, k=1.0):
    """parpadeo del fluorescente"""
    f = 1.0
    for t0 in (0.9, 2.3, 3.4):
        if t0 < t < t0 + 0.09: f = 0.35
    return lerp(1.0, f, k)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 EL REFLEJO"), 200, 64, (255, 255, 255)), (tr("SALUDA PRIMERO…"), 280, 64, (255, 255, 255)),
                             (tr("NO LE CONTESTES"), 420, 110, (255, 40, 50)), (tr("EL SALUDO"), 560, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE HABRÍAS CONTESTADO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _badge(d, p, txt="3:00", y=280):
    if p <= 0: return
    d.rounded_rectangle((540 - 150 * p, y - 50, 540 + 150 * p, y + 50), 26, fill=(0, 0, 0))
    if p > 0.6: d.text((540, y), txt, font=font(76), fill=ROJO, anchor="mm")

# ---------- escenas ----------
def espejo(t, D, fi):
    """primer fotograma: tu hermanito de espaldas, grande, cepillándose; en el espejo su reflejo ya terminó: de frente,
    ojos en blanco, la sonrisa demasiado ancha, saludándote"""
    k = ease(seg(t, 0, D))
    F = bano_espejo(t, dict(x=lerp(620, 630, k), y=lerp(1020, 1005, k), z=lerp(1.18, 1.25, k)),
                    dentro=lambda G: nino_frente(G, RC, RR, t, ancha=0.9, blancos=1.0, gris=0.3, saluda=1.0, lado=1),
                    delante=lambda F: nino_espalda(F, AC, AR, t, cepilla=1.0, lado=1))
    img = luz(F.finish(), F, amb=0.55)
    return img, dict(grain=6, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def muecas(t, D, fi):
    """el recuerdo, antes de dormir, con la luz encendida: se pone las manos en las orejas y saca la lengua; su reflejo
    lo copia… un segundo tarde"""
    k = ease(seg(t, 0, D))
    m = seg(t, D * 0.12, D * 0.3)                                     # él
    mr = seg(t, D * 0.58, D * 0.72)                                   # su reflejo, tarde
    F = bano_espejo(t, dict(x=lerp(600, 610, k), y=lerp(1030, 1010, k), z=lerp(0.98, 1.04, k)), noche=0.0,
                    dentro=lambda G: nino_frente(G, RC, RR, t, orejas=mr, lengua=ease(mr), mira=(0.0, 0.0)),
                    delante=lambda F: nino_espalda(F, AC, AR, t, orejas=m))
    img = _luces_multi(F.finish(), [(*_scr(F, 740, 500), 1100, 1.0, CALIDO)], amb=0.78)
    p1 = ease_back(seg(t, 0.0, 0.3)); p2 = ease_back(seg(t, D * 0.6, D * 0.72))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 260), tr("ANTES DE DORMIR"), p1, col=(255, 255, 255), fs=70)
        _pop(d, (760, 1180), tr("…TARDE"), p2, col=AMAR, fs=110)
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 170, 90), 0.08))

def agua(t, D, fi):
    """3:00: plano abierto del baño a oscuras, el fluorescente parpadea, el agua corre; él se cepilla y su reflejo
    también, a la vez"""
    k = ease(seg(t, 0, D)); tb = tubo_falla(t)
    F = bano_espejo(t, dict(x=lerp(640, 620, k), y=lerp(1160, 1120, k), z=lerp(0.74, 0.82, k)), agua=1.0, tubo=tb,
                    dentro=lambda G: nino_frente(G, RC, RR, t, cepilla=1.0, espuma=1.0, lado=-1, mira=(0.0, 0.2)),
                    delante=lambda F: nino_espalda(F, AC, AR, t, cepilla=1.0, lado=1))
    img = luz(F.finish(), F, amb=0.32, tubo=tb)
    p = ease_back(seg(t, 0.1, 0.4))
    def ov(im):
        _badge(ImageDraw.Draw(im), p); return im
    return img, dict(grain=8, overlay=ov, dark=0.05)

def seca(t, D, fi):
    """primer plano del espejo: él sigue cepillándose (su codo, a la izquierda), pero el reflejo deja el cepillo y se
    seca la boca despacio con la toalla"""
    k = ease(seg(t, 0, D)); s = seg(t, D * 0.2, D * 0.45)
    F = bano_espejo(t, dict(x=lerp(640, 660, k), y=lerp(990, 980, k), z=lerp(1.45, 1.62, k)),
                    dentro=lambda G: nino_frente(G, RC, RR, t * (1 - 0.6 * s), cepilla=1.0 - s, espuma=1.0 - s, seca=s, lado=-1, mira=(0.0, 0.1)),
                    delante=lambda F: nino_espalda(F, AC, AR, t, cepilla=1.0, lado=1))
    img = luz(F.finish(), F, amb=0.4)
    return img, dict(grain=7, dark=0.05, tint=((255, 0, 30), 0.03 * s))

def saluda(t, D, fi):
    """el reflejo baja la toalla, sus ojos se quedan en blanco, la sonrisa se estira… y te saluda a ti"""
    k = ease(seg(t, 0, D)); g = seg(t, D * 0.1, D * 0.45); w = seg(t, D * 0.5, D * 0.7)
    F = bano_espejo(t, dict(x=lerp(720, 720, k), y=lerp(950, 930, k), z=lerp(1.9, 2.25, k)),
                    dentro=lambda G: nino_frente(G, RC, RR, t, seca=max(0.0, 1 - g * 2), ancha=ease(g), blancos=1.0 if g > 0.5 else 0.0,
                                                 gris=0.3 * g, saluda=w, lado=1, mira=(0.0, 0.0)),
                    delante=lambda F: nino_espalda(F, AC, AR, t, cepilla=1.0, lado=1))
    img = luz(F.finish(), F, amb=0.38)
    return img, dict(grain=8, tint=((255, 0, 30), 0.06 * g), dark=0.06)

def contestas(t, D, fi):
    """plano abierto desde la puerta: tu mano sube y le devuelve el saludo; en el espejo, tú en la puerta saludando y el
    reflejo de tu hermanito, sonriendo de más. Él sigue cepillándose, de espaldas"""
    k = ease(seg(t, 0, D)); s = seg(t, D * 0.25, D * 0.55)
    def dentro(G):
        nino_frente(G, YC, YR, t, pij=PIJ_T, pelo=PELO_T, saluda=s, miedo=0.8, lado=1, mira=(-0.3, 0.0))
        nino_frente(G, RC, RR, t, ancha=1.0, blancos=1.0, gris=0.35, saluda=1.0, lado=-1)
    def delante(F):
        nino_espalda(F, AC, AR, t, cepilla=1.0, lado=1)
        mano_pov(F, 860, 1560, 80, t, saluda=s)
    F = bano_espejo(t, dict(x=lerp(660, 650, k), y=lerp(1120, 1110, k), z=lerp(0.84, 0.88, k)), dentro=dentro, delante=delante)
    img = luz(F.finish(), F, amb=0.36, extra=[(*_scr(F, *YC), 260 * F.z, 0.6, FRIO)])
    return img, dict(grain=8, dark=0.06)

def giro(t, D, fi):
    """giro: tu hermanito se voltea con la boca llena de espuma y grita '¡No le contestes!'. Bajas la mano… y en el
    espejo, tu reflejo sigue saludando: ojos en blanco, la sonrisa enorme. El suyo ya es normal: es su espalda"""
    tv = 1.35                                                         # bajas la mano ("Bajas la mano…")
    to = 3.55                                                         # "…y tu reflejo sigue saludando"
    b = seg(t, tv, tv + 0.5)
    o = seg(t, to, to + 0.4)                                          # tu reflejo se transforma
    push = ease(seg(t, tv + 0.6, D))
    def dentro(G):
        nino_espalda(G, RC, RR, t, lado=-1)                           # su reflejo: él, volteado, de espaldas
        nino_frente(G, YC, YR, t, pij=PIJ_T, pelo=PELO_T, saluda=1.0, ancha=o, blancos=1.0 if o > 0.4 else 0.0,
                    gris=0.35 * o, miedo=0.8 * (1 - o), lado=1)
    def delante(F):
        nino_frente(F, AC, AR, t, espuma=1.0, grito=1.0 if t < 1.1 else 0.0, miedo=1.0, mira=(0.5, -0.2), lado=1)
        mano_pov(F, 860, 1560, 80, t * (1 - b), saluda=1.0 - b)
    cam = dict(x=lerp(660, YC[0], push), y=lerp(1110, YC[1], push), z=lerp(0.88, 2.4, push))
    F = bano_espejo(t, cam, dentro=dentro, delante=delante, tubo=tubo_falla(t, 0.6))
    img = luz(F.finish(), F, amb=0.38, extra=[(*_scr(F, *YC), 260 * F.z, 0.7, FRIO)])
    hit = max(0.0, 1 - abs(t - (to + 0.05)) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.1 * o), flash=((255, 255, 255), 0.3 * hit),
                     glitch=0.3 if abs(t - (to + 0.05)) < 0.07 else 0.0)

def final(t, D, fi):
    """penumbra roja: en el espejo, tu reflejo sigue saludando con la sonrisa enorme; tu hermanito, asustado. La regla"""
    def dentro(G):
        nino_espalda(G, RC, RR, t, lado=-1)
        nino_frente(G, YC, YR, t, pij=PIJ_T, pelo=PELO_T, saluda=1.0, ancha=1.0, blancos=1.0, gris=0.4, lado=1)
    F = bano_espejo(t, dict(x=700, y=860, z=1.0), dentro=dentro,
                    delante=lambda F: nino_frente(F, AC, AR, t, espuma=1.0, miedo=1.0, mira=(0.5, -0.2)))
    img = luz(F.finish(), F, amb=0.38, extra=[(*_scr(F, *YC), 260 * F.z, 0.7, FRIO)])
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.12, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(espejo=espejo, muecas=muecas, agua=agua, seca=seca, saluda=saluda, contestas=contestas, giro=giro, final=final)
PAUSA = dict(espejo=0.2, muecas=0.2, agua=0.2, seca=0.25, saluda=0.3, contestas=0.3, giro=0.5, final=1.0)
