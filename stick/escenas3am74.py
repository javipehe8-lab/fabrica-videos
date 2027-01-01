"""Si oyes esto a las 3AM — 74: "El retrato del abuelo". El abuelo duerme en su sillón bajo su retrato de joven. A las tres
cruzas la sala por agua: los ojos del retrato te siguen y el retrato sonríe (ayer estaba serio). El abuelo, dormido, te
agarra la muñeca: "Esa no es mi cara". Le das la espalda y el vidrio cruje. Giro: en el retrato está ahora el abuelo
viejo, llorando y golpeando el vidrio… y en el sillón, con su suéter, te sonríe la cara de joven.
Piezas nuevas reutilizables: cara_ab2 (el abuelo de escenas3am49 con más estados: joven = pelo y bigote negros y traje;
duerme = ojos cerrados y ronca; ancha = sonrisa demasiado ancha; llora; sin brillo en los ojos; piel gris), sala_retrato
(sala de noche con el sillón a la izquierda y un retrato con marco dorado a la derecha; lo que hay dentro del cuadro se
dibuja aparte y queda recortado por el marco, con vidrio que se agrieta), zzz, mano_vidrio (palmas contra el vidrio)."""
import math
from PIL import Image, ImageDraw, ImageFilter
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am48 import cara_vc, GENTE
from escenas3am49 import GRISP
from escenas3am51 import _luces_multi
from escenas3am65 import _mano_abierta

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
FRIO = (170, 195, 255)
PIEL_AB = (238, 204, 180)
PIEL_J = (236, 196, 166)
CANAS = (240, 240, 244)
PELO_J = (34, 26, 22)
SUETER = (36, 96, 62)
TRAJE = (44, 46, 60)
GAFAS = (70, 54, 40)
ORO = (214, 170, 70)
SILLON = (128, 48, 50)
PARED = (70, 62, 88)
LAGRIMA = (150, 205, 255)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- el abuelo ----------
def cara_ab2(F, c, r, t, joven=False, traje=False, duerme=0.0, ancha=0.0, llora=0.0, susurra=0.0, mira=(0.0, 0.0),
             gris=0.0, vivos=True, miedo=0.0, cuerpo=True, serio=False):
    """el abuelo (gafas, nariz redonda, bigote). joven: pelo y bigote negros, sin arrugas; traje: saco oscuro, camisa y
    corbata (si no, suéter navideño); duerme: ojos cerrados y boca entreabierta; ancha: sonrisa demasiado ancha con
    todos los dientes; llora: cejas caídas, lágrimas y boca abierta; vivos=False: ojos sin brillo; serio: boca recta"""
    hx, hy = c
    piel = _mix(PIEL_J if joven else PIEL_AB, GRISP, gris)
    pelo = PELO_J if joven else CANAS
    if cuerpo:
        if traje:
            F.ellipse((hx, hy + r * 2.05), r * 1.75, r * 0.95, fill=_mix(TRAJE, (30, 30, 36), gris))
            F.poly([(hx - r * 0.5, hy + r * 1.2), (hx + r * 0.5, hy + r * 1.2), (hx, hy + r * 2.3)], fill=(236, 234, 228))   # camisa
            F.poly([(hx - r * 0.5, hy + r * 1.2), (hx - r * 0.15, hy + r * 2.4), (hx - r * 0.75, hy + r * 1.6)], fill=_osc(TRAJE, 0.75))  # solapas
            F.poly([(hx + r * 0.5, hy + r * 1.2), (hx + r * 0.15, hy + r * 2.4), (hx + r * 0.75, hy + r * 1.6)], fill=_osc(TRAJE, 0.75))
            F.poly([(hx - r * 0.1, hy + r * 1.3), (hx + r * 0.1, hy + r * 1.3), (hx + r * 0.13, hy + r * 2.2), (hx, hy + r * 2.35),
                    (hx - r * 0.13, hy + r * 2.2)], fill=_mix((150, 30, 40), (70, 60, 66), gris))                          # corbata
        else:
            sueter = _mix(SUETER, (40, 44, 52), gris * 0.7)
            F.ellipse((hx, hy + r * 2.05), r * 1.75, r * 0.95, fill=sueter)
            for k in range(-6, 7):
                x = hx + k * r * 0.26
                F.poly([(x, hy + r * 1.55), (x + r * 0.13, hy + r * 1.7), (x, hy + r * 1.85), (x - r * 0.13, hy + r * 1.7)],
                       fill=_mix((236, 236, 240), sueter, 0.2 + gris * 0.4))
            F.ellipse((hx, hy + r * 1.22), r * 0.5, r * 0.2, fill=_mix((170, 34, 44), (60, 60, 66), gris))
        F.rect(hx - r * 0.25, hy + r * 0.75, hx + r * 0.25, hy + r * 1.2, fill=_osc(piel, 0.88))                    # cuello
    for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.8, hy + r * 0.1), r * 0.15, r * 0.22, fill=_osc(piel, 0.92))    # orejas
    if joven: F.ellipse((hx, hy - r * 0.2), r * 0.86, r * 0.9, fill=pelo)                                    # pelo por detrás
    F.ellipse((hx, hy), r * 0.8, r * 0.97, fill=piel)                                                         # cara
    if joven:                                                                                                  # pelo peinado de lado
        F.d.chord([*F.P(hx - r * 0.84, hy - r * 1.1), *F.P(hx + r * 0.84, hy - r * 0.2)], 180, 360, fill=pelo)
        F.poly([(hx - r * 0.75, hy - r * 0.62), (hx - r * 0.2, hy - r * 0.86), (hx + r * 0.3, hy - r * 0.6), (hx + r * 0.8, hy - r * 0.62),
                (hx + r * 0.78, hy - r * 0.35), (hx + r * 0.3, hy - r * 0.55), (hx - r * 0.78, hy - r * 0.35)], fill=pelo)
        F.line([(hx - r * 0.35, hy - r * 0.98), (hx - r * 0.3, hy - r * 0.7)], _osc(piel, 0.9), r * 0.03)                   # la raya
    else:
        for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.74, hy - r * 0.2), r * 0.17, r * 0.36, fill=CANAS)           # canas a los lados
        for k in range(3): F.arc((hx, hy - r * 0.5 + k * r * 0.08), r * 0.38, 220, 320, _osc(piel, 0.78), r * 0.02)   # arrugas
    if gris > 0.3:                                                                                             # ojeras
        for s_ in (-1, 1): F.ellipse((hx + s_ * r * 0.32, hy + r * 0.16), r * 0.2, r * 0.1, fill=_osc(piel, 0.78))
    for s_ in (-1, 1):
        F.ellipse((hx + s_ * r * 0.5, hy + r * 0.38), r * 0.18, r * 0.11, fill=_mix(piel, (230, 100, 110), 0.5 * (1 - gris)))
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.04
        ceja = pelo if joven else CANAS
        if llora > 0.3 or miedo > 0.3:                                                                         # cejas de pena/miedo
            F.line([(ex - s_ * r * 0.18, ey - r * 0.3), (ex + s_ * r * 0.18, ey - r * 0.2)], ceja, r * 0.09)
        elif ancha > 0.3:                                                                                      # cejas arriba
            F.line([(ex - r * 0.18, ey - r * 0.3), (ex + r * 0.18, ey - r * 0.3)], ceja, r * 0.08)
        else:
            F.line([(ex - r * 0.18, ey - r * 0.2 - s_ * r * 0.01), (ex + r * 0.18, ey - r * 0.24 + s_ * r * 0.02)], ceja, r * 0.1)
        if duerme > 0.5:
            F.arc((ex, ey - r * 0.04), r * 0.13, 20, 160, _osc(piel, 0.45), r * 0.045)                          # ojo cerrado
        else:
            wy = r * (0.11 + 0.06 * ancha + 0.05 * miedo)
            F.ellipse((ex, ey), r * 0.15, wy, fill=_mix((250, 250, 248), (200, 204, 214), gris))
            px, py = ex + mira[0] * r * 0.07, ey + mira[1] * r * 0.04
            F.circle((px, py), r * (0.075 - 0.02 * miedo), fill=_mix((40, 30, 26), (10, 10, 12), gris))
            if vivos: F.circle((px - r * 0.025, py - r * 0.03), r * 0.022, fill=(255, 255, 255))
        F.circle((ex, ey), r * 0.25, outline=GAFAS, w=r * 0.04)                                               # gafas
        if llora > 0.05:
            L_ = r * (0.25 + 0.45 * llora) * (0.8 + 0.2 * math.sin(t * 3 + s_))
            F.line([(ex + s_ * r * 0.05, ey + r * 0.14), (ex + s_ * r * 0.09, ey + r * 0.14 + L_)], LAGRIMA, r * 0.05)
            F.circle((ex + s_ * r * 0.09, ey + r * 0.17 + L_), r * 0.045, fill=LAGRIMA)
    F.line([(hx - r * 0.07, hy + r * 0.04), (hx + r * 0.07, hy + r * 0.04)], GAFAS, r * 0.035)
    F.circle((hx, hy + r * 0.33), r * 0.14, fill=_mix((236, 140, 130), GRISP, gris))                          # nariz
    my = hy + r * 0.72
    if ancha > 0.05:                                                                                           # la sonrisa de más
        w_ = r * lerp(0.3, 0.72, ancha)
        top, bot = my - r * 0.12, my + r * (0.1 + 0.2 * ancha)
        F.d.chord([*F.P(hx - w_, top - (bot - top)), *F.P(hx + w_, bot)], 0, 180, fill=(50, 10, 18))
        F.d.chord([*F.P(hx - w_ * 0.9, top - (bot - top) * 0.2), *F.P(hx + w_ * 0.9, top + (bot - top) * 0.45)], 0, 180, fill=(238, 234, 222))
        F.d.chord([*F.P(hx - w_ * 0.7, bot - (bot - top) * 0.55), *F.P(hx + w_ * 0.7, bot - (bot - top) * 0.02)], 180, 360, fill=(226, 222, 208))
        n = int(8 + 8 * ancha)
        for k in range(1, n):
            x = hx - w_ * 0.9 + k * w_ * 1.8 / n
            F.line([(x, top), (x, top + (bot - top) * 0.3)], (150, 140, 130), r * 0.014)
        for s_ in (-1, 1): F.arc((hx + s_ * (w_ + r * 0.02), top), r * 0.1, 90 - s_ * 70, 90 + s_ * 70, _osc(piel, 0.6), r * 0.03)
    elif llora > 0.05:
        o = 0.6 + 0.4 * math.sin(t * 9)
        F.ellipse((hx, my + r * 0.02), r * 0.2, r * (0.08 + 0.1 * o * llora), fill=(80, 24, 32))
    elif susurra > 0.02:
        F.ellipse((hx, my), r * 0.14, r * (0.04 + 0.06 * (0.5 + 0.5 * math.sin(t * 14))), fill=(80, 28, 34))
    elif duerme > 0.5:
        F.ellipse((hx, my), r * 0.09, r * (0.05 + 0.02 * math.sin(t * 2.6)), fill=(80, 28, 34))
    elif serio:
        F.line([(hx - r * 0.2, my), (hx + r * 0.2, my)], (90, 40, 44), r * 0.045)
    else:
        F.arc((hx, my - r * 0.2), r * 0.22, 50, 130, _osc(piel, 0.55), r * 0.04)
    if ancha <= 0.05:                                                                                          # bigote
        for s_ in (-1, 1):
            F.ellipse((hx + s_ * r * 0.2, hy + r * 0.53), r * 0.27, r * 0.12, fill=pelo, outline=_osc(pelo, 0.85), w=r * 0.015)
    else:                                                                                                      # bigote estirado por la sonrisa
        for s_ in (-1, 1):
            F.ellipse((hx + s_ * r * 0.26, hy + r * 0.42), r * 0.26, r * 0.06, fill=pelo)

def zzz(d, x, y, t, k=1.0, s=1.0):
    if k <= 0: return
    for i in range(3):
        u = (t * 0.5 + i / 3) % 1.0
        a = int(255 * k * math.sin(math.pi * u))
        if a < 10: continue
        fs = int((40 + 30 * u) * s)
        d.text((x + 70 * u * s + 20 * math.sin(t * 2 + i), y - 220 * u * s), "Z", font=font(fs), fill=(255, 255, 255),
               anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))

# ---------- la sala ----------
AC, AR = (320, 1010), 185                  # el abuelo en el sillón
PX0, PY0, PX1, PY1 = 600, 560, 1045, 1260  # el retrato (por dentro del marco)
RC, RR = (822, 860), 150                   # la cara del retrato

def _sillon(F, t, dentro=None):
    # respaldo con orejas
    F.poly([(20, 760), (80, 660), (320, 620), (560, 660), (620, 760), (630, 1500), (10, 1500)], fill=SILLON, outline=_osc(SILLON, 0.6), w=6)
    F.line([(90, 720), (550, 720)], _osc(SILLON, 0.8), 8)
    for k in range(3):
        for j in range(3): F.circle((150 + k * 170, 820 + j * 180), 9, fill=_osc(SILLON, 0.6))                 # capitoné
    if dentro: dentro(F)
    F.rect(-20, 1500, 660, 1700, fill=_osc(SILLON, 0.9), outline=_osc(SILLON, 0.6), w=6)                      # asiento
    for s_ in (0, 1):                                                                                          # brazos
        x0 = -40 + s_ * 560
        F.rect(x0, 1260, x0 + 140, 1720, fill=_osc(SILLON, 1.08), outline=_osc(SILLON, 0.6), w=6)
        F.ellipse((x0 + 70, 1260), 80, 46, fill=_osc(SILLON, 1.15), outline=_osc(SILLON, 0.6), w=6)
    for s_ in (-1, 1): F.rect(320 + s_ * 300 - 14, 1700, 320 + s_ * 300 + 14, 1790, fill=(60, 36, 26))         # patas

def _manta(F):
    F.poly([(60, 1520), (590, 1520), (610, 1720), (40, 1720)], fill=(150, 120, 70))
    for k in range(5):
        F.line([(70 + k * 120, 1520), (60 + k * 125, 1720)], (110, 60, 50), 10)
    for k in range(3):
        F.line([(55, 1560 + k * 60), (600, 1560 + k * 60)], (110, 60, 50), 8)

def _abuelo_viejo(t, duerme=1.0, susurra=0.0):
    def f(F):
        cara_ab2(F, AC, AR, t, duerme=duerme, susurra=susurra)
        for s_ in (-1, 1):                                                                                     # manos en el regazo
            F.ellipse((AC[0] + s_ * 110, 1500), 62, 44, fill=PIEL_AB, outline=_osc(PIEL_AB, 0.7), w=3)
    return f

def _abuelo_joven(t, ancha=1.0, inclina=0.0, manos=1.0):
    """en el sillón: el cuerpo del abuelo (suéter, manta)… con la cara de joven del retrato"""
    def f(F):
        c = (AC[0] + 20 * inclina, AC[1] + 60 * inclina)
        cara_ab2(F, c, AR * (1 + 0.12 * inclina), t, joven=True, ancha=ancha, vivos=False, gris=0.45, mira=(0.3, 0.2))
        if manos > 0:                                                                                          # agarra los brazos del sillón
            for s_ in (-1, 1):
                x = AC[0] + s_ * 250
                F.ellipse((x, 1280), 70, 50, fill=_mix(PIEL_AB, GRISP, 0.6), outline=(50, 50, 56), w=3)
                for k in range(4):
                    F.line([(x - 45 + k * 30, 1290), (x - 48 + k * 30, 1350)], _mix(PIEL_AB, GRISP, 0.6), 18)
    return f

def _cuadro_joven(t, ancha=1.0, mira=(0.0, 0.0), serio=False, vivos=False, gris=0.25):
    def f(G):
        cara_ab2(G, RC, RR, t, joven=True, traje=True, ancha=0.0 if serio else ancha, serio=serio, vivos=vivos,
                 gris=0.0 if serio else gris, mira=mira)
    return f

def _cuadro_viejo(t, golpe=0.0):
    """dentro del retrato: el abuelo viejo, llorando, con las palmas contra el vidrio"""
    def f(G):
        cara_ab2(G, (RC[0], RC[1] + 30), RR, t, llora=1.0, miedo=1.0, mira=(0.0, 0.3))
        for s_ in (-1, 1):
            g = golpe * max(0.0, math.sin(t * 11 + s_)) * 18
            p = (RC[0] + s_ * RR * 1.2, RC[1] + RR * 0.9 - g)
            G.line([(RC[0] + s_ * RR * 1.1, RC[1] + RR * 2.5), p], _osc(SUETER, 0.9), RR * 0.42)
            _mano_abierta(G, p, RR * 1.0, PIEL_AB, ang=s_ * 12)
    return f

def _grietas(F, k, seed=4, c=None):
    if k <= 0: return
    cx, cy = c or (RC[0] + 60, RC[1] - 40)
    rnd = random.Random(seed)
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi); L = rnd.uniform(140, 380) * k
        pts = [(cx, cy)]
        x, y = cx, cy
        for j in range(4):
            a += rnd.uniform(-0.5, 0.5)
            x += math.cos(a) * L / 4; y += math.sin(a) * L / 4
            pts.append((clamp(x, PX0, PX1), clamp(y, PY0, PY1)))
        F.line(pts, (235, 240, 250), 5)
    F.circle((cx, cy), 14 * k, fill=(235, 240, 250))

def _cuadro(F, t, dentro=None, grieta=0.0, gcentro=None, sepia=0.0):
    """el retrato: pintura (recortada por el marco) + vidrio + marco dorado"""
    G = Frame(gradient((58, 70, 52), (22, 26, 22)), dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy))
    rnd = random.Random(9)
    for i in range(40):                                                                                        # pinceladas del fondo
        x, y = rnd.uniform(PX0, PX1), rnd.uniform(PY0, PY1)
        G.line([(x, y), (x + rnd.uniform(-60, 60), y + rnd.uniform(20, 80))], _mix((70, 84, 60), (30, 36, 28), rnd.random()), 14)
    if dentro: dentro(G)
    W_, H_ = F.img.size
    bx0, by0 = F.P(PX0, PY0); bx1, by1 = F.P(PX1, PY1)
    box = (int(max(0, bx0)), int(max(0, by0)), int(min(W_, bx1)), int(min(H_, by1)))
    if box[2] - box[0] > 8 and box[3] - box[1] > 8:
        crop = G.img.crop(box)
        if sepia > 0:
            gr = crop.convert("L").convert("RGB")
            tint = Image.new("RGB", crop.size, (190, 150, 100))
            crop = Image.blend(crop, Image.blend(gr, tint, 0.35), sepia)
        F.img.paste(crop, box[:2]); F.d = ImageDraw.Draw(F.img)
    F.line([(PX0 + 40, PY0 + 160), (PX0 + 160, PY0 + 40)], (220, 228, 236), 5)                                # brillo del vidrio
    F.line([(PX1 - 120, PY1 - 30), (PX1 - 30, PY1 - 120)], (220, 228, 236), 4)
    _grietas(F, grieta, c=gcentro)
    F.rect(PX0 - 38, PY0 - 38, PX1 + 38, PY1 + 38, outline=ORO, w=38)                                           # marco
    F.rect(PX0 - 48, PY0 - 48, PX1 + 48, PY1 + 48, outline=_osc(ORO, 0.6), w=8)
    F.rect(PX0 - 6, PY0 - 6, PX1 + 6, PY1 + 6, outline=_osc(ORO, 0.55), w=8)
    for (x, y) in ((PX0 - 19, PY0 - 19), (PX1 + 19, PY0 - 19), (PX0 - 19, PY1 + 19), (PX1 + 19, PY1 + 19)):
        F.circle((x, y), 26, fill=_osc(ORO, 1.15), outline=_osc(ORO, 0.6), w=4)
    F.rect((PX0 + PX1) / 2 - 80, PY1 + 52, (PX0 + PX1) / 2 + 80, PY1 + 92, fill=_osc(ORO, 0.9), outline=_osc(ORO, 0.55), w=3)   # placa

def sala_retrato(t, cam, sillon=None, cuadro=None, grieta=0.0, gcentro=None, sepia=0.0):
    F = Frame(gradient((60, 52, 78), (28, 24, 38)), cam)
    F.rect(-3000, -3000, 4000, 1400, fill=PARED)
    for x in range(-2000, 3000, 120): F.rect(x, -3000, x + 50, 1400, fill=_osc(PARED, 1.08))                   # papel rayado
    F.rect(-3000, 1400, 4000, 1770, fill=(78, 54, 44))                                                           # zócalo de madera
    F.line([(-3000, 1400), (4000, 1400)], (110, 80, 60), 14)
    for x in range(-2000, 3000, 260): F.rect(x + 30, 1450, x + 230, 1720, outline=(62, 42, 34), w=6)
    F.rect(-3000, 1770, 4000, 4000, fill=(92, 66, 50))
    for j in range(6): F.line([(-3000, 1800 + j * 90), (4000, 1800 + j * 90)], (76, 54, 42), 5)
    # la lámpara de pie, a la izquierda
    F.line([(-150, 1780), (-150, 760)], (60, 50, 44), 16)
    F.poly([(-260, 760), (-40, 760), (-90, 600), (-210, 600)], fill=(240, 214, 160))
    # la puerta de la cocina, al fondo a la derecha (se ve en los planos abiertos)
    F.rect(1180, 700, 1520, 1770, fill=(176, 160, 136)); F.rect(1210, 730, 1490, 1770, fill=(14, 12, 16))
    _sillon(F, t, sillon)
    _cuadro(F, t, cuadro, grieta, gcentro, sepia)
    return F

def luz(img, F, amb=0.42, lamp=1.0, cuadro=0.5, extra=()):
    L = [(*_scr(F, -150, 700), 1100 * F.z, 0.95 * lamp, CALIDO),
         (*_scr(F, *RC), 520 * F.z, cuadro, FRIO)]
    return _luces_multi(img, L + list(extra), amb=amb)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 UN RETRATO"), 200, 64, (255, 255, 255)), (tr("TE SIGUE…"), 280, 64, (255, 255, 255)),
                             (tr("NO LE DES"), 420, 120, (255, 40, 50)), (tr("LA ESPALDA"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ TE HABRÍAS GIRADO?")
    fs = 70
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _badge(d, p, txt="3:00", y=250):
    if p <= 0: return
    d.rounded_rectangle((540 - 150 * p, y - 50, 540 + 150 * p, y + 50), 26, fill=(0, 0, 0))
    if p > 0.6: d.text((540, y), txt, font=font(76), fill=ROJO, anchor="mm")

def _etq(d, txt, col, p, y=1180):
    if p <= 0: return
    f = font(int(96 * p) + 1); w = d.textlength(txt, font=f)
    d.rounded_rectangle((540 - w / 2 - 36, y - 70 * p, 540 + w / 2 + 36, y + 70 * p), 24, fill=(0, 0, 0))
    d.text((540, y), txt, font=f, fill=col, anchor="mm")

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: el abuelo dormido en el sillón (izquierda) y, encima a la derecha, su retrato de joven,
    despierto, con la sonrisa demasiado ancha"""
    k = ease(seg(t, 0, D))
    F = sala_retrato(t, dict(x=lerp(560, 575, k), y=lerp(990, 985, k), z=lerp(1.0, 1.06, k)),
                     sillon=_abuelo_viejo(t), cuadro=_cuadro_joven(t, mira=(lerp(0.0, -0.6, k), 0.2)))
    img = luz(F.finish(), F, amb=0.5, cuadro=0.6, extra=[(*_scr(F, *AC), 420 * F.z, 0.6, CALIDO)])
    zx, zy = _scr(F, AC[0] - 200, AC[1] - 190)
    def ov(im):
        zzz(ImageDraw.Draw(im), zx, zy, t); return im
    return img, dict(grain=6, overlay=ov, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def sigue(t, D, fi):
    """plano abierto, cruzas la sala (la cámara se desliza de izquierda a derecha): las pupilas del retrato te siguen"""
    k = ease(seg(t, 0, D))
    x = lerp(150, 1050, k)
    F = sala_retrato(t, dict(x=x, y=1080, z=0.74), sillon=_abuelo_viejo(t),
                     cuadro=_cuadro_joven(t, mira=(lerp(-1.0, 1.0, k), 0.3)))
    img = luz(F.finish(), F, amb=0.42, cuadro=0.6)
    p = ease_back(seg(t, 0.1, 0.4)); p2 = ease_back(seg(t, 2.4, 2.7))
    zx, zy = _scr(F, AC[0] - 200, AC[1] - 190)
    def ov(im):
        d = ImageDraw.Draw(im)
        _badge(d, p); zzz(d, zx, zy, t, s=0.8)
        _pop(d, (540, 1250), tr("TE SIGUE"), p2, col=AMAR, fs=110)
        return im
    return img, dict(grain=7, overlay=ov, dark=0.04)

def serio(t, D, fi):
    """"ayer": el retrato en sepia, el joven serio, boca recta. Corte a "hoy": la sonrisa de más"""
    cut = D * 0.86
    hoy = t >= cut
    k = ease(seg(t, 0, cut)) if not hoy else ease(seg(t, cut, D))
    z = lerp(1.35, 1.45, k) if not hoy else lerp(1.7, 1.8, k)
    F = sala_retrato(t, dict(x=RC[0], y=RC[1] + 120, z=z), sillon=_abuelo_viejo(t),
                     cuadro=_cuadro_joven(t, serio=not hoy, vivos=not hoy, mira=(0.0, 0.0) if not hoy else (-0.3, 0.3)),
                     sepia=0.0 if hoy else 0.8)
    img = luz(F.finish(), F, amb=0.5 if not hoy else 0.4, cuadro=0.7)
    def ov(im):
        _etq(ImageDraw.Draw(im), tr("HOY") if hoy else tr("AYER"), ROJO if hoy else (255, 255, 255), 1.0, y=1250)
        return im
    fx = dict(grain=8, overlay=ov)
    if hoy: fx.update(tint=((255, 0, 30), 0.08), flash=((255, 255, 255), 0.4 * (1 - seg(t, cut, cut + 0.12))), glitch=0.25 if t < cut + 0.08 else 0.0)
    else: fx.update(tint=((255, 190, 120), 0.08))
    return img, fx

def muneca(t, D, fi):
    """primer plano: el abuelo, dormido, te agarra la muñeca (tu brazo entra desde abajo a la derecha) y susurra"""
    k = ease(seg(t, 0, D)); ag = ease(seg(t, 0.9, 1.5)); hb = 1.0 if 2.8 < t < 4.8 else 0.0
    F = sala_retrato(t, dict(x=lerp(470, 480, k), y=lerp(1300, 1290, k), z=lerp(1.36, 1.46, k)),
                     sillon=_abuelo_viejo(t, susurra=hb), cuadro=_cuadro_joven(t, mira=(-1.0, 0.6)))
    piel_tu = GENTE["tu"]["piel"]
    pij = _osc(GENTE["tu"]["ropa"], 0.95)
    tir = 14 * ag * math.sin(t * 20) * (1 - seg(t, 1.5, 2.0))                  # tirón
    wx, wy = 560 + tir, 1420                                                     # tu muñeca
    F.line([(980, 1900), (wx + 90, wy + 40)], pij, 120)                          # la manga
    F.line([(wx + 90, wy + 40), (wx - 10, wy - 5)], piel_tu, 78)                 # antebrazo
    _mano_abierta(F, (wx - 70, wy - 30), 150, piel_tu, ang=-70)
    # la mano del abuelo: sube desde el regazo y se cierra sobre tu muñeca
    hx, hy = lerp(AC[0] + 110, wx + 40, ag), lerp(1500, wy + 10, ag)
    F.line([(AC[0] + 120, 1390), (hx - 50, hy + 40)], _osc(SUETER, 0.85), 80)
    F.ellipse((hx - 10, hy + 20), 66, 52, fill=PIEL_AB, outline=_osc(PIEL_AB, 0.6), w=4)
    for j in range(4):                                                           # dedos que rodean la muñeca
        x0 = hx - 40 + j * 30
        F.line([(x0, hy - 10), (x0 + 10, hy - 50 * ag), (x0 + 30, hy - 40 * ag)], _osc(PIEL_AB, 0.65), 30)
        F.line([(x0, hy - 10), (x0 + 10, hy - 50 * ag), (x0 + 30, hy - 40 * ag)], PIEL_AB, 22)
    F.line([(hx - 60, hy + 30), (hx - 20, hy + 60)], PIEL_AB, 26)
    img = luz(F.finish(), F, amb=0.44, extra=[(*_scr(F, *AC), 420 * F.z, 0.6, CALIDO), (*_scr(F, wx, wy), 300 * F.z, 0.4, CALIDO)])
    return img, dict(grain=8, dark=0.06, tint=((40, 80, 255), 0.03))

def espalda(t, D, fi):
    """le das la espalda al retrato: tu cara en primer plano, mirando hacia la cocina, y detrás el sillón y el retrato.
    "el vidrio cruje": se agrieta el vidrio del cuadro"""
    k = ease(seg(t, 0, D)); cr = ease(seg(t, 4.05, 4.35))
    z = 0.78
    cam = dict(x=lerp(560, 580, k), y=1020, z=z)
    F = sala_retrato(t, cam, sillon=_abuelo_viejo(t), cuadro=_cuadro_joven(t, mira=(0.6, 0.6)), grieta=cr)
    img = luz(F.finish(), F, amb=0.36, cuadro=0.5 + 0.3 * cr)
    img = img.filter(ImageFilter.GaussianBlur(3))
    # tú, en primer plano, de frente (de espaldas a la sala)
    G = Frame(img.resize((W * S, H * S), Image.BILINEAR), dict(x=540, y=960, z=1.0))
    mira = (lerp(0.0, -0.9, cr), 0.0)
    G.rect(300 - 430, 1500, 300 + 430, 2000, fill=_osc(GENTE["tu"]["ropa"], 0.8))
    cara_vc(G, (300, 1380), 250, t, "tu", ojos=1.0, miedo=lerp(0.4, 1.0, cr), tiembla=cr, mira=mira)
    img = _luces_multi(G.finish(), [(300, 1300, 700, 0.5, FRIO)], amb=0.7)
    return img, dict(grain=8, dark=0.06, glitch=0.2 if abs(t - 4.2) < 0.06 else 0.0)

def giro(t, D, fi):
    """te giras: latigazo al retrato… dentro ya no está el joven: el abuelo viejo, llorando, golpea el vidrio agrietado"""
    q = ease(seg(t, 0.15, 0.55))
    z = lerp(0.9, 1.5, q) + 0.04 * seg(t, 0.55, D)
    sh = 20 * max(0.0, 1 - abs(t - 0.4) / 0.3)
    golpe = seg(t, 3.0, 3.3)
    F = sala_retrato(t, dict(x=lerp(560, RC[0], q) + sh * noise(t * 40, 2) + 6 * golpe * math.sin(t * 22), y=lerp(1020, RC[1] + 150, q), z=z),
                     sillon=_abuelo_viejo(t), cuadro=_cuadro_viejo(t, golpe=golpe), grieta=1.0 + 0.25 * golpe)
    img = luz(F.finish(), F, amb=0.4, cuadro=0.8)
    return img, dict(grain=9, tint=((40, 80, 255), 0.05), flash=((255, 255, 255), 0.3 * max(0.0, 1 - abs(t - 0.45) / 0.15)),
                     glitch=0.3 if abs(t - 0.4) < 0.08 else 0.0)

GB = 2.05                       # "su cara de joven te sonríe"

def sillon(t, D, fi):
    """"y en el sillón…": la cámara baja despacio desde el cuadro hacia el sillón, a oscuras… y se enciende la lámpara:
    con el suéter y la manta del abuelo, la cara de joven, gris, con la sonrisa de más"""
    ap = seg(t, GB - 0.05, GB + 0.1)
    if t < GB:
        q = ease(seg(t, 0, GB))
        cam = dict(x=lerp(RC[0] - 100, AC[0] + 40, q), y=lerp(RC[1] + 200, AC[1] + 220, q), z=lerp(1.2, 1.1, q))
    else:
        q = ease(seg(t, GB, GB + 0.3))
        cam = dict(x=AC[0] + 40 + 10 * noise(t * 40, 3) * max(0.0, 1 - (t - GB) / 0.3), y=lerp(AC[1] + 220, AC[1] + 260, q),
                   z=lerp(1.1, 1.45, q) + 0.03 * (t - GB))
    quien = _abuelo_joven(t, ancha=ap, inclina=seg(t, GB, D)) if t >= GB else _abuelo_joven(t, ancha=0.0, manos=0.0)
    F = sala_retrato(t, cam, sillon=quien, cuadro=_cuadro_viejo(t, golpe=1.0), grieta=1.25)
    dark = t < GB
    img = luz(F.finish(), F, amb=0.18 if dark else 0.4, lamp=0.15 if dark else 1.0,
              extra=[] if dark else [(*_scr(F, *AC), 440 * F.z, 0.7, FRIO)])
    return img, dict(grain=9, tint=((255, 0, 30), 0.04 + 0.1 * ap), flash=((255, 255, 255), 0.35 * max(0.0, 1 - abs(t - GB - 0.03) / 0.12)),
                     glitch=0.3 if abs(t - GB - 0.02) < 0.06 else 0.0, dark=0.05)

def final(t, D, fi):
    """penumbra roja: el de la cara joven en el sillón y el abuelo viejo atrapado en el retrato. La regla"""
    F = sala_retrato(t, dict(x=560, y=1000, z=1.0), sillon=_abuelo_joven(t, inclina=1.0),
                     cuadro=_cuadro_viejo(t, golpe=1.0), grieta=1.25)
    img = luz(F.finish(), F, amb=0.4, extra=[(*_scr(F, *AC), 440 * F.z, 0.6, FRIO)])
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.14 if pp > 0 else 0.08), dark=0.15,
                     glitch=0.3 if pp > 0 and fi % 6 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, sigue=sigue, serio=serio, muneca=muneca, espalda=espalda, giro=giro, sillon=sillon, final=final)
PAUSA = dict(dos=0.2, sigue=0.2, serio=0.25, muneca=0.3, espalda=0.3, giro=0.3, sillon=0.6, final=1.0)
