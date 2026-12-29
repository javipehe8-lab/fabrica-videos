"""Si oyes esto a las 3AM — 69: "La sombra de mamá se ríe". Mamá siempre te dice: "Tu sombra solo hace lo que tú
haces" (pista). A las tres, mamá duerme sentada en el sofá, seria, con la lamparita prendida. En la pared, su sombra se
ríe con la boca enorme. La sombra ladea la cabeza… y mamá, dormida, la ladea igual. La sombra se levanta primero y mamá
se levanta detrás, con los ojos cerrados, como una marioneta. "¿Por qué no te ríes, mijo?". Giro: te tapas la boca… y en
la pared tu sombra ya se está riendo.
Piezas nuevas reutilizables: sombra_cab (la sombra de una persona en la pared, de busto: melena o pelo revuelto, que se
ríe con una boca enorme y dentada, ojos de risa o dos ojos blancos que te miran, se ladea y se levanta), mama_sofa (mamá
sentada dormida en el sofá o de pie como una marioneta, brazos colgando), sala_sombra (la sala con la lamparita a la
izquierda, el sofá y la pared donde caen las sombras), tu_tapa (tú, de busto, con las manos tapándote la boca)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am48 import cara_vc, GENTE
from escenas3am51 import _luces_multi

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 196, 130)
PARED = (178, 142, 112)
SOMB = (30, 22, 28)
HUECO = (236, 206, 172)            # la pared iluminada que se ve por la boca abierta de la sombra
SOFA = (92, 52, 64)
MANTA = (60, 96, 130)
PISO = (84, 56, 40)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

MC, MR = (360, 840), 165           # la cabeza de mamá sentada
SC, SR = (750, 745), 205           # la cabeza de su sombra en la pared
SEAT = 1330                        # el asiento del sofá
LAMP = (40, 1030)                  # la lamparita (a la izquierda)

# ---------- piezas ----------
def sombra_cab(F, c, r, t, col=SOMB, ladea=0.0, rie=0.0, ojos=0.0, pelo="mama", cuerpo=5.0, brazos=0.0):
    """la sombra de una persona en la pared, de busto. rie 0-1: echa la cabeza atrás y abre una boca enorme y dentada
    (se ve la pared por el hueco) con ojos de risa; ojos 0-1: dos ojos blancos que te miran (sustituyen a los de risa);
    ladea -1..1: inclina la cabeza; cuerpo: largo del torso en radios; brazos 0-1: los brazos se abren, dedos largos"""
    hx, hy = c
    hy += math.sin(t * 15) * r * 0.035 * rie                                                       # se sacude de risa
    a = math.radians(ladea * 18 - rie * 8)
    def R(dx, dy): return (hx + dx * math.cos(a) - dy * math.sin(a), hy + dx * math.sin(a) + dy * math.cos(a))
    F.rect(hx - r * 1.45, hy + r * 1.9, hx + r * 1.45, hy + r * cuerpo, fill=col)                     # torso
    F.ellipse((hx, hy + r * 1.95), r * 1.75, r * 0.8, fill=col)                                      # hombros
    if brazos > 0.02:
        b = ease(brazos)
        for s_ in (-1, 1):
            sh = (hx + s_ * r * 1.5, hy + r * 2.0)
            hnd = (hx + s_ * r * lerp(1.7, 2.9, b), hy + r * lerp(3.8, 1.2, b))
            F.line([sh, hnd], col, r * 0.42)
            for k in range(-2, 3):                                                                 # dedos largos
                an = math.atan2(hnd[1] - sh[1], hnd[0] - sh[0]) + k * 0.25
                F.line([hnd, (hnd[0] + math.cos(an) * r * 0.7, hnd[1] + math.sin(an) * r * 0.7)], col, r * 0.08)
    F.rect(hx - r * 0.28, hy + r * 0.7, hx + r * 0.28, hy + r * 1.5, fill=col)                       # cuello
    if pelo == "mama":
        F.ellipse(R(0, r * 0.3), r * 1.15, r * 1.35, fill=col)                                       # melena
    F.ellipse(R(0, 0), r * 0.84, r * 1.0, fill=col)
    if pelo == "tu":
        for k in range(-3, 4):
            F.poly([R(k * r * 0.22 - r * 0.14, -r * 0.8), R(k * r * 0.22 + r * 0.05, -r * 1.25), R(k * r * 0.22 + r * 0.14, -r * 0.78)], fill=col)
    if rie > 0.02:
        q = ease(rie)
        mw, mh = r * lerp(0.15, 0.62, q), r * lerp(0.05, 0.5, q)
        mc = R(0, r * lerp(0.55, 0.5, q))
        hole = _mix(SOMB, HUECO, 0.25 + 0.75 * q)
        F.ellipse(mc, mw, mh, fill=hole)
        n = 7
        for i in range(n):                                                                         # dientes dentados
            x0 = mc[0] - mw * 0.9 + i * (mw * 1.8 / n)
            F.poly([(x0, mc[1] - mh * 1.05), (x0 + mw * 1.8 / n, mc[1] - mh * 1.05), (x0 + mw * 0.9 / n, mc[1] - mh * 0.45)], fill=col)
            F.poly([(x0, mc[1] + mh * 1.05), (x0 + mw * 1.8 / n, mc[1] + mh * 1.05), (x0 + mw * 0.9 / n, mc[1] + mh * 0.5)], fill=col)
        if ojos < 0.3:                                                                             # ojos de risa: ∩ ∩
            for s_ in (-1, 1):
                F.arc(R(s_ * r * 0.34, r * 0.02), r * 0.17, 200, 340, hole, r * 0.07 * q + 1)
    if ojos > 0.02:
        o = ease(ojos)
        for s_ in (-1, 1):
            ex, ey = R(s_ * r * 0.34, -r * 0.02)
            F.ellipse((ex, ey), r * 0.16, r * 0.13 * o + 0.5, fill=(250, 250, 250))
            F.circle((ex, ey + r * 0.01), r * 0.04 * o + 0.3, fill=(10, 8, 10))

def mama_sofa(F, c, r, t, ladea=0.0, de_pie=0.0, boca=0.0, ojos=0.0, noche=0.25, sonrisa=0.0):
    """mamá en camisón con la manta. de_pie 0: sentada (el sofá se dibuja delante, ver sala_sombra); >0: de pie delante
    del sofá, brazos colgando como una marioneta. boca 0-1: una boca abierta de risa, demasiado grande (se la abre otro)"""
    hx, hy = c
    g = GENTE["mama"]; ropa = _mix(g["ropa"], (18, 24, 48), noche * 0.5); piel = _mix(g["piel"], (18, 24, 48), noche * 0.2)
    if de_pie > 0.01:
        hip = hy + r * 4.4
        sw = math.sin(t * 2.2) * r * 0.08                                                          # se balancea, colgando
        F.poly([(hx - r * 1.3, hy + r * 1.9), (hx + r * 1.3, hy + r * 1.9), (hx + r * 1.6, hip + r * 1.4), (hx - r * 1.6, hip + r * 1.4)], fill=ropa)
        for s_ in (-1, 1):
            F.line([(hx + s_ * r * 0.55, hip + r * 1.4), (hx + s_ * r * 0.6, 1830)], _osc(piel, 0.85), r * 0.36)
            sh = (hx + s_ * r * 1.35, hy + r * 2.1)
            hnd = (hx + s_ * r * 1.6 + sw, hip + r * 0.6)
            F.line([sh, hnd], ropa, r * 0.42)
            F.circle(hnd, r * 0.24, fill=piel)
    else:
        F.rect(hx - r * 1.4, hy + r * 1.9, hx + r * 1.4, SEAT + 40, fill=ropa)
    cara_vc(F, c, r, t, "mama", ojos=ojos, ladea=ladea, noche=noche, sonrisa=sonrisa)
    if boca > 0.02:
        q = ease(boca)
        a = math.radians(ladea * 16)
        mx, my = hx - r * 0.66 * math.sin(a), hy + r * 0.66 * math.cos(a)
        F.ellipse((mx, my), r * lerp(0.1, 0.45, q), r * lerp(0.04, 0.3, q), fill=(70, 16, 24))
        F.line([(mx - r * 0.36 * q, my - r * 0.2 * q), (mx + r * 0.36 * q, my - r * 0.2 * q)], (236, 232, 224), r * 0.06)

def sala_sombra(t, cam, mama=None, sombra=None, mc=MC, mr=MR, sc=SC, sr=SR, sombra2=None, lamp=1.0):
    """la sala: pared iluminada por la lamparita (izquierda), un cuadro, el sofá con mamá y su sombra en la pared.
    mama / sombra: kwargs de mama_sofa / sombra_cab (None = no se dibuja); sombra2: (c, r, kwargs) otra sombra"""
    F = Frame(gradient((40, 30, 30), (14, 10, 12)), cam)
    F.rect(-2000, -2000, 3000, 1500, fill=PARED)
    for i in range(-12, 24):                                                                      # papel tapiz
        F.line([(i * 120, -2000), (i * 120, 1500)], _osc(PARED, 1.06), 10)
    F.rect(-2000, 1500, 3000, 4000, fill=PISO)
    for j in range(6): F.line([(-2000, 1560 + j * 90), (3000, 1560 + j * 90)], _osc(PISO, 0.8), 5)
    F.rect(90, 140, 330, 420, fill=(70, 50, 36)); F.rect(112, 162, 308, 398, fill=(150, 170, 190))  # un cuadro: mamá y tú
    F.circle((175, 250), 34, fill=(238, 208, 188)); F.circle((245, 280), 26, fill=(240, 224, 206))
    F.rect(140, 300, 210, 398, fill=(225, 120, 160)); F.rect(222, 320, 270, 398, fill=(72, 98, 176))
    if sombra2 is not None:
        c2, r2, kw2 = sombra2; sombra_cab(F, c2, r2, t, **kw2)
    if sombra is not None: sombra_cab(F, sc, sr, t, **sombra)
    # el respaldo del sofá
    F.rect(40, 1060, 1040, 1340, fill=SOFA, outline=_osc(SOFA, 0.6), w=6)
    for x in (370, 710): F.line([(x, 1080), (x, 1320)], _osc(SOFA, 0.75), 6)
    pie = mama is not None and mama.get("de_pie", 0) > 0.01
    if mama is not None and not pie: mama_sofa(F, mc, mr, t, **mama)
    # asiento, brazos y patas
    F.rect(40, SEAT, 1040, 1480, fill=_osc(SOFA, 1.12), outline=_osc(SOFA, 0.6), w=6)
    F.line([(540, SEAT + 10), (540, 1470)], _osc(SOFA, 0.8), 6)
    for x0 in (-20, 960):
        F.rect(x0, 1160, x0 + 140, 1480, fill=_osc(SOFA, 0.92), outline=_osc(SOFA, 0.6), w=6)
        F.ellipse((x0 + 70, 1160), 74, 40, fill=_osc(SOFA, 1.05))
    for x in (70, 1010): F.rect(x - 16, 1480, x + 16, 1540, fill=(40, 26, 20))
    if mama is not None and not pie:                                                              # la manta en el regazo
        F.poly([(mc[0] - mr * 1.7, SEAT - 40), (mc[0] + mr * 1.8, SEAT - 30), (mc[0] + mr * 2.0, 1500), (mc[0] - mr * 1.9, 1510)], fill=MANTA)
        for k in range(4): F.line([(mc[0] - mr * 1.5 + k * mr * 0.9, SEAT - 30), (mc[0] - mr * 1.6 + k * mr * 1.0, 1500)], _osc(MANTA, 0.8), 6)
    elif pie:
        F.poly([(mc[0] - 260, SEAT - 10), (mc[0] + 300, SEAT), (mc[0] + 320, 1500), (mc[0] - 280, 1500)], fill=MANTA)  # la manta, caída
    # la lamparita de la mesita
    F.rect(-60, 1180, 150, 1500, fill=(70, 46, 32), outline=(40, 26, 18), w=5)
    F.rect(30, 1000, 46, 1180, fill=(60, 50, 40))
    F.poly([(-30, 1000), (110, 1000), (80, 880), (0, 880)], fill=_mix((90, 70, 50), (255, 226, 170), lamp))
    if pie: mama_sofa(F, mc, mr, t, **mama)
    return F

def luz(img, F, amb=0.42, lamp=1.0, cara=0.6, mc=MC, extra=()):
    L_ = [(*_scr(F, LAMP[0], LAMP[1] - 100), 1500 * F.z, 0.85 * lamp, CALIDO),
          (*_scr(F, mc[0], mc[1]), 420 * F.z, cara, (255, 220, 190))] + list(extra)
    return _luces_multi(img, L_, amb=amb)

def tu_tapa(F, c, r, t, tapa=1.0, miedo=1.0):
    """tú, de busto, mirando a la cámara con los ojos muy abiertos y las manos tapándote la boca"""
    hx, hy = c
    piel = GENTE["tu"]["piel"]
    F.rect(hx - r * 1.5, hy + r * 1.9, hx + r * 1.5, hy + r * 5, fill=_osc(GENTE["tu"]["ropa"], 0.9))
    cara_vc(F, c, r, t, "tu", ojos=1.0, miedo=miedo, tiembla=1.0, noche=0.15)
    if tapa > 0.02:
        q = ease(tapa)
        for s_ in (-1, 1):
            hnd = (hx + s_ * r * 0.2, lerp(hy + r * 2.6, hy + r * 0.64, q))
            F.line([(hx + s_ * r * 0.9, hy + r * 4.5), hnd], _osc(GENTE["tu"]["ropa"], 0.8), r * 0.42)
            F.ellipse(hnd, r * 0.32, r * 0.25, fill=piel, outline=_osc(piel, 0.7), w=r * 0.03)
            for k in range(3): F.line([(hnd[0] - r * 0.22, hnd[1] - r * 0.1 + k * r * 0.1), (hnd[0] + r * 0.22, hnd[1] - r * 0.1 + k * r * 0.1)], _osc(piel, 0.75), r * 0.025)

def jiji(d, x, y, t, k=1.0, fs=60):
    """'ji ji ji' que sale de la boca de la sombra"""
    if k <= 0: return
    for i in range(3):
        q = (t * 0.8 + i / 3) % 1
        d.text((x + 150 + q * 160, y - 120 - q * 200 + i * 6), "JI", font=font(int(fs * (0.7 + 0.5 * q) * k)), fill=(255, 255, 255),
               anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 LA SOMBRA"), 200, 64, (255, 255, 255)), (tr("DE MAMÁ SE RÍE…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE RÍAS"), 420, 120, (255, 40, 50)), (tr("CON ELLA"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ HABRÍAS AGUANTADO?")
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

DUERME = dict(ladea=-0.35, ojos=0.0)

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: mamá dormida en el sofá, seria, grande; en la pared, su sombra riéndose con la boca enorme"""
    k = ease(seg(t, 0, D))
    F = sala_sombra(t, dict(x=lerp(560, 565, k), y=lerp(915, 905, k), z=lerp(1.0, 1.06, k)), mama=DUERME,
                    sombra=dict(ladea=-0.2, rie=1.0))
    img = luz(F.finish(), F, amb=0.5, cara=0.9)
    sx, sy = _scr(F, SC[0], SC[1] + SR * 0.5)
    def ov(im):
        jiji(ImageDraw.Draw(im), sx, sy, t, 1.0 if t > 2.0 else 0.0, fs=64)
        return im
    return img, dict(grain=6, overlay=ov, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def dice(t, D, fi):
    """el recuerdo, de tarde: mamá despierta y sonriente en el sofá; su sombra, normal, hace lo mismo que ella"""
    k = ease(seg(t, 0, D)); lad = 0.4 * math.sin(t * 2.0)
    F = sala_sombra(t, dict(x=lerp(520, 540, k), y=lerp(1000, 980, k), z=lerp(1.12, 1.2, k)),
                    mama=dict(ladea=lad, ojos=1.0, sonrisa=0.6, noche=0.0), sombra=dict(ladea=lad * 1.1))
    img = luz(F.finish(), F, amb=0.75, cara=0.6)
    p1 = ease_back(seg(t, 0.1, 0.4)); p2 = ease_back(seg(t, D * 0.4, D * 0.55))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), tr("TU SOMBRA"), p1, col=AMAR, fs=110)
        _pop(d, (540, 420), tr("HACE LO QUE TÚ HACES"), p2, col=(255, 255, 255), fs=72)
        return im
    return img, dict(grain=4, overlay=ov)

def risa(t, D, fi):
    """3:00, más oscuro: mamá dormida, seria; la sombra empieza a reírse, la boca se abre poco a poco"""
    k = ease(seg(t, 0, D)); r_ = seg(t, D * 0.2, D * 0.8)
    F = sala_sombra(t, dict(x=lerp(540, 620, k), y=lerp(980, 900, k), z=lerp(1.0, 1.3, k)), mama=DUERME,
                    sombra=dict(ladea=-0.2, rie=r_))
    img = luz(F.finish(), F, amb=0.38, lamp=0.8, cara=0.6)
    sx, sy = _scr(F, SC[0], SC[1] + SR * 0.5)
    p = ease_back(seg(t, 0.05, 0.35))
    def ov(im):
        d = ImageDraw.Draw(im)
        _badge(d, p)
        jiji(d, sx, sy, t, r_, fs=62)
        return im
    return img, dict(grain=7, overlay=ov)

def ladea(t, D, fi):
    """de cerca: la sombra ladea la cabeza primero; un instante después, mamá dormida la ladea igual"""
    k = ease(seg(t, 0, D))
    ls = lerp(-0.2, 0.9, ease(seg(t, D * 0.12, D * 0.4)))
    lm = lerp(-0.35, 0.9, ease(seg(t, D * 0.55, D * 0.8)))
    F = sala_sombra(t, dict(x=lerp(560, 570, k), y=lerp(900, 880, k), z=lerp(1.35, 1.45, k)), mama=dict(ladea=lm, ojos=0.0),
                    sombra=dict(ladea=ls, rie=0.45))
    img = luz(F.finish(), F, amb=0.4, lamp=0.8, cara=0.8)
    p1 = ease_back(seg(t, D * 0.15, D * 0.3)); p2 = ease_back(seg(t, D * 0.6, D * 0.72))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), tr("PRIMERO ELLA…"), p1, col=(255, 255, 255), fs=92)
        _pop(d, (540, 410), tr("…DESPUÉS MAMÁ"), p2, col=ROJO, fs=92)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.03 * seg(t, D * 0.55, D)))

def levanta(t, D, fi):
    """la sombra crece y se levanta en la pared; después mamá se levanta del sofá, dormida, colgando como una marioneta"""
    k = ease(seg(t, 0, D))
    s = ease(seg(t, D * 0.05, D * 0.4)); m = ease(seg(t, D * 0.5, D * 0.85))
    sc = (SC[0], lerp(SC[1], 430, s)); mc = (MC[0], lerp(MC[1], 560, m))
    F = sala_sombra(t, dict(x=540, y=lerp(960, 900, k), z=lerp(1.0, 0.95, k)), sc=sc, sr=lerp(SR, 225, s), mc=mc,
                    mama=dict(ladea=0.9 * (1 - m) + 0.5 * m, ojos=0.0, de_pie=m), sombra=dict(ladea=0.5, rie=0.5, cuerpo=lerp(5, 7, s)))
    img = luz(F.finish(), F, amb=0.4, lamp=0.85, cara=0.8, mc=mc)
    return img, dict(grain=8, tint=((255, 0, 30), 0.04 + 0.03 * m))

def gira(t, D, fi):
    """la sombra abre dos ojos blancos y te mira, abriendo los brazos; mamá, de pie y con los ojos cerrados, abre la boca
    con la misma risa"""
    k = ease(seg(t, 0, D)); o = seg(t, 0.05, D * 0.3); b = seg(t, D * 0.35, D * 0.8)
    sc, mc = (SC[0], 430), (MC[0], 560)
    F = sala_sombra(t, dict(x=lerp(540, 560, k), y=lerp(900, 820, k), z=lerp(1.0, 1.18, k)), sc=sc, sr=225, mc=mc,
                    mama=dict(ladea=0.5, ojos=0.0, de_pie=1.0, boca=b), sombra=dict(ladea=0.3, rie=1.0, ojos=o, cuerpo=7, brazos=b))
    img = luz(F.finish(), F, amb=0.42, lamp=0.85, cara=0.9, mc=mc)
    return img, dict(grain=8, tint=((255, 0, 30), 0.05 + 0.05 * b))

GRAB = 0.45                         # fracción del giro en la que tu sombra empieza a reírse
def giro(t, D, fi):
    """giro: tú, de busto, te tapas la boca; detrás, en la pared, tu sombra (igual que tú)… echa la cabeza atrás y se ríe
    con la boca enorme, sin manos en la boca"""
    tg = D * GRAB
    k = ease(seg(t, 0, D)); r_ = ease(seg(t, tg - 0.05, tg + 0.35))
    sh = 14 * max(0.0, 1 - abs(t - tg - 0.06) / 0.25)
    F = Frame(gradient((40, 30, 30), (14, 10, 12)), dict(x=540 + sh * noise(t * 40, 2), y=lerp(960, 940, k), z=lerp(1.0, 1.12, k)))
    F.rect(-2000, -2000, 3000, 4000, fill=PARED)
    for i in range(-12, 24): F.line([(i * 120, -2000), (i * 120, 4000)], _osc(PARED, 1.06), 10)
    sombra_cab(F, (-40, 760), 200, t, ladea=0.5, rie=1.0, ojos=1.0, cuerpo=7)                    # la de mamá, al borde
    sombra_cab(F, (640, 640), 270, t, pelo="tu", rie=r_, ladea=-0.15 * r_, cuerpo=6)               # la tuya
    tu_tapa(F, (500, 1150), 215, t, tapa=ease(seg(t, 0.05, 0.6)), miedo=lerp(0.6, 1.0, seg(t, 0, tg)))
    img = _luces_multi(F.finish(), [(*_scr(F, -200, 1300), 1500, 0.85, CALIDO), (*_scr(F, 500, 1150), 500, 0.7, (255, 220, 190))], amb=0.42)
    fl = 0.35 * max(0.0, 1 - abs(t - tg - 0.05) / 0.12)
    sx, sy = _scr(F, 640, 640 + 270 * 0.5)
    def ov(im):
        jiji(ImageDraw.Draw(im), sx, sy, t, r_, fs=72)
        return im
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.04 + 0.1 * r_), flash=((255, 255, 255), fl),
                     glitch=0.3 if abs(t - tg - 0.04) < 0.05 else 0.0)

def final(t, D, fi):
    """mamá de pie con los ojos cerrados y la boca abierta; su sombra, riéndose, con los ojos blancos. La regla"""
    sc, mc = (SC[0], 900), (MC[0], 1000)
    F = sala_sombra(t, dict(x=540, y=900, z=1.0), sc=sc, sr=225, mc=mc,
                    mama=dict(ladea=0.5, ojos=0.0, de_pie=1.0, boca=1.0), sombra=dict(ladea=0.3, rie=1.0, ojos=1.0, cuerpo=7, brazos=1.0))
    img = luz(F.finish(), F, amb=0.4, lamp=0.85, cara=0.9, mc=mc)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.12, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, dice=dice, risa=risa, ladea=ladea, levanta=levanta, gira=gira, giro=giro, final=final)
PAUSA = dict(dos=0.2, dice=0.2, risa=0.25, ladea=0.25, levanta=0.25, gira=0.3, giro=0.6, final=1.0)
