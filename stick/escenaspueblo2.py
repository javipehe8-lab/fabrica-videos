"""EN ESTE PUEBLO… 2 — El plato de más (10/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques de noche: comedores de Nochebuena con una silla de más en la cabecera, la calle, la iglesia
y el pozo con el montón de sillas. Piezas nuevas en bloques3d.py (sección COMEDOR DE BLOQUES). Formato: pueblo.md. LÍMITES: bloques.md."""
import math
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _panel, _bx, _osc

AMENAZA = ("UN PLATO DE MÁS.", "ESTA NOCHE SE SIENTA.")
CIELO_ALBA = ((30, 22, 80), (200, 100, 120))
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
COL_PLACA = (255, 230, 120)
SILLA_TU = CIAN
FAM = [dict(VECINOS[k], cara="normal") for k in range(6)]

def R(esc, cam, L, cielo=CIELO_PUEBLO):
    return render_bloques(esc, cam, L, cielo)

def _num(n, t, extra=None):
    def ov(im):
        im = numero_juego(im, n, t)
        return extra(im) if extra else im
    return ov

def _chat(img, msgs, t, y=1060, p=1.0):
    return chat_juego(img, msgs, y=y, w=1000, size=42, t=t, p=p)

def _cartel(im, txt, q, y=520, col=(255, 90, 110), fs=50):
    """cartel de juego (panel morado con borde) que entra con rebote"""
    if q <= 0: return im
    hw = 20 + ImageDraw.Draw(im).textlength(txt, font=fj(fs)) / 2 + 30
    im = _panel(im, (540 - hw * q, y - 60, 540 + hw * q, y + 60), 30, fill=(14, 10, 34, 220), outline=(255, 255, 255, 120), width=4)
    ImageDraw.Draw(im).text((540, y), txt, font=fj(int(fs * q) + 1), fill=col, anchor="mm")
    return im

def _mira(ojo, pos, yaw_cuerpo):
    """cabeza_yaw para que una cabeza en pos mire a la cámara"""
    return math.atan2(ojo[0] - pos[0], ojo[2] - pos[2]) - yaw_cuerpo

def negro_b(img, k):
    if k <= 0: return img
    return Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), clamp(k))

# 1 · fotograma 0: la cena de Nochebuena vista desde el pie de la mesa; la familia baja la cabeza… y en la cabecera, en la silla de más,
#     hay algo sentado que te mira (detrás, por la ventana, los vecinos miran también)
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.34)
    ojo = (lerp(-4.0, -3.3, k), lerp(2.45, 2.3, k), -2.1 + lerp(0.5, 0.35, k))
    sx = 2.1 + 0.75
    fam = [(x, FAM[i], dict(cabeza_inc=0.55, mesa=0.5)) for i, x in enumerate((-0.4, 1.0))]
    fam += [(x, FAM[i + 3], dict(cabeza_inc=0.55, mesa=0.5, frente=True)) for i, x in enumerate((-0.4, 1.0))]
    L, info = comedor_b(esc, familia=fam, t=t, ventana_cabecera=3, lampara=0.6,
                        extra=dict(ocupa=AV_HABITANTE, alto=1.12, cabeza_yaw=0.0, cabeza_inc=lerp(-0.05, 0.12, k)))
    cam = Camara(ojo=ojo, mira=(2.9, 1.75, -2.1), fov=lerp(50, 46, k))
    img = R(esc, cam, L + [ROJIZA((1.6, 2.6, -2.1), 0.8, 4.0)])
    img = placa(img, cam, (sx + 0.05, 3.0, -2.1), "???", (255, 70, 90), minimo=36)
    p = 1.0 - seg(t, D - 0.6, D)
    def ov(im):
        im = rotulo_pueblo_b(im, AMENAZA, t, p=p, y=270)
        return _chat(im, [("invitado_00", tr("guárdenme el sitio"), (255, 70, 90), 1.0)], t, y=1230, p=p) if p > 0 else im
    return img, dict(grain=3, tint=((255, 0, 40), 0.07), overlay=ov)

# 2 · llegas con tu maleta; la vecina sale a tu encuentro con una silla vieja en los brazos
def llegas(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    L, info = calle_b(esc, t=t, casas={2: dict(col=(50, 160, 230), sil=((), ()), luz=0.3)})
    c = D * 0.5; w = seg(t, 0, c)
    tz = lerp(-1.5, -5.4, ease(w))
    yaw = math.pi if w < 1 else -0.4
    avatar_bloque(esc, AV_TU, -2.3, tz, 0.0, yaw=yaw, pose=dict(paso=t * 1.6) if w < 1 else {})
    _bx(esc, cadena(mover(-2.3, 0, tz), rot_y(yaw)), 0.48, 0.1, -0.2, 0.75, 0.75, 0.25, (200, 60, 50))          # maleta
    ap = ease(seg(t, 0.3, c + 0.6))
    vx, vz, vyaw = lerp(0.8, -1.4, ap), lerp(-11.5, -7.4, ap), lerp(-0.2, 2.6, seg(t, c, c + 0.8))
    vecino_b(esc, vx, vz, vyaw, av=AV_VECINA, alto=0.9, pose=dict(mesa=1.0, **({} if ap >= 1 else dict(paso=t * 1.4))))
    silla_b(esc, vx + 0.55 * math.sin(vyaw), vz + 0.55 * math.cos(vyaw), vyaw + math.pi, (110, 70, 44), y=0.55)
    cam = Camara(ojo=(lerp(2.6, 2.0, k), 2.4, lerp(0.5, -1.5, k)), mira=(-1.6, 1.3, -7.0), fov=58)
    img = R(esc, cam, L + [Luz((-1.0, 2.6, -6.0), (255, 190, 110), 5.0, fuerza=0.7)])
    img = placa(img, cam, (-2.3, 2.75, tz), tr("TÚ"), NARANJA)
    img = placa(img, cam, (vx, 2.5, vz), "vecina_88", (255, 120, 170))
    llega = seg(t, 0.1, 0.4) * (1 - seg(t, 2.2, 2.6))
    def ov(im):
        im = toast(im, tr("Llegaste a: EL PUEBLO"), p=llega, y=300, col=(255, 214, 0), icono="!")
        if t > D * 0.6: im = _chat(im, [("vecina_88", tr("es para él. siempre."), (255, 120, 170), seg(t, D * 0.6, D * 0.7))], t)
        return im
    return img, dict(grain=3, overlay=ov)

# 3 · bloque 1: el plato de más, servido y humeante en la cabecera; la familia cena sin mirarlo
def uno(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    fam = [(x, FAM[i + 1], dict(cabeza_inc=0.4, mesa=0.6)) for i, x in enumerate((-1.5, -0.3))] + [(-0.9, FAM[4], dict(cabeza_inc=0.4, mesa=0.6, frente=True))]
    L, info = comedor_b(esc, familia=fam, t=t, col_pared=(150, 210, 140), col_mantel=(40, 110, 60), arbol=True)
    px, py, pz = info["plato"]
    cam = Camara(ojo=(lerp(3.3, 3.0, k), lerp(2.3, 2.0, k), lerp(1.6, 0.9, k)), mira=(px - 0.9, 1.15, pz - 0.4), fov=lerp(58, 50, k))
    img = R(esc, cam, L)
    return img, dict(grain=3, overlay=_num(1, t))

# 4 · al amanecer: el plato está limpio, nadie en la mesa… y la silla de más "sigue tibia" (el juego te lo marca)
def manana(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.5)
    L, info = comedor_b(esc, familia=(), t=t, col_pared=(150, 210, 140), col_mantel=(40, 110, 60), lampara=0.0, luz=0.75, ventana_cabecera=0.0001,
                        extra=dict(lleno=False, vapor=False))
    sx, sy, sz = info["silla"]
    cam = Camara(ojo=(lerp(-0.6, 0.2, k), lerp(2.3, 2.0, k), lerp(2.6, 1.6, k)), mira=(sx - 0.3, 1.0, sz), fov=lerp(56, 48, k))
    img = R(esc, cam, L + [Luz((0.0, 2.2, -6.5), (255, 160, 150), 7.0, fuerza=0.8), ROJIZA((sx, 0.9, sz + 0.6), 0.5 * seg(t, D * 0.5, D * 0.7), 2.5)], CIELO_ALBA)
    q = ease_back(seg(t, D * 0.5, D * 0.65))
    if q > 0: img = placa(img, cam, (sx, 1.95, sz), tr("SILLA: 36,8 °C"), (255, 90, 110), minimo=34)
    return img, dict(grain=4, tint=((255, 120, 80), 0.05), overlay=lambda im: toast(im, tr("06:12 · AMANECER"), p=seg(t, 0.1, 0.4) * (1 - seg(t, D - 0.6, D - 0.2)), y=300, col=(120, 220, 255), icono="!") if t < D - 0.2 else im)

# 5 · bloque 2: las nueve; suena la campana, todas las ventanas quietas… y al fondo de la calle algo alto camina hacia el pueblo
def dos(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    casas = {i: dict(velas=(1, 1)) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas, campana=0.45 * math.sin(t * 2.4))
    hz = lerp(-31.0, -23.0, t / D)
    avatar_bloque(esc, AV_HABITANTE, 0.3, hz, 0.0, yaw=0.0, alto=1.3, pose=dict(paso=t * 0.7))
    cam = Camara(ojo=(lerp(-0.6, 0.0, k), lerp(1.3, 1.6, k), lerp(9.0, 6.5, k)), mira=(0.0, lerp(5.0, 3.5, k), -40.0), fov=lerp(60, 52, k))
    img = R(esc, cam, L + [ROJIZA((0.3, 2.5, hz + 1.5), 0.8, 4.5)])
    def ov(im):
        im = numero_juego(im, 2, t)
        return _cartel(im, "21:00", ease_back(seg(t, 0.3, 0.6)), y=540, col=(255, 214, 0), fs=60)
    return img, dict(grain=3, overlay=ov)

# 6 · bloque 3: una casa sin plato de más; a medianoche, la cosa alta llama a la puerta
def tres(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.34)
    L, info = calle_b(esc, t=t, casas={1: dict(col=(250, 150, 40), sil=(((-0.15, "v"), (0.2, "v")), ((0.0, "v"),)), luz=0.55)}, faroles=(1, 2))
    px, py, pz = info[1]["puerta"]
    hx, hz = px + 1.0, pz + 0.2
    toc = (int(t * 2.2) % 2 == 0)
    gira = ease(seg(t, D * 0.55, D * 0.8))
    habitante = avatar_bloque(esc, AV_HABITANTE, hx, hz, 0.0, yaw=-math.pi / 2, alto=1.22, pose=dict(brazo=0.5 + (0.08 if toc else 0.0)),
                              cabeza_yaw=_mira((3.2, 0, 4.6), (hx, 0, hz), -math.pi / 2) * gira)
    cam = Camara(ojo=(lerp(3.5, 3.1, k), lerp(2.0, 2.2, k), lerp(5.8, 4.4, k)), mira=(px + 0.5, 1.7, pz), fov=lerp(56, 50, k))
    img = R(esc, cam, L + [ROJIZA((hx + 1.2, 1.2, hz + 1.2), 0.4, 3.0)])
    def ov(im):
        im = numero_juego(im, 3, t)
        return _cartel(im, "00:00", ease_back(seg(t, 0.3, 0.6)), y=540, col=(255, 90, 110), fs=60)
    return img, dict(grain=4, overlay=ov, tint=((255, 0, 30), 0.05))

# 7 · al día siguiente: el pozo de la plaza, rodeado de sillas viejas; un vecino deja una más
def sillas(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.48)
    L = plaza_b(esc, t=t, sil_alto=False, luz=0.5)
    pila_sillas_b(esc, 0.0, 0.0, n=34, semilla=11)
    ap = ease(seg(t, 0, D * 0.7))
    vx, vz = lerp(-6.5, -3.7, ap), lerp(-3.5, -1.9, ap); vyaw = math.atan2(-vx, -vz)
    vecino_b(esc, vx, vz, vyaw, k=1, pose=dict(mesa=1.0, **({} if ap >= 1 else dict(paso=t * 1.4))))
    silla_b(esc, vx + 0.55 * math.sin(vyaw), vz + 0.55 * math.cos(vyaw), vyaw + math.pi, (230, 196, 50), y=0.55)
    a = lerp(0.5, 1.1, k)
    cam = Camara(ojo=(9.0 * math.sin(a), lerp(6.5, 5.0, k), 9.0 * math.cos(a)), mira=(0.0, 0.6, 0.0), fov=56)
    img = R(esc, cam, L + [Luz((0.0, 8.0, 6.0), (255, 170, 160), 18.0, fuerza=0.6)], CIELO_ALBA)
    def ov(im):
        return _cartel(im, tr("SILLAS VACÍAS: 41"), ease_back(seg(t, D * 0.45, D * 0.6)), y=330, col=(255, 90, 110), fs=52)
    return img, dict(grain=3, overlay=ov)

# 8 · bloque 4: la silla de más se aparta sola de la mesa; la familia no levanta la vista del plato
def cuatro(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.38)
    m = ease(seg(t, D * 0.35, D * 0.7))
    fam = [(x, FAM[(i + 3) % 6], dict(cabeza_inc=0.6, mesa=0.3)) for i, x in enumerate((-1.5, -0.5, 0.5, 1.5))]
    lamp = 0.4 if (fi % 9 == 0 and m > 0) else 1.0
    L, info = comedor_b(esc, familia=fam, t=t, col_pared=(230, 150, 190), col_mantel=(70, 60, 160), lampara=lamp,
                        extra=dict(dx=0.55 * m, gira=0.35 * m))
    cam = Camara(ojo=(lerp(-1.2, -0.6, k), lerp(1.35, 1.25, k), lerp(1.4, 0.8, k)), mira=(1.8, 1.05, -2.3), fov=lerp(58, 50, k))
    img = R(esc, cam, L + [ROJIZA((3.3, 1.4, -1.6), 0.6 * m, 3.5)])
    return img, dict(grain=3, overlay=_num(4, t), tint=((255, 0, 30), 0.06 * m))

# 9 · tu Nochebuena: cenas solo, con tu silla azul; enfrente, en la cabecera, su plato servido
def nochebuena(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    L, info = comedor_b(esc, familia=[(0.0, AV_TU, dict(mesa=0.5, cabeza_inc=0.25))], t=t, ancho=2.8, col_silla=SILLA_TU,
                        col_pared=(120, 170, 240), ventana_vecino=seg(t, D * 0.55, D * 0.6) > 0,
                        extra=dict(col=(110, 70, 44)))
    cam = Camara(ojo=(lerp(0.9, 0.5, k), lerp(2.4, 2.2, k), lerp(3.4, 2.2, k)), mira=(0.4, 1.25, -2.4), fov=lerp(58, 52, k))
    img = R(esc, cam, L)
    img = placa(img, cam, (0.0, 2.55, -3.15), tr("TÚ"), NARANJA)
    return img, dict(grain=3, overlay=lambda im: toast(im, tr("NOCHEBUENA · 20:58"), p=seg(t, 0.1, 0.4) * (1 - seg(t, D - 0.6, D - 0.2)), y=300, col=(255, 214, 0), icono="!") if t < D - 0.2 else im)

# 10 · giro: suena la campana; su silla no se mueve… la tuya se aparta de la mesa, y detrás de ti está él
def giro(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.34)
    m = ease(seg(t, D * 0.3, D * 0.5)); ap = ease(seg(t, D * 0.45, D * 0.62)); mira_ = ease(seg(t, D * 0.7, D * 0.82))
    luz = 1.0 if (fi % 10) or ap < 0.5 else 0.35
    L, info = comedor_b(esc, familia=(), t=t, ancho=2.8, col_pared=(120, 170, 240), platos_familia=False, lampara=luz, colgante=False)
    zt = -3.2 - 0.6 * m
    silla_b(esc, 0.0, zt, 0.0, SILLA_TU)
    avatar_bloque(esc, dict(AV_TU, cara="miedo"), 0.0, zt + 0.05, SENT_Y, yaw=0.0, pose=dict(sentado=1, mesa=0.4 * (1 - m)), cabeza_inc=lerp(0.25, -0.5, mira_))
    plato_b(esc, 0.0, -2.3, COMEDOR_MESA[4])
    habitante_b(esc, lerp(1.8, 0.75, ap), lerp(-4.5, zt - 0.7, ap), yaw=-0.25, alto=1.3, inclina=0.22 * ap)
    cam = Camara(ojo=(lerp(-0.2, -0.4, k), lerp(1.9, 1.8, k), lerp(1.8, 1.0, k)), mira=(0.35, 2.15, -3.8), fov=lerp(60, 54, k))
    img = R(esc, cam, L + [ROJIZA((0.0, 3.0, zt - 0.3), 0.9 * ap, 4.0)])
    return img, dict(grain=5, tint=((255, 0, 30), 0.14 * ap), flash=((255, 255, 255), 0.4) if abs(t - D * 0.55) < 0.05 else None,
                     glitch=0.3 if abs(t - D * 0.55) < 0.12 and fi % 2 == 0 else 0.0)

# 11 · por qué: el pueblo desde arriba; en cada ventana, detrás de cada familia, una silueta alta esperando a elegir
def razon(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.42)
    sil = (((-0.22, "v"), (0.0, "alto"), (0.22, "v")), ((-0.2, "v"), (0.15, "alto")))
    casas = {i: dict(sil=sil, velas=(1, 1)) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas)
    o0, m0 = np.array((1.5, 2.0, -0.4)), np.array((-4.6, 1.9, -0.4))         # pegado a una ventana… y sube hasta ver toda la calle
    o1, m1 = np.array((1.5, 7.5, 9.0)), np.array((0.0, 1.2, -12.0))
    cam = Camara(ojo=tuple(o0 + (o1 - o0) * k), mira=tuple(m0 + (m1 - m0) * k), fov=lerp(44, 60, k))
    img = R(esc, cam, L)
    return img, dict(grain=4, tint=((255, 0, 30), 0.07))

# 12 · por la mañana: la vecina arrastra tu silla azul calle abajo, hacia la plaza del pozo
def tusilla(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.5)
    L, info = calle_b(esc, t=t, casas={2: dict(col=(50, 160, 230), sil=((), ()), luz=0.2, cortinas=(1.0, 1.0))}, luz=0.6)
    vz = lerp(-3.0, -12.0, t / D)
    vecino_b(esc, -0.8, vz, math.pi, av=AV_VECINA, alto=0.9, pose=dict(paso=t * 1.3))
    silla_b(esc, -0.8, vz + 0.95, math.pi, SILLA_TU, y=0.25, inclina=-0.55)
    cam = Camara(ojo=(lerp(1.4, 1.0, k), lerp(2.6, 2.3, k), vz + lerp(5.0, 6.5, k)), mira=(-0.6, 1.0, vz - 6.0), fov=56)
    img = R(esc, cam, L + [Luz((0.0, 6.0, vz + 4.0), (255, 170, 160), 14.0, fuerza=0.6)], CIELO_ALBA)
    img = placa(img, cam, (-0.8, 2.0, vz + 1.1), tr("TU SILLA"), SILLA_TU, minimo=34)
    img = negro_b(img, seg(t, D * 0.9, D))
    return img, dict(grain=4, tint=((255, 0, 30), 0.06))

# 13 · cierre: el montón de sillas junto al pozo… con la tuya encima
def final(t, D, fi):
    esc = escena_pueblo_b(amb=0.45)
    L = plaza_b(esc, t=t, sil_alto=False, luz=0.5)
    pila_sillas_b(esc, 0.0, 0.0, n=34, semilla=11)
    silla_b(esc, 1.9, 0.4, 2.4, SILLA_TU)
    a = 0.9 + t * 0.06
    cam = Camara(ojo=(8.0 * math.sin(a), 4.2, 8.0 * math.cos(a)), mira=(0.0, 0.8, 0.0), fov=58)
    img = R(esc, cam, L, CIELO_ALBA)
    return img, dict(grain=3, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, llegas=llegas, uno=uno, manana=manana, dos=dos, tres=tres, sillas=sillas, cuatro=cuatro,
                 nochebuena=nochebuena, giro=giro, razon=razon, tusilla=tusilla, final=final)
PAUSA = dict(arranque=0.2, llegas=0.2, uno=0.15, manana=0.3, dos=0.2, tres=0.2, sillas=0.3, cuatro=0.2, nochebuena=0.2, giro=0.35,
             razon=0.25, tusilla=0.45, final=1.6)
