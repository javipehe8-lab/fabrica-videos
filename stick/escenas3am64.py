"""Si oyes esto a las 3AM — 64: "Papá llegó seco". Papá se fue a la cena del trabajo sin paraguas y llueve toda la noche.
A las once mamá pone la cadena de la puerta (pista). A las tres papá está en la entrada: seco, zapatos limpios y una
sonrisa que no se le borra. Mamá te escribe: "Papá se queda con el tío. No hay taxis". Papá abre los brazos: "¿No me das
un abrazo?". Giro: detrás de él, la cadena de la puerta sigue puesta: nunca entró, ya estaba adentro.
Piezas nuevas reutilizables: entrada_lluvia (la entrada de la casa de noche: puerta con vidrio y lluvia detrás, cadena
de seguridad que se puede poner o quitar, paraguas colgado, puerta abierta a la lluvia y alguien delante), cadena
(cadena de seguridad de puerta: puesta en su riel o colgando), papa_seco (papá con abrigo: gris, sonrisa ancha, ojos en
blanco, brazos abiertos para abrazar), burbuja_msg (notificación del celular con texto que se ajusta solo) y relampago."""
import math
from PIL import ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am50 import _mano, PIEL_T, GRISP
from escenas3am51 import papa_cara, _luces_multi, _sombra, _osc, _scr, ABRIGO

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 206, 150)
LLUVIA = (150, 180, 255)
PARED = (112, 86, 74)
MADERA = (104, 64, 40)
PISO = (70, 46, 34)
NOCHE = (34, 44, 78)

DOOR = (480, 360, 1040, 2200)      # puerta de la calle (la cerradura y la cadena, a la derecha)
WIN = (590, 470, 930, 1060)        # el vidrio de la puerta
CH_F = (1062, 1250)                # placa de la cadena en el marco
CH_K = (930, 1236)                 # el botón de la cadena metido en su riel (puesta)
PP = (360, 1030)                   # papá en la entrada
RP = 270
GANCHO = (150, 1060)               # el paraguas colgado

RAYOS = (0.35, 3.1, 6.4)           # momentos de relámpago dentro de cada escena (s)
def relampago(t, k=1.0):
    return k * max(max(0.0, 1 - abs(t - r0) / 0.07) + 0.6 * max(0.0, 1 - abs(t - r0 - 0.18) / 0.06) for r0 in RAYOS)

def lluvia_v(F, x0, y0, x1, y1, t, n=70, col=(170, 190, 240)):
    rnd = random.Random(11)
    for i in range(n):
        x = rnd.uniform(x0 - 40, x1 + 40); sp = rnd.uniform(1400, 2000)
        y = y0 + ((rnd.random() * (y1 - y0) + t * sp) % (y1 - y0))
        F.line([(x, y), (x - 12, y + 60)], col, 3)

def afuera(F, t, x0, y0, x1, y1, ray=0.0):
    """la noche de lluvia: cielo, la calle con un farol y la lluvia"""
    F.rect(x0, y0, x1, y1, fill=_mix(NOCHE, (200, 214, 255), ray * 0.7))
    F.rect(x0, y0 + (y1 - y0) * 0.62, x1, y1, fill=_mix((26, 30, 46), (120, 130, 170), ray * 0.6))       # calle mojada
    fx = x0 + (x1 - x0) * 0.75
    F.line([(fx, y0 + (y1 - y0) * 0.2), (fx, y0 + (y1 - y0) * 0.66)], (20, 22, 30), 10)
    F.circle((fx, y0 + (y1 - y0) * 0.2), 22, fill=(255, 220, 150))                                      # farol
    for k in range(3):                                                                                 # charcos con reflejo
        F.ellipse((x0 + (x1 - x0) * (0.2 + k * 0.3), y0 + (y1 - y0) * (0.75 + 0.07 * k)), 60, 10, fill=(90, 100, 140))
    lluvia_v(F, x0, y0, x1, y1, t)

def cadena(F, puesta=1.0, brillo=0.0):
    """la cadena de seguridad: riel en la puerta, placa en el marco. puesta 0-1: el botón va del aire (colgando) al riel"""
    met = _mix((170, 170, 176), (255, 60, 60), brillo)
    F.rect(860, CH_K[1] - 16, 1010, CH_K[1] + 16, fill=_osc(met, 0.8), outline=(60, 60, 66), w=3)       # riel
    F.rect(870, CH_K[1] - 5, 1000, CH_K[1] + 5, fill=(50, 50, 56))
    F.rect(CH_F[0] - 14, CH_F[1] - 40, CH_F[0] + 14, CH_F[1] + 40, fill=_osc(met, 0.85), outline=(60, 60, 66), w=3)
    p = ease(puesta)
    kx, ky = lerp(CH_F[0] - 10, CH_K[0], p), lerp(CH_F[1] + 170, CH_K[1], p)
    n = 9
    for i in range(n + 1):                                                                             # eslabones (cuelgan con comba)
        q = i / n
        x = lerp(CH_F[0], kx, q); y = lerp(CH_F[1], ky, q) + math.sin(math.pi * q) * lerp(10, 26, p)
        F.ellipse((x, y), 11, 7, outline=met, w=5)
    F.circle((kx, ky), 13, fill=met, outline=(60, 60, 66), w=3)

def paraguas(F, x, y, s=1.0):
    """paraguas cerrado colgado de un gancho, seco"""
    F.circle((x, y - 10 * s), 10 * s, fill=(60, 60, 66))
    F.arc((x - 18 * s, y + 30 * s), 18 * s, 180, 360, (30, 30, 34), 9 * s)
    F.line([(x - 36 * s, y + 30 * s), (x - 36 * s, y + 60 * s)], (30, 30, 34), 9 * s)
    F.poly([(x - 36 * s, y + 60 * s), (x - 70 * s, y + 360 * s), (x - 36 * s, y + 420 * s), (x - 2 * s, y + 360 * s)], fill=(40, 70, 140), outline=(24, 40, 90), w=3 * s)
    F.line([(x - 36 * s, y + 420 * s), (x - 36 * s, y + 460 * s)], (30, 30, 34), 6 * s)

def papa_seco(F, c, r, t, gris=0.0, ancha=0.0, sonrisa=0.6, blancos=0.0, brazos=0.0, habla=0.0, rim=None, mira=(0.0, 0.0)):
    """papá con su abrigo de la cena (sin bufanda mojada: seco), sonriendo. blancos 0-1: los ojos se quedan en blanco;
    brazos 0-1: abre los brazos para un abrazo"""
    hx, hy = c
    piel = _mix(PIEL_T, GRISP, gris)
    if brazos > 0.02:
        b = ease(brazos); ab = _mix(ABRIGO, (30, 30, 36), gris * 0.5)
        for s_ in (-1, 1):
            sh = (hx + s_ * r * 1.25, hy + r * 1.75)
            hnd = (hx + s_ * r * lerp(1.4, 2.25, b), hy + r * lerp(2.9, 1.65, b) + math.sin(t * 2 + s_) * r * 0.03)
            el = (lerp(sh[0], hnd[0], 0.55) + s_ * r * 0.15, lerp(sh[1], hnd[1], 0.5) + r * 0.25)
            F.line([sh, el, hnd], ab, r * 0.5)
            _mano(F, hnd[0], hnd[1] - r * 0.05, r / 95, gris=gris)
    papa_cara(F, c, r, t, ropa="abrigo", sonrisa=sonrisa, ancha=ancha, gris=gris, habla=habla, rim=rim, mira=mira,
              ojos_vivos=(gris < 0.25 and blancos < 0.1))
    if blancos > 0.02:
        w = _mix(piel, (255, 255, 255), blancos)
        for s_ in (-1, 1):
            F.ellipse((hx + s_ * r * 0.32, hy + r * 0.02), r * 0.19, r * 0.15, fill=w, outline=_mix(piel, (20, 10, 12), blancos), w=r * 0.025)

def entrada_lluvia(t, cam, papa=None, pp=PP, rp=RP, abierta=False, puesta=1.0, brillo=0.0, ray=0.0, mano_c=None):
    """la entrada de noche: la puerta de la calle con su vidrio y la lluvia detrás, la cadena, el paraguas colgado.
    papa: kwargs de papa_seco (None = nadie); abierta: la puerta abierta a la lluvia (papá en el umbral);
    mano_c: (x, y) una mano que pone la cadena"""
    F = Frame(gradient((60, 44, 40), (24, 18, 18)), cam)
    x0, y0, x1, y1 = DOOR if abierta else WIN
    afuera(F, t, x0, y0, x1, y1, ray)
    F.rect(-2000, -2000, 3000, DOOR[1], fill=PARED); F.rect(-2000, -2000, DOOR[0], 4000, fill=PARED); F.rect(DOOR[2], -2000, 3000, 4000, fill=PARED)
    for i in range(-14, 24):                                                                           # papel tapiz de rombos
        for j in range(-6, 16):
            x, y = i * 120 + (j % 2) * 60, j * 120
            if DOOR[0] - 30 < x < DOOR[2] + 30 and y > DOOR[1] - 30: continue
            F.poly([(x, y - 14), (x + 10, y), (x, y + 14), (x - 10, y)], fill=_osc(PARED, 1.18))
    F.rect(-2000, 1880, 3000, 4000, fill=PISO); F.line([(-2000, 1880), (3000, 1880)], _osc(PISO, 1.4), 10)
    paraguas(F, *GANCHO)
    if not abierta:
        for r_ in ((DOOR[0], DOOR[1], DOOR[2], WIN[1]), (DOOR[0], WIN[3], DOOR[2], DOOR[3]), (DOOR[0], WIN[1], WIN[0], WIN[3]), (WIN[2], WIN[1], DOOR[2], WIN[3])):
            F.rect(*r_, fill=MADERA)
        F.rect(WIN[0] - 12, WIN[1] - 12, WIN[2] + 12, WIN[3] + 12, outline=(60, 34, 20), w=14)
        F.line([((WIN[0] + WIN[2]) / 2, WIN[1]), ((WIN[0] + WIN[2]) / 2, WIN[3])], (60, 34, 20), 10)
        for k in range(2): F.line([(WIN[0] + 20, WIN[1] + 160 + k * 60), (WIN[0] + 120 + k * 50, WIN[1] + 30)], (220, 230, 255), 4)
        for k in range(2): F.rect(DOOR[0] + 60, WIN[3] + 90 + k * 380, DOOR[2] - 60, WIN[3] + 400 + k * 380, outline=_osc(MADERA, 0.72), w=7)
        F.circle((DOOR[2] - 50, 1420), 20, fill=(214, 172, 64))                                        # pomo
        cadena(F, puesta, brillo)
    else:                                                                                              # la hoja abierta, hacia dentro
        F.poly([(DOOR[0], DOOR[1]), (DOOR[0] - 120, DOOR[1] - 60), (DOOR[0] - 120, DOOR[3] + 80), (DOOR[0], DOOR[3])], fill=_osc(MADERA, 0.85), outline=(50, 30, 20), w=4)
    F.rect(DOOR[0] - 24, DOOR[1] - 24, DOOR[2] + 24, DOOR[1], fill=(56, 34, 22))                       # marco
    F.rect(DOOR[0] - 24, DOOR[1], DOOR[0], DOOR[3], fill=(56, 34, 22)); F.rect(DOOR[2], DOOR[1], DOOR[2] + 24, DOOR[3], fill=(56, 34, 22))
    if mano_c is not None:
        mx, my = mano_c
        F.line([(mx + 20, my + 40), (mx + 260, my + 420)], (176, 150, 214), 60)                        # manga del pijama de mamá
        F.ellipse((mx, my), 38, 32, fill=(238, 204, 180), outline=(170, 140, 120), w=3)                # la mano que empuja el botón
        F.line([(mx - 10, my - 10), (mx - 30, my - 46)], (238, 204, 180), 16)
    if papa is not None:
        papa_seco(F, pp, rp, t, **papa)
    return F

def luz(img, F, amb=0.5, lampara=1.0, ray=0.0, pp=PP, rp=RP):
    L_ = [(*_scr(F, 120, 420), 900 * F.z, lampara, CALIDO),
          (*_scr(F, (WIN[0] + WIN[2]) / 2, (WIN[1] + WIN[3]) / 2), 620 * F.z, 0.7 + 0.6 * ray, LLUVIA),
          (*_scr(F, pp[0], pp[1]), rp * 1.8 * F.z, 0.8 * lampara, CALIDO)]
    return _luces_multi(img, L_, amb=min(1.0, amb + 0.35 * ray))

def burbuja_msg(d, p, quien, texto, y=420, ini="M", col=(176, 150, 214)):
    """notificación del celular: avatar, remitente y texto (se ajusta en 1-2 líneas)"""
    if p <= 0: return
    a = ease_back(p)
    x0, x1 = 90, 990
    fs = 40
    words = texto.split(); lines = [texto]
    if d.textlength(texto, font=font(fs)) > x1 - x0 - 170:
        best = None
        for i in range(1, len(words)):
            l1, l2 = " ".join(words[:i]), " ".join(words[i:])
            m = max(d.textlength(l1, font=font(fs)), d.textlength(l2, font=font(fs)))
            if best is None or m < best[0]: best = (m, [l1, l2])
        lines = best[1]
    h = (100 + 52 * len(lines)) * a
    d.rounded_rectangle((x0, y - h / 2, x1, y + h / 2), 34, fill=(24, 26, 32), outline=(90, 92, 104), width=4)
    if a < 0.6: return
    top = y - (100 + 52 * len(lines)) / 2
    d.ellipse((x0 + 24, top + 26, x0 + 116, top + 118), fill=col)
    d.text((x0 + 70, top + 72), ini, font=font(48), fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 140, top + 46), quien, font=font(34), fill=(180, 184, 196), anchor="lm")
    for i, ln in enumerate(lines):
        d.text((x0 + 140, top + 100 + i * 52), ln, font=font(fs), fill=(255, 255, 255), anchor="lm")

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: papá en la entrada, cara grande, piel gris y sonrisa demasiado ancha; detrás, por el vidrio de
    la puerta, la lluvia y un relámpago. Está seco"""
    k = ease(seg(t, 0, D)); ray = relampago(t, 0.8)
    F = entrada_lluvia(t, dict(x=lerp(520, 500, k), y=lerp(950, 940, k), z=lerp(1.06, 1.12, k)),
                       papa=dict(gris=0.6, ancha=0.85, sonrisa=1.0, rim=(150, 170, 220)), ray=ray)
    img = luz(F.finish(), F, amb=0.62, ray=ray)
    return img, dict(grain=6, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def sale(t, D, fi):
    """el recuerdo: a las nueve papá se va a la cena por la puerta abierta, saludando, bajo la lluvia. El paraguas se queda
    colgado"""
    k = ease(seg(t, 0, D)); ray = relampago(t, 0.6)
    F = entrada_lluvia(t, dict(x=lerp(560, 520, k), y=lerp(1120, 1100, k), z=lerp(1.0, 1.08, k)), abierta=True,
                       papa=dict(sonrisa=0.8, mira=(-0.6, 0.0)), pp=(780, 1240), rp=190, ray=ray)
    img = _luces_multi(F.finish(), [(*_scr(F, 120, 420), 900 * F.z, 1.0, CALIDO), (*_scr(F, 760, 1200), 600, 0.6, CALIDO)], amb=0.66 + 0.3 * ray)
    p1 = ease_back(seg(t, 0.1, 0.4)); p2 = ease_back(seg(t, D * 0.55, D * 0.75))
    gx, gy = _scr(F, GANCHO[0] - 36, GANCHO[1] + 200)
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), "9:00 PM", p1, col=AMAR, fs=96)
        _pop(d, (max(280, gx + 40), gy - 330), tr("SIN PARAGUAS"), p2, col=(255, 255, 255), fs=64)
        return im
    return img, dict(grain=5, overlay=ov)

def cadena_esc(t, D, fi):
    """pista: once de la noche, la mano de mamá pone la cadena de la puerta. Clic"""
    k = ease(seg(t, 0, D)); pu = ease(seg(t, D * 0.15, D * 0.6)); ray = relampago(t, 0.4)
    kx, ky = lerp(CH_F[0] - 10, CH_K[0], pu), lerp(CH_F[1] + 170, CH_K[1], pu)
    F = entrada_lluvia(t, dict(x=lerp(930, 950, k), y=lerp(1180, 1200, k), z=lerp(2.1, 2.35, k)), puesta=pu,
                       mano_c=(kx + 34, ky + 44) if pu < 0.98 or t < D * 0.75 else None, ray=ray)
    img = _luces_multi(F.finish(), [(*_scr(F, 950, 1200), 700, 1.0, CALIDO)], amb=0.55)
    p1 = ease_back(seg(t, 0.05, 0.35)); p2 = ease_back(seg(t, D * 0.6, D * 0.72))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), "11:00 PM", p1, col=AMAR, fs=96)
        _pop(d, (540, 1180), tr("¡CLIC!"), p2, col=(255, 255, 255), fs=110)
        return im
    return img, dict(grain=6, overlay=ov)

def entra(t, D, fi):
    """3:00: papá en la entrada, a oscuras, sonriendo; el abrigo seco, ni una gota. Truena afuera"""
    k = ease(seg(t, 0, D)); ray = relampago(t, 0.7)
    F = entrada_lluvia(t, dict(x=lerp(420, 400, k), y=lerp(1150, 1120, k), z=lerp(1.35, 1.55, k)),
                       papa=dict(gris=0.2, ancha=0.35, sonrisa=1.0, rim=(130, 150, 200)), ray=ray)
    img = luz(F.finish(), F, amb=0.45, lampara=0.6, ray=ray)
    p = ease_back(seg(t, 0.05, 0.35)); p2 = ease_back(seg(t, D * 0.4, D * 0.55))
    def ov(im):
        d = ImageDraw.Draw(im)
        if p > 0:
            d.rounded_rectangle((540 - 150 * p, 250, 540 + 150 * p, 350), 26, fill=(0, 0, 0))
            if p > 0.6: d.text((540, 300), "3:00", font=font(76), fill=ROJO, anchor="mm")
        _pop(d, (860, 1180), tr("¿SECO?"), p2, col=(160, 200, 255), fs=100)
        return im
    return img, dict(grain=7, overlay=ov)

def mensaje(t, D, fi):
    """el celular vibra: mamá, desde su cuarto. Detrás, papá sigue en la entrada, sonriendo, mirándote"""
    k = ease(seg(t, 0, D)); ray = relampago(t, 0.5)
    F = entrada_lluvia(t, dict(x=lerp(400, 390, k), y=lerp(1180, 1160, k), z=lerp(1.5, 1.62, k)),
                       papa=dict(gris=0.3, ancha=0.5, sonrisa=1.0, rim=(130, 150, 200)), ray=ray)
    img = luz(F.finish(), F, amb=0.42, lampara=0.55, ray=ray)
    p = seg(t, 0.15, 0.55)
    def ov(im):
        d = ImageDraw.Draw(im)
        burbuja_msg(d, p, tr("Mamá · 3:01"), tr("Papá se queda con el tío. No hay taxis."), y=440)
        return im
    return img, dict(grain=7, overlay=ov, tint=((255, 0, 30), 0.03))

def abrazo(t, D, fi):
    """papá abre los brazos, la sonrisa se estira de más, gris: '¿No me das un abrazo?'"""
    k = ease(seg(t, 0, D)); b = ease(seg(t, D * 0.15, D * 0.6)); ray = relampago(t, 0.5)
    F = entrada_lluvia(t, dict(x=lerp(440, 420, k), y=lerp(1180, 1200, k), z=lerp(1.0, 1.12, k)),
                       papa=dict(gris=lerp(0.3, 0.55, k), ancha=lerp(0.5, 0.95, k), sonrisa=1.0, brazos=b,
                                 habla=1.0 if t > D * 0.35 else 0.0, rim=(130, 150, 200)), ray=ray)
    img = luz(F.finish(), F, amb=0.4, lampara=0.55, ray=ray)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.04 * k))

def giro(t, D, fi):
    """giro: detrás de papá, la cadena de la puerta sigue puesta (brilla roja). La cámara se abre: papá, con los brazos
    abiertos, se queda con los ojos en blanco y la sonrisa enorme"""
    pan = ease(seg(t, D * 0.45, D * 0.62))
    o = ease(seg(t, D * 0.6, D * 0.68))
    br = 0.5 + 0.5 * math.sin(t * 9)
    cam = dict(x=lerp(950, 560, pan), y=lerp(1240, 1120, pan), z=lerp(2.2, 1.05, pan))
    F = entrada_lluvia(t, cam, brillo=br * (1 - 0.5 * pan),
                       papa=dict(gris=0.55 + 0.15 * o, ancha=0.95, sonrisa=1.0, brazos=1.0, blancos=o, rim=(150, 60, 70)), ray=0.0)
    img = luz(F.finish(), F, amb=0.48, lampara=0.85)
    cx, cy = _scr(F, 990, CH_K[1])
    p2 = ease_back(seg(t, D * 0.12, D * 0.3))
    def ov(im):
        d = ImageDraw.Draw(im)
        if pan < 0.5:
            rr = 190 * F.z / 2.2 * (1 + 0.05 * br)
            d.ellipse((cx - rr * 1.3, cy - rr, cx + rr * 1.3, cy + rr), outline=ROJO, width=12)
            _pop(d, (540, 1540), tr("SIGUE PUESTA"), p2 * (1 - pan * 2), col=ROJO, fs=110)
        return im
    fl = 0.3 * max(0.0, 1 - abs(t - D * 0.6) / 0.12)
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.04 + 0.08 * o), flash=((255, 255, 255), fl),
                     glitch=0.25 if abs(t - D * 0.62) < 0.05 else 0.0)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 PAPÁ"), 200, 64, (255, 255, 255)), (tr("LLEGA SECO…"), 280, 64, (255, 255, 255)),
                             (tr("NO LO"), 420, 120, (255, 40, 50)), (tr("ABRACES"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LO HABRÍAS ABRAZADO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def final(t, D, fi):
    """papá en la penumbra roja, brazos abiertos, ojos en blanco; la cadena puesta detrás. La regla"""
    F = entrada_lluvia(t, dict(x=560, y=820, z=1.05), brillo=0.6,
                       papa=dict(gris=0.7, ancha=1.0, sonrisa=1.0, brazos=1.0, blancos=1.0, rim=(150, 60, 70)))
    img = luz(F.finish(), F, amb=0.42, lampara=0.75)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.12, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, sale=sale, cadena=cadena_esc, entra=entra, mensaje=mensaje, abrazo=abrazo, giro=giro, final=final)
PAUSA = dict(dos=0.2, sale=0.15, cadena=0.2, entra=0.2, mensaje=0.2, abrazo=0.3, giro=0.6, final=1.0)
