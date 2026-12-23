"""Si oyes esto a las 3AM — 60: "Vino tu mamá por ti". Te quedas a dormir en casa de tu amigo; esa tarde mamá te dejó en
la puerta: "Paso mañana a las diez". A las tres la mamá de tu amigo te despierta: "Vino tu mamá. Te espera". Tu mamá está
en la puerta abierta, sonriendo… pero no entra. Te escribe mamá: "Duérmete, mi amor. Paso a las diez". Le dices a la
señora que no vas. Giro: la señora te aprieta la mano, con los ojos sin brillo: "Ella no puede entrar, mijo. Sal tú".
Piezas nuevas reutilizables: entrada_amigo (la entrada de una casa vista desde dentro, con la puerta de la calle abierta:
de día, soleada, o de noche, con nieve, luces de Navidad en las casas de enfrente y el foco del porche; alguien de pie
afuera, en el tapete, sin cruzar la raya), mama_cuerpo (cara_mama de la 52 con el abrigo largo, que saluda con la mano o
estira los brazos hacia la puerta), senora (señora de frente con bata verde y chongo con canas: cara_tia de la 59 sin el
delantal; sonríe, habla, ojos sin brillo, se pone gris, te toma de la mano o te la aprieta con dedos largos y grises),
tu_mano (tu mano en primer plano, desde abajo, con la manga del pijama), celular_mama (chat de Mamá con su mensaje)."""
import math
from PIL import ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi, _sombra
from escenas3am52 import cara_mama, CAMEL, PIELM
from escenas3am56 import cuarto_puerta, luz_cuarto
from escenas3am58 import cara_nino, PIJ
from escenas3am59 import cara_tia, PIEL_T

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
LUNA = (150, 170, 255)
PORCHE = (255, 224, 160)
PARED_E = (88, 70, 64)
MADERA = (104, 66, 42)
BATA = (52, 112, 104)
PIEL_TU = (240, 224, 206)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- mamá de cuerpo entero (saluda o estira los brazos) ----------
def mama_cuerpo(F, c, r, t, piso=1700, gris=0.0, saluda=0.0, alcanza=0.0, **kw):
    """cara_mama con el abrigo camel largo hasta el suelo. saluda 0-1: levanta la mano derecha y la mueve (te llama);
    alcanza 0-1: estira los dos brazos hacia delante, con las manos grises abiertas"""
    hx, hy = c
    ab = _mix(CAMEL, (70, 66, 64), gris * 0.5)
    sh = hy + r * 2.0
    p = _mix(PIELM, GRISP, gris)
    F.poly([(hx - r * 1.62, sh), (hx + r * 1.62, sh), (hx + r * 1.42, piso), (hx - r * 1.42, piso)], fill=_osc(ab, 0.9))
    F.line([(hx, sh + r * 0.4), (hx, piso - r * 0.1)], _osc(ab, 0.7), r * 0.04)
    for k in range(3): F.circle((hx + r * 0.12, sh + r * (0.7 + k * 0.6)), r * 0.06, fill=(90, 60, 40))  # botones
    for sd in (-1, 1):                                                                                  # zapatos
        F.ellipse((hx + sd * r * 0.55, piso - r * 0.05), r * 0.38, r * 0.13, fill=(40, 30, 28))
    for sd in (-1, 1):
        s0 = (hx + sd * r * 1.55, sh + r * 0.1)
        if alcanza > 0:                                                                                 # brazos hacia ti
            a = ease(alcanza)
            hand = (hx + sd * lerp(r * 1.6, r * 0.95, a), lerp(sh + r * 1.95, sh + r * 0.9, a))
            F.line([s0, hand], _osc(ab, 0.75), r * 0.42)
            rr = r * lerp(0.2, 0.32, a)
            for j in range(4):                                                                          # dedos largos
                fx = hand[0] - rr * 0.75 + j * rr * 0.5
                F.line([(fx, hand[1]), (fx + sd * rr * 0.1, hand[1] - rr * lerp(0.9, 1.9, a))], _osc(p, 0.85), rr * 0.28)
            F.ellipse(hand, rr, rr * 1.1, fill=p, outline=_osc(p, 0.7), w=r * 0.02)
        elif sd == 1 and saluda > 0:
            pass                                                                                        # se dibuja después de la cara
        else:
            F.line([s0, (hx + sd * r * 1.6, sh + r * 1.9)], _osc(ab, 0.75), r * 0.42)
            F.ellipse((hx + sd * r * 1.6, sh + r * 2.05), r * 0.2, r * 0.24, fill=p, outline=_osc(p, 0.7), w=r * 0.02)
    cara_mama(F, c, r, t, ropa="abrigo", gris=gris, **kw)
    if saluda > 0 and alcanza <= 0:                                                                     # la mano que te llama
        s0 = (hx + r * 1.55, sh + r * 0.1)
        a = ease(saluda)
        w_ = math.sin(t * 5.5) * r * 0.22 * a
        el = (hx + r * 1.75, sh + r * lerp(1.4, 0.9, a))
        hand = (hx + r * lerp(1.6, 1.15, a) + w_, lerp(sh + r * 2.0, hy + r * 0.35, a))
        F.line([s0, el, hand], _osc(ab, 0.75), r * 0.4)
        for j in range(4):
            fx = hand[0] - r * 0.15 + j * r * 0.1
            F.line([(fx, hand[1]), (fx + w_ * 0.2, hand[1] - r * 0.32)], p, r * 0.07)
        F.ellipse(hand, r * 0.2, r * 0.24, fill=p, outline=_osc(p, 0.7), w=r * 0.02)

# ---------- la mamá de tu amigo ----------
def senora(F, c, r, t, gris=0.0, **kw):
    """la señora de frente con bata verde de cuello ancho y cinturón; cara_tia (chongo con mechón de canas) sin delantal"""
    hx, hy = c
    b = _mix(BATA, (60, 66, 66), gris * 0.6)
    F.ellipse((hx, hy + r * 2.2), r * 1.8, r * 1.1, fill=b)
    F.rect(hx - r * 1.8, hy + r * 2.2, hx + r * 1.8, hy + r * 5.0, fill=b)
    piel = _mix(PIEL_T, GRISP, gris)
    F.rect(hx - r * 0.24, hy + r * 0.72, hx + r * 0.24, hy + r * 1.25, fill=_osc(piel, 0.86))          # cuello
    F.poly([(hx - r * 0.5, hy + r * 1.05), (hx + r * 0.5, hy + r * 1.05), (hx, hy + r * 2.1)], fill=_osc(piel, 0.86))   # escote
    for sd in (-1, 1):                                                                                  # solapas
        F.poly([(hx + sd * r * 0.5, hy + r * 1.0), (hx + sd * r * 1.05, hy + r * 1.25), (hx + sd * r * 0.1, hy + r * 2.6), (hx, hy + r * 2.15)],
               fill=_osc(b, 1.25), outline=_osc(b, 0.7), w=r * 0.02)
    F.rect(hx - r * 1.6, hy + r * 3.0, hx + r * 1.6, hy + r * 3.18, fill=_osc(b, 0.75))                  # cinturón
    cara_tia(F, c, r, t, cuerpo=False, gris=gris, **kw)

def _dedos_grises(F, x, y, s, a, piel):
    """dedos largos y grises que se cierran sobre tu mano (a 0-1)"""
    for j in range(4):
        yj = y - 40 * s + j * 26 * s
        pts = [(x, yj), (x + (70 + 50 * a) * s, yj - 8 * s), (x + (100 + 60 * a) * s, yj + 18 * s * a)]
        F.line(pts, (20, 20, 24), 24 * s)
        F.line(pts, piel, 16 * s)

def tu_mano(F, hand, s=1.0, desde=(1250, 2400)):
    """tu mano desde abajo (POV), con la manga azul del pijama"""
    F.line([desde, hand], (20, 20, 30), 120 * s); F.line([desde, hand], PIJ, 100 * s)
    F.ellipse(hand, 80 * s, 64 * s, fill=PIEL_TU, outline=(150, 120, 100), w=5 * s)
    for j in range(4):
        F.ellipse((hand[0] - 60 * s + j * 40 * s, hand[1] - 58 * s), 18 * s, 30 * s, fill=PIEL_TU, outline=(150, 120, 100), w=3 * s)

# ---------- la entrada de la casa de tu amigo ----------
O = (330, 560, 790, 1700)          # el hueco de la puerta de la calle
MP = (540, 900)                    # mamá, afuera, en el tapete
MR = 185

def entrada_amigo(t, cam, mama=None, mpos=MP, mr=MR, dia=False, nieve=True, porche=1.0, delante=None):
    """la entrada vista desde dentro, con la puerta de la calle abierta. mama: kwargs de mama_cuerpo (None = nadie);
    dia: tarde soleada (si no, noche con nieve y luces de Navidad); delante(F): dibuja lo que va dentro, delante"""
    F = Frame(gradient((30, 26, 30), (12, 10, 14)), cam)
    x0, y0, x1, y1 = O
    hz = 1240                                                                                           # horizonte (afuera)
    if dia:
        F.rect(x0, y0, x1, hz, fill=(150, 200, 240))
        F.circle((700, 680), 50, fill=(255, 240, 190))
        for k, (hx_, col) in enumerate(((360, (220, 150, 120)), (560, (240, 210, 140)), (740, (150, 190, 170)))):
            F.rect(hx_ - 90, 980, hx_ + 90, hz, fill=col)
            F.poly([(hx_ - 110, 980), (hx_, 900), (hx_ + 110, 980)], fill=_osc(col, 0.7))
            F.rect(hx_ - 40, 1060, hx_ + 10, 1120, fill=(120, 170, 210))
        F.rect(x0, hz, x1, y1, fill=(120, 170, 90))                                                     # pasto
        F.poly([(480, y1), (520, hz), (600, hz), (640, y1)], fill=(200, 196, 186))                      # el caminito
    else:
        F.rect(x0, y0, x1, hz, fill=(14, 18, 42))
        for k in range(14):
            F.circle((x0 + 20 + (k * 131) % 440, y0 + 30 + (k * 71) % 260), 3, fill=(200, 210, 255))
        for k, hx_ in enumerate((360, 560, 760)):
            F.rect(hx_ - 90, 990, hx_ + 90, hz, fill=(30, 30, 46))
            F.poly([(hx_ - 110, 990), (hx_, 910), (hx_ + 110, 990)], fill=(22, 22, 34))
            F.rect(hx_ - 40, 1060, hx_ + 10, 1120, fill=(250, 200, 120) if k != 1 else (40, 40, 60))
            luces(F, [(hx_ - 100, 990), (hx_, 915), (hx_ + 100, 990)], t + k, r=7)
        F.rect(x0, hz, x1, y1, fill=(170, 184, 214))                                                    # nieve
        F.poly([(480, y1), (520, hz), (600, hz), (640, y1)], fill=(140, 150, 180))
        if nieve:
            for i in range(30):
                u = (t * 0.16 + i * 0.113) % 1
                F.circle((x0 + (i * 97) % 460 + 12 * math.sin(t + i), y0 + u * (y1 - y0)), 4, fill=(220, 226, 245))
    F.rect(x0, y1 - 110, x1, y1, fill=(96, 70, 50) if dia else (70, 56, 50))                            # el tapete
    F.rect(x0 + 30, y1 - 100, x1 - 30, y1 - 10, outline=(60, 40, 30), w=6)
    if mama is not None:
        mama_cuerpo(F, mpos, mr, t, piso=y1 - 40, **mama)
    # la casa por dentro
    pared = _osc(PARED_E, 1.15) if dia else PARED_E
    F.rect(-1600, -1600, 2700, y0, fill=pared); F.rect(-1600, y0, x0, y1, fill=pared); F.rect(x1, y0, 2700, y1, fill=pared)
    F.rect(-1600, y1, 2700, 3600, fill=(84, 58, 42))                                                     # piso de madera
    for k in range(-8, 10): F.line([(560 + k * 70, y1), (560 + k * 300, 3600)], (66, 44, 32), 6)
    F.rect(x0 - 30, y0 - 30, x1 + 30, y1, outline=MADERA, w=30)                                         # marco
    F.line([(x0, y1), (x1, y1)], (40, 26, 18), 12)                                                      # el umbral
    F.poly([(x0 - 16, y0 - 12), (x0 - 170, y0 - 120), (x0 - 170, y1 + 130), (x0 - 16, y1)], fill=MADERA, outline=(50, 32, 20), w=6)   # la hoja abierta
    F.circle((x0 - 130, 1130), 15, fill=(210, 176, 80))
    F.circle((x0 - 95, 840), 70, outline=(40, 120, 60), w=26)                                           # corona de Navidad
    F.circle((x0 - 95, 780), 14, fill=(200, 40, 40))
    F.line([(1000, 520), (1000, 1700)], (60, 40, 30), 18)                                               # perchero
    F.line([(930, 560), (1070, 560)], (60, 40, 30), 14)
    F.poly([(930, 580), (1010, 580), (1040, 980), (900, 980)], fill=(150, 50, 50))                       # chamarras
    F.poly([(990, 590), (1070, 590), (1100, 900), (970, 900)], fill=(60, 80, 130))
    F.rect(-200, 640, 160, 920, fill=(60, 48, 44), outline=(130, 110, 80), w=10)                        # cuadro
    F.circle((-20, 760), 60, fill=(90, 110, 140))
    luces(F, [(-400, 300), (100, 340), (560, 330), (1000, 340), (1500, 300)], t, r=12)
    if delante: delante(F)
    return F

def luz_entrada(img, F, cara=MP, porche=1.0, amb=0.45, dia=False, extra=()):
    if dia:
        L = [(*_scr(F, 560, 900), 900 * F.z, 1.0, (255, 240, 200)), (*_scr(F, 560, 1600), 900 * F.z, 0.6, (255, 230, 190))]
        return _luces_multi(img, L + list(extra), amb=0.75)
    L = [(*_scr(F, 560, 640), 520 * F.z, porche, PORCHE), (*_scr(F, *cara), 380 * F.z, 0.9 * porche, (255, 226, 190)),
         (*_scr(F, 560, 330), 800 * F.z, 0.3, (255, 120, 140)), (*_scr(F, 560, 1100), 700 * F.z, 0.3, LUNA)]
    return _luces_multi(img, L + list(extra), amb=amb)

# ---------- el celular ----------
def celular_mama(img, t, p, x0=40, y0=600, w=540, h=820, hora="3:02", texto=("Duérmete, mi amor.", "Paso a las diez."), vib=0.0):
    """tu celular en primer plano, con el chat de Mamá y su mensaje (p = aparece)"""
    d = ImageDraw.Draw(img)
    x0 += vib * noise(t * 60, 3) * 10
    x1, y1 = x0 + w, y0 + h
    d.rounded_rectangle((x0, y0, x1, y1), 50, fill=(18, 18, 22), outline=(90, 92, 104), width=8)
    sx0, sy0, sx1, sy1 = x0 + 22, y0 + 22, x1 - 22, y1 - 22
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 34, fill=(20, 24, 34))
    d.rectangle((sx0, sy0 + 40, sx1, sy0 + 150), fill=(30, 34, 46))
    d.text((sx0 + 26, sy0 + 20), hora, font=font(30), fill=(230, 230, 240), anchor="lm")
    d.ellipse((sx0 + 24, sy0 + 62, sx0 + 100, sy0 + 138), fill=(225, 120, 160))
    d.text((sx0 + 62, sy0 + 100), "M", font=font(40), fill=(255, 255, 255), anchor="mm")
    d.text((sx0 + 120, sy0 + 84), tr("Mamá"), font=font(44), fill=(255, 255, 255), anchor="lm")
    d.text((sx0 + 120, sy0 + 122), tr("en casa"), font=font(26), fill=(150, 220, 160), anchor="lm")
    if p > 0:
        a = ease_back(p)
        bw, bh = (sx1 - sx0 - 40), 70 + 66 * len(texto)
        by0 = sy0 + 200
        d.rounded_rectangle((sx0 + 20, by0, sx0 + 20 + bw * a, by0 + bh * a), 30, fill=(44, 48, 62), outline=(110, 112, 124), width=3)
        if a > 0.7:
            for i, ln in enumerate(texto):
                d.text((sx0 + 44, by0 + 52 + i * 66), tr(ln), font=font(40), fill=(255, 255, 255), anchor="lm")
            d.text((sx0 + 20 + bw - 24, by0 + bh - 26), hora, font=font(24), fill=(170, 176, 190), anchor="rm")
    for j in range(3):
        fy = y0 + h * (0.5 + j * 0.12)
        d.rounded_rectangle((x1 - 30, fy, x1 + 40, fy + h * 0.09), 26, fill=PIEL_TU, outline=(150, 120, 100), width=3)
    d.rounded_rectangle((x0 - 34, y0 + h * 0.6, x0 + 30, y0 + h * 0.78), 26, fill=PIEL_TU, outline=(150, 120, 100), width=3)
    return img

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 VIENEN"), 200, 64, (255, 255, 255)), (tr("POR TI…"), 280, 64, (255, 255, 255)),
                             (tr("NO"), 420, 120, (255, 40, 50)), (tr("SALGAS"), 560, 120, (255, 40, 50))):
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
def puerta(t, D, fi):
    """primer fotograma: tú en pijama, grande, con cara de susto; detrás, en la puerta abierta a la nieve, tu mamá con
    abrigo, iluminada por el foco del porche, con la sonrisa demasiado ancha y los ojos sin brillo"""
    k = ease(seg(t, 0, D))
    def yo(F):
        cara_nino(F, (235, 1150), 215, t, miedo=1.0, mira=(0.25, 0.0), luz=0.0)
    F = entrada_amigo(t, dict(x=lerp(560, 575, k), y=lerp(950, 940, k), z=lerp(1.0, 1.05, k)),
                      mama=dict(sonrisa=0.0, ancha=0.6, ojos=0.6, ojos_vivos=False, gris=0.12, mira=(-0.4, 0.3)), delante=yo)
    img = luz_entrada(F.finish(), F, amb=0.5, extra=[(*_scr(F, 235, 1150), 420 * F.z, 0.55, CALIDO)])
    return img, dict(grain=6, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def tarde(t, D, fi):
    """el recuerdo: la misma puerta de día; mamá en el tapete, sonriendo normal, te dice adiós. Paso a las 10"""
    k = ease(seg(t, 0, D))
    F = entrada_amigo(t, dict(x=lerp(560, 560, k), y=lerp(1020, 990, k), z=lerp(1.0, 1.1, k)), dia=True,
                      mama=dict(sonrisa=1.0, mira=(-0.3, 0.3), saluda=1.0))
    img = luz_entrada(F.finish(), F, dia=True)
    b = ease_back(seg(t, D * 0.45, D * 0.6))
    def ov(im):
        if b > 0:
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((540 - 330 * b, 250, 540 + 330 * b, 380), 34, fill=(0, 0, 0))
            if b > 0.6: d.text((540, 315), tr("MAÑANA · 10:00"), font=font(64), fill=AMAR, anchor="mm")
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 170, 90), 0.08))

SC = (650, 1000)                   # la señora junto a tu cama
SR = 245

def despierta(t, D, fi):
    """tu cama en el cuarto de tu amigo; la señora, en bata, se inclina y te sacude el hombro: 'Vino tu mamá. Te espera'"""
    k = ease(seg(t, 0, D))
    th = D * 0.46
    hb = 0.8 if th < t < D * 0.97 else 0.0
    sac = math.sin(t * 16) * 14 * (1 - seg(t, D * 0.35, D * 0.45))
    F = cuarto_puerta(t, dict(x=lerp(560, 580, k), y=1000, z=lerp(1.0, 1.08, k)), hall=0.9, reloj=True)
    senora(F, SC, SR, t, sonrisa=0.3 if hb == 0 else 0.0, habla=hb, ojos=0.2, mira=(-0.3, 0.5))
    hand = (300 + sac, 1640)                                                                            # su mano en tu hombro
    F.line([(SC[0] - SR * 1.5, SC[1] + SR * 2.3), hand], _osc(BATA, 0.85), SR * 0.38)
    F.ellipse(hand, 62, 54, fill=PIEL_T, outline=_osc(PIEL_T, 0.7), w=3)
    img = luz_cuarto(F.finish(), F, hall=0.9, cara=SC, contraluz=0.3, amb=0.42, mr=SR, reloj=True)
    return img, dict(grain=7, dark=0.04)

def umbral(t, D, fi):
    """bajas la escalera: mamá en el tapete, de cerca, sonriendo y llamándote con la mano. No cruza la raya del umbral"""
    k = ease(seg(t, 0, D))
    se = seg(t, D * 0.76, D * 0.86)
    F = entrada_amigo(t, dict(x=560, y=lerp(1120, 1080, k), z=lerp(1.15, 1.4, k)),
                      mama=dict(sonrisa=0.0, ancha=lerp(0.35, 0.65, k), ojos=0.7, ojos_vivos=False, gris=0.15, mira=(0.0, 0.3), saluda=1.0))
    img = luz_entrada(F.finish(), F, amb=0.45)
    ax, ay = _scr(F, O[0], O[3]); bx, _ = _scr(F, O[2], O[3])
    def ov(im):
        if se > 0:                                                                                     # la raya del umbral
            d = ImageDraw.Draw(im)
            d.line([(ax, ay), (ax + (bx - ax) * se, ay)], fill=(255, 50, 50), width=12)
            _pop(d, ((ax + bx) / 2, ay - 70), tr("NO ENTRA"), se, col=(255, 60, 60), fs=80)
        return im
    return img, dict(grain=8, overlay=ov, dark=0.05)

def mensaje(t, D, fi):
    """tu celular, grande: Mamá te escribe desde casa: duérmete, paso a las diez. Detrás, la de la puerta sigue
    llamándote"""
    F = entrada_amigo(t, dict(x=380, y=1020, z=1.08),
                      mama=dict(sonrisa=0.0, ancha=0.6, ojos=0.75, ojos_vivos=False, gris=0.18, mira=(-0.4, 0.3), saluda=1.0))
    img = luz_entrada(F.finish(), F, amb=0.42)
    p = seg(t, D * 0.24, D * 0.36)
    img = celular_mama(img, t, p, vib=seg(t, 0.0, 0.1) * (1 - seg(t, 0.5, 0.7)))
    return img, dict(grain=7)

NS = (190, 1010)                   # la señora delante de ti, en la entrada

def _delante_senora(t, gris=0.0, aprieta=0.0, mano=1.0, **kw):
    def f(F):
        senora(F, NS, 235, t, gris=gris, **kw)
        hand = (lerp(760, 560, mano), 1420)
        F.line([(NS[0] + 235 * 1.3, NS[1] + 235 * 2.0), (hand[0] - 60, hand[1] + 20)], _osc(BATA, 0.85), 235 * 0.36)
        tu_mano(F, hand, 1.0)
        piel = _mix(PIEL_T, GRISP, gris)
        if aprieta > 0:
            _dedos_grises(F, hand[0] - 110, hand[1], 1.2, aprieta, _mix(piel, GRISP, 0.6))
        F.ellipse((hand[0] - 80, hand[1] + 10), 62, 56, fill=piel, outline=_osc(piel, 0.7), w=3)
    return f

def novoy(t, D, fi):
    """en la entrada: la señora te lleva de la mano hacia la puerta; mamá espera afuera. Te frenas: no voy"""
    k = ease(seg(t, 0, D))
    F = entrada_amigo(t, dict(x=lerp(500, 480, k), y=1060, z=lerp(1.12, 1.18, k)),
                      mama=dict(sonrisa=0.0, ancha=0.65, ojos=0.8, ojos_vivos=False, gris=0.2, mira=(-0.3, 0.3), saluda=1.0),
                      delante=_delante_senora(t, sonrisa=0.5, ojos=0.3, mira=(0.4, 0.4), mano=1.0 - 0.3 * k))
    img = luz_entrada(F.finish(), F, amb=0.44, extra=[(*_scr(F, *NS), 400 * F.z, 0.5, CALIDO)])
    return img, dict(grain=8, dark=0.06)

def mano(t, D, fi):
    """la señora, de cerca, deja de sonreír normal: los ojos se le apagan, la piel se pone gris, la sonrisa se estira y
    sus dedos largos te aprietan la mano. Detrás, mamá en la puerta, con la misma sonrisa"""
    te = D * 0.3
    g = seg(t, te, te + D * 0.16)
    hb = 0.8 if D * 0.33 < t < D * 0.97 else 0.0
    k = ease(seg(t, 0, D))
    fl = 0.0
    if t > D * 0.85: fl = 0.55 if int(t * 14) % 4 == 0 else 0.15
    F = entrada_amigo(t, dict(x=lerp(420, 380, k), y=lerp(1080, 1060, k), z=lerp(1.25, 1.45, k)),
                      mama=dict(sonrisa=0.0, ancha=0.7 + 0.3 * g, ojos=0.9, ojos_vivos=False, gris=0.2 + 0.3 * g, mira=(-0.3, 0.3), saluda=1.0 - g, alcanza=g),
                      delante=_delante_senora(t, gris=0.55 * g, aprieta=g, mano=0.7, sonrisa=0.4 * (1 - g), ancha=0.85 * g,
                                              habla=hb * (1 - 0.5 * g), ojos=lerp(0.3, 1.0, g), ojos_vivos=g < 0.3, mira=(0.3, 0.3)),
                      porche=1.0 - fl)
    img = luz_entrada(F.finish(), F, porche=1.0 - fl, amb=0.42, extra=[(*_scr(F, *NS), 420 * F.z, 0.6, CALIDO)])
    hit = max(0.0, 1 - abs(t - te) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.1 * g), flash=((255, 255, 255), 0.2 * hit),
                     glitch=0.25 if abs(t - te - 0.05) < 0.06 else 0.0, dark=0.2 * (fl > 0.4))

def final(t, D, fi):
    """la entrada en penumbra roja: mamá en el tapete, gris, con los brazos estirados hacia dentro sin cruzar la raya;
    la señora, gris y sonriendo de más, te sujeta la mano. La regla"""
    F = entrada_amigo(t, dict(x=420, y=680, z=1.0),
                      mama=dict(sonrisa=0.0, ancha=1.0, ojos=1.0, ojos_vivos=False, gris=0.6, mira=(-0.3, 0.3), alcanza=1.0),
                      delante=_delante_senora(t, gris=0.6, aprieta=1.0, mano=0.7, sonrisa=0.0, ancha=1.0, ojos=1.0, ojos_vivos=False, mira=(0.3, 0.3)),
                      porche=0.6)
    img = luz_entrada(F.finish(), F, porche=0.6, amb=0.36)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.16 * pp if pp > 0 else 0.08), dark=0.18,
                     glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(puerta=puerta, tarde=tarde, despierta=despierta, umbral=umbral, mensaje=mensaje, novoy=novoy, mano=mano, final=final)
PAUSA = dict(puerta=0.25, tarde=0.2, despierta=0.25, umbral=0.25, mensaje=0.25, novoy=0.3, mano=0.4, final=1.2)
