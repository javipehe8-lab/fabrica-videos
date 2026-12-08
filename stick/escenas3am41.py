"""Si oyes esto a las 3AM — 41: "El Santa del timbre". Nochebuena. A las tres la cámara del timbre te avisa: un Papá Noel en
tu puerta, pegado al objetivo; luego quieto en el porche nevado, saludando sin parar. Papá se disfrazó en la cena para tu
hermanito (la foto: papá-Papá Noel, con ojos que SÍ brillan, y tu hermanito en sus rodillas). Le escribes: "me dormí a las 12.
Mi traje está aquí". Te asomas: papá duerme y el traje (gorro, barba postiza y botas) sigue en la silla. En la cámara, el
porche está vacío: las huellas llegan hasta la puerta. Abajo, tu hermanito le abre: "¡Pasa, Papá Noel!". Ya dentro, mira
hacia arriba de la escalera: "¿Quién más… está despierto?".
Piezas nuevas reutilizables: cara_santa (cara de Papá Noel de frente: gorro, barba, ojos sin brillo o con brillo, sonrisa
demasiado ancha), santa (Papá Noel de cuerpo entero: barriga, cinturón, guantes, botas, saco; saluda), luces (guirnalda de
bombillas de colores que parpadean), porche_timbre (la imagen en color de una cámara de timbre en Nochebuena: porche nevado,
casas con luces, nieve que cae; modos 'cara', 'el', 'vacio' con huellas), pantalla_timbre (la imagen de la cámara a todo el
ancho con la hora, EN DIRECTO y la notificación), foto_cena (foto de la cena de Nochebuena con papá disfrazado),
cuarto_papa (papá dormido y la silla con el traje), entrada_escalera (la escalera con la puerta de la calle abierta a la nieve)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, escalera_casa, CASA_A, CASA_B
from escenas3am3 import paredes, PISO
from escenas3am5 import _osc, cama_alta
from escenas3am21 import tu_en_cama, chat_grupo
from escenas3am24 import _ojo_pez
from escenas3am40 import _pop, _mix

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
LUNA = (170, 190, 255)
CALIDO = (255, 200, 140)
SROJO = (196, 26, 34)                    # el traje
BLANCO = (240, 240, 244)
PIEL_S = (232, 200, 186)
BOMBILLAS = [(255, 60, 60), (80, 230, 110), (255, 210, 60), (90, 150, 255)]
HERMANITO = Fig(shirt=(110, 150, 230), scale=0.62)
PAPA = Fig(shirt=(90, 104, 140), scale=0.95)
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "m": gradient((12, 12, 16), (4, 4, 6)), "p": gradient((8, 12, 28), (4, 6, 14)),
                  "c": gradient((70, 42, 30), (34, 20, 14))}[k]
    return _BG[k]

def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- Papá Noel ----------
def cara_santa(F, c, r, sonrisa=0.0, brillo=False, abre=1.0, gris=0.0):
    """cara de Papá Noel de frente. brillo=True: ojos normales, con brillo (papá); si no: ojos redondos, negros, sin brillo.
    sonrisa 0-1: sonrisa demasiado ancha con dientes; gris: la piel se apaga"""
    hx, hy = c
    piel = _mix(PIEL_S, (196, 196, 196), gris)
    F.ellipse((hx, hy), r * 0.8, r * 0.88, fill=piel)                                                   # cara
    for s_ in (-1, 1): F.circle((hx + s_ * r * 0.44, hy + r * 0.24), r * 0.17, fill=_mix((228, 140, 140), piel, 0.3 + 0.5 * gris))
    # gorro
    F.poly([(hx - r * 0.92, hy - r * 0.5), (hx - r * 0.2, hy - r * 1.55), (hx + r * 0.55, hy - r * 1.75), (hx + r * 1.15, hy - r * 1.2),
            (hx + r * 0.92, hy - r * 0.5)], fill=SROJO)
    F.poly([(hx + r * 0.55, hy - r * 1.75), (hx + r * 1.15, hy - r * 1.2), (hx + r * 1.25, hy - r * 0.95), (hx + r * 0.9, hy - r * 1.35)],
           fill=_osc(SROJO, 0.7))
    F.circle((hx + r * 1.22, hy - r * 0.92), r * 0.22, fill=BLANCO)                                     # pompón
    F.ellipse((hx, hy - r * 0.56), r * 1.02, r * 0.26, fill=BLANCO)                                     # ribete de piel
    # ojos y cejas
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.3, hy - r * 0.08
        F.line([(ex - r * 0.18, ey - r * 0.22 + (r * 0.04 if brillo else 0)), (ex + r * 0.18, ey - r * 0.24)], BLANCO, r * 0.11)
        if brillo:                                                                                      # papá: ojos que sonríen
            F.ellipse((ex, ey), r * 0.13, r * 0.09, fill=(250, 250, 250))
            F.circle((ex, ey), r * 0.075, fill=(70, 44, 30)); F.circle((ex - r * 0.025, ey - r * 0.03), r * 0.03, fill=(255, 255, 255))
        else:                                                                                           # sin brillo, abiertos de más
            F.ellipse((ex, ey + r * 0.06), r * 0.2, r * 0.19, fill=_mix(piel, (60, 40, 50), 0.45))     # ojeras
            F.ellipse((ex, ey), r * 0.17, r * 0.16 * abre, fill=(226, 226, 218))
            F.circle((ex, ey + r * 0.01), r * 0.05 * min(1, abre + 0.3), fill=(6, 6, 8))              # pupila diminuta, fija
    F.circle((hx, hy + r * 0.12), r * 0.13, fill=_mix((226, 150, 140), piel, gris))                    # nariz
    # barba
    for dx, dy, rr in ((0, 0.78, 0.7), (-0.5, 0.55, 0.42), (0.5, 0.55, 0.42), (-0.3, 1.15, 0.45), (0.3, 1.15, 0.45), (0, 1.38, 0.38),
                       (-0.68, 0.3, 0.26), (0.68, 0.3, 0.26)):
        F.circle((hx + dx * r, hy + dy * r), rr * r, fill=_mix(BLANCO, (214, 214, 220), 0.4 if dy > 1 else 0.0))
    my = hy + r * 0.5
    if sonrisa > 0.02:
        w_ = r * lerp(0.2, 0.62, sonrisa)
        F.poly([(hx - w_, my - r * 0.06 * sonrisa), (hx, my + r * 0.1 + r * 0.2 * sonrisa), (hx + w_, my - r * 0.06 * sonrisa),
                (hx, my + r * 0.04)], fill=(30, 8, 10))
        for k in range(-4, 5):
            F.line([(hx + k * w_ / 5.5, my + r * 0.03), (hx + k * w_ / 5.5, my + r * 0.09 * sonrisa)], (232, 228, 214), r * 0.045)
    elif brillo:
        F.d.chord([*F.P(hx - r * 0.18, my - r * 0.1), *F.P(hx + r * 0.18, my + r * 0.14)], 0, 180, fill=(140, 50, 56))
    else:
        F.ellipse((hx, my + r * 0.02), r * 0.1, r * 0.035, fill=(60, 20, 24))
    for s_ in (-1, 1):                                                                                  # bigote
        F.ellipse((hx + s_ * r * 0.2, hy + r * 0.34), r * 0.26, r * 0.11, fill=BLANCO)

def santa(F, t, x, piso, sc=1.5, saluda=0.0, f=1, sonrisa=0.0, brillo=False, saco=True, p=None, gris=0.0, mano_lib=False):
    """Papá Noel de cuerpo entero. saluda 0-1: el brazo arriba moviéndose lento, mecánico. Devuelve las articulaciones"""
    if p is None:
        w = math.sin(t * 2.4) * saluda
        p = pose(a1u=lerp(14, 78, saluda) + 6 * w, a1l=lerp(12, 72, saluda) + 32 * w, a2u=-16, a2l=14, l1u=8, l1l=-3, l2u=-8, l2l=-3)
    fig = Fig(shirt=SROJO, limb=SROJO, scale=sc)
    J = fig.draw(F, p, x, piso, f=f, face="closed", t=t)
    lw = 26 * sc
    for a, b, c_ in (("hip", "l1k", "l1f"), ("hip", "l2k", "l2f")):                                    # piernas gruesas y botas
        F.line([J[a], J[b], J[c_]], _osc(SROJO, 0.85), lw)
        F.ellipse((J[c_][0] + f * 8 * sc, J[c_][1] - 4 * sc), 20 * sc, 12 * sc, fill=(16, 14, 14))
    hx, hy = J["hip"]; nx, ny = J["neck"]
    bx, by = (hx + nx) / 2, (hy + ny) / 2 + 6 * sc
    F.ellipse((bx, by), 50 * sc, 62 * sc, fill=SROJO)                                                   # barriga
    F.line([(bx, by - 60 * sc), (bx, by + 58 * sc)], BLANCO, 9 * sc)
    F.rect(bx - 50 * sc, by + 12 * sc, bx + 50 * sc, by + 28 * sc, fill=(18, 16, 16))                    # cinturón
    F.rect(bx - 12 * sc, by + 8 * sc, bx + 12 * sc, by + 32 * sc, outline=(220, 190, 80), w=4 * sc)
    if saco:
        ax, ay = J["a2h"]
        F.ellipse((ax - f * 34 * sc, ay + 30 * sc), 44 * sc, 54 * sc, fill=(120, 90, 60))
        F.line([(ax - f * 50 * sc, ay - 18 * sc), (ax - f * 18 * sc, ay - 18 * sc)], (90, 64, 40), 6 * sc)
    for a in ("a2", "a1"):                                                                              # brazos y guantes
        F.line([J["sh"], J[a + "e"], J[a + "h"]], SROJO, lw * 0.85)
        F.circle(J[a + "h"], 12 * sc, fill=(240, 240, 240) if not mano_lib else (232, 200, 186))
    r = L["head"] * sc * 1.25
    cara_santa(F, J["head"], r, sonrisa=sonrisa, brillo=brillo, gris=gris)
    J["r"] = r
    return J

def luces(F, pts, t, r=9, n=None, k=1.0):
    """bombillas de colores a lo largo de una línea (pts), parpadeando por turnos. Devuelve los puntos de luz"""
    out = []
    F.line(pts, (24, 30, 24), max(2, r * 0.3))
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(math.dist(a, b) for a, b in segs)
    n = n or max(4, int(tot / (r * 7)))
    for i in range(n):
        d = tot * (i + 0.5) / n
        for a, b in segs:
            L_ = math.dist(a, b)
            if d <= L_:
                q = d / L_; x, y = lerp(a[0], b[0], q), lerp(a[1], b[1], q); break
            d -= L_
        col = BOMBILLAS[i % 4]
        on = (int(t * 2.5) + i) % 3 != 0
        F.ellipse((x, y + r * 0.6), r * 0.7, r, fill=col if on else _osc(col, 0.35))
        if on: out.append(((x, y), col))
    return out

# ---------- la cámara del timbre ----------
def _copos(F, t, n=70, y0=400, y1=1400, seed=3):
    rnd = np.random.default_rng(seed)
    xs, ys, vs = rnd.uniform(-60, 1140, n), rnd.uniform(0, 1, n), rnd.uniform(40, 90, n)
    for x, y, v in zip(xs, ys, vs):
        yy = y0 + ((y * (y1 - y0) + t * v) % (y1 - y0))
        F.circle((x + 14 * math.sin(t * 1.3 + x), yy), 3 + (v - 40) / 18, fill=(214, 220, 236))

def _huellas(F, pts, col=(78, 82, 100)):
    for i, (x, y) in enumerate(pts):
        s = lerp(0.6, 1.5, (y - 900) / 500)
        F.ellipse((x, y), 20 * s, 10 * s, fill=col); F.ellipse((x, y + 15 * s), 13 * s, 7 * s, fill=col)

def porche_timbre(modo, t, saluda=1.0, sonrisa=0.0, cara_r=300):
    """la imagen (1080x810) de la cámara del timbre: porche nevado de noche, casas con luces, nieve. modo 'cara' (Papá Noel
    pegado al objetivo), 'el' (de pie en el porche, saludando) o 'vacio' (huellas que llegan hasta la puerta)"""
    F = Frame(fondo("p"), dict(x=540, y=960, z=1.0))
    F.rect(-100, 400, 1200, 900, fill=(12, 16, 34))                                                     # cielo
    for i, (x0, w, h) in enumerate(((-60, 260, 150), (230, 200, 120), (700, 240, 170), (960, 200, 130))):   # casas de enfrente
        F.rect(x0, 900 - h, x0 + w, 900, fill=(28, 30, 44))
        F.poly([(x0 - 20, 900 - h), (x0 + w / 2, 900 - h - 70), (x0 + w + 20, 900 - h)], fill=(196, 204, 222))   # tejado nevado
        F.rect(x0 + w * 0.35, 900 - h * 0.62, x0 + w * 0.6, 900 - h * 0.32, fill=(250, 210, 120))
        luces(F, [(x0 - 10, 900 - h + 4), (x0 + w / 2, 900 - h - 64), (x0 + w + 10, 900 - h + 4)], t + i, r=5)
    F.poly([(-100, 900), (1200, 900), (1200, 1400), (-100, 1400)], fill=(150, 158, 182))               # nieve
    F.poly([(500, 900), (580, 900), (760, 1400), (320, 1400)], fill=(112, 116, 136))                    # camino
    F.rect(-100, 862, 1200, 900, fill=(54, 46, 40))
    for x in range(-80, 1200, 36): F.rect(x, 836, x + 14, 900, fill=(64, 54, 46))                        # valla
    F.rect(-100, 1230, 1200, 1400, fill=(86, 70, 60))                                                   # suelo del porche
    for y in (1262, 1300, 1350): F.line([(-100, y), (1200, y)], (64, 52, 44), 4)
    F.poly([(360, 1300), (720, 1300), (760, 1400), (320, 1400)], fill=(120, 30, 34))                    # felpudo rojo
    for x in (40, 1040):                                                                                 # columnas del porche
        F.rect(x - 34, 520, x + 34, 1400, fill=(176, 172, 166))
    luces(F, [(40, 580), (300, 640), (540, 660), (780, 640), (1040, 580)], t, r=13)                     # guirnalda del porche
    if modo == "vacio":
        _huellas(F, [(540 + (18 if i % 2 else -18) * (1 + i * 0.1), y) for i, y in enumerate((920, 975, 1040, 1115, 1200, 1290, 1380))])
    if modo == "el":
        santa(F, t, 560, 1262, sc=1.55, saluda=saluda, sonrisa=max(sonrisa, 0.25), gris=0.3)
        _huellas(F, [(540 + (18 if i % 2 else -18), y) for i, y in enumerate((920, 975, 1040, 1115))])
    _copos(F, t)
    if modo == "cara":                                                                                   # pegado al objetivo
        bob = 8 * math.sin(t * 1.7)
        F.ellipse((540, 1340), cara_r * 1.5, cara_r * 0.9, fill=SROJO)
        cara_santa(F, (540, 930 + bob), cara_r, sonrisa=max(sonrisa, 0.3), gris=0.3)
    img = F.finish().crop((0, 555, 1080, 1365))
    a = np.asarray(img, np.float32)
    g = a.mean(-1, keepdims=True)
    a = g + (a - g) * 0.82                                                                              # algo desaturado
    a = a * np.array([0.96, 1.02, 1.04], np.float32) + 6
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def _cam(base, t, hora, zoom=1.0, foco=(540, 405), vivo=True):
    if zoom > 1.001:
        w, h = 1080 / zoom, 810 / zoom
        x0 = clamp(foco[0] - w / 2, 0, 1080 - w); y0 = clamp(foco[1] - h / 2, 0, 810 - h)
        base = base.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((1080, 810), Image.BILINEAR)
    img = _ojo_pez(base.resize((760, 570), Image.BILINEAR).resize((1080, 810), Image.BILINEAR))
    a = np.asarray(img, np.float32)
    rng = np.random.default_rng(int(t * 30) % 997)
    a = a + rng.normal(0, 7, a.shape[:2])[..., None]
    a[::4] *= 0.9
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.text((40, 36), hora, font=font(60), fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((40, 744), tr("PUERTA PRINCIPAL"), font=font(38), fill=(230, 230, 230), stroke_width=3, stroke_fill=(0, 0, 0))
    if vivo:
        if int(t * 3) % 2 == 0: d.ellipse((740, 50, 774, 84), fill=ROJO)
        d.text((790, 42), tr("EN DIRECTO"), font=font(46), fill=ROJO, stroke_width=3, stroke_fill=(0, 0, 0))
    return img

def pantalla_timbre(feed, t, aviso=0.0, y0=610):
    """la imagen de la cámara a todo el ancho (y0..y0+810) sobre negro; aviso 0-1: notificación del timbre arriba"""
    img = Image.new("RGB", (1080, 1920), (6, 6, 9))
    img.paste(feed, (0, y0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, y0 - 6, 1080, y0), fill=(60, 60, 70)); d.rectangle((0, y0 + 810, 1080, y0 + 816), fill=(60, 60, 70))
    if aviso > 0:
        p = ease_back(clamp(aviso)); yy = lerp(120, 300, p)
        d.rounded_rectangle((60, yy, 1020, yy + 200), 34, fill=(40, 42, 52), outline=(80, 82, 96), width=3)
        d.ellipse((96, yy + 40, 176, yy + 120), fill=(230, 60, 60))
        d.ellipse((124, yy + 64, 148, yy + 96), fill=(255, 255, 255))
        d.text((206, yy + 58), tr("TIMBRE"), font=font(40), fill=(220, 222, 232), anchor="lm")
        d.text((980, yy + 58), "3:00", font=font(46), fill=ROJO, anchor="rm")
        d.text((206, yy + 132), tr("Hay alguien en tu puerta"), font=font(50), fill=(250, 250, 255), anchor="lm")
    return img

# ---------- la foto de la cena ----------
_FOTO = {}
def foto_cena():
    """foto de la cena: papá disfrazado (ojos CON brillo) y tu hermanito en sus rodillas, con corona de papel"""
    if "f" not in _FOTO:
        F = Frame(fondo("c"), dict(x=540, y=900, z=1.0))
        F.rect(-100, 300, 1200, 1300, fill=(92, 56, 40))
        F.rect(700, 420, 980, 760, fill=(16, 22, 44), outline=(60, 40, 30), w=12)                       # ventana nevada
        _copos(F, 0.0, n=14, y0=430, y1=750, seed=5)
        luces(F, [(80, 380), (300, 440), (540, 460), (780, 440), (1000, 380)], 0.3, r=12)
        santa(F, 0.0, 420, 1300, sc=1.55, saluda=0.0, brillo=True, saco=False,
              p=pose(a1u=60, a1l=60, a2u=-40, a2l=-60, l1u=8, l1l=-3, l2u=-8, l2l=-3))
        J = HERMANITO.draw(F, pose(a1u=160, a1l=-20, a2u=-160, a2l=20), 600, 1060, f=-1, face="happy")
        hx, hy = J["head"]; r = L["head"] * HERMANITO.scale
        F.poly([(hx - r, hy - r * 0.7), (hx - r * 0.6, hy - r * 1.5), (hx - r * 0.2, hy - r * 0.9), (hx + r * 0.2, hy - r * 1.6),
                (hx + r * 0.6, hy - r * 0.9), (hx + r, hy - r * 1.5), (hx + r, hy - r * 0.7)], fill=(250, 210, 60))   # corona de papel
        F.rect(-100, 1080, 1200, 1300, fill=(150, 40, 40))                                              # mesa con mantel
        F.rect(-100, 1080, 1200, 1100, fill=(200, 60, 60))
        for x in (120, 830): F.ellipse((x, 1086), 80, 18, fill=(236, 236, 230))
        img = F.finish().crop((150, 640, 850, 1200))
        a = np.asarray(img, np.float32) * np.array([1.08, 1.0, 0.86]) + 10                             # foto cálida
        _FOTO["f"] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((620, 496), Image.LANCZOS)
    return _FOTO["f"]

def polaroid(img, p, cx=540, cy=560, ang=0.0):
    if p <= 0: return img
    s = ease_back(clamp(p))
    card = Image.new("RGB", (680, 640), (238, 234, 226))
    card.paste(foto_cena(), (30, 30))
    d = ImageDraw.Draw(card)
    d.text((340, 584), tr("NOCHEBUENA · 22:14"), font=font(40), fill=(60, 50, 50), anchor="mm")
    w, h = int(680 * 0.9 * s), int(640 * 0.9 * s)
    if w < 10: return img
    c2 = card.resize((w, h), Image.LANCZOS).rotate(ang, expand=True, fillcolor=(0, 0, 0))
    m = Image.new("L", card.size, 255).resize((w, h)).rotate(ang, expand=True)
    img.paste(c2, (int(cx - c2.width / 2), int(cy - c2.height / 2)), m)
    return img

# ---------- el cuarto de papá ----------
SX = 930                                      # la silla con el traje
def cuarto_papa(F, t, zzz=1.0):
    paredes(F, col=(26, 28, 44))
    F.rect(380, 560, 600, 800, fill=(10, 14, 30), outline=(70, 66, 80), w=12)                          # ventana con nieve
    F.line([(490, 560), (490, 800)], (70, 66, 80), 8)
    luces(F, [(370, 556), (490, 590), (610, 556)], t, r=8)
    # cama de papá
    F.rect(40, PISO - 420, 80, PISO, fill=(80, 58, 46), outline=(40, 28, 20), w=4)
    F.rect(80, PISO - 250, 720, PISO - 205, fill=(200, 200, 210))
    F.rect(80, PISO - 205, 720, PISO - 60, fill=(70, 52, 40))
    F.ellipse((300, PISO - 262), 80, 26, fill=(220, 220, 230))                                         # almohada
    J = PAPA.draw(F, pose(a1u=8, a1l=6, a2u=-6, a2l=6), 470, PISO - 270, f=1, rot=-90, snap=False, face="closed", t=t)
    hx, hy = J["head"]; r = L["head"] * PAPA.scale
    F.d.chord([*F.P(hx - r * 1.02, hy - r * 1.05), *F.P(hx + r * 1.02, hy + r * 0.4)], 180, 360, fill=(60, 44, 32))   # pelo
    F.poly([(390, PISO - 310), (720, PISO - 290), (720, PISO - 205), (390, PISO - 205)], fill=(60, 80, 120))      # manta
    F.line([(390, PISO - 310), (720, PISO - 290)], (90, 110, 160), 6)
    if zzz > 0:
        for k in range(3):
            q = (t * 0.5 + k / 3) % 1
            F.text((hx + 40 + 60 * q, hy - 60 - 160 * q), "z", 40 + 20 * k, _mix((26, 28, 44), (200, 210, 240), zzz * math.sin(q * math.pi)))
    # la silla (de lado, respaldo a la derecha) con el traje colgado del respaldo
    F.rect(SX - 120, PISO - 250, SX + 110, PISO - 222, fill=(96, 70, 50))                              # asiento
    F.rect(SX + 84, PISO - 560, SX + 112, PISO, fill=(96, 70, 50)); F.rect(SX - 120, PISO - 222, SX - 94, PISO, fill=(96, 70, 50))
    F.rect(SX + 50, PISO - 222, SX + 76, PISO, fill=(80, 58, 42))
    jx, jy = SX + 30, PISO - 560                                                                         # chaqueta de frente
    F.poly([(jx - 90, jy), (jx + 90, jy), (jx + 110, jy + 280), (jx - 110, jy + 280)], fill=SROJO)
    for s_ in (-1, 1):                                                                                   # mangas caídas
        F.poly([(jx + s_ * 90, jy + 4), (jx + s_ * 140, jy + 30), (jx + s_ * 150, jy + 250), (jx + s_ * 112, jy + 250)], fill=_osc(SROJO, 0.85))
        F.rect(jx + s_ * 131 - 22, jy + 236, jx + s_ * 131 + 22, jy + 268, fill=BLANCO)
    F.rect(jx - 112, jy + 256, jx + 112, jy + 296, fill=BLANCO)                                          # ribete de abajo
    F.rect(jx - 10, jy, jx + 10, jy + 280, fill=BLANCO)
    F.rect(jx - 104, jy + 170, jx + 104, jy + 200, fill=(18, 16, 16)); F.rect(jx - 20, jy + 164, jx + 20, jy + 206, outline=(220, 190, 80), w=5)
    F.ellipse((jx, jy + 4), 70, 18, fill=BLANCO)                                                         # cuello de piel
    F.poly([(jx - 70, jy - 20), (jx + 70, jy - 20), (jx + 40, jy - 150), (jx + 120, jy - 110)], fill=SROJO)   # gorro encima
    F.ellipse((jx, jy - 22), 80, 22, fill=BLANCO); F.circle((jx + 124, jy - 106), 20, fill=BLANCO)
    for dx, dy, rr in ((0, 0, 44), (-30, 34, 28), (30, 34, 28), (0, 64, 28)):                           # barba postiza, en el asiento
        F.circle((SX - 60 + dx, PISO - 300 + dy), rr, fill=(236, 236, 240))
    for x in (SX - 170, SX - 110):                                                                       # botas
        F.rect(x - 22, PISO - 110, x + 22, PISO - 10, fill=(16, 14, 14)); F.ellipse((x + 16, PISO - 12), 36, 14, fill=(16, 14, 14))
    return J

# ---------- la escalera y la puerta de la calle ----------
PX0, PX1, PY0 = 1010, 1290, 700               # puerta de la calle
def entrada_escalera(F, t, abre=1.0):
    """escalera de lado (arriba a la izquierda, tu rellano); abajo a la derecha la puerta de la calle, abierta a la nieve"""
    path = escalera_casa(F)
    F.rect(PX0 - 24, PY0 - 24, PX1 + 24, 1300, fill=(46, 38, 32))
    F.rect(PX0, PY0, PX1, 1300, fill=(36, 44, 76))                                                     # la noche de fuera
    F.rect(PX0, 1150, PX1, 1300, fill=(150, 158, 186))
    _copos(F, t, n=12, y0=PY0, y1=1300, seed=9)
    gap = (PX1 - PX0) * ease(clamp(abre))
    F.poly([(PX0 + gap, PY0), (PX1, PY0), (PX1, 1300), (PX0 + gap, 1300)], fill=(84, 66, 52), outline=(40, 30, 24), w=4)
    F.circle((PX0 + gap + 26, 1010), 11, fill=(220, 196, 120))
    out = luces(F, [(PX0 - 30, 1300), (PX0 - 30, PY0 - 30), (PX1 + 30, PY0 - 30), (PX1 + 30, 1300)], t, r=9)
    if abre > 0.05:
        F.poly([(PX0, 1300), (PX0 + gap, 1300), (PX0 + gap * 0.4 - 300, 1420), (PX0 - 420, 1420)], fill=(40, 50, 80))   # luz fría en el suelo
    F.rect(-600, 300, 120, 700, fill=(28, 30, 46))                                                     # arriba: el rellano
    return path, out

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 PAPÁ NOEL"), 200, 64, (255, 255, 255)), (tr("TOCA TU TIMBRE…"), 280, 64, (255, 255, 255)),
                             (tr("NO LE"), 420, 120, (255, 40, 50)), (tr("ABRAS"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE HABRÍAS ABIERTO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=(255, 214, 0), anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _gl_luces(pts, k=0.5, r=90):
    return [(p, r, k) for p, c in pts[::2]]

# ---------- escenas ----------
def timbre(t, D, fi):
    """primer fotograma: la cámara del timbre a todo el ancho, con Papá Noel pegado al objetivo (ojos sin brillo); se aparta
    un poco. Arriba, el rótulo; luego la notificación"""
    r = lerp(330, 250, ease(seg(t, 0.4, D)))
    feed = _cam(porche_timbre("cara", t, cara_r=r), t, "03:00:0" + str(min(9, int(t))))
    img = pantalla_timbre(feed, t, aviso=seg(t, 2.05, 2.4))
    return img, dict(grain=8, flash=(ROJO, 0.18 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.04))

def saluda(t, D, fi):
    """se aparta: de pie en el porche nevado, con el saco, saludando a la cámara sin parar; zoom digital hacia su cara"""
    z = lerp(1.0, 1.55, ease(seg(t, 1.2, D)))
    feed = _cam(porche_timbre("el", t, saluda=1.0), t, "03:00:1" + str(min(9, int(t * 2))), zoom=round(z * 20) / 20, foco=(560, 300))
    img = pantalla_timbre(feed, t)
    return img, dict(grain=8, tint=((255, 0, 30), 0.04 + 0.05 * seg(t, D * 0.6, D)))

def foto(t, D, fi):
    """tú en la cama, con el móvil; encima, la foto de la cena: papá disfrazado, con tu hermanito en las rodillas"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(420, 440, k), y=lerp(1010, 990, k), z=lerp(1.15, 1.25, k)))
    paredes(F, col=(26, 28, 44))
    F.rect(470, 560, 690, 800, fill=(10, 14, 30), outline=(70, 66, 80), w=12)
    luces(F, [(460, 556), (580, 590), (700, 556)], t, r=8)
    cama_alta(F, t=t)
    J = tu_en_cama(F, t, face="neutral", jit=0.2, sienta=0.3)
    img = iluminar(F.finish(), F, [], glows=[(J["a1h"], 260, 1.0), (J["head"], 140, 0.4)], amb=0.26, warm=AZUL)
    return img, dict(grain=7, overlay=lambda im: polaroid(im, seg(t, 0.15, 0.55), cy=600, ang=3 * math.sin(t * 0.8)),
                     tint=((255, 0, 30), 0.02))

def mensaje(t, D, fi):
    """chat con Papá: '¿eres tú el Papá Noel de la puerta?' → 'me dormí a las 12' → 'mi traje está aquí, en mi cuarto'"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(880, 800, k), z=lerp(1.06, 1.2, k)))
    F.line([(150, 1800), (370, 1320)], TU.shirt, 84); F.circle((430, 1250), 64, fill=(240, 232, 222))
    msgs = [dict(txt=tr("¿eres tú el Papá Noel\nde la puerta?"), de=None, p=seg(t, 0.2, 0.45), tk=2),
            dict(txt=tr("me dormí a las 12"), de=tr("Papá"), p=seg(t, 1.55, 1.8)),
            dict(txt=tr("mi traje está aquí,\nen mi cuarto"), de=tr("Papá"), p=seg(t, 3.7, 3.95), rojo=True)]
    vib = 1.0 if (1.55 < t < 1.95 or 3.7 < t < 4.1) else 0.0
    c = chat_grupo(F, t, msgs, tr("Papá"), sub=tr("en línea"), privado=True, vib=vib)
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    hit = max(0, 1 - abs(t - 3.8) / 0.15)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.1 * seg(t, 3.7, 4.2)), flash=(ROJO, 0.3 * hit))

def traje(t, D, fi):
    """te asomas al cuarto de papá: él duerme; la cámara va hasta la silla: el traje, el gorro, la barba postiza y las botas"""
    k = ease(seg(t, 2.6, 3.6))
    F = Frame(fondo(), dict(x=lerp(560, SX - 120, k), y=lerp(1000, 980, k), z=lerp(1.15, 1.6, k)))
    J = cuarto_papa(F, t)
    img = iluminar(F.finish(), F, [], glows=[((490, 680), 260, 0.6), ((SX, PISO - 380), 320, 0.45 + 0.35 * k), ((360, PISO - 300), 220, 0.35)], amb=0.28, warm=LUNA)
    d = ImageDraw.Draw(img)                                                                              # el marco de la puerta y tus dedos
    d.rectangle((1000, 0, 1080, 1920), fill=(40, 32, 26)); d.rectangle((990, 0, 1004, 1920), fill=(24, 18, 14))
    for i in range(4):
        y0 = 900 + i * 52
        d.rounded_rectangle((968, y0, 1040, y0 + 40), 18, fill=(214, 200, 186), outline=(120, 100, 90), width=3)
    p = ease_back(seg(t, 4.2, 4.5))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 300), tr("¿ENTONCES QUIÉN?"), p, col=(255, 220, 60), fs=96)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.03 + 0.08 * seg(t, 4.2, D)))

def vacio(t, D, fi):
    """otra vez la cámara: el porche vacío. Las huellas llegan hasta tu puerta… y ninguna se va"""
    z = lerp(1.0, 1.45, ease(seg(t, 1.6, D)))
    feed = _cam(porche_timbre("vacio", t), t, "03:04:" + f"{int(10 + t * 2):02d}", zoom=round(z * 20) / 20, foco=(540, 700))
    img = pantalla_timbre(feed, t)
    p = ease_back(seg(t, 3.3, 3.6))
    def ov(im):
        if p > 0:
            dd = ImageDraw.Draw(im)
            dd.ellipse((540 - 170 * p, 1290 - 110 * p, 540 + 170 * p, 1290 + 110 * p), outline=(255, 220, 60), width=8)
            _pop(dd, (540, 460), tr("¿DÓNDE ESTÁ?"), p, col=(255, 220, 60), fs=100)
        return im
    return img, dict(grain=9, overlay=ov, flash=((255, 255, 255), 0.4 * (1 - seg(t, 0, 0.25))), glitch=0.3 if t < 0.15 else 0.0,
                     tint=((255, 0, 30), 0.05 + 0.08 * seg(t, 3.3, D)))

def abre(t, D, fi):
    """la escalera: tú arriba; abajo tu hermanito abre la puerta de la calle; en la nieve, Papá Noel, enorme, entra"""
    k = ease(seg(t, 0, D))
    ab = seg(t, 0.2, 1.3)
    F = Frame(fondo(), dict(x=lerp(940, 1060, k), y=lerp(1000, 1010, k), z=lerp(1.25, 1.45, k)))
    path, pts = entrada_escalera(F, t, abre=ab)
    TU.draw(F, add(pose(body=-6, head=4, a1u=40, a1l=40, a2u=-30, a2l=30), jitter(t, 0.6, 3)), 40, 700, f=1, face="scared", t=t)
    ent = ease(seg(t, 1.6, D))
    sx = lerp(PX0 + 170, PX0 + 70, ent)
    santa(F, t, sx, 1300, sc=1.45, saluda=0.0, sonrisa=0.3 * ent)
    HERMANITO.draw(F, pose(a1u=lerp(40, 110, ab), a1l=20, a2u=-20, a2l=20), PX0 - 70, 1300, f=1, face="happy", t=t)
    img = iluminar(F.finish(), F, [], glows=[((PX0 + 140, 1000), 360, 0.5 * ab), ((60, 600), 140, 0.3)] + _gl_luces(pts, 0.35),
                   amb=0.2, warm=LUNA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.05 * ent), flash=((255, 255, 255), 0.25 * max(0, 1 - abs(t - 2.3) / 0.15)))

def mira(t, D, fi):
    """ya dentro, al pie de la escalera, de la mano de tu hermanito: Papá Noel levanta la cara hacia ti. Zoom a sus ojos"""
    k = ease(seg(t, 1.9, 3.2))
    sx = PX0 - 120
    F = Frame(fondo(), dict(x=lerp(800, sx, k), y=lerp(1000, 1300 - 375, k), z=lerp(1.05, 3.0, k),
                            sx=noise(t * 40) * 10 * max(0, 1 - abs(t - 2.25) / 0.3)))
    path, pts = entrada_escalera(F, t, abre=1.0)
    TU.draw(F, add(pose(body=-6, head=4, a1u=150, a1l=40, a2u=140, a2l=45), jitter(t, 1.0, 3)), 40, 700, f=1, face="scared", t=t)
    son = seg(t, 2.2, 3.4)
    J = santa(F, t, sx, 1300, sc=1.45, sonrisa=son, saco=True, gris=0.4 * son)
    HERMANITO.draw(F, pose(a1u=60, a1l=10, a2u=-20, a2l=20), sx - 110, 1300, f=1, face="happy", t=t)
    img = iluminar(F.finish(), F, [], glows=[((PX0 + 140, 1000), 360, 0.4), (J["head"], 220, 0.35)] + _gl_luces(pts, 0.3),
                   amb=0.2, warm=LUNA)
    hit = max(0, 1 - abs(t - 2.25) / 0.15)
    return img, dict(grain=10, tint=((255, 0, 30), 0.06 + 0.12 * son), flash=(ROJO, 0.35 * hit),
                     glitch=0.25 if 2.2 < t < 2.4 and fi % 2 else 0.0)

def final(t, D, fi):
    """plano general a oscuras: Papá Noel al pie de la escalera, mirando arriba, sonriendo. La regla y la pregunta"""
    k = ease(seg(t, 0, D * 0.35))
    sx = PX0 - 120
    F = Frame(fondo(), dict(x=lerp(sx, 760, k), y=lerp(925, 1150, k), z=lerp(3.0, 1.05, k)))
    path, pts = entrada_escalera(F, t, abre=1.0)
    J = santa(F, t, sx, 1300, sc=1.45, sonrisa=1.0, gris=0.4)
    HERMANITO.draw(F, pose(a1u=60, a1l=10, a2u=-20, a2l=20), sx - 110, 1300, f=1, face="happy", t=t)
    img = iluminar(F.finish(), F, [], glows=[((PX0 + 140, 1000), 360, 0.35), (J["head"], 200, 0.3)] + _gl_luces(pts, 0.3),
                   amb=0.14, warm=LUNA)
    pp = ease_back(seg(t, D * 0.36, D * 0.46)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(timbre=timbre, saluda=saluda, foto=foto, mensaje=mensaje, traje=traje, vacio=vacio, abre=abre, mira=mira, final=final)
PAUSA = dict(timbre=0.25, saluda=0.25, foto=0.25, mensaje=0.25, traje=0.3, vacio=0.3, abre=0.25, mira=0.3, final=1.2)
