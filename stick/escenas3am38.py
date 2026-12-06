"""Si oyes esto a las 3AM — 38: "Los zapatos de más". A las tres bajas por agua. En la entrada, delante de tu hueco del
zapatero, hay unos zapatos de más: mojados, de tu talla, con pisadas mojadas que vienen de la puerta. Tus tenis (los que
rechinan al pisar) no están. Arriba algo rechina, paso a paso, hacia el cuarto de Mamá. Mamá te escribe: "te oigo, mi amor.
pasa". Tú estás abajo. La puerta de Mamá se cierra. Los zapatos mojados giran solos hacia tus pies y, desde arriba, con tu voz:
"Pruébatelos. Ahora el de más eres tú".
Piezas nuevas reutilizables: zapato / par_zapatos (zapato de perfil que puede girar hasta mirar de frente, mojado o seco),
zapatero (mueble de entrada con 4 huecos y la etiqueta de cada uno), entrada_casa (recibidor: puerta de la calle, zapatero,
reloj, charco y pisadas mojadas), pie_descalzo (tu pie de perfil), piernas_oscuras (piernas grises que salen de la oscuridad,
con tus tenis), escalera_arriba (la escalera vista desde abajo con el pasillo de arriba y la puerta de Mamá), copia (tú, gris,
con tus tenis: la cosa)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am, escalera_casa, CASA_A, CASA_B
from escenas3am14 import de_espaldas, QUIETO
from escenas3am34 import huellas
from escenas3am37 import movil_mano

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
CALIDA = (255, 200, 140)
PIELC = (240, 232, 222)
GRIS = (196, 192, 188)                       # la piel de la cosa
VERDE = TU.shirt                             # tus tenis: verdes, como tu sudadera
PIJAMA = (52, 62, 98)
MOJADO = (34, 36, 42)
AGUA = (70, 92, 116)
PISO = 1250
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "m": gradient((12, 12, 16), (4, 4, 6))}[k]
    return _BG[k]

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _mix(a, b, x): return tuple(int(lerp(a[i], b[i], clamp(x))) for i in range(3))

# ---------- piezas ----------
def zapato(F, x, y, L, col, suela=(230, 230, 226), f=1, g=0.0, brillo=0.0, cordon=(240, 240, 240), tenis=True):
    """un zapato apoyado en (x, y). De perfil (g=0, punta hacia f) a de frente, mirando a cámara (g=1).
    brillo: reflejos de mojado"""
    h = L * 0.42
    if g < 0.5:
        sx = 1 - 1.5 * g                                                            # se estrecha al girar
        X = lambda u: x + f * u * L * sx
        F.poly([(X(-0.5), y), (X(0.5), y), (X(0.52), y - 0.14 * h), (X(-0.52), y - 0.14 * h)], fill=suela)
        up = [(X(-0.5), y - 0.12 * h), (X(-0.5), y - 0.82 * h), (X(-0.36), y - 1.0 * h), (X(-0.12), y - 0.96 * h),
              (X(0.02), y - 0.74 * h), (X(0.28), y - 0.6 * h), (X(0.48), y - 0.4 * h), (X(0.5), y - 0.12 * h)]
        F.poly(up, fill=col, outline=_osc(col, 0.55), w=3)
        F.ellipse(((X(-0.3) + X(-0.18)) / 2, y - 0.97 * h), abs(X(-0.14) - X(-0.36)) / 2 + 2, 0.08 * h, fill=(14, 14, 16))   # boca del zapato
        if tenis:
            for k in range(4):
                u = -0.06 + k * 0.1
                F.line([(X(u), y - (0.86 - k * 0.07) * h), (X(u + 0.08), y - (0.74 - k * 0.07) * h)], cordon, 5)
        if brillo > 0:
            F.line([(X(-0.42), y - 0.7 * h), (X(-0.4), y - 0.4 * h)], _mix(col, (230, 240, 255), brillo), 5)
            F.line([(X(0.2), y - 0.58 * h), (X(0.36), y - 0.48 * h)], _mix(col, (230, 240, 255), brillo), 5)
    else:
        e = (g - 0.5) * 2
        w = lerp(0.25, 0.4, e) * L
        F.ellipse((x, y - 0.06 * h), w * 0.62, 0.12 * h, fill=suela)
        F.ellipse((x, y - 0.22 * h), w * 0.56, 0.24 * h, fill=_osc(col, 1.1), outline=_osc(col, 0.55), w=3)    # puntera, hacia ti
        F.rect(x - w * 0.5, y - 0.95 * h, x + w * 0.5, y - 0.3 * h, fill=col, outline=_osc(col, 0.55), w=3)
        F.ellipse((x, y - 0.95 * h), w * 0.5, 0.12 * h, fill=(14, 14, 16))                                      # la boca: vacía, abierta
        if tenis:
            for k in range(4):
                F.line([(x - w * 0.3, y - (0.82 - k * 0.12) * h), (x + w * 0.3, y - (0.78 - k * 0.12) * h)], cordon, 5)
        if brillo > 0:
            F.line([(x - w * 0.36, y - 0.85 * h), (x - w * 0.36, y - 0.45 * h)], _mix(col, (230, 240, 255), brillo), 5)
    return (x, y - h)

def par_zapatos(F, x, y, L, col, suela=(230, 230, 226), f=1, g=0.0, brillo=0.0, cordon=(240, 240, 240), tenis=True, jit=0.0, t=0.0):
    """dos zapatos juntos; al girar (g -> 1) se colocan lado a lado mirando a cámara"""
    a = (x + lerp(0.16 * L * f, -0.27 * L, g) + noise(t * 30, 1) * jit, y - lerp(0.12 * L, 0, g))
    b = (x + lerp(-0.06 * L * f, 0.27 * L, g) + noise(t * 30, 2) * jit, y)
    zapato(F, *a, L, _osc(col, 0.8), _osc(suela, 0.8), f, g, brillo, _osc(cordon, 0.8), tenis)
    zapato(F, *b, L, col, suela, f, g, brillo, cordon, tenis)

def charco(F, x, y, rx, t=0.0, ry=None):
    ry = ry or rx * 0.22
    F.ellipse((x, y), rx, ry, fill=AGUA)
    F.ellipse((x - rx * 0.3, y - ry * 0.25), rx * 0.35, ry * 0.25, fill=(110, 136, 160))
    ph = (t * 0.9) % 1                                                                              # onda de la gota
    F.ellipse((x + rx * 0.2, y), rx * 0.15 + rx * 0.4 * ph, ry * 0.15 + ry * 0.4 * ph, outline=_mix((140, 170, 200), AGUA, ph), w=3)

def gotas(F, x, y, t, n=3, alto=60, seed=0):
    """gotas que caen del zapato al charco"""
    for i in range(n):
        ph = (t * 1.3 + i / n + seed * 0.37) % 1
        F.ellipse((x + (i - n / 2) * 26, y + alto * ph), 6, 9, fill=(150, 180, 210))

ZX0, CW = 100, 150                              # zapatero: x inicial y ancho de cada hueco
CY0, CY1 = PISO - 210, PISO - 30                # huecos (alto)
TAGS = ("PAPÁ", "MAMÁ", "HERMANO", "TÚ")
def zapatero(F, t, tuyos=0.0, rojo_tu=0.0):
    """mueble de la entrada: 4 huecos con etiqueta (PAPÁ, MAMÁ, HERMANO, TÚ). tuyos: tus tenis verdes en su hueco (recuerdo)"""
    x1 = ZX0 + CW * 4
    F.rect(ZX0 - 16, CY0 - 70, x1 + 16, PISO, fill=(92, 66, 46), outline=(50, 34, 24), w=4)
    F.rect(ZX0 - 26, CY0 - 82, x1 + 26, CY0 - 58, fill=(110, 80, 56))
    for i in range(4):
        cx = ZX0 + CW * i + CW / 2
        F.rect(ZX0 + CW * i + 10, CY0, ZX0 + CW * (i + 1) - 10, CY1, fill=(24, 18, 16))
        tc = _mix((236, 230, 210), (255, 90, 90), rojo_tu if i == 3 else 0)
        F.rect(cx - 62, CY0 - 50, cx + 62, CY0 - 14, fill=tc, outline=(60, 50, 40), w=2)
        tx = tr(TAGS[i]); fs = 26
        while fs > 14 and F.d.textlength(tx, font=font(fs * F.z * S)) / (F.z * S) > 110: fs -= 1
        F.text((cx, CY0 - 32), tx, fs, (40, 30, 26))
    base = CY1 - 4
    par_zapatos(F, ZX0 + CW * 0.5, base, 118, (46, 36, 32), (30, 26, 24), tenis=False)                 # papá: zapatos negros
    par_zapatos(F, ZX0 + CW * 1.5, base, 100, (196, 52, 64), (120, 30, 40), tenis=False)               # mamá: rojos
    par_zapatos(F, ZX0 + CW * 2.5, base, 86, (60, 110, 210))                                           # hermano: tenis azules
    if tuyos > 0:
        par_zapatos(F, ZX0 + CW * 3.5, base, 104, VERDE)                                               # los tuyos
    return [(ZX0 + CW * (i + 0.5), CY0 + 40) for i in range(4)]

DX0, DX1, DY0 = 780, 1090, 470                  # puerta de la calle
WX, WY = ZX0 + CW * 3.5 + 20, PISO + 150        # los zapatos mojados, delante de tu hueco
def entrada_casa(F, t, tuyos=0.0, g=0.0, jit=0.0, pasos=1.0, rojo_tu=0.0, reloj=True, zapatos=True):
    """el recibidor: pared, suelo de madera, puerta de la calle, zapatero, reloj 3:00 y, en el suelo, los zapatos mojados
    en su charco con las pisadas mojadas que vienen de la puerta. Devuelve los focos de luz"""
    F.rect(-900, -600, 2000, PISO, fill=(30, 30, 44))
    F.rect(-900, PISO, 2000, 3000, fill=(44, 34, 28))
    for k in range(8): F.line([(-900, PISO + 40 + k * 90), (2000, PISO + 40 + k * 90)], (36, 28, 22), 4)
    F.line([(-900, PISO), (2000, PISO)], (64, 52, 42), 6)
    F.rect(-900, PISO - 30, 2000, PISO, fill=(24, 24, 34))
    # puerta de la calle (cerrada), con su mirilla y una rendija de luz de farola por debajo
    F.rect(DX0 - 28, DY0 - 28, DX1 + 28, PISO, fill=(50, 40, 34))
    F.rect(DX0, DY0, DX1, PISO, fill=(70, 50, 40), outline=(36, 26, 20), w=4)
    F.rect(DX0 + 40, DY0 + 60, DX1 - 40, DY0 + 330, outline=(56, 40, 32), w=5)
    F.rect(DX0 + 40, DY0 + 400, DX1 - 40, PISO - 60, outline=(56, 40, 32), w=5)
    F.circle(((DX0 + DX1) / 2, DY0 + 200), 10, fill=(150, 140, 110))
    F.circle((DX0 + 40, 900), 16, fill=(190, 170, 120))
    F.rect(DX0, PISO - 8, DX1, PISO, fill=(120, 140, 170))
    # tapete
    F.rect(DX0 - 20, PISO + 10, DX1 + 20, PISO + 90, fill=(90, 50, 44))
    if reloj: reloj_3am(F, 330, 820, 0.55)
    zapatero(F, t, tuyos, rojo_tu)
    if pasos > 0:                                                                                     # pisadas mojadas: de la puerta a tu hueco
        pp = [(lerp(930, WX + 110, i / 5), lerp(PISO + 60, WY - 10, i / 5) + (12 if i % 2 else -10), 180) for i in range(6)]
        huellas(F, pp, pasos, col=(58, 74, 96))
    if zapatos:
        charco(F, WX, WY + 6, 190, t)
        par_zapatos(F, WX, WY, 190, MOJADO, (70, 72, 76), g=g, brillo=1.0, cordon=(110, 110, 114), jit=jit, t=t)
        gotas(F, WX + 10, WY - 50, t, 3, 56)
    return [((330, 820), 200, 0.55), ((WX, WY - 40), 260, 0.5), (((DX0 + DX1) / 2, PISO), 220, 0.35)]

def pie_descalzo(F, x, y, s=1.0, f=-1, col=PIELC, pierna=True):
    """tu pie descalzo de perfil, apoyado en (x, y) = talón; la punta hacia f. Con la pierna del pijama hacia arriba"""
    X = lambda u: x + f * u * s
    if pierna:
        F.poly([(X(-10), y - 120 * s), (X(80), y - 120 * s), (X(90), y - 1000 * s), (X(-20), y - 1000 * s)], fill=PIJAMA)
        F.poly([(X(-14), y - 120 * s), (X(84), y - 120 * s), (X(84), y - 150 * s), (X(-14), y - 150 * s)], fill=_osc(PIJAMA, 0.8))
    F.poly([(X(0), y - 120 * s), (X(70), y - 120 * s), (X(82), y - 70 * s), (X(150), y - 50 * s), (X(200), y - 34 * s),
            (X(222), y - 14 * s), (X(220), y), (X(14), y), (X(-12), y - 30 * s), (X(-10), y - 70 * s)],
           fill=col, outline=_osc(col, 0.7), w=3)                                                   # tobillo, empeine y planta
    F.ellipse((X(42), y - 74 * s), 10 * s, 12 * s, fill=_osc(col, 0.88))                           # hueso del tobillo
    for k in range(4):                                                                              # dedos
        F.line([(X(188 - k * 10), y - (6 + k * 2) * s), (X(196 - k * 10), y - (28 - k * 3) * s)], _osc(col, 0.75), 3 * s)
    F.ellipse((X(212), y - 22 * s), 8 * s, 5 * s, fill=(250, 214, 214))                            # uña del dedo gordo

def pies_pov(F, t, jit=0.0, y=1880, sep=200):
    """tus pies descalzos vistos desde arriba (primera persona), entrando por abajo"""
    for s_ in (-1, 1):
        j = noise(t * 30, 3 + s_) * jit
        x = 540 + s_ * sep / 2 + j
        F.line([(x + s_ * 40, 2500), (x, y + 120)], PIJAMA, 150)
        F.ellipse((x, y), 64, 110, fill=PIELC)
        for k in range(5):
            F.circle((x - s_ * 40 + s_ * k * 20, y - 108 + abs(k - 1.5) * 6), 16 - (k > 2) * 3, fill=_osc(PIELC, 0.94))

def piernas_oscuras(F, x, y, t, paso=0.0, sc=1.0, top=-200):
    """piernas largas y grises que bajan de la oscuridad, con tus tenis verdes. paso: fase de la caminata (0-1 por paso)"""
    ph = paso * math.pi
    for s_ in (1, -1):                                                                              # la pierna de atrás primero
        fx = x + s_ * 70 * sc * math.cos(ph)
        fy = y - max(0, s_ * math.sin(ph)) * 18 * sc
        kx, ky = lerp(x, fx, 0.5) - 26 * sc, lerp(top, fy, 0.5)                                    # rodilla, un poco hacia delante
        col = _osc(GRIS, 0.5 if s_ > 0 else 0.68)
        F.line([(x + 10 * sc * s_, top), (kx, ky), (fx + 20 * sc, fy - 40 * sc)], col, 30 * sc)
        zapato(F, fx - 20 * sc, fy, 140 * sc, VERDE if s_ < 0 else _osc(VERDE, 0.8), f=-1)
    F.rect(-900, -600, 2000, top + 4, fill=(8, 8, 12))                                             # de cintura para arriba: oscuridad
    for k in range(6):
        F.rect(-900, top + 4 + k * 12, 2000, top + 16 + k * 12, fill=_mix((8, 8, 12), (22, 23, 34), k / 6))

def escalera_arriba(F, t, puerta=0.3, luz=1.0):
    """la escalera de la casa vista de lado, con el pasillo de arriba en penumbra y la puerta de Mamá (puerta 0-1 = abierta)"""
    f = escalera_casa(F, piso_alto=700, piso_bajo=1500, x0=120, x1=980, n=12)
    MX0, MX1, MY0 = -470, -200, 150
    F.rect(MX0 - 26, MY0 - 26, MX1 + 26, 700, fill=(46, 36, 30))
    F.rect(MX0, MY0, MX1, 700, fill=_osc(CALIDA, 0.85 * luz))                                     # el cuarto de Mamá, con luz
    F.rect(MX0, MY0, MX1 - (MX1 - MX0) * 0.82 * clamp(puerta), 700, fill=(70, 54, 44), outline=(36, 26, 20), w=4)   # la hoja
    F.circle((MX1 - (MX1 - MX0) * 0.82 * clamp(puerta) - 30, 440), 10, fill=(190, 170, 120))
    if puerta > 0.02: F.poly([(MX1, 700), (MX1 + 120 * puerta, 760), (MX1 + 220 * puerta, 760), (MX1, 700)], fill=_osc(CALIDA, 0.4 * luz))
    F.rect(-900, -600, 2000, MY0 - 30, fill=(8, 8, 12))                                            # techo oscuro
    return f, [((MX0 + MX1) / 2, 420), 300, 0.9 * luz]

def copia(F, x, piso, t, sc=2.0, lean=0.0, ojos=1.0):
    """la cosa: tú (sudadera verde, tus tenis) pero gris, con los ojos negros y una sonrisa fina"""
    fig = Fig(shirt=VERDE, limb=GRIS, scale=sc)
    p = dict(QUIETO); p["body"] = 10 * lean; p["head"] = 14 * lean
    J = fig.draw(F, p, x, piso, f=-1, face="closed", t=t, stretch=1.25)
    for s_ in ("l1f", "l2f"):
        fx, fy = J[s_]; zapato(F, fx - 10 * sc, fy + 6 * sc, 62 * sc, VERDE, f=-1)
    hx, hy = J["head"]; r = L["head"] * sc
    F.circle((hx, hy), r * 1.05, fill=GRIS)
    F.d.chord([*F.P(hx - r * 1.1, hy - r * 1.15), *F.P(hx + r * 1.1, hy + r * 0.3)], 180, 360, fill=_osc(VERDE, 0.7))   # capucha
    for dx in (-0.38, 0.38):                                                                        # ojos negros, hundidos
        F.ellipse((hx + dx * r, hy - 0.02 * r), 0.26 * r, 0.36 * r * ojos + 1, fill=(4, 4, 6))
        F.circle((hx + dx * r + 0.04 * r, hy - 0.06 * r), 0.045 * r, fill=(230, 230, 230))
    pts = [(hx + u * r * 0.86, hy + 0.42 * r - 0.22 * r * (u * u)) for u in [i / 10 - 1 for i in range(21)]]   # sonrisa: de oreja a oreja
    F.line(pts, (20, 8, 10), 0.07 * r)
    for u in (-0.5, -0.2, 0.1, 0.4):
        F.line([(hx + u * r * 0.86, hy + 0.42 * r - 0.22 * r * u * u - 0.06 * r), (hx + u * r * 0.86, hy + 0.42 * r - 0.22 * r * u * u + 0.06 * r)], (20, 8, 10), 0.03 * r)
    return J

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 HAY UNOS"), 200, 64, (255, 255, 255)), (tr("ZAPATOS DE MÁS…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE LOS"), 420, 120, (255, 40, 50)), (tr("PRUEBES"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

def _pop(d, xy, txt, p, col=(255, 255, 255), fs=110):
    if p <= 0: return
    d.text(xy, txt, font=font(int(fs * p) + 1), fill=col, anchor="mm", stroke_width=max(1, int(10 * p)), stroke_fill=(0, 0, 0))

def riic(F, x, y, p, s=1.0):
    """onomatopeya del rechinido, en el mundo"""
    if p <= 0: return
    q = ease_back(min(1, p))
    for k in range(3):
        F.arc((x, y), (40 + k * 26) * s * q, 200, 250, (255, 230, 120), 6 * s)
    F.text((x + 90 * s, y - 70 * s), tr("¡RIIIC!"), 44 * s * q + 1, (255, 230, 120), stroke=4 * s, scol=(0, 0, 0))

# ---------- escenas ----------
def entrada(t, D, fi):
    """primer fotograma: el recibidor con el zapatero (3 pares y tu hueco) y, delante, los zapatos mojados en su charco.
    Cuenta: 1, 2, 3… y un ? rojo encima del par mojado"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(460, 470, k), y=lerp(1150, 1180, k), z=lerp(1.5, 1.62, k)))
    gl = entrada_casa(F, t)
    img = iluminar(F.finish(), F, [], glows=gl + [((WX, WY - 60), 260, 0.5), ((ZX0 + CW * 2, CY0 + 60), 380, 0.5)], amb=0.4, warm=CALIDA)
    pos = [(ZX0 + CW * (i + 0.5), CY0 - 110) for i in range(3)] + [(WX, WY - 260)]
    sc = [_scr(F, *p) for p in pos]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, (a, txt) in enumerate(((2.1, "1"), (2.4, "2"), (2.7, "3"))):
            _pop(d, sc[i], txt, ease_back(seg(t, a, a + 0.15)), fs=100)
        _pop(d, sc[3], "?", ease_back(seg(t, 3.25, 3.45)) * (1 + 0.05 * math.sin(t * 20)), col=ROJO, fs=180)
        return im
    hit = max(0, 1 - abs(t - 3.3) / 0.15)
    return img, dict(grain=8, overlay=ov, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3)) + 0.18 * hit), tint=((255, 0, 30), 0.04 + 0.06 * seg(t, 3.3, 3.6)))

def mojados(t, D, fi):
    """primer plano: los zapatos mojados gotean en el charco; tu pie descalzo se apoya al lado: miden lo mismo"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(WX + 90, WX + 110, k), y=lerp(WY - 60, WY - 90, k), z=lerp(1.7, 1.85, k)))
    gl = entrada_casa(F, t)
    pe = ease(seg(t, 1.2, 2.4))
    fx, fs_ = WX + 140, 0.81
    pie_descalzo(F, fx, WY + 30 - 260 * (1 - pe), fs_, f=1)
    img = iluminar(F.finish(), F, [], glows=gl + [((fx + 90, WY - 40), 240, 0.45)], amb=0.36, warm=CALIDA)
    m = ease_out(seg(t, 3.65, 3.95))
    segs = [(_scr(F, WX - 106, WY - 150), _scr(F, WX + 84, WY - 150)), (_scr(F, fx - 10 * fs_, WY - 150), _scr(F, fx + 222 * fs_, WY - 150))]
    def ov(im):
        if m <= 0: return im
        d = ImageDraw.Draw(im); Y = (255, 220, 60)
        for (x0, y0), (x1, _) in segs:
            xe = x0 + (x1 - x0) * m
            d.line((x0, y0, xe, y0), fill=Y, width=9)
            for xx in (x0, xe): d.line((xx, y0 - 28, xx, y0 + 28), fill=Y, width=9)
        (_, y0), (x1, _) = segs[0]; (x2, _), _ = segs[1]
        _pop(d, ((x1 + x2) / 2, y0), "=", m, col=Y, fs=110)
        _pop(d, (540, 520), tr("TU TALLA"), ease_back(seg(t, 3.75, 4.0)), col=Y, fs=130)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.04 + 0.08 * seg(t, 3.8, 4.2)))

def tuyos(t, D, fi):
    """tu hueco del zapatero: primero el recuerdo (tus tenis verdes rechinando, tono sepia)… y luego vacío"""
    k = ease(seg(t, 0, D))
    vacio = t >= 3.8
    F = Frame(fondo(), dict(x=lerp(ZX0 + CW * 3.2, ZX0 + CW * 3.5, k), y=lerp(CY0 + 10, CY0 + 40, k), z=lerp(2.4, 2.8, k) + 0.25 * vacio))
    gl = entrada_casa(F, t, tuyos=0.0 if vacio else 1.0, rojo_tu=float(vacio))
    if not vacio:
        for i, a in enumerate((0.7, 1.6, 2.5)):
            riic(F, ZX0 + CW * 3.5 + (40 if i % 2 else -30), CY0 + 20, seg(t, a, a + 0.2) * (1 - seg(t, a + 0.7, a + 0.8)), 0.8)
    img = iluminar(F.finish(), F, [], glows=gl + [((ZX0 + CW * 3.5, CY0 + 90), 160, 0.6 if not vacio else 0.25)], amb=0.34, warm=CALIDA)
    hit = max(0, 1 - abs(t - 3.85) / 0.15)
    tint = ((255, 190, 110), 0.3) if not vacio else ((255, 0, 30), 0.12)
    return img, dict(grain=10 if not vacio else 8, tint=tint, flash=((255, 255, 255), 0.5 * hit))

def rechinan(t, D, fi):
    """desde abajo, la escalera: por el pasillo de arriba caminan unas piernas grises que salen de la oscuridad… con tus tenis.
    Van hacia la puerta de Mamá"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(160, 40, k), y=lerp(640, 600, k), z=lerp(1.35, 1.5, k)))
    f, gm = escalera_arriba(F, t, puerta=0.25)
    pasos = [1.2, 2.55, 3.25, 4.2, 4.9]
    n = sum(1 for a in pasos if t >= a)
    paso = (n + seg(t, pasos[n] - 0.45, pasos[n]) - 1) if n < 5 else 5
    paso = max(0, paso)
    lx = lerp(230, -60, paso / 5)
    piernas_oscuras(F, lx, 700, t, paso=paso, sc=1.0, top=330)
    for a in pasos:
        riic(F, lx + 60, 600, seg(t, a, a + 0.15) * (1 - seg(t, a + 0.5, a + 0.6)), 0.9)
    img = iluminar(F.finish(), F, [], glows=[tuple(gm), ((lx, 640), 200, 0.45)], amb=0.26, warm=CALIDA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05))

def mama(t, D, fi):
    """chat con Mamá: '¿mi amor? te oigo en el pasillo' / 'pasa, ya te abro'"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(880, 820, k), z=lerp(1.06, 1.18, k)))
    msgs = [dict(txt=tr("¿mi amor? te oigo\nen el pasillo"), de="Mamá", p=seg(t, 0.7, 0.95)),
            dict(txt=tr("pasa, ya te abro"), de="Mamá", p=seg(t, 2.9, 3.15))]
    c = movil_mano(F, t, msgs, vib=1.0 if (0.7 < t < 1.0 or 2.9 < t < 3.2) else 0.0)
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03))

def cierra(t, D, fi):
    """tú, abajo, mirando arriba; la cámara sube: la puerta de Mamá se abre, las piernas entran… y la puerta se cierra"""
    k = ease(seg(t, 0.9, 2.2))
    shut = seg(t, 4.1, 4.3)
    F = Frame(fondo(), dict(x=lerp(560, -160, k), y=lerp(1250, 560, k), z=lerp(0.85, 1.35, k),
                            sx=noise(t * 40) * 14 * max(0, 1 - abs(t - 4.3) / 0.3)))
    abre = ease(seg(t, 1.6, 2.4)) * (1 - shut)
    f, gm = escalera_arriba(F, t, puerta=abre)
    e = seg(t, 2.0, 3.7)
    if e < 1:
        piernas_oscuras(F, lerp(-60, -330, e), 700, t, paso=e * 3, sc=1.0, top=330)
    de_espaldas(F, QUIETO, 700, 1900, 2.4)
    img = iluminar(F.finish(), F, [], glows=[tuple(gm)], amb=0.26, warm=CALIDA)
    hit = max(0, 1 - abs(t - 4.3) / 0.15)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.15 * shut), flash=((255, 255, 255), 0.45 * hit))

def giran(t, D, fi):
    """de perfil, a ras de suelo: tu pie descalzo a la derecha; el par mojado (punta hacia la puerta) gira solo hasta
    apuntar a tus dedos"""
    r = ease(seg(t, 0.4, 2.6))
    g, f = (r * 2, -1) if r < 0.5 else ((1 - r) * 2, 1)
    z2 = ease(seg(t, 3.0, 3.4))
    F = Frame(fondo(), dict(x=lerp(WX + 140, WX + 120, z2), y=WY - 120, z=2.0 + 0.35 * z2))
    entrada_casa(F, t, g=0.0, pasos=1.0, reloj=False, zapatos=False)
    charco(F, WX, WY + 6, 190, t)
    par_zapatos(F, WX, WY, 190, MOJADO, (70, 72, 76), f=f, g=g, brillo=1.0, cordon=(110, 110, 114), jit=5 * (0.05 < r < 0.95), t=t)
    gotas(F, WX + 10, WY - 50, t, 3, 56)
    pie_descalzo(F, WX + 250 + noise(t * 30) * 3 * z2, WY + 30, 0.81, f=-1)
    img = iluminar(F.finish(), F, [], glows=[((WX, WY - 40), 300, 0.6), ((WX + 280, WY - 60), 240, 0.4)], amb=0.3, warm=CALIDA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.04 + 0.12 * z2), flash=((255, 255, 255), 0.3 * max(0, 1 - abs(t - 3.1) / 0.15)))

def tuvoz(t, D, fi):
    """la cosa, arriba de la escalera: eres tú, gris, con tus tenis verdes… sonriendo. Habla con tu voz"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(-20, 20, k), y=lerp(380, 250, k), z=lerp(1.45, 1.8, k),
                            sx=noise(t * 40) * 10 * (1 - seg(t, 0, 0.4))))
    f, gm = escalera_arriba(F, t, puerta=0.0, luz=0.4)
    copia(F, 30, 700, t, sc=2.0, lean=ease(seg(t, 0.5, 2.2)))
    img = iluminar(F.finish(), F, [], glows=[((30, 380), 300, 0.7), tuple(gm)], amb=0.22, warm=(200, 230, 210))
    return img, dict(grain=10, tint=((255, 0, 30), 0.12), flash=((255, 255, 255), 0.5 * (1 - seg(t, 0, 0.2))),
                     glitch=0.25 if 1.0 < t < 1.2 and fi % 2 else 0.0)

def final(t, D, fi):
    """el recibidor: los zapatos mojados te miran, tu hueco vacío con la etiqueta en rojo. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo(), dict(x=lerp(WX, 540, k), y=lerp(WY - 60, 1150, k), z=lerp(1.9, 1.05, k)))
    gl = entrada_casa(F, t, g=1.0, rojo_tu=1.0)
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.3, warm=CALIDA)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(entrada=entrada, mojados=mojados, tuyos=tuyos, rechinan=rechinan, mama=mama, cierra=cierra, giran=giran, tuvoz=tuvoz, final=final)
PAUSA = dict(entrada=0.3, mojados=0.3, tuyos=0.3, rechinan=0.3, mama=0.3, cierra=0.4, giran=0.4, tuvoz=0.5, final=1.4)
