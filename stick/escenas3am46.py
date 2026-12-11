"""Si oyes esto a las 3AM — 46: "La foto con Santa". La foto del centro comercial (tú con cinco años en las rodillas de
Papá Noel, su guante blanco en tu hombro) lleva años en el refri. A las tres bajas por agua con tu pijama de estrellas: la
foto ha cambiado, ahora es tu sala y llevas el pijama de esta noche. El sofá de la sala está vacío… pero hundido. Algo frío
te toca el hombro: el guante blanco. "Sonríe." Flash.
Piezas nuevas reutilizables: foto_img (foto con Papá Noel en tres versiones: 'mall' luminosa del centro comercial, 'sala'
con flash en tu sala a oscuras, 'cocina' con él detrás de ti), tarjeta (la foto con su marco blanco y pie de foto),
refri (puerta del refri con imanes y dibujos), en_refri (la tarjeta pegada al refri con zoom a un punto), pijama
(pijama azul de estrellas sobre una figura), cocina_refri (cocina a oscuras con el refri abierto y la foto en el congelador),
guante (guante blanco con dedos)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am
from escenas3am3 import paredes, PISO
from escenas3am5 import _osc
from escenas3am40 import _pop, _mix
from escenas3am41 import cara_santa, luces, SROJO, BLANCO
from escenas3am43 import salon_navidad, FLOOR, SOFA0, SOFA1

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
LUNA = (170, 190, 255)
FRIO = (200, 230, 255)
PIJ = (52, 62, 120)
ESTR = (255, 214, 60)
NINO = Fig(shirt=(60, 160, 130), scale=1.9)          # tú con cinco años (sudadera verde)
TUP = Fig(shirt=PIJ, scale=2.15)                       # tú ahora, en pijama (en la foto)
TUPJ = Fig(shirt=PIJ, scale=1.0)                       # tú ahora, en pijama (en escena)
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient((24, 26, 40), (10, 11, 18)), "m": gradient((12, 12, 16), (4, 4, 6)),
                  "r": gradient((214, 218, 224), (176, 182, 190)), "c": gradient((252, 238, 216), (238, 206, 184))}[k]
    return _BG[k]

# ---------- piezas ----------
def estrella(F, c, r, col=ESTR):
    x, y = c
    F.poly([(x + r * (1 if i % 2 == 0 else 0.45) * math.sin(i * math.pi / 5), y - r * (1 if i % 2 == 0 else 0.45) * math.cos(i * math.pi / 5))
            for i in range(10)], fill=col)

def pijama(F, J, sc, seed=1):
    """pijama azul de estrellas encima de una figura: camisa, mangas y pantalón (las manos y la cabeza quedan fuera)"""
    sx, sy = J["sh"]; hx, hy = J["hip"]
    F.poly([(sx - 26 * sc, sy - 4 * sc), (sx + 26 * sc, sy - 4 * sc), (hx + 32 * sc, hy + 12 * sc), (hx - 32 * sc, hy + 12 * sc)], fill=PIJ)
    for a in ("a1", "a2"):
        e, h = J[a + "e"], J[a + "h"]
        F.line([J["sh"], e, (lerp(e[0], h[0], 0.7), lerp(e[1], h[1], 0.7))], PIJ, 20 * sc)
    for l in ("l1", "l2"):
        k_, f_ = J[l + "k"], J[l + "f"]
        F.line([J["hip"], k_, (lerp(k_[0], f_[0], 0.85), lerp(k_[1], f_[1], 0.85))], PIJ, 22 * sc)
    rnd = np.random.default_rng(seed)
    for _ in range(7):                                                                         # estrellas en la camisa
        q, u = rnd.uniform(0.1, 0.95), rnd.uniform(-0.8, 0.8)
        x = lerp(sx, hx, q) + u * lerp(22, 28, q) * sc; y = lerp(sy, hy, q)
        estrella(F, (x, y), 7 * sc)
    for l in ("l1", "l2"):
        for q in (0.35, 0.75):
            estrella(F, (lerp(J["hip"][0], J[l + "k"][0], q), lerp(J["hip"][1], J[l + "k"][1], q)), 6 * sc)

def guante(F, c, r=34, ang=0.0, col=BLANCO):
    """guante blanco con cuatro dedos que se curvan hacia abajo (sobre un hombro)"""
    x, y = c
    F.ellipse((x, y), r * 1.15, r * 0.85, fill=col, outline=(150, 150, 160), w=3)
    for j in range(4):
        fx = x + (j - 1.2) * r * 0.48 + r * 0.3
        F.line([(fx, y + r * 0.2), (fx + r * 0.12, y + r * 0.95)], col, r * 0.42)
        F.circle((fx + r * 0.12, y + r * 0.95), r * 0.21, fill=col)
    F.line([(x - r * 1.0, y + r * 0.1), (x - r * 0.4, y + r * 0.85)], col, r * 0.4)              # pulgar
    F.ellipse((x - r * 1.25, y - r * 0.15), r * 0.55, r * 0.75, fill=(232, 232, 236))              # puño de piel

def _flash_gain(img, cx=540, cy=900, k=1.0):
    """luz dura de flash: centro quemado, esquinas negras"""
    a = np.asarray(img, np.float32)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    d = np.sqrt(((xx - cx) / a.shape[1]) ** 2 + ((yy - cy) / a.shape[0]) ** 2)
    g = np.clip(1.5 - 1.9 * d, 0.25, 1.5)[..., None]
    a = a * lerp(1.0, 1.0, 0) * (1 + (g - 1) * k) + 18 * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

FX0, FY0, FW, FH = 90, 560, 900, 1000          # recorte del mundo que es la foto
_FOTO = {}
def foto_img(modo):
    """la foto (900x1000). 'mall': centro comercial luminoso, tú con 5 años en sus rodillas, ojos con brillo.
    'sala': tu sala a oscuras con flash, tú ahora y en pijama, ojos sin brillo y sonrisa ancha.
    'cocina': tu cocina con flash, tú de pie y él detrás, con el guante en tu hombro"""
    if modo in _FOTO: return _FOTO[modo]
    F = Frame(fondo("c") if modo == "mall" else fondo("a"), dict(x=540, y=960, z=1.0))
    hx, hy, r = 470, 1000, 235
    if modo == "mall":
        rnd = np.random.default_rng(4)
        for _ in range(40):                                                                    # luces desenfocadas
            c = [(255, 160, 160), (255, 220, 150), (170, 220, 255), (190, 240, 190)][rnd.integers(4)]
            F.circle((rnd.uniform(60, 1020), rnd.uniform(540, 1100)), rnd.uniform(14, 40), fill=_mix(c, (250, 236, 214), 0.45))
        for i, (w_, y0, y1) in enumerate(((210, 1250, 950), (170, 1050, 760), (120, 850, 600))):   # árbol enorme
            F.poly([(150 - w_, y0), (150 + w_, y0), (150, y1)], fill=(52, 130, 80))
        luces(F, [(20, 1150), (260, 1000), (60, 900), (220, 760)], 0.2, r=12)
        for gx, gc in ((880, (200, 50, 60)), (960, (60, 110, 200)), (920, (230, 190, 60))):        # regalos
            F.rect(gx - 60, 1440, gx + 60, 1560, fill=gc); F.rect(gx - 10, 1440, gx + 10, 1560, fill=(250, 240, 220))
        F.ellipse((hx, 1080), 400, 520, fill=(150, 22, 34), outline=(220, 180, 70), w=18)          # el trono
    elif modo == "sala":
        F.rect(-100, 400, 1200, 1400, fill=(42, 40, 62)); F.rect(-100, 1400, 1200, 1700, fill=(40, 30, 30))
        F.rect(760, 620, 980, 900, fill=(12, 18, 40), outline=(200, 200, 210), w=12)                 # ventana nevada
        _nieve(F, 760, 620, 980, 900)
        luces(F, [(740, 600), (870, 570), (1000, 600)], 0.4, r=10)
        F.rect(60, 1120, 900, 1330, fill=(84, 72, 110), outline=(30, 26, 40), w=5)                   # tu sofá (el mismo)
        F.rect(20, 1280, 940, 1460, fill=(96, 84, 124), outline=(30, 26, 40), w=5)
        F.ellipse((180, 1250), 70, 38, fill=(220, 214, 200))
    else:
        F.rect(-100, 400, 1200, 1700, fill=(30, 34, 46))
        F.rect(700, 560, 1010, 1600, fill=(190, 196, 202), outline=(110, 114, 120), w=6)              # el refri detrás
        F.line([(700, 860), (1010, 860)], (110, 114, 120), 6)
        F.rect(860, 640, 960, 760, fill=(238, 234, 226)); F.rect(870, 650, 950, 730, fill=(60, 52, 70))   # la foto, en el refri
        reloj_3am(F, 250, 620, 0.5)
    if modo == "cocina":
        F.ellipse((hx - 40, 1560), 360, 300, fill=SROJO)                                           # él, detrás de ti
        cara_santa(F, (hx - 40, 930), r, sonrisa=0.85, gris=0.3)
        J = TUP.draw(F, pose(a1u=12, a1l=8, a2u=-10, a2l=8), 740, 1490, f=-1, face="scared", snap=False)
        pijama(F, J, TUP.scale)
        F.line([(hx + 160, 1420), (J["sh"][0] + 10, J["sh"][1] + 10)], SROJO, 56)
        guante(F, (J["sh"][0] + 14, J["sh"][1] - 6), 40)
    else:
        F.ellipse((hx, 1560), 380, 330, fill=SROJO)                                                # el traje
        F.line([(380, 1430), (850, 1420)], _osc(SROJO, 0.85), 90)                                  # su rodilla (te sienta)
        F.line([(hx - 20, 1300), (hx + 20, 1640)], BLANCO, 22)
        F.rect(hx - 360, 1470, hx + 360, 1500, fill=(18, 16, 16))
        mall = modo == "mall"
        cara_santa(F, (hx, hy), r, brillo=mall, sonrisa=0.0 if mall else 0.55, gris=0.0 if mall else 0.22)
        fig = NINO if mall else TUP
        kx = 770 if mall else 790
        J = fig.draw(F, pose(body=-4, head=-6 if mall else 6, a1u=30, a1l=30, a2u=-20, a2l=40, l1u=90, l1l=-80, l2u=84, l2l=-84),
                     kx, 1395, f=1, face="happy" if mall else "scared", snap=False)
        if not mall: pijama(F, J, fig.scale)
        F.line([(600, 1320), (J["sh"][0] - 6, J["sh"][1] + 12)], SROJO, 50)                        # su brazo, tras tu espalda
        guante(F, (J["sh"][0] + 10, J["sh"][1] - 8), 38)
    img = F.finish().crop((FX0, FY0, FX0 + FW, FY0 + FH))
    if modo == "mall":
        a = np.asarray(img, np.float32) * np.array([1.05, 1.0, 0.9]) + 8                          # foto vieja y cálida
        g = a.mean(-1, keepdims=True); a = g + (a - g) * 0.85
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    else:
        img = _flash_gain(img, 450, 520, 1.0)
        a = np.asarray(img, np.float32) * np.array([0.98, 1.0, 1.06])
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    _FOTO[modo] = img
    return img

def _nieve(F, x0, y0, x1, y1, n=16, t=0.0):
    rnd = np.random.default_rng(7)
    for _ in range(n):
        x = rnd.uniform(x0 + 8, x1 - 8); y = rnd.uniform(0, 1); v = rnd.uniform(30, 60)
        F.circle((x, y0 + ((y * (y1 - y0) + t * v) % (y1 - y0))), 4, fill=(210, 220, 240))

CW, CH = 960, 1150                              # la tarjeta (marco blanco + pie)
_TJ = {}
def tarjeta(modo):
    if modo not in _TJ:
        card = Image.new("RGB", (CW, CH), (240, 236, 228))
        card.paste(foto_img(modo), (30, 30))
        d = ImageDraw.Draw(card)
        txt, col = {"mall": (tr("NAVIDAD · 5 AÑOS"), (70, 60, 60)), "sala": (tr("HOY · 3:00"), (210, 20, 30)),
                    "cocina": (tr("HOY · 3:01"), (210, 20, 30))}[modo]
        d.text((CW / 2, 1090), txt, font=font(64), fill=col, anchor="mm")
        _TJ[modo] = card
    return _TJ[modo]

_RF = {}
def refri():
    """la puerta del refri de cerca: blanca, con imanes y un dibujo infantil"""
    if "r" not in _RF:
        F = Frame(fondo("r"), dict(x=540, y=960, z=1.0))
        F.rect(-20, -20, 40, 1940, fill=(150, 156, 164))                                         # junta
        for (x, y, c) in ((140, 300, (230, 60, 60)), (930, 260, (60, 140, 230)), (980, 1750, (250, 200, 50)), (120, 1780, (90, 190, 110))):
            F.circle((x, y), 34, fill=c)
        F.rect(700, 1640, 1000, 1900, fill=(250, 250, 246))                                       # un dibujo
        F.line([(740, 1820), (800, 1700), (860, 1820)], (60, 120, 220), 8); F.circle((930, 1690), 30, fill=(250, 200, 40))
        _RF["r"] = F.finish()
    return _RF["r"]

def en_refri(modo, s=1.0, foco=(480, 520), base=None, ang=0.0, ox0=60, oy0=530, glitch_a=None):
    """la tarjeta pegada al refri. s: zoom; foco: punto de la tarjeta que se queda quieto en pantalla"""
    img = (base or refri()).copy()
    card = tarjeta(modo) if glitch_a is None else glitch_a
    ox = ox0 + foco[0] - foco[0] * s; oy = oy0 + foco[1] - foco[1] * s
    x0, y0 = max(0, -ox / s), max(0, -oy / s)
    x1, y1 = min(CW, (1080 - ox) / s), min(CH, (1920 - oy) / s)
    if x1 > x0 and y1 > y0:
        sub = card.crop((int(x0), int(y0), int(math.ceil(x1)), int(math.ceil(y1))))
        w, h = int(round((sub.width) * s)), int(round(sub.height * s))
        sub = sub.resize((max(1, w), max(1, h)), Image.BILINEAR)
        px, py = int(ox + int(x0) * s), int(oy + int(y0) * s)
        if px > 4 and py > 4:                                                                    # sombra
            ImageDraw.Draw(img).rectangle((px + 12, py + 16, px + 12 + sub.width, py + 16 + sub.height), fill=(110, 112, 118))
        img.paste(sub, (px, py))
        if s < 1.6:                                                                              # imán rojo arriba
            d = ImageDraw.Draw(img)
            mx, my = ox + CW / 2 * s, oy + 8 * s
            d.ellipse((mx - 40 * s, my - 40 * s, mx + 40 * s, my + 40 * s), fill=(200, 30, 40), outline=(120, 10, 20), width=max(1, int(4 * s)))
    return img

def _card_pt(wx, wy):
    """punto del mundo de la foto → punto de la tarjeta"""
    return (wx - FX0 + 30, wy - FY0 + 30)

def cocina_refri(F, t, abierto=1.0):
    """cocina a oscuras de lado: refri de dos puertas; el de abajo abierto (luz fría); la foto en el congelador"""
    paredes(F, col=(30, 32, 46))
    F.rect(-900, PISO - 380, 520, PISO - 360, fill=(54, 50, 46)); F.rect(-900, PISO - 360, 520, PISO, fill=(40, 36, 34))
    for x in range(-900, 520, 260): F.line([(x, PISO - 360), (x, PISO)], (26, 24, 22), 4)
    reloj_3am(F, 150, 560, 0.4)
    F.rect(560, PISO - 820, 860, PISO, fill=(196, 200, 206), outline=(110, 114, 120), w=6)
    F.line([(560, PISO - 560), (860, PISO - 560)], (110, 114, 120), 6)
    F.rect(650, PISO - 760, 770, PISO - 620, fill=(238, 234, 226))                                 # la foto (pequeña)
    F.rect(658, PISO - 752, 762, PISO - 640, fill=(200, 120, 110)); F.circle((690, PISO - 715), 18, fill=(240, 220, 210))
    F.circle((710, PISO - 762), 12, fill=(200, 30, 40))
    if abierto > 0:
        F.rect(574, PISO - 546, 846, PISO - 14, fill=_mix((40, 44, 50), (226, 240, 255), abierto))
        for yy in (PISO - 400, PISO - 260, PISO - 130): F.line([(574, yy), (846, yy)], (150, 170, 190), 6)
        F.rect(600, PISO - 390, 660, PISO - 262, fill=(140, 190, 230))                             # la jarra de agua
        F.poly([(860, PISO - 560), (1010, PISO - 600), (1010, PISO + 30), (860, PISO)], fill=(180, 184, 190), outline=(110, 114, 120), w=5)
    return (710, PISO - 280)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 CAMBIA"), 200, 64, (255, 255, 255)), (tr("TU FOTO CON PAPÁ NOEL…"), 280, 64, (255, 255, 255)),
                             (tr("NO MIRES DÓNDE"), 420, 110, (255, 40, 50)), (tr("LA TOMARON"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ HABRÍAS SONREÍDO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

CARA = _card_pt(470, 1000)
GUANTE = _card_pt(790, 1210)
NINO_P = _card_pt(800, 1250)

def _anillo(d, c, r, p, col=AMAR):
    if p <= 0: return
    d.ellipse((c[0] - r * p, c[1] - r * p, c[0] + r * p, c[1] + r * p), outline=col, width=max(1, int(10 * p)))

def _scr(s, foco, pt, ox0=60, oy0=530):
    ox = ox0 + foco[0] - foco[0] * s; oy = oy0 + foco[1] - foco[1] * s
    return (ox + pt[0] * s, oy + pt[1] * s)

# ---------- escenas ----------
def foto(t, D, fi):
    """primer fotograma: la foto del centro comercial en el refri, a toda pantalla: la cara de Papá Noel enorme y
    luminosa, tú con cinco años en sus rodillas"""
    s = lerp(1.0, 1.07, ease(seg(t, 0, D)))
    img = en_refri("mall", s, foco=CARA)
    return img, dict(grain=6, tint=((255, 0, 30), 0.02))

def guante_esc(t, D, fi):
    """zoom al guante blanco en tu hombro; un anillo amarillo lo marca"""
    s = lerp(1.07, 2.1, ease(seg(t, 0, D * 0.6)))
    foco = (lerp(CARA[0], GUANTE[0], ease(seg(t, 0, D * 0.6))), lerp(CARA[1], GUANTE[1], ease(seg(t, 0, D * 0.6))))
    img = en_refri("mall", s, foco=foco)
    c = _scr(s, foco, GUANTE)
    def ov(im):
        _anillo(ImageDraw.Draw(im), c, 150, ease_back(seg(t, D * 0.45, D * 0.65)))
        return im
    return img, dict(grain=7, overlay=ov, tint=((255, 0, 30), 0.03))

def agua(t, D, fi):
    """la cocina a oscuras, 3:00: tú en pijama de estrellas abres el refri; la luz fría sube hasta la foto"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(480, 560, k), y=lerp(960, 900, k), z=lerp(1.3, 1.5, k)))
    ab = ease(seg(t, 0.1, 0.8))
    c = cocina_refri(F, t, abierto=ab)
    J = TUPJ.draw(F, add(pose(head=-8, a1u=70, a1l=20, a2u=-10, a2l=10), jitter(t, 0.15, 2)), 440, PISO, f=1, face="neutral", t=t)
    pijama(F, J, TUPJ.scale)
    img = iluminar(F.finish(), F, [], glows=[(c, 420, 0.9 * ab), ((710, PISO - 690), 160, 0.5 * ab), ((150, 560), 90, 0.5), (J["head"], 120, 0.4 * ab)],
                   amb=0.22, warm=FRIO)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03))

def cambio(t, D, fi):
    """otra vez la foto, de cerca: parpadea entre el centro comercial y tu sala… y se queda en tu sala"""
    tc = D * 0.5
    s = lerp(1.15, 1.25, ease(seg(t, 0, D)))
    sala = t > tc or (t > tc - 0.5 and fi % 3 == 0)
    img = en_refri("sala" if sala else "mall", s, foco=CARA, base=refri())
    a = np.asarray(img, np.float32) * lerp(1.0, 0.55, seg(t, tc, tc + 0.3))                        # la cocina está a oscuras
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    hit = max(0, 1 - abs(t - tc) / 0.2)
    return img, dict(grain=9, flash=((255, 255, 255), 0.6 * hit), glitch=0.35 if abs(t - tc) < 0.5 and fi % 3 == 0 else 0.0,
                     tint=((255, 0, 30), 0.03 + 0.06 * seg(t, tc, D)))

def pijama_esc(t, D, fi):
    """zoom a ti en la foto nueva: el pijama de estrellas; el pie dice HOY · 3:00"""
    s = lerp(1.25, 2.0, ease(seg(t, 0, D * 0.55)))
    foco = (lerp(CARA[0], NINO_P[0], ease(seg(t, 0, D * 0.55))), lerp(CARA[1], NINO_P[1], ease(seg(t, 0, D * 0.55))))
    img = en_refri("sala", s, foco=foco)
    a = np.asarray(img, np.float32) * 0.6
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    p = ease_back(seg(t, D * 0.62, D * 0.8))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 330), tr("¡ES DE HOY!"), p, col=ROJO, fs=120)
        return im
    hit = max(0, 1 - abs(t - D * 0.65) / 0.15)
    return img, dict(grain=9, overlay=ov, flash=(ROJO, 0.3 * hit), tint=((255, 0, 30), 0.04 + 0.08 * seg(t, D * 0.6, D)))

def sala(t, D, fi):
    """te asomas a la sala desde la cocina: el sofá de la foto está vacío y hundido; la nieve en la ventana"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(620, 760, k), y=lerp(960, 1020, k), z=lerp(1.0, 1.3, k)))
    out = salon_navidad(F, t, lleno=False, abolla=1.0, reloj=False)
    J = TUPJ.draw(F, add(pose(head=4, a1u=30, a1l=60, a2u=-20, a2l=20), jitter(t, 0.4, 3)), 480, FLOOR, f=1, face="scared", t=t, )
    pijama(F, J, TUPJ.scale)
    gl = [(p_, 80, 0.3) for p_, c_ in out[::2]]
    img = iluminar(F.finish(), F, [], glows=[((240, 735), 300, 0.45), (((SOFA0 + SOFA1) / 2, FLOOR - 230), 300, 0.4), (J["head"], 110, 0.3)] + gl,
                   amb=0.2, warm=LUNA)
    p = ease_back(seg(t, D * 0.65, D * 0.82))
    sx, sy = F.P((SOFA0 + SOFA1) / 2, FLOOR - 226); sx /= S; sy /= S
    def ov(im):
        _anillo(ImageDraw.Draw(im), (sx, sy), 220 * F.z, p)
        return im
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.04 + 0.06 * seg(t, D * 0.6, D)))

def hombro(t, D, fi):
    """de espaldas, de cerca, frente al refri: un guante blanco se posa en tu hombro; detrás, la cara de Papá Noel sale
    de la oscuridad con la sonrisa ancha. 'Sonríe'… y FLASH"""
    tg, tf = D * 0.25, D * 0.92
    F = Frame(fondo("m"), dict(x=540, y=960, z=1.0, sx=noise(t * 40) * 8 * seg(t, tg, tg + 0.3)))
    F.rect(560, 300, 1000, 1900, fill=(60, 64, 70)); F.rect(620, 420, 780, 600, fill=(150, 146, 140))   # el refri y la foto, al fondo
    ap = ease(seg(t, tg + 0.3, tf - 0.2))
    if ap > 0:                                                                                     # él, detrás de ti
        F.ellipse((780, 1500), 420, 300, fill=_mix((6, 6, 8), SROJO, ap))
        cara_santa(F, (760, lerp(780, 720, ap)), 240, sonrisa=lerp(0.3, 1.0, ap), gris=0.35)
    F.ellipse((380, 1720), 380, 320, fill=PIJ)                                                    # tus hombros (pijama)
    for (x, y) in ((250, 1560), (420, 1650), (560, 1520), (330, 1800), (150, 1700)): estrella(F, (x, y), 22)
    F.circle((400, 1220), 198, fill=(8, 8, 12))                                                   # tu cabeza, de espaldas
    F.circle((400, 1220), 188, fill=(236, 236, 240))
    gp = ease_out(seg(t, tg, tg + 0.6))
    if gp > 0:                                                                                     # el guante
        gx, gy = lerp(1150, 610, gp), lerp(1250, 1440, gp)
        F.line([(1300, 1200), (gx + 40, gy - 10)], SROJO, 90)
        guante(F, (gx, gy), 70)
    img = iluminar(F.finish(), F, [], glows=[((700, 500), 300, 0.5), ((760, 760), 330, 0.4 * ap), ((610, 1440), 160, 0.5 * gp)], amb=0.22, warm=FRIO)
    fl = seg(t, tf, tf + 0.05) * (1 - seg(t, tf + 0.1, D))
    return img, dict(grain=10, flash=((255, 255, 255), min(1.0, 1.4 * fl)), tint=((255, 0, 30), 0.05 + 0.08 * ap),
                     glitch=0.25 if tf - 0.4 < t < tf and fi % 3 == 0 else 0.0)

def final(t, D, fi):
    """la foto nueva en el refri: tú en la cocina y él detrás, con el guante en tu hombro. HOY · 3:01. La regla"""
    k = ease(seg(t, D * 0.25, D * 0.45))
    s = lerp(1.0, 0.72, k)
    img = en_refri("cocina", s, foco=(CW / 2, 0), ox0=60, oy0=lerp(530, 1000, k))
    a = np.asarray(img, np.float32) * 0.7
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    pp = ease_back(seg(t, D * 0.36, D * 0.46)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=9, flash=((255, 255, 255), 0.7 * (1 - seg(t, 0, 0.35))), tint=((255, 0, 30), 0.15 * pp if pp > 0 else 0.05),
                     glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(foto=foto, guante=guante_esc, agua=agua, cambio=cambio, pijama=pijama_esc, sala=sala, hombro=hombro, final=final)
PAUSA = dict(foto=0.25, guante=0.25, agua=0.25, cambio=0.3, pijama=0.3, sala=0.3, hombro=0.35, final=1.2)
