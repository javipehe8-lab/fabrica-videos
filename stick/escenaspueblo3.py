"""EN ESTE PUEBLO… 3 — Las campanas de las 3:07 (12/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques de noche: la calle que se apaga a las 3:07, la iglesia cerrada con su campana sin cuerda, la plaza
del pozo, la cosa alta con una campanita, la casa vacía al amanecer, el muro de 41 campanas de colores y tu cuarto.
Piezas nuevas en bloques3d.py (sección CAMPANARIO DE BLOQUES). Formato: pueblo.md (datos del 11/12: vecino en primer plano en el
fotograma 0, rótulo de 2 líneas, sin chat). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _panel, _bx, _osc, _pt

AMENAZA = ("SUENAN 3. NO CUENTES 4.",)        # + "EN ESTE PUEBLO…" = rótulo de 2 líneas
CIELO_ALBA = ((30, 22, 80), (200, 100, 120))
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
TU_CAMPANA = (150, 240, 30)                  # lima, como tu camiseta (AV_TU)
VD = 0.12                                     # VOZ_DELAY de render.py

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo3", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def R(esc, cam, L, cielo=CIELO_PUEBLO):
    return render_bloques(esc, cam, L, cielo)

def _cartel(im, txt, q, y=520, col=(255, 90, 110), fs=50):
    """cartel de juego (panel morado con borde) que entra con rebote"""
    if q <= 0: return im
    hw = 20 + ImageDraw.Draw(im).textlength(txt, font=fj(fs)) / 2 + 30
    im = _panel(im, (540 - hw * q, y - 60, 540 + hw * q, y + 60), 30, fill=(14, 10, 34, 220), outline=(255, 255, 255, 120), width=4)
    ImageDraw.Draw(im).text((540, y), txt, font=fj(int(fs * q) + 1), fill=col, anchor="mm")
    return im

def _grande(im, txt, q, y=760, col=(255, 255, 255), fs=230):
    """número/palabra enorme en el centro (cuenta de campanadas)"""
    if q <= 0: return im
    d = ImageDraw.Draw(im)
    d.text((540, y), txt, font=font(int(fs * q) + 1), fill=col, anchor="mm", stroke_width=12, stroke_fill=(10, 4, 20))
    return im

def _mira(ojo, pos, yaw_cuerpo):
    return math.atan2(ojo[0] - pos[0], ojo[2] - pos[2]) - yaw_cuerpo

def negro_b(img, k):
    if k <= 0: return img
    return Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), clamp(k))

def _reloj(t, D, txt="03:07", col=(255, 214, 0), y=300):
    return lambda im: toast(im, tr(txt), p=seg(t, 0.1, 0.4) * (1 - seg(t, D - 0.6, D - 0.2)), y=y, col=col, icono="!") if t < D - 0.2 else im

# 1 · fotograma 0: un vecino en primer plano, la cara iluminada por su vela, mirándote; detrás la calle apagada, la iglesia
#     con la campana que se mueve sola y, al fondo, la cosa alta con su campanita
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.3)
    casas = {i: dict(luz=0.12, sil=((), ())) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas, campana=0.5 * math.sin(t * 2.6), luz=0.35, faroles=())
    vx, vz = -0.55, 3.0
    vi, lv = vecino_b(esc, vx, vz, 0.0, k=3, vela=True, t=t, cabeza_inc=lerp(0.04, -0.04, k))
    avatar_bloque(esc, AV_HABITANTE, 1.2, -16.0, 0.0, yaw=0.0, alto=1.3, pose=dict(brazo=0.42))
    campanita_mano(esc, 1.2, -16.0, 0.0, 1.3, t)
    ojo = (vx - lerp(0.02, 0.05, k), 2.1, vz + 0.33 + lerp(1.55, 1.4, k))
    cam = Camara(ojo=ojo, mira=(vx - 0.1, 2.55, vz - 4.0), fov=50)
    img = R(esc, cam, L + [lv, Luz((vx + 0.1, 1.55, vz + 0.9), (255, 170, 90), 2.2, fuerza=0.75), Luz((vx - 1.5, 3.5, vz + 1.0), (120, 130, 255), 3.0, fuerza=0.5), ROJIZA((1.2, 2.6, -14.5), 0.9, 4.5)])
    p = 1.0 - seg(t, D - 0.6, D)
    return img, dict(grain=3, tint=((255, 0, 40), 0.05), overlay=lambda im: rotulo_pueblo_b(im, AMENAZA, t, p=p, y=230))

# 2 · bloque 1: las 3:07; la calle vista desde arriba y las ventanas se apagan una a una
def uno(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    orden = [0, 10, 1, 11, 2, 12, 3, 13, 4, 14, 5, 15]
    casas = {}
    for j, i in enumerate(orden):
        ap = seg(t, 0.9 + j * 0.28, 1.1 + j * 0.28)
        casas[i] = dict(luz=lerp(1.0, 0.06, ap), sil=(((0.0, "v"),), ()) if ap < 1 else ((), ()))
    L, info = calle_b(esc, t=t, casas=casas, luz=lerp(1.0, 0.3, seg(t, 0.9, 4.2)), campana=0.4 * math.sin(t * 2.4))
    cam = Camara(ojo=(lerp(-2.5, 1.5, k), lerp(9.5, 8.0, k), lerp(14.0, 10.0, k)), mira=(0.0, 1.5, -16.0), fov=56)
    img = R(esc, cam, L)
    return img, dict(grain=3, overlay=lambda im: _reloj(t, D, y=560)(numero_juego(im, 1, t)))

# 3 · la iglesia, tapiada con tablones; la cámara sube hasta el campanario: la campana se balancea sola, sin cuerda
def torre(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    suelo_b(esc, z0=20, z1=-20, calle=(-2.0, 2.0)); cielo_b(esc, luna_pos=(-14, 30, -60))
    M = iglesia_b(esc, 0.0, 0.0, campana=0.55 * math.sin(t * 2.3), luz=0.25)
    for a in (0.5, -0.5):                                                                      # tablones en cruz sobre la puerta
        esc.add(caja(3.4, 0.35, 0.12, (150, 100, 60)), cadena(mover(0, 1.9, 0.22), rot_z(a)), False, False, 0.3)
    esc.add(caja(3.0, 0.3, 0.12, (130, 86, 50)), mover(0, 1.0, 0.24), False, False, 0.32)
    o0, m0 = np.array((3.0, 2.5, 17.0)), np.array((3.0, 6.5, 0.0))
    o1, m1 = np.array((5.6, 8.6, 8.0)), np.array((6.25, 11.3, 0.0))
    cam = Camara(ojo=tuple(o0 + (o1 - o0) * k), mira=tuple(m0 + (m1 - m0) * k), fov=lerp(58, 44, k))
    img = R(esc, cam, [Luz((-10, 30, 10), (150, 150, 255), 120, fuerza=0.5), Luz((6.25, 11.0, 2.5), (255, 220, 150), 4.0, fuerza=0.8),
                       Luz((0.0, 3.0, 3.0), (255, 190, 110), 5.0, fuerza=0.5)])
    if t < D * 0.45: img = placa(img, cam, (0.0, 4.4, 0.4), tr("CERRADA"), (255, 90, 110), minimo=40)
    return img, dict(grain=3, overlay=lambda im: _cartel(im, tr("CUERDA: NINGUNA"), ease_back(seg(t, D * 0.62, D * 0.75)), y=1080, col=(255, 214, 0), fs=54))

# 4 · bloque 2: la plaza del pozo desde arriba; suenan tres campanadas (DONG, DONG, DONG)… ¿y una cuarta?
def dos(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.4)
    L = plaza_b(esc, t=t, sil_alto=False, luz=0.4)
    a = lerp(-0.5, 0.25, k)
    cam = Camara(ojo=(11.0 * math.sin(a), lerp(9.0, 7.0, k), 11.0 * math.cos(a)), mira=(0.0, 1.5, -6.0), fov=56)
    img = R(esc, cam, L + [Luz((0.0, 6.0, 0.0), (160, 120, 255), 14.0, fuerza=0.4)])
    fr = _frases(3) or [0.1, 0.95, 3.2, 5.2]
    def ov(im):
        im = numero_juego(im, 2, t)
        for j in range(3):
            q = ease_back(seg(t, fr[1] + 0.25 + j * 0.55, fr[1] + 0.5 + j * 0.55))
            if q > 0: im = _cartel(im, "DONG", q, y=640 + j * 150, col=(255, 214, 0), fs=60)
        q4 = ease_back(seg(t, fr[2] + 0.4, fr[2] + 0.7))
        if q4 > 0: im = _grande(im, "¿4?", q4 * (1 + 0.04 * math.sin(t * 14)), y=1150, col=(255, 60, 80), fs=200)
        return im
    return img, dict(grain=3, overlay=ov, tint=((255, 0, 30), 0.08 * seg(t, fr[2], fr[2] + 0.5)))

# 5 · la cuarta campanada no suena en la iglesia: la trae por la calle la cosa alta, con una campanita, cada noche más cerca
def cuarta(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.32)
    casas = {i: dict(luz=0.1, sil=((), ())) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas, luz=0.3, faroles=(1,))
    hz = lerp(-9.0, -3.2, t / D)
    avatar_bloque(esc, AV_HABITANTE, 0.4, hz, 0.0, yaw=0.0, alto=1.3, pose=dict(brazo=0.42, paso=t * 0.6))
    campanita_mano(esc, 0.4, hz, 0.0, 1.3, t)
    cam = Camara(ojo=(lerp(-1.0, -0.6, k), lerp(0.9, 1.1, k), 4.5), mira=(0.3, lerp(2.4, 2.8, k), hz), fov=lerp(54, 46, k))
    img = R(esc, cam, L + [ROJIZA((0.4, 2.8, hz + 1.6), 0.9, 4.5), Luz((1.2, 1.7, hz + 0.9), (255, 214, 100), 1.6, fuerza=0.7)])
    img = placa(img, cam, (0.4, 3.45, hz), "???", (255, 70, 90), minimo=36)
    return img, dict(grain=4, tint=((255, 0, 30), 0.06), overlay=lambda im: _cartel(im, tr("CAMPANADA 4"), ease_back(seg(t, 0.3, 0.6)), y=330, col=(255, 90, 110), fs=56))

# 6 · bloque 3: al amanecer, la casa del que contó en voz alta: puerta abierta, todo apagado, una campanita en el escalón;
#     dos vecinos miran desde la calle
def tres(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.5)
    L, info = calle_b(esc, t=t, casas={1: dict(col=(250, 150, 40), luz=0.03, sil=((), ()), farol=False)}, luz=0.4, faroles=(2,))
    M = info[1]["M"]
    _bx(esc, M, -0.6, 0.0, 0.11, 0.6, 2.3, 0.14, (4, 2, 8), emite=True, sesgo=0.15)              # puerta abierta: hueco negro
    esc.add(caja(0.12, 2.3, 1.2, (70, 40, 30)), cadena(M, mover(-0.66, 1.15, 0.7)), False, False, 0.2)   # la hoja de la puerta, abierta
    pc = _pt(M, 0.0, 0.0, 0.7)
    campana_b(esc, pc[0], 0.3, pc[2], 0.3, AMARILLO, 1.35)                                         # campanita tirada en el escalón
    for j, (vx, vz) in enumerate(((1.6, -2.4), (2.4, 0.8))):
        vecino_b(esc, vx, vz, -math.pi / 2 - 0.2 * (1 - 2 * j), k=j + 1)
    cam = Camara(ojo=(lerp(3.4, 2.2, k), lerp(2.2, 1.7, k), lerp(4.0, 1.6, k)), mira=(-4.6, 1.3, -0.4), fov=lerp(58, 48, k))
    img = R(esc, cam, L + [Luz((0.0, 6.0, 4.0), (255, 170, 160), 14.0, fuerza=0.6)], CIELO_ALBA)
    def ov(im):
        im = numero_juego(im, 3, t)
        return _cartel(im, tr("VECINOS: 40"), ease_back(seg(t, D * 0.55, D * 0.7)), y=1080, col=(255, 90, 110), fs=54)
    return img, dict(grain=4, tint=((255, 120, 80), 0.04), overlay=ov)

# 7 · dentro del campanario: un muro entero de campanas de colores (los colores de su ropa); aparece la 41
def campanas(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.4)
    ap = seg(t, D * 0.45, D * 0.55)
    vac = (41,) if ap > 0.5 or (fi % 3 == 0 and ap > 0) else (40, 41)
    L, pos = muro_campanas_b(esc, filas=6, cols=7, t=t, vacios=vac)
    cam = Camara(ojo=(lerp(2.0, -0.5, k), lerp(2.0, 5.5, k), lerp(5.5, 7.5, k)), mira=(lerp(2.5, 0.0, k), lerp(4.5, 6.2, k), 0.0), fov=lerp(50, 62, k))
    img = R(esc, cam, L + [Luz((3.75, 10.0, 1.4), (255, 230, 150), 2.5, fuerza=0.9 * ap)])
    n = 41 if ap > 0.5 else 40
    return img, dict(grain=3, flash=((255, 255, 255), 0.25) if 0 < ap < 0.4 else None,
                     overlay=lambda im: _cartel(im, tr("CAMPANAS:") + f" {n}", ease_back(seg(t, 0.2, 0.5)), y=330, col=(255, 214, 0) if n == 40 else (255, 90, 110), fs=56))

# 8 · tu cuarto, anoche: sentado en la cama, te tapas los oídos; 3:07; cuentas: 1, 2, 3
def noche(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.34)
    L = sala_b(esc, cortina=0.0, luz=0.0, t=t, muebles=False, col_dentro=(120, 150, 210))
    cama_b(esc, -1.6, -2.6, math.pi / 2, col=(200, 60, 90))
    tapa = ease(seg(t, 1.5, 2.2))
    avatar_bloque(esc, dict(AV_TU, cara="miedo"), -1.3, -2.2, SENT_Y + 0.05, yaw=0.0, pose=dict(sentado=1, orejas=tapa))
    cam = Camara(ojo=(lerp(3.0, 2.4, k), lerp(2.3, 2.0, k), lerp(-0.6, -0.8, k)), mira=(-1.3, 1.35, -2.4), fov=lerp(58, 50, k))
    img = R(esc, cam, L + [Luz((0.0, 2.0, 0.6), (150, 160, 255), 6.0, fuerza=0.8)])
    img = placa(img, cam, (-1.3, 2.75, -2.2), tr("TÚ"), NARANJA)
    fr = _frases(7) or [0.1, 1.9, 3.1, 3.9, 4.7]
    def ov(im):
        im = _reloj(t, D)(im)
        for j, n in enumerate("123"):
            if t >= fr[2 + j]:
                q = ease_back(seg(t, fr[2 + j], fr[2 + j] + 0.25)) * (1 - 0.0 * j)
                im = _grande(im, n, q, y=1080, col=(255, 255, 255), fs=230) if j == min(2, sum(t >= x for x in fr[2:]) - 1) else im
        return im
    return img, dict(grain=3, overlay=ov)

# 9 · giro: junto a tu cama, la cosa alta se inclina sobre ti… "Cuatro."
def giro(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.3)
    fr = _frases(8) or [0.1, 3.85]
    c4 = fr[1]
    ap = seg(t, c4 - 1.2, c4 - 0.2)
    L = sala_b(esc, cortina=0.0, luz=0.0, t=t, muebles=False, col_dentro=(120, 150, 210))
    cama_b(esc, -1.6, -2.6, math.pi / 2, col=(200, 60, 90))
    avatar_bloque(esc, dict(AV_TU, cara="miedo"), -1.3, -2.2, SENT_Y + 0.05, yaw=0.0, pose=dict(sentado=1, orejas=1.0))
    visible = ap >= 1 or (ap > 0 and fi % 3 != 0)
    if visible:
        habitante_b(esc, lerp(-0.6, -0.8, ap), lerp(-3.4, -3.1, ap), yaw=0.95, alto=1.1, inclina=lerp(0.05, 0.2, ap))
    cam = Camara(ojo=(lerp(2.6, 2.1, k), lerp(1.9, 1.95, k), lerp(-0.6, -0.8, k)), mira=(-1.0, 1.95, -2.6), fov=lerp(54, 46, k))
    img = R(esc, cam, L + [Luz((0.0, 2.0, 0.6), (150, 160, 255), 6.0, fuerza=0.8), ROJIZA((-0.4, 3.0, -2.2), 0.9 * ap, 3.5)])
    def ov(im):
        q = ease_back(seg(t, c4, c4 + 0.25))
        return _grande(im, "4", q * (1 + 0.05 * math.sin(t * 16)), y=1080, col=(255, 50, 70), fs=300) if q > 0 else im
    return img, dict(grain=5, tint=((255, 0, 30), 0.15 * ap), overlay=ov,
                     flash=((255, 255, 255), 0.4) if abs(t - c4) < 0.06 else None,
                     glitch=0.3 if abs(t - c4) < 0.15 and fi % 2 == 0 else 0.0)

# 10 · por qué: desde el campanario, sobre la campana, el pueblo dormido; el juego cuenta a los que quedan (41 -> 40)
def razon(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.38)
    casas = {i: dict(luz=0.08, sil=((), ())) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas, luz=0.3, campana=0.3 * math.sin(t * 2.0))
    cam = Camara(ojo=(lerp(7.9, 7.6, k), lerp(11.4, 11.9, k), -41.0), mira=(lerp(2.5, 0.5, k), 0.0, lerp(-24.0, -15.0, k)), fov=62)
    img = R(esc, cam, L + [Luz((6.25, 11.0, -40.0), (255, 220, 150), 3.0, fuerza=0.7)])
    fr = _frases(9) or [0.1, 1.85]
    n = 40 if t > fr[1] + 0.9 else 41
    return img, dict(grain=4, tint=((255, 0, 30), 0.06),
                     overlay=lambda im: _cartel(im, tr("QUEDAN:") + f" {n}", ease_back(seg(t, fr[1], fr[1] + 0.3)), y=1080, col=(255, 90, 110), fs=60))

# 11 · por la mañana, en el muro de campanas, la 42 cuelga nueva… lima y naranja, tus colores
def tucampana(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.5)
    L, pos = muro_campanas_b(esc, filas=6, cols=7, t=t, destaca=41, col_destaca=TU_CAMPANA, luz=1.2)
    bx, by = 4.5, 1.6 + 5 * 1.7 + 0.4
    _bx(esc, np.eye(4), bx - 0.3, by + 0.1, -0.05, bx + 0.3, by + 0.28, 0.4, NARANJA, sesgo=0.1)      # "gorra" naranja sobre tu campana
    cam = Camara(ojo=(lerp(0.0, 3.6, k), lerp(5.0, 9.0, k), lerp(9.0, 5.8, k)), mira=(lerp(0.0, 4.5, k), lerp(6.0, 9.2, k), 0.0), fov=lerp(64, 48, k))
    img = R(esc, cam, L + [Luz((-8.0, 12.0, 10.0), (255, 170, 160), 22.0, fuerza=0.5)], CIELO_ALBA)
    if t > D * 0.4: img = placa(img, cam, (bx, by - 0.65, 0.7), tr("TÚ"), NARANJA, minimo=64)
    img = negro_b(img, seg(t, D * 0.9, D))
    return img, dict(grain=3, tint=((255, 120, 80), 0.04))

# 12 · cierre: la iglesia al amanecer, la campana quieta
def final(t, D, fi):
    esc = escena_pueblo_b(amb=0.45)
    suelo_b(esc, z0=24, z1=-20, calle=(-2.0, 2.0)); cielo_b(esc, luna_pos=(-14, 30, -60))
    iglesia_b(esc, 0.0, 0.0, campana=0.15 * math.sin(t * 1.5), luz=0.3)
    a = 0.3 + t * 0.05
    cam = Camara(ojo=(18.0 * math.sin(a), 5.0, 18.0 * math.cos(a)), mira=(2.0, 6.0, -3.0), fov=58)
    img = R(esc, cam, [Luz((-10, 30, 10), (150, 150, 255), 120, fuerza=0.6)], CIELO_ALBA)
    return img, dict(grain=3, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, torre=torre, dos=dos, cuarta=cuarta, tres=tres, campanas=campanas, noche=noche,
                 giro=giro, razon=razon, tucampana=tucampana, final=final)
PAUSA = dict(arranque=0.12, uno=0.12, torre=0.2, dos=0.12, cuarta=0.15, tres=0.12, campanas=0.12, noche=0.15, giro=0.25,
             razon=0.2, tucampana=0.3, final=1.2)
