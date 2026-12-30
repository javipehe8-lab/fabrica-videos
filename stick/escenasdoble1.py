"""¿Cuál es el de verdad? — 1: "Dos mamás". A las tres, mamá te llama desde la puerta de tu cuarto (A) y desde la
cocina (B). Pistas: A te llama por tu nombre completo; bajo la lámpara A no tiene sombra; A dice el nombre de la
perrita que se murió. Real: B.
Piezas reutilizables para toda la serie:
  letra_ab(img, "A", x, y)  círculo blanco con borde negro y la letra en negro (~120 px), en coordenadas de pantalla
  bocadillo(d, x, y, txt, p)  globo de diálogo blanco con la punta hacia abajo (lo que dice cada uno)
  mama_bata(F, c, r, t, ...)  mamá de cuerpo entero en bata rosa con cinturón y pantuflas (cara_mama de la 3AM 52):
                              brazos abajo, con su taza humeante o estirando la mano; sonrisa, demasiado ancha, habla
  pasillo_dos(t, cam, a, b)  el pasillo de casa con dos puertas: tu cuarto (izq.) y la cocina (der.), una lámpara de
                              techo sobre cada una, la foto de Canela con el moño negro y Toby dormido en la cocina;
                              a / b: kwargs de mama_bata; sombra_a / sombra_b: si cada una tiene sombra en el piso
  luz_dos(img, F, ...)        luz cálida de las dos lámparas (plano luminoso, nada oscuro)
  tarjeta_doble(...)          la tarjeta final "¿CUÁL ES EL DE VERDAD?" con las dos figuras y A / B (sin desvelar)"""
import math
from PIL import ImageDraw
from motor import *
from escenas3am1 import PELO
from escenas3am40 import _pop, _mix
from escenas3am51 import _luces_multi
from escenas3am52 import cara_mama, PIELM

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 214, 150)
PARED = (232, 210, 178)
PISO = (168, 116, 76)
MARCO = (246, 242, 232)
BATA = (226, 122, 160)
CUARTO = (104, 122, 182)
COCINA = (252, 230, 160)
AZUL_A = (40, 120, 235)
ROJO_B = (225, 40, 60)

FLOOR = 1430
PA, PB, MR = (270, 700), (810, 700), 88       # cabezas de A (tu puerta) y B (la cocina)
LAMPS = ((270, 150), (810, 150))

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- piezas de pantalla ----------
def letra_ab(img, letra, x, y, s=1.0, col=None):
    """círculo blanco con borde negro y la letra en negro, ~120 px de diámetro (s escala; col: color de la letra)"""
    if s <= 0.01: return img
    d = ImageDraw.Draw(img); r = 60 * s
    d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(0, 0, 0))
    d.ellipse((x - r + 6, y - r + 6, x + r - 6, y + r - 6), fill=(255, 255, 255))
    d.text((x, y + 2 * s), letra, font=font(int(92 * s) + 1), fill=col or (0, 0, 0), anchor="mm")
    return img

def bocadillo(d, x, y, txt, p, col=(20, 20, 20), fs=62):
    """globo de diálogo blanco centrado en (x, y), con la punta hacia abajo; p 0-1 lo hace aparecer"""
    if p <= 0.01: return
    f = font(int(fs * p) + 1)
    w = d.textlength(txt, font=f) / 2 + 34 * p; h = 52 * p
    x = min(max(x, w + 16), 1080 - w - 16)
    d.polygon([(x - 26 * p, y + h - 6), (x + 26 * p, y + h - 6), (x + 6 * p, y + h + 44 * p)], fill=(0, 0, 0))
    d.rounded_rectangle((x - w - 6, y - h - 6, x + w + 6, y + h + 6), int(34 * p) + 1, fill=(0, 0, 0))
    d.rounded_rectangle((x - w, y - h, x + w, y + h), int(30 * p) + 1, fill=(255, 255, 255))
    d.polygon([(x - 20 * p, y + h - 8), (x + 20 * p, y + h - 8), (x + 6 * p, y + h + 34 * p)], fill=(255, 255, 255))
    d.text((x, y), txt, font=f, fill=col, anchor="mm")

# ---------- mamá en bata, de cuerpo entero ----------
def mama_bata(F, c, r, t, piso=FLOOR, brazos="abajo", alcanza=0.0, lado=1, **kw):
    """mamá de frente en bata rosa larga con cinturón y pantuflas. brazos: 'abajo' o 'taza' (sostiene su taza humeante
    a la altura del pecho). alcanza 0-1: estira la mano hacia ti (lado: hacia qué lado de la pantalla, +1 derecha)."""
    hx, hy = c
    sh = hy + r * 2.05
    hem = piso - r * 0.55
    b = BATA
    for sd in (-1, 1):                                                                                  # piernas y pantuflas
        F.rect(hx + sd * r * 0.55 - r * 0.2, hem - 10, hx + sd * r * 0.55 + r * 0.2, piso - r * 0.1, fill=_osc(PIELM, 0.9))
        F.ellipse((hx + sd * r * 0.6, piso - r * 0.08), r * 0.45, r * 0.17, fill=(250, 236, 240), outline=(170, 140, 150), w=r * 0.03)
    F.poly([(hx - r * 1.55, sh), (hx + r * 1.55, sh), (hx + r * 1.7, hem), (hx - r * 1.7, hem)], fill=b, outline=_osc(b, 0.7), w=r * 0.04)
    F.ellipse((hx, sh + r * 0.05), r * 1.6, r * 0.55, fill=b)                                         # hombros
    F.line([(hx + r * 0.15, sh + r * 0.6), (hx + r * 0.35, hem)], _osc(b, 0.75), r * 0.05)              # cruce de la bata
    F.rect(hx - r * 1.62, hy + r * 3.55, hx + r * 1.62, hy + r * 3.8, fill=_osc(b, 0.78))               # cinturón
    F.line([(hx + r * 0.3, hy + r * 3.7), (hx + r * 0.1, hy + r * 4.7)], _osc(b, 0.7), r * 0.12)        # nudo
    F.line([(hx + r * 0.4, hy + r * 3.7), (hx + r * 0.65, hy + r * 4.6)], _osc(b, 0.7), r * 0.12)
    F.rect(hx - r * 0.24, hy + r * 0.7, hx + r * 0.24, hy + r * 1.3, fill=_osc(PIELM, 0.86))            # cuello
    F.poly([(hx - r * 0.5, sh - r * 0.75), (hx + r * 0.5, sh - r * 0.75), (hx, sh + r * 0.6)], fill=_osc(PIELM, 0.86))   # escote
    for sd in (-1, 1):                                                                                  # solapas
        F.poly([(hx + sd * r * 0.5, sh - r * 0.8), (hx + sd * r * 0.95, sh - r * 0.55), (hx + sd * r * 0.1, sh + r * 1.0), (hx, sh + r * 0.6)],
               fill=_osc(b, 1.15), outline=_osc(b, 0.7), w=r * 0.02)
    a = ease(alcanza)
    for sd in (-1, 1):
        s0 = (hx + sd * r * 1.5, sh + r * 0.15)
        if sd == lado and a > 0.01:
            el = (hx + sd * r * lerp(1.75, 1.45, a), sh + r * lerp(1.1, 1.5, a))
            hand = (hx + sd * r * lerp(1.7, 0.55, a), sh + r * lerp(2.2, 1.35, a))
            F.line([s0, el, hand], _osc(b, 0.85), r * lerp(0.42, 0.55, a))
            rr = r * lerp(0.22, 0.5, a)                                                                # la palma hacia ti, grande
            for j in range(4):                                                                          # dedos abiertos, hacia arriba
                fx = hand[0] - rr * 0.72 + j * rr * 0.48
                F.line([(fx, hand[1]), (fx + (j - 1.5) * rr * 0.12, hand[1] - rr * 1.75)], _osc(PIELM, 0.92), rr * 0.34)
            F.line([(hand[0] - sd * rr * 0.8, hand[1] + rr * 0.2), (hand[0] - sd * rr * 1.5, hand[1] - rr * 0.5)], _osc(PIELM, 0.92), rr * 0.34)
            F.ellipse(hand, rr, rr * 1.05, fill=PIELM, outline=_osc(PIELM, 0.7), w=r * 0.02)
            F.arc((hand[0], hand[1] + rr * 0.1), rr * 0.5, 200, 340, _osc(PIELM, 0.7), r * 0.02)
        elif brazos == "taza" and sd == -lado:
            hand = (hx + sd * r * 0.55, sh + r * 1.25)
            F.line([s0, (hx + sd * r * 1.55, sh + r * 1.5), hand], _osc(b, 0.85), r * 0.42)
            F.rect(hand[0] - r * 0.32, hand[1] - r * 0.55, hand[0] + r * 0.32, hand[1] + r * 0.2, fill=(250, 250, 250), outline=(90, 90, 100), w=r * 0.04)
            F.arc((hand[0] + sd * r * 0.35, hand[1] - r * 0.18), r * 0.16, 0, 360, (90, 90, 100), r * 0.05)
            F.rect(hand[0] - r * 0.32, hand[1] - r * 0.3, hand[0] + r * 0.32, hand[1] - r * 0.18, fill=(226, 80, 110))
            for k in range(2):                                                                          # el vapor
                ph = t * 1.4 + k * 0.5
                pts = [(hand[0] - r * 0.1 + k * r * 0.2 + math.sin(ph * 3 + j) * r * 0.08, hand[1] - r * (0.7 + j * 0.22)) for j in range(4)]
                F.line(pts, (255, 255, 255), r * 0.05)
            F.ellipse(hand, r * 0.24, r * 0.2, fill=PIELM, outline=_osc(PIELM, 0.7), w=r * 0.02)
        else:
            hand = (hx + sd * r * 1.72, sh + r * 2.05)
            F.line([s0, hand], _osc(b, 0.85), r * 0.42)
            F.ellipse(hand, r * 0.22, r * 0.26, fill=PIELM, outline=_osc(PIELM, 0.7), w=r * 0.02)
    cara_mama(F, c, r, t, ropa="pijama", cuerpo=False, **kw)

# ---------- el pasillo con las dos puertas ----------
def _canela(F, cx, cy, s=1.0):
    """la foto de Canela (perrita color canela) con el moño negro de luto en la esquina"""
    F.rect(cx - 75 * s, cy - 85 * s, cx + 75 * s, cy + 85 * s, fill=(110, 76, 46), outline=(60, 40, 24), w=5 * s)
    F.rect(cx - 60 * s, cy - 70 * s, cx + 60 * s, cy + 70 * s, fill=(196, 226, 240))
    can = (214, 150, 80)
    for sd in (-1, 1): F.ellipse((cx + sd * 34 * s, cy - 18 * s), 16 * s, 30 * s, fill=_osc(can, 0.75))   # orejas
    F.ellipse((cx, cy), 38 * s, 36 * s, fill=can)
    F.ellipse((cx, cy + 18 * s), 20 * s, 14 * s, fill=(240, 214, 180))
    F.circle((cx, cy + 10 * s), 6 * s, fill=(30, 20, 20))
    for sd in (-1, 1): F.circle((cx + sd * 14 * s, cy - 8 * s), 5 * s, fill=(30, 20, 20))
    F.ellipse((cx, cy + 62 * s), 46 * s, 22 * s, fill=_osc(can, 0.9))
    F.poly([(cx + 30 * s, cy - 85 * s), (cx + 75 * s, cy - 85 * s), (cx + 75 * s, cy - 40 * s)], fill=(16, 16, 18))   # moño negro
    F.circle((cx + 60 * s, cy - 70 * s), 10 * s, fill=(16, 16, 18))
    F.rect(cx - 55 * s, cy + 92 * s, cx + 55 * s, cy + 124 * s, fill=(250, 246, 236), outline=(60, 40, 24), w=3 * s)
    F.text((cx, cy + 108 * s), "CANELA", 24 * s, (40, 30, 24))

def _toby(F, cx, cy, s=1.0, t=0.0, alza=0.0):
    """Toby, perrito blanco con manchas, echado; alza 0-1: levanta la cabeza"""
    bl, mn = (248, 246, 240), (90, 66, 50)
    F.ellipse((cx, cy), 70 * s, 30 * s, fill=bl, outline=(150, 140, 130), w=3 * s)
    F.ellipse((cx + 20 * s, cy - 8 * s), 22 * s, 14 * s, fill=mn)
    tail = math.sin(t * 9) * 12 * s
    F.line([(cx + 66 * s, cy - 4 * s), (cx + 92 * s, cy - 24 * s + tail)], bl, 10 * s)
    hy = cy - 18 * s - 18 * s * alza
    F.ellipse((cx - 64 * s, hy), 32 * s, 28 * s, fill=bl, outline=(150, 140, 130), w=3 * s)
    F.ellipse((cx - 82 * s, hy - 14 * s), 12 * s, 22 * s, fill=mn)
    F.circle((cx - 88 * s, hy + 6 * s), 5 * s, fill=(20, 16, 16))
    F.circle((cx - 70 * s, hy - 4 * s), 4 * s, fill=(20, 16, 16))

def pasillo_dos(t, cam, a=None, b=None, sombra_a=False, sombra_b=True, pa=PA, pb=PB, r=MR, lamp=1.0, toby_alza=0.0):
    """el pasillo: izquierda la puerta de tu cuarto (azul), derecha la cocina (amarilla), lámparas de techo, la foto de
    Canela entre las dos, el reloj de la cocina a las 3:00 y Toby echado en la cocina. a / b: kwargs de mama_bata."""
    F = Frame(gradient(PARED, _osc(PARED, 0.9)), cam)
    F.rect(-2000, -2000, 3000, FLOOR, fill=PARED)
    F.rect(-2000, FLOOR - 40, 3000, FLOOR, fill=_osc(PARED, 0.8))                                        # zócalo
    F.rect(-2000, FLOOR, 3000, 4000, fill=PISO)
    for j in range(8): F.line([(-2000, FLOOR + 60 + j * 80), (3000, FLOOR + 60 + j * 80)], _osc(PISO, 0.85), 4)
    # tu cuarto (izquierda)
    F.rect(40, 470, 500, FLOOR, fill=CUARTO)
    F.rect(70, 560, 200, 740, fill=(240, 200, 80), outline=(60, 60, 90), w=4)                           # póster
    F.circle((135, 630), 34, fill=(230, 80, 60))
    F.rect(40, 1180, 210, FLOOR, fill=(80, 160, 130)); F.rect(40, 1150, 210, 1200, fill=(240, 240, 250))   # tu cama
    F.rect(40, 1300, 500, FLOOR, fill=_osc(CUARTO, 0.82))                                                # piso del cuarto
    # la cocina (derecha)
    F.rect(580, 470, 1040, FLOOR, fill=COCINA)
    for i in range(12): F.line([(580 + i * 40, 470), (580 + i * 40, 1100)], _osc(COCINA, 0.92), 3)
    for j in range(16): F.line([(580, 470 + j * 40), (1040, 470 + j * 40)], _osc(COCINA, 0.92), 3)
    F.rect(620, 600, 760, 780, fill=(40, 50, 100), outline=MARCO, w=10)                                  # ventana de noche
    F.circle((720, 640), 18, fill=(250, 250, 220))
    F.rect(580, 1100, 1040, FLOOR, fill=(120, 170, 200)); F.rect(580, 1090, 1040, 1120, fill=(240, 240, 240))   # mueble
    F.rect(900, 640, 1040, FLOOR, fill=(236, 240, 244), outline=(150, 160, 170), w=4)                   # refri
    F.line([(900, 900), (1040, 900)], (150, 160, 170), 4); F.rect(915, 940, 925, 1040, fill=(150, 160, 170))
    F.circle((970, 560), 46, fill=(255, 255, 255), outline=(40, 40, 50), w=6)                           # reloj 3:00
    F.line([(970, 560), (970, 526)], (30, 30, 30), 5); F.line([(970, 560), (998, 560)], (30, 30, 30), 5)
    _toby(F, 960, FLOOR - 26, 1.0, t, toby_alza)
    # marcos de las puertas
    for x0, x1 in ((40, 500), (580, 1040)):
        F.rect(x0 - 22, 450, x1 + 22, 474, fill=MARCO)
        for x in (x0 - 22, x1): F.rect(x, 450, x + 22, FLOOR, fill=MARCO)
    _canela(F, 540, 250, 0.95)
    # charcos de luz bajo cada lámpara y las sombras (la pista)
    for (lx, _), on in zip(LAMPS, (1, 1)):
        F.ellipse((lx, FLOOR + 40), 230, 44, fill=_mix(PISO, (255, 226, 170), 0.45 * lamp))
    if a is not None and sombra_a: F.ellipse((pa[0], FLOOR + 30), 170, 28, fill=_osc(PISO, 0.45))
    if b is not None and sombra_b: F.ellipse((pb[0], FLOOR + 30), 170, 28, fill=_osc(PISO, 0.45))
    for lx, ly in LAMPS:                                                                                 # lámparas
        F.line([(lx, -400), (lx, ly - 40)], (60, 50, 44), 6)
        F.poly([(lx - 70, ly + 40), (lx + 70, ly + 40), (lx + 34, ly - 40), (lx - 34, ly - 40)], fill=(240, 236, 220), outline=(120, 110, 90), w=4)
        F.ellipse((lx, ly + 44), 40, 14, fill=_mix((120, 110, 90), (255, 250, 210), lamp))
    if a is not None: mama_bata(F, pa, r, t, lado=1, **a)
    if b is not None: mama_bata(F, pb, r, t, lado=-1, **b)
    return F

def luz_dos(img, F, amb=0.74, lamp=1.0):
    L_ = [(*_scr(F, lx, ly + 300), 1050 * F.z, 0.7 * lamp, CALIDO) for lx, ly in LAMPS]
    return _luces_multi(img, L_, amb=amb)

def letras(img, F, pa=PA, pb=PB, r=MR, s=1.0):
    ax, ay = _scr(F, pa[0] - r * 2.1, pa[1] - r * 0.2)
    bx, by = _scr(F, pb[0] + r * 2.1, pb[1] - r * 0.2)
    letra_ab(img, "A", max(70, ax), ay, s, AZUL_A); letra_ab(img, "B", min(1010, bx), by, s, ROJO_B)
    return img

def tarjeta_doble(t, D, fi, fondo, pregunta, anterior=None):
    """tarjeta final: el fondo (imagen) oscurecido, la pregunta arriba, A y B latiendo y 'COMENTA A O B'. Sin desvelar."""
    img = post(fondo, fi, dark=0.25, grain=6, glitch=0.2 if fi % 11 == 0 else 0.0)
    d = ImageDraw.Draw(img)
    p = ease_back(seg(t, 0.0, 0.3))
    d.rounded_rectangle((40, 150, 1040, 450), 34, fill=(0, 0, 0))
    for i, ln in enumerate(pregunta.split("\n")):
        txt = tr(ln); fs = 100
        while fs > 40 and d.textlength(txt, font=font(fs)) > 940: fs -= 4
        d.text((540, 230 + i * 130), txt, font=font(int(fs * p) + 1), fill=(255, 255, 255) if i == 0 else AMAR, anchor="mm",
               stroke_width=int(9 * p), stroke_fill=(0, 0, 0))
    for k, (L, x, col) in enumerate((("A", 270, AZUL_A), ("B", 810, ROJO_B))):
        s = ease_back(seg(t, 0.35 + 0.2 * k, 0.65 + 0.2 * k)) * (1 + 0.06 * math.sin(t * 7 + k * math.pi))
        letra_ab(img, L, x, 560, 1.5 * s, col)
    c = ease_back(seg(t, 1.0, 1.3)) * (1 + 0.04 * math.sin(t * 9))
    if c > 0:
        d.rounded_rectangle((90, 1500, 990, 1630), 34, fill=(0, 0, 0))
        d.text((540, 1565), tr("COMENTA A O B") + " ↓", font=font(int(82 * c) + 1), fill=AMAR, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        d.rounded_rectangle((250, 1670, 830, 1780), 30, fill=(230, 30, 50))
        d.text((540, 1725), tr("SÍGUEME PARA MÁS"), font=font(54), fill=(255, 255, 255), anchor="mm")
    if anterior:
        d.text((540, 1850), tr("EL ANTERIOR ERA:") + f" {anterior}", font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    return img

# ---------- escenas ----------
NORMAL = dict(sonrisa=0.6, ojos=0.35)
NOCHE_A = dict(brazos="abajo", **NORMAL)
NOCHE_B = dict(brazos="taza", **NORMAL)

def dos(t, D, fi):
    """primer fotograma: las dos mamás, iguales, en bata, cada una en su puerta, con A y B. Pista ya visible: A no
    tiene sombra bajo su lámpara; B sí (y Toby duerme a sus pies)"""
    k = ease(seg(t, 0, D))
    MIRA = dict(sonrisa=0.12, ojos=1.0, mira=(0.0, 0.25), ojos_vivos=False)
    F = pasillo_dos(t, dict(x=540, y=lerp(960, 940, k), z=lerp(1.0, 1.04, k)), a=dict(NOCHE_A, **MIRA), b=dict(NOCHE_B, **MIRA))
    img = luz_dos(F.finish(), F, amb=0.5)
    letras(img, F, s=ease_back(seg(t, 0.0, 0.25)) if t > 0.01 else 1.0)
    def ov(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((410, 1770, 670, 1880), 28, fill=(0, 0, 0))
        d.text((540, 1825), "3:00", font=font(84), fill=ROJO, anchor="mm")
        return im
    return img, dict(grain=4, overlay=ov, tint=((255, 0, 30), 0.05), flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def nombre(t, D, fi):
    """pista 1: B te dice '¡MIJO!' (como siempre); A, tu nombre completo"""
    k = ease(seg(t, 0, D))
    hb = 1.0 if 0.15 < t < D * 0.4 else 0.0; ha = 1.0 if D * 0.55 < t < D * 0.9 else 0.0
    F = pasillo_dos(t, dict(x=540, y=lerp(930, 900, k), z=lerp(1.05, 1.12, k)), a=dict(NOCHE_A, habla=ha, sonrisa=0.6, ojos=0.35),
                    b=dict(NOCHE_B, habla=hb, sonrisa=0.6, ojos=0.35))
    img = luz_dos(F.finish(), F)
    letras(img, F)
    pb_ = ease_back(seg(t, 0.15, 0.45)); pa_ = ease_back(seg(t, D * 0.55, D * 0.7))
    def ov(im):
        d = ImageDraw.Draw(im)
        ax, ay = _scr(F, PA[0], PA[1] - MR * 2.1); bx, by = _scr(F, PB[0], PB[1] - MR * 2.1)
        bocadillo(d, bx, by, tr("¡MIJO!"), pb_)
        bocadillo(d, ax, ay - 20, tr("¡JOSÉ MANUEL!"), pa_, col=(20, 20, 20), fs=58)
        return im
    return img, dict(grain=4, overlay=ov)

def sombra(t, D, fi):
    """pista 2: la cámara baja al piso; las dos bajo la lámpara… la luz parpadea: solo B tiene sombra"""
    k = ease(seg(t, 0, D * 0.6))
    fl = 1.0 if not (D * 0.45 < t < D * 0.5 or D * 0.58 < t < D * 0.62) else 0.55
    F = pasillo_dos(t, dict(x=540, y=lerp(960, 1160, k), z=lerp(1.0, 1.18, k)), a=NOCHE_A, b=NOCHE_B, lamp=fl)
    img = luz_dos(F.finish(), F, lamp=fl)
    letras(img, F)
    p = ease_back(seg(t, D * 0.35, D * 0.55))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 310), tr("MIRA EL PISO"), p, col=AMAR, fs=104)
        if p > 0.5:                                                                                       # flechas al piso
            for x in (PA[0], PB[0]):
                sx, sy = _scr(F, x, FLOOR + 30)
                yy = sy + 150 + 10 * math.sin(t * 8)
                d.polygon([(sx - 34, yy), (sx + 34, yy), (sx, yy - 50)], fill=AMAR, outline=(0, 0, 0))
        return im
    return img, dict(grain=4, overlay=ov)

def perro(t, D, fi):
    """pista 3: preguntas por el perro. B: '¡TOBY!' (Toby levanta la cabeza a sus pies); A: '¡CANELA!'…
    y la cámara sube a la foto de Canela con el moño negro"""
    k = ease(seg(t, D * 0.62, D * 0.92))
    hb = 1.0 if D * 0.18 < t < D * 0.36 else 0.0; ha = 1.0 if D * 0.4 < t < D * 0.6 else 0.0
    F = pasillo_dos(t, dict(x=540, y=lerp(960, 330, k), z=lerp(1.0, 2.1, k)), a=dict(NOCHE_A, habla=ha),
                    b=dict(NOCHE_B, habla=hb), toby_alza=seg(t, D * 0.15, D * 0.3))
    img = luz_dos(F.finish(), F)
    if k < 0.3: letras(img, F)
    pq = ease_back(seg(t, 0.05, 0.3)) * (1 - seg(t, D * 0.2, D * 0.3))
    pb_ = ease_back(seg(t, D * 0.18, D * 0.32)) * (1 - seg(t, D * 0.6, D * 0.66))
    pa_ = ease_back(seg(t, D * 0.4, D * 0.52)) * (1 - seg(t, D * 0.6, D * 0.66))
    pm = ease_back(seg(t, D * 0.85, D * 0.98))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 330), tr("¿CÓMO SE LLAMA EL PERRO?"), pq, col=(255, 255, 255), fs=70)
        ax, ay = _scr(F, PA[0], PA[1] - MR * 2.1); bx, by = _scr(F, PB[0], PB[1] - MR * 2.1)
        bocadillo(d, bx, by, tr("¡TOBY!"), pb_)
        bocadillo(d, ax, ay, tr("¡CANELA!"), pa_)
        _pop(d, (540, 1450), tr("CANELA MURIÓ"), pm, col=ROJO, fs=96)
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 0, 30), 0.04 * k))

def ven(t, D, fi):
    """el pico: las dos, a la vez, estiran la mano hacia ti y te dicen 'Ven conmigo'"""
    k = ease(seg(t, 0, D)); al = ease(seg(t, D * 0.1, D * 0.45))
    h = 1.0 if D * 0.5 < t < D * 0.85 else 0.0
    F = pasillo_dos(t, dict(x=540, y=lerp(940, 900, k), z=lerp(1.1, 1.24, k)),
                    a=dict(NOCHE_A, alcanza=al, habla=h, ojos=0.6, mira=(0.5, 0.4)),
                    b=dict(NOCHE_B, brazos="abajo", alcanza=al, habla=h, ojos=0.6, mira=(-0.5, 0.4)))
    img = luz_dos(F.finish(), F)
    letras(img, F)
    return img, dict(grain=5, tint=((255, 0, 30), 0.03 + 0.04 * k))

def luz(t, D, fi):
    """la luz parpadea; las dos dan un paso hacia ti (la cámara se acerca de golpe) con la misma sonrisa, cada vez más
    ancha. 'SOLO UNA ES MAMÁ'"""
    k = ease(seg(t, D * 0.45, D * 0.75))
    fl = 0.45 if (int(t * 9) % 4 == 0 and t > 0.4) else 1.0
    an = lerp(0.0, 0.55, seg(t, D * 0.4, D * 0.9))
    F = pasillo_dos(t, dict(x=540, y=lerp(900, 860, k), z=lerp(1.12, 1.5, k)),
                    a=dict(NOCHE_A, alcanza=1.0, ancha=an, ojos=0.75, mira=(0.3, 0.6)),
                    b=dict(NOCHE_B, brazos="abajo", alcanza=1.0, ancha=an, ojos=0.75, mira=(-0.3, 0.6)), lamp=fl)
    img = luz_dos(F.finish(), F, amb=0.74 if fl == 1.0 else 0.5, lamp=fl)
    letras(img, F)
    p = ease_back(seg(t, 0.1, 0.4))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 310), tr("SOLO UNA ES MAMÁ"), p, col=ROJO, fs=96)
        return im
    sh = 1.0 if abs(t - D * 0.5) < 0.08 else 0.0
    return img, dict(grain=6, overlay=ov, tint=((255, 0, 30), 0.05 + 0.06 * k), flash=((255, 255, 255), 0.25 * sh))

def _fondo_final(t):
    F = pasillo_dos(t, dict(x=540, y=870, z=1.12), a=dict(NOCHE_A, alcanza=1.0, ancha=0.35, ojos=0.75, mira=(0.3, 0.6)),
                    b=dict(NOCHE_B, brazos="abajo", alcanza=1.0, ancha=0.35, ojos=0.75, mira=(-0.3, 0.6)))
    return luz_dos(F.finish(), F)

def TARJETA(t, D, fi):
    import importlib, os
    g = importlib.import_module("guion" + os.environ.get("EP", "doble1"))
    return tarjeta_doble(t, D, fi, _fondo_final(t), g.ELECCION[0], getattr(g, "ANTERIOR", None))

def final(t, D, fi):
    return _fondo_final(t), dict(grain=6)

ESCENA_FN = dict(dos=dos, nombre=nombre, sombra=sombra, perro=perro, ven=ven, luz=luz, final=final)
PAUSA = dict(dos=0.2, nombre=0.2, sombra=0.25, perro=0.25, ven=0.25, luz=0.5, final=1.0)
