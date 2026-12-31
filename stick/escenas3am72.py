"""Si oyes esto a las 3AM — 72: "La niñera dormida". Tus papás salieron. A medianoche, antes de dormirse en el sofá, la
niñera te dijo: "Aquí nadie grita" (pista). A las tres ronca con la boca abierta… pero en el vidrio oscuro de la ventana
su reflejo está de pie, despierto, con la sonrisa demasiado ancha, y se lleva un dedo a la boca: "Shhh". Mamá te escribe:
"¿Ya se fue la niñera? Nos dijo que se iba a las once". Miras el sofá: está vacío. Giro: en el vidrio ves tu reflejo… y
detrás de ti, ella, tapándote la boca con una mano gris.
Piezas nuevas reutilizables: cara_nin (la niñera: melena pelirroja con coleta y diadema; dormida, roncando, o despierta
con ojos sin brillo y sonrisa de más), ninera_sofa (sentada en el sofá con la manta), reflejo_nin (de pie, en el vidrio,
haciendo "shhh" con el dedo), sala_ventana (sala con el sofá a la izquierda, lámpara de pie y una ventana grande de noche
que hace de espejo: lo reflejado se dibuja aparte y se recorta con el vidrio), tu_boca (tú, de busto, y una mano gris que
te tapa la boca desde atrás)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am48 import cara_vc, GENTE, NOCHE
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
FRIO = (150, 180, 255)
PARED = (132, 108, 96)
SOFA = (64, 92, 84)
MANTA = (150, 60, 80)
PISO = (78, 54, 40)
PELO_N = (168, 72, 38)          # la niñera: pelirroja
PIEL_N = (238, 208, 186)
SUETER = (226, 172, 60)
DIADEMA = (60, 120, 220)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

MC, MR = (300, 900), 172                 # la niñera, sentada y dormida
RC, RR = (835, 800), 162                 # su reflejo, de pie en el vidrio
SEAT = 1330
WX0, WY0, WX1, WY1 = 610, 440, 1050, 1420  # el vidrio de la ventana
LAMP = (70, 660)                         # la pantalla de la lámpara de pie

# ---------- piezas ----------
def cara_nin(F, c, r, t, ojos=0.0, ladea=0.0, noche=0.0, ronca=0.0, ancha=0.0, gris=0.0, muertos=False, sonrisa=0.0,
             mira=(0.0, 0.0), miedo=0.0):
    """la niñera (cara_vc con melena pelirroja, coleta y diadema). ronca 0-1: boca abierta que respira; ancha 0-1:
    sonrisa demasiado ancha con todos los dientes; muertos: ojos abiertos sin brillo, pupila diminuta"""
    hx, hy = c
    a = math.radians(ladea * 16)
    def R(dx, dy): return (hx + dx * math.cos(a) - dy * math.sin(a), hy + dx * math.sin(a) + dy * math.cos(a))
    piel = _mix(PIEL_N, GRISP, gris)
    pelo = _mix(PELO_N, NOCHE, 0.55 * noche)
    F.ellipse(R(r * 1.05, r * 0.5), r * 0.3, r * 0.8, fill=_osc(pelo, 0.9))                         # la coleta
    old = GENTE["mama"]
    GENTE["mama"] = dict(old, pelo=PELO_N, piel=piel, ropa=SUETER)
    try:
        cara_vc(F, c, r, t, "mama", ojos=1.0 if muertos else ojos, miedo=miedo, sonrisa=sonrisa if ancha < 0.05 else 0.0,
                noche=noche, ladea=ladea, mira=mira)
    finally:
        GENTE["mama"] = old
    F.arc(R(0, -r * 0.1), r * 0.9, 205 + ladea * 16, 335 + ladea * 16, _mix(DIADEMA, NOCHE, 0.5 * noche), r * 0.1)
    pc = _mix(piel, NOCHE, 0.2 * noche)
    my = r * 0.66
    if ronca > 0.02:
        o = 0.5 + 0.5 * math.sin(t * 2.6)
        F.ellipse(R(0, my), r * 0.16, r * (0.07 + 0.1 * o) * ronca, fill=(70, 22, 30))
    if ancha > 0.05:
        w_ = r * lerp(0.28, 0.62, ancha)
        cx_, cy_ = R(0, my)
        F.ellipse((cx_, cy_ - r * 0.02), w_ * 1.05, r * 0.2, fill=pc)
        F.d.chord([*F.P(cx_ - w_, cy_ - r * 0.2), *F.P(cx_ + w_, cy_ + r * (0.12 + 0.18 * ancha))], 0, 180, fill=(80, 18, 28))
        F.rect(cx_ - w_ * 0.86, cy_ - r * 0.02, cx_ + w_ * 0.86, cy_ + r * 0.06, fill=(238, 234, 222))
        for k in range(1, 12):
            x = cx_ - w_ * 0.86 + k * w_ * 1.72 / 12
            F.line([(x, cy_ - r * 0.02), (x, cy_ + r * 0.06)], (150, 140, 130), r * 0.012)
    if muertos:
        for s_ in (-1, 1):
            ex, ey = R(s_ * r * 0.32, r * 0.04)
            F.ellipse((ex, ey), r * 0.17, r * 0.15, fill=(228, 228, 222), outline=(70, 50, 50), w=r * 0.02)
            F.circle((ex + mira[0] * r * 0.06, ey + mira[1] * r * 0.05), r * 0.035, fill=(10, 8, 10))

def ninera_sofa(F, t, ojos=0.0, ronca=0.0, sonrisa=0.0, noche=0.3, ladea=-0.35, dedo=0.0, c=MC, r=MR):
    """la niñera sentada (el sofá se dibuja alrededor en sala_ventana). dedo 0-1: se lleva el índice a la boca"""
    hx, hy = c
    hy += math.sin(t * 1.3) * r * 0.02 * (1 - ojos)                                                  # respira dormida
    ropa = _mix(SUETER, NOCHE, 0.5 * noche)
    F.rect(hx - r * 1.4, hy + r * 1.9, hx + r * 1.4, SEAT + 40, fill=ropa)
    cara_nin(F, (hx, hy), r, t, ojos=ojos, ladea=ladea, noche=noche, ronca=ronca, sonrisa=sonrisa)
    if dedo > 0.02:
        _dedo(F, (hx, hy), r, dedo, ropa, _mix(PIEL_N, NOCHE, 0.2 * noche))

def _dedo(F, c, r, q, ropa, piel, lado=-1, gris_u=False):
    """brazo que sube y lleva el índice a los labios ("shhh")"""
    hx, hy = c
    q = ease(q)
    sh = (hx + lado * r * 1.3, hy + r * 2.1)
    hand = (lerp(hx + lado * r * 1.5, hx + lado * r * 0.08, q), lerp(hy + r * 4.0, hy + r * 1.08, q))
    el = (hx + lado * r * lerp(1.9, 1.1, q), lerp(hy + r * 3.4, hy + r * 2.9, q))
    F.line([sh, el, hand], _osc(ropa, 0.92), r * 0.38)
    F.ellipse(hand, r * 0.22, r * 0.2, fill=piel, outline=_osc(piel, 0.7), w=r * 0.02)
    if q > 0.6:
        tip = (lerp(hand[0], hx, 0.9), hy + r * 0.42)
        F.line([(hand[0], hand[1] - r * 0.1), tip], piel, r * 0.1)
        F.circle(tip, r * 0.05, fill=_osc(piel, 0.92))
        if gris_u: F.ellipse((tip[0], tip[1] - r * 0.02), r * 0.035, r * 0.05, fill=(90, 90, 96))     # uña oscura

def reflejo_nin(G, t, ancha=1.0, gris=0.4, dedo=1.0, mira=(0.0, 0.1), c=RC, r=RR, ladea=0.12):
    """la niñera del vidrio: de pie, despierta, ojos sin brillo, sonrisa de más y el dedo en la boca"""
    hx, hy = c
    ropa = _osc(SUETER, 0.85)
    piel = _mix(PIEL_N, GRISP, gris)
    G.poly([(hx - r * 1.35, hy + r * 1.9), (hx + r * 1.35, hy + r * 1.9), (hx + r * 1.5, 1500), (hx - r * 1.5, 1500)], fill=ropa)
    G.line([(hx + r * 1.3, hy + r * 2.1), (hx + r * 1.55, hy + r * 3.4), (hx + r * 1.5, hy + r * 4.4)], _osc(ropa, 0.92), r * 0.38)
    G.circle((hx + r * 1.5, hy + r * 4.5), r * 0.22, fill=piel)
    cara_nin(G, c, r, t, ladea=ladea, ancha=ancha, gris=gris, muertos=True, mira=mira)
    if dedo > 0.02: _dedo(G, c, r, dedo, ropa, piel, gris_u=True)

def tu_boca(F, c, r, t, mano=1.0, miedo=1.0, gris=0.75):
    """tú, de busto, con los ojos muy abiertos; mano 0-1: una mano gris, desde atrás, te tapa la boca"""
    hx, hy = c
    F.rect(hx - r * 1.5, hy + r * 1.9, hx + r * 1.5, hy + r * 6, fill=_osc(GENTE["tu"]["ropa"], 0.9))
    cara_vc(F, c, r, t, "tu", ojos=1.0, miedo=miedo, tiembla=1.0, noche=0.15, mira=(-0.5, 0.0))
    if mano > 0.02:
        q = ease(mano)
        piel = _mix(PIEL_N, GRISP, gris)
        hand = (lerp(hx + r * 2.4, hx + r * 0.05, q), lerp(hy + r * 2.2, hy + r * 0.68, q))
        F.line([(hx + r * 2.6, hy + r * 3.2), (hx + r * 1.4, hy + r * 1.5), hand], _osc(SUETER, 0.8), r * 0.4)
        for k in range(4):                                                                         # dedos largos, hasta la mejilla
            y = hand[1] - r * 0.2 + k * r * 0.13
            F.line([(hand[0] - r * 0.1, y), (hand[0] - r * 0.8, y + r * 0.04)], (40, 40, 46), r * 0.14)
            F.line([(hand[0] - r * 0.1, y), (hand[0] - r * 0.8, y + r * 0.04)], piel, r * 0.1)
            F.ellipse((hand[0] - r * 0.82, y + r * 0.04), r * 0.06, r * 0.045, fill=(60, 60, 66))   # uñas oscuras
        F.ellipse(hand, r * 0.42, r * 0.3, fill=piel, outline=(40, 40, 46), w=r * 0.035)
        for k in range(3): F.arc((hand[0] - r * 0.2 + k * r * 0.14, hand[1] - r * 0.05), r * 0.06, 200, 340, _osc(piel, 0.7), r * 0.02)

# ---------- la sala con la ventana ----------
def sala_ventana(t, cam, nin=None, dentro=None, refl=0.75, noche=1.0, vacio=False, lamp=1.0, ciudad=1.0):
    """sala de noche: pared, lámpara de pie, el sofá a la izquierda (nin = kwargs de ninera_sofa, None = no está) y una
    ventana grande a la derecha que de noche hace de espejo. dentro(G) dibuja lo reflejado; refl = cuánto se ve.
    vacio: el sofá con la manta caída y el hueco del cuerpo"""
    F = Frame(gradient((40, 30, 30), (14, 10, 12)), cam)
    pared = _mix(PARED, (60, 48, 50), 0.5 * noche)
    F.rect(-2000, -2000, 3000, 1500, fill=pared)
    for i in range(-12, 24): F.line([(i * 120, -2000), (i * 120, 1500)], _osc(pared, 1.06), 10)
    F.rect(-2000, 1500, 3000, 4000, fill=PISO)
    for j in range(6): F.line([(-2000, 1560 + j * 90), (3000, 1560 + j * 90)], _osc(PISO, 0.8), 5)
    # la ventana: lo de dentro del vidrio
    G = Frame(Image.new("RGB", F.img.size, (30, 26, 30)), dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy))
    G.rect(-2000, -2000, 3000, 4000, fill=_osc(pared, 0.7))
    for i in range(-12, 24): G.line([(i * 120 + 40, -2000), (i * 120 + 40, 1500)], _osc(pared, 0.76), 10)
    G.circle((1010, 640), 60, fill=_mix(_osc(pared, 0.7), (255, 220, 160), 0.7 * lamp))            # la lámpara reflejada
    G.rect(-2000, 1300, 3000, 4000, fill=_osc(SOFA, 0.7))                                           # el sofá reflejado
    if dentro: dentro(G)
    N = Frame(gradient((10, 16, 36), (22, 28, 50)), dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy))
    rnd = random.Random(5)
    for i in range(26): N.circle((rnd.uniform(WX0, WX1), rnd.uniform(WY0, WY0 + 420)), rnd.uniform(2, 4), fill=(200, 210, 240))
    for i in range(12): N.rect(WX0 + i * 38, WY1 - rnd.uniform(90, 280), WX0 + i * 38 + 32, WY1, fill=(16, 18, 30))
    for i in range(9):
        x, y = WX0 + 20 + i * 48, WY1 - 70 - rnd.uniform(0, 150)
        N.rect(x, y, x + 10, y + 12, fill=_mix((16, 18, 30), (255, 210, 120), ciudad))
    vid = Image.blend(N.img, G.img, refl)
    mk = Image.new("L", F.img.size, 0)
    ImageDraw.Draw(mk).rectangle([*F.P(WX0, WY0), *F.P(WX1, WY1)], fill=255)
    F.img.paste(vid, (0, 0), mk)
    F.d = ImageDraw.Draw(F.img)
    F.line([(WX0 + 40, WY0 + 170), (WX0 + 160, WY0 + 50)], (170, 190, 230), 5)                       # brillos del vidrio
    F.line([(WX1 - 130, WY1 - 50), (WX1 - 40, WY1 - 140)], (170, 190, 230), 4)
    F.rect(WX0 - 18, WY0 - 18, WX1 + 18, WY1 + 18, outline=(232, 228, 218), w=22)
    F.line([(lerp(WX0, WX1, 0.5), WY0), (lerp(WX0, WX1, 0.5), WY0 + 30)], (232, 228, 218), 10)
    F.rect(WX0 - 40, WY1 + 10, WX1 + 40, WY1 + 44, fill=(232, 228, 218))                             # el alféizar
    # la lámpara de pie
    F.rect(LAMP[0] - 8, LAMP[1] + 40, LAMP[0] + 8, 1500, fill=(50, 40, 34))
    F.poly([(LAMP[0] - 80, LAMP[1] + 50), (LAMP[0] + 80, LAMP[1] + 50), (LAMP[0] + 52, LAMP[1] - 60), (LAMP[0] - 52, LAMP[1] - 60)],
           fill=_mix((90, 70, 50), (255, 226, 170), lamp))
    # el sofá: respaldo, ella, asiento, brazos
    F.rect(-60, 1060, 640, 1340, fill=SOFA, outline=_osc(SOFA, 0.6), w=6)
    F.line([(300, 1080), (300, 1320)], _osc(SOFA, 0.75), 6)
    if nin is not None: ninera_sofa(F, t, **nin)
    if vacio:                                                                                       # el hueco donde estaba
        F.ellipse((MC[0], 1250), 190, 90, fill=_osc(SOFA, 0.78))
    F.rect(-60, SEAT, 640, 1480, fill=_osc(SOFA, 1.12), outline=_osc(SOFA, 0.6), w=6)
    if vacio: F.ellipse((MC[0] + 10, SEAT + 30), 200, 34, fill=_osc(SOFA, 0.9))
    for x0 in (-120, 560):
        F.rect(x0, 1160, x0 + 130, 1480, fill=_osc(SOFA, 0.92), outline=_osc(SOFA, 0.6), w=6)
        F.ellipse((x0 + 65, 1160), 70, 38, fill=_osc(SOFA, 1.05))
    for x in (0, 590): F.rect(x - 16, 1480, x + 16, 1540, fill=(40, 26, 20))
    if nin is not None:                                                                             # la manta en el regazo
        F.poly([(MC[0] - MR * 1.6, SEAT - 40), (MC[0] + MR * 1.7, SEAT - 30), (MC[0] + MR * 1.9, 1500), (MC[0] - MR * 1.8, 1510)], fill=MANTA)
        for k in range(4): F.line([(MC[0] - MR * 1.4 + k * MR * 0.9, SEAT - 30), (MC[0] - MR * 1.5 + k * MR * 1.0, 1500)], _osc(MANTA, 0.8), 6)
    elif vacio:                                                                                     # la manta, caída al suelo
        F.poly([(MC[0] - 120, SEAT + 20), (MC[0] + 260, SEAT + 40), (MC[0] + 330, 1600), (MC[0] - 220, 1620)], fill=MANTA)
        for k in range(4): F.line([(MC[0] - 80 + k * 100, SEAT + 40), (MC[0] - 160 + k * 130, 1600)], _osc(MANTA, 0.8), 6)
    return F

def luz(img, F, amb=0.42, lamp=1.0, cara=0.55, vidrio=0.5, extra=()):
    L_ = [(*_scr(F, LAMP[0], LAMP[1] + 100), 1300 * F.z, 0.85 * lamp, CALIDO),
          (*_scr(F, MC[0], MC[1]), 420 * F.z, cara, (255, 220, 190)),
          (*_scr(F, RC[0], RC[1] + 100), 520 * F.z, vidrio, FRIO)] + list(extra)
    return _luces_multi(img, L_, amb=amb)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 UN REFLEJO"), 200, 64, (255, 255, 255)), (tr("TE PIDE SILENCIO…"), 280, 64, (255, 255, 255)),
                             (tr("GRITA"), 470, 200, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ HABRÍAS GRITADO?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _badge(d, p, txt="3:00", y=250):
    if p <= 0: return
    d.rounded_rectangle((540 - 150 * p, y - 50, 540 + 150 * p, y + 50), 26, fill=(0, 0, 0))
    if p > 0.6: d.text((540, y), txt, font=font(76), fill=ROJO, anchor="mm")

def celular(img, t, p, x0=500, y0=520, w=520, h=780, hora="3:02", vib=0.0,
            texto=("¿Ya se fue la niñera?", "Nos dijo que se iba", "a las 11.")):
    """tu celular en primer plano con el mensaje de mamá (p = aparece)"""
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
    d.text((sx0 + 120, sy0 + 122), tr("en la fiesta"), font=font(26), fill=(150, 220, 160), anchor="lm")
    if p > 0:
        a = ease_back(p)
        bw, bh = (sx1 - sx0 - 40), 70 + 62 * len(texto)
        by0 = sy0 + 200
        d.rounded_rectangle((sx0 + 20, by0, sx0 + 20 + bw * a, by0 + bh * a), 30, fill=(44, 48, 62), outline=(110, 112, 124), width=3)
        if a > 0.7:
            for i, ln in enumerate(texto):
                txt = tr(ln); fs = 40
                while fs > 24 and d.textlength(txt, font=font(fs)) > bw - 40: fs -= 2
                d.text((sx0 + 40, by0 + 50 + i * 62), txt, font=font(fs), fill=AMAR if i == len(texto) - 1 else (255, 255, 255), anchor="lm")
            d.text((sx0 + 20 + bw - 24, by0 + bh - 24), hora, font=font(24), fill=(170, 176, 190), anchor="rm")
    piel = GENTE["tu"]["piel"]
    for j in range(3):
        fy = y0 + h * (0.5 + j * 0.12)
        d.rounded_rectangle((x1 - 30, fy, x1 + 40, fy + h * 0.09), 26, fill=piel, outline=(150, 120, 100), width=3)
    d.rounded_rectangle((x0 - 34, y0 + h * 0.6, x0 + 30, y0 + h * 0.78), 26, fill=piel, outline=(150, 120, 100), width=3)
    return img

def zzz(d, x, y, t, k=1.0):
    if k <= 0: return
    for i in range(3):
        q = (t * 0.5 + i / 3) % 1
        d.text((x + q * 140, y - q * 220), "Z", font=font(int((44 + 40 * q) * k)), fill=(220, 230, 255), anchor="mm",
               stroke_width=5, stroke_fill=(0, 0, 0))

DUERME = dict(ojos=0.0, ronca=0.0, noche=0.3)

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: la niñera dormida en el sofá, grande y cálida; en el vidrio, su reflejo de pie, gris, con la
    sonrisa de más y el dedo en los labios"""
    k = ease(seg(t, 0, D))
    F = sala_ventana(t, dict(x=lerp(560, 575, k), y=lerp(990, 975, k), z=lerp(1.0, 1.06, k)), nin=DUERME,
                     dentro=lambda G: reflejo_nin(G, t, ancha=0.9, gris=0.4, dedo=1.0))
    img = luz(F.finish(), F, amb=0.5, vidrio=0.6)
    return img, dict(grain=6, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def dijo(t, D, fi):
    """recuerdo, medianoche: luz cálida, la niñera despierta y sonriente se lleva el dedo a la boca: AQUÍ NADIE GRITA.
    El vidrio, normal"""
    k = ease(seg(t, 0, D)); dd = seg(t, D * 0.3, D * 0.55)
    F = sala_ventana(t, dict(x=lerp(420, 440, k), y=lerp(1020, 1000, k), z=lerp(1.15, 1.25, k)), refl=0.35, noche=0.0,
                     nin=dict(ojos=1.0, sonrisa=0.6, noche=0.0, ladea=0.1, dedo=dd))
    img = luz(F.finish(), F, amb=0.75, cara=0.8, vidrio=0.2)
    p1 = ease_back(seg(t, 0.0, 0.3)); p2 = ease_back(seg(t, D * 0.6, D * 0.72))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 250), tr("MEDIANOCHE"), p1, col=(255, 255, 255), fs=70)
        if p2 > 0:
            d.rounded_rectangle((540 - 450 * p2, 1120, 540 + 450 * p2, 1260), 34, fill=(0, 0, 0))
            if p2 > 0.6: d.text((540, 1190), tr("AQUÍ NADIE GRITA"), font=font(76), fill=ROJO, anchor="mm")
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 170, 90), 0.1))

def ronca(t, D, fi):
    """3:00, plano abierto a oscuras: la niñera ronca con la boca abierta (Z Z Z)… y en el vidrio aparece, de pie, su
    reflejo"""
    k = ease(seg(t, 0, D)); ap = seg(t, D * 0.7, D * 0.84)
    F = sala_ventana(t, dict(x=lerp(560, 580, k), y=lerp(1120, 1080, k), z=lerp(0.86, 0.94, k)),
                     nin=dict(ojos=0.0, ronca=1.0, noche=0.35),
                     dentro=(lambda G: reflejo_nin(G, t, ancha=0.3 * ap, gris=0.35, dedo=0.0)) if ap > 0 else None,
                     refl=lerp(0.55, 0.8, ap))
    img = luz(F.finish(), F, amb=0.36, lamp=0.8, vidrio=0.6 * ap)
    p = ease_back(seg(t, 0.1, 0.4)); mx, my = _scr(F, MC[0] + 40, MC[1] - 60)
    def ov(im):
        d = ImageDraw.Draw(im); _badge(d, p); zzz(d, mx, my, t, 1 - 0.6 * ap); return im
    hit = max(0.0, 1 - abs(t - D * 0.72) / 0.1)
    return img, dict(grain=8, overlay=ov, dark=0.05, flash=((255, 255, 255), 0.22 * hit))

def shhh(t, D, fi):
    """primer plano del vidrio: el reflejo te mira, la sonrisa se estira y sube el dedo a los labios: SHHH"""
    k = ease(seg(t, 0, D)); g = seg(t, 0, D * 0.4); dd = seg(t, D * 0.33, D * 0.55)
    F = sala_ventana(t, dict(x=lerp(820, 830, k), y=lerp(1010, 990, k), z=lerp(1.55, 1.85, k)),
                     nin=dict(ojos=0.0, ronca=1.0, noche=0.35),
                     dentro=lambda G: reflejo_nin(G, t, ancha=lerp(0.4, 1.0, g), gris=0.35 + 0.15 * g, dedo=dd, mira=(-0.2, 0.15)))
    img = luz(F.finish(), F, amb=0.36, lamp=0.6, vidrio=0.75)
    p = ease_back(seg(t, D * 0.62, D * 0.7))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 300), "SHHH…", p * (1 + 0.03 * math.sin(t * 20)), col=ROJO, fs=170); return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.06 * dd), dark=0.06)

def mensaje(t, D, fi):
    """tu celular, con el mensaje de mamá; detrás, a la izquierda, la niñera sigue dormida en el sofá"""
    k = ease(seg(t, 0, D)); p = seg(t, 0.25, 0.55)
    F = sala_ventana(t, dict(x=lerp(500, 490, k), y=1040, z=lerp(1.0, 1.04, k)), nin=dict(ojos=0.0, ronca=0.6, noche=0.35),
                     dentro=lambda G: reflejo_nin(G, t, ancha=1.0, gris=0.45, dedo=1.0))
    img = luz(F.finish(), F, amb=0.3, lamp=0.6, vidrio=0.4, extra=[(810, 900, 500, 0.6, FRIO)])
    img = celular(img, t, p, vib=max(0.0, 1 - abs(t - 0.4) / 0.3))
    return img, dict(grain=7, dark=0.04)

def vacio(t, D, fi):
    """miras el sofá: vacío, con el hueco y la manta caída. En el vidrio, tampoco está"""
    k = ease(seg(t, 0, D))
    F = sala_ventana(t, dict(x=lerp(440, 470, k), y=lerp(1180, 1160, k), z=lerp(1.0, 1.12, k)), vacio=True, refl=0.7)
    img = luz(F.finish(), F, amb=0.34, lamp=0.75, cara=0.0, vidrio=0.2)
    return img, dict(grain=8, dark=0.08, tint=((40, 60, 255), 0.05))

GRAB = 0.6                         # "…tapándote la boca"
YC, YR = (780, 1110), 132           # tu reflejo en el vidrio (busto)
NC, NR = (905, 960), 125            # la cara de ella, por encima de tu hombro

def _giro_dentro(t, m, ap, ancha=1.0):
    def f(G):
        G.rect(-2000, 1300, 3000, 4000, fill=(30, 36, 40))
        if ap > 0.02:
            G.rect(NC[0] - NR * 1.3, NC[1] + NR * 1.6, NC[0] + NR * 1.4, 1500, fill=_osc(SUETER, 0.7 * ap + 0.15))
            cara_nin(G, NC, NR, t, ladea=0.25, ancha=ancha, gris=0.45, muertos=True, mira=(-0.6, 0.3))
        tu_boca(G, YC, YR, t, mano=m, miedo=1.0)
    return f

def giro(t, D, fi):
    """giro: en el vidrio, tu reflejo con los ojos muy abiertos… detrás, ella, con la sonrisa de más, y su mano gris te
    tapa la boca"""
    tg = D * GRAB
    ap = seg(t, D * 0.22, D * 0.4); m = seg(t, tg - 0.05, tg + 0.3)
    push = ease(seg(t, 0, D))
    sh = 14 * max(0.0, 1 - abs(t - tg - 0.06) / 0.25)
    cam = dict(x=lerp(830, 840, push) + sh * noise(t * 40, 2), y=lerp(1160, 1120, push), z=lerp(1.8, 2.25, push))
    F = sala_ventana(t, cam, vacio=True, refl=0.85, dentro=_giro_dentro(t, m, ap))
    img = luz(F.finish(), F, amb=0.34, cara=0.0, vidrio=0.0,
              extra=[(*_scr(F, YC[0] + 40, YC[1] - 40), 330 * F.z, 0.85, FRIO)])
    fl = 0.35 * max(0.0, 1 - abs(t - tg - 0.05) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.1 * m), flash=((255, 255, 255), fl),
                     glitch=0.3 if abs(t - tg - 0.04) < 0.06 else 0.0)

def final(t, D, fi):
    """penumbra roja: en el vidrio, tú con la mano gris en la boca y ella sonriendo detrás. La regla"""
    F = sala_ventana(t, dict(x=820, y=880, z=1.35), vacio=True, refl=0.85, dentro=_giro_dentro(t, 1.0, 1.0))
    img = luz(F.finish(), F, amb=0.36, cara=0.0, vidrio=0.0, extra=[(*_scr(F, YC[0] + 40, YC[1] - 40), 330 * F.z, 0.85, FRIO)])
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.14 if pp > 0 else 0.08), dark=0.15,
                     glitch=0.3 if pp > 0 and fi % 6 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, dijo=dijo, ronca=ronca, shhh=shhh, mensaje=mensaje, vacio=vacio, giro=giro, final=final)
PAUSA = dict(dos=0.2, dijo=0.2, ronca=0.25, shhh=0.3, mensaje=0.25, vacio=0.3, giro=0.6, final=1.0)
