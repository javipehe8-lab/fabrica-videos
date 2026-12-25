"""Si oyes esto a las 3AM — 63: "La ronda de Año Nuevo". A medianoche los primos juegan a la ronda en el patio: son cinco
y en el muro hay seis sombras; la sexta, altísima, le da la mano a la tuya (pista). A las tres tu prima canta sola en el
patio, con una sombra enorme detrás, pero tu prima duerme a tu lado. La de afuera te mira: "Ven… nos falta tu mano".
Giro: en la pared de tu cuarto, junto a tu sombra, otra sombra altísima ya te da la mano.
Piezas nuevas reutilizables: sombra_alta (sombra plana de algo altísimo, con brazos hasta las rodillas y dedos largos,
coletas opcionales, ojos blancos y brazo que se estira hacia un punto), sombra_fig (la sombra de un Fig proyectada en una
pared, agrandada desde un foco), cuarto_ventana (tu cuarto con la cama a la izquierda y una ventana grande al patio: muro,
luna, luces de Año Nuevo y alguien afuera con su sombra en el muro), patio_ronda (patio de fiesta con fuegos artificiales y
el muro detrás), pared_luna (pared del cuarto con el recuadro de luz de luna de la ventana)."""
import math
from PIL import ImageDraw
from motor import *
from escenas3am1 import TU
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi
from escenas3am62 import cara_nina, torso_nina, nina_cama, _osc, _scr, CALIDO, LUNA, PARED

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
SOMB = (14, 12, 24)
MURO = (150, 126, 132)
FUEGOS = [(255, 90, 90), (255, 214, 80), (120, 220, 255), (190, 120, 255), (120, 255, 160)]

# ---------- sombras ----------
def sombra_alta(F, x, top, h, t, col=SOMB, coletas=False, ojos=0.0, gira=0.0, brazo=None, alza=0.0, sway=1.0, ancho=1.0):
    """algo altísimo hecho de sombra: cabeza pequeña, cuerpo largo y brazos que le llegan a las rodillas, con dedos largos.
    brazo=(x, y): su mano derecha (la de la izquierda de la pantalla) va hasta ese punto. alza 0-1: el otro brazo se
    levanta hacia delante (hacia ti). ojos: dos puntos blancos que se abren; gira: la cara se vuelve hacia la derecha"""
    sw = math.sin(t * 0.9) * h * 0.012 * sway
    r = h * 0.075
    hc = (x + sw * 2, top + r)
    nk = (x + sw, top + r * 2.3)
    shw = h * 0.085 * ancho
    sh_l, sh_r = (nk[0] - shw, nk[1] + h * 0.03), (nk[0] + shw, nk[1] + h * 0.03)
    hip = (x, top + h * 0.56)
    F.poly([sh_l, sh_r, (hip[0] + h * 0.06, hip[1]), (hip[0] - h * 0.06, hip[1])], fill=col)
    F.line([hc, nk], col, h * 0.035)
    F.ellipse(hc, r * 0.92, r * 1.08, fill=col)
    if coletas:
        for s_ in (-1, 1): F.ellipse((hc[0] + s_ * r * 1.1, hc[1] + r * 0.35), r * 0.36, r * 0.75, fill=col)
    for s_ in (-1, 1):                                                                        # piernas largas
        F.line([(hip[0] + s_ * h * 0.03, hip[1]), (hip[0] + s_ * h * 0.05, top + h)], col, h * 0.032)
    def mano(e, hnd, ang):
        F.line([e, hnd], col, h * 0.02)
        for k in range(-2, 2):                                                                # dedos largos
            a = ang + k * 0.22
            F.line([hnd, (hnd[0] + math.sin(a) * h * 0.06, hnd[1] + math.cos(a) * h * 0.06)], col, h * 0.009)
    # brazo izquierdo de la pantalla
    if brazo is not None:
        bx, by = brazo
        e = (lerp(sh_l[0], bx, 0.5) - h * 0.04, lerp(sh_l[1], by, 0.5) + h * 0.02)
        F.line([sh_l, e], col, h * 0.026)
        F.line([e, (bx, by)], col, h * 0.02)
        F.circle((bx, by), h * 0.022, fill=col)
    else:
        e = (sh_l[0] - h * 0.05 * ancho - sw, sh_l[1] + h * 0.3)
        F.line([sh_l, e], col, h * 0.026); mano(e, (e[0] - h * 0.02 - sw, top + h * 0.8), 0.1)
    # brazo derecho de la pantalla: cuelga o se alza hacia ti
    a = ease(alza)
    e = (lerp(sh_r[0] + h * 0.05 * ancho + sw, sh_r[0] + h * 0.2, a), lerp(sh_r[1] + h * 0.3, sh_r[1] + h * 0.02, a))
    hnd = (lerp(e[0] + h * 0.02 + sw, e[0] + h * 0.12, a), lerp(top + h * 0.8, sh_r[1] - h * 0.18, a))
    F.line([sh_r, e], col, h * 0.026); mano(e, hnd, lerp(-0.1, math.pi * 0.85, a))
    if ojos > 0:
        g = int(255 * clamp(ojos))
        for dx in (-0.36, 0.36):
            F.ellipse((hc[0] + (dx + 0.25 * gira) * r, hc[1] - r * 0.1), r * 0.17, r * 0.17 * clamp(ojos) + 0.5, fill=(g, g, g))
    return hc

def sombra_fig(F, J, k, foco, col=SOMB, w=13, sc=1.0, coletas=False):
    """la sombra de un Fig (sus articulaciones J) proyectada en una pared, agrandada k veces desde el foco (x, y).
    Devuelve las articulaciones proyectadas"""
    fx, fy = foco
    P = {n: (fx + (q[0] - fx) * k, fy + (q[1] - fy) * k) for n, q in J.items()}
    ww = w * sc * k
    for s_ in (["sh", "a2e", "a2h"], ["hip", "l2k", "l2f"], ["hip", "neck"], ["hip", "l1k", "l1f"], ["sh", "a1e", "a1h"]):
        F.line([P[n] for n in s_], col, ww)
    r = L["head"] * sc * k
    F.circle(P["head"], r, fill=col)
    if coletas:
        for s_ in (-1, 1): F.ellipse((P["head"][0] + s_ * r * 1.05, P["head"][1] + r * 0.2), r * 0.32, r * 0.55, fill=col)
    return P

# ---------- tu cuarto, con la ventana al patio ----------
O = (470, 330, 1070, 1230)          # hueco de la ventana; la repisa está en y = 1230
NC, NR = (285, 1150), 200           # tu prima, dormida en tu cama
AP, AR = (800, 975), 170            # la de afuera
SX, ST, SH = 790, 590, 900          # su sombra en el muro: centro x, coronilla y, altura

def patio_noche(F, t, x0, x1, y0, y1, luces_k=1.0):
    """lo que se ve por la ventana: cielo, luna, el muro del patio y el piso"""
    F.rect(x0, y0, x1, y1, fill=(22, 26, 58))
    for i in range(14):
        sx = x0 + (i * 137) % (x1 - x0); sy = y0 + 20 + (i * 71) % 180
        F.circle((sx, sy), 3, fill=(200, 210, 255))
    F.circle((x0 + 90, y0 + 85), 40, fill=(244, 246, 255)); F.circle((x0 + 106, y0 + 76), 34, fill=(22, 26, 58))   # luna
    F.rect(x0, y0 + 230, x1, y1, fill=MURO)                                                   # muro, iluminado por tu ventana
    for k in range(1, 7): F.line([(x0, y0 + 230 + k * 110), (x1, y0 + 230 + k * 110)], _osc(MURO, 0.9), 4)
    F.rect(x0, y0 + 216, x1, y0 + 242, fill=_osc(MURO, 1.15))
    luces(F, [(x0 - 40, y0 + 230), (x0 + 200, y0 + 300), (x0 + 400, y0 + 236), (x1 + 40, y0 + 300)], t, r=10, k=luces_k)

def cuarto_ventana(t, cam, afuera=None, sombra=1.0, ojos=0.0, gira=0.0, alza=0.0, cama=True, tiembla=0.0):
    """afuera: kwargs de cara_nina para la que está en el patio (None = nadie); sombra 0-1: su sombra altísima en el muro"""
    F = Frame(gradient((40, 36, 62), (16, 14, 26)), cam)
    x0, y0, x1, y1 = O
    patio_noche(F, t, x0, x1, y0, y1)
    if sombra > 0:
        c = _mix(MURO, SOMB, sombra)
        sombra_alta(F, SX + noise(t * 20, 4) * 4 * tiembla, ST, SH, t, col=c, coletas=True, ojos=ojos, gira=gira, alza=alza, ancho=2.3)
    if afuera is not None:
        kw = dict(afuera); g = kw.get("gris", 0.0)
        torso_nina(F, AP, AR, g); cara_nina(F, AP, AR, t, **kw)
        if alza > 0:                                                                          # su mano, pegada al vidrio
            a = ease(alza); hx, hy = AP[0] - 170, lerp(1300, 1010, a)
            p = _mix((246, 214, 190), GRISP, g)
            F.line([(AP[0] - 120, AP[1] + 300), (hx, hy)], _mix((236, 176, 74), (110, 100, 84), g), 70)
            F.ellipse((hx, hy), 52, 60, fill=p, outline=_osc(p, 0.7), w=4)
            for j in range(4): F.line([(hx - 36 + j * 24, hy - 30), (hx - 40 + j * 27, hy - 100)], p, 20)
    P = PARED
    F.rect(-2000, -2000, 3000, y0, fill=P); F.rect(-2000, y0, x0, 1900, fill=P); F.rect(x1, y0, 3000, 1900, fill=P)
    F.rect(x0, y1, x1, 1900, fill=P)
    for i in range(-10, 20):                                                                  # papel tapiz de estrellitas
        for j in range(-5, 13):
            x, y = i * 150 + (j % 2) * 75, j * 150
            if x0 - 40 < x < x1 + 40 and y0 - 40 < y < y1 + 40: continue
            F.circle((x, y), 7, fill=_osc(P, 1.35))
    mc = (150, 108, 76)
    F.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], mc, 30, round_=False)          # marco y cruz
    F.line([(x0, y0 + 150), (x1, y0 + 150)], mc, 14)
    F.rect(x0 - 50, y1, x1 + 50, y1 + 40, fill=_osc(mc, 1.15))                                 # repisa
    F.rect(-2000, 1560, 3000, 4000, fill=(70, 50, 48))
    luces(F, [(-600, 250), (-60, 285), (540, 262), (1140, 285), (1700, 250)], t, r=12)
    if cama: nina_cama(F, NC, NR, t, ojos=0.0)
    return F

def luz(img, F, amb=0.5, cama=1.0, fuera=1.0, extra=()):
    L_ = [(*_scr(F, NC[0], NC[1]), 640 * F.z, cama, CALIDO), (*_scr(F, AP[0], AP[1]), 520 * F.z, fuera, LUNA),
          (*_scr(F, SX, ST + 250), 620 * F.z, 0.5 * fuera, (170, 160, 190)), (*_scr(F, 540, 270), 800 * F.z, 0.35, (255, 150, 170))]
    return _luces_multi(img, L_ + list(extra), amb=amb)

AFUERA = dict(gris=0.6, vivos=False, ancha=0.6, sonrisa=0.0, mira=(0.0, 0.1), hueco=False)
def canto_(t):
    """canta con una sonrisa demasiado ancha que se abre y se cierra al ritmo de la canción"""
    return dict(AFUERA, sonrisa=0.55 + 0.45 * abs(math.sin(t * 6.5)), ancha=0.85)

# ---------- el patio a medianoche ----------
# FOCO: la luz del porche, detrás de la cámara: las sombras crecen en el muro
FOCO = (900, 1750)
PISO_R = 1200
KIDS = [(95, (230, 160, 60), False), (315, (220, 80, 110), True), (535, (90, 130, 230), False), (755, (240, 140, 40), True), (975, TU.shirt, False)]

def fuegos(F, t, k=1.0):
    for i, (fx, fy, t0) in enumerate(((240, 330, 0.0), (820, 260, 0.7), (560, 420, 1.4), (960, 470, 2.1), (120, 520, 2.8))):
        q = ((t - t0) % 2.8) / 1.3
        if q > 1: continue
        col = FUEGOS[i % 5]; rr = 150 * ease_out(q); a = 1 - q
        c = _mix((30, 20, 50), col, a * k)
        for j in range(14):
            an = j * 2 * math.pi / 14
            F.circle((fx + math.cos(an) * rr, fy + math.sin(an) * rr + 30 * q * q), 9 * (1 - q * 0.5), fill=c)

def patio_ronda(t, cam, seis=1.0, contar=None):
    """el patio a medianoche: fuegos artificiales, luces, el muro detrás. Cuatro primos y tú, de la mano; en el muro, sus
    sombras grandes… y una sexta, altísima, que le da la mano a la tuya. Tu mano derecha, en cambio, no agarra nada"""
    F = Frame(gradient((40, 24, 70), (90, 50, 60)), cam)
    fuegos(F, t)
    F.rect(-900, 560, 2200, PISO_R, fill=(196, 150, 120))                                      # muro, iluminado por el porche
    for k in range(1, 7): F.line([(-900, 560 + k * 120), (2000, 560 + k * 120)], (180, 136, 108), 4)
    F.rect(-900, 540, 2000, 572, fill=(214, 170, 136))
    F.rect(-900, PISO_R, 2200, 3000, fill=(120, 84, 70))
    luces(F, [(-100, 480), (180, 560), (540, 470), (900, 560), (1180, 480)], t, r=13)
    sc = 1.0; ph = t * 3.2
    Js = []
    for i, (x, col, coletas) in enumerate(KIDS):
        bob = abs(math.sin(ph + i)) * 10
        p = pose(a1u=-92, a1l=0, a2u=92, a2l=0, l1u=8 + 6 * math.sin(ph + i), l2u=-8 - 6 * math.sin(ph + i))
        if i == len(KIDS) - 1: p = pose(a1u=-92, a1l=0, a2u=80, a2l=-14, l1u=8, l2u=-8)      # tú: la mano derecha, al aire
        Js.append((Fig(shirt=col, scale=sc).joints(p, x, PISO_R + 90 - bob, 1), coletas, col, p, bob))
    sombras = []
    for J, coletas, col, p, bob in Js: sombras.append(sombra_fig(F, J, 1.22, FOCO, col=(70, 44, 48), sc=sc, coletas=coletas))
    tu_s = sombras[-1]
    if seis > 0:                                                                               # la sexta sombra
        c = _mix((196, 150, 120), (52, 30, 36), seis)
        sombra_alta(F, 1200, 330, 1100, t, col=c, brazo=tu_s["a2h"], sway=0.5)
    for J, coletas, col, p, bob in Js:
        f = Fig(shirt=col, scale=sc)
        J2 = f.draw(F, p, J["hip"][0], PISO_R + 90 - bob, f=1, face="happy", t=t)
        if coletas:
            hc = J2["head"]; r = L["head"] * sc
            for s_ in (-1, 1): F.ellipse((hc[0] + s_ * r * 1.05, hc[1] + r * 0.2), r * 0.32, r * 0.55, fill=(74, 44, 30))
    return F, sombras

# ---------- la pared de tu cuarto, con la luz de la luna ----------
def pared_luna(t, cam, otra=1.0, ojos=0.0, gira=0.0, tiembla=0.0):
    """la pared frente a la ventana: el recuadro de luna con la cruz del marco, tu sombra (pequeña) y, junto a ella, otra
    altísima que le da la mano"""
    F = Frame(gradient((34, 32, 56), (14, 12, 24)), cam)
    F.rect(-2000, -2000, 3000, 1640, fill=(52, 50, 80))
    for i in range(-10, 20):
        for j in range(-5, 12): F.circle((i * 150 + (j % 2) * 75, j * 150), 7, fill=(70, 68, 104))
    F.rect(-2000, 1640, 3000, 4000, fill=(58, 42, 42)); F.line([(-2000, 1640), (3000, 1640)], (96, 74, 70), 10)
    q = [(150, 260), (1010, 300), (1050, 1640), (90, 1640)]                                    # luz de luna
    F.poly(q, fill=(118, 128, 176))
    for i in range(-10, 20):
        for j in range(-5, 12):
            x, y = i * 150 + (j % 2) * 75, j * 150
            if 150 < x < 1000 and 300 < y < 1620: F.circle((x, y), 7, fill=(140, 150, 196))
    F.line([(580, 280), (575, 1640)], (52, 50, 80), 34); F.line([(120, 880), (1030, 900)], (52, 50, 80), 34)
    TUJ = Fig(shirt=TU.shirt, scale=0.85).joints(pose(a1u=-10, a2u=40, a2l=-10), 410, 1260, 1)
    P = sombra_fig(F, TUJ, 2.1, (410, 1700), col=SOMB, sc=0.85)
    if otra > 0:
        c = _mix((118, 128, 176), SOMB, otra)
        dx = noise(t * 22, 5) * 6 * tiembla
        sombra_alta(F, 790 + dx, 140, 1500, t, col=c, brazo=P["a2h"], ojos=ojos, gira=gira, sway=0.6)
    return F, P

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TE INVITAN"), 200, 64, (255, 255, 255)), (tr("A LA RONDA…"), 280, 64, (255, 255, 255)),
                             (tr("NO DES"), 420, 120, (255, 40, 50)), (tr("LA MANO"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ HABRÍAS SALIDO?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: tu prima dormida en tu cama y, por la ventana, la misma prima cantando en el patio, gris, con la
    sonrisa demasiado ancha y una sombra altísima detrás, con los brazos hasta las rodillas"""
    k = ease(seg(t, 0, D))
    F = cuarto_ventana(t, dict(x=lerp(540, 560, k), y=lerp(900, 915, k), z=lerp(1.0, 1.07, k)), afuera=canto_(t))
    img = luz(F.finish(), F, amb=0.6)
    return img, dict(grain=5, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def ronda(t, D, fi):
    """el recuerdo: medianoche, fuegos artificiales, los primos de la mano dando vueltas, cálido"""
    k = ease(seg(t, 0, D))
    F, _ = patio_ronda(t, dict(x=540, y=lerp(900, 960, k), z=lerp(1.0, 1.06, k)), seis=0.0)
    img = _luces_multi(F.finish(), [(540, 1500, 1300, 1.0, CALIDO)], amb=0.7)
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), tr("AÑO NUEVO"), ease_back(seg(t, 0.05, 0.3)), col=(255, 255, 255), fs=96)
        _pop(d, (540, 420), "12:00", ease_back(seg(t, 0.25, 0.5)), col=AMAR, fs=90)
        return im
    return img, dict(grain=5, tint=((255, 180, 90), 0.06), overlay=ov)

def sombras(t, D, fi):
    """las sombras en el muro: se cuentan una a una… y aparece la sexta, altísima, dándole la mano a la tuya"""
    k = ease(seg(t, 0, D)); s6 = ease(seg(t, D * 0.38, D * 0.55))
    F, P = patio_ronda(t, dict(x=lerp(560, 900, ease(seg(t, D * 0.45, D * 0.8))), y=lerp(900, 820, k), z=lerp(1.0, 1.25, ease(seg(t, D * 0.45, D * 0.8)))), seis=s6)
    img = _luces_multi(F.finish(), [(540, 1500, 1300, 1.0, CALIDO)], amb=0.66)
    pts = [_scr(F, s["head"][0], s["head"][1] - 90) for s in P]
    pops = [ease_back(seg(t, D * (0.03 + 0.065 * i), D * (0.09 + 0.065 * i))) for i in range(5)]
    p6 = ease_back(seg(t, D * 0.45, D * 0.55))
    six = _scr(F, 1200, 300)
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, (xy, p) in enumerate(zip(pts, pops)): _pop(d, xy, str(i + 1), p, col=(255, 255, 255), fs=90)
        _pop(d, (min(1010, six[0]), max(250, six[1])), "6", p6, col=ROJO, fs=130)
        return im
    return img, dict(grain=6, tint=((255, 120, 60), 0.05 * (1 - s6)), overlay=ov,
                     flash=((255, 255, 255), 0.15 * max(0.0, 1 - abs(t - D * 0.45) / 0.1)))

def canta(t, D, fi):
    """3:00: la ventana de cerca; tu prima canta en el patio, gris, y detrás su sombra se mece a destiempo"""
    k = ease(seg(t, 0, D))
    F = cuarto_ventana(t, dict(x=lerp(790, 800, k), y=lerp(820, 790, k), z=lerp(1.4, 1.65, k)), afuera=canto_(t))
    img = luz(F.finish(), F, amb=0.4, cama=0.0)
    p = ease_back(seg(t, 0.1, 0.4))
    las = [ease_back(seg(t, D * (0.35 + 0.15 * i), D * (0.45 + 0.15 * i))) for i in range(3)]
    def ov(im):
        d = ImageDraw.Draw(im)
        if p > 0:
            d.rounded_rectangle((540 - 150 * p, 250, 540 + 150 * p, 350), 26, fill=(0, 0, 0))
            if p > 0.6: d.text((540, 300), "3:00", font=font(76), fill=ROJO, anchor="mm")
        for i, q in enumerate(las): _pop(d, (200 + i * 70, 560 + i * 90), "la…", q, col=(180, 205, 255), fs=72)
        return im
    return img, dict(grain=7, overlay=ov)

def duerme(t, D, fi):
    """de la ventana a tu cama: tu prima duerme a tu lado, agarrada a tu brazo"""
    k = ease(seg(t, 0, D * 0.6))
    F = cuarto_ventana(t, dict(x=lerp(700, 300, k), y=lerp(900, 1200, k), z=lerp(1.2, 1.6, k)), afuera=canto_(t))
    img = luz(F.finish(), F, amb=0.42)
    return img, dict(grain=6)

def llama(t, D, fi):
    """la de afuera deja de cantar, te mira, sonríe de más y pone la mano en el vidrio; su sombra alza el brazo hacia ti"""
    k = ease(seg(t, 0, D)); g = ease(seg(t, D * 0.05, D * 0.35)); al = ease(seg(t, D * 0.4, D * 0.8))
    F = cuarto_ventana(t, dict(x=lerp(790, 795, k), y=lerp(880, 900, k), z=lerp(1.55, 1.95, k)),
                       afuera=dict(AFUERA, sonrisa=g, ancha=0.6 + 0.4 * g, habla=1.0 if t > D * 0.45 else 0.0, mira=(0.0, 0.0)),
                       alza=al, ojos=ease(seg(t, D * 0.2, D * 0.4)))
    img = luz(F.finish(), F, amb=0.36, cama=0.0)
    return img, dict(grain=7, tint=((255, 0, 30), 0.05 * al))

def mano(t, D, fi):
    """giro: la pared de tu cuarto con la luz de la luna. Tu sombra… y otra, altísima, que ya le da la mano; al final le
    salen dos ojos blancos y se vuelve hacia ti"""
    k = ease(seg(t, 0, D))
    o = ease(seg(t, D * 0.62, D * 0.7))
    F, P = pared_luna(t, dict(x=lerp(480, 560, k), y=lerp(1100, 860, k), z=lerp(1.25, 1.02, k)), otra=1.0,
                      ojos=o, gira=ease(seg(t, D * 0.75, D * 0.9)), tiembla=o)
    img = _luces_multi(F.finish(), [(*_scr(F, 560, 950), 1000, 1.0, LUNA)], amb=0.5)
    fl = 0.25 * max(0.0, 1 - abs(t - D * 0.62) / 0.12)
    return img, dict(grain=8, tint=((255, 0, 30), 0.08 * o), flash=((255, 255, 255), fl))

def final(t, D, fi):
    """penumbra roja: las dos sombras de la mano en tu pared; la regla en grande"""
    F, P = pared_luna(t, dict(x=540, y=860, z=1.0), otra=1.0, ojos=1.0, gira=1.0, tiembla=0.4)
    img = _luces_multi(F.finish(), [(*_scr(F, 560, 950), 1000, 1.0, LUNA)], amb=0.45)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.1, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, ronda=ronda, sombras=sombras, canta=canta, duerme=duerme, llama=llama, mano=mano, final=final)
PAUSA = dict(dos=0.2, ronda=0.15, sombras=0.25, canta=0.15, duerme=0.15, llama=0.3, mano=0.8, final=1.1)
