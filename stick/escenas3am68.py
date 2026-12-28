"""Si oyes esto a las 3AM — 68: "Papá maneja". Papá te recoge a las tres de la cena de Navidad. Vas atrás, detrás de
su asiento, y no dice nada: solo le ves los ojos por el retrovisor (pista). Te vibra el celular: es papá. "Ya llegué por
ti, mijo. ¿Dónde estás?". En el espejo, papá sonríe demasiado: "No le digas dónde estás". Giro: te asomas adelante…
nadie maneja, el volante gira solo. Y en el espejo, papá sigue sonriendo.
Piezas nuevas reutilizables: carretera_noche (carretera de noche desde dentro del carro: líneas que pasan, postes,
casitas con luces de Navidad en el horizonte), interior_atras (el carro visto desde el asiento de atrás: parabrisas,
tablero, los dos asientos y el retrovisor), retrovisor (pega en el espejo lo que refleja: la cara de alguien recortada
dentro del marco), adelante (el asiento del conductor visto de lado entre los asientos: vacío, con el cinturón suelto
y el volante que gira solo), celular_llama (pantalla de llamada entrante con foto y nombre, que vibra)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am50 import GRISP, PIEL_T
from escenas3am51 import papa_cara, _luces_multi
from escenas3am58 import cara_nino

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 206, 150)
TABLERO = (120, 230, 200)
ASIENTO = (64, 54, 70)
TECHO = (30, 30, 42)
LUCES = [(255, 70, 70), (255, 214, 0), (80, 220, 120), (80, 160, 255), (255, 120, 220)]

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

HZ, VX = 640, 560                  # horizonte y punto de fuga de la carretera
MIR = (290, 250, 790, 500)         # el retrovisor (mundo)
FC, FR = (560, 392), 100           # la cara de papá dentro del espejo
VOL = (300, 1170)                  # el volante

# ---------- la carretera ----------
def carretera_noche(F, t, speed=1.0):
    F.rect(-2000, -2000, 3000, HZ, fill=(28, 36, 78))
    for k in range(40):
        F.circle(((k * 137) % 1300 - 110, 120 + (k * 89) % 480), 3, fill=(220, 226, 255))
    F.poly([(-600, HZ), (-200, 560), (180, 600), (420, 575), (700, 610), (980, 560), (1500, 600), (1700, HZ)], fill=(18, 22, 44))
    for cx, n in ((90, 5), (300, 3), (860, 4), (1040, 3)):             # casitas con luces de Navidad
        for j in range(n):
            x = cx + j * 46
            F.rect(x - 18, HZ - 40, x + 18, HZ, fill=(30, 26, 40)); F.poly([(x - 22, HZ - 40), (x, HZ - 62), (x + 22, HZ - 40)], fill=(30, 26, 40))
            F.rect(x - 6, HZ - 26, x + 6, HZ - 14, fill=(255, 210, 120))
            for q in range(5):
                on = 0.6 + 0.4 * math.sin(t * 4 + q + j * 2 + cx)
                F.circle((x - 20 + q * 10, HZ - 42 + abs(q - 2) * 3), 3.5, fill=_mix((40, 30, 30), LUCES[(q + j) % 5], on))
    F.rect(-2000, HZ, 3000, 1200, fill=(14, 18, 24))
    F.poly([(VX - 20, HZ), (VX + 20, HZ), (1500, 1200), (-380, 1200)], fill=(46, 46, 56))
    F.poly([(VX - 8, HZ), (VX + 8, HZ), (900, 1200), (200, 1200)], fill=(70, 66, 60))                # luz de los faros
    for i in range(7):                                                                                 # líneas del centro
        u = (i / 7 + t * 0.55 * speed) % 1.0
        p0, p1 = u ** 2, min(1.0, (u + 0.06)) ** 2
        F.poly([(lerp(VX, VX, p0) - lerp(1, 14, p0), lerp(HZ, 1200, p0)), (VX + lerp(1, 14, p0), lerp(HZ, 1200, p0)),
                (VX + lerp(1, 14, p1), lerp(HZ, 1200, p1)), (VX - lerp(1, 14, p1), lerp(HZ, 1200, p1))], fill=(240, 220, 120))
    for i in range(4):                                                                                 # postes que pasan
        u = (i / 4 + t * 0.4 * speed) % 1.0; p = u ** 2
        for s_ in (-1, 1):
            x = VX + s_ * lerp(40, 1300, p); y = lerp(HZ, 1260, p)
            F.line([(x, y), (x, y - lerp(10, 520, p))], (30, 34, 44), lerp(2, 26, p))
            F.circle((x - s_ * lerp(2, 60, p), y - lerp(10, 520, p)), lerp(1, 16, p), fill=(255, 220, 160))

# ---------- el carro por dentro ----------
def interior_atras(t, cam, speed=1.0, mirror_dot=True):
    F = Frame(gradient((24, 26, 40), (10, 10, 16)), cam)
    carretera_noche(F, t, speed)
    F.rect(-2000, -2000, 3000, 230, fill=TECHO)                                                        # techo y pilares
    F.poly([(60, 230), (-80, 1080), (-2000, 1080), (-2000, 230)], fill=TECHO)
    F.poly([(1020, 230), (1160, 1080), (3000, 1080), (3000, 230)], fill=TECHO)
    F.line([(60, 230), (1020, 230)], (50, 50, 66), 14)
    F.d.chord([*F.P(-200, 1000), *F.P(1280, 1300)], 180, 360, fill=(28, 28, 36))                       # tablero
    F.rect(-2000, 1150, 3000, 4000, fill=(28, 28, 36))
    for k in range(3): F.circle((200 + k * 90, 1110), 28, fill=_osc(TABLERO, 0.35), outline=TABLERO, w=4)
    F.rect(640, 1090, 860, 1140, fill=(20, 40, 40), outline=TABLERO, w=3)
    for s_, (x0, x1, top, hr) in ((-1, (20, 490, 980, (140, 380, 700, 980))), (1, (600, 1070, 1010, (720, 950, 740, 1010)))):
        a0, a1, h0, h1 = hr                                                                            # cabecera
        F.line([((a0 + a1) / 2 - 50, h1), ((a0 + a1) / 2 - 50, top + 40)], (120, 120, 130), 12)
        F.line([((a0 + a1) / 2 + 50, h1), ((a0 + a1) / 2 + 50, top + 40)], (120, 120, 130), 12)
        F.d.rounded_rectangle([*F.P(a0, h0), *F.P(a1, h1)], int(60 * F.z * S), fill=ASIENTO, outline=_osc(ASIENTO, 0.6), width=int(F.k(5)))
        F.d.rounded_rectangle([*F.P(x0, top), *F.P(x1, 2600)], int(90 * F.z * S), fill=ASIENTO, outline=_osc(ASIENTO, 0.6), width=int(F.k(6)))
        for k in range(3): F.line([(x0 + 60, top + 200 + k * 220), (x1 - 60, top + 200 + k * 220)], _osc(ASIENTO, 0.8), 6)
    F.line([(540, 230), (540, MIR[1])], (40, 40, 50), 20)                                              # brazo del retrovisor
    F.d.rounded_rectangle([*F.P(MIR[0] - 14, MIR[1] - 14), *F.P(MIR[2] + 14, MIR[3] + 14)], int(50 * F.z * S), fill=(14, 14, 18))
    return F

def _fallo(G, c, r, blancos=0.0, grin=0.0):
    """lo que está mal en la cara del espejo: ojos en blanco y una sonrisa de oreja a oreja bajo el bigote"""
    hx, hy = c
    if grin > 0.02:
        w_ = r * lerp(0.4, 0.78, grin); my = hy + r * 0.62
        G.d.chord([*G.P(hx - w_, my - r * 0.25), *G.P(hx + w_, my + r * lerp(0.2, 0.42, grin))], 0, 180, fill=(70, 10, 18))
        G.d.chord([*G.P(hx - w_ * 0.94, my - r * 0.2), *G.P(hx + w_ * 0.94, my + r * 0.14)], 0, 180, fill=(240, 236, 226))
        for k in range(-7, 8): G.line([(hx + k * w_ * 0.12, my - r * 0.02), (hx + k * w_ * 0.12, my + r * 0.1)], (150, 140, 130), r * 0.018)
        for s_ in (-1, 1): G.ellipse((hx + s_ * r * 0.19, hy + r * 0.5), r * 0.25, r * 0.1, fill=(28, 22, 20))      # el bigote, encima
    if blancos > 0.02:
        for s_ in (-1, 1):
            G.ellipse((hx + s_ * r * 0.32, hy + r * 0.02), r * 0.19, r * 0.15, fill=_mix((250, 250, 246), (255, 255, 255), blancos),
                      outline=(40, 20, 24), w=r * 0.025)

def retrovisor(img, F, t, papa, mir=MIR, fc=FC, fr=FR, extra_luz=1.0):
    """pinta dentro del marco del espejo lo que refleja: el techo, la ventanilla con luces que pasan y la cara de papá"""
    papa = dict(papa); bl = papa.pop("blancos", 0.0); gr = papa.pop("grin", 0.0)
    sc = (mir[2] - mir[0]) / (MIR[2] - MIR[0])
    cam = dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy)
    G = Frame(gradient((40, 44, 70), (20, 20, 30)), cam)
    G.rect(mir[0], mir[1], mir[2], mir[3], fill=(52, 56, 84))
    G.rect(mir[0], mir[1] + 30 * sc, mir[0] + 150 * sc, mir[3], fill=(26, 32, 66))                     # ventanillas de atrás
    for k in range(6):
        x = mir[0] + ((k * 47 + t * 260) % 160) * sc - 5
        G.circle((x, mir[1] + (80 + (k * 31) % 120) * sc), 6 * sc, fill=LUCES[k % 5])
    G.rect(mir[2] - 120 * sc, mir[1] + 20 * sc, mir[2], mir[3], fill=(26, 32, 66))
    for k in range(5):
        x = mir[2] - 120 * sc + ((k * 53 + t * 220) % 130) * sc
        G.circle((x, mir[1] + (90 + (k * 37) % 110) * sc), 5 * sc, fill=LUCES[(k + 2) % 5])
    papa_cara(G, fc, fr, t, ropa="abrigo", **papa)
    _fallo(G, fc, fr, bl, gr)
    im2 = G.finish()
    cx, cy = _scr(G, fc[0], fc[1] + fr * 0.3)
    im2 = _luces_multi(im2, [(cx, cy, fr * 2.6 * G.z, 1.0 * extra_luz, (220, 235, 255))], amb=0.8)
    x0, y0 = _scr(F, mir[0], mir[1]); x1, y1 = _scr(F, mir[2], mir[3])
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((x0, y0, x1, y1), int(40 * F.z * sc), fill=255)
    img = img.copy(); img.paste(im2, (0, 0), m)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x1, y1), int(40 * F.z * sc), outline=(10, 10, 12), width=max(3, int(10 * F.z)))
    d.line([(x0 + 30 * F.z * sc, y0 + 16 * F.z * sc), (x0 + 120 * F.z * sc, y0 + 16 * F.z * sc)], fill=(220, 226, 240), width=max(2, int(5 * F.z)))
    return img

def luz_int(img, F, amb=0.68, faros=1.0, tab=1.0):
    L_ = [(*_scr(F, VX, 900), 650 * F.z, 0.9 * faros, CALIDO),
          (*_scr(F, 260, 1110), 300 * F.z, 0.7 * tab, TABLERO),
          (*_scr(F, 540, 375), 380 * F.z, 0.7, (200, 220, 255))]
    return _luces_multi(img, L_, amb=amb)

def toma_int(t, cam, papa, speed=1.0, amb=0.68):
    F = interior_atras(t, cam, speed)
    img = luz_int(F.finish(), F, amb=amb)
    return retrovisor(img, F, t, papa), F

# ---------- el asiento de adelante, vacío ----------
MIR2 = (620, 250, 1040, 460)       # el retrovisor, arriba a la derecha, en la toma del asiento vacío
def adelante(t, cam, ang=0.0, papa=None, belt=1.0):
    """el asiento del conductor de frente, vacío, con el cinturón colgando; delante, el volante girando solo; detrás,
    la ventanilla con las luces que pasan; arriba a la derecha, el retrovisor"""
    F = Frame(gradient((30, 32, 50), (12, 12, 18)), cam)
    F.rect(-200, 180, 1280, 980, fill=(30, 40, 84))                                                    # la ventanilla
    for k in range(16):
        x = (k * 173 - t * 900) % 1500 - 200
        F.line([(x, 300 + (k * 71) % 600), (x + 140, 300 + (k * 71) % 600)], LUCES[k % 5], 14)
    F.rect(-200, 980, 1280, 2400, fill=(44, 40, 54))                                                   # la puerta
    F.rect(-200, 120, 1280, 180, fill=TECHO)
    AS = (100, 86, 112)
    for xx in (390, 590):
        F.line([(xx, 640), (xx, 700)], (170, 170, 180), 16)
    F.d.rounded_rectangle([*F.P(320, 420), *F.P(660, 660)], int(70 * F.z * S), fill=AS, outline=_osc(AS, 0.6), width=int(F.k(6)))
    F.d.rounded_rectangle([*F.P(200, 680), *F.P(780, 1560)], int(110 * F.z * S), fill=AS, outline=_osc(AS, 0.6), width=int(F.k(7)))
    for k in range(4): F.line([(270, 820 + k * 170), (710, 820 + k * 170)], _osc(AS, 0.82), 8)
    F.poly([(160, 1480), (820, 1480), (930, 1760), (50, 1760)], fill=_osc(AS, 1.12), outline=_osc(AS, 0.6), w=7)
    b = belt                                                                                           # el cinturón suelto
    F.line([(230, 700), (lerp(300, 200, b), 1100), (lerp(240, 150, b), 1500)], (26, 26, 32), 46)
    F.rect(lerp(210, 120, b), 1490, lerp(270, 180, b), 1580, fill=(200, 200, 210), outline=(90, 90, 100), w=4)
    cx, cy = 470, 1240; RX, RY = 380, 270                                                              # el volante, girando solo
    F.line([(cx, cy), (cx + 40, 2100)], (30, 30, 36), 90)
    F.ellipse((cx, cy), RX, RY, outline=(16, 16, 20), w=64)
    F.ellipse((cx, cy), RX, RY, outline=(92, 92, 108), w=46)
    for a in (ang, ang + 120, ang + 240):
        r_ = math.radians(a + 90)
        F.line([(cx, cy), (cx + math.cos(r_) * RX, cy + math.sin(r_) * RY)], (92, 92, 108), 40)
    F.ellipse((cx, cy), 100, 74, fill=(70, 70, 84), outline=(20, 20, 26), w=6)
    F.circle((cx + math.cos(math.radians(ang - 90)) * RX, cy + math.sin(math.radians(ang - 90)) * RY), 22, fill=ROJO)
    F.line([(840, 120), (840, MIR2[1])], (40, 40, 50), 18)
    F.d.rounded_rectangle([*F.P(MIR2[0] - 14, MIR2[1] - 14), *F.P(MIR2[2] + 14, MIR2[3] + 14)], int(50 * F.z * S), fill=(14, 14, 18))
    img = F.finish()
    img = _luces_multi(img, [(*_scr(F, 480, 1000), 900 * F.z, 1.0, (200, 210, 255)), (*_scr(F, cx, cy), 500 * F.z, 0.8, TABLERO)], amb=0.72)
    if papa is not None:
        img = retrovisor(img, F, t, papa, mir=MIR2, fc=(MIR2[0] + 270 * 0.84, MIR2[1] + 142 * 0.84), fr=FR * 0.84)
    return img, F

# ---------- el celular ----------
def _mini_papa(d, cx, cy, r):
    """la foto de perfil de papá en la llamada: sonriente, normal"""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(120, 170, 230))
    d.ellipse((cx - r * 0.55, cy - r * 0.62, cx + r * 0.55, cy + r * 0.5), fill=PIEL_T)
    d.chord((cx - r * 0.58, cy - r * 0.72, cx + r * 0.58, cy - r * 0.05), 180, 360, fill=(28, 22, 20))
    for s_ in (-1, 1):
        d.ellipse((cx + s_ * r * 0.22 - r * 0.06, cy - r * 0.2, cx + s_ * r * 0.22 + r * 0.06, cy - r * 0.08), fill=(26, 18, 14))
        d.ellipse((cx + s_ * r * 0.12 - r * 0.16, cy + r * 0.06, cx + s_ * r * 0.12 + r * 0.16, cy + r * 0.16), fill=(28, 22, 20))
    d.chord((cx - r * 0.24, cy + r * 0.08, cx + r * 0.24, cy + r * 0.34), 0, 180, fill=(236, 232, 222))
    d.pieslice((cx - r * 0.9, cy + r * 0.45, cx + r * 0.9, cy + r * 1.7), 180, 360, fill=(58, 60, 72))
    d.pieslice((cx - r * 0.3, cy + r * 0.45, cx + r * 0.3, cy + r * 0.85), 180, 360, fill=(200, 30, 40))

def celular_llama(img, t, x0, y0, w, h, p=1.0, vib=1.0, txt="llamando…"):
    """el celular en tu mano: llamada entrante de PAPÁ, con su foto; vibra"""
    if p <= 0: return img
    a = ease_back(p)
    dx = math.sin(t * 70) * 7 * vib * (math.sin(t * 6) > -0.2)
    cx = x0 + w / 2 + dx; cy = y0 + h / 2
    w2, h2 = w * a / 2, h * a / 2
    d = ImageDraw.Draw(img)
    d.ellipse((cx - w2 * 1.05, cy + h2 * 0.45, cx + w2 * 0.3, cy + h2 * 1.15), fill=(238, 210, 186))        # tu mano
    d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), int(40 * a), fill=(16, 16, 20), outline=(90, 90, 100), width=5)
    d.rounded_rectangle((cx - w2 + 12, cy - h2 + 12, cx + w2 - 12, cy + h2 - 12), int(30 * a), fill=(22, 40, 70))
    d.ellipse((cx + w2 * 0.35, cy + h2 * 0.55, cx + w2 * 1.25, cy + h2 * 1.05), fill=(238, 210, 186))     # el pulgar
    if a < 0.6: return img
    d.text((cx, cy - h2 + 50), "3:02", font=font(int(w * 0.11)), fill=(220, 226, 240), anchor="mm")
    _mini_papa(d, cx, cy - h * 0.14, w * 0.25)
    d.text((cx, cy + h * 0.1), tr("PAPÁ"), font=font(int(w * 0.17)), fill=(255, 255, 255), anchor="mm")
    d.text((cx, cy + h * 0.19), tr(txt), font=font(int(w * 0.085)), fill=(170, 200, 230), anchor="mm")
    for s_, col in ((-1, (230, 50, 60)), (1, (60, 200, 100))):
        bx = cx + s_ * w * 0.24; by = cy + h * 0.36
        rr = w * 0.09 * (1 + (0.12 * math.sin(t * 9) if s_ > 0 else 0))
        d.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=col)
    return img

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 PAPÁ"), 200, 64, (255, 255, 255)), (tr("TE LLAMA…"), 280, 64, (255, 255, 255)),
                             (tr("NO DIGAS"), 420, 120, (255, 40, 50)), (tr("DÓNDE ESTÁS"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE HABRÍAS DICHO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _badge(d, p, txt="3:00", y=1250):
    if p <= 0: return
    d.rounded_rectangle((540 - 150 * p, y - 50, 540 + 150 * p, y + 50), 26, fill=(0, 0, 0))
    if p > 0.6: d.text((540, y), txt, font=font(76), fill=ROJO, anchor="mm")

NORMAL = dict(sonrisa=0.5, mira=(0.0, 0.3))
FALSO = dict(gris=0.7, ancha=1.0, sonrisa=1.0, ojos_vivos=False, mira=(0.0, 0.2), grin=1.0)
CAM_MIR = lambda k=0.0, z=2.2: dict(x=lerp(520, 530, k), y=lerp(393, 390, k), z=z)

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: el retrovisor enorme con la cara de papá, gris, sonrisa demasiado ancha y ojos sin brillo;
    delante, tu celular vibrando: llamada de PAPÁ, con su foto normal"""
    k = ease(seg(t, 0, D))
    img, F = toma_int(t, CAM_MIR(k, lerp(2.2, 2.3, k)), dict(FALSO, blancos=1.0))
    img = celular_llama(img, t, 50, 1000, 330, 470, p=1.0)
    return img, dict(grain=6, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def recoge(t, D, fi):
    """el carro por dentro desde el asiento de atrás: la carretera con casitas con luces; papá, normal, en el espejo"""
    k = ease(seg(t, 0, D))
    img, F = toma_int(t, dict(x=540, y=lerp(900, 880, k), z=lerp(1.0, 1.06, k)), NORMAL)
    p = ease_back(seg(t, 0.05, 0.35))
    def ov(im):
        _badge(ImageDraw.Draw(im), p)
        return im
    return img, dict(grain=6, overlay=ov)

def espejo(t, D, fi):
    """la cámara sube al retrovisor: solo sus ojos, fijos en ti, sin parpadear"""
    k = ease(seg(t, 0, D))
    img, F = toma_int(t, dict(x=lerp(540, 560, k), y=lerp(880, 380, k), z=lerp(1.0, 3.2, k)),
                      dict(sonrisa=0.2, gris=0.2 * k, ojos_vivos=False, mira=(0.0, 0.3)))
    p = ease_back(seg(t, D * 0.6, D * 0.75))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 1280), tr("NO PARPADEA"), p, col=(160, 200, 255), fs=96)
        return im
    return img, dict(grain=7, overlay=ov)

def vibra(t, D, fi):
    """tu celular, grande: llamada de PAPÁ. Detrás, desenfocado, el carro y el espejo"""
    k = ease(seg(t, 0, D))
    img, F = toma_int(t, dict(x=540, y=900, z=1.1), dict(sonrisa=0.3, gris=0.3, ojos_vivos=False))
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.35)
    img = celular_llama(img, t, 240, 560, 600, 860, p=seg(t, 0.0, 0.25) * 1.0)
    return img, dict(grain=6)

def llamada(t, D, fi):
    """tú, de cerca, con el celular en la oreja; por la ventanilla pasan las luces"""
    F = Frame(gradient((20, 22, 36), (8, 8, 14)), dict(x=540, y=960, z=1.0))
    F.rect(-100, 300, 1180, 980, fill=(24, 30, 64))
    for k in range(14):
        x = (k * 173 - t * 900) % 1500 - 200
        y = 500 + (k * 71) % 380
        F.line([(x, y), (x + 120, y)], LUCES[k % 5], 14)
    F.rect(-100, 980, 1180, 2400, fill=ASIENTO)
    F.rect(-100, 240, 1180, 300, fill=TECHO)
    cara_nino(F, (500, 1000), 300, t, miedo=lerp(0.5, 0.95, seg(t, 0, D * 0.7)), mira=(0.6, 0.0), luz=0.6)
    hx = 500 + 300 * 0.8                                                                               # el celular en la oreja
    F.d.rounded_rectangle([*F.P(hx - 20, 860), *F.P(hx + 110, 1150)], int(30 * S), fill=(16, 16, 20), outline=(90, 90, 100), width=6)
    F.ellipse((hx + 60, 1130), 90, 70, fill=(238, 210, 186))
    img = F.finish()
    img = _luces_multi(img, [(500, 1000, 700, 1.0, (190, 210, 255))], amb=0.6)
    return img, dict(grain=7)

def sonrie(t, D, fi):
    """el espejo de cerca: la sonrisa de papá se estira, la piel se le pone gris; te habla sin dejar de sonreír"""
    k = ease(seg(t, 0, D)); sm = seg(t, D * 0.1, D * 0.6)
    img, F = toma_int(t, CAM_MIR(k, lerp(2.4, 2.7, k)),
                      dict(gris=lerp(0.2, 0.7, sm), ancha=lerp(0.2, 1.0, sm), grin=sm, sonrisa=1.0, ojos_vivos=False, mira=(0.0, 0.2),
                           habla=1.0 if t > D * 0.45 else 0.0))
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.05 * sm))

REVEAL = 0.4
def giro(t, D, fi):
    """te asomas entre los asientos… el asiento del conductor está vacío y el volante gira solo; arriba, el espejo
    sigue con papá sonriendo"""
    tr_ = D * REVEAL
    if t < tr_:
        q = ease(seg(t, 0, tr_))
        img, F = toma_int(t, dict(x=lerp(540, 520, q), y=lerp(900, 1000, q), z=lerp(1.0, 1.35, q)),
                          dict(FALSO, gris=0.5), amb=0.62)
        return img, dict(grain=8, dark=0.15 * q)
    q = seg(t, tr_, D)
    ang = math.sin((t - tr_) * 2.2) * 40
    img, F = adelante(t, dict(x=lerp(520, 540, ease(q)), y=lerp(1040, 900, ease(q)), z=lerp(1.0, 1.08, ease(q))), ang=ang,
                      papa=dict(FALSO, gris=0.75, blancos=1.0))
    fl = 0.4 * max(0.0, 1 - (t - tr_) / 0.18)
    p = ease_back(seg(t, tr_ + 0.3, tr_ + 0.6))
    def ov(im):
        _pop(ImageDraw.Draw(im), (540, 1000), tr("NADIE MANEJA"), p, col=ROJO, fs=104)
        return im
    return img, dict(grain=9, overlay=ov, flash=((255, 255, 255), fl), tint=((255, 0, 30), 0.08),
                     glitch=0.3 if abs(t - tr_) < 0.06 else 0.0)

def final(t, D, fi):
    """el espejo con papá gris y la sonrisa enorme; el asiento vacío. La regla"""
    ang = math.sin(t * 2.2) * 40
    img, F = adelante(t, dict(x=540, y=900, z=1.0), ang=ang, papa=dict(FALSO, gris=0.8, blancos=1.0))
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.15, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, recoge=recoge, espejo=espejo, vibra=vibra, llamada=llamada, sonrie=sonrie, giro=giro, final=final)
PAUSA = dict(dos=0.2, recoge=0.15, espejo=0.2, vibra=0.15, llamada=0.25, sonrie=0.3, giro=0.6, final=1.0)
