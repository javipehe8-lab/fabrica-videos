"""Si oyes esto a las 3AM — 45: "Las buenas noches". Tu mamá te arropa cada noche y dice "hasta mañana" tres veces,
siempre tres. A las tres alguien te arropa a oscuras y lo dice cuatro. Mamá te escribe: tiene turno de noche, no pudo
ir a arroparte. Lo que te arropa no se ha ido… y sigue subiendo la manta hasta tu cara.
Piezas nuevas reutilizables: cara_arropa (primer plano de mamá inclinada sobre ti, vista desde la almohada: melena que
cae, bata rosa, manos sujetando el borde de la manta; sonrisa quieta que se ensancha, piel que se pone gris),
lamparita (lámpara de mesita con pantalla), cuarto_lamparita (tu cuarto con la cama, la mesita, la lamparita y el reloj),
mama_inclinada (mamá de lado, inclinada sobre tu cama, arropándote), globo_bn (globo de "hasta mañana" con número)."""
import math
from PIL import ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, MAMA, PELO, pelo_mama, reloj_3am, CASA_A, CASA_B
from escenas3am3 import paredes, PISO
from escenas3am5 import cama_alta, manta, tu_tumbado, CAMA_X0, CAMA_X1, COLCHON, HUECO
from escenas3am37 import movil_mano
from escenas3am40 import _pop, _mix

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
LUNA = (170, 190, 255)
CALIDO = (255, 200, 140)
PIELM = (238, 208, 188)
GRIS = (170, 172, 176)
BATA = (225, 120, 160)
BATA_O = (170, 80, 116)
MANTA = (60, 72, 120)
MANTA_C = (96, 110, 168)
LAMPX, LAMPY = -70, PISO - 330                 # la bombilla de la lamparita
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "c": gradient((40, 30, 34), (14, 12, 16)), "w": gradient((58, 44, 46), (26, 20, 24)),
                  "m": gradient((12, 12, 16), (4, 4, 6))}[k]
    return _BG[k]

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- piezas ----------
def cara_arropa(F, t, cx=540, cy=980, r=300, sonrisa=0.0, gris=0.0, ojos=0.0, manta_y=1700, inclina=0.0, cerca=0.0):
    """mamá inclinada sobre ti, vista desde la almohada (mundo = pantalla con z=1). La melena le cae a los lados de la
    cara; los brazos bajan hasta el borde de la manta, que está en manta_y. sonrisa: 0 = sonrisa quieta y dulce,
    1 = demasiado ancha, con dientes. gris: piel apagada. ojos: 0 = mirada tierna, 1 = abiertos de más, sin parpadear"""
    r = r * (1 + 0.35 * cerca)
    hx, hy = cx + 6 * math.sin(t * 0.9) * (1 - ojos), cy + 4 * math.sin(t * 1.3)
    tilt = math.radians(inclina * 10)
    def R(dx, dy):
        return (hx + dx * math.cos(tilt) - dy * math.sin(tilt), hy + dx * math.sin(tilt) + dy * math.cos(tilt))
    piel = _mix(PIELM, GRIS, gris)
    pelo = _mix(PELO, (40, 34, 30), gris)
    # bata y brazos que bajan hasta la manta
    F.ellipse((hx, hy + r * 1.75), r * 1.7, r * 0.8, fill=BATA)
    F.poly([(hx - r * 0.45, hy + r * 1.08), (hx, hy + r * 1.75), (hx + r * 0.45, hy + r * 1.08)], fill=_osc(piel, 0.92))   # escote
    for s_ in (-1, 1): F.line([(hx + s_ * r * 0.5, hy + r * 1.05), (hx + s_ * r * 0.05, hy + r * 1.85)], BATA_O, r * 0.08)
    for s_ in (-1, 1):
        sh = (hx + s_ * r * 1.25, hy + r * 1.5)
        hn = (hx + s_ * r * 0.85, manta_y - r * 0.05)
        F.line([sh, hn], BATA_O, r * 0.48); F.line([sh, hn], BATA, r * 0.42)
        F.line([(hn[0], hn[1] - r * 0.25), hn], piel, r * 0.36)
        for j in range(4):                                                   # dedos agarrando el borde
            fx = hn[0] + (j - 1.5) * r * 0.11
            F.line([(fx, hn[1] - r * 0.02), (fx, hn[1] + r * (0.16 + 0.1 * gris))], _osc(piel, 0.92), r * 0.09)
    # melena por detrás y cayendo a los lados (se inclina sobre ti)
    F.ellipse(R(0, -r * 0.05), r * 1.08, r * 1.12, fill=pelo)
    for s_ in (-1, 1):
        F.poly([R(s_ * r * 0.6, -r * 0.6), R(s_ * r * 1.12, -r * 0.1), R(s_ * r * 1.2, r * 1.4 + 6 * math.sin(t * 1.7 + s_)),
                R(s_ * r * 0.62, r * 1.25)], fill=pelo)
    # cara
    F.ellipse(R(0, 0), r * 0.8, r * 0.98, fill=piel)
    F.d.chord([*F.P(*R(-r * 0.86, -r * 1.1)), *F.P(*R(r * 0.86, r * 0.02))], 180, 360, fill=pelo)          # flequillo
    for s_ in (-1, 1): F.circle(R(s_ * r * 0.48, r * 0.38), r * 0.13, fill=_mix((240, 160, 160), piel, 0.5 + 0.5 * gris))   # mejillas
    up = clamp(ojos)
    for s_ in (-1, 1):
        ex, ey = R(s_ * r * 0.32, r * 0.04)
        F.line([R(s_ * r * 0.15, -r * lerp(0.2, 0.34, up)), R(s_ * r * 0.5, -r * lerp(0.17, 0.3, up))], _osc(pelo, 0.8), r * 0.07)
        wy = lerp(0.11, 0.19, up)
        F.ellipse((ex, ey), r * 0.17, r * wy, fill=_mix((250, 250, 250), (232, 232, 226), gris))
        pr = r * lerp(0.075, 0.055, up)
        F.circle((ex, ey + r * 0.01), pr, fill=(20, 16, 14))
        F.circle((ex - pr * 0.35, ey - pr * 0.4), pr * 0.3, fill=(255, 255, 255))
        if up < 0.5:                                                         # pestañas: mirada tierna
            F.d.arc([*F.P(ex - r * 0.19, ey - r * 0.13), *F.P(ex + r * 0.19, ey + r * 0.11)], 195, 345, fill=(40, 30, 26), width=int(F.k(r * 0.035)))
    F.line([R(0, r * 0.12), R(-r * 0.06, r * 0.4), R(r * 0.04, r * 0.44)], _osc(piel, 0.75), r * 0.05)          # nariz
    my = r * 0.64
    sw = lerp(0.3, 0.72, sonrisa)
    top = [R(q * r * sw, my - r * 0.06 * sonrisa + r * 0.08 * (1 - (q * q))) for q in (-1, -0.5, 0, 0.5, 1)]
    if sonrisa > 0.05:
        low = [R(q * r * sw, my + r * (0.08 + 0.3 * sonrisa) * (1 - q * q)) for q in (1, 0.5, 0, -0.5, -1)]
        F.poly(top + low, fill=(24, 8, 12))
        for k in range(-5, 6):                                               # dientes
            a = R(k * r * sw / 6.2, my + r * 0.07 * (1 - (k / 6.2) ** 2))
            F.line([a, (a[0], a[1] + r * 0.09 * sonrisa)], (232, 228, 216), r * 0.045)
    F.line(top, _mix((170, 70, 80), (80, 40, 44), gris), r * 0.05)          # la sonrisa quieta
    return (hx, hy)

def lamparita(F, x=LAMPX, y=PISO - 190, on=1.0):
    """lámpara de mesita: pie, pantalla de tela y bombilla cálida"""
    F.rect(x - 40, y - 14, x + 40, y, fill=(120, 96, 70))
    F.line([(x, y - 14), (x, y - 110)], (150, 124, 90), 10)
    F.poly([(x - 46, y - 110), (x + 46, y - 110), (x + 30, y - 190), (x - 30, y - 190)], fill=_mix((90, 76, 60), (250, 220, 160), on),
           outline=(90, 70, 50), w=3)
    return (x, y - 140)

def cuarto_lamparita(F, t, on=1.0, reloj=True, ventana=True):
    paredes(F, col=(30, 30, 46))
    if ventana:
        F.rect(420, 500, 660, 780, fill=(10, 14, 30), outline=(70, 66, 80), w=12); F.line([(540, 500), (540, 780)], (70, 66, 80), 8)
        F.circle((610, 560), 22, fill=(200, 210, 240))
    F.rect(900, PISO - 600, 1140, PISO, fill=(70, 52, 40)); F.rect(920, PISO - 580, 1120, PISO, fill=(8, 8, 12))     # puerta abierta, negra
    F.rect(-170, PISO - 190, 30, PISO, fill=(70, 54, 44), outline=(40, 30, 24), w=4)                              # mesita
    c = lamparita(F, on=on)
    if reloj: reloj_3am(F, -70, PISO - 120, 0.28)
    cama_alta(F, t=t)
    return c

def mama_inclinada(F, t, x=430, k=1.0, sc=1.25, face="happy", fig=None, gris=0.0, f=-1):
    """mamá de lado, inclinada sobre tu cama, con las manos en la manta (k 0-1: se inclina)"""
    fig = fig or Fig(shirt=BATA, limb=_mix(MAMA.limb, (180, 182, 186), gris), scale=sc)
    p = pose(body=lerp(4, 36, k), head=lerp(-4, 16, k), a1u=lerp(10, 30, k), a1l=lerp(10, 20, k), a2u=lerp(-10, 18, k), a2l=lerp(10, 25, k),
             l1u=6, l1l=-2, l2u=-8, l2l=-2)
    p = add(p, jitter(t, 0.08, 4))
    J = fig.draw(F, p, x, PISO, f=f, face=face, t=t)
    pelo_mama(F, J, sc)
    sx, sy = J["sh"]; hpx, hpy = J["hip"]                                      # bata hasta las rodillas
    F.poly([(sx - 26 * sc, sy + 4 * sc), (sx + 26 * sc, sy + 4 * sc), (hpx + 44 * sc, hpy + 80 * sc), (hpx - 44 * sc, hpy + 80 * sc)], fill=BATA)
    return J

def manta_alta(F, k=0.0):
    """la manta subiendo por encima de tu cabeza (k 0-1)"""
    x0 = lerp(300, 110, k)
    F.poly([(x0, COLCHON - 36 - 30 * k), (CAMA_X1 + 8, COLCHON - 20), (CAMA_X1 + 8, HUECO - 4), (x0, HUECO - 4)], fill=MANTA)
    F.line([(x0, COLCHON - 36 - 30 * k), (CAMA_X1 + 8, COLCHON - 20)], MANTA_C, 6)
    if k > 0.6:
        F.ellipse((x0 + 90, COLCHON - 50), 90, 36 * k, fill=MANTA)                # el bulto de tu cabeza bajo la manta

def globo_bn(d, xy, n, p, rojo=False, fs=60):
    """globo 'HASTA MAÑANA' con su número"""
    if p <= 0: return
    x, y = xy
    txt = tr("HASTA MAÑANA")
    f_ = font(int(fs * p) + 1)
    w = d.textlength(txt, font=f_) / 2 + 30 * p
    col = (255, 60, 60) if rojo else (255, 250, 240)
    d.rounded_rectangle((x - w, y - 44 * p, x + w, y + 44 * p), int(30 * p) + 1, fill=(0, 0, 0) if rojo else (255, 250, 240),
                        outline=col, width=max(1, int(6 * p)))
    d.text((x, y), txt, font=f_, fill=col if rojo else (40, 30, 36), anchor="mm")
    _pop(d, (x - w - 10 * p, y - 50 * p), str(n), p, col=ROJO if rojo else AMAR, fs=fs * 1.6)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3"), 200, 64, (255, 255, 255)), (tr("TE ARROPAN…"), 280, 64, (255, 255, 255)),
                             (tr("CUENTA LAS"), 420, 120, (255, 40, 50)), (tr("BUENAS NOCHES"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ HABRÍAS ABIERTO LOS OJOS?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _pov(t, bg="c", **kw):
    """primer plano desde la almohada: la cara de mamá, la luz cálida de la lamparita a la derecha"""
    F = Frame(fondo(bg), dict(x=540, y=960, z=1.0, sx=kw.pop("sx", 0.0)))
    for i in range(6):                                                       # vigas del techo, borrosas por detrás
        F.line([(-100, 260 + i * 120), (1200, 200 + i * 130)], (30, 24, 28) if bg == "c" else (16, 14, 18), 18)
    my = kw.pop("manta_y", 1700)
    c = cara_arropa(F, t, manta_y=my, **kw)
    F.rect(-100, my, 1200, 2100, fill=MANTA)                                 # la manta, en primer plano
    F.line([(-100, my), (1200, my - 20)], MANTA_C, 30)
    for j in range(5): F.line([(j * 260 - 60, my + 40), (j * 260 + 40, my + 400)], _osc(MANTA, 0.8), 14)
    return F, c

# ---------- escenas ----------
def arropa(t, D, fi):
    """primer fotograma: mamá inclinada sobre ti, enorme, iluminada por la lamparita, con su sonrisa quieta; te sube la
    manta. Al decir 'tres veces' salen los tres 'hasta mañana'"""
    k = ease(seg(t, 0, D))
    F, c = _pov(t, cy=lerp(1050, 1030, k), r=lerp(300, 315, k), manta_y=lerp(1720, 1660, ease(seg(t, 0.3, 1.6))))
    img = iluminar(F.finish(), F, [], glows=[((c[0] + 120, c[1] - 60), 520, 0.95), ((1000, 1300), 420, 0.6)], amb=0.55, warm=CALIDO)
    t3 = D * 0.75
    def ov(im):
        d = ImageDraw.Draw(im)
        for i in range(3):
            globo_bn(d, (560 + (i - 1) * 40, 300 + i * 110), i + 1, ease_back(seg(t, t3 + i * 0.18, t3 + i * 0.18 + 0.25)), fs=52)
        return im
    return img, dict(grain=6, overlay=ov, flash=(CALIDO, 0.15 * (1 - seg(t, 0, 0.3))))

def siempre(t, D, fi):
    """de lado, con la luz encendida: mamá te arropa y se va; tres globos con 1, 2, 3; un 4 tachado"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("w"), dict(x=lerp(330, 360, k), y=lerp(980, 960, k), z=lerp(1.5, 1.6, k)))
    cuarto_lamparita(F, t, reloj=False)
    tu_tumbado(F, t, face="happy", cuelga=0.0)
    manta(F)
    mama_inclinada(F, t, x=470, k=1.0 - 0.6 * ease(seg(t, D * 0.6, D)))
    img = iluminar(F.finish(), F, [], glows=[((LAMPX, LAMPY), 500, 0.9), ((300, 900), 700, 0.5)], amb=0.6, warm=CALIDO)
    def ov(im):
        d = ImageDraw.Draw(im)
        for i in range(3):
            globo_bn(d, (540, 360 + i * 120), i + 1, ease_back(seg(t, 0.05 + i * 0.22, 0.3 + i * 0.22)), fs=56)
        p4 = ease_back(seg(t, D * 0.55, D * 0.7))
        if p4 > 0:
            _pop(d, (870, 730), "4", p4, col=(200, 200, 200), fs=150)
            d.line([(800, 650), (940, 810)], fill=ROJO, width=int(16 * p4) + 1); d.line([(940, 650), (800, 810)], fill=ROJO, width=int(16 * p4) + 1)
        return im
    return img, dict(grain=6, overlay=ov)

def noche(t, D, fi):
    """a oscuras, la lamparita apenas encendida y el reloj a las 3:00: una figura con la bata de mamá, inclinada sobre tu
    cama, te sube la manta. Tú abres los ojos y los vuelves a cerrar"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(250, 300, k), y=lerp(1000, 980, k), z=lerp(1.55, 1.75, k)))
    cuarto_lamparita(F, t, on=0.35)
    abre = 0.15 < t / D < 0.55
    tu_tumbado(F, t, face="scared" if abre else "closed", cuelga=0.0, jit=0.15)
    manta(F)
    J = mama_inclinada(F, t, x=lerp(560, 470, ease(seg(t, 0, D * 0.5))), k=ease(seg(t, 0.1, D * 0.6)), face="neutral")
    img = iluminar(F.finish(), F, [], glows=[((LAMPX, LAMPY), 260, 0.55), ((-70, PISO - 120), 70, 0.5), (J["head"], 120, 0.3)],
                   amb=0.22, warm=LUNA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.04), flash=(ROJO, 0.2 * (1 - seg(t, 0, 0.25))))

def cuenta(t, D, fi):
    """la cara otra vez, ahora a oscuras, con la luz de abajo: dice hasta mañana… y los globos cuentan 1, 2, 3… 4 en rojo"""
    k = ease(seg(t, 0, D))
    ts = [D * q for q in CUENTA_T]
    F, c = _pov(t, bg="m", cy=1000, r=lerp(300, 330, k), manta_y=1680, ojos=0.25 * seg(t, ts[3] - 0.2, ts[3] + 0.3))
    hit = max(0, 1 - abs(t - ts[3]) / 0.18)
    img = iluminar(F.finish(), F, [], glows=[((c[0] + 200, c[1] + 420), 520, 0.55), ((c[0], c[1] + 120), 260, 0.25)], amb=0.16, warm=CALIDO)
    def ov(im):
        d = ImageDraw.Draw(im)
        for i in range(4):
            globo_bn(d, (520 + (i % 2) * 60, 300 + i * 105), i + 1, ease_back(seg(t, ts[i], ts[i] + 0.22)), rojo=(i == 3), fs=54)
        return im
    return img, dict(grain=10, overlay=ov, flash=(ROJO, 0.4 * hit), tint=((255, 0, 30), 0.04 + 0.1 * seg(t, ts[3], D)))
CUENTA_T = (0.01, 0.235, 0.465, 0.74)              # fracción de la escena en que suena cada "hasta mañana" (se ajusta con la voz)

def cuatro(t, D, fi):
    """de lado, a oscuras: tú con los ojos apretados, temblando; la figura sigue inclinada, quieta. Un 4 rojo enorme"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(260, 230, k), y=lerp(960, 980, k), z=lerp(2.0, 2.4, k)))
    cuarto_lamparita(F, t, on=0.35)
    tu_tumbado(F, t, face="closed", cuelga=0.0, jit=0.5)
    manta(F)
    J = mama_inclinada(F, t, x=470, k=1.0, face="neutral")
    img = iluminar(F.finish(), F, [], glows=[((LAMPX, LAMPY), 260, 0.55), (J["head"], 120, 0.3), ((200, COLCHON - 40), 120, 0.3)], amb=0.2, warm=LUNA)
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 470), "4", ease_back(seg(t, 0.0, 0.25)), col=ROJO, fs=330)
        return im
    return img, dict(grain=10, overlay=ov, tint=((255, 0, 30), 0.07))

def movil(t, D, fi):
    """el chat con Mamá: 'Hoy tengo turno de noche' → 'No pude ir a arroparte' (en rojo)"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(880, 800, k), z=lerp(1.06, 1.2, k)))
    t1, t2 = D * 0.2, D * 0.64
    msgs = [dict(txt=tr("Hoy tengo turno\nde noche"), de="Mamá", p=seg(t, t1, t1 + 0.25)),
            dict(txt=tr("No pude ir\na arroparte"), de="Mamá", p=seg(t, t2, t2 + 0.25), rojo=True)]
    c = movil_mano(F, t, msgs, vib=1.0 if (0 < t < 0.5 or t1 < t < t1 + 0.4 or t2 < t < t2 + 0.4) else 0.0, sub=tr("en el hospital"))
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=(150, 200, 255))
    hit = max(0, 1 - abs(t - t2 - 0.1) / 0.15)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.1 * seg(t, t2, t2 + 0.5)), flash=(ROJO, 0.3 * hit))

def manta_esc(t, D, fi):
    """la cara vuelve, gris, con la sonrisa ensanchándose; sus manos suben la manta hasta taparte la cara: negro"""
    tc = D * 0.8
    sube = ease(seg(t, tc - 1.4, D - 0.1))
    F, c = _pov(t, bg="m", cy=1000, r=310, manta_y=lerp(1660, -200, sube), gris=ease(seg(t, 0, 1.0)),
                sonrisa=ease(seg(t, 0.5, tc)), ojos=ease(seg(t, 0.3, 1.2)), cerca=0.5 * ease(seg(t, 0, tc)),
                sx=noise(t * 40) * 10 * seg(t, tc - 0.3, tc))
    img = iluminar(F.finish(), F, [], glows=[((c[0] + 200, c[1] + 420), 500, 0.5), ((c[0], c[1]), 300, 0.25)], amb=0.15, warm=CALIDO)
    hit = max(0, 1 - abs(t - tc) / 0.2)
    return img, dict(grain=11, flash=((255, 255, 255), 0.4 * hit), glitch=0.3 if abs(t - tc) < 0.1 else 0.0,
                     tint=((255, 0, 30), 0.06 + 0.1 * seg(t, 0.5, tc)))

def final(t, D, fi):
    """de lado: la figura inclinada sobre tu cama; la manta te tapa entero. La regla"""
    k = ease(seg(t, 0, D * 0.35))
    F = Frame(fondo("a"), dict(x=lerp(330, 380, k), y=lerp(1000, 930, k), z=lerp(1.4, 1.2, k)))
    cuarto_lamparita(F, t, on=0.35)
    manta_alta(F, 1.0)
    J = mama_inclinada(F, t, x=470, k=1.0, face="neutral", gris=0.6)
    img = iluminar(F.finish(), F, [], glows=[((LAMPX, LAMPY), 260, 0.5), (J["head"], 120, 0.35), ((-70, PISO - 120), 70, 0.45)], amb=0.2, warm=LUNA)
    pp = ease_back(seg(t, D * 0.36, D * 0.46)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(arropa=arropa, siempre=siempre, noche=noche, cuenta=cuenta, cuatro=cuatro, movil=movil, manta=manta_esc, final=final)
PAUSA = dict(arropa=0.25, siempre=0.25, noche=0.25, cuenta=0.3, cuatro=0.25, movil=0.25, manta=0.35, final=1.2)
