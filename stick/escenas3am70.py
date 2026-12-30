"""Si oyes esto a las 3AM — 70: "La uva trece". A medianoche la abuela te advirtió: "Doce uvas. La trece es para los
muertos". A las tres bajas: la abuela se quedó dormida en la mesa de Año Nuevo, rezando con los ojos cerrados. En el
vidrio de la ventana, su reflejo tiene los ojos abiertos y sigue contando uvas. Levanta una más y te la ofrece: "Trece".
En tu plato aparece una uva que nadie te sirvió. Giro: tú no la tocas… pero en el vidrio tu reflejo ya se la come.
Piezas nuevas reutilizables: cara_dormida (cara_ab con los ojos cerrados y la boca que reza), uva / racimo (uvas verdes
con brillo), mano_uva (mano que sostiene una uva entre dos dedos), comedor_ventana (comedor de Año Nuevo con la mesa en
primer plano, guirnaldas y una ventana grande de noche; lo reflejado se dibuja aparte, se oscurece como un reflejo y se
recorta con el vidrio), tu_reflejo (tú, en pijama, reflejado; mastica: ojos en blanco y la boca masticando una uva)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi
from escenas3am58 import cara_nino, PIEL_N
from escenas3am61 import cara_ab, abuela_cuerpo, PIEL, CAMISON

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
FRIO = (150, 180, 255)
UVA = (150, 205, 90)
MANTEL = (226, 222, 210)
CAMINO = (170, 36, 48)
PARED = (110, 78, 62)
NOCHE = (14, 20, 40)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- piezas ----------
def uva(F, c, r, col=UVA, brillo=True):
    F.circle(c, r, fill=col, outline=_osc(col, 0.6), w=r * 0.12)
    if brillo: F.circle((c[0] - r * 0.35, c[1] - r * 0.35), r * 0.25, fill=_mix(col, (255, 255, 255), 0.7))

def racimo(F, c, r, n=10, seed=3, col=UVA):
    rnd = random.Random(seed)
    F.line([(c[0], c[1] - r * 2.6), (c[0] + r * 0.4, c[1] - r * 3.3)], (110, 80, 40), r * 0.25)
    for i in range(n):
        row = int((math.sqrt(8 * i + 1) - 1) / 2)
        j = i - row * (row + 1) // 2
        x = c[0] + (j - row / 2) * r * 1.5 + rnd.uniform(-1, 1) * r * 0.1
        y = c[1] - r * 2.0 + row * r * 1.25
        uva(F, (x, y), r * rnd.uniform(0.85, 1.0), col)

def frutero(F, c, s=1.0, n=10, col=UVA):
    x, y = c
    racimo(F, (x, y - 40 * s), 26 * s, n=n, col=col)
    F.ellipse((x, y), 150 * s, 40 * s, fill=(200, 196, 190), outline=(130, 126, 120), w=5 * s)
    F.ellipse((x, y - 6 * s), 120 * s, 22 * s, fill=(176, 172, 166))
    F.rect(x - 30 * s, y + 30 * s, x + 30 * s, y + 70 * s, fill=(176, 172, 166))

def mano_uva(F, p, r, piel, ang=0.0, conuva=True):
    """mano que sostiene una uva entre el pulgar y el índice; r ~ radio de la cara"""
    x, y = p
    F.ellipse((x, y + r * 0.12), r * 0.2, r * 0.24, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)
    a = math.radians(ang)
    tip = (x + math.sin(a) * r * 0.34, y - math.cos(a) * r * 0.34)
    F.line([(x - r * 0.05, y), tip], piel, r * 0.1)
    F.line([(x + r * 0.12, y + r * 0.05), (tip[0] + r * 0.12, tip[1] + r * 0.06)], piel, r * 0.1)
    if conuva: uva(F, (tip[0] + r * 0.07, tip[1] - r * 0.06), r * 0.15)

def brazo_uva(F, sh, hand, r, piel, col=CAMISON, conuva=True, ang=0.0):
    el = (lerp(sh[0], hand[0], 0.5) + (r * 0.4 if hand[0] > sh[0] else -r * 0.4), lerp(sh[1], hand[1], 0.5) + r * 0.35)
    F.line([sh, el, hand], _osc(col, 0.9), r * 0.32)
    mano_uva(F, hand, r, piel, ang, conuva)

def cara_dormida(F, c, r, t, reza=1.0, **kw):
    """la abuela dormida: cara_ab con los ojos cerrados (párpados) y la boca que reza bajito"""
    hx, hy = c
    kw.setdefault("mono", True)
    cara_ab(F, c, r, t, habla=0.0, **kw)
    piel = _mix(PIEL, GRISP, kw.get("gris", 0.0))
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.04
        F.ellipse((ex, ey), r * 0.19, r * 0.17, fill=piel)
        F.arc((ex, ey - r * 0.1), r * 0.15, 30, 150, (70, 50, 50), r * 0.04)
    my = hy + r * 0.66
    F.ellipse((hx, my - r * 0.08), r * 0.26, r * 0.16, fill=piel)
    o = reza * max(0.0, math.sin(t * 7.0)) * (0.6 + 0.4 * math.sin(t * 2.3))
    F.ellipse((hx, my - r * 0.06), r * 0.1, r * (0.025 + 0.05 * o), fill=(90, 30, 40))

def manos_rezo(F, c, r, piel=PIEL):
    x, y = c
    F.ellipse((x - r * 0.12, y), r * 0.26, r * 0.2, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)
    F.ellipse((x + r * 0.12, y - r * 0.04), r * 0.26, r * 0.2, fill=_osc(piel, 0.96), outline=_osc(piel, 0.7), w=r * 0.02)
    for k in range(7): F.circle((x - r * 0.3 + k * r * 0.1, y + r * 0.26 + abs(k - 3) * r * -0.03 + r * 0.06), r * 0.035, fill=(90, 60, 40))
    F.line([(x, y + r * 0.34), (x, y + r * 0.52)], (90, 60, 40), r * 0.025); F.line([(x - r * 0.06, y + r * 0.43), (x + r * 0.06, y + r * 0.43)], (90, 60, 40), r * 0.025)

def tu_reflejo(F, c, r, t, miedo=0.8, mastica=0.0, mira=(0.0, 0.0)):
    """tú, reflejado en el vidrio. mastica 0-1: ojos en blanco, sonrisa ancha y masticando una uva"""
    hx, hy = c
    cara_nino(F, c, r, t, miedo=miedo * (1 - mastica), mira=mira, luz=0.0)
    if mastica <= 0.05: return
    piel = _mix(PIEL_N, GRISP, 0.35 * mastica)
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.06
        F.ellipse((ex, ey), r * 0.17, r * 0.15, fill=(250, 250, 248), outline=(60, 40, 40), w=r * 0.02)
    my = hy + r * 0.6
    F.ellipse((hx, my), r * 0.3, r * 0.2, fill=piel)
    j = max(0.0, math.sin(t * 9)) * mastica                                                           # la mandíbula
    w_ = r * 0.5
    F.d.chord([*F.P(hx - w_, my - r * 0.14), *F.P(hx + w_, my + r * (0.18 + 0.12 * j))], 0, 180, fill=(80, 18, 28))
    uva(F, (hx + r * 0.08, my + r * (0.06 + 0.04 * j)), r * 0.13, brillo=False)
    F.rect(hx - w_ * 0.85, my - r * 0.02, hx + w_ * 0.85, my + r * 0.05, fill=(238, 234, 222))
    for k in range(1, 11): F.line([(hx - w_ * 0.85 + k * w_ * 0.155, my - r * 0.02), (hx - w_ * 0.85 + k * w_ * 0.155, my + r * 0.05)], (150, 140, 130), r * 0.01)
    F.ellipse((hx - r * 0.55, my - r * 0.02), r * 0.12, r * 0.09 * (1 + j), fill=_osc(piel, 0.93))      # cachete lleno

# ---------- el comedor con la ventana ----------
WX0, WY0, WX1, WY1 = 540, 470, 1070, 1430           # la ventana (vidrio)
MESA = 1440                                         # borde de la mesa
AC, AR = (300, 920), 195                            # la abuela, sentada
RC, RR = (815, 960), 185                            # su reflejo
YC, YR = (1000, 1170), 105                          # tu reflejo (de pie, detrás de la mesa)
PLATO = (820, 1640)                                 # tu plato

def comedor_ventana(t, cam, dentro=None, delante=None, noche=1.0, fuegos=0.0, plato_uva=0.0, refl=0.72):
    """comedor de Año Nuevo: pared, guirnalda de luces, la ventana grande (de noche hace de espejo) y la mesa con
    mantel blanco, camino rojo, frutero y tu plato. dentro(G) dibuja lo reflejado: se oscurece hacia la noche (refl =
    cuánto se ve el reflejo) y se recorta con el vidrio. plato_uva 0-1: la uva que aparece en tu plato"""
    F = Frame(gradient((60, 44, 40), (24, 18, 18)), cam)
    pared = _mix(PARED, (54, 40, 40), 0.5 * noche)
    F.rect(-2000, -2000, 3000, MESA, fill=pared)
    for k in range(-30, 40): F.rect(k * 120, -2000, k * 120 + 46, MESA, fill=_osc(pared, 1.08))
    # cortinas
    for x0, x1 in ((WX0 - 120, WX0 - 10), (WX1 + 10, WX1 + 120)):
        F.rect(x0, WY0 - 70, x1, MESA, fill=(120, 34, 44))
        for k in range(4): F.line([(x0 + 14 + k * 28, WY0 - 60), (x0 + 14 + k * 28, MESA)], (96, 26, 34), 7)
    # lo de dentro del vidrio
    G = Frame(Image.new("RGB", F.img.size, (40, 32, 34)), dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy))
    G.rect(-2000, -2000, 3000, 4000, fill=_osc(pared, 0.8))
    G.rect(-2000, 1380, 3000, 4000, fill=_osc(MANTEL, 0.7))                                         # la mesa reflejada
    G.rect(-2000, 1400, 3000, 1440, fill=_osc(CAMINO, 0.7))
    frutero(G, (900, 1390), 0.8, n=6)
    if dentro: dentro(G)
    N = Frame(gradient((10, 16, 36), (24, 30, 52)), dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy))      # la noche, afuera
    rnd = random.Random(11)
    for i in range(30): N.circle((rnd.uniform(WX0, WX1), rnd.uniform(WY0, WY0 + 500)), rnd.uniform(2, 4), fill=(200, 210, 240))
    for i in range(14): N.rect(WX0 + i * 40, WY1 - rnd.uniform(80, 260), WX0 + i * 40 + 34, WY1, fill=(16, 18, 30))
    for i in range(10): N.rect(WX0 + 20 + i * 52, WY1 - 60 - rnd.uniform(0, 140), WX0 + 30 + i * 52, WY1 - 50 - rnd.uniform(0, 140), fill=(255, 210, 120))
    if fuegos > 0:                                                                                      # fuegos artificiales lejanos
        for j, (fx, fy, col) in enumerate(((680, 640, (255, 120, 160)), (940, 560, (140, 220, 255)))):
            q = (t * 0.6 + j * 0.5) % 1
            for i in range(12):
                a = i * math.pi / 6
                N.circle((fx + math.cos(a) * 90 * q, fy + math.sin(a) * 90 * q + 30 * q * q), 5 * (1 - q) + 1, fill=_osc(col, fuegos * (1 - q * 0.7)))
    vid = Image.blend(N.img, G.img, refl)
    mk = Image.new("L", F.img.size, 0)
    ImageDraw.Draw(mk).rectangle([*F.P(WX0, WY0), *F.P(WX1, WY1)], fill=255)
    F.img.paste(vid, (0, 0), mk)
    F.d = ImageDraw.Draw(F.img)
    F.line([(WX0 + 50, WY0 + 160), (WX0 + 170, WY0 + 40)], (170, 190, 230), 5)                         # brillos del vidrio
    F.line([(WX1 - 140, WY1 - 50), (WX1 - 50, WY1 - 140)], (170, 190, 230), 4)
    F.rect(WX0 - 18, WY0 - 18, WX1 + 18, WY1 + 18, outline=(70, 50, 40), w=22)
    F.line([(WX0, WY0 + 150), (WX1, WY0 + 150)], (70, 50, 40), 14)                                     # travesaño alto
    luces(F, [(WX0 - 160, WY0 - 90), (790, WY0 - 30), (WX1 + 160, WY0 - 90)], t, r=13)
    # la mesa
    F.rect(-2000, MESA, 3000, 4000, fill=_mix(MANTEL, (150, 146, 140), 0.4 * noche))
    F.rect(-2000, MESA + 40, 3000, MESA + 140, fill=_mix(CAMINO, (90, 24, 30), 0.4 * noche))
    rnd = random.Random(7)
    for i in range(26):                                                                                 # confeti
        x, y = rnd.uniform(-300, 1400), rnd.uniform(MESA + 160, 2100)
        F.rect(x, y, x + 14, y + 8, fill=[(255, 214, 0), (80, 180, 255), (255, 90, 140), (120, 220, 120)][i % 4])
    frutero(F, (560, MESA + 90), 1.0, n=10)
    px, py = PLATO                                                                                      # tu plato, vacío
    F.ellipse((px, py), 230, 70, fill=(244, 244, 240), outline=(170, 168, 162), w=6)
    F.ellipse((px, py), 150, 42, fill=(232, 232, 228))
    if plato_uva > 0: uva(F, (px + 10, py - 12), 30 * ease_back(plato_uva))
    if delante: delante(F)
    return F

def abuela_mesa(F, t, dormida=True, gris=0.0, **kw):
    hx, hy = AC[0], AC[1] + (math.sin(t * 1.3) * AR * 0.025 if dormida else 0.0)
    F.ellipse((hx, hy + AR * 2.05), AR * 1.65, AR * 0.95, fill=CAMISON)
    F.rect(hx - AR * 1.65, hy + AR * 2.05, hx + AR * 1.65, MESA, fill=CAMISON)
    from escenas3am55 import chal
    if dormida: cara_dormida(F, (hx, hy), AR, t, gris=gris, **kw)
    else: cara_ab(F, (hx, hy), AR, t, mono=True, **kw)
    chal(F, (hx, hy), AR)

def reflejo_ab(G, t, ancha=0.9, gris=0.3, mano=(0.0, 1.0), conuva=True, mira=(0.15, 0.1), ojos=True):
    """la abuela del vidrio: despierta, ojos sin brillo, sonrisa de más. mano=(q, sube): q 0-1 entre el frutero (0) y
    ofrecértela (1)"""
    hx, hy = RC
    G.ellipse((hx, hy + RR * 2.05), RR * 1.65, RR * 0.95, fill=_osc(CAMISON, 0.9))
    G.rect(hx - RR * 1.65, hy + RR * 2.05, hx + RR * 1.65, 1440, fill=_osc(CAMISON, 0.9))
    from escenas3am55 import chal
    if ojos: cara_ab(G, RC, RR, t, mono=False, ancha=ancha, gris=gris, ojos_vivos=False, mira=mira)   # despierta: el pelo suelto
    else: cara_dormida(G, RC, RR, t, gris=gris)
    chal(G, RC, RR)
    piel = _mix(PIEL, GRISP, gris)
    q, s = mano
    hand = (lerp(hx - RR * 0.2, hx - RR * 1.25, s), lerp(1370, hy + RR * 0.75, s))
    if q < 0.5: hand = (lerp(900, hand[0], s), lerp(1360, hand[1], s))
    brazo_uva(G, (hx - RR * 1.35, hy + RR * 1.85), hand, RR, piel, conuva=conuva, ang=-15)

def luz(img, F, amb=0.45, fa=1.0, fr=1.0, extra=()):
    L = [(*_scr(F, AC[0], AC[1] - 200), 700 * F.z, 0.9 * fa, CALIDO), (*_scr(F, *RC), 480 * F.z, 0.85 * fr, FRIO),
         (*_scr(F, 790, WY0 - 60), 900 * F.z, 0.35, (255, 160, 150)), (*_scr(F, *PLATO), 380 * F.z, 0.45, CALIDO)]
    return _luces_multi(img, L + list(extra), amb=amb)

def _badge(d, p, txt="3:00", y=280):
    if p <= 0: return
    d.rounded_rectangle((540 - 150 * p, y - 50, 540 + 150 * p, y + 50), 26, fill=(0, 0, 0))
    if p > 0.6: d.text((540, y), txt, font=font(76), fill=ROJO, anchor="mm")

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 ALGUIEN"), 200, 64, (255, 255, 255)), (tr("CUENTA LA UVA 13…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE LA"), 420, 110, (255, 40, 50)), (tr("COMAS"), 560, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LA HABRÍAS PROBADO?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def ventana(t, D, fi):
    """primer fotograma: la abuela dormida, grande, rezando; en el vidrio, su reflejo despierto, gris, con la sonrisa de
    más, te ofrece una uva"""
    k = ease(seg(t, 0, D))
    F = comedor_ventana(t, dict(x=lerp(560, 575, k), y=lerp(1060, 1040, k), z=lerp(1.04, 1.1, k)),
                        dentro=lambda G: reflejo_ab(G, t, ancha=0.9, gris=0.35),
                        delante=lambda F: (abuela_mesa(F, t), manos_rezo(F, (AC[0] + 20, MESA - 30), AR)))
    img = luz(F.finish(), F, amb=0.5)
    return img, dict(grain=6, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def doce(t, D, fi):
    """el recuerdo: medianoche, luz cálida y fuegos; la abuela, despierta y sonriente, levanta una uva. 12 UVAS / LA 13
    ES PARA LOS MUERTOS. Su reflejo, normal"""
    k = ease(seg(t, 0, D))
    def ab(F):
        abuela_mesa(F, t, dormida=False, sonrisa=1.0, mira=(0.4, -0.1))
        brazo_uva(F, (AC[0] + AR * 1.35, AC[1] + AR * 1.85), (AC[0] + AR * 1.25, AC[1] + AR * 0.6), AR, PIEL, ang=15)
    def dentro(G):
        from escenas3am55 import chal
        G.ellipse((RC[0], RC[1] + RR * 2.05), RR * 1.65, RR * 0.95, fill=_osc(CAMISON, 0.9))
        G.rect(RC[0] - RR * 1.65, RC[1] + RR * 2.05, RC[0] + RR * 1.65, 1440, fill=_osc(CAMISON, 0.9))
        cara_ab(G, RC, RR, t, mono=True, sonrisa=1.0, mira=(-0.3, -0.1))
        chal(G, RC, RR)
        brazo_uva(G, (RC[0] - RR * 1.35, RC[1] + RR * 1.85), (RC[0] - RR * 1.25, RC[1] + RR * 0.6), RR, PIEL, ang=-15)
    F = comedor_ventana(t, dict(x=560, y=lerp(1040, 1020, k), z=lerp(1.0, 1.05, k)), noche=0.0, fuegos=1.0, refl=0.4,
                        dentro=dentro, delante=ab)
    img = luz(F.finish(), F, amb=0.75)
    p1 = ease_back(seg(t, 0.0, 0.3)); p2 = ease_back(seg(t, D * 0.25, D * 0.37)); p3 = ease_back(seg(t, D * 0.6, D * 0.72))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 250), tr("MEDIANOCHE"), p1, col=(255, 255, 255), fs=70)
        _pop(d, (540, 1250), tr("12 UVAS"), p2, col=AMAR, fs=110)
        if p3 > 0:
            d.rounded_rectangle((540 - 470 * p3, 1340, 540 + 470 * p3, 1470), 34, fill=(0, 0, 0))
            if p3 > 0.6: d.text((540, 1405), tr("LA 13 ES PARA LOS MUERTOS"), font=font(58), fill=ROJO, anchor="mm")
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 170, 90), 0.1))

def bajas(t, D, fi):
    """3:00: plano abierto del comedor a oscuras; la abuela dormida en la mesa, rezando con los ojos cerrados; en el
    vidrio, su reflejo también dormido… todavía"""
    k = ease(seg(t, 0, D))
    F = comedor_ventana(t, dict(x=lerp(600, 580, k), y=lerp(1220, 1160, k), z=lerp(0.74, 0.82, k)),
                        dentro=lambda G: (reflejo_ab(G, t, ojos=False, gris=0.0, mano=(0.0, 0.0), conuva=False), tu_reflejo(G, YC, YR, t, miedo=0.4, mira=(-0.4, 0.0))),
                        delante=lambda F: (abuela_mesa(F, t), manos_rezo(F, (AC[0] + 20, MESA - 30), AR)))
    img = luz(F.finish(), F, amb=0.34)
    p = ease_back(seg(t, 0.1, 0.4))
    def ov(im):
        _badge(ImageDraw.Draw(im), p); return im
    return img, dict(grain=8, overlay=ov, dark=0.05)

def cuenta(t, D, fi):
    """primer plano del vidrio: el reflejo abre los ojos (la abuela de verdad sigue dormida, a la izquierda) y cuenta:
    toma uvas del frutero reflejado, una a una. 10… 11… 12…"""
    k = ease(seg(t, 0, D)); ab = t > D * 0.5
    cyc = (t * 1.3) % 1
    s = ease(clamp(abs(cyc - 0.5) * 2.2))
    F = comedor_ventana(t, dict(x=lerp(760, 790, k), y=lerp(1060, 1040, k), z=lerp(1.45, 1.62, k)),
                        dentro=lambda G: reflejo_ab(G, t, ojos=ab, ancha=0.5 * seg(t, D * 0.5, D * 0.8), gris=0.25, mano=(0.0, 1 - s if ab else 0.0), conuva=ab and cyc > 0.5, mira=(0.3, 0.2)),
                        delante=lambda F: abuela_mesa(F, t))
    img = luz(F.finish(), F, amb=0.38, fa=0.5)
    n = int(clamp((t - D * 0.6) / (D * 0.36)) * 3)
    def ov(im):
        d = ImageDraw.Draw(im)
        for i in range(n if t > D * 0.6 else 0):
            _pop(d, (300 + i * 240, 1560), str(10 + i), 1.0, col=(255, 255, 255) if i < 2 else AMAR, fs=110)
        return im
    hit = max(0.0, 1 - abs(t - D * 0.5) / 0.1)
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.04 * seg(t, D * 0.5, D)), dark=0.05, flash=((255, 255, 255), 0.25 * hit))

def trece(t, D, fi):
    """el reflejo levanta una uva más, la sonrisa se estira, la acerca al vidrio, hacia ti: TRECE"""
    k = ease(seg(t, 0, D)); s = ease(seg(t, 0, D * 0.35)); g = seg(t, D * 0.35, D * 0.7)
    F = comedor_ventana(t, dict(x=lerp(720, 740, k), y=lerp(1000, 980, k), z=lerp(1.75, 2.1, k)),
                        dentro=lambda G: reflejo_ab(G, t, ancha=lerp(0.6, 1.0, g), gris=0.3 + 0.15 * g, mano=(1.0, s), mira=(0.0, 0.05)),
                        delante=lambda F: abuela_mesa(F, t))
    img = luz(F.finish(), F, amb=0.36, fa=0.4)
    p = ease_back(seg(t, D * 0.72, D * 0.8))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 300), "13", p * (1 + 0.04 * math.sin(t * 20)), col=ROJO, fs=230); return im
    hit = max(0.0, 1 - abs(t - D * 0.73) / 0.12)
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.07 * g), dark=0.06, flash=((255, 255, 255), 0.2 * hit))

def plato(t, D, fi):
    """bajas la mirada a tu plato vacío… y hay una uva: aparece, brillando. Detrás, en el vidrio, la mano vacía"""
    k = ease(seg(t, 0, D)); u = seg(t, D * 0.35, D * 0.5)
    F = comedor_ventana(t, dict(x=lerp(800, 810, k), y=lerp(1500, 1560, k), z=lerp(1.25, 1.55, k)), plato_uva=u,
                        dentro=lambda G: reflejo_ab(G, t, ancha=1.0, gris=0.45, mano=(1.0, 1.0), conuva=False, mira=(0.0, 0.4)),
                        delante=lambda F: abuela_mesa(F, t))
    img = luz(F.finish(), F, amb=0.36, extra=[(*_scr(F, *PLATO), 300 * F.z, 0.5 * u, (200, 255, 160))])
    return img, dict(grain=8, dark=0.06, tint=((255, 0, 30), 0.03 * u))

def giro(t, D, fi):
    """giro: tú no la tocas (la uva sigue en tu plato)… pero en el vidrio tu reflejo, con los ojos en blanco y la
    sonrisa ancha, está masticando la uva. La abuela de verdad sigue rezando, dormida"""
    to = D * 0.42                                                     # "…pero en el vidrio"
    m = seg(t, to, to + 0.35)
    push = ease(seg(t, to, D))
    cam = dict(x=lerp(800, YC[0] - 40, push), y=lerp(1300, YC[1] + 40, push), z=lerp(0.95, 2.4, push))
    F = comedor_ventana(t, cam, plato_uva=1.0,
                        dentro=lambda G: (reflejo_ab(G, t, ancha=1.0, gris=0.45, mano=(1.0, 0.3), conuva=False, mira=(0.6, 0.0)),
                                          tu_reflejo(G, YC, YR, t, miedo=1.0, mastica=m, mira=(-0.3, 0.2))),
                        delante=lambda F: (abuela_mesa(F, t), manos_rezo(F, (AC[0] + 20, MESA - 30), AR)))
    img = luz(F.finish(), F, amb=0.36, extra=[(*_scr(F, *YC), 300 * F.z, 0.7, FRIO)])
    hit = max(0.0, 1 - abs(t - (to + 0.05)) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.1 * m), flash=((255, 255, 255), 0.3 * hit),
                     glitch=0.3 if abs(t - (to + 0.05)) < 0.07 else 0.0)

def final(t, D, fi):
    """penumbra roja: en el vidrio, el reflejo de la abuela sonriendo y tu reflejo masticando; la abuela dormida. La regla"""
    F = comedor_ventana(t, dict(x=640, y=1250, z=0.9), plato_uva=1.0,
                        dentro=lambda G: (reflejo_ab(G, t, ancha=1.0, gris=0.5, mano=(1.0, 0.3), conuva=False, mira=(0.6, 0.0)),
                                          tu_reflejo(G, YC, YR, t, mastica=1.0)),
                        delante=lambda F: abuela_mesa(F, t))
    img = luz(F.finish(), F, amb=0.36, extra=[(*_scr(F, *YC), 300 * F.z, 0.7, FRIO)])
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.16 * pp if pp > 0 else 0.08), dark=0.18,
                     glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(ventana=ventana, doce=doce, bajas=bajas, cuenta=cuenta, trece=trece, plato=plato, giro=giro, final=final)
PAUSA = dict(ventana=0.2, doce=0.2, bajas=0.2, cuenta=0.25, trece=0.3, plato=0.3, giro=0.5, final=1.2)
