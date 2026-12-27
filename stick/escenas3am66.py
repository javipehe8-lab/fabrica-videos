"""Si oyes esto a las 3AM — 66: "La abuela teje". La abuela siempre te enseñó que una aguja nunca se pasa en la mano:
se deja en la mesa (pista). Esta tarde se la llevaron al hospital y mamá te escribe: "La abuela se queda internada. No le
abras a nadie". A las tres cruje la mecedora de la sala y alguien tararea su canción: la abuela teje. Se le cae una
aguja y rueda hasta tus pies. Estira la mano: "Pásamela en la mano, mijo". Giro: tu abuela nunca la pediría en la
mano… y su cuello se sigue estirando hacia ti.
Piezas nuevas reutilizables: mecedora (mecedora de madera de frente, con balancines en perspectiva), abuela_mece (cara_ab
de la 61 sentada con camisón y chal: teje con dos agujas y una bufanda, levanta el dedo, estira el brazo con una mano
gris de dedos largos y la pulsera del hospital; cuello que se estira y cabeza que se acerca), sala_mece (la sala de
noche o de día: ventana con luna, lámpara de pie, reloj, cuadro, alfombra, mesita con la aguja y el ovillo; la mecedora
se mece), aguja_tejer, mano_larga, pies_pov (tus pies en calcetines vistos desde arriba)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi
from escenas3am55 import chal, notas
from escenas3am58 import cara_nino
from escenas3am61 import cara_ab, CAMISON, PIEL
from escenas3am64 import burbuja_msg

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 196, 130)
LUNA = (150, 180, 255)
MADERA = (112, 70, 42)
LANA = (70, 140, 156)              # la bufanda que teje (verde azulado)
PARED = (96, 74, 70)
PISO = (92, 62, 44)
METAL = (214, 220, 228)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

AC, AR = (540, 980), 190           # la abuela (centro de la cara con el cuello normal)
SEAT = AC[1] + AR * 3.3            # asiento de la mecedora
FLOOR = SEAT + 330                 # el suelo
LAMP = (930, 700)                  # pantalla de la lámpara de pie
MESA = (150, 1560)                 # la mesita, a la izquierda

def rock_off(t, k=1.0): return math.sin(t * 2.3) * 12 * k

# ---------- piezas ----------
def aguja_tejer(F, p0, p1, w=9, col=METAL):
    """aguja de tejer de p0 (bolita) a p1 (punta)"""
    F.line([p0, p1], _osc(col, 0.7), w * 1.3)
    F.line([p0, p1], col, w)
    F.circle(p0, w * 1.6, fill=(200, 60, 60), outline=(120, 30, 30), w=2)

def mano_larga(F, p, s, gris=1.0, abre=1.0, t=0.0, pulsera=True, ang=0.0, brazo=None):
    """mano gris con la palma hacia arriba y dedos largos de uñas oscuras, que se abren hacia ti. p = centro de la palma,
    s = tamaño, ang: giro en grados (0 = dedos hacia abajo/hacia ti). brazo = hombro del que sale el brazo"""
    piel = _mix(PIEL, GRISP, gris)
    x, y = p
    a0 = math.radians(ang)
    if brazo:
        F.line([brazo, (x - math.sin(a0) * s * 0.1, y - math.cos(a0) * s * 0.6)], _osc(CAMISON, 0.95), s * 0.62)
    if pulsera:                                                                                         # pulsera del hospital
        bx, by = x - math.sin(a0) * s * 0.05, y - math.cos(a0) * s * 0.55
        F.ellipse((bx, by), s * 0.34, s * 0.13, fill=(246, 246, 240), outline=(170, 170, 170), w=2)
        F.rect(bx - s * 0.09, by - s * 0.06, bx + s * 0.09, by + s * 0.06, fill=(90, 150, 220))
    F.ellipse((x, y), s * 0.42, s * 0.36, fill=piel, outline=_osc(piel, 0.65), w=s * 0.03)
    for j in range(4):
        aa = a0 + math.radians(-36 + j * 24)
        L = s * (1.25 + 0.2 * (j in (1, 2))) * lerp(0.55, 1.0, abre)
        cur = 0.15 * math.sin(t * 3 + j)                                                               # dedos que se mueven
        b = (x + math.sin(aa) * s * 0.3, y + math.cos(aa) * s * 0.25)
        m = (b[0] + math.sin(aa + cur) * L * 0.55, b[1] + math.cos(aa + cur) * L * 0.55)
        e = (m[0] + math.sin(aa + cur * 2 + 0.25 * (1 - abre)) * L * 0.45, m[1] + math.cos(aa + cur * 2) * L * 0.45)
        F.line([b, m, e], piel, s * 0.17)
        F.line([m, (m[0] + 1, m[1] + 1)], _osc(piel, 0.75), s * 0.05)                                  # nudillo
        F.circle(e, s * 0.075, fill=(60, 50, 54))                                                     # uña
    aa = a0 + math.radians(-80)
    F.line([(x - s * 0.25, y), (x + math.sin(aa) * s * 0.75, y + math.cos(aa) * s * 0.5)], piel, s * 0.14)

def mecedora(F, cx, sy, fl, col=MADERA):
    """mecedora de frente: respaldo alto con barrotes, brazos, asiento, patas y balancines en perspectiva"""
    oc = _osc(col, 0.7)
    for s_ in (-1, 1):                                                                                  # patas y balancines de atrás
        F.line([(cx + s_ * 250, sy), (cx + s_ * 250, fl - 90)], oc, 26)
        F.line([(cx + s_ * 360, fl - 10), (cx + s_ * 330, fl - 50), (cx + s_ * 290, fl - 80), (cx + s_ * 240, fl - 96)], oc, 22)
    F.rect(cx - 290, sy - 840, cx + 290, sy, fill=_osc(col, 0.55))                                     # hueco del respaldo
    for k in range(7):
        x = cx - 240 + k * 80
        F.line([(x, sy - 780), (x, sy - 10)], col, 22)
    for s_ in (-1, 1): F.rect(cx + s_ * 300 - 26, sy - 880, cx + s_ * 300 + 26, sy, fill=col, outline=oc, w=4)
    F.d.chord([*F.P(cx - 330, sy - 960), *F.P(cx + 330, sy - 760)], 180, 360, fill=col, outline=oc)    # copete
    F.rect(cx - 330, sy - 862, cx + 330, sy - 790, fill=col, outline=oc, w=4)
    for s_ in (-1, 1):                                                                                  # brazos
        F.rect(cx + s_ * 300 - 30, sy - 300, cx + s_ * 400, sy - 260, fill=col, outline=oc, w=4) if s_ > 0 else \
            F.rect(cx - 400, sy - 300, cx - 270, sy - 260, fill=col, outline=oc, w=4)
        F.line([(cx + s_ * 380, sy - 270), (cx + s_ * 360, sy + 30)], col, 24)
    F.poly([(cx - 310, sy - 20), (cx + 310, sy - 20), (cx + 360, sy + 60), (cx - 360, sy + 60)], fill=col, outline=oc, w=4)
    for s_ in (-1, 1):                                                                                  # patas delanteras y balancín
        F.line([(cx + s_ * 330, sy + 50), (cx + s_ * 345, fl - 20)], col, 28)
        F.line([(cx + s_ * 250, fl - 96), (cx + s_ * 300, fl - 50), (cx + s_ * 350, fl - 14), (cx + s_ * 400, fl + 4)], col, 26)

def abuela_mece(F, c, r, t, teje=1.0, cuello=0.0, acerca=0.0, lx=0.0, dedo=0.0, estira=0.0, mano_p=None, gris=0.0,
                ojos_vivos=True, ancha=0.0, sonrisa=0.0, habla=0.0, mira=(0.0, 0.0), agujas=2, pulsera=True):
    """la abuela sentada con camisón y chal. teje: mueve las dos agujas con la bufanda; cuello 0-1: el cuello se estira y
    la cabeza sube; acerca 0-1: la cabeza crece (se acerca a ti); dedo: levanta el índice ("nunca"); estira 0-1: estira el
    brazo derecho hacia mano_p con la mano gris; agujas: cuántas agujas tiene (2 o 1)"""
    hx, hy = c
    piel = _mix(PIEL, GRISP, gris)
    sy = hy + r * 3.3
    # piernas y falda
    F.poly([(hx - r * 1.5, sy - r * 0.2), (hx + r * 1.5, sy - r * 0.2), (hx + r * 1.25, sy + r * 1.55), (hx - r * 1.25, sy + r * 1.55)], fill=_osc(CAMISON, 0.85))
    for s_ in (-1, 1):
        F.ellipse((hx + s_ * r * 0.62, sy + r * 1.62), r * 0.45, r * 0.2, fill=(150, 60, 70))         # pantuflas
    F.ellipse((hx, sy), r * 1.62, r * 0.5, fill=CAMISON)                                              # regazo
    # torso
    F.ellipse((hx, hy + r * 2.05), r * 1.65, r * 0.95, fill=CAMISON)
    F.rect(hx - r * 1.55, hy + r * 2.05, hx + r * 1.55, sy, fill=CAMISON)
    for k in range(-4, 5): F.line([(hx + k * r * 0.34, hy + r * 2.6), (hx + k * r * 0.36, sy)], _osc(CAMISON, 0.82), r * 0.03)
    # cuello y cabeza
    rh = r * (1 + 1.3 * ease(acerca))
    hcx, hcy = hx + lx, hy - cuello * r * 1.7 + ease(acerca) * r * 0.9
    if cuello > 0.02 or acerca > 0.02:
        F.poly([(hx - r * 0.27, hy + r * 1.5), (hx + r * 0.27, hy + r * 1.5), (hcx + rh * 0.24, hcy + rh * 0.8), (hcx - rh * 0.24, hcy + rh * 0.8)],
               fill=_osc(piel, 0.88))
        n = 3 + int(cuello * 6)
        for k in range(n):                                                                              # arrugas del cuello
            q = (k + 0.5) / n
            yy = lerp(hy + r * 1.4, hcy + rh * 0.85, q); xx = lerp(hx, hcx, q); ww = lerp(r * 0.27, rh * 0.24, q)
            F.arc((xx, yy - ww * 0.4), ww * 0.8, 50, 130, _osc(piel, 0.72), r * 0.02)
    chal(F, c, r)
    # la bufanda y el ovillo
    if teje > 0 or agujas:
        sw = math.sin(t * 6) * r * 0.08 * teje
        lh = (hx - r * 0.55 + sw, hy + r * 2.45); rhd = (hx + r * 0.55 - sw, hy + r * 2.45)
        F.poly([(hx - r * 0.42, hy + r * 2.15), (hx + r * 0.42, hy + r * 2.15), (hx + r * 0.5, sy + r * 0.2), (hx - r * 0.38, sy + r * 0.25)],
               fill=LANA, outline=_osc(LANA, 0.7), w=r * 0.02)
        for j in range(7):
            yy = hy + r * (2.3 + j * 0.16)
            for i in range(-3, 4): F.arc((hx + i * r * 0.12, yy), r * 0.06, 20, 160, _osc(LANA, 0.75), r * 0.02)
        if estira < 0.5:
            if agujas >= 1: aguja_tejer(F, (lh[0] - r * 0.3, lh[1] + r * 0.25), (hx + r * 0.3, hy + r * 1.75 + sw * 0.5), w=r * 0.045)
            if agujas >= 2: aguja_tejer(F, (rhd[0] + r * 0.3, rhd[1] + r * 0.25), (hx - r * 0.3, hy + r * 1.75 - sw * 0.5), w=r * 0.045)
    # brazos
    for s_ in (-1, 1):
        sh = (hx + s_ * r * 1.35, hy + r * 1.85)
        if s_ > 0 and estira > 0.02:
            continue
        if s_ > 0 and dedo > 0.02:                                                                      # el índice levantado
            d_ = ease(dedo)
            hp = (hx + r * lerp(0.55, 1.05, d_), hy + r * lerp(2.45, 1.05, d_))
            F.line([sh, (hx + r * 1.75, hy + r * 2.8), hp], CAMISON, r * 0.34)
            F.ellipse(hp, r * 0.17, r * 0.2, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)
            F.line([(hp[0], hp[1] - r * 0.1), (hp[0] + r * 0.02, hp[1] - r * 0.5)], piel, r * 0.09)
            continue
        hp = (hx + s_ * r * 0.55 + (math.sin(t * 6) * r * 0.08 * teje) * -s_, hy + r * 2.45)
        F.line([sh, (hx + s_ * r * 1.75, hy + r * 2.9), hp], CAMISON, r * 0.34)
        F.ellipse(hp, r * 0.17, r * 0.2, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)
        if s_ < 0 and pulsera:
            F.ellipse((hp[0] - r * 0.12, hp[1] + r * 0.18), r * 0.17, r * 0.07, fill=(246, 246, 240))
    # la cara
    cara_ab(F, (hcx, hcy), rh, t, ancha=ancha, gris=gris, ojos_vivos=ojos_vivos, mira=mira, habla=habla, sonrisa=sonrisa, mono=True)
    if estira > 0.02 and mano_p:                                                                        # el brazo que se estira hacia ti
        e = ease(estira)
        sh = (hx + r * 1.35, hy + r * 1.85)
        p = (lerp(hx + r * 0.6, mano_p[0], e), lerp(hy + r * 2.5, mano_p[1], e))
        mano_larga(F, p, r * lerp(0.6, 1.2, e), gris=max(gris, 0.6), abre=e, t=t, brazo=sh, ang=168)

def sala_mece(t, cam, noche=1.0, rock=1.0, abu=None, mesa_aguja=False, ovillo=True, lamp=1.0, abuela=True):
    """la sala: pared, ventana con luna (o de día), lámpara de pie, reloj, cuadro, alfombra, mesita y la mecedora con
    la abuela (abu = kwargs de abuela_mece). La mecedora se mece (rock)"""
    F = Frame(gradient(_mix((214, 186, 150), (40, 30, 34), noche), _mix((170, 140, 110), (16, 12, 16), noche)), cam)
    pared = _mix((206, 170, 140), PARED, noche)
    F.rect(-2000, -2000, 3000, FLOOR - 120, fill=pared)
    for k in range(-30, 40): F.line([(k * 120, -2000), (k * 120, FLOOR - 120)], _osc(pared, 0.92), 10)
    F.rect(-2000, FLOOR - 160, 3000, FLOOR - 110, fill=_osc(pared, 0.7))                               # zoclo
    F.rect(-2000, FLOOR - 120, 3000, 4000, fill=_mix((150, 104, 70), PISO, noche))
    for k in range(-20, 30): F.line([(k * 150, FLOOR - 120), (k * 300 - 1500, 4000)], _osc(_mix((150, 104, 70), PISO, noche), 0.75), 6)
    F.ellipse((AC[0], FLOOR + 40), 640, 150, fill=_mix((170, 60, 60), (90, 34, 40), noche))           # alfombra
    F.ellipse((AC[0], FLOOR + 40), 560, 118, outline=_mix((230, 180, 90), (120, 90, 50), noche), w=8)
    # ventana
    F.rect(-60, 420, 230, 1120, fill=_mix((180, 220, 255), (14, 20, 46), noche), outline=(240, 236, 226) if noche < 0.5 else (70, 60, 60), w=22)
    F.line([(85, 420), (85, 1120)], (240, 236, 226) if noche < 0.5 else (70, 60, 60), 14)
    if noche > 0.5: F.circle((150, 560), 46, fill=(236, 240, 255))
    F.rect(-90, 380, 260, 440, fill=_mix((200, 80, 80), (110, 40, 50), noche))                         # cortina
    # cuadro y reloj
    F.rect(800, 330, 1010, 520, fill=(130, 100, 60), outline=(90, 60, 30), w=10)
    F.rect(820, 350, 990, 500, fill=_mix((150, 190, 160), (50, 60, 60), noche))
    F.circle((300, 300), 62, fill=(240, 234, 220), outline=(90, 60, 40), w=10)
    F.line([(300, 300), (300, 252)], (30, 30, 30), 7); F.line([(300, 300), (338, 300)], (30, 30, 30), 7)   # las 3
    # lámpara de pie
    F.line([(LAMP[0], LAMP[1] + 60), (LAMP[0], FLOOR - 60)], (60, 50, 40), 14)
    F.ellipse((LAMP[0], FLOOR - 60), 70, 18, fill=(60, 50, 40))
    F.poly([(LAMP[0] - 70, LAMP[1] - 70), (LAMP[0] + 70, LAMP[1] - 70), (LAMP[0] + 110, LAMP[1] + 60), (LAMP[0] - 110, LAMP[1] + 60)],
           fill=_mix((250, 230, 190), (255, 210, 150), noche * lamp) if lamp > 0.2 else (120, 110, 90))
    # mesita
    mx, my = MESA
    F.ellipse((mx, my), 130, 34, fill=(120, 80, 50), outline=(80, 50, 30), w=4)
    F.line([(mx, my + 20), (mx, FLOOR - 60)], (80, 50, 30), 16)
    if mesa_aguja: aguja_tejer(F, (mx - 90, my - 14), (mx + 80, my - 26), w=8)
    if ovillo:
        F.circle((mx + 30, my - 50), 40, fill=LANA, outline=_osc(LANA, 0.7), w=3)
        for k in range(3): F.arc((mx + 30, my - 50), 30 - k * 9, 200 + k * 30, 340 + k * 20, _osc(LANA, 0.75), 4)
    off = rock_off(t, rock)
    mecedora(F, AC[0], SEAT + off * 0.6, FLOOR)
    if abuela:
        kw = dict(abu or {})
        abuela_mece(F, (AC[0] + off * 0.3, AC[1] + off), AR, t, **kw)
    if ovillo:                                                                                          # el hilo del ovillo a la bufanda
        F.line([(mx + 50, my - 80), (330, my - 300), (AC[0] - 60, AC[1] + AR * 2.6 + off)], _osc(LANA, 1.1), 4)
    return F

def luz(img, F, amb=0.45, lamp=1.0, luna=1.0, extra=()):
    L = [(*_scr(F, *LAMP), 820 * F.z, 1.0 * lamp, CALIDO), (*_scr(F, AC[0], AC[1] + 200), 620 * F.z, 0.7 * lamp, CALIDO),
         (*_scr(F, 90, 760), 500 * F.z, 0.6 * luna, LUNA)]
    return _luces_multi(img, L + list(extra), amb=amb)

def pies_pov(F, t, x=540, y=1240, s=1.0, retro=0.0):
    """tus pies en calcetines vistos desde arriba, con las piernas del pijama; retro: se echan para atrás"""
    yy = y + retro * 120
    for s_ in (-1, 1):
        cx = x + s_ * 150 * s
        F.poly([(cx - 85 * s, yy + 140 * s), (cx + 85 * s, yy + 140 * s), (cx + 120 * s, 2200), (cx - 120 * s, 2200)], fill=(72, 98, 176))
        F.ellipse((cx, yy), 80 * s, 150 * s, fill=(226, 226, 232), outline=(150, 150, 160), w=4)
        F.ellipse((cx, yy - 95 * s), 62 * s, 50 * s, fill=(200, 200, 210))
        F.rect(cx - 82 * s, yy + 100 * s, cx + 82 * s, yy + 140 * s, fill=(180, 60, 70))

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 LA ABUELA"), 200, 64, (255, 255, 255)), (tr("TE PIDE LA AGUJA…"), 280, 64, (255, 255, 255)),
                             (tr("NO SE LA"), 420, 110, (255, 40, 50)), (tr("PASES"), 560, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ SE LA HABRÍAS PASADO?")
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

def _marco_puerta(img, k=1.0):
    """oscurece los bordes: lo ves desde la puerta del pasillo"""
    w, h = img.size
    a = np.asarray(img, np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :, None]; yy = np.arange(h, dtype=np.float32)[:, None, None]
    m = np.clip(np.minimum(np.minimum((xx - 150) / 60, (930 - xx) / 60), (yy - 170) / 60), 0, 1)
    a = a * (1 - k * 0.88 * (1 - m))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------- escenas ----------
NOCHE_ABU = dict(cuello=0.6, gris=0.3, ojos_vivos=False, sonrisa=1.0)

def teje(t, D, fi):
    """primer fotograma: la abuela teje en la mecedora, cara grande y cálida bajo la lámpara… con el cuello demasiado
    largo, los ojos sin brillo y la pulsera del hospital"""
    k = ease(seg(t, 0, D))
    F = sala_mece(t, dict(x=540, y=lerp(1060, 1040, k), z=lerp(1.12, 1.2, k)), abu=dict(NOCHE_ABU, mira=(0.0, 0.3)))
    img = luz(F.finish(), F, amb=0.5)
    return img, dict(grain=6, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def ensena(t, D, fi):
    """el recuerdo, de día: la abuela normal deja la aguja en la mesita y levanta el dedo: nunca en la mano"""
    k = ease(seg(t, 0, D)); dd = seg(t, D * 0.15, D * 0.35)
    F = sala_mece(t, dict(x=lerp(470, 480, k), y=lerp(1180, 1160, k), z=lerp(0.86, 0.92, k)), noche=0.0, rock=0.4,
                  abu=dict(teje=0.0, dedo=dd, sonrisa=1.0, mira=(0.3, 0.2), agujas=1), mesa_aguja=True)
    img = _luces_multi(F.finish(), [(*_scr(F, 540, 700), 1200, 1.0, CALIDO)], amb=0.8)
    p1 = ease_back(seg(t, 0.0, 0.3)); p2 = ease_back(seg(t, D * 0.35, D * 0.5))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 230), tr("LA ABUELA SIEMPRE DICE"), p1, col=(255, 255, 255), fs=62)
        _pop(d, (540, 340), tr("NUNCA EN LA MANO"), p2, col=AMAR, fs=96)
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 170, 90), 0.08))

def audio(t, D, fi):
    """tú en la cama, a oscuras, iluminado por el celular: mamá escribe desde el hospital. Por la rendija de la puerta,
    al fondo, la luz cálida de la sala"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((30, 30, 50), (10, 10, 18)), dict(x=540, y=lerp(1000, 990, k), z=lerp(1.0, 1.06, k)))
    F.rect(-2000, -2000, 3000, 4000, fill=(34, 32, 50))
    F.rect(760, 560, 1000, 1500, fill=(22, 20, 30)); F.rect(760, 560, 790, 1500, fill=(255, 190, 120))   # la puerta entornada
    F.rect(-2000, 1360, 3000, 4000, fill=(60, 70, 120))                                                 # la cobija
    for k_ in range(-6, 8): F.line([(k_ * 160, 1360), (k_ * 160 + 60, 2200)], (50, 58, 104), 8)
    cara_nino(F, (500, 1000), 220, t, miedo=0.55, mira=(0.3, 0.6), luz=1.0)
    img = _luces_multi(F.finish(), [(*_scr(F, 500, 1150), 640 * F.z, 1.0, (170, 200, 255)), (*_scr(F, 775, 1000), 300 * F.z, 0.7, CALIDO)], amb=0.45)
    p = seg(t, 0.15, 0.55)
    def ov(im):
        d = ImageDraw.Draw(im)
        burbuja_msg(d, p, tr("Mamá · Hospital"), tr("La abuela se queda internada. No le abras a nadie."), y=420)
        return im
    return img, dict(grain=7, overlay=ov)

def mece(t, D, fi):
    """desde la puerta del pasillo: en la sala cruje la mecedora y alguien tararea: la abuela teje a oscuras"""
    k = ease(seg(t, 0, D))
    F = sala_mece(t, dict(x=540, y=lerp(1180, 1140, k), z=lerp(0.64, 0.74, k)), rock=1.3, lamp=0.7,
                  abu=dict(NOCHE_ABU, cuello=0.6, mira=(0.0, 0.4)))
    img = luz(F.finish(), F, amb=0.3, lamp=0.7)
    img = _marco_puerta(img)
    hx, hy = _scr(F, AC[0] + 60, AC[1] - 380)
    def ov(im):
        notas(ImageDraw.Draw(im), hx, hy, t, k=0.9, col=(255, 230, 190), s=1.0, n=3)
        return im
    return img, dict(grain=8, overlay=ov, dark=0.04)

def aguja(t, D, fi):
    """el suelo: se le cae una aguja, rueda por las tablas hasta tus pies; arriba, el balancín se mece y la sombra de la
    abuela, con el cuello larguísimo, se estira sobre el piso"""
    r_ = ease_out(seg(t, D * 0.1, D * 0.7))
    F = Frame(gradient((60, 40, 30), (30, 20, 16)), dict(x=540, y=960, z=1.0))
    F.rect(-2000, -2000, 3000, 4000, fill=(84, 56, 40))
    for k in range(-8, 12): F.line([(k * 130, -200), (k * 150 - 150, 2200)], (64, 42, 30), 8)        # tablas
    for k in range(6): F.line([(-200, 300 + k * 330), (1300, 300 + k * 330 + 40)], (70, 46, 32), 4)
    off = rock_off(t, 1.3)
    F.line([(-80, 150 + off), (300, 210 + off), (700, 200 + off), (1160, 120 + off)], (70, 42, 26), 40)   # el balancín
    sh = Image.new("L", F.img.size, 0); dsh = ImageDraw.Draw(sh)                                       # la sombra de la abuela
    pts = [(260, -50), (820, -50), (700, 260), (610, 300), (590, 720), (680, 800), (650, 950), (470, 960), (430, 800), (510, 720), (530, 300), (380, 260)]
    dsh.polygon([F.P(x, y + off * 0.5) for x, y in pts], fill=150)
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(10 * S))
    F.img.paste((10, 6, 6), (0, 0), sh.point(lambda v: min(255, int(v * 1.5)))); F.d = ImageDraw.Draw(F.img)
    x0, y0 = lerp(380, 470, r_), lerp(330, 1000, r_)                                                    # la aguja rodando
    aguja_tejer(F, (x0 - 120, y0 + 10), (x0 + 130, y0 - 14), w=10)
    F.line([(x0 + 130, y0 - 14), (x0 + 300, y0 - 300), (760, -60)], LANA, 5)                           # el hilo, hacia la mecedora
    pies_pov(F, t, y=1300)
    img = _luces_multi(F.finish(), [(540, 500, 900, 1.0, CALIDO), (*_scr(F, x0, y0), 420, 0.9, CALIDO), (540, 1300, 500, 0.5, CALIDO)], amb=0.35)
    return img, dict(grain=8, dark=0.05)

def pide(t, D, fi):
    """la abuela se inclina y estira la mano gris de dedos largos, con la pulsera del hospital: 'Pásamela en la mano'"""
    k = ease(seg(t, 0, D)); e = seg(t, 0.2, 1.6)
    hab = 1.0 if 1.75 < t < 5.25 else 0.0
    F = sala_mece(t, dict(x=560, y=lerp(1120, 1100, k), z=lerp(1.0, 1.12, k)), rock=0.5,
                  abu=dict(NOCHE_ABU, cuello=0.75, gris=0.4, teje=0.0, agujas=1, estira=e, mano_p=(780, 1300), habla=hab,
                           sonrisa=0.0 if hab else 1.0, mira=(0.0, 0.5)))
    img = luz(F.finish(), F, amb=0.42)
    return img, dict(grain=8, tint=((255, 0, 30), 0.04 * e), dark=0.05)

def giro(t, D, fi):
    """giro: 'tu abuela nunca la pediría en la mano…' y su cuello se sigue estirando: la cabeza sube y se acerca, la
    sonrisa se estira, la piel se pone gris"""
    tc = 3.35                                                         # "…y su cuello se sigue estirando"
    c = ease(seg(t, tc, D * 0.95))
    push = ease(seg(t, tc, D))
    F = sala_mece(t, dict(x=540 + noise(t * 30, 3) * 12 * c, y=lerp(1080, 900, push) + noise(t * 30, 7) * 12 * c, z=lerp(1.05, 1.35, push)), rock=0.6 + c,
                  abu=dict(cuello=0.75 + 0.5 * c, acerca=c, lx=-40 * c, gris=0.4 + 0.3 * c, ojos_vivos=False, ancha=0.3 + 0.7 * c,
                           teje=0.0, agujas=1, estira=1.0, mano_p=(780, 1300), mira=(0.0, 0.3)))
    img = luz(F.finish(), F, amb=0.42 - 0.08 * c)
    hit = max(0.0, 1 - abs(t - (tc + 0.05)) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.1 * c), flash=((255, 255, 255), 0.3 * hit),
                     glitch=0.3 if abs(t - (tc + 0.05)) < 0.07 else 0.0)

def final(t, D, fi):
    """penumbra roja: la cabeza de la abuela, en lo alto del cuello, sonriendo de más. La regla"""
    F = sala_mece(t, dict(x=540, y=900, z=0.95), rock=1.5,
                  abu=dict(cuello=0.4, acerca=1.0, lx=-20, gris=0.7, ojos_vivos=False, ancha=1.0, teje=0.0, agujas=1,
                           estira=1.0, mano_p=(780, 1300)))
    img = luz(F.finish(), F, amb=0.38)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.12, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(teje=teje, ensena=ensena, audio=audio, mece=mece, aguja=aguja, pide=pide, giro=giro, final=final)
PAUSA = dict(teje=0.2, ensena=0.2, audio=0.2, mece=0.25, aguja=0.25, pide=0.3, giro=0.5, final=1.0)
