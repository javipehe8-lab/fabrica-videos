"""Si oyes esto a las 3AM — 47: "Los cuatro Reyes". Noche de Reyes: dejas tus zapatos junto al árbol con tu carta dentro.
A las tres oyes pasos y te asomas por la escalera: tres Reyes Magos dejan regalos… y detrás viene un cuarto. Melchor se
gira hacia él: "Tú no vienes con nosotros." El cuarto no trae regalo y no parpadea. Saca la carta de tu zapato, la lee… y
levanta la vista hacia la escalera.
Piezas nuevas reutilizables: cara_rey (cara de Rey Mago de frente: 'melchor', 'gaspar', 'baltasar' o 'cuarto', el pálido de
corona negra y ojos sin brillo), rey (Rey Mago de cuerpo entero con túnica, capa y regalo), zapatos (par de tenis con la
carta dentro), sala_reyes (sala de lado con el árbol y los zapatos), mano_gris (mano larga de dedos finos)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am, escalera_casa
from escenas3am5 import _osc
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am43 import arbol, FLOOR

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
LUNA = (170, 190, 255)
CALIDO = (255, 200, 140)
FRIO = (200, 220, 255)
YO = Fig(shirt=TU.shirt, scale=1.3)
ORO = (232, 188, 64)
ORO_O = (150, 110, 30)
ORO_N = (84, 74, 50)                     # la corona del cuarto: oro ennegrecido
GRIS = (186, 194, 208)                   # su piel
GRISM = (170, 172, 180)                  # su mano
REYES = {   # piel, barba, túnica, capa
    "melchor":  ((236, 200, 176), (240, 240, 244), (176, 36, 48), ORO),
    "gaspar":   ((232, 196, 170), (120, 74, 40), (52, 84, 176), (240, 236, 226)),
    "baltasar": ((150, 100, 72), (26, 22, 22), (40, 124, 84), (232, 140, 40)),
    "cuarto":   (GRIS, None, (62, 40, 78), (30, 22, 40)),
}
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient((24, 22, 36), (10, 9, 16)), "m": gradient((12, 12, 16), (4, 4, 6)),
                  "c": gradient((70, 46, 40), (34, 22, 20))}[k]
    return _BG[k]

def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- piezas ----------
def corona(F, hx, hy, r, negra=False):
    col, ol = (ORO_N, (36, 30, 20)) if negra else (ORO, ORO_O)
    n, alto = (7, 1.95) if negra else (5, 1.45)
    y0, y1 = hy - r * 0.68, hy - r * 0.98
    pts = [(hx - r * 0.86, y0)]
    for i in range(n + 1):
        x = lerp(hx - r * 0.86, hx + r * 0.86, i / n)
        pts.append((x, hy - r * alto if i % 1 == 0 else y1))
        if i < n: pts.append((lerp(hx - r * 0.86, hx + r * 0.86, (i + 0.5) / n), y1))
    pts.append((hx + r * 0.86, y0))
    F.poly(pts, fill=col, outline=ol, w=max(2, r * 0.03))
    F.rect(hx - r * 0.88, y1 + r * 0.02, hx + r * 0.88, y0 + r * 0.04, fill=_osc(col, 0.85), outline=ol, w=max(2, r * 0.03))
    if negra:
        F.circle((hx, (y0 + y1) / 2 + r * 0.02), r * 0.09, fill=(10, 8, 10))
    else:
        for j, c in enumerate(((210, 30, 50), (40, 90, 220), (30, 170, 90))):
            F.circle((hx + (j - 1) * r * 0.5, (y0 + y1) / 2 + r * 0.02), r * 0.08, fill=c)

def cara_rey(F, c, r, quien="melchor", mira=(0.0, 0.0), sonrisa=0.0, abre=1.0, ceno=0.0):
    """cara de Rey Mago de frente. 'cuarto': piel gris, corona negra alta, sin barba, ojos sin brillo con pupila diminuta;
    sonrisa 0-1 abre una sonrisa demasiado ancha. mira: hacia dónde miran las pupilas (-1..1). ceno: cejas de enfado/miedo"""
    hx, hy = c
    piel, barba, _, _ = REYES[quien]
    cuarto = quien == "cuarto"
    if quien == "melchor":                                                                         # melena blanca detrás
        F.ellipse((hx, hy + r * 0.3), r * 0.98, r * 1.05, fill=barba)
    F.ellipse((hx, hy), r * (0.76 if cuarto else 0.8), r * (1.08 if cuarto else 0.92), fill=piel)    # cara
    if cuarto:                                                                                     # mejillas hundidas
        for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.42, hy + r * 0.36), r * 0.16, r * 0.3, fill=_mix(piel, (60, 56, 80), 0.35))
    if quien == "baltasar":                                                                        # turbante con joya y pluma
        F.ellipse((hx, hy - r * 0.72), r * 0.98, r * 0.5, fill=(236, 230, 214), outline=(170, 160, 140), w=r * 0.03)
        for k in (-0.5, 0.0, 0.5): F.arc((hx, hy - r * 0.55 + k * r * 0.4), r * 0.9, 200, 340, (200, 192, 172), r * 0.03)
        F.circle((hx, hy - r * 0.86), r * 0.13, fill=(210, 30, 50), outline=ORO, w=r * 0.04)
        F.poly([(hx - r * 0.05, hy - r * 0.95), (hx + r * 0.18, hy - r * 1.6), (hx + r * 0.12, hy - r * 0.95)], fill=(240, 240, 244))
    else:
        corona(F, hx, hy - (r * 0.08 if cuarto else 0), r, negra=cuarto)
    # ojos y cejas
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.3, hy - r * 0.08
        bcol = (40, 32, 30) if not cuarto else _mix(piel, (40, 40, 48), 0.6)
        if quien == "melchor": bcol = (236, 236, 240)
        F.line([(ex - r * 0.17, ey - r * 0.2 - s_ * r * 0.06 * ceno), (ex + r * 0.17, ey - r * 0.22 + s_ * r * 0.06 * ceno)], bcol, r * 0.08)
        if cuarto:
            F.ellipse((ex, ey + r * 0.05), r * 0.24, r * 0.25, fill=_mix(piel, (30, 24, 40), 0.72))  # cuencas hundidas
            F.ellipse((ex, ey), r * 0.17, r * 0.17 * abre, fill=(230, 230, 222))
            F.circle((ex + mira[0] * r * 0.08, ey + mira[1] * r * 0.08), r * 0.045, fill=(4, 4, 6))
        else:
            F.ellipse((ex, ey), r * 0.14, r * 0.1, fill=(250, 250, 250))
            px_, py_ = ex + mira[0] * r * 0.06, ey + mira[1] * r * 0.04
            F.circle((px_, py_), r * 0.075, fill=(70, 44, 30)); F.circle((px_ - r * 0.025, py_ - r * 0.03), r * 0.028, fill=(255, 255, 255))
    F.circle((hx, hy + r * 0.14), r * 0.11, fill=_mix(piel, (0, 0, 0), 0.12))                      # nariz
    my = hy + r * 0.48
    if cuarto:
        if sonrisa > 0.02:
            w_ = r * lerp(0.22, 0.66, sonrisa)
            F.poly([(hx - w_, my - r * 0.08 * sonrisa), (hx, my + r * 0.12 + r * 0.22 * sonrisa), (hx + w_, my - r * 0.08 * sonrisa),
                    (hx, my + r * 0.04)], fill=(24, 6, 10))
            for k in range(-4, 5):
                F.line([(hx + k * w_ / 5.5, my + r * 0.03), (hx + k * w_ / 5.5, my + r * 0.09 * sonrisa)], (226, 222, 206), r * 0.045)
        else:
            F.line([(hx - r * 0.2, my), (hx + r * 0.2, my)], (70, 60, 70), r * 0.035)
        return
    # barbas (melchor larga y blanca, gaspar castaña, baltasar negra y corta)
    if quien == "melchor":
        bl = [(0, 0.7, 0.62), (-0.45, 0.55, 0.4), (0.45, 0.55, 0.4), (-0.3, 1.1, 0.45), (0.3, 1.1, 0.45), (0, 1.4, 0.42), (0, 1.75, 0.3)]
    else:
        bl = [(0, 0.72, 0.5), (-0.45, 0.5, 0.36), (0.45, 0.5, 0.36), (0, 1.0, 0.38)]
    for dx, dy, rr in bl: F.circle((hx + dx * r, hy + dy * r), rr * r, fill=barba)
    F.d.chord([*F.P(hx - r * 0.16, my - r * 0.12), *F.P(hx + r * 0.16, my + r * 0.1)], 0, 180, fill=(140, 50, 56))
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.18, hy + r * 0.32), r * 0.22, r * 0.09, fill=barba)  # bigote

def mano_gris(F, c, r=30, ang=90, n=4):
    """mano larga, gris, con dedos finos hacia ang (grados; 90 = hacia abajo)"""
    x, y = c
    F.ellipse((x, y), r * 0.7, r * 0.6, fill=GRISM)
    a0 = math.radians(ang)
    for j in range(n):
        a = a0 + (j - (n - 1) / 2) * 0.22
        L_ = r * (2.2 if j in (1, 2) else 1.8)
        F.line([(x, y), (x + math.cos(a) * L_, y + math.sin(a) * L_)], GRISM, r * 0.24)
    F.line([(x, y), (x + math.cos(a0 - 1.1) * r * 1.2, y + math.sin(a0 - 1.1) * r * 1.2)], GRISM, r * 0.26)

def regalo(F, c, s, col=(200, 40, 60), cinta=(250, 220, 90)):
    x, y = c
    F.rect(x - s, y - s * 0.9, x + s, y + s * 0.9, fill=col, outline=_osc(col, 0.6), w=max(2, s * 0.05))
    F.rect(x - s * 0.14, y - s * 0.9, x + s * 0.14, y + s * 0.9, fill=cinta)
    F.ellipse((x - s * 0.3, y - s * 1.0), s * 0.32, s * 0.18, fill=cinta); F.ellipse((x + s * 0.3, y - s * 1.0), s * 0.32, s * 0.18, fill=cinta)

def rey(F, t, x, piso, sc=1.0, quien="melchor", baja=0.0, mira=(0.0, 0.0), sonrisa=0.0, ceno=0.0, f=1, ap=1.0, oscuro=(10, 9, 16)):
    """Rey Mago de cuerpo entero, de frente. baja 0-1: deja el regalo en el suelo. El 'cuarto' no lleva regalo: brazos
    colgando, manos grises. ap 0-1: sale de la oscuridad (se mezcla con 'oscuro'). Devuelve la cabeza y las manos"""
    piel, _, tun, capa = REYES[quien]
    m = lambda col: _mix(oscuro, col, ap)
    cuarto = quien == "cuarto"
    k = 1.12 if cuarto else 1.0                                                                    # el cuarto es más alto
    hy = piso - 560 * sc * k; r = 64 * sc
    sh = piso - 470 * sc * k
    F.poly([(x - 72 * sc, sh - 10 * sc), (x + 72 * sc, sh - 10 * sc), (x + 150 * sc, piso), (x - 150 * sc, piso)], fill=m(capa))
    F.poly([(x - 56 * sc, sh), (x + 56 * sc, sh), (x + 112 * sc, piso), (x - 112 * sc, piso)], fill=m(tun))
    F.line([(x, sh + 20 * sc), (x, piso)], m(ORO_N if cuarto else ORO), 10 * sc)
    F.ellipse((x, sh + 4 * sc), 62 * sc, 20 * sc, fill=m(_osc(capa, 0.8)))
    if cuarto:
        hands = [(x - 82 * sc, piso - 190 * sc * k), (x + 82 * sc, piso - 190 * sc * k)]
        for s_, hnd in zip((-1, 1), hands):
            F.line([(x + s_ * 52 * sc, sh + 14 * sc), (x + s_ * 76 * sc, sh + 150 * sc), (hnd[0], hnd[1] - 30 * sc)], m(tun), 28 * sc)
            if ap > 0.3: mano_gris(F, hnd, 22 * sc, 90)
    else:
        gx, gy = lerp(x, x + f * 96 * sc, baja), lerp(piso - 300 * sc, piso - 44 * sc, baja)
        hands = [(gx - 42 * sc, gy), (gx + 42 * sc, gy)]
        for s_, hnd in zip((-1, 1), hands):
            F.line([(x + s_ * 52 * sc, sh + 14 * sc), (x + s_ * 70 * sc, sh + 120 * sc), hnd], m(tun), 26 * sc)
        regalo(F, (gx, gy), 46 * sc, col=m(_osc(capa, 0.9) if quien != "melchor" else (60, 110, 200)))
        for hnd in hands: F.circle(hnd, 13 * sc, fill=m(piel))
    if ap > 0.05:
        cara_rey(F, (x, hy), r, quien, mira=mira, sonrisa=sonrisa, ceno=ceno)
        if ap < 1:                                                                                 # velo de oscuridad sobre la cara
            pass
    return dict(head=(x, hy), r=r, hands=hands)

def zapatos(F, x, y, sc=1.0, carta=1.0, col=(214, 50, 56)):
    """par de tenis rojos de suela blanca; carta: el papel doblado que asoma de uno (1 = dentro, 0 = sacada)"""
    for dx in (-62 * sc, 62 * sc):
        cx = x + dx
        F.rect(cx - 52 * sc, y - 14 * sc, cx + 52 * sc, y + 4 * sc, fill=(240, 240, 236), outline=(150, 150, 150), w=2 * sc)
        F.poly([(cx - 52 * sc, y - 12 * sc), (cx - 44 * sc, y - 62 * sc), (cx - 4 * sc, y - 70 * sc), (cx + 16 * sc, y - 46 * sc),
                (cx + 52 * sc, y - 34 * sc), (cx + 52 * sc, y - 12 * sc)], fill=col, outline=_osc(col, 0.6), w=2 * sc)
        for j in range(3): F.line([(cx - 20 * sc + j * 10 * sc, y - 60 * sc + j * 6 * sc), (cx - 4 * sc + j * 10 * sc, y - 50 * sc + j * 6 * sc)], (250, 250, 250), 3 * sc)
    if carta > 0:
        cx, cy = x - 62 * sc - 24 * sc, y - 70 * sc - 40 * sc * carta
        F.poly([(cx - 30 * sc, cy + 40 * sc), (cx - 22 * sc, cy - 46 * sc), (cx + 36 * sc, cy - 40 * sc), (cx + 30 * sc, cy + 44 * sc)],
               fill=(246, 242, 228), outline=(170, 160, 140), w=2 * sc)
        F.text((cx + 6 * sc, cy - 22 * sc), tr("REYES"), 13 * sc, (200, 30, 40))
        for j in range(3): F.line([(cx - 18 * sc, cy - 4 * sc + j * 12 * sc), (cx + 24 * sc, cy - 2 * sc + j * 12 * sc)], (90, 110, 170), 2 * sc)

def carta_grande(F, c, s=1.0, ang=0.0):
    """tu carta abierta, grande (en la mano del cuarto): QUERIDOS REYES: … y tu firma"""
    x, y = c
    F.poly([(x - 150 * s, y - 190 * s), (x + 150 * s, y - 196 * s), (x + 160 * s, y + 190 * s), (x - 144 * s, y + 196 * s)],
           fill=(246, 242, 228), outline=(170, 160, 140), w=3 * s)
    F.text((x, y - 140 * s), tr("QUERIDOS REYES:"), 30 * s, (200, 30, 40))
    for j in range(5): F.line([(x - 110 * s, y - 80 * s + j * 40 * s), (x + 110 * s, y - 78 * s + j * 40 * s)], (90, 110, 170), 4 * s)
    F.circle((x + 80 * s, y + 150 * s), 22 * s, outline=(200, 30, 40), w=4 * s)                    # tu dibujito: una cara
    F.line([(x - 110 * s, y + 150 * s), (x + 30 * s, y + 140 * s)], (60, 60, 80), 5 * s)          # tu firma

ZX, ZY = 640, FLOOR + 40                  # los zapatos, junto al árbol
TREE = 900
def sala_reyes(F, t, zap=1.0, carta=1.0, regalos=0.0, ventana=True):
    """la sala de lado: pared, ventana nevada, el árbol a la derecha, tus zapatos (y regalos) junto a él"""
    F.rect(-1400, -600, 2600, FLOOR, fill=(42, 34, 52))
    F.rect(-1400, FLOOR, 2600, 3400, fill=(36, 26, 26)); F.line([(-1400, FLOOR), (2600, FLOOR)], (64, 48, 44), 6)
    F.rect(-400, FLOOR + 14, 1300, FLOOR + 90, fill=(80, 36, 40))                                  # alfombra
    if ventana:
        F.rect(60, 520, 380, 1000, fill=(12, 18, 40))
        rnd = np.random.default_rng(5)
        for _ in range(18):
            x = rnd.uniform(70, 370); y0 = rnd.uniform(0, 1)
            F.circle((x, 520 + ((y0 * 480 + t * 50) % 480)), 4, fill=(200, 210, 236))
        F.rect(40, 500, 400, 520, fill=(210, 210, 216)); F.rect(40, 1000, 400, 1024, fill=(210, 210, 216))
        F.rect(212, 520, 228, 1000, fill=(210, 210, 216)); F.rect(60, 752, 380, 768, fill=(210, 210, 216))
    out = arbol(F, t, x=TREE)
    if regalos > 0:
        for (gx, gy, s, col) in ((ZX + 150, ZY - 30, 46, (60, 110, 200)), (ZX - 170, ZY - 26, 40, (232, 140, 40)), (ZX + 20, ZY - 120, 34, (40, 124, 84))):
            if regalos > 0.2: regalo(F, (gx, gy), s * min(1, regalos), col=col)
    if zap > 0: zapatos(F, ZX, ZY, 1.0, carta=carta)
    return out

def _gl(out, it=0.45, r=80):
    return [(p_, r, it) for p_, c_ in out[::2]]

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 LLEGAN"), 200, 64, (255, 255, 255)), (tr("CUATRO REYES…"), 280, 64, (255, 255, 255)),
                             (tr("NO DEJES"), 420, 120, (255, 40, 50)), (tr("TUS ZAPATOS"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ TE HABRÍAS ASOMADO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _anillo(d, c, r, p, col=AMAR):
    if p <= 0: return
    d.ellipse((c[0] - r * p, c[1] - r * p, c[0] + r * p, c[1] + r * p), outline=col, width=max(1, int(10 * p)))

# ---------- escenas ----------
def reyes(t, D, fi):
    """primer fotograma: la cara del cuarto Rey, enorme y pálida bajo una corona negra, mirándote; detrás, en la luz
    cálida del árbol, los tres Reyes de verdad con sus regalos"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=540, y=960, z=1.0))
    F.rect(-200, -200, 1300, 1300, fill=(52, 40, 58)); F.rect(-200, 1300, 1300, 2200, fill=(40, 28, 28))
    out = arbol(F, t, x=960)
    for x_, q in ((120, "baltasar"), (290, "gaspar"), (800, "melchor")):
        rey(F, t, x_, 1330, sc=0.78, quien=q, mira=(0.0, 0.3))
    sc = lerp(4.2, 4.4, k)
    J = rey(F, t, 540, 1160 + 560 * sc * 1.12, sc=sc, quien="cuarto", sonrisa=0.22)
    img = iluminar(F.finish(), F, [], glows=[((960, 900), 420, 0.85), ((200, 960), 300, 0.6), ((800, 960), 220, 0.6),
                                             ((540, 1150), 380, 0.75)] + _gl(out, 0.4), amb=0.3, warm=CALIDO)
    return img, dict(grain=7, tint=((255, 0, 30), 0.03))

def zapatos_esc(t, D, fi):
    """antes, por la noche: tus tenis junto al árbol iluminado, con la carta asomando; un anillo la marca"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("c"), dict(x=lerp(700, 640, k), y=lerp(1180, 1240, k), z=lerp(2.1, 2.6, k)))
    out = sala_reyes(F, t, ventana=False)
    img = iluminar(F.finish(), F, [], glows=[((TREE, FLOOR - 400), 520, 0.95), ((ZX, ZY - 60), 220, 0.8)] + _gl(out, 0.5, 60), amb=0.45, warm=CALIDO)
    c = _scr(F, ZX - 80, ZY - 110)
    def ov(im):
        _anillo(ImageDraw.Draw(im), c, 140, ease_back(seg(t, D * 0.55, D * 0.75)))
        return im
    return img, dict(grain=6, overlay=ov)

def pasos(t, D, fi):
    """arriba de la escalera, a oscuras (3:00): te asomas entre los barrotes; abajo, por la puerta de la sala, cuatro
    sombras con corona se mueven en la luz cálida"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(560, 500, k), y=lerp(1000, 960, k), z=lerp(0.95, 1.1, k)))
    escalera_casa(F, piso_alto=760, piso_bajo=1360, x0=160, x1=700, n=12)
    reloj_3am(F, 330, 430, 0.36)
    F.rect(740, 700, 1060, 1360, fill=(120, 84, 56))                                              # la puerta de la sala, con luz
    for i in range(4):                                                                             # cuatro sombras con corona
        sx = 800 + i * 64 + 20 * math.sin(t * 1.3 + i * 1.7); sy = 900 + (30 if i == 3 else 0)
        col = (40, 26, 22) if i < 3 else (14, 8, 8)
        hgt = 1.0 if i < 3 else 1.2
        F.ellipse((sx, sy + 60 * hgt), 34, 46, fill=col)
        F.rect(sx - 46, sy + 100 * hgt, sx + 46, 1360, fill=col)
        F.poly([(sx - 30, sy + 26), (sx - 30, sy - 30 * hgt), (sx - 15, sy), (sx, sy - 40 * hgt), (sx + 15, sy), (sx + 30, sy - 30 * hgt), (sx + 30, sy + 26)], fill=col)
    J = YO.draw(F, add(pose(body=20, head=12, a1u=70, a1l=40, a2u=40, a2l=60, l1u=80, l1l=-110, l2u=60, l2l=-100), jitter(t, 0.3, 4)),
                120, 760, f=1, face="scared", t=t)
    img = iluminar(F.finish(), F, [], glows=[((930, 1030), 380, 0.9), ((330, 430), 110, 0.5), (J["head"], 90, 0.25)], amb=0.18, warm=CALIDO)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03))

def _tres(F, t, baja, ap4, mira4=(0.0, 0.0), x4=10, ceno=0.0, mira3=(0.0, 0.3)):
    out = sala_reyes(F, t, regalos=baja)
    rey(F, t, x4, FLOOR + 60, sc=1.05, quien="cuarto", ap=ap4, mira=mira4, oscuro=(30, 24, 38))
    J3 = []
    for x_, q, f_ in ((190, "baltasar", 1), (350, "gaspar", 1), (510, "melchor", 1)):
        J3.append(rey(F, t, x_, FLOOR + 60, sc=1.0, quien=q, baja=baja, f=f_, mira=mira3, ceno=ceno))
    return out, J3

def tres(t, D, fi):
    """la sala desde arriba de la escalera: los tres Reyes dejan los regalos junto a tus zapatos… y, detrás de ellos, a la
    izquierda, otro sale de la oscuridad"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(560, 420, k), y=lerp(1000, 980, k), z=lerp(0.85, 0.95, k)))
    baja = ease(seg(t, 0.2, D * 0.45))
    ap4 = ease(seg(t, D * 0.55, D * 0.95))
    out, J3 = _tres(F, t, baja, ap4)
    img = iluminar(F.finish(), F, [], glows=[((TREE, FLOOR - 400), 560, 0.9), ((350, FLOOR - 300), 420, 0.6)] + _gl(out, 0.45),
                   amb=0.22, warm=CALIDO)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.05 * ap4))

def cuenta(t, D, fi):
    """los cuatro en fila: 1, 2, 3… 4 (en rojo) sobre las cabezas; Melchor se gira hacia el cuarto, con miedo"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(330, 300, k), y=lerp(780, 760, k), z=lerp(1.25, 1.35, k)))
    gira = ease(seg(t, D * 0.4, D * 0.6))
    out, J3 = _tres(F, t, 1.0, 1.0, mira4=(0.0, 0.0), ceno=gira, mira3=(lerp(0, -1, gira), lerp(0.3, 0, gira)))
    img = iluminar(F.finish(), F, [], glows=[((TREE, FLOOR - 400), 560, 0.8), ((350, FLOOR - 400), 420, 0.55), ((10, FLOOR - 560), 160, 0.35)]
                   + _gl(out, 0.4), amb=0.22, warm=CALIDO)
    heads = [J3[2]["head"], J3[1]["head"], J3[0]["head"], (10, FLOOR + 60 - 560 * 1.05 * 1.12)]
    pts = [_scr(F, hx, hy - 160) for hx, hy in heads]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, (p_, txt) in enumerate(zip(pts, ("1", "2", "3", "4"))):
            p = ease_back(seg(t, 0.1 + i * D * 0.09, 0.3 + i * D * 0.09))
            _pop(d, (p_[0], p_[1] - (30 if i == 3 else 0)), txt, p, col=ROJO if i == 3 else (255, 255, 255), fs=150 if i == 3 else 110)
        return im
    hit = max(0, 1 - abs(t - (0.2 + 3 * D * 0.09)) / 0.15)
    return img, dict(grain=8, overlay=ov, flash=(ROJO, 0.25 * hit), tint=((255, 0, 30), 0.05 + 0.05 * gira))

def cuarto(t, D, fi):
    """de cerca: el cuarto Rey, pálido, corona negra, ojos sin brillo fijos en ti; las manos grises vacías. SIN REGALO"""
    k = ease(seg(t, 0, D))
    sc = lerp(3.2, 3.6, k)
    F = Frame(fondo("m"), dict(x=540, y=960, z=1.0, sx=noise(t * 3) * 3))
    F.rect(-200, -200, 1300, 2200, fill=(26, 22, 34))
    luces(F, [(-40, 520), (300, 470), (700, 500), (1120, 450)], t, r=12)
    J = rey(F, t, 540, 1020 + 560 * sc * 1.12, sc=sc, quien="cuarto")
    img = iluminar(F.finish(), F, [], glows=[((540, 980), 330, 0.7), ((540, 500), 400, 0.3)], amb=0.25, warm=FRIO)
    p = ease_back(seg(t, D * 0.3, D * 0.45))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 330), tr("SIN REGALO"), p, col=ROJO, fs=110)
        return im
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.06))

def carta(t, D, fi):
    """una mano gris baja hasta tus zapatos y saca la carta… corte: su cara enorme mira hacia arriba, a la escalera (a ti),
    con tu carta en la mano, y la sonrisa se le abre"""
    tc = D * 0.6
    if t < tc:
        k = ease(seg(t, 0, tc))
        F = Frame(fondo("a"), dict(x=640, y=1220, z=2.3))
        out = sala_reyes(F, t, carta=1.0 - ease(seg(t, tc * 0.55, tc * 0.9)), regalos=1.0, ventana=False)
        hy = lerp(820, ZY - 150, ease(seg(t, 0, tc * 0.55))) - 60 * ease(seg(t, tc * 0.55, tc * 0.9))
        hx = ZX - 86
        F.line([(hx + 30, 700), (hx + 10, hy - 30)], REYES["cuarto"][2], 34)
        mano_gris(F, (hx, hy), 26, 90)
        img = iluminar(F.finish(), F, [], glows=[((TREE, FLOOR - 400), 420, 0.6), ((ZX, ZY - 80), 200, 0.55)] + _gl(out, 0.4, 50), amb=0.25, warm=FRIO)
        return img, dict(grain=9, tint=((255, 0, 30), 0.05))
    k = ease_out(seg(t, tc, tc + 0.5))
    F = Frame(fondo("m"), dict(x=540, y=960, z=1.0, sx=noise(t * 40) * 10 * (1 - seg(t, tc, tc + 0.6))))
    F.rect(-200, -200, 1300, 2200, fill=(30, 24, 36))
    luces(F, [(-40, 1700), (400, 1760), (800, 1720), (1120, 1780)], t, r=12)
    sc = lerp(3.4, 3.9, k)
    hx, hy = 460, lerp(1150, 1050, k)
    J = rey(F, t, hx, hy + 560 * sc * 1.12, sc=sc, quien="cuarto", sonrisa=ease(seg(t, tc + 0.4, D - 0.2)), mira=(0.0, -0.6))
    mano_gris(F, (880, 1330), 46, -90)
    carta_grande(F, (880, 1120), 0.75)
    img = iluminar(F.finish(), F, [], glows=[((hx, hy), 420, 0.8), ((880, 1120), 200, 0.5)], amb=0.25, warm=FRIO)
    hit = max(0, 1 - (t - tc) / 0.25)
    return img, dict(grain=10, flash=(ROJO, 0.5 * hit), tint=((255, 0, 30), 0.1), glitch=0.3 if t - tc < 0.3 and fi % 2 == 0 else 0.0)

def final(t, D, fi):
    """la sala a oscuras: los regalos junto al árbol… y donde estaban tus zapatos, nada. La regla"""
    k = ease(seg(t, D * 0.2, D * 0.45))
    F = Frame(fondo("a"), dict(x=660, y=1120, z=1.7))
    out = sala_reyes(F, t, zap=0.0, regalos=1.0, ventana=False)
    img = iluminar(F.finish(), F, [], glows=[((TREE, FLOOR - 400), 520, 0.7), ((ZX, ZY - 40), 200, 0.5)] + _gl(out, 0.4, 60), amb=0.22, warm=CALIDO)
    a = np.asarray(img, np.float32) * lerp(1.0, 0.75, k)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    c = _scr(F, ZX, ZY - 30)
    pp = ease_back(seg(t, D * 0.36, D * 0.46)) * (1 + 0.03 * math.sin(t * 25))
    def ov(im):
        _anillo(ImageDraw.Draw(im), c, 170, ease_back(seg(t, 0.2, 0.6)))
        return regla_card(im, pp)
    return img, dict(grain=9, tint=((255, 0, 30), 0.15 * pp if pp > 0 else 0.05), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=ov)

ESCENA_FN = dict(reyes=reyes, zapatos=zapatos_esc, pasos=pasos, tres=tres, cuenta=cuenta, cuarto=cuarto, carta=carta, final=final)
PAUSA = dict(reyes=0.25, zapatos=0.25, pasos=0.25, tres=0.3, cuenta=0.3, cuarto=0.3, carta=0.35, final=1.2)
