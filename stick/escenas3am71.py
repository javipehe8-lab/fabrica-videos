"""Si oyes esto a las 3AM — 71: "La sombra de mamá en tu cama". Mamá te da las buenas noches desde la puerta, con la luz
del pasillo detrás; nunca entra: "cierra los ojos y apago la luz" (pista). A las tres su sombra, en la pared, tiene los
brazos demasiado largos y ya está sobre tu cama, subiéndote la cobija; mamá sigue en la puerta. Unos dedos largos bajan a
tu cara: "Cierra los ojitos, mijo". Mamá apaga la luz del pasillo… Giro: sin luz no hay sombra, pero la de mamá sigue en
tu cama, sonriendo.
Piezas nuevas reutilizables: cuarto_puerta (cuarto de niño visto de frente: cama a la izquierda con tú acostado, la
puerta a la derecha con la luz del pasillo, que se puede apagar, y la pared donde cae la sombra), mama_puerta (mamá de
pie en la puerta, con la mano en el interruptor), sombra_larga (sombra de busto con brazos larguísimos que acaban en
manos de dedos largos sobre un punto dado), tu_cama (tú acostado, la cobija hasta donde se diga)."""
import math
from PIL import Image, ImageDraw
from motor import *
import escenas3am69 as m69
from escenas3am40 import _pop, _mix
from escenas3am48 import cara_vc, GENTE
from escenas3am51 import _luces_multi
from escenas3am69 import sombra_cab, _badge

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 130)
FRIO = (140, 170, 255)
PARED = (150, 170, 200)            # pared del cuarto, azul claro
SOMB = (22, 20, 34)
PISO = (110, 80, 60)
COBIJA = (230, 150, 60)
SABANA = (236, 236, 240)
MARCO = (236, 232, 222)
PASILLO = (255, 226, 150)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

MC, MR = (835, 735), 112           # la cabeza de mamá en la puerta
SC, SR = (330, 700), 140           # la cabeza de su sombra en la pared
YC, YR = (175, 1150), 88           # tu cabeza en la almohada
DX0, DX1, DY0 = 650, 1020, 330     # la puerta (hueco)
SUELO = 1480
COLCHON = 1245
SWITCH = (615, 1010)
MANOS = ((150, 1330), (430, 1350))  # adonde llegan las manos de la sombra (sobre la cobija)

# ---------- piezas ----------
def sombra_larga(F, c, r, t, largo=1.0, manos=MANOS, col=SOMB, dedos=1.0, **kw):
    """la sombra de mamá en la pared (sombra_cab) con brazos que se estiran (largo 0 = cuelgan normales, 1 = llegan a
    'manos'), con un codo y dedos larguísimos"""
    hx, hy = c
    sombra_cab(F, c, r, t, col=col, cuerpo=6.5, **kw)
    for s_, hnd in zip((-1, 1), manos):
        sh = (hx + s_ * r * 1.5, hy + r * 2.0)
        rest = (hx + s_ * r * 1.75, hy + r * 4.2)
        h = (lerp(rest[0], hnd[0], ease(largo)), lerp(rest[1], hnd[1], ease(largo)))
        el = (lerp(sh[0], h[0], 0.5) + s_ * r * (0.5 + 0.9 * largo), lerp(sh[1], h[1], 0.45))
        F.line([sh, el, h], col, r * lerp(0.4, 0.3, largo))
        F.ellipse(h, r * 0.3, r * 0.22, fill=col)
        n = lerp(0.45, 1.25, largo * dedos)                                                       # dedos que crecen
        for k in range(-2, 3):
            an = math.atan2(h[1] - el[1], h[0] - el[0]) + k * 0.28 + 0.12 * math.sin(t * 3 + k)
            F.line([h, (h[0] + math.cos(an) * r * n, h[1] + math.sin(an) * r * n)], col, r * 0.075)

def mama_puerta(F, t, apaga=0.0, sonrisa=0.5, noche=0.0, ojos=1.0):
    """mamá de pie en la puerta, de frente, sonriendo; apaga 0-1: sube la mano izquierda al interruptor"""
    hx, hy = MC; r = MR
    g = GENTE["mama"]; ropa = _mix(g["ropa"], (18, 24, 48), noche * 0.6); piel = _mix(g["piel"], (18, 24, 48), noche * 0.4)
    F.poly([(hx - r * 1.2, hy + r * 1.85), (hx + r * 1.2, hy + r * 1.85), (hx + r * 1.65, SUELO - 40), (hx - r * 1.65, SUELO - 40)], fill=ropa)
    for s_ in (-1, 1): F.rect(hx + s_ * r * 0.6 - r * 0.2, SUELO - 50, hx + s_ * r * 0.6 + r * 0.2, SUELO, fill=_osc(piel, 0.85))
    F.line([(hx + r * 1.3, hy + r * 2.1), (hx + r * 1.55, hy + r * 4.4)], ropa, r * 0.4)            # brazo derecho, colgando
    F.circle((hx + r * 1.58, hy + r * 4.5), r * 0.24, fill=piel)
    a = ease(apaga)
    hnd = (lerp(hx - r * 1.5, SWITCH[0] + 10, a), lerp(hy + r * 4.4, SWITCH[1], a))
    el = (lerp(hx - r * 1.6, hx - r * 1.9, a), lerp(hy + r * 3.3, hy + r * 3.0, a))
    F.line([(hx - r * 1.3, hy + r * 2.1), el, hnd], ropa, r * 0.4)
    F.circle(hnd, r * 0.24, fill=piel)
    cara_vc(F, MC, r, t, "mama", ojos=ojos, sonrisa=sonrisa, noche=noche)

def tu_cama(F, t, cobija=0.0, miedo=0.3, ojos=1.0, noche=0.0, tiembla=0.0):
    """la almohada, tú acostado y la cobija: cobija 0 = a la altura del pecho, 1 = hasta el cuello"""
    hx, hy = YC; r = YR
    F.ellipse((hx + 10, hy + r * 0.5), r * 1.75, r * 0.95, fill=_mix(SABANA, (40, 50, 80), noche * 0.5))   # almohada
    cara_vc(F, YC, r, t, "tu", ojos=ojos, miedo=miedo, noche=noche, tiembla=tiembla)
    top = lerp(hy + r * 1.55, hy + r * 0.95, ease(cobija))
    cob = _mix(COBIJA, (30, 30, 60), noche * 0.55)
    F.poly([(hx - r * 1.6, top + 30), (hx - r * 0.4, top - 10), (hx + r * 1.2, top), (690, top + 20), (700, 1540), (-80, 1540)], fill=cob)
    F.line([(hx - r * 1.6, top + 30), (hx - r * 0.4, top - 10), (hx + r * 1.2, top), (690, top + 20)], _mix(SABANA, (40, 50, 80), noche * 0.5), 22)
    for k in range(4): F.line([(60 + k * 150, top + 60), (40 + k * 160, 1530)], _osc(cob, 0.85), 6)

def cuarto_puerta(t, cam, sombra=None, luz_on=1.0, mama=None, cama=None, sombra_tapa=True, sc=SC, sr=SR):
    """el cuarto: pared con estrellas, la puerta a la derecha (el pasillo encendido luz_on 0-1), la cama a la izquierda.
    sombra: kwargs de sombra_larga (las manos van encima de la cobija); mama: kwargs de mama_puerta; cama: de tu_cama"""
    noche = 1 - luz_on
    F = Frame(gradient((40, 40, 60), (16, 16, 26)), cam)
    pared = _mix(PARED, (34, 42, 70), 0.55 * noche)
    F.rect(-2000, -2000, 3000, SUELO, fill=pared)
    rnd = random.Random(5)
    for i in range(26):                                                                            # papel tapiz de estrellas
        x, y = rnd.uniform(-300, 1400), rnd.uniform(-200, 1450)
        if DX0 - 60 < x < DX1 + 60: continue
        F.circle((x, y), 9, fill=_osc(pared, 1.12))
    F.rect(-2000, SUELO, 3000, 4000, fill=_mix(PISO, (24, 24, 40), 0.5 * noche))
    # la puerta: marco y el pasillo
    F.rect(DX0 - 40, DY0 - 40, DX1 + 40, SUELO, fill=_mix(MARCO, (50, 56, 80), 0.6 * noche))
    hall = _mix((30, 30, 44), PASILLO, luz_on)
    F.rect(DX0, DY0, DX1, SUELO, fill=hall)
    F.rect(DX0, DY0, DX0 + 26, SUELO, fill=_mix((40, 40, 54), (200, 170, 110), luz_on))             # la hoja abierta, de canto
    F.rect(SWITCH[0] - 22, SWITCH[1] - 34, SWITCH[0] + 22, SWITCH[1] + 34, fill=_mix(MARCO, (60, 64, 84), 0.6 * noche), outline=(120, 116, 110), w=3)
    F.rect(SWITCH[0] - 7, SWITCH[1] - 16 + (14 if luz_on < 0.5 else 0), SWITCH[0] + 7, SWITCH[1] + 2 + (14 if luz_on < 0.5 else 0), fill=(200, 196, 186))
    if sombra is not None: sombra_larga(F, sc, sr, t, **sombra)
    # la cama: cabecera, colchón
    F.rect(-120, 1020, 60, 1560, fill=_mix((140, 90, 60), (40, 34, 50), 0.5 * noche), outline=(80, 50, 34), w=6)
    F.rect(-120, COLCHON, 720, 1560, fill=_mix(SABANA, (40, 50, 80), 0.5 * noche))
    if mama is not None: mama_puerta(F, t, noche=noche * 0.9, **mama)
    tu_cama(F, t, noche=noche, **(cama or {}))
    if sombra is not None and sombra_tapa:                                                         # sus manos, encima de la cobija
        s2 = dict(sombra); s2.pop("rie", None); s2.pop("ojos", None); s2.pop("ladea", None)
        _manos(F, t, c=sc, r=sr, **s2)
    return F

def _manos(F, t, largo=1.0, manos=MANOS, col=SOMB, dedos=1.0, c=SC, r=SR, **_):
    """las manos y antebrazos de la sombra, dibujados otra vez por encima de la cama (la sombra cae sobre la cobija)"""
    hx, hy = c
    if largo < 0.55: return
    for s_, hnd in zip((-1, 1), manos):
        sh = (hx + s_ * r * 1.5, hy + r * 2.0)
        rest = (hx + s_ * r * 1.75, hy + r * 4.2)
        h = (lerp(rest[0], hnd[0], ease(largo)), lerp(rest[1], hnd[1], ease(largo)))
        el = (lerp(sh[0], h[0], 0.5) + s_ * r * (0.5 + 0.9 * largo), lerp(sh[1], h[1], 0.45))
        F.line([(lerp(el[0], h[0], 0.35), lerp(el[1], h[1], 0.35)), h], col, r * lerp(0.4, 0.3, largo))
        F.ellipse(h, r * 0.3, r * 0.22, fill=col)
        n = lerp(0.45, 1.25, largo * dedos)
        for k in range(-2, 3):
            an = math.atan2(h[1] - el[1], h[0] - el[0]) + k * 0.28 + 0.12 * math.sin(t * 3 + k)
            F.line([h, (h[0] + math.cos(an) * r * n, h[1] + math.sin(an) * r * n)], col, r * 0.075)

def luz(img, F, luz_on=1.0, amb=0.45, cara=0.7, tu=0.5, sombra=0.0, extra=()):
    L_ = [(*_scr(F, (DX0 + DX1) / 2, 900), 1300 * F.z, 0.9 * luz_on, CALIDO),
          (*_scr(F, *MC), 360 * F.z, cara * luz_on, (255, 225, 195)),
          (*_scr(F, *YC), 420 * F.z, tu, (255, 220, 190))]
    if sombra > 0: L_.append((*_scr(F, SC[0], SC[1] + 60), 900 * F.z, sombra, FRIO))
    return _luces_multi(img, L_ + list(extra), amb=amb)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 LA SOMBRA"), 200, 64, (255, 255, 255)), (tr("ENTRA ANTES QUE MAMÁ…"), 280, 64, (255, 255, 255)),
                             (tr("NO CIERRES"), 420, 120, (255, 40, 50)), (tr("LOS OJOS"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ HABRÍAS DORMIDO?")
    fs = 70
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

MALA = dict(largo=1.0, ojos=1.0, rie=0.55, ladea=0.25)

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: mamá en la puerta, sonriendo, iluminada; en la pared su sombra con ojos blancos, sonrisa dentada
    y unos brazos larguísimos que llegan hasta tu cama"""
    k = ease(seg(t, 0, D))
    m69.HUECO = (230, 240, 255)
    F = cuarto_puerta(t, dict(x=lerp(540, 545, k), y=lerp(880, 890, k), z=lerp(1.0, 1.04, k)), sombra=MALA,
                      mama=dict(), cama=dict(miedo=0.8))
    img = luz(F.finish(), F, amb=0.5, cara=0.9, tu=0.6)
    return img, dict(grain=6, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def nunca(t, D, fi):
    """el recuerdo, otra noche: mamá en la puerta y su sombra normal, pequeña, con los brazos caídos; tú sonríes"""
    k = ease(seg(t, 0, D))
    F = cuarto_puerta(t, dict(x=lerp(600, 620, k), y=lerp(960, 940, k), z=lerp(1.08, 1.16, k)), sombra=dict(largo=0.0), sc=(470, 860), sr=100,
                      mama=dict(sonrisa=0.8), cama=dict(miedo=0.0))
    img = luz(F.finish(), F, amb=0.65, cara=0.8, tu=0.6)
    p1 = ease_back(seg(t, D * 0.35, D * 0.5)); p2 = ease_back(seg(t, D * 0.62, D * 0.76))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 250), tr("CIERRA LOS OJOS"), p1, col=(255, 255, 255), fs=96)
        _pop(d, (540, 360), tr("Y APAGO LA LUZ"), p2, col=AMAR, fs=96)
        return im
    return img, dict(grain=4, overlay=ov, tint=((255, 170, 90), 0.08))

def brazos(t, D, fi):
    """3:00: de cerca a la sombra; los brazos se estiran por la pared hasta tu cama"""
    k = ease(seg(t, 0, D)); l_ = seg(t, D * 0.15, D * 0.85)
    m69.HUECO = (230, 240, 255)
    F = cuarto_puerta(t, dict(x=lerp(420, 380, k), y=lerp(980, 1020, k), z=lerp(1.15, 1.3, k)), sombra=dict(largo=l_, ladea=0.1),
                      mama=dict(sonrisa=0.4), cama=dict(miedo=lerp(0.3, 0.9, l_)))
    img = luz(F.finish(), F, amb=0.42, cara=0.7, tu=0.5)
    p = ease_back(seg(t, 0.05, 0.35))
    def ov(im):
        _badge(ImageDraw.Draw(im), p); return im
    return img, dict(grain=7, overlay=ov, tint=((255, 0, 30), 0.04 * l_))

def arropa(t, D, fi):
    """las manos de la sombra te suben la cobija hasta el cuello; mamá, en la puerta, quieta"""
    k = ease(seg(t, 0, D)); c = ease(seg(t, D * 0.1, D * 0.55))
    up = (0, -110 * c)
    manos = ((MANOS[0][0] + 20, MANOS[0][1] + up[1]), (MANOS[1][0] - 60, MANOS[1][1] + up[1]))
    F = cuarto_puerta(t, dict(x=lerp(470, 490, k), y=lerp(1110, 1080, k), z=lerp(1.25, 1.35, k)), sombra=dict(MALA, ojos=0.0, rie=0.2, manos=manos),
                      mama=dict(sonrisa=0.5), cama=dict(cobija=c, miedo=1.0, tiembla=0.5))
    img = luz(F.finish(), F, amb=0.42, cara=0.8, tu=0.6)
    p = ease_back(seg(t, D * 0.6, D * 0.72))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 300), tr("MAMÁ NO ENTRÓ"), p, col=AMAR, fs=100); return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.04))

def ojos(t, D, fi):
    """primer plano: tu cara, con la cobija al cuello; los dedos larguísimos bajan hacia tus ojos y la sombra, en la pared,
    abre dos ojos blancos"""
    k = ease(seg(t, 0, D)); b = ease(seg(t, D * 0.1, D * 0.7)); o = seg(t, D * 0.4, D * 0.6)
    manos = ((lerp(170, 150, b), lerp(1220, 1060, b)), (lerp(380, 260, b), lerp(1240, 1080, b)))
    F = cuarto_puerta(t, dict(x=lerp(300, 280, k), y=lerp(1000, 1030, k), z=lerp(1.75, 2.0, k)), sombra=dict(MALA, ojos=o, rie=0.3 + 0.3 * o, manos=manos),
                      mama=dict(), cama=dict(cobija=1.0, miedo=1.0, tiembla=1.0))
    img = luz(F.finish(), F, amb=0.42, cara=0.6, tu=0.7)
    return img, dict(grain=8, tint=((255, 0, 30), 0.04 + 0.05 * o), dark=0.04)

def apaga(t, D, fi):
    """mamá, sonriendo, sube la mano al interruptor… clic: el pasillo se apaga y todo queda a oscuras"""
    k = ease(seg(t, 0, D)); a = ease(seg(t, D * 0.1, D * 0.55)); tc = D * 0.62
    on = 1.0 if t < tc else 0.0
    F = cuarto_puerta(t, dict(x=lerp(700, 650, k), y=lerp(1000, 980, k), z=lerp(1.35, 1.15, k)), sombra=dict(MALA, ojos=0.0, rie=0.15) if on else None,
                      luz_on=on, mama=dict(apaga=a, sonrisa=0.5), cama=dict(cobija=1.0, miedo=1.0))
    img = luz(F.finish(), F, luz_on=on, amb=0.42 if on else 0.2, cara=0.8, tu=0.5 if on else 0.15)
    p = ease_back(seg(t, tc, tc + 0.15))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 330), tr("CLIC"), p * (1 - seg(t, tc + 0.8, tc + 1.1)), col=(255, 255, 255), fs=140); return im
    return img, dict(grain=8, overlay=ov)

GRAB = 0.42                          # "…pero la de mamá"
def giro(t, D, fi):
    """giro: a oscuras, mamá es una silueta en la puerta… y en la pared, más negra que la noche, su sombra sigue en tu
    cama: abre los ojos y la sonrisa se estira"""
    tg = D * GRAB
    k = ease(seg(t, 0, D)); r_ = seg(t, tg, tg + 0.4); push = ease(seg(t, tg, D))
    m69.HUECO = (255, 230, 230)
    sh = 14 * max(0.0, 1 - abs(t - tg - 0.06) / 0.25)
    F = cuarto_puerta(t, dict(x=lerp(520, 360, push) + sh * noise(t * 40, 2), y=lerp(1000, 900, push), z=lerp(1.0, 1.45, push)),
                      sombra=dict(largo=1.0, ojos=r_, rie=0.2 + 0.8 * r_, ladea=0.25 + 0.15 * r_, col=(4, 2, 8)) if t >= tg - 0.25 else None,
                      luz_on=0.0, mama=dict(sonrisa=0.0), cama=dict(cobija=1.0, miedo=1.0, tiembla=1.0))
    vis = seg(t, tg - 0.25, tg)
    img = luz(F.finish(), F, luz_on=0.0, amb=0.22, tu=0.18, sombra=0.75 * vis)
    fl = 0.35 * max(0.0, 1 - abs(t - tg - 0.05) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.04 + 0.1 * r_), flash=((255, 255, 255), fl),
                     glitch=0.3 if abs(t - tg - 0.04) < 0.05 else 0.0)

def final(t, D, fi):
    """a oscuras: la sombra en tu cama, sonriendo con los ojos blancos; mamá, silueta en la puerta. La regla"""
    m69.HUECO = (255, 230, 230)
    F = cuarto_puerta(t, dict(x=540, y=760, z=1.0), sombra=dict(largo=1.0, ojos=1.0, rie=1.0, ladea=0.4, col=(4, 2, 8)),
                      luz_on=0.0, mama=dict(sonrisa=0.0), cama=dict(cobija=1.0, miedo=1.0, tiembla=1.0))
    img = luz(F.finish(), F, luz_on=0.0, amb=0.22, tu=0.18, sombra=0.75)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.12, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, nunca=nunca, brazos=brazos, arropa=arropa, ojos=ojos, apaga=apaga, giro=giro, final=final)
PAUSA = dict(dos=0.2, nunca=0.2, brazos=0.25, arropa=0.25, ojos=0.3, apaga=0.3, giro=0.6, final=1.0)
