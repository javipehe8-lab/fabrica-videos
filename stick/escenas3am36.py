"""Si oyes esto a las 3AM — 36: "El asistente que llamó por ti". A las tres, Mamá abre la puerta de la calle porque cree que la
llamaste tú. Tu asistente de IA: "Listo. Llamé a tu mamá con tu voz". El historial dice "confirmado"… con tu voz. Mamá escribe:
"ya te abrí, ¿por qué no subes?". Algo con tu silueta sube la escalera. El asistente: "¿Le digo a Mamá que eres tú?". Gritas que
no; en el pasillo, tu voz contesta "sí". Mamá abre su puerta y lo abraza.
Piezas nuevas reutilizables: FALSO (el que se hace pasar por ti: tu sudadera, a oscuras, ojos blancos) y falso(), puerta_calle
(la puerta de la calle abierta de par en par a la noche, con el reloj 3:00 en la pared), orbe (el orbe del asistente de IA que
late), pantalla_asistente (el celular con el asistente, su bocadillo y botones SÍ/NO), pasillo_mama (pasillo con la puerta de
Mamá y la tuya entreabierta)."""
import math
from PIL import ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, MAMA, pelo_mama, escalera_casa, CASA_A, CASA_B, COCINA
from escenas3am2 import cara_palida
from escenas3am3 import paredes, PISO
from escenas3am5 import _osc
from escenas3am21 import chat_grupo
from escenas3am24 import _movil, reloj_hora, ojos_ir, PX, PY
from escenas3am35 import burbuja

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
MORADO = (170, 110, 255)
CIAN = (90, 220, 255)
VERDE = (60, 200, 130)
PIELC = (240, 232, 222)
FALSO = Fig(shirt=(34, 92, 76), limb=(120, 120, 128), scale=0.85)    # tu sudadera verde… en la sombra
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "m": gradient((12, 12, 18), (4, 4, 6)), "c": gradient((40, 32, 30), (14, 11, 12))}[k]
    return _BG[k]

# ---------- piezas ----------
def falso(F, p, x, y, f=1, t=0.0, cara=0.0):
    """el que tiene tu voz: tu silueta y tu sudadera, la cara en sombra. cara>0: gira la cabeza y enseña una cara pálida.
    Devuelve (J, ojos)"""
    J = FALSO.draw(F, p, x, y, f=f, face="closed", t=t)
    hx, hy = J["head"]; r = L["head"] * FALSO.scale
    F.d.chord([*F.P(hx - r - 12, hy - r - 14), *F.P(hx + r + 12, hy + r + 30)], 150, 390, fill=(24, 64, 54))   # capucha
    if cara > 0.5:
        cara_palida(F, (hx, hy), r * 1.05, abre=0.5 + 0.5 * cara)
        return J, [(hx - r * 0.3, hy), (hx + r * 0.3, hy)]
    F.circle((hx, hy), r, fill=(14, 14, 18))
    return J, [(hx - 9 + 6 * f, hy - 2), (hx + 9 + 6 * f, hy - 2)]

def mama(F, p, x, y, f=1, face="neutral", movil=False):
    J = MAMA.draw(F, p, x, y, f=f, face=face)
    pelo_mama(F, J)
    if movil:
        hx, hy = J["a1h"]
        F.rect(hx - 12, hy - 34, hx + 12, hy + 8, fill=(18, 18, 22)); F.rect(hx - 8, hy - 30, hx + 8, hy + 4, fill=AZUL)
    return J

DX0, DX1, DY0 = 560, 880, PISO - 720           # la puerta de la calle

def puerta_calle(F, t):
    """recibidor: la puerta de la calle abierta de par en par a la noche; reloj 3:00 en la pared"""
    F.rect(-900, -400, 2000, PISO, fill=(32, 32, 46))
    F.rect(-900, PISO, 2000, 3000, fill=(40, 32, 28)); F.line([(-900, PISO), (2000, PISO)], (60, 50, 42), 6)
    F.rect(-900, PISO - 36, 2000, PISO, fill=(24, 24, 34))
    F.rect(DX0 - 30, DY0 - 30, DX1 + 30, PISO, fill=(54, 42, 34))                                   # marco
    F.rect(DX0, DY0, DX1, PISO, fill=(3, 4, 8))                                                     # la noche
    for k in range(9):                                                                             # árboles al fondo
        x = DX0 + 20 + k * 36
        F.poly([(x, PISO - 260 - 50 * (k % 3)), (x - 26, PISO - 120), (x + 26, PISO - 120)], fill=(8, 10, 16))
    F.rect(DX0, PISO - 120, DX1, PISO, fill=(6, 7, 12))
    F.poly([(DX1, DY0), (DX1 + 120, DY0 - 50), (DX1 + 120, PISO + 50), (DX1, PISO)], fill=(74, 54, 42), outline=(36, 26, 20), w=4)
    F.circle((DX1 + 100, PISO - 340), 10, fill=(210, 190, 120))
    reloj_hora(F, 330, 820, 0.5, txt="3:00")
    F.line([(1020, PISO), (1020, PISO - 620)], (60, 44, 34), 12)                                    # perchero
    F.ellipse((1000, PISO - 520), 40, 90, fill=(90, 70, 110))

def orbe(F, c, r, t, k=1.0, rojo=0.0):
    """el orbe del asistente de IA: anillos que laten"""
    if k <= 0: return
    x, y = c
    for i in range(3):
        ph = (t * 1.3 + i / 3) % 1
        col = _osc(mix_col(CIAN, ROJO, rojo), 0.7 * (1 - ph) * k)
        F.d.ellipse([*F.P(x - r * (1 + 0.8 * ph), y - r * (1 + 0.8 * ph)), *F.P(x + r * (1 + 0.8 * ph), y + r * (1 + 0.8 * ph))],
                    outline=col, width=max(1, int(6 * F.z * S)))
    b = 1 + 0.08 * math.sin(t * 7)
    F.circle((x, y), r * b, fill=_osc(mix_col(MORADO, ROJO, rojo), k))
    F.circle((x - r * 0.15, y - r * 0.15), r * 0.7 * b, fill=_osc(mix_col(CIAN, (255, 120, 120), rojo), k))
    F.circle((x - r * 0.3, y - r * 0.3), r * 0.3 * b, fill=(230, 250, 255))

def mix_col(a, b, x):
    return tuple(int(lerp(a[i], b[i], clamp(x))) for i in range(3))

def _globo(F, cx, y, lineas, p, rojo=False, fs=40):
    if p <= 0: return
    q = ease_back(min(1, p))
    h = 58 * len(lineas) + 30
    F.rect(cx - 200, y, cx + 200, y + h * q, fill=(70, 18, 24) if rojo else (40, 42, 58), outline=(200, 60, 70) if rojo else (90, 92, 120), w=3)
    if q < 0.9: return
    for i, ln in enumerate(lineas):
        f_ = fs
        while f_ > 20 and F.d.textlength(ln, font=font(f_ * S)) / S > 370: f_ -= 2
        F.text((cx, y + 45 + i * 58), ln, f_, (255, 120, 120) if rojo else (240, 242, 250))

def pantalla_asistente(F, t, vib=0.0, rojo=0.0):
    """celular en la mano con el asistente abierto: hora 3:00, orbe, nombre. Devuelve (cx, cy)"""
    cx, cy = _movil(F, t, vib)
    F.text((cx - 150, cy - 380), "3:00", 36, ROJO)
    orbe(F, (cx, cy - 210), 78, t, rojo=rojo)
    F.text((cx, cy - 92), tr("ASISTENTE"), 30, (170, 180, 210))
    return cx, cy

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TU ASISTENTE"), 200, 64, (255, 255, 255)), (tr("LLAMA POR TI…"), 280, 64, (255, 255, 255)),
                             (tr("NO CONFIRMES"), 420, 120, (255, 40, 50)), (tr("NADA"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# pasillo de arriba: tu puerta entreabierta a la izquierda, la de Mamá a la derecha
MX0, MX1 = 640, 880
def pasillo_mama(F, t, abre=0.0, tu_puerta=True):
    paredes(F, col=(30, 30, 46))
    for x in (300, 1000): F.rect(x - 70, 560, x + 70, 720, fill=(52, 46, 40), outline=(30, 26, 22), w=6)   # cuadros
    F.rect(255, 590, 345, 690, fill=(110, 130, 150)); F.rect(955, 590, 1045, 690, fill=(130, 110, 90))
    F.rect(MX0 - 24, PISO - 590, MX1 + 24, PISO, fill=(46, 38, 32))
    luz = 0.3 + 0.7 * ease(abre)
    F.rect(MX0, PISO - 566, MX1, PISO, fill=_osc(COCINA, luz))                                       # su cuarto, con luz
    gap = (MX1 - MX0 - 20) * ease(abre)
    F.poly([(MX0 + gap, PISO - 566), (MX1, PISO - 566), (MX1, PISO), (MX0 + gap, PISO)], fill=(84, 66, 52), outline=(40, 30, 24), w=4)
    if abre < 0.05: F.rect(MX0, PISO - 10, MX1, PISO, fill=_osc(COCINA, 0.85))
    F.circle((MX0 + gap + 28, PISO - 290), 11, fill=(220, 196, 120))
    if tu_puerta:                                                                                   # tu puerta, a la izquierda
        F.rect(-40, PISO - 590, 220, PISO, fill=(46, 38, 32)); F.rect(-16, PISO - 566, 196, PISO, fill=(10, 12, 24))
        F.poly([(-16, PISO - 566), (60, PISO - 590), (60, PISO + 20), (-16, PISO)], fill=(84, 66, 52), outline=(40, 30, 24), w=4)
    return ((MX0 + MX1) / 2, PISO - 300)

# ---------- escenas ----------
def puerta(t, D, fi):
    """primer fotograma: Mamá en bata, con el celular en la oreja, abre la puerta de la calle; en la noche, alguien con tu
    sudadera y ojos blancos. Reloj 3:00 en la pared"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(600, 640, k), y=lerp(1030, 1040, k), z=lerp(1.45, 1.6, k)))
    puerta_calle(F, t)
    J, ojos = falso(F, add(pose(a1u=6, a2u=-6), jitter(t, 0.8, 3)), 760, PISO - 10, f=-1, t=t)
    J2 = mama(F, add(pose(body=-4, a1u=160, a1l=150, a2u=70, a2l=10), jitter(t, 0.6, 2)), 420, PISO, f=1, face="happy", movil=True)
    img = iluminar(F.finish(), F, [], glows=[(J2["a1h"], 180, 0.8), ((330, 820), 200, 0.7), ((420, 1000), 380, 0.4),
                                            ((740, 1100), 260, 0.18)], amb=0.45, warm=AZUL)
    img = ojos_ir(img, F, ojos, k=0.8 + 0.2 * math.sin(t * 5), r=5)
    return img, dict(grain=8, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.05))

def asistente(t, D, fi):
    """tu celular: el asistente se enciende solo y habla"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(880, 840, k), z=lerp(1.0, 1.1, k)))
    cx, cy = pantalla_asistente(F, t, vib=1.0 - seg(t, 0.3, 0.6))
    _globo(F, cx, cy - 30, [tr("Listo."), tr("Llamé a tu mamá"), tr("con tu voz.")], seg(t, 0.3, 0.6))
    for i in range(14):                                                                             # onda de voz
        h = 8 + 40 * abs(math.sin(t * 11 + i * 0.8)) * (1 if t < D * 0.85 else 0.1)
        F.rect(cx - 182 + i * 26, cy + 300 - h, cx - 170 + i * 26, cy + 300 + h, fill=CIAN)
    img = iluminar(F.finish(), F, [], glows=[((cx, cy - 210), 260, 0.9), ((cx, cy), 600, 0.7)], amb=0.3, warm=AZUL)
    return img, dict(grain=8)

def historial(t, D, fi):
    """el historial del asistente: 3:00, llamar a Mamá, orden de voz: TÚ… CONFIRMADO en rojo; zoom"""
    k = ease(seg(t, D * 0.45, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(820, 940, k), z=lerp(1.05, 1.6, k)))
    cx, cy = _movil(F, t)
    F.text((cx - 150, cy - 380), "3:00", 36, ROJO)
    F.text((cx, cy - 300), tr("HISTORIAL"), 46, (230, 232, 240))
    F.line([(cx - 200, cy - 250), (cx + 200, cy - 250)], (60, 64, 80), 3)
    filas = [(tr("2:58  Escuchando…"), (150, 156, 170)), (tr("3:00  Llamar a Mamá"), (240, 242, 250)), (tr("Voz reconocida: TÚ"), (255, 214, 80))]
    for i, (txt, col) in enumerate(filas):
        if t > 0.2 + 0.35 * i: F.text((cx, cy - 190 + i * 80), txt, 34, col)
    for i in range(14):                                                                             # tu voz grabada
        h = 6 + 34 * abs(math.sin(i * 1.3) * math.sin(i * 0.5 + 1))
        F.rect(cx - 182 + i * 26, cy + 80 - h, cx - 170 + i * 26, cy + 80 + h, fill=(255, 214, 80))
    p = ease_back(seg(t, D * 0.55, D * 0.68))
    if p > 0:
        F.rect(cx - 190 * p, cy + 170 - 60 * p, cx + 190 * p, cy + 170 + 60 * p, fill=(110, 18, 26), outline=ROJO, w=5)
        if p > 0.8: F.text((cx, cy + 172), tr("CONFIRMADO"), 50, (255, 255, 255))
    img = iluminar(F.finish(), F, [], glows=[((cx, cy), 600, 0.9)], amb=0.3, warm=AZUL)
    hit = seg(t, D * 0.55, D * 0.6)
    return img, dict(grain=9, tint=((255, 0, 30), 0.04 + 0.14 * hit), flash=(ROJO, 0.3 * max(0, 1 - abs(t - D * 0.58) / 0.12)))

def mensaje(t, D, fi):
    """chat con Mamá: 'ya te abrí' y, en rojo, '¿por qué no subes?'"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(860, 800, k), z=lerp(1.08, 1.22, k)))
    F.line([(150, 1800), (370, 1320)], TU.shirt, 84); F.circle((430, 1250), 64, fill=PIELC)
    msgs = [dict(txt=tr("ya te abrí"), de="Mamá", p=seg(t, 0.25, 0.5)),
            dict(txt=tr("¿por qué no subes?"), de="Mamá", p=seg(t, D * 0.55, D * 0.65), rojo=True)]
    c = chat_grupo(F, t, msgs, tr("Mamá"), sub=tr("en línea"), privado=True, vib=1.0 if t < 0.3 or D * 0.55 < t < D * 0.62 else 0.0)
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    return img, dict(grain=8, tint=((255, 0, 30), 0.1 * seg(t, D * 0.5, D)))

def escalera(t, D, fi):
    """la escalera de lado: abajo la puerta de la calle abierta; arriba, la puerta de Mamá con luz. Tu silueta sube despacio"""
    u = lerp(0.88, 0.42, ease(seg(t, 0, D)))
    x0_, y0_ = lerp(120, 900, u), lerp(700, 1300, u)
    F = Frame(fondo("a"), dict(x=x0_ - 60, y=y0_ - 120, z=1.3))
    path = escalera_casa(F)
    F.rect(1000, 700, 1260, 1300, fill=(3, 4, 8)); F.rect(980, 680, 1000, 1300, fill=(54, 42, 34))   # la calle, abierta
    F.rect(-200, 140, 60, 700, fill=(70, 56, 46), outline=(30, 24, 20), w=6)                         # puerta de Mamá
    F.rect(-200, 690, 60, 700, fill=_osc(COCINA, 0.9))
    x, y = path(u)
    J, ojos = falso(F, walk(t, 0.45, 0.45), x, y, f=-1, t=t)
    img = iluminar(F.finish(), F, [], glows=[((-70, 700), 260, 0.8), ((x, y - 150), 260, 0.35)], amb=0.3, warm=COCINA)
    img = ojos_ir(img, F, ojos, k=0.9, r=4.5)
    return img, dict(grain=10, tint=((255, 0, 30), 0.05 + 0.08 * seg(t, D * 0.5, D)))

def pregunta(t, D, fi):
    """el asistente pregunta, con botones SÍ / NO; tu pulgar tiembla encima"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(860, 900, k), z=lerp(1.0, 1.25, k)))
    cx, cy = pantalla_asistente(F, t, vib=1.0 - seg(t, 0.2, 0.5), rojo=0.6)
    _globo(F, cx, cy - 30, [tr("¿Le digo a Mamá"), tr("que eres tú?")], seg(t, 0.2, 0.5), rojo=True)
    for bx, txt, col in ((cx - 105, tr("SÍ"), (40, 150, 90)), (cx + 105, tr("NO"), (190, 40, 50))):
        F.rect(bx - 90, cy + 190, bx + 90, cy + 300, fill=col, outline=(240, 240, 250), w=3)
        F.text((bx, cy + 247), txt, 56, (255, 255, 255))
    tx = cx + 60 + noise(t * 20) * 14
    F.line([(tx + 300, cy + 900), (tx + 40, cy + 420)], PIELC, 90)                                     # pulgar
    F.circle((tx + 30, cy + 400), 52, fill=PIELC)
    img = iluminar(F.finish(), F, [], glows=[((cx, cy - 210), 260, 0.9), ((cx, cy), 600, 0.7)], amb=0.3, warm=AZUL)
    return img, dict(grain=9, tint=((255, 0, 30), 0.06 + 0.1 * seg(t, D * 0.6, D)))

def gritas(t, D, fi):
    """pasillo de arriba: tú gritas NO desde tu puerta; frente a la puerta de Mamá, tu silueta contesta SÍ en rojo"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(480, 580, k), y=lerp(1060, 1040, k), z=lerp(1.3, 1.45, k)))
    pasillo_mama(F, t)
    TU.draw(F, add(pose(body=-6, a1u=40, a1l=60, a2u=30, a2l=60), jitter(t, 2, 4)), 260, PISO, f=1, face="scared")
    J, ojos = falso(F, add(pose(), jitter(t, 0.5, 6)), 560, PISO, f=1, t=t)
    burbuja(F, 300, PISO - 380, tr("¡NO!"), seg(t, 0.15, 0.4) * (1 - seg(t, D * 0.55, D * 0.62)), w=150)
    burbuja(F, 520, PISO - 380, tr("SÍ"), seg(t, D * 0.8, D * 0.86), rojo=True, w=130)
    img = iluminar(F.finish(), F, [], glows=[((760, PISO - 5), 260, 0.6), ((760, PISO - 300), 320, 0.3), ((260, PISO - 200), 220, 0.25)], amb=0.32, warm=COCINA)
    img = ojos_ir(img, F, ojos, k=0.9, r=4.5)
    hit = seg(t, D * 0.8, D * 0.84)
    return img, dict(grain=10, tint=((255, 0, 30), 0.05 + 0.18 * hit), glitch=0.25 if 0 < t - D * 0.8 < 0.25 and fi % 2 else 0.0)

def _abrazo(F, t, gira):
    luz = pasillo_mama(F, t, abre=1.0, tu_puerta=False)
    J = mama(F, add(pose(body=-10, a1u=100, a1l=70, a2u=80, a2l=80), jitter(t, 1, 3)), 640, PISO, f=1, face="happy")
    J2, ojos = falso(F, add(pose(body=12, a1u=-90, a1l=-40, a2u=-70, a2l=-30), jitter(t, 0.6, 5)), 715, PISO, f=-1, t=t, cara=gira)
    return J2, ojos

def abraza(t, D, fi):
    """la puerta de Mamá se abre; ella sonríe y abraza a tu silueta, que gira la cabeza: una cara pálida"""
    gira = seg(t, D * 0.62, D * 0.72)
    k = ease(seg(t, 0, D))
    hit = seg(t, D * 0.64, D * 0.68)
    F = Frame(fondo("a"), dict(x=lerp(700, 690, k), y=lerp(1000, 1060, k), z=lerp(1.1, 1.7, k), sx=noise(t * 40) * 9 * hit * (1 - seg(t, D * 0.8, D))))
    J2, ojos = _abrazo(F, t, gira)
    img = iluminar(F.finish(), F, [], glows=[((760, PISO - 300), 420, 0.75)], amb=0.24, warm=COCINA)
    img = ojos_ir(img, F, ojos, k=0.9 if gira < 0.5 else 0.6, r=4)
    return img, dict(grain=10, tint=((255, 0, 30), 0.05 + 0.2 * hit), flash=((255, 255, 255), 0.5 * max(0, 1 - abs(t - D * 0.66) / 0.12)),
                     glitch=0.3 if 0 < t - D * 0.65 < 0.3 and fi % 2 else 0.0)

def final(t, D, fi):
    """el abrazo en la puerta iluminada, la cara pálida mirando. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo("a"), dict(x=lerp(690, 600, k), y=lerp(1060, 1080, k), z=lerp(1.7, 1.0, k)))
    J2, ojos = _abrazo(F, t, 1.0)
    img = iluminar(F.finish(), F, [], glows=[((760, PISO - 300), 420, 0.75)], amb=0.24, warm=COCINA)
    img = ojos_ir(img, F, ojos, k=0.6, r=4)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(puerta=puerta, asistente=asistente, historial=historial, mensaje=mensaje, escalera=escalera, pregunta=pregunta,
                 gritas=gritas, abraza=abraza, final=final)
PAUSA = dict(puerta=0.2, asistente=0.3, historial=0.3, mensaje=0.3, escalera=0.3, pregunta=0.3, gritas=0.4, abraza=0.5, final=1.4)
