"""Si oyes esto a las 3AM — 56: "El perro sabe". Desde que mamá volvió de la misa de gallo, tu perro le gruñe; la adora
y nunca le había gruñido. A las tres mamá está en la puerta de tu cuarto, sonriendo, sin entrar. Tu perro tiembla debajo
de tu cama. Te escribe mamá: "Me quedé a dormir con la tía. Mañana voy". La de la puerta susurra: "Calla al perro, mi
amor". Giro: lo callas… y ella, por fin, entra.
Piezas nuevas reutilizables: perro_perfil (perro negro y fuego de perfil: gruñendo con los dientes y el lomo erizado,
temblando o feliz moviendo la cola), perro_frente (su cara de frente: asustado, con los ojos que brillan, o gruñendo),
mama_puerta (cara_mama de la 52 de cuerpo entero, con el abrigo largo), cuarto_puerta (tu cuarto visto desde la cama:
la puerta abierta al pasillo iluminado, alguien en el umbral o ya dentro, luces de Navidad y el reloj) y bajo_cama (el
hueco oscuro debajo de tu cama, con el perro y tu mano que baja)."""
import math
from PIL import ImageDraw
from motor import *
from escenas3am1 import reloj_3am
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import _bokeh_luces, GRISP
from escenas3am51 import _luces_multi, _sombra, arbol
from escenas3am52 import cara_mama, CAMEL, PIELM

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
LUNA = (150, 170, 255)
NEGRO_P = (46, 40, 42)            # el pelo del perro
FUEGO = (178, 112, 58)            # las manchas color fuego
PARED_C = (44, 46, 72)
COBIJA = (74, 84, 150)
PIEL_TU = (240, 224, 206)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- el perro ----------
def perro_perfil(F, x, gy, s, t, d=1, gruñe=0.0, erizado=0.0, tiembla=0.0, feliz=0.0, ladra=0.0, orejas=1.0):
    """perro grande negro y fuego, de perfil. (x, gy) = centro del cuerpo a ras de suelo; d = 1 mira a la derecha.
    gruñe 0-1: labios recogidos, dientes y arrugas en el hocico; erizado: pelo del lomo de punta; tiembla: vibra;
    feliz: cola arriba moviéndose, boca abierta con la lengua; ladra: la mandíbula se abre; orejas 0 = de punta, 1 = atrás"""
    x += tiembla * noise(t * 40, 5) * 6 * s
    def X(dx): return x + d * dx * s
    def Y(dy): return gy - dy * s
    gl = gruñe * (0.85 + 0.15 * math.sin(t * 30))                                                       # el labio vibra
    out = _osc(NEGRO_P, 0.6)
    # patas del otro lado (más oscuras)
    for lx, fw in ((-150, 0), (150, 30)):
        F.line([(X(lx + 20), Y(250)), (X(lx + 20 + fw), Y(14))], _osc(NEGRO_P, 0.75), 42 * s)
        F.ellipse((X(lx + 30 + fw), Y(10)), 30 * s, 14 * s, fill=_osc(FUEGO, 0.7))
    # cola
    if feliz > 0:
        wag = math.sin(t * 16) * 0.5
        F.line([(X(-215), Y(320)), (X(-290 - 40 * wag), Y(430 + 20 * wag)), (X(-300 - 70 * wag), Y(500))], NEGRO_P, 28 * s)
    else:
        F.line([(X(-215), Y(320)), (X(-320), Y(300 - 40 * (1 - gruñe))), (X(-345), Y(250 - 60 * (1 - gruñe)))], NEGRO_P, 28 * s)
    # cuerpo y pecho
    F.ellipse((X(0), Y(290)), 245 * s, 108 * s, fill=NEGRO_P, outline=out, w=4 * s)
    F.ellipse((X(175), Y(300)), 115 * s, 118 * s, fill=NEGRO_P)
    F.ellipse((X(205), Y(270)), 60 * s, 70 * s, fill=FUEGO)                                              # mancha del pecho
    if erizado > 0:                                                                                     # lomo erizado
        pts = []
        for i in range(11):
            q = i / 10; bx = lerp(-190, 150, q); by = 385 - 40 * (2 * q - 1) ** 2 * 0 + (12 if i % 2 else 0)
            h = (34 if i % 2 == 0 else 0) * erizado * (1 - abs(2 * q - 1) * 0.4) * (0.9 + 0.1 * math.sin(t * 20 + i))
            pts.append((X(bx), Y(by - 12 + h)))
        F.poly([(X(-200), Y(350))] + pts + [(X(160), Y(350))], fill=NEGRO_P)
    # patas de este lado
    for lx, fw in ((-120, 0), (180, 40 * (gruñe + feliz * 0.2))):
        F.line([(X(lx), Y(260)), (X(lx + fw), Y(16))], NEGRO_P, 48 * s)
        F.ellipse((X(lx + fw + 10), Y(12)), 34 * s, 16 * s, fill=FUEGO, outline=out, w=3 * s)
    # cuello y cabeza (baja y adelantada si gruñe)
    hb = gruñe * 60 - feliz * 40
    hx, hy = 315, 360 - hb
    F.poly([(X(130), Y(380)), (X(hx - 10), Y(hy + 70)), (X(hx + 20), Y(hy - 60)), (X(120), Y(260))], fill=NEGRO_P)
    F.ellipse((X(hx), Y(hy)), 92 * s, 82 * s, fill=NEGRO_P, outline=out, w=4 * s)
    # oreja
    oe = clamp(orejas)
    tip = (lerp(hx - 30, hx - 125, oe), lerp(hy + 150, hy + 70, oe))
    F.poly([(X(hx - 5), Y(hy + 62)), (X(tip[0]), Y(tip[1])), (X(hx - 62), Y(hy + 26))], fill=_osc(NEGRO_P, 0.85), outline=out, w=3 * s)
    # hocico
    jaw = ladra * (0.6 + 0.4 * abs(math.sin(t * 9))) + feliz * 0.5
    sx0 = hx + 35
    F.poly([(X(sx0), Y(hy + 48)), (X(hx + 168), Y(hy + 18)), (X(hx + 178), Y(hy - 18)), (X(sx0 + 10), Y(hy - 30))], fill=NEGRO_P)
    F.poly([(X(sx0 + 15), Y(hy - 8)), (X(hx + 176), Y(hy - 10)), (X(hx + 170), Y(hy - 32)), (X(sx0 + 20), Y(hy - 44))], fill=FUEGO)   # hocico color fuego
    # mandíbula de abajo
    F.poly([(X(sx0 + 5), Y(hy - 40)), (X(hx + 160), Y(hy - 36 - 50 * jaw)), (X(hx + 150), Y(hy - 62 - 55 * jaw)), (X(sx0), Y(hy - 64))], fill=FUEGO, outline=out, w=3 * s)
    if gl > 0.02 or jaw > 0.02:                                                                         # encías y dientes
        g_ = max(gl, jaw)
        top = [(X(lerp(sx0 + 30, hx + 165, q)), Y(hy - 22 + 4 * q + 26 * gl * (1 - q) * 0.6)) for q in (0, 0.25, 0.5, 0.75, 1)]
        bot = [(X(lerp(hx + 158, sx0 + 30, q)), Y(hy - 38 - 46 * jaw * (1 - q) - 10 * gl)) for q in (0, 0.25, 0.5, 0.75, 1)]
        F.poly(top + bot, fill=(120, 26, 40))
        if feliz > 0.3:                                                                                 # lengua
            F.ellipse((X(hx + 120), Y(hy - 60 - 40 * jaw)), 34 * s, 50 * s, fill=(230, 110, 130), outline=(160, 60, 80), w=3 * s)
        else:
            for i in range(6):                                                                          # dientes de arriba
                q = (i + 0.5) / 6; tx = lerp(sx0 + 35, hx + 160, q); ty = hy - 22 + 4 * q + 26 * gl * (1 - q) * 0.6
                L_ = (26 if i in (4,) else 13) * g_
                F.poly([(X(tx - 8), Y(ty)), (X(tx + 8), Y(ty)), (X(tx), Y(ty - L_ - 4))], fill=(246, 242, 230))
            for i in range(5):                                                                          # dientes de abajo
                q = (i + 0.5) / 5; tx = lerp(sx0 + 40, hx + 150, q); ty = hy - 38 - 46 * jaw * (1 - q) - 10 * gl
                L_ = (22 if i == 3 else 11) * g_
                F.poly([(X(tx - 7), Y(ty)), (X(tx + 7), Y(ty)), (X(tx), Y(ty + L_ + 3))], fill=(246, 242, 230))
        F.line(top, _osc(NEGRO_P, 0.5), 6 * s)
    if gl > 0.1:                                                                                        # arrugas del hocico
        for i in range(3):
            ax = hx + 70 + i * 26
            F.line([(X(ax - 10), Y(hy + 30 + i * 2)), (X(ax + 4), Y(hy + 14 - i * 2)), (X(ax + 16), Y(hy + 26))], _osc(NEGRO_P, 0.55), 6 * s)
    F.circle((X(hx + 176), Y(hy - 4)), 20 * s, fill=(14, 12, 14))                                     # nariz
    F.circle((X(hx + 170), Y(hy + 4)), 6 * s, fill=(120, 120, 130))
    # ojo, ceja color fuego y ceño
    ex, ey = hx + 28, hy + 22
    F.circle((X(ex - 6), Y(ey + 26)), 12 * s, fill=FUEGO)
    F.ellipse((X(ex), Y(ey)), 17 * s, 14 * s, fill=(240, 220, 170) if gruñe > 0.3 else (70, 40, 24))
    F.circle((X(ex + 3), Y(ey)), 9 * s, fill=(16, 10, 8))
    F.circle((X(ex), Y(ey + 4)), 4 * s, fill=(255, 255, 255))
    if gruñe > 0.1:
        F.line([(X(ex - 26), Y(ey + 30)), (X(ex + 26), Y(ey + 8))], _osc(NEGRO_P, 0.4), 9 * s)
    return (X(hx + 100), Y(hy))

def perro_frente(F, c, r, t, miedo=1.0, gruñe=0.0, tiembla=0.0, brillo=1.0, cierra=0.0):
    """la cara del perro de frente (debajo de la cama). miedo: orejas pegadas, cejas de pena, el blanco del ojo;
    gruñe: dientes; brillo: los ojos reflejan la luz; cierra 0-1: baja los párpados (se calla, resignado)"""
    hx, hy = c
    hx += tiembla * noise(t * 45, 7) * r * 0.035
    out = _osc(NEGRO_P, 0.6)
    for sd in (-1, 1):                                                                                  # orejas
        ox = hx + sd * r * lerp(0.75, 0.95, miedo); oy = hy + r * lerp(-0.7, -0.1, miedo)
        F.poly([(hx + sd * r * 0.45, hy - r * 0.6), (ox + sd * r * 0.35, oy), (hx + sd * r * 0.75, hy - r * 0.05)], fill=_osc(NEGRO_P, 0.85), outline=out, w=r * 0.02)
    F.ellipse((hx, hy), r, r * 0.9, fill=NEGRO_P, outline=out, w=r * 0.02)
    F.ellipse((hx, hy + r * 0.48), r * 0.55, r * 0.42, fill=FUEGO)                                      # hocico
    for sd in (-1, 1):
        ex, ey = hx + sd * r * 0.38, hy - r * 0.12
        F.circle((ex - sd * r * 0.06, ey - r * lerp(0.26, 0.32, miedo)), r * 0.09, fill=FUEGO)            # cejas color fuego
        F.ellipse((ex, ey), r * 0.17, r * 0.16 * (1 - 0.75 * cierra), fill=(236, 230, 220))               # el blanco del ojo
        F.circle((ex + sd * r * 0.02 * (1 - miedo), ey - r * 0.03 * miedo), r * 0.12 * (1 - 0.7 * cierra), fill=(30, 18, 12))
        if brillo > 0 and cierra < 0.7:
            F.circle((ex - r * 0.04, ey - r * 0.07), r * 0.045 * brillo, fill=(255, 255, 255))
        if cierra > 0.05:
            F.ellipse((ex, ey - r * 0.16 * (1 - cierra)), r * 0.19, r * 0.12 * cierra + 1, fill=NEGRO_P)
    F.ellipse((hx, hy + r * 0.28), r * 0.2, r * 0.13, fill=(14, 12, 14))                               # nariz
    F.circle((hx - r * 0.06, hy + r * 0.24), r * 0.04, fill=(130, 130, 140))
    my = hy + r * 0.62
    F.line([(hx, hy + r * 0.4), (hx, my)], (60, 30, 20), r * 0.03)
    if gruñe > 0.05:
        F.ellipse((hx, my + r * 0.02), r * 0.36, r * 0.1 * gruñe + 2, fill=(120, 26, 40))
        for k in range(-3, 4):
            F.poly([(hx + k * r * 0.09 - r * 0.03, my - r * 0.04), (hx + k * r * 0.09 + r * 0.03, my - r * 0.04),
                    (hx + k * r * 0.09, my + r * (0.06 if abs(k) == 2 else 0.03) * gruñe)], fill=(246, 242, 230))
    else:
        F.arc((hx - r * 0.12, my - r * 0.12), r * 0.12, 20, 160, (60, 30, 20), r * 0.03)
        F.arc((hx + r * 0.12, my - r * 0.12), r * 0.12, 20, 160, (60, 30, 20), r * 0.03)
    for sd in (-1, 1):                                                                                  # patas delanteras
        F.ellipse((hx + sd * r * 0.55, hy + r * 1.05), r * 0.3, r * 0.17, fill=NEGRO_P, outline=out, w=r * 0.02)
        F.ellipse((hx + sd * r * 0.55, hy + r * 1.12), r * 0.22, r * 0.09, fill=FUEGO)

# ---------- mamá de cuerpo entero ----------
def mama_puerta(F, c, r, t, piso=1700, gris=0.0, **kw):
    """cara_mama con el abrigo largo de la misa hasta el suelo"""
    hx, hy = c
    ab = _mix(CAMEL, (70, 66, 64), gris * 0.5)
    sh = hy + r * 2.0
    F.poly([(hx - r * 1.62, sh), (hx + r * 1.62, sh), (hx + r * 1.42, piso), (hx - r * 1.42, piso)], fill=_osc(ab, 0.9))
    for sd in (-1, 1):                                                                                  # brazos y manos
        F.line([(hx + sd * r * 1.55, sh + r * 0.1), (hx + sd * r * 1.6, sh + r * 1.9)], _osc(ab, 0.75), r * 0.42)
        p = _mix(PIELM, GRISP, gris)
        F.ellipse((hx + sd * r * 1.6, sh + r * 2.05), r * 0.2, r * 0.24, fill=p, outline=_osc(p, 0.7), w=r * 0.02)
    F.line([(hx, sh + r * 0.4), (hx, piso)], _osc(ab, 0.7), r * 0.04)
    for k in range(3): F.circle((hx + r * 0.12, sh + r * (0.7 + k * 0.6)), r * 0.06, fill=(90, 60, 40))   # botones
    cara_mama(F, c, r, t, ropa="abrigo", gris=gris, **kw)

# ---------- tu cuarto visto desde la cama ----------
O = (340, 420, 780, 1700)          # el hueco de la puerta

def cuarto_puerta(t, cam, mama=None, mpos=(560, 880), mr=190, dentro=0.0, perro=None, hall=1.0, reloj=False, cama=True,
                  bajo=None):
    """mama: kwargs de mama_puerta (None = no hay nadie); dentro 0-1: da el paso y entra en el cuarto, hacia ti;
    perro: kwargs de perro_perfil (+ 'x', 'gy', 's'); hall: luz del pasillo; reloj: mesita con el 3:00"""
    F = Frame(gradient((30, 32, 54), (10, 10, 18)), cam)
    x0, y0, x1, y1 = O
    F.rect(x0, y0, x1, y1, fill=_mix((236, 196, 140), (20, 18, 24), 1 - hall))                         # pasillo
    F.rect(x0 + 90, y0 + 140, x1 - 90, y1 - 200, fill=_mix((214, 172, 122), (16, 14, 20), 1 - hall))
    F.poly([(x0, y1), (x0 + 90, y1 - 200), (x1 - 90, y1 - 200), (x1, y1)], fill=_mix((150, 108, 78), (14, 12, 14), 1 - hall))
    F.poly([(x0, y0), (x0 + 90, y0 + 140), (x1 - 90, y0 + 140), (x1, y0)], fill=_mix((190, 150, 104), (12, 12, 16), 1 - hall))
    F.rect(x0 + 140, y0 + 260, x1 - 140, y0 + 520, fill=_mix((120, 90, 70), (14, 12, 14), 1 - hall), outline=_mix((90, 60, 40), (10, 10, 10), 1 - hall), w=8)   # cuadro del pasillo
    if mama is not None and dentro <= 0:
        mama_puerta(F, mpos, mr, t, piso=y1, **mama)
    F.rect(-1400, -1400, 2500, y0, fill=PARED_C)                                                       # pared del cuarto
    F.rect(-1400, y0, x0, y1, fill=PARED_C); F.rect(x1, y0, 2500, y1, fill=PARED_C)
    F.rect(-1400, y1, 2500, 3400, fill=(42, 34, 42))                                                   # suelo
    for k in range(-6, 8): F.line([(540 + k * 60, y1), (540 + k * 260, 3400)], (34, 28, 34), 6)
    F.rect(x0 - 26, y0 - 26, x1 + 26, y1, outline=(96, 66, 44), w=24)                                  # marco
    F.poly([(x0 - 14, y0 - 10), (x0 - 150, y0 - 110), (x0 - 150, y1 + 120), (x0 - 14, y1)], fill=(70, 46, 32), outline=(40, 26, 18), w=6)   # la hoja abierta
    F.circle((x0 - 110, 1100), 14, fill=(200, 170, 80))
    luces(F, [(-300, 300), (100, 350), (540, 320), (980, 350), (1400, 300)], t, r=13)
    F.rect(40, 640, 230, 900, fill=(32, 34, 54), outline=(70, 60, 60), w=8)                            # póster
    F.circle((135, 740), 50, fill=(60, 70, 110))
    if reloj:
        F.rect(800, 1360, 1100, 1720, fill=(64, 46, 38), outline=(36, 24, 20), w=6)                    # mesita
        reloj_3am(F, 930, 1290, 0.55)
    if perro is not None:
        p = dict(perro); px, pgy, ps = p.pop("x"), p.pop("gy"), p.pop("s")
        perro_perfil(F, px, pgy, ps, t, **p)
    if mama is not None and dentro > 0:                                                                # ya entró
        q = ease(dentro)
        c = (lerp(mpos[0], 540, q), lerp(mpos[1], 900, q))
        mama_puerta(F, c, lerp(mr, mr * 1.75, q), t, piso=lerp(y1, 3200, q), **mama)
    if cama:                                                                                           # el borde de tu cama
        F.poly([(-400, 1830), (1500, 1880), (1500, 3400), (-400, 3400)], fill=COBIJA)
        F.line([(-400, 1830), (1500, 1880)], (120, 130, 200), 14)
        for k in range(5): F.line([(k * 260 - 200, 1900), (k * 260 - 120, 3000)], _osc(COBIJA, 0.8), 10)
    return F

def luz_cuarto(img, F, hall=1.0, cara=None, amb=0.42, contraluz=0.0, mr=190, reloj=False):
    """luz cálida del pasillo; cara = (x, y) de mamá en el mundo para iluminarla de frente (o ponerla a contraluz)"""
    L = [(*_scr(F, 560, 1050), 950 * F.z, hall, CALIDO), (*_scr(F, 540, 330), 700 * F.z, 0.35, (255, 120, 140))]
    if reloj: L.append((*_scr(F, 930, 1290), 380 * F.z, 0.7, (255, 60, 60)))
    if cara is not None and contraluz <= 0: L.append((*_scr(F, *cara), 520 * F.z, 1.0, (255, 226, 190)))
    img = _luces_multi(img, L, amb=amb)
    if cara is not None and contraluz > 0:
        cx, cy = _scr(F, *cara)
        img = _sombra(img, cx, cy, mr * 0.85 * F.z, mr * 0.95 * F.z, k=1 - 0.55 * contraluz)
    return img

# ---------- debajo de la cama ----------
def bajo_cama(t, cam, pf=None, mano=0.0, hall=0.8):
    """el hueco oscuro debajo de tu cama, visto desde el suelo: arriba el colchón y la cobija que cuelga; dentro, la cara
    del perro (pf = kwargs de perro_frente); mano 0-1: tu mano que baja y se le apoya en el hocico"""
    F = Frame(gradient((16, 16, 26), (6, 6, 10)), cam)
    F.rect(-1400, 1450, 2500, 3200, fill=(40, 32, 40))                                                 # suelo
    F.poly([(-1400, 1450), (2500, 1450), (2500, 1650), (-1400, 1650)], fill=_mix((40, 32, 40), (140, 100, 70), 0.5 * hall))   # franja de luz del pasillo
    F.rect(-200, 640, 1280, 1460, fill=(6, 6, 10))                                                     # el hueco
    for k in range(5): F.line([(-200 + k * 370, 650), (-200 + k * 370, 1460)], (12, 12, 18), 10)        # listones
    if pf is not None:
        perro_frente(F, (540, 1080), 240, t, **pf)
    F.rect(-260, 560, 1340, 660, fill=(80, 60, 50), outline=(40, 30, 26), w=8)                         # el marco de la cama
    for sd in (-1, 1): F.rect(540 + sd * 760 - 50, 560, 540 + sd * 760 + 50, 1470, fill=(80, 60, 50), outline=(40, 30, 26), w=8)   # patas
    F.poly([(-600, -400), (1700, -400), (1700, 610), (1300, 700), (900, 640), (500, 720), (100, 650), (-600, 700)], fill=COBIJA)   # cobija que cuelga
    F.line([(-600, 700), (100, 650), (500, 720), (900, 640), (1300, 700), (1700, 610)], (120, 130, 200), 12)
    if mano > 0:                                                                                       # tu mano
        m = ease(mano)
        hand = (lerp(980, 640, m), lerp(300, 900, m))
        F.line([(1200, -200), (1050, 400), hand], (20, 20, 26), 104); F.line([(1200, -200), (1050, 400), hand], (60, 160, 130), 86)
        F.ellipse(hand, 92, 70, fill=PIEL_TU, outline=(150, 120, 100), w=5)
        for j in range(4): F.ellipse((hand[0] - 70 + j * 46, hand[1] + 62), 20, 34, fill=PIEL_TU, outline=(150, 120, 100), w=3)
    img = F.finish()
    img = _luces_multi(img, [(*_scr(F, 540, 1560), 900 * F.z, hall, CALIDO), (*_scr(F, 540, 1050), 420 * F.z, 0.5, LUNA)], amb=0.5)
    return img, F

# ---------- el celular ----------
def celular(img, t, p, x0=40, y0=600, w=540, h=820, hora="3:02", texto=("Me quedé a dormir", "con la tía.", "Mañana voy."), vib=0.0):
    """tu celular en primer plano, con el chat de Mamá y su mensaje (p = aparece)"""
    d = ImageDraw.Draw(img)
    x0 += vib * noise(t * 60, 3) * 10
    x1, y1 = x0 + w, y0 + h
    d.rounded_rectangle((x0, y0, x1, y1), 50, fill=(18, 18, 22), outline=(90, 92, 104), width=8)
    sx0, sy0, sx1, sy1 = x0 + 22, y0 + 22, x1 - 22, y1 - 22
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 34, fill=(20, 24, 34))
    d.rectangle((sx0, sy0 + 40, sx1, sy0 + 150), fill=(30, 34, 46))
    d.text((sx0 + 26, sy0 + 20), hora, font=font(30), fill=(230, 230, 240), anchor="lm")
    d.ellipse((sx0 + 24, sy0 + 62, sx0 + 100, sy0 + 138), fill=(225, 120, 160))                       # avatar de mamá
    d.text((sx0 + 62, sy0 + 100), "M", font=font(40), fill=(255, 255, 255), anchor="mm")
    d.text((sx0 + 120, sy0 + 84), tr("Mamá"), font=font(44), fill=(255, 255, 255), anchor="lm")
    d.text((sx0 + 120, sy0 + 122), tr("en casa de la tía"), font=font(26), fill=(150, 220, 160), anchor="lm")
    if p > 0:
        a = ease_back(p)
        bw, bh = (sx1 - sx0 - 40), 70 + 66 * len(texto)
        by0 = sy0 + 200
        d.rounded_rectangle((sx0 + 20, by0, sx0 + 20 + bw * a, by0 + bh * a), 30, fill=(44, 48, 62), outline=(110, 112, 124), width=3)
        if a > 0.7:
            for i, ln in enumerate(texto):
                d.text((sx0 + 44, by0 + 52 + i * 66), tr(ln), font=font(42), fill=(255, 255, 255), anchor="lm")
            d.text((sx0 + 20 + bw - 24, by0 + bh - 26), hora, font=font(24), fill=(170, 176, 190), anchor="rm")
    # tus dedos
    for j in range(3):
        fy = y0 + h * (0.5 + j * 0.12)
        d.rounded_rectangle((x1 - 30, fy, x1 + 40, fy + h * 0.09), 26, fill=PIEL_TU, outline=(150, 120, 100), width=3)
    d.rounded_rectangle((x0 - 34, y0 + h * 0.6, x0 + 30, y0 + h * 0.78), 26, fill=PIEL_TU, outline=(150, 120, 100), width=3)
    return img

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TU PERRO"), 200, 64, (255, 255, 255)), (tr("LE GRUÑE A MAMÁ…"), 280, 64, (255, 255, 255)),
                             (tr("CRÉELE"), 420, 120, (255, 40, 50)), (tr("AL PERRO"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LO CALLARÍAS?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
MP = (560, 880)

def puerta(t, D, fi):
    """primer fotograma: mamá en la puerta con el abrigo de la misa, iluminada por el pasillo, sonriendo; y delante, tu
    perro enseñándole los dientes, con el lomo erizado. Los dos grandes"""
    k = ease(seg(t, 0, D))
    F = cuarto_puerta(t, dict(x=540, y=lerp(1025, 1005, k), z=lerp(1.0, 1.06, k)),
                      mama=dict(sonrisa=0.7, mira=(-0.4, 0.4)), mpos=MP, mr=195,
                      perro=dict(x=100, gy=1800, s=1.6, gruñe=1.0, erizado=1.0, tiembla=0.3, orejas=1.0))
    img = luz_cuarto(F.finish(), F, cara=MP, amb=0.55)
    pops = [ease_back(seg(t, q, q + 0.2)) * (1 - seg(t, q + 0.9, q + 1.2)) for q in (2.1, 3.3)]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((250, 900)[i], (1000, 1080)[i]), tr("GRRR…"), p, col=(255, 255, 255), fs=90)
        return im
    return img, dict(grain=6, overlay=ov, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def nunca(t, D, fi):
    """el recuerdo: mamá en casa, en pijama, abrazando al perro, que le lame la cara moviendo la cola. Cálido"""
    k = ease(seg(t, 0, D))
    F = Frame(_bokeh_luces("calido"), dict(x=lerp(520, 540, k), y=lerp(1000, 990, k), z=lerp(1.0, 1.08, k)))
    arbol(F, 120, 1500, 700, t)
    F.rect(-600, 1500, 1700, 3000, fill=(96, 64, 52))
    cara_mama(F, (390, 960), 215, t, ropa="pijama", sonrisa=1.0, mira=(0.6, 0.0))
    perro_perfil(F, 1010, 1720, 1.15, t, d=-1, feliz=1.0, orejas=0.2)
    img = _luces_multi(F.finish(), [(*_scr(F, 500, 1000), 900 * F.z, 1.0, CALIDO)], amb=0.6)
    hearts = ease_back(seg(t, 0.3, 0.6))
    def ov(im):
        d = ImageDraw.Draw(im)
        for i in range(2): _pop(d, (640 + i * 90, 700 - i * 70 - 20 * math.sin(t * 3 + i)), "♥", hearts, col=(255, 90, 120), fs=90 - i * 20)
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 170, 90), 0.08))

def tres(t, D, fi):
    """las tres: mamá en el umbral, a contraluz, sonriendo; los pies justo en la raya de la puerta. No entra. El reloj"""
    k = ease(seg(t, 0, D))
    se = seg(t, D * 0.78, D * 0.9)
    F = cuarto_puerta(t, dict(x=lerp(600, 580, k), y=lerp(1020, 980, k), z=lerp(0.95, 1.25, k)),
                      mama=dict(sonrisa=0.9, ojos=0.5, ojos_vivos=False, mira=(0.0, 0.3), gris=0.08), mpos=MP, mr=190, reloj=True)
    img = luz_cuarto(F.finish(), F, cara=MP, contraluz=1.0, amb=0.4, reloj=True)
    hx, hy = _scr(F, 560, 1700)
    def ov(im):
        if se > 0:                                                                                     # la raya de la puerta
            d = ImageDraw.Draw(im)
            w_ = 230 * F.z
            d.line([(hx - w_, hy), (hx + w_, hy)], fill=(255, 60, 60), width=max(2, int(8 * se)))
        return im
    return img, dict(grain=8, overlay=ov, dark=0.05)

def cama(t, D, fi):
    """debajo de tu cama: tu perro, con las orejas pegadas, temblando y mirando hacia la puerta"""
    k = ease(seg(t, 0, D))
    img, F = bajo_cama(t, dict(x=540, y=lerp(1060, 1050, k), z=lerp(1.0, 1.15, k)),
                       pf=dict(miedo=1.0, tiembla=1.0, brillo=1.0))
    return img, dict(grain=8, dark=0.05)

def mensaje(t, D, fi):
    """tu celular, grande: mensaje de Mamá desde casa de la tía. Detrás, la de la puerta sigue ahí, sonriendo"""
    k = ease(seg(t, 0, D))
    F = cuarto_puerta(t, dict(x=lerp(400, 390, k), y=1000, z=1.05),
                      mama=dict(sonrisa=0.9, ojos=0.6, ojos_vivos=False, mira=(-0.3, 0.3), gris=0.12), mpos=MP, mr=190, reloj=True)
    img = luz_cuarto(F.finish(), F, cara=MP, contraluz=1.0, amb=0.38, reloj=True)
    p = seg(t, D * 0.08, D * 0.22)
    img = celular(img, t, p, vib=seg(t, 0.0, 0.1) * (1 - seg(t, 0.4, 0.6)))
    return img, dict(grain=7)

def calla(t, D, fi):
    """mamá en el umbral, de cerca: sin entrar, susurra 'Calla al perro, mi amor'. La sonrisa se estira un poco"""
    k = ease(seg(t, 0, D))
    th = D * 0.46
    hb = 0.8 if th < t < D * 0.95 else 0.0
    am = 0.25 * seg(t, th, D)
    F = cuarto_puerta(t, dict(x=560, y=lerp(990, 960, k), z=lerp(1.7, 1.95, k)),
                      mama=dict(sonrisa=0.6, ancha=am, habla=hb if am < 0.05 else 0.0, ojos=0.7, ojos_vivos=False, gris=0.15 + 0.1 * k),
                      mpos=MP, mr=190)
    img = luz_cuarto(F.finish(), F, cara=MP, contraluz=0.6, amb=0.4)
    pops = [ease_back(seg(t, q, q + 0.2)) * (1 - seg(t, q + 0.7, q + 0.9)) for q in (0.3, 1.2)]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((230, 860)[i], (1260, 1220)[i]), tr("GRRR…"), p, col=(255, 255, 255), fs=80)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.04 * k))

def entra(t, D, fi):
    """'Lo callas': tu mano baja y se apoya en el hocico; el perro cierra los ojos y se calla. Corte: la de la puerta
    cruza la raya y entra, hacia ti, con la sonrisa demasiado ancha"""
    tc = D * 0.3
    if t < tc:
        m = seg(t, 0.0, tc * 0.6)
        img, F = bajo_cama(t, dict(x=540, y=1050, z=1.2), pf=dict(miedo=1.0, tiembla=1.0 - 0.8 * m, brillo=1.0, cierra=0.8 * seg(t, tc * 0.5, tc)), mano=m)
        return img, dict(grain=8, dark=0.08)
    te = D * 0.74
    q = seg(t, te, te + D * 0.16)
    fl = 0.0
    if D * 0.45 < t < te: fl = 0.35 if int(t * 14) % 5 == 0 else 0.0                                   # la luz del pasillo parpadea
    F = cuarto_puerta(t, dict(x=560, y=lerp(1000, 1000, q), z=1.12),
                      mama=dict(sonrisa=0.0, ancha=lerp(0.35, 1.0, q), ojos=1.0, ojos_vivos=False, gris=0.25 + 0.25 * q),
                      mpos=MP, mr=190, dentro=q, hall=1.0 - fl, reloj=True)
    cx = (lerp(MP[0], 540, ease(q)), lerp(MP[1], 900, ease(q)))
    img = luz_cuarto(F.finish(), F, hall=1.0 - fl, cara=cx, contraluz=1.0 - 0.5 * q, amb=0.36, mr=190 * lerp(1, 1.75, ease(q)), reloj=True)
    hit = max(0.0, 1 - abs(t - te) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.09 * q), flash=((255, 255, 255), 0.18 * hit),
                     glitch=0.25 if abs(t - te - 0.05) < 0.06 else 0.0)

def final(t, D, fi):
    """ya está dentro, cerca de tu cama, gris y sonriendo de más. La regla"""
    F = cuarto_puerta(t, dict(x=560, y=700, z=1.08),
                      mama=dict(sonrisa=0.0, ancha=1.0, ojos=1.0, ojos_vivos=False, gris=0.5), mpos=MP, mr=190, dentro=1.0, reloj=True)
    img = luz_cuarto(F.finish(), F, cara=(540, 900), contraluz=0.5, amb=0.34, mr=330, reloj=True)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.16 * pp if pp > 0 else 0.08), dark=0.18,
                     glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(puerta=puerta, nunca=nunca, tres=tres, cama=cama, mensaje=mensaje, calla=calla, entra=entra, final=final)
PAUSA = dict(puerta=0.25, nunca=0.2, tres=0.25, cama=0.2, mensaje=0.25, calla=0.3, entra=0.35, final=1.2)
