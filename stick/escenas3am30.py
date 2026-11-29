"""Si oyes esto a las 3AM — 30: "La ubicación compartida". Tu cuarto con la cama alta, la mesilla con el reloj (3:00) y,
a la derecha, un armario con espejo: en el espejo la cama sale VACÍA aunque tú estás tumbado (la pista). Tu novia (Sofía)
te escribe desde su casa; en el mapa de ubicación compartida tu punto, con tu foto, avanza por su calle hasta su puerta.
Por la mirilla ella ve a alguien con tu cara y una sonrisa enorme. Giro: tu reflejo se fue del espejo.
Piezas nuevas reutilizables: armario_espejo (armario con espejo y, dentro, la cama reflejada y vacía), mapa_app (móvil con el
mapa de ubicación compartida: manzanas, tu casa, su casa, tu punto con tu foto y la tarjeta de abajo), avatar_tu (tu foto de
perfil redonda), llamada_app (pantalla de llamada saliente / sin respuesta), vista_mirilla (lo que se ve por una mirilla:
rellano con ojo de pez y alguien con tu cara sonriendo) y nota_voz (notificación de nota de voz con su onda)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, CASA_A, CASA_B
from escenas3am3 import paredes, PISO
from escenas3am5 import _osc, cama_alta, COLCHON, HUECO
from escenas3am14 import reflejo_fig, QUIETO
from escenas3am21 import chat_grupo, tu_en_cama
from escenas3am24 import _movil, _ojo_pez, reloj_hora, PX, PY

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
LUNA = (170, 190, 255)
ROSA = (236, 96, 150)
VERDE = (60, 200, 130)
PIELC = (240, 232, 222)
EX0, EY0, EX1, EY1 = 925, PISO - 615, 1135, PISO - 70        # el espejo del armario
ESP_C = ((EX0 + EX1) / 2, (EY0 + EY1) / 2)
NOVIA = "Sofía"
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "m": gradient((12, 12, 16), (4, 4, 6)), "r": gradient((60, 44, 30), (24, 18, 12))}[k]
    return _BG[k]

# ---------- piezas ----------
def armario_espejo(F, t, luz=0.4):
    """armario a la derecha con la puerta de espejo. Dentro, el cuarto reflejado: la cama… vacía, con la manta apartada"""
    F.rect(EX0 - 45, EY0 - 55, EX1 + 45, PISO, fill=(70, 54, 44), outline=(36, 26, 20), w=5)
    F.rect(EX0, EY0, EX1, EY1, fill=_osc((40, 46, 70), 0.6 + 0.4 * luz))                         # el reflejo del cuarto
    F.rect(EX0, PISO - 120, EX1, EY1, fill=_osc((24, 24, 36), 0.6 + 0.4 * luz))                   # suelo reflejado
    hb = PISO - 205; col = PISO - 250                                                             # la cama reflejada (cabecero a la derecha)
    F.rect(EX0, hb, EX1 - 30, PISO - 110, fill=(6, 6, 10))
    F.rect(EX0, hb - 18, EX1 - 30, hb + 4, fill=_osc((78, 56, 42), 0.8))
    F.rect(EX0, col, EX1 - 30, hb - 18, fill=_osc((150, 158, 196), 0.55 + 0.35 * luz))            # sábana lisa: nadie
    F.rect(EX1 - 30, col - 150, EX1, PISO - 110, fill=_osc((80, 58, 46), 0.8))                    # cabecero
    F.rect(EX1 - 130, col - 30, EX1 - 36, col + 2, fill=_osc((222, 226, 240), 0.55 + 0.35 * luz))  # almohada, sin hundir
    F.poly([(EX0, col - 8), (EX0 + 70, col - 22), (EX0 + 95, hb - 18), (EX0, hb - 18)], fill=_osc((60, 72, 120), 0.8))  # manta apartada
    F.line([(EX0 + 30, EY0 + 40), (EX0 + 120, EY0 + 10)], (150, 160, 190), 4)                     # brillo del cristal
    F.line([(EX0 + 30, EY0 + 80), (EX0 + 80, EY0 + 62)], (120, 130, 160), 3)
    F.rect(EX0, EY0, EX1, EY1, outline=(170, 172, 176), w=8)
    F.circle((EX0 - 22, (EY0 + EY1) / 2), 8, fill=(196, 168, 96))                                 # tirador

def cuarto(F, t, face="scared", sienta=0.0, jit=0.5, luz=0.4, movil=True):
    paredes(F, col=(26, 28, 44))
    F.rect(330, 560, 560, 790, fill=(10, 14, 30), outline=(70, 66, 80), w=12)                      # ventana con luna
    F.line([(445, 560), (445, 790)], (70, 66, 80), 8); F.circle((500, 610), 18, fill=(200, 210, 240))
    armario_espejo(F, t, luz=luz)
    F.rect(745, PISO - 190, 860, PISO, fill=(70, 54, 44), outline=(40, 30, 24), w=4)               # mesilla
    reloj_hora(F, 802, PISO - 222, 0.27, "3:00")
    cama_alta(F, t=t)
    return tu_en_cama(F, t, face=face, movil=movil, jit=jit, sienta=sienta)

def glows_cuarto(J, luz=0.4, movil=1.0):
    g = [(ESP_C, 260, 0.25 + 0.5 * luz), ((802, PISO - 222), 140, 0.6), ((500, 610), 220, 0.35)]
    if movil > 0: g += [(J["a1h"], 260, 0.9 * movil), (J["head"], 160, 0.5 * movil)]
    return g

def avatar_tu(F, c, r, borde=VERDE):
    """tu foto de perfil: tu cara redonda sobre la sudadera verde"""
    x, y = c
    F.circle((x, y), r + 5, fill=borde)
    F.circle((x, y), r, fill=(30, 40, 60))
    F.ellipse((x, y + r * 0.85), r * 0.8, r * 0.45, fill=TU.shirt)
    F.circle((x, y - r * 0.12), r * 0.5, fill=PIELC)
    for dx in (-0.18, 0.18): F.circle((x + dx * r, y - r * 0.18), r * 0.07, fill=(20, 20, 24))
    F.line([(x - r * 0.15, y + r * 0.08), (x + r * 0.15, y + r * 0.08)], (60, 40, 40), max(2, r * 0.06))

def avatar_ella(F, c, r):
    F.circle(c, r + 5, fill=(255, 255, 255)); F.circle(c, r, fill=ROSA)
    F.text(c, "S", r * 1.1, (255, 255, 255))

def _tu_pos(cx, cy, u, entra):
    x = lerp(cx - 70, cx + 158, ease(u))
    return x, lerp(cy - 150, cy - 222, ease(entra))

def mapa_app(F, t, u=0.0, entra=0.0, vib=0.0, mano=True):
    """el mapa de ubicación compartida. u 0-1: tu punto avanza por su calle; entra 0-1: entra en su portal.
    Devuelve el punto de tu avatar"""
    cx, cy = _movil(F, t, vib, mano=mano)
    F.rect(cx - 226, cy - 414, cx + 226, cy + 414, fill=(20, 24, 32))
    F.text((cx - 150, cy - 385), "3:00", 36, ROJO)
    F.rect(cx - 226, cy - 360, cx + 226, cy - 292, fill=(30, 36, 48))
    F.text((cx, cy - 326), tr("UBICACIÓN COMPARTIDA"), 28, (210, 216, 228))
    top, bot = cy - 292, cy + 250
    F.rect(cx - 226, top, cx + 226, bot, fill=(66, 70, 84))                                         # calles
    cols = ((cx - 226, cx - 96), (cx - 56, cx + 96), (cx + 136, cx + 226))
    rows = ((top, cy - 172), (cy - 128, cy + 40), (cy + 80, bot))
    for i, (x0, x1) in enumerate(cols):
        for j, (y0, y1) in enumerate(rows):
            F.rect(x0, y0, x1, y1, fill=(36, 40, 52))
            if (i + j) % 2 == 0: F.rect(x0 + 14, y0 + 14, x1 - 14, y1 - 14, fill=(42, 48, 60))
    F.rect(cols[2][0] + 6, rows[0][0] + 6, cols[2][1] - 6, rows[0][1] - 6, outline=ROSA, w=4)        # su edificio
    F.text((cx - 168, cy - 150), tr("SU CALLE"), 20, (150, 156, 170))
    # tu casa: abajo a la izquierda, lejos
    hx, hy = cx - 160, cy + 150
    F.poly([(hx - 30, hy), (hx, hy - 28), (hx + 30, hy)], fill=(200, 204, 214)); F.rect(hx - 22, hy, hx + 22, hy + 30, fill=(200, 204, 214))
    F.text((hx, hy + 56), tr("TU CASA"), 22, (200, 204, 214))
    for k in range(9):                                                                              # el camino punteado
        a = k / 8
        F.circle((lerp(hx + 20, cx - 70, a), lerp(hy - 40, cy - 150, a)), 4, fill=(120, 126, 140))
    # ella
    sx, sy = cx + 181, cy - 250
    F.poly([(sx - 12, sy + 26), (sx, sy + 46), (sx + 12, sy + 26)], fill=(255, 255, 255))
    avatar_ella(F, (sx, sy), 26)
    # tú
    x, y = _tu_pos(cx, cy, u, entra)
    ph = (t * 1.2) % 1
    F.circle((x, y), 34 + 40 * ph, outline=_osc(VERDE, 1 - ph), w=4)
    F.poly([(x - 12, y + 30), (x, y + 50), (x + 12, y + 30)], fill=VERDE)
    avatar_tu(F, (x, y), 30 * (1 - 0.3 * ease(entra)))
    # tarjeta de abajo
    F.rect(cx - 226, cy + 250, cx + 226, cy + 414, fill=(30, 34, 46))
    avatar_tu(F, (cx - 160, cy + 330), 40)
    F.text((cx + 30, cy + 300), tr("Tú"), 40, (240, 242, 246))
    F.text((cx + 30, cy + 352), tr("En su casa · ahora") if entra > 0.5 else tr("En su calle · ahora"), 28, (255, 110, 110))
    return (x, y)

def llamada_app(F, t, estado="llama", vib=0.0):
    cx, cy = _movil(F, t, vib)
    F.rect(cx - 226, cy - 414, cx + 226, cy + 414, fill=(16, 20, 30))
    F.text((cx - 150, cy - 385), "3:00", 36, ROJO)
    if estado == "llama":
        for k in range(3):
            ph = (t * 0.9 + k / 3) % 1
            F.circle((cx, cy - 170), 96 + 90 * ph, outline=_osc(ROSA, 0.7 * (1 - ph)), w=5)
    avatar_ella(F, (cx, cy - 170), 90)
    F.text((cx, cy - 20), NOVIA, 56, (240, 242, 246))
    F.text((cx, cy + 50), tr("Llamando…") if estado == "llama" else tr("SIN RESPUESTA"), 36,
           (170, 180, 196) if estado == "llama" else ROJO)
    F.circle((cx, cy + 290), 52, fill=(220, 50, 50))
    F.line([(cx - 24, cy + 296), (cx - 10, cy + 282), (cx + 10, cy + 282), (cx + 24, cy + 296)], (255, 255, 255), 10)
    return (cx, cy - 170)

def chat_ella(F, t, msgs, vib=0.0, sub=None):
    F.line([(150, 1800), (370, 1320)], TU.shirt, 84); F.circle((430, 1250), 64, fill=PIELC)
    c = chat_grupo(F, t, msgs, NOVIA, sub=sub if sub is not None else tr("en línea"), vib=vib, privado=True)
    cx = c[0]
    avatar_ella(F, (cx - 170, 900 - 300), 34)
    return c

_MIR = {}
def _mascara(w, h, cxy, r):
    key = (w, h, cxy, r)
    if key not in _MIR:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt((xx - cxy[0]) ** 2 + (yy - cxy[1]) ** 2)
        _MIR[key] = np.clip((r - d) / 10, 0, 1)[..., None]
    return _MIR[key]

def vista_mirilla(t, sonrisa=1.0, z=1.0, abre=0.0, mira=0.0):
    """lo que ve ella por la mirilla: el rellano con su bombilla y, delante de la puerta, alguien con tu cara, tu sudadera
    y una sonrisa demasiado ancha. Ojo de pez y todo lo de fuera del círculo, negro"""
    F = Frame(fondo("r"), dict(x=540, y=lerp(690, 630, mira), z=z))
    F.rect(-900, -400, 2000, 1250, fill=(78, 62, 46))
    F.rect(-900, 1250, 2000, 3000, fill=(40, 30, 24)); F.line([(-900, 1250), (2000, 1250)], (30, 22, 16), 8)
    F.rect(-420, 300, 80, 1250, fill=(52, 40, 30), outline=(30, 22, 16), w=6)                     # la puerta de enfrente
    F.rect(1000, 300, 1500, 1250, fill=(52, 40, 30), outline=(30, 22, 16), w=6)
    F.text((-170, 400), "4B", 50, (196, 168, 96)); F.text((1250, 400), "4D", 50, (196, 168, 96))
    F.line([(540, -400), (540, 200)], (30, 24, 18), 5); F.circle((540, 230), 30, fill=(255, 224, 160))  # bombilla del rellano
    J = reflejo_fig(F, QUIETO, 540, 640, 2.4, t=t, cara="sonrisa", sonrisa=sonrisa, abre=abre)
    img = iluminar(F.finish(), F, [], glows=[((540, 230), 700, 1.0), ((540, 640), 300, 0.5)], amb=0.3, warm=(255, 220, 160))
    img = _ojo_pez(img)
    m = _mascara(W, H, (540, 890), 460)
    a = np.asarray(img, np.float32) * m
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.ellipse((540 - 472, 890 - 472, 540 + 472, 890 + 472), outline=(150, 120, 70), width=18)
    return img, J

def nota_voz(img, t, k=1.0, y=230):
    """notificación arriba: nota de voz de Sofía, con la onda"""
    if k <= 0: return img
    d = ImageDraw.Draw(img)
    yy = y - 160 * (1 - ease_out(k))
    d.rounded_rectangle((70, yy - 95, 1010, yy + 95), 34, fill=(24, 26, 34), outline=(90, 94, 110), width=3)
    d.ellipse((100, yy - 50, 200, yy + 50), fill=ROSA); d.text((150, yy), "S", font=font(56), fill=(255, 255, 255), anchor="mm")
    d.text((230, yy - 40), NOVIA + " · " + tr("nota de voz"), font=font(36), fill=(240, 242, 246), anchor="lm")
    for i in range(26):
        x = 240 + i * 28
        h = 6 + 26 * abs(math.sin(t * 8 + i * 0.8) * math.sin(t * 2.1 + i * 0.3))
        d.rectangle((x - 8, yy + 30 - h, x + 8, yy + 30 + h), fill=ROSA)
    return img

def burbuja(img, txt, k, y=300):
    """tu respuesta en una burbuja verde, en pantalla"""
    if k <= 0: return img
    d = ImageDraw.Draw(img)
    fs = int(54 * ease_back(min(1, k)) + 1)
    w = d.textlength(txt, font=font(fs))
    d.rounded_rectangle((540 - w / 2 - 44, y - 56, 540 + w / 2 + 44, y + 56), 30, fill=(40, 110, 80))
    d.text((540, y), txt, font=font(fs), fill=(240, 242, 246), anchor="mm")
    return img

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TU UBICACIÓN"), 200, 62, (255, 255, 255)), (tr("ESTÁ DONDE NO ESTÁS…"), 280, 62, (255, 255, 255)),
                             (tr("AVISA A QUIEN"), 420, 110, (255, 40, 50)), (tr("VIVA ALLÍ"), 545, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _msg1(p=1.0): return [dict(txt=tr("¿qué haces\nen mi portal?"), de=NOVIA, p=p)]

# ---------- escenas ----------
def portal(t, D, fi):
    """primer fotograma: el mensaje de ella, muy cerca y vibrando, a las 3:00. Se abre el plano al chat entero"""
    k = ease(seg(t, D * 0.2, D * 0.9))
    F = Frame(fondo("m"), dict(x=lerp(420, 540, k), y=lerp(720, 820, k), z=lerp(2.1, 1.15, k)))
    vib = max(0, 1 - t / 0.8)
    chat_ella(F, t, _msg1(), vib=vib, sub=tr("escribiendo…") if t > D * 0.6 else None)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9)], amb=0.4, warm=AZUL)
    return img, dict(grain=9, flash=(ROJO, 0.35 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.07))

def cama(t, D, fi):
    """el cuarto: tú tumbado con el móvil. En el espejo del armario la cama sale vacía (nadie lo dice). Tu respuesta"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(560, 620, k), y=lerp(1010, 990, k), z=lerp(1.12, 1.04, k)))
    J = cuarto(F, t, face="scared", jit=0.3)
    img = iluminar(F.finish(), F, [], glows=glows_cuarto(J), amb=0.22, warm=LUNA)
    p = seg(t, D * 0.45, D * 0.6)
    return img, dict(grain=8, overlay=lambda im: burbuja(im, tr("estoy en mi cama"), p, y=330))

def mapa(t, D, fi):
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=lerp(540, 560, k), y=lerp(900, 860, k), z=lerp(1.0, 1.25, k)))
    p = mapa_app(F, t, u=0.12 * k)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9), (p, 120, 0.6)], amb=0.4, warm=AZUL)
    return img, dict(grain=8, flash=((255, 255, 255), 0.25 * (1 - seg(t, 0, 0.2))))

def mueve(t, D, fi):
    """muy cerca: tu punto avanza solo por su calle hacia su portal"""
    u = 0.12 + 0.78 * seg(t, D * 0.1, D * 0.95)
    k = ease(seg(t, 0, D * 0.5))
    x, y = _tu_pos(PX, PY, u, 0)
    F = Frame(fondo("m"), dict(x=lerp(560, x + 30, k), y=lerp(860, y + 40, k), z=lerp(1.25, 2.5, k)))
    p = mapa_app(F, t, u=u)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9), (p, 140, 0.7)], amb=0.4, warm=AZUL)
    return img, dict(grain=9, tint=((255, 0, 30), 0.06 + 0.06 * k))

def llamas(t, D, fi):
    """la llamas: suena… nadie. SIN RESPUESTA. Y llega su mensaje"""
    estado = "llama" if t < D * 0.55 else "nada"
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(900, 880, k), z=lerp(1.05, 1.15, k)))
    c = llamada_app(F, t, estado, vib=0.6 if t > D * 0.8 else 0.0)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9), (c, 200, 0.5)], amb=0.4, warm=AZUL)
    n = seg(t, D * 0.8, D * 0.9)
    return img, dict(grain=9, overlay=lambda im: nota_voz(im, t, n, y=320))

def mirilla(t, D, fi):
    """lo que ve ella por la mirilla: tú, en su rellano, con una sonrisa enorme, acercándote"""
    k = ease(seg(t, 0, D))
    s = lerp(0.55, 1.0, ease(seg(t, D * 0.15, D * 0.6)))
    img, J = vista_mirilla(t, sonrisa=s, z=lerp(1.0, 1.35, k), abre=0.2 * math.sin(t * 3) ** 2, mira=k)
    hit = max(0, 1 - abs(t - D * 0.6) / 0.15)
    return img, dict(grain=12, tint=((255, 0, 30), 0.06 + 0.1 * hit), overlay=lambda im: nota_voz(im, t, 1.0, y=320),
                     glitch=0.25 if 0 < t - D * 0.58 < 0.2 else 0.0)

def espejo(t, D, fi):
    """te incorporas y miras al armario; la cámara va hacia el espejo"""
    sienta = ease(seg(t, 0.1, 0.9))
    k = ease(seg(t, D * 0.2, D))
    F = Frame(fondo(), dict(x=lerp(500, ESP_C[0] - 40, k), y=lerp(1000, ESP_C[1], k), z=lerp(1.15, 1.9, k)))
    J = cuarto(F, t, face="scared", sienta=sienta, jit=0.8, luz=0.4 + 0.3 * k)
    img = iluminar(F.finish(), F, [], glows=glows_cuarto(J, luz=0.4 + 0.3 * k), amb=0.22, warm=LUNA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05))

def vacia(t, D, fi):
    """el espejo, muy cerca: la cama reflejada está vacía y lisa. Corte al mapa: tu punto entra en su casa"""
    cut = D * 0.42
    if t < cut:
        k = ease(seg(t, 0, cut))
        F = Frame(fondo(), dict(x=ESP_C[0], y=lerp(ESP_C[1], PISO - 230, k), z=lerp(2.2, 3.0, k)))
        J = cuarto(F, t, face="scared", sienta=1.0, jit=1.0, luz=0.8)
        img = iluminar(F.finish(), F, [], glows=glows_cuarto(J, luz=0.9) + [((EX0 + 100, PISO - 240), 220, 0.6)], amb=0.24, warm=LUNA)
        return img, dict(grain=10, tint=((255, 0, 30), 0.08), flash=((255, 255, 255), 0.35 * max(0, 1 - t / 0.25)))
    tt = t - cut
    e = seg(tt, 0.1, (D - cut) * 0.7)
    x, y = _tu_pos(PX, PY, 1.0, e)
    F = Frame(fondo("m"), dict(x=x - 20, y=y + 60, z=2.6))
    p = mapa_app(F, t, u=1.0, entra=e)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9), (p, 140, 0.7)], amb=0.4, warm=AZUL)
    return img, dict(grain=10, tint=((255, 0, 30), 0.12 + 0.12 * e), glitch=0.35 if tt < 0.2 else 0.0,
                     flash=(ROJO, 0.3 * max(0, 1 - tt / 0.25)))

def final(t, D, fi):
    """a oscuras: el cuarto, el móvil en tu mano y el espejo con la cama vacía. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo(), dict(x=lerp(900, 700, k), y=lerp(1000, 1000, k), z=lerp(1.5, 1.0, k)))
    J = cuarto(F, t, face="scared", sienta=1.0, jit=1.5, luz=0.7)
    img = iluminar(F.finish(), F, [], glows=glows_cuarto(J, luz=0.7), amb=0.14, warm=LUNA)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(portal=portal, cama=cama, mapa=mapa, mueve=mueve, llamas=llamas, mirilla=mirilla, espejo=espejo, vacia=vacia, final=final)
PAUSA = dict(portal=0.3, cama=0.3, mapa=0.3, mueve=0.3, llamas=0.4, mirilla=0.6, espejo=0.4, vacia=0.6, final=2.0)
