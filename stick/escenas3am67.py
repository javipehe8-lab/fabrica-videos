"""Si oyes esto a las 3AM — 67: "Papá ronca". Papá siempre te dice: "Mientras estés en tu cama, nada puede tocarte"
(pista). A las tres te despiertan sus ronquidos, al otro lado del pasillo. El colchón se hunde: papá está sentado al pie
de tu cama, sin parpadear, con una sonrisa que no deja de crecer. Estira la mano gris, pero no te toca. "Bájate de la
cama, mijo". Giro: sin pensar, bajas un pie… su mano helada te agarra el tobillo. Y papá sigue roncando en su cuarto.
Piezas nuevas reutilizables: cuarto_pov (tu cuarto visto desde tu almohada: la cobija con tus pies, el piecero, la
ventana con luna y la puerta abierta al pasillo con el cuarto de papá iluminado y papá dormido al fondo; alguien
sentado al pie de tu cama, con hundimiento del colchón), papa_pie (papá en pijama sentado: sonrisa que se estira, ojos
en blanco, brazo gris que se estira hacia ti o hacia el suelo), piso_cama (el costado de la cama y el piso de madera:
tu pie que baja y una mano gris que lo agarra)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am50 import PIEL_T, GRISP
from escenas3am51 import papa_cara, _luces_multi, _sombra, zetas, PIJAMA
from escenas3am66 import mano_larga

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
LUNA = (150, 180, 255)
PARED = (60, 62, 100)
MADERA = (104, 66, 42)
COBIJA = (70, 112, 150)
PIJ_TU = (72, 98, 176)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

PC, PR = (360, 930), 200           # papá sentado al pie de tu cama (centro de la cara)
DOOR = (690, 520, 1010, 1260)      # la puerta de tu cuarto, abierta al pasillo
PDOOR = (770, 650, 950, 1120)      # enfrente: la puerta del cuarto de papá, iluminada
PD, PDR = (840, 930), 40           # papá dormido en su cama, al fondo
WIN = (70, 540, 430, 1000)         # la ventana con la luna (detrás de papá)
FOOT = 1250                        # el piecero (la parte de la cama más lejos de ti)

def papa_pie(F, c, r, t, gris=0.0, ancha=0.0, sonrisa=0.5, blancos=0.0, habla=0.0, vivos=True, brazo=0.0,
             abajo=0.0, rim=None, mira=(0.0, 0.0), tiembla=0.0):
    """papá en pijama de rayas sentado (el torso baja hasta la cobija). brazo 0-1: estira la mano gris hacia ti
    (se queda flotando sobre tus pies); abajo 0-1: el brazo baja por el costado de la cama, hacia el suelo"""
    hx, hy = c
    pj = _mix(PIJAMA, (60, 66, 80), gris * 0.5)
    F.rect(hx - r * 1.55, hy + r * 2.0, hx + r * 1.55, hy + r * 3.6, fill=pj)                          # el torso, sentado
    for k in range(-5, 6):
        F.line([(hx + k * r * 0.3, hy + r * 2.0), (hx + k * r * 0.32, hy + r * 3.6)], _osc(pj, 0.72), r * 0.06)
    papa_cara(F, c, r, t, ropa="pijama", sonrisa=sonrisa, ancha=ancha, gris=gris, habla=habla, rim=rim, mira=mira,
              ojos_vivos=vivos)
    piel = _mix(PIEL_T, GRISP, gris)
    if blancos > 0.02:
        w = _mix(piel, (255, 255, 255), blancos)
        for s_ in (-1, 1):
            F.ellipse((hx + s_ * r * 0.32, hy + r * 0.02), r * 0.19, r * 0.15, fill=w, outline=_mix(piel, (20, 10, 12), blancos), w=r * 0.025)
    if brazo > 0.02:                                                                                   # la mano hacia tus pies
        b = ease(brazo)
        sh = (hx + r * 1.2, hy + r * 1.9)
        dx = noise(t * 30, 5) * r * 0.04 * tiembla
        hnd = (lerp(sh[0] + r * 0.2, hx + r * 1.4, b) + dx, lerp(sh[1] + r * 0.9, hy + r * 3.2, b))
        F.line([sh, hnd], (24, 26, 40), r * 0.5); F.line([sh, hnd], pj, r * 0.42)
        mano_larga(F, (hnd[0], hnd[1] + r * 0.25), r * 0.55 * lerp(0.7, 1.15, b), gris=1.0, abre=0.6 + 0.4 * b, t=t, pulsera=False, ang=lerp(40, 5, b))
    if abajo > 0.02:                                                                                   # el brazo baja al suelo
        b = ease(abajo)
        sh = (hx - r * 1.25, hy + r * 1.9)
        hnd = (lerp(sh[0] - r * 0.1, -60, b), lerp(sh[1] + r * 0.8, 1700, b))
        F.line([sh, hnd], (24, 26, 40), r * 0.5); F.line([sh, hnd], pj, r * 0.42)

def cuarto_pov(t, cam, papa=None, pc=PC, pr=PR, hunde=0.0, zzz_luz=1.0, luz_cuarto=0.0, pies_k=0.0):
    """tu cuarto desde la almohada. papa: kwargs de papa_pie (None = nadie al pie de la cama); hunde 0-1: el colchón se
    hunde donde se sienta; luz_cuarto 0-1: la lámpara de tu cuarto encendida (de noche, temprano); zzz_luz: la luz del
    cuarto de papá, al fondo; pies_k: uno de tus pies se sale de la cobija por el costado"""
    F = Frame(gradient((40, 40, 70), (14, 14, 26)), cam)
    P = _mix(PARED, (150, 130, 120), luz_cuarto * 0.5)
    F.rect(-2000, -2000, 3000, 1400, fill=P)
    for i in range(-10, 20):                                                                           # papel tapiz de rayas finas
        x = i * 110
        F.line([(x, -2000), (x, 1400)], _osc(P, 1.12), 8)
    # la ventana con la luna
    x0, y0, x1, y1 = WIN
    F.rect(x0, y0, x1, y1, fill=_mix((40, 54, 100), (120, 150, 210), luz_cuarto * 0.3))
    F.circle((x0 + 250, y0 + 120), 50, fill=(240, 244, 255))
    for k in range(18):
        F.circle(((x0 + 30 + k * 67) % (x1 - x0) + x0, y0 + 40 + (k * 53) % (y1 - y0 - 80)), 3, fill=(220, 226, 255))
    F.rect(x0 - 16, y0 - 16, x1 + 16, y1 + 16, outline=(40, 30, 30), w=18)
    F.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], (40, 30, 30), 12); F.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], (40, 30, 30), 12)
    # la puerta abierta: el pasillo y, enfrente, el cuarto de papá
    d0, e0, d1, e1 = DOOR
    F.rect(d0, e0, d1, e1, fill=(18, 16, 24))
    a0, b0, a1, b1 = PDOOR
    lu = zzz_luz
    F.rect(a0, b0, a1, b1, fill=_mix((20, 18, 24), (236, 198, 146), lu))
    F.rect(a0, b0 + 330, a1, b1, fill=_mix((14, 12, 18), (150, 108, 76), lu))
    F.rect(a0 + 20, 880, a1 - 10, 960, fill=_mix((20, 16, 16), (110, 66, 44), lu))                    # cabecera
    F.rect(a0, 960, a1, 1060, fill=_mix((16, 18, 30), (80, 96, 150), lu))
    F.ellipse((PD[0], PD[1] + 40), 56, 22, fill=_mix((30, 30, 34), (236, 236, 244), lu))
    papa_cara(F, PD, PDR, t, ropa="pijama", dormido=True, sonrisa=0.0)
    F.rect(a0, 990, a1, 1060, fill=_mix((16, 18, 30), (96, 112, 170), lu)); F.line([(a0, 992), (a1, 992)], _mix((30, 30, 40), (140, 156, 210), lu), 6)
    F.circle((a1 - 30, b0 + 90), 18, fill=_mix((40, 36, 30), (255, 236, 180), lu))
    for r_ in ((a0 - 14, b0 - 14, a0, b1), (a1, b0 - 14, a1 + 14, b1), (a0 - 14, b0 - 14, a1 + 14, b0)): F.rect(*r_, fill=(50, 30, 20))
    F.rect(d0, 1120, d1, e1, fill=(30, 24, 26))                                                       # piso del pasillo
    F.poly([(d0, e0), (d0 - 110, e0 - 40), (d0 - 110, e1 + 40), (d0, e1)], fill=_osc(MADERA, 0.8), outline=(40, 24, 14), w=4)   # la hoja
    for r_ in ((d0 - 22, e0 - 22, d0, e1), (d1, e0 - 22, d1 + 22, e1), (d0 - 22, e0 - 22, d1 + 22, e0)): F.rect(*r_, fill=(70, 44, 28))
    # el piecero
    F.rect(110, FOOT - 120, 970, FOOT + 40, fill=MADERA, outline=(50, 30, 20), w=6)
    F.rect(140, FOOT - 95, 940, FOOT - 80, fill=_osc(MADERA, 1.3))
    for xx in (110, 970): F.rect(xx - 26, FOOT - 190, xx + 26, FOOT + 60, fill=_osc(MADERA, 0.85), outline=(50, 30, 20), w=5); F.circle((xx, FOOT - 200), 30, fill=_osc(MADERA, 1.1), outline=(50, 30, 20), w=5)
    # el colchón (de lejos a cerca) y el hundimiento
    cob = _mix(COBIJA, (150, 150, 170), luz_cuarto * 0.25)
    F.poly([(130, FOOT + 30), (950, FOOT + 30), (1400, 2200), (-320, 2200)], fill=cob)
    F.line([(130, FOOT + 30), (950, FOOT + 30)], _osc(cob, 1.3), 10)
    if hunde > 0.02:
        h = ease(hunde)
        F.ellipse((pc[0], pc[1] + pr * 3.5), pr * 2.2 * h, pr * 0.55 * h, fill=_osc(cob, 0.62))
        for k in (-1, 1):
            F.line([(pc[0] + k * pr * 0.6, pc[1] + pr * 3.1), (pc[0] + k * pr * 1.9, pc[1] + pr * 4.4)], _osc(cob, 0.78), 10 * h)
    if papa is not None:
        kw = dict(papa)
        papa_pie(F, pc, pr, t, **{k: v for k, v in kw.items() if k not in ("brazo", "tiembla")})
    # tus piernas bajo la cobija (la cobija de delante tapa la cintura de papá)
    F.poly([(-320, 2200), (60, pc[1] + pr * 3.75), (1020, pc[1] + pr * 3.75), (1400, 2200)], fill=cob)
    for xx in (420, 650):                                                                              # tus pies, dos bultos
        F.ellipse((xx, 1690), 110, 70, fill=_osc(cob, 1.12), outline=_osc(cob, 0.8), w=5)
        F.line([(xx, 1760), (xx + (xx - 540) * 0.7, 2200)], _osc(cob, 0.85), 8)
    for k in range(-4, 5): F.line([(540 + k * 80, 1780), (540 + k * 200, 2200)], _osc(cob, 0.88), 5)
    F.line([(60, pc[1] + pr * 3.75), (1020, pc[1] + pr * 3.75)], _osc(cob, 1.25), 9)
    if pies_k > 0.02:                                                                                  # tu pie se sale por el costado
        q = ease(pies_k)
        fx, fy = lerp(150, -40, q), lerp(1820, 1900, q)
        F.poly([(fx + 60, fy - 40), (fx + 260, fy - 60), (fx + 260, fy + 70), (fx + 60, fy + 60)], fill=PIJ_TU)
        F.ellipse((fx, fy), 80, 60, fill=(226, 226, 232), outline=(150, 150, 160), w=4)
    if papa is not None and papa.get("brazo", 0) > 0.02:                                               # su mano, delante de todo
        _brazo(F, pc, pr, t, papa)
    return F

def _brazo(F, c, r, t, papa):
    """la mano gris que se estira sobre tus pies (se dibuja encima de la cobija)"""
    hx, hy = c; b = ease(papa["brazo"]); gris = papa.get("gris", 0.0)
    pj = _mix(PIJAMA, (60, 66, 80), gris * 0.5)
    sh = (hx + r * 1.2, hy + r * 2.1)
    dx = noise(t * 30, 5) * r * 0.06 * papa.get("tiembla", 0.0)
    hnd = (lerp(sh[0] + r * 0.1, 560, b) + dx, lerp(sh[1] + r * 0.6, 1580, b))
    F.line([sh, hnd], (24, 26, 40), r * 0.62); F.line([sh, hnd], pj, r * 0.54)
    for k in range(3):
        q = 0.3 + k * 0.22
        F.line([(lerp(sh[0], hnd[0], q) - r * 0.15, lerp(sh[1], hnd[1], q) - r * 0.12), (lerp(sh[0], hnd[0], q) + r * 0.15, lerp(sh[1], hnd[1], q) + r * 0.12)], _osc(pj, 0.72), r * 0.05)
    mano_larga(F, (hnd[0] + dx * 0.5, hnd[1] + r * 0.2), r * 0.85 * lerp(0.75, 1.1, b), gris=1.0, abre=0.5 + 0.5 * b, t=t, pulsera=False, ang=lerp(-20, 15, b))

def luz(img, F, amb=0.5, luna=1.0, zzz=1.0, cara=1.0, lampara=0.0, pc=PC, pr=PR):
    L_ = [(*_scr(F, WIN[0] + 250, WIN[1] + 120), 520 * F.z, 0.9 * luna, LUNA),
          (*_scr(F, PD[0], PD[1]), 300 * F.z, 0.9 * zzz, CALIDO),
          (*_scr(F, pc[0], pc[1] + pr * 0.4), pr * 2.2 * F.z, cara, (200, 210, 255)),
          (*_scr(F, 1000, 1700), 1100 * F.z, lampara, CALIDO)]
    return _luces_multi(img, L_, amb=amb)

def piso_cama(t, cam, pie=0.0, agarra=0.0):
    """el costado de tu cama y el piso de madera, desde arriba: tu pie en calcetín baja (pie 0-1) y una mano gris de
    dedos largos sale desde el pie de la cama y lo agarra (agarra 0-1)"""
    F = Frame(gradient((30, 22, 20), (12, 9, 8)), cam)
    F.rect(-2000, 700, 3000, 4000, fill=(78, 52, 36))                                                   # el piso
    for j in range(0, 16):
        y = 780 + j * 120
        F.line([(-2000, y), (3000, y)], (50, 32, 22), 6)
        for i in range(-6, 12):
            x = i * 360 + (j % 2) * 180
            F.line([(x, y), (x, y + 120)], (50, 32, 22), 5)
    F.rect(-2000, -2000, 3000, 640, fill=COBIJA)                                                        # el costado de tu cama
    for i in range(-10, 20): F.line([(i * 120, -400), (i * 120 + 10, 640)], _osc(COBIJA, 0.85), 5)
    F.line([(-2000, 640), (3000, 640)], _osc(COBIJA, 0.7), 10)
    F.rect(-2000, 650, 3000, 790, fill=(14, 12, 16))                                                    # la sombra negra debajo de la cama
    p = ease(pie)
    fx, fy = 560, lerp(560, 1120, p)                                                                   # el tobillo
    F.poly([(fx - 70, -600), (fx + 70, -600), (fx + 70, fy - 70), (fx - 70, fy - 70)], fill=PIJ_TU)    # la pierna del pijama
    for k in range(3): F.line([(fx - 70 + k * 50, -600), (fx - 70 + k * 50, fy - 70)], _osc(PIJ_TU, 0.85), 6)
    F.rect(fx - 74, fy - 90, fx + 74, fy - 60, fill=(180, 60, 70))
    F.rect(fx - 62, fy - 64, fx + 62, fy + 30, fill=(226, 226, 232))                                    # el calcetín, de perfil
    F.ellipse((fx - 120, fy + 32), 170, 62, fill=(226, 226, 232), outline=(150, 150, 160), w=4)
    F.ellipse((fx + 30, fy + 10), 62, 58, fill=(226, 226, 232))
    F.ellipse((fx - 240, fy + 36), 50, 44, fill=(206, 206, 214))
    if agarra > 0.02:
        a = ease(min(1.0, agarra * 1.3))
        sh = (1500, 300)                                                                               # el brazo viene de arriba a la derecha
        hnd = (lerp(1300, fx + 90, a), lerp(500, fy - 30, a))
        F.line([sh, hnd], (24, 26, 40), 150); F.line([sh, hnd], PIJAMA, 130)
        for k in range(4):
            q = 0.25 + k * 0.18
            mx, my = lerp(sh[0], hnd[0], q), lerp(sh[1], hnd[1], q)
            F.line([(mx - 30, my - 50), (mx + 30, my + 50)], _osc(PIJAMA, 0.72), 12)
        mano_larga(F, hnd, 150, gris=1.0, abre=lerp(1.0, 0.2, ease(seg(agarra, 0.75, 1.0))), t=t, pulsera=False, ang=-120)
    return F

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 PAPÁ"), 200, 64, (255, 255, 255)), (tr("RONCA Y TE MIRA…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE"), 420, 120, (255, 40, 50)), (tr("LEVANTES"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ TE HABRÍAS LEVANTADO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _badge(d, p, txt="3:00", y=290):
    if p <= 0: return
    d.rounded_rectangle((540 - 150 * p, y - 50, 540 + 150 * p, y + 50), 26, fill=(0, 0, 0))
    if p > 0.6: d.text((540, y), txt, font=font(76), fill=ROJO, anchor="mm")

FALSO = dict(gris=0.65, ancha=1.0, sonrisa=1.0, vivos=False, rim=None)

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: papá sentado al pie de tu cama, grande, gris, con la sonrisa demasiado ancha y recortado por la
    luna; al fondo, por la puerta abierta, papá dormido en su cuarto, roncando (ZZZ)"""
    k = ease(seg(t, 0, D))
    F = cuarto_pov(t, dict(x=lerp(560, 565, k), y=lerp(950, 945, k), z=lerp(1.14, 1.2, k)), papa=FALSO, hunde=1.0)
    img = luz(F.finish(), F, amb=0.6)
    zx, zy = _scr(F, PD[0] + 30, PD[1] - 60)
    def ov(im):
        zetas(ImageDraw.Draw(im), zx, zy, t, 1.0, fs=70)
        return im
    return img, dict(grain=6, overlay=ov, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def promesa(t, D, fi):
    """el recuerdo: de noche temprano, la lámpara encendida; papá, normal y cariñoso, sentado al pie de tu cama"""
    k = ease(seg(t, 0, D))
    F = cuarto_pov(t, dict(x=lerp(480, 460, k), y=lerp(1120, 1100, k), z=lerp(1.25, 1.35, k)),
                   papa=dict(sonrisa=0.7, mira=(0.0, 0.1)), hunde=1.0, luz_cuarto=1.0, zzz_luz=0.0)
    img = luz(F.finish(), F, amb=0.72, luna=0.4, zzz=0.0, lampara=1.0, cara=0.6)
    p1 = ease_back(seg(t, 0.05, 0.35)); p2 = ease_back(seg(t, D * 0.45, D * 0.6))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 290), "10:00 PM", p1, col=AMAR, fs=96)
        _pop(d, (540, 1250), tr("EN TU CAMA"), p2, col=(255, 255, 255), fs=84)
        _pop(d, (540, 1360), tr("NADA TE TOCA"), p2, col=(160, 220, 255), fs=84)
        return im
    return img, dict(grain=5, overlay=ov)

def ronca(t, D, fi):
    """3:00, a oscuras: el pie de tu cama vacío; la cámara se acerca a la puerta: papá ronca en su cuarto, enfrente"""
    k = ease(seg(t, 0, D))
    F = cuarto_pov(t, dict(x=lerp(560, 830, k), y=lerp(1050, 930, k), z=lerp(1.0, 2.0, k)), papa=None)
    img = luz(F.finish(), F, amb=0.42, cara=0.0)
    zx, zy = _scr(F, PD[0] + 30, PD[1] - 60)
    p = ease_back(seg(t, 0.05, 0.35))
    def ov(im):
        d = ImageDraw.Draw(im)
        _badge(d, p)
        zetas(d, zx, zy, t, 1.0, fs=int(lerp(70, 120, k)))
        return im
    return img, dict(grain=7, overlay=ov)

def hunde(t, D, fi):
    """el colchón se hunde al pie de la cama; de la oscuridad aparece papá, sentado, mirándote"""
    k = ease(seg(t, 0, D))
    h = seg(t, D * 0.1, D * 0.4); ap = ease(seg(t, D * 0.4, D * 0.85))
    cam = dict(x=lerp(500, 460, k), y=lerp(1180, 1120, k), z=lerp(1.15, 1.3, k))
    F0 = cuarto_pov(t, cam, papa=None, hunde=h)
    img0 = luz(F0.finish(), F0, amb=0.42, cara=0.0)
    if ap > 0.01:
        F1 = cuarto_pov(t, cam, papa=dict(gris=0.4, ancha=0.3, sonrisa=0.8, vivos=False, rim=None), hunde=h)
        img1 = luz(F1.finish(), F1, amb=0.42, cara=0.8)
        img0 = Image.blend(img0, img1, ap)
    zx, zy = _scr(F0, PD[0] + 30, PD[1] - 60)
    def ov(im):
        zetas(ImageDraw.Draw(im), zx, zy, t, 1.0, fs=70)
        return im
    return img0, dict(grain=8, overlay=ov, dark=0.12 * (1 - ap))

def mira(t, D, fi):
    """de cerca: papá no parpadea; la sonrisa se le estira más y más; la piel se apaga"""
    k = ease(seg(t, 0, D)); sm = seg(t, D * 0.25, D * 0.95)
    F = cuarto_pov(t, dict(x=PC[0] + 10, y=lerp(1060, 1040, k), z=lerp(1.9, 2.25, k)),
                   papa=dict(gris=lerp(0.4, 0.6, sm), ancha=lerp(0.3, 1.0, sm), sonrisa=1.0, vivos=False, rim=None), hunde=1.0)
    img = luz(F.finish(), F, amb=0.5, cara=1.0)
    p = ease_back(seg(t, D * 0.18, D * 0.32))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 300), tr("NO PARPADEA"), p, col=(160, 200, 255), fs=96)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.03 + 0.04 * sm))

def pide(t, D, fi):
    """papá estira la mano gris de dedos largos sobre tus pies… y se queda flotando, temblando, sin tocarte"""
    k = ease(seg(t, 0, D)); b = seg(t, 0.1, D * 0.45)
    F = cuarto_pov(t, dict(x=lerp(500, 520, k), y=lerp(1330, 1360, k), z=lerp(1.1, 1.18, k)),
                   papa=dict(FALSO, brazo=b, tiembla=1.0, habla=1.0 if t > D * 0.45 else 0.0), hunde=1.0)
    img = luz(F.finish(), F, amb=0.5, cara=1.0)
    return img, dict(grain=8, tint=((255, 0, 30), 0.04 + 0.03 * k))

GRAB = 0.42                         # fracción del giro en la que la mano agarra el pie
def giro(t, D, fi):
    """giro: tu pie en calcetín baja al piso… y la mano gris lo agarra. Corte: papá, con los ojos en blanco y el brazo
    hacia el suelo; al fondo, papá sigue dormido, roncando"""
    tg = D * GRAB
    if t < tg + D * 0.16:
        pie = seg(t, D * 0.04, tg - D * 0.04); ag = seg(t, tg - 0.08, tg + 0.12)
        sh = 14 * max(0.0, 1 - abs(t - tg - 0.06) / 0.25)
        F = piso_cama(t, dict(x=540 + sh * noise(t * 40, 2), y=lerp(900, 960, pie), z=lerp(1.0, 1.15, seg(t, 0, tg))), pie=pie, agarra=ag)
        img = _luces_multi(F.finish(), [(*_scr(F, 470, 900), 700, 0.9, LUNA)], amb=0.5)
        fl = 0.35 * max(0.0, 1 - abs(t - tg - 0.05) / 0.12)
        return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.1 * ag), flash=((255, 255, 255), fl),
                         glitch=0.3 if abs(t - tg - 0.04) < 0.05 else 0.0)
    q = seg(t, tg + D * 0.16, D)
    F = cuarto_pov(t, dict(x=lerp(560, 640, ease(q)), y=lerp(1000, 960, ease(q)), z=lerp(1.0, 1.25, ease(q))),
                   papa=dict(gris=0.7, ancha=1.0, sonrisa=1.0, vivos=False, blancos=1.0, abajo=1.0, rim=None), hunde=1.0, pies_k=1.0)
    img = luz(F.finish(), F, amb=0.5, cara=1.0, zzz=1.2)
    zx, zy = _scr(F, PD[0] + 30, PD[1] - 60)
    def ov(im):
        zetas(ImageDraw.Draw(im), zx, zy, t, 1.0, fs=int(lerp(80, 110, q)))
        return im
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.1))

def final(t, D, fi):
    """papá al pie de tu cama, gris, ojos en blanco, la sonrisa enorme; al fondo papá ronca. La regla"""
    F = cuarto_pov(t, dict(x=540, y=860, z=1.0), papa=dict(gris=0.7, ancha=1.0, sonrisa=1.0, vivos=False, blancos=1.0, rim=None), hunde=1.0)
    img = luz(F.finish(), F, amb=0.45, cara=1.0)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.12, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, promesa=promesa, ronca=ronca, hunde=hunde, mira=mira, pide=pide, giro=giro, final=final)
PAUSA = dict(dos=0.2, promesa=0.2, ronca=0.2, hunde=0.25, mira=0.25, pide=0.3, giro=0.6, final=1.0)
