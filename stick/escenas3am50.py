"""Si oyes esto a las 3AM — 50: "La piñata de la posada". Después de la posada, la piñata de estrella sigue colgada en el
patio. Tu tío se fue a su casa a las once. A las tres te llama por la ventana, sonriendo, con su pañuelo rojo para
vendarte los ojos. En la posada él te vendó y contó las vueltas en voz alta (pista). Le escribes: "Llegué a mi casa a
las once. ¿Con quién hablas?". Cierras la cortina, el canto se calla… y una tela te tapa los ojos desde atrás: alguien
cuenta las vueltas pegado a tu oreja.
Piezas nuevas reutilizables: cara_tio (primer plano del tío: bigote, chamarra, sonrisa que se ensancha, ojos sin brillo),
panuelo / venda_tensa / venda_ojos (el paliacate rojo colgando de una mano, estirado entre dos manos o tapando los ojos),
pinata (piñata de estrella de 7 picos con flecos, que se balancea), patio_posada (patio con luces y papel picado, de
fiesta o de noche), ventana_tio (la ventana de tu cuarto con alguien asomado y cortinas que se cierran)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am48 import cara_vc, _luz

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
AZUL = (150, 200, 255)
CALIDO = (255, 200, 140)
LUNA = (170, 190, 255)
VERDE = (90, 220, 120)
PIEL_T = (224, 178, 140)
PELO_T = (28, 22, 20)
CHAMARRA = (118, 72, 42)
CAMISA = (170, 40, 44)
GRISP = (168, 172, 180)
PANU = (204, 26, 36)                     # el paliacate rojo
PARED = (34, 34, 50)
CORT = (120, 36, 48)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- el tío ----------
def cara_tio(F, c, r, t, sonrisa=1.0, ancha=0.0, habla=0.0, mira=(0.0, 0.0), gris=0.0, ojos_vivos=True, cuerpo=True, rim=None):
    """primer plano del tío: chamarra café, camisa de cuadros, pelo negro peinado de lado, cejas gruesas y bigote.
    ancha 0-1: la sonrisa se estira demasiado; habla: la boca se mueve sin dejar de sonreír; gris: la piel se apaga;
    rim: color de contraluz alrededor de la cabeza"""
    hx, hy = c
    piel = _mix(PIEL_T, GRISP, gris)
    cham = _mix(CHAMARRA, (40, 40, 46), gris * 0.6)
    if rim:
        F.ellipse((hx, hy + r * 2.1), r * 1.86, r * 1.06, fill=rim)
        F.ellipse((hx, hy - r * 0.05), r * 0.92, r * 1.1, fill=rim)
    if cuerpo:
        F.ellipse((hx, hy + r * 2.1), r * 1.8, r * 1.0, fill=cham)                                     # chamarra
        F.poly([(hx - r * 0.5, hy + r * 1.12), (hx + r * 0.5, hy + r * 1.12), (hx, hy + r * 2.0)], fill=_mix(CAMISA, (60, 60, 66), gris * 0.6))
        for k in range(-2, 3):                                                                         # cuadros de la camisa
            F.line([(hx + k * r * 0.16, hy + r * 1.15), (hx + k * r * 0.06, hy + r * 1.85)], _mix((40, 24, 24), CAMISA, 0.3), r * 0.03)
        for k in range(3):
            y = hy + r * (1.3 + k * 0.2); w_ = r * 0.42 * (1 - (k * 0.2 + 0.2) / 0.9)
            F.line([(hx - w_, y), (hx + w_, y)], _mix((40, 24, 24), CAMISA, 0.3), r * 0.03)
        for s_ in (-1, 1):                                                                             # solapas
            F.poly([(hx + s_ * r * 0.5, hy + r * 1.1), (hx + s_ * r * 0.12, hy + r * 1.95), (hx + s_ * r * 0.75, hy + r * 1.55)], fill=_osc(cham, 1.25))
        F.rect(hx - r * 0.27, hy + r * 0.72, hx + r * 0.27, hy + r * 1.18, fill=_osc(piel, 0.86))      # cuello
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.82, hy + r * 0.08), r * 0.15, r * 0.23, fill=_osc(piel, 0.9))   # orejas
    F.ellipse((hx, hy), r * 0.82, r * 0.98, fill=piel)                                                 # cara
    F.d.chord([*F.P(hx - r * 0.86, hy - r * 1.12), *F.P(hx + r * 0.86, hy - r * 0.02)], 180, 360, fill=PELO_T)   # pelo
    F.poly([(hx - r * 0.84, hy - r * 0.55), (hx - r * 0.2, hy - r * 1.12), (hx + r * 0.75, hy - r * 0.95), (hx + r * 0.2, hy - r * 0.82),
            (hx - r * 0.5, hy - r * 0.62)], fill=PELO_T)                                               # copete peinado de lado
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.76, hy - r * 0.3), r * 0.06, r * 0.16, fill=PELO_T)   # patillas
    for s_ in (-1, 1):
        F.ellipse((hx + s_ * r * 0.52, hy + r * 0.36), r * 0.15, r * 0.09, fill=_mix(piel, (220, 110, 100), 0.45 * (1 - gris)))   # mejillas
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.02
        F.line([(ex - r * 0.2, ey - r * 0.2 - s_ * r * 0.02), (ex + r * 0.2, ey - r * 0.24 + s_ * r * 0.03)], PELO_T, r * 0.11)   # cejas gruesas
        F.ellipse((ex, ey), r * 0.16, r * 0.12, fill=_mix((250, 250, 246), (196, 200, 210), gris))
        px, py = ex + mira[0] * r * 0.07, ey + mira[1] * r * 0.04
        pr = r * lerp(0.08, 0.05, ancha)
        F.circle((px, py), pr, fill=(26, 18, 14))
        if ojos_vivos: F.circle((px - r * 0.025, py - r * 0.03), r * 0.024, fill=(255, 255, 255))
    F.ellipse((hx, hy + r * 0.36), r * 0.13, r * 0.09, fill=_osc(piel, 0.9))                         # nariz
    F.line([(hx - r * 0.02, hy + r * 0.08), (hx - r * 0.06, hy + r * 0.3)], _osc(piel, 0.8), r * 0.03)
    my = hy + r * 0.68
    w_ = r * lerp(0.3, 0.66, ancha)
    o = 0.0
    if habla > 0.02: o = habla * (0.5 + 0.5 * math.sin(t * 15) * (0.6 + 0.4 * math.sin(t * 4.7)))
    if sonrisa > 0.05 or ancha > 0.05:
        lo = my + r * (0.16 + 0.16 * ancha + 0.12 * o)
        F.d.chord([*F.P(hx - w_, my - r * 0.2), *F.P(hx + w_, lo)], 0, 180, fill=(90, 24, 30))
        F.d.chord([*F.P(hx - w_ * 0.92, my - r * 0.14), *F.P(hx + w_ * 0.92, my + r * 0.12)], 0, 180, fill=(236, 232, 222))   # dientes
        if ancha > 0.3:
            for k in range(-6, 7): F.line([(hx + k * w_ * 0.14, my - r * 0.03), (hx + k * w_ * 0.14, my + r * 0.07)], (150, 140, 130), r * 0.015)
        for s_ in (-1, 1): F.arc((hx + s_ * (w_ + r * 0.02), my - r * 0.02), r * 0.12, 60 if s_ > 0 else 120, 200 if s_ < 0 else 340, _osc(piel, 0.72), r * 0.025)
    else:
        F.ellipse((hx, my), r * 0.16, r * (0.03 + 0.1 * o), fill=(80, 24, 30))
    for s_ in (-1, 1):                                                                                 # bigote negro
        F.ellipse((hx + s_ * r * 0.19, hy + r * 0.52), r * 0.25, r * 0.1, fill=PELO_T)
    return (hx, hy)

def _mano(F, x, y, s, piel=PIEL_T, gris=0.0):
    p = _mix(piel, GRISP, gris)
    F.ellipse((x, y), 46 * s, 40 * s, fill=p, outline=_osc(p, 0.7), w=3 * s)
    for k in range(4): F.line([(x - 30 * s + k * 20 * s, y - 30 * s), (x - 28 * s + k * 20 * s, y - 52 * s)], p, 16 * s)

def _lunares(F, pts, n=10, seed=4):
    """los puntitos blancos del paliacate dentro del polígono aproximado (pts)"""
    rnd = np.random.default_rng(seed)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for i in range(n):
        q1, q2 = rnd.random(), rnd.random()
        a, b = pts[0], pts[1]; c_, d_ = pts[-1], pts[-2]
        top = (lerp(a[0], b[0], q1), lerp(a[1], b[1], q1)); bot = (lerp(c_[0], d_[0], q1), lerp(c_[1], d_[1], q1))
        x, y = lerp(top[0], bot[0], 0.15 + 0.7 * q2), lerp(top[1], bot[1], 0.15 + 0.7 * q2)
        F.circle((x, y), (max(xs) - min(xs)) * 0.025 + 2, fill=(245, 240, 236))

def panuelo(F, x, y, largo, t, s=1.0, gris=0.0):
    """el paliacate rojo colgando de una mano (la mano en x, y)"""
    sw = math.sin(t * 2.1) * 18 * s
    pts = [(x - 50 * s, y), (x + 50 * s, y), (x + 60 * s + sw, y + largo * 0.6), (x + 20 * s + sw * 1.4, y + largo), (x - 50 * s + sw, y + largo * 0.85)]
    F.poly(pts, fill=_mix(PANU, (90, 30, 34), gris * 0.5), outline=(90, 10, 16), w=3 * s)
    _lunares(F, [pts[0], pts[1], pts[3], pts[4]], n=12)
    F.line([(x, y + 10 * s), (x + 4 * s + sw * 0.5, y + largo * 0.7)], _osc(PANU, 0.7), 6 * s)
    _mano(F, x, y, s * 1.1, gris=gris)

def venda_tensa(F, xa, xb, y, t, s=1.0, gris=0.0):
    """el paliacate estirado entre dos manos, a la altura y"""
    h = 70 * s; sag = 14 * s
    pts = [(xa, y - h / 2), (xb, y - h / 2), (xb, y + h / 2), ((xa + xb) / 2, y + h / 2 + sag), (xa, y + h / 2)]
    F.poly(pts, fill=_mix(PANU, (90, 30, 34), gris * 0.4), outline=(90, 10, 16), w=3 * s)
    for k in range(9): F.circle((lerp(xa + 30 * s, xb - 30 * s, k / 8), y + 4 * s * math.sin(k * 1.9)), 6 * s, fill=(245, 240, 236))
    for k in range(3): F.line([(lerp(xa, xb, 0.2 + 0.3 * k), y - h / 2 + 6 * s), (lerp(xa, xb, 0.25 + 0.3 * k), y + h / 2)], _osc(PANU, 0.75), 4 * s)
    _mano(F, xa, y, s * 1.15, gris=gris); _mano(F, xb, y, s * 1.15, gris=gris)

def venda_ojos(F, c, r, baja=1.0):
    """el paliacate tapándote los ojos (cara de centro c y radio r, como cara_vc). baja 0-1: cae desde arriba"""
    hx, hy = c
    y = lerp(hy - r * 1.6, hy + r * 0.04, ease(baja))
    h = r * 0.42
    pts = [(hx - r * 0.98, y - h / 2 - r * 0.04), (hx + r * 0.98, y - h / 2 - r * 0.04), (hx + r * 0.95, y + h / 2), (hx, y + h / 2 + r * 0.06), (hx - r * 0.95, y + h / 2)]
    F.poly(pts, fill=PANU, outline=(90, 10, 16), w=r * 0.02)
    for k in range(10): F.circle((lerp(hx - r * 0.8, hx + r * 0.8, k / 9), y + r * 0.05 * math.sin(k * 2.3)), r * 0.03, fill=(245, 240, 236))
    for k in range(4): F.line([(lerp(hx - r * 0.7, hx + r * 0.7, k / 3), y - h / 2), (lerp(hx - r * 0.6, hx + r * 0.75, k / 3), y + h / 2)], _osc(PANU, 0.75), r * 0.02)
    return y

def dedos_grises(F, x, y, lado, r, k=1.0):
    """dedos grises larguísimos que sujetan la venda por detrás de tu cabeza (lado -1 izquierda, 1 derecha)"""
    if k <= 0.02: return
    F.ellipse((x + lado * r * 0.22, y + r * 0.05), r * 0.2, r * 0.26, fill=(14, 14, 18))                 # dorso de la mano, detrás
    F.ellipse((x + lado * r * 0.22, y + r * 0.05), r * 0.17, r * 0.23, fill=_osc(GRISP, 0.75))
    for j in range(3):
        yy = y - r * 0.12 + j * r * 0.12
        pts = [(x + lado * r * 0.25, yy + r * 0.04), (x - lado * r * 0.05, yy - r * 0.02), (x - lado * r * (0.3 + 0.12 * k), yy + r * 0.05)]
        F.line(pts, (14, 14, 18), r * 0.085)
        F.line(pts, GRISP, r * 0.055)
        F.circle(pts[-1], r * 0.03, fill=(200, 200, 196))                                                 # uña

# ---------- la piñata y el patio ----------
PCOL = [(255, 214, 0), (255, 130, 30), (80, 200, 90), (60, 140, 255), (235, 40, 70), (150, 70, 210), (255, 90, 170)]

def pinata(F, cx, cy, R, t, sw=0.0, noche=0.0, cuerda_y=-400):
    """piñata de estrella de 7 picos colgada de una cuerda; sw: balanceo (rad)"""
    NOC = (30, 34, 60)
    a = sw
    px, py = cx + math.sin(a) * (cy - cuerda_y) * 0.15, cy
    F.line([(cx, cuerda_y), (px, py - R * 0.5)], _mix((220, 210, 180), NOC, noche * 0.6), 5)
    for k in range(7):
        an = a * 2 + k * 2 * math.pi / 7 - math.pi / 2
        tip = (px + math.cos(an) * R * 1.75, py + math.sin(an) * R * 1.75)
        b0 = (px + math.cos(an - 0.32) * R * 0.5, py + math.sin(an - 0.32) * R * 0.5)
        b1 = (px + math.cos(an + 0.32) * R * 0.5, py + math.sin(an + 0.32) * R * 0.5)
        col = _mix(PCOL[k], NOC, noche * 0.65)
        F.poly([b0, tip, b1], fill=col, outline=_osc(col, 0.6), w=3)
        F.line([(lerp(b0[0], b1[0], 0.5), lerp(b0[1], b1[1], 0.5)), tip], _osc(col, 0.8), 3)
        for j in range(3):                                                                             # flecos
            ff = (tip[0] + (j - 1) * R * 0.08 + math.sin(t * 3 + k + j) * R * 0.04, tip[1] + R * 0.42)
            F.line([tip, ff], _mix(PCOL[(k + 2 + j) % 7], NOC, noche * 0.65), 5)
    F.circle((px, py), R * 0.56, fill=_mix((255, 90, 170), NOC, noche * 0.65), outline=_mix((140, 30, 90), NOC, noche * 0.5), w=4)
    for j in range(3): F.arc((px, py), R * (0.2 + 0.12 * j), 200, 340, _mix((255, 220, 240), NOC, noche * 0.6), 4)
    return (px, py)

def papel_picado(F, x0, x1, y, t, noche=0.0, n=9):
    F.line([(x0, y), (x1, y)], (20, 20, 26), 3)
    for i in range(n):
        x = lerp(x0, x1, (i + 0.5) / n); w_ = (x1 - x0) / n * 0.8; h = w_ * 1.1
        sw = math.sin(t * 1.7 + i) * 6
        col = _mix(PCOL[i % 7], (30, 34, 60), noche * 0.7)
        F.poly([(x - w_ / 2, y), (x + w_ / 2, y), (x + w_ / 2 + sw, y + h), (x + sw, y + h * 0.85), (x - w_ / 2 + sw, y + h)], fill=col)
        F.circle((x + sw * 0.5, y + h * 0.45), w_ * 0.15, fill=_mix((40, 30, 50), col, 0.3))

def patio_posada(F, t, noche=0.0, sw=None, luz_k=1.0):
    """el patio: muro, cielo, luces de colores en zigzag, papel picado y la piñata colgada en medio. Devuelve los puntos de luz"""
    F.rect(-900, 1240, 2000, 3000, fill=_mix((150, 110, 80), (22, 24, 36), noche))                  # suelo
    F.rect(-900, 820, 2000, 1240, fill=_mix((176, 120, 90), (28, 30, 46), noche))                    # muro del fondo
    for k in range(-6, 12): F.line([(k * 130, 820), (k * 130, 1240)], _mix((150, 100, 74), (22, 24, 38), noche), 3)
    F.rect(-900, 800, 2000, 830, fill=_mix((200, 150, 110), (36, 38, 56), noche))
    F.rect(760, 900, 960, 1240, fill=_mix((90, 56, 40), (14, 14, 22), noche))                         # puerta del patio
    out = luces(F, [(-100, 330), (180, 470), (540, 340), (900, 470), (1180, 330)], t, r=13, k=luz_k)
    papel_picado(F, -60, 1140, 560, t, noche=noche)
    s_ = sw if sw is not None else 0.12 * math.sin(t * 1.3)
    pinata(F, 540, 820, 110, t, sw=s_, noche=noche, cuerda_y=340)
    F.line([(250, 1235), (430, 1180)], _mix((150, 100, 60), (40, 36, 40), noche), 14)                # el palo en el suelo
    return out

# ---------- la ventana ----------
VX0, VX1, VY0, VY1 = 60, 1020, 560, 1600

def _bokeh_luces(modo):
    """lo que se ve detrás del tío: luces de la posada desenfocadas (cálido) o casi apagadas (frío)"""
    key = "bk_" + modo
    if key not in _BG:
        rnd = np.random.default_rng(23)
        if modo == "calido":
            img = gradient((120, 70, 70), (40, 30, 50), W, H)
            cols = PCOL + [(255, 240, 200)] * 3
            n, rr0, rr1, bl = 30, 40, 100, 26
        else:
            img = gradient((26, 30, 56), (8, 8, 16), W, H)
            cols = [(70, 80, 120), (60, 50, 90), (90, 90, 120)]
            n, rr0, rr1, bl = 12, 30, 70, 30
        d = ImageDraw.Draw(img)
        for i in range(n):
            x, y, rr = rnd.uniform(0, W), rnd.uniform(500, 1650), rnd.uniform(rr0, rr1)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=cols[i % len(cols)])
        img = img.filter(ImageFilter.GaussianBlur(bl))
        _BG[key] = img.resize((W * S, H * S), Image.BILINEAR)
    return _BG[key]
_BG = {}

def ventana_tio(t, cam, modo="calido", ancha=0.0, habla=0.0, gris=0.0, ojos_vivos=True, mano="uno", cortina=0.0, hy=1040, r=360):
    """la ventana de tu cuarto vista desde dentro, con el tío asomado (cara enorme) y, detrás, las luces del patio.
    mano 'uno': un paliacate colgando de su mano; 'dos': estirado entre las dos manos. cortina 0-1: se cierra"""
    F = Frame(_bokeh_luces(modo), cam)
    rim = (255, 236, 190) if modo == "calido" else (130, 150, 210)
    cara_tio(F, (540, hy), r, t, sonrisa=1.0, ancha=ancha, habla=habla, gris=gris, ojos_vivos=ojos_vivos, rim=_mix(rim, (0, 0, 0), 0.15))
    if mano == "uno": panuelo(F, 870, hy + r * 0.4, 380, t, s=1.3, gris=gris)
    elif mano == "dos": venda_tensa(F, 250, 830, hy + r * 1.05, t, s=1.3, gris=gris)
    # la pared de tu cuarto alrededor del hueco
    for r_ in ((-900, -900, VX0, 3000), (VX1, -900, 2000, 3000), (VX0, -900, VX1, VY0), (VX0, VY1, VX1, 3000)):
        F.rect(*r_, fill=PARED)
    mc = (70, 62, 70)
    F.rect(VX0 - 34, VY0 - 34, VX1 + 34, VY0, fill=mc); F.rect(VX0 - 34, VY0, VX0, VY1, fill=mc); F.rect(VX1, VY0, VX1 + 34, VY1, fill=mc)
    F.rect(VX0 - 60, VY1, VX1 + 60, VY1 + 40, fill=_osc(mc, 1.2))                                     # repisa
    # cortinas: recogidas a los lados, o cerrándose
    c = ease(cortina)
    for lado in (-1, 1):
        xin = lerp(VX0 + 40 if lado < 0 else VX1 - 40, 540, c)
        xout = VX0 - 120 if lado < 0 else VX1 + 120
        x_a, x_b = (xout, xin) if lado < 0 else (xin, xout)
        F.poly([(x_a, VY0 - 60), (x_b, VY0 - 60), (x_b, VY1 + 20), (x_a, VY1 + 20)], fill=CORT)
        for k in range(1, 6):
            x = lerp(x_a, x_b, k / 6)
            F.line([(x, VY0 - 60), (x + 6 * math.sin(k), VY1 + 20)], _osc(CORT, 0.7), 10)
    F.rect(VX0 - 140, VY0 - 90, VX1 + 140, VY0 - 60, fill=(30, 26, 24))                                # barra
    return F

# ---------- escenas ----------
def ventana(t, D, fi):
    """primer fotograma: la cara del tío enorme en tu ventana, sonriendo, con el paliacate rojo colgando de la mano y las
    luces de la posada encendidas detrás (contraluz)"""
    k = ease(seg(t, 0, D))
    F = ventana_tio(t, dict(x=540, y=lerp(960, 1000, k), z=lerp(1.04, 1.12, k)), modo="calido", ancha=0.15 * k)
    img = F.finish()
    img = _luz(img, *(_scr(F, 540, 1040)), 900, amb=0.72, col=CALIDO)
    return img, dict(grain=6, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.02))

def posada(t, D, fi):
    """el recuerdo: la posada en el patio, cálida; el tío te venda los ojos con su paliacate y te da vueltas; '1… 2… 3…'"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((60, 40, 70), (30, 22, 30)), dict(x=540, y=lerp(960, 930, k), z=lerp(1.0, 1.08, k)))
    out = patio_posada(F, t, noche=0.0)
    TIO = Fig(shirt=CHAMARRA, limb=(240, 240, 240), scale=2.1)
    J = TIO.draw(F, add(STAND, pose(a1u=70, a1l=20, a2u=50, a2l=30)), 720, 1500, f=-1, face="happy", t=t)
    hx, hy = J["head"]; r = L["head"] * 2.1
    F.ellipse((hx, hy + r * 0.35), r * 0.45, r * 0.13, fill=PELO_T)                                    # bigote
    F.d.chord([*F.P(hx - r * 1.02, hy - r * 1.05), *F.P(hx + r * 1.02, hy + r * 0.1)], 180, 360, fill=PELO_T)
    gira = math.sin(t * 5)
    NINO = Fig(shirt=TU.shirt, scale=1.55)
    J2 = NINO.draw(F, add(STAND, pose(a1u=150, a1l=10, a2u=-20)), 450, 1500, f=1 if gira > 0 else -1, face="neutral", t=t)
    F.line([J2["a1h"], (J2["a1h"][0] + 40, J2["a1h"][1] - 190)], (150, 100, 60), 12)                  # el palo
    th, tv = J2["head"]; tr_ = L["head"] * NINO.scale
    F.rect(th - tr_ * 1.05, tv - tr_ * 0.35, th + tr_ * 1.05, tv + tr_ * 0.15, fill=PANU)             # tus ojos vendados
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 500, 0.8)] + [(p, 60, 0.5) for p, _ in out], amb=0.55, warm=CALIDO)
    a = np.asarray(img, np.float32)                                                                    # tono de recuerdo
    g = a.mean(axis=2, keepdims=True)
    a = a * 0.6 + g * np.array([1.08, 0.92, 0.72], np.float32) * 0.4
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    nums = [ease_back(seg(t, D * (0.45 + 0.13 * i), D * (0.52 + 0.13 * i))) for i in range(3)]
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), tr("LA POSADA"), ease_back(seg(t, 0.05, 0.3)), col=(255, 255, 255), fs=86)
        for i, p in enumerate(nums): _pop(d, (300 + i * 240, 450), f"{i + 1}…", p, col=AMAR, fs=110)
        return im
    return img, dict(grain=9, overlay=ov, dark=0.05)

def canto(t, D, fi):
    """el patio vacío a las tres, visto desde tu ventana: las luces apagadas, la piñata balanceándose sola.
    'DALE, DALE, DALE…'"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((16, 18, 40), (6, 6, 14)), dict(x=540, y=lerp(900, 820, k), z=lerp(1.0, 1.28, k)))
    out = patio_posada(F, t, noche=1.0, sw=0.35 * math.sin(t * 2.4), luz_k=0.35)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 300, 0.5)] + [(p, 40, 0.3) for p, _ in out], amb=0.35, warm=LUNA)
    tp = D * 0.49
    ps = [ease_back(seg(t, tp + i * 0.75, tp + i * 0.75 + 0.2)) for i in range(3)]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(ps): _pop(d, (540, 320 + i * 130), tr("DALE,") if i < 2 else tr("DALE…"), p, col=ROJO if i == 2 else (255, 255, 255), fs=110)
        d.text((1030, 1450), "3:00", font=font(56), fill=ROJO, anchor="rm", stroke_width=5, stroke_fill=(0, 0, 0))
        return im
    return img, dict(grain=10, overlay=ov, tint=((255, 0, 30), 0.03))

def _chat(img, t, cx, cy, w, h, msgs):
    """tu celular (coordenadas de pantalla) con el chat del tío. msgs: [(texto, tuyo, aparición 0-1)]"""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle((x0, y0, x1, y1), 44, fill=(14, 14, 18), outline=(90, 90, 100), width=6)
    sx0, sy0, sx1, sy1 = x0 + 18, y0 + 22, x1 - 18, y1 - 22
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 30, fill=(12, 20, 22))
    d.rectangle((sx0, sy0 + 20, sx1, sy0 + 110), fill=(20, 26, 30))
    d.ellipse((sx0 + 24, sy0 + 34, sx0 + 92, sy0 + 102), fill=CHAMARRA)
    d.text((sx0 + 58, sy0 + 68), "T", font=font(40), fill=(255, 255, 255), anchor="mm")
    d.text((sx0 + 112, sy0 + 50), tr("Tío Beto"), font=font(40), fill=(240, 240, 244), anchor="lm")
    d.text((sx0 + 112, sy0 + 90), tr("en línea"), font=font(28), fill=VERDE, anchor="lm")
    d.text((sx1 - 24, sy0 + 66), "3:00", font=font(40), fill=ROJO, anchor="rm")
    y = sy0 + 150
    for txt, tuyo, p in msgs:
        if p <= 0: continue
        lines = txt.split("\n"); fs = 40
        tw = max(d.textlength(l, font=font(fs)) for l in lines)
        bh = 30 + 52 * len(lines)
        bx0 = sx1 - 30 - tw - 40 if tuyo else sx0 + 30
        off = (1 - ease_back(p)) * 40
        d.rounded_rectangle((bx0, y + off, bx0 + tw + 40, y + bh + off), 26, fill=(0, 92, 75) if tuyo else (40, 46, 52))
        for i, l in enumerate(lines): d.text((bx0 + 20, y + 20 + i * 52 + off), l, font=font(fs), fill=(240, 240, 240), anchor="lt")
        y += bh + 24
    return img

def celular(t, D, fi):
    """tú, a oscuras, iluminado por el celular: le escribes a tu tío y contesta desde su casa"""
    k = ease(seg(t, 0, D))
    tr1, tr2 = D * 0.3, D * 0.72
    F = Frame(gradient((24, 26, 44), (8, 8, 14)), dict(x=540, y=960, z=lerp(1.0, 1.05, k)))
    cara_vc(F, (540, 520), 210, t, "tu", ojos=1.0, miedo=lerp(0.3, 0.9, seg(t, tr1, tr2)), noche=0.4, mira=(0.0, 0.9))
    img = F.finish()
    img = _luz(img, 540, 900, 900, amb=0.25)
    img = _chat(img, t, 540, 1090, 760, 660, [(tr("¿Tío? ¿Estás en el patio?"), True, 1.0),
                                             (tr("Estoy en mi casa."), False, seg(t, tr1, tr1 + 0.3)),
                                             (tr("¿Con quién hablas?"), False, seg(t, tr2, tr2 + 0.3))])
    return img, dict(grain=8, tint=((255, 0, 30), 0.02 + 0.04 * seg(t, tr2, D)))

def vuelve(t, D, fi):
    """vuelves a mirar: las luces de afuera se apagaron; el tío sigue en la ventana, más cerca, con la sonrisa
    demasiado ancha y el paliacate estirado entre las manos"""
    k = ease(seg(t, 0, D))
    th = D * 0.35
    F = ventana_tio(t, dict(x=540, y=lerp(1060, 1110, k), z=lerp(1.12, 1.3, k)), modo="frio", ancha=lerp(0.4, 1.0, k),
                    habla=1.0 if t > th else 0.0, gris=0.45, ojos_vivos=False, mano="dos")
    img = F.finish()
    img = _luz(img, *(_scr(F, 540, 1100)), 820, amb=0.45, col=LUNA)
    return img, dict(grain=10, tint=((255, 0, 30), 0.04 + 0.04 * k), flash=((255, 255, 255), 0.2 * (1 - seg(t, 0, 0.25))))

def cortina(t, D, fi):
    """cierras la cortina sobre su sonrisa; el cuarto se queda en silencio"""
    k = ease(seg(t, 0, D))
    F = ventana_tio(t, dict(x=540, y=lerp(1080, 1060, k), z=lerp(0.9, 0.95, k)), modo="frio", ancha=1.0, gris=0.5,
                    ojos_vivos=False, mano="dos", cortina=seg(t, 0.1, D * 0.45))
    img = F.finish()
    img = _luz(img, 540, 1050, 900, amb=0.4, col=LUNA)
    return img, dict(grain=9, dark=0.1 * seg(t, D * 0.45, D), tint=((255, 0, 30), 0.03))

def _escena_venda(t, D, baja_t0, baja_t1, cy=980, r=300, atras_k=0.0):
    F = Frame(gradient((18, 18, 30), (4, 4, 8)), dict(x=540, y=960, z=1.0))
    if atras_k > 0:                                                                                   # detrás de ti, en lo oscuro
        cara_tio(F, (830, cy - r * 0.45), r * 0.85, t, ancha=1.0, gris=1.0, ojos_vivos=False, cuerpo=False)
    bj = seg(t, baja_t0, baja_t1)
    cara_vc(F, (540, cy), r, t, "tu", ojos=1.0, miedo=lerp(0.4, 1.0, bj), noche=0.35, mira=(0.0, -0.6))
    if bj > 0:
        y = venda_ojos(F, (540, cy), r, baja=bj)
        if bj >= 1:
            for lado in (-1, 1): dedos_grises(F, 540 + lado * r * 0.9, y, lado, r, k=1.0)
    img = F.finish()
    img = _luz(img, 600, cy + r * 0.6, r * 3.6, amb=0.24)
    if atras_k < 1:                                                                                   # lo de atrás casi no se ve
        a = np.asarray(img, np.float32); P = (830, cy - r * 0.45)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        m = np.clip(1 - np.hypot(xx - P[0], yy - P[1]) / (r * 1.1), 0, 1)[..., None] * (1 - atras_k) * (atras_k > 0)
        img = Image.fromarray(np.clip(a * (1 - m * 0.85), 0, 255).astype(np.uint8))
    return img

def venda(t, D, fi):
    """tu cara en la oscuridad: un paliacate rojo te cae sobre los ojos desde atrás; dedos grises lo sujetan; detrás de ti
    se intuye una sonrisa demasiado ancha. '1…' '2…' en rojo"""
    tb = D * 0.12
    img = _escena_venda(t, D, tb, tb + 0.5, atras_k=0.55 * seg(t, D * 0.4, D))
    n1, n2 = ease_back(seg(t, D * 0.63, D * 0.7)), ease_back(seg(t, D * 0.82, D * 0.89))
    hit = max(0, 1 - abs(t - (tb + 0.5)) / 0.15)
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (200, 420), "1…", n1, col=ROJO, fs=150); _pop(d, (880, 420), "2…", n2, col=ROJO, fs=150)
        return im
    return img, dict(grain=10, overlay=ov, flash=((255, 255, 255), 0.35 * hit), tint=((255, 0, 30), 0.04 + 0.06 * seg(t, tb, D)),
                     glitch=0.25 if abs(t - (tb + 0.5)) < 0.08 else 0.0)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TE INVITAN"), 200, 64, (255, 255, 255)), (tr("A ROMPER LA PIÑATA…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE VENDES"), 420, 110, (255, 40, 50)), (tr("LOS OJOS"), 545, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TE LA HABRÍAS PUESTO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def final(t, D, fi):
    """tú con los ojos vendados y lo que sonríe detrás. La regla"""
    img = _escena_venda(t, D, -1, -0.5, cy=1260, r=270, atras_k=1.0)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), dark=0.2, glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(ventana=ventana, posada=posada, canto=canto, celular=celular, vuelve=vuelve, cortina=cortina, venda=venda, final=final)
PAUSA = dict(ventana=0.25, posada=0.25, canto=0.3, celular=0.3, vuelve=0.3, cortina=0.35, venda=0.35, final=1.2)
