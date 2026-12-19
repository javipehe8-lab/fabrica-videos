"""EN ESTE PUEBLO… 5 — Los perros no ladran (19/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques de noche: mamá en primer plano con su vela (y detrás, en la calle, la otra mamá), la calle con un
perro sentado en cada puerta, el pueblo desde arriba apagando las luces mientras un perro ladra, la casa del pozo con dos abuelas al
amanecer, tu perro en tu puerta, tu salón con mamá llamando en la ventana, el giro dentro de casa y la calle entera ladrando.
Piezas nuevas en bloques3d.py (sección PERROS DE BLOQUES). Formato: pueblo.md (datos del 16/12: la persona y la amenaza en el fotograma 0,
rótulo = la regla con la consecuencia en amarillo). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _panel, _bx, _osc, _pt

AMENAZA = ("SI TU PERRO LE LADRA", "NO LE ABRAS")         # + "EN ESTE PUEBLO…" arriba
CIELO_ALBA = ((30, 22, 80), (200, 100, 120))
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
VD = 0.12                                                 # VOZ_DELAY de render.py
MAMA_MIRA = dict(AV_MAMA, cara="mirada")
TU_PERRO = PERRO_COLS[0]

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo5", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def _fr(i, n, defecto):
    f = _frases(i) or []
    return f if len(f) >= n else defecto

def R(esc, cam, L, cielo=CIELO_PUEBLO):
    return render_bloques(esc, cam, L, cielo)

def _mira(ojo, pos):
    return math.atan2(ojo[0] - pos[0], ojo[2] - pos[2])

def _ladra(t, t0, vel=7.0):
    """apertura de la boca: ladridos cortos desde t0"""
    return 0.0 if t < t0 else abs(math.sin((t - t0) * vel))

def perros_calle(esc, info, t=0.0, ladra=None, ojo=None, ojos="normal", lados=(0, 10), n=6):
    """un perro sentado delante de cada puerta de calle_b, mirando a la calle (o girando la cabeza hacia 'ojo')"""
    bocas = {}
    for base in lados:
        for i in range(n):
            k = base + i
            if k not in info: continue
            px, py, pz = info[k]["puerta"]
            x = px + (0.75 if base == 0 else -0.75); yaw = math.pi / 2 if base == 0 else -math.pi / 2
            cy = 0.0
            if ojo is not None: cy = max(-1.2, min(1.2, _mira(ojo, (x, 0, pz + 0.9)) - yaw))
            l = ladra(k) if ladra else 0.0
            r = perro_b(esc, x, pz + 0.9, yaw, PERRO_COLS[(k * 2 + 1) % len(PERRO_COLS)], ladra=l, cabeza_yaw=cy, ojos=ojos, t=t + k)
            bocas[k] = (r["boca"], l)
    return bocas

# 1 · fotograma 0: mamá en primer plano, la cara iluminada por su vela; detrás, en la calle apagada, la otra mamá (ojos encendidos,
#     luz roja) y entre las dos tu perro, ladrando
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.3)
    casas = {i: dict(luz=0.14, sil=((), ())) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas, luz=0.35, faroles=(1,))
    vx, vz = -0.55, 3.0
    _, lv = vecino_b(esc, vx, vz, 0.0, av=AV_MAMA, vela=True, t=t, cabeza_inc=lerp(0.04, -0.03, k))
    hx, hz = 1.25, -1.6
    vecino_b(esc, hx, hz, -0.3, av=MAMA_MIRA, t=t)
    px, pz = 0.75, 0.4
    pb = perro_b(esc, px, pz, math.atan2(vx - px, vz - pz), TU_PERRO, ladra=_ladra(t, 0.0, 8.0), t=t)
    ojo = (vx + 0.05, 2.1, vz + 0.33 + lerp(1.75, 1.6, k))
    cam = Camara(ojo=ojo, mira=(vx + 1.05, 2.05, vz - 4.0), fov=52)
    img = R(esc, cam, L + [lv, Luz((vx + 0.1, 1.55, vz + 0.9), (255, 170, 90), 2.2, fuerza=0.75), Luz((vx - 1.5, 3.5, vz + 1.0), (120, 130, 255), 3.0, fuerza=0.5),
                           ROJIZA((hx - 0.3, 2.6, hz + 1.4), 1.1, 4.0), Luz((px, 1.5, pz + 1.0), (255, 200, 140), 2.0, fuerza=0.5)])
    img = ladrido(img, cam, pb["boca"], t, fase=1.0, texto=False, s=0.6)
    p = 1.0 - seg(t, D - 0.6, D)
    return img, dict(grain=3, tint=((255, 0, 40), 0.05), overlay=lambda im: rotulo_pueblo_b(im, AMENAZA, t, p=p, y=210))

# 2 · bloque 1: la calle a ras de suelo; un perro sentado en cada puerta, quieto, en silencio… y todos giran la cabeza hacia ti
def uno(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.42)
    L, info = calle_b(esc, t=t, luz=0.9)
    ojo = (lerp(-2.2, -2.5, k), lerp(0.95, 0.85, k), lerp(7.5, 4.5, k))
    gira = ease(seg(t, D * 0.55, D * 0.8))
    bocas = perros_calle(esc, info, t=t, ojo=ojo if gira > 0 else None, ojos="brillan" if gira > 0.5 else "normal")
    if 0 < gira < 1:                                       # giro de cabeza progresivo: se vuelve a dibujar con el ángulo interpolado
        esc = escena_pueblo_b(amb=0.42); L, info = calle_b(esc, t=t, luz=0.9)
        for base in (0, 10):
            for i in range(6):
                kk = base + i; px, py, pz = info[kk]["puerta"]
                x = px + (0.75 if base == 0 else -0.75); yaw = math.pi / 2 if base == 0 else -math.pi / 2
                cy = gira * max(-1.2, min(1.2, _mira(ojo, (x, 0, pz + 0.9)) - yaw))
                perro_b(esc, x, pz + 0.9, yaw, PERRO_COLS[(kk * 2 + 1) % len(PERRO_COLS)], cabeza_yaw=cy, ojos="brillan" if gira > 0.5 else "normal", t=t + kk)
    cam = Camara(ojo=ojo, mira=(-4.2, 0.8, -14.0), fov=54)
    img = R(esc, cam, L)
    return img, dict(grain=3, overlay=lambda im: numero_juego(im, 1, t))

# 3 · bloque 2: el pueblo desde arriba; un perro ladra en mitad de la calle… y las ventanas se apagan una a una
def dos(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    orden = [10, 0, 11, 1, 12, 2, 13, 3, 14, 4, 15, 5]
    t0 = D * 0.35
    casas = {i: dict(luz=lerp(1.0, 0.06, seg(t, t0 + j * 0.16, t0 + j * 0.16 + 0.12))) for j, i in enumerate(orden)}
    apaga = seg(t, t0, t0 + 2.0)
    L, info = calle_b(esc, t=t, casas=casas, luz=lerp(1.0, 0.25, apaga))
    pb = perro_b(esc, 0.3, -4.0, 0.25, PERRO_COLS[2], ladra=_ladra(t, 0.2, 8.0), sentado=False, ojos="brillan", t=t)
    cam = Camara(ojo=(lerp(3.0, 2.4, k), lerp(4.6, 4.0, k), lerp(0.5, -0.8, k)), mira=(0.0, 0.6, -6.0), fov=56)
    img = R(esc, cam, L + [Luz((0.3, 2.0, -3.0), (255, 200, 140), 3.0, fuerza=0.6)])
    img = ladrido(img, cam, pb["boca"], t, fase=1.0, texto=True, s=0.8)
    return img, dict(grain=3, overlay=lambda im: numero_juego(im, 2, t))

# 4 · la casa del pozo: de noche le abren a la abuela… y al amanecer hay dos, iguales, en la puerta, mirándote
def abuela(t, D, fi):
    fr = _fr(3, 4, [0.1, 1.6, 3.0, 4.6])
    tc = fr[2] - 0.05                                       # "Al amanecer…"
    ta = fr[3] + 0.1                                        # "…había dos."
    k = ease(min(1, t / D)); dia = t >= tc
    esc = escena_pueblo_b(amb=0.5 if dia else 0.4)
    L = plaza_b(esc, t=t, sil_alto=False, luz=0.3 if dia else 0.9)
    M = cadena(mover(-9.5, 0, -2.5), rot_y(math.pi / 2))
    puerta_abierta_b(esc, M, 0.0, 1.0)
    inc = 0.25 * ease(seg(t, ta + 0.4, ta + 1.0))
    if not dia:
        avatar_bloque(esc, AV_ABUELA, -7.9, -2.5, yaw=-math.pi / 2, alto=0.92)                  # de espaldas a la cámara, entrando
        avatar_bloque(esc, AV_PAPA, -8.9, -2.5, yaw=math.pi / 2)                                 # le abren
    else:
        dos_ = t >= ta
        avatar_bloque(esc, AV_ABUELA, -8.1, -3.05 if dos_ else -2.5, yaw=math.pi / 2, alto=0.92, cabeza_inc=inc)
        if dos_ or (t > ta - 0.25 and fi % 2 == 0):
            avatar_bloque(esc, AV_ABUELA, -8.1, -1.95, yaw=math.pi / 2, alto=0.92, cabeza_inc=inc)
        perro_b(esc, -7.2, -0.6, math.pi / 2 + 0.6, PERRO_COLS[4], t=0.0)
    if not dia:
        cam = Camara(ojo=(lerp(-2.0, -3.0, k), lerp(3.2, 2.8, k), lerp(1.8, 0.8, k)), mira=(-8.4, 1.4, -2.5), fov=50)
    else:
        kk = ease(seg(t, tc, D))
        cam = Camara(ojo=(lerp(-3.2, -3.8, kk), 1.85, -2.5 + lerp(0.6, 0.2, kk)), mira=(-8.1, 1.45, -2.5), fov=lerp(54, 48, kk))
    img = R(esc, cam, L + [Luz((-8.0, 2.5, -2.5), (255, 190, 110), 4.0, fuerza=0.6)], CIELO_ALBA if dia else CIELO_PUEBLO)
    if dia and t >= ta:
        for zz in (-3.05, -1.95): img = placa(img, cam, (-8.1, 2.45 * 0.92 + 0.45, zz), tr("ABUELA"), AMARILLO, size=40, minimo=40)
    return img, dict(grain=3, flash=((255, 255, 255), 0.4) if abs(t - ta) < 0.06 else None,
                     glitch=0.25 if abs(t - ta) < 0.15 and fi % 2 == 0 else 0.0, tint=((255, 0, 30), 0.08 * seg(t, ta, ta + 0.4)))

# 5 · bloque 3: tu perro, en tu puerta; alguien de tu casa vuelve por la calle con su vela… y el perro gira la cabeza y le ladra
def tres(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(4, 2, [0.1, 2.4])
    tl_ = fr[1] + 1.0
    esc = escena_pueblo_b(amb=0.42)
    suelo_b(esc, z0=16, z1=-30, calle=(-20.0, 20.0)); cielo_b(esc, luna_pos=(14, 26, -60))
    info = casa_b(esc, 0.0, -1.5, 0.0, col=COLS_CASA[1], tejado=TEJADOS[1], col_cort=CORTINAS[2], sil=((), ()), t=t)
    casa_b(esc, -7.2, -3.0, 0.35, col=COLS_CASA[5], tejado=TEJADOS[3], luz=0.5, t=t)
    casa_b(esc, 7.2, -3.0, -0.35, col=COLS_CASA[2], tejado=TEJADOS[4], luz=0.5, t=t)
    fx, fz = lerp(-5.5, -3.6, k), 2.2
    _, lv = vecino_b(esc, fx, fz, math.atan2(0.8 - fx, -0.4 - fz), av=AV_PAPA, vela=True, t=t)
    dx, dz = 0.8, -0.4
    gira = ease(seg(t, tl_ - 0.7, tl_))
    cy = gira * (math.atan2(fx - dx, fz - dz))
    pb = perro_b(esc, dx, dz, 0.0, TU_PERRO, ladra=_ladra(t, tl_, 8.0), cabeza_yaw=cy, ojos="brillan" if t > tl_ else "normal", t=t)
    cam = Camara(ojo=(lerp(2.4, 2.1, k), lerp(1.0, 0.9, k), lerp(2.6, 2.0, k)), mira=(lerp(0.2, -0.6, k), 1.05, -0.6), fov=56)
    img = R(esc, cam, [Luz((10, 30, -10), (150, 150, 255), 120, fuerza=0.5), lv, Luz(info["farol"], (255, 190, 110), 7.0, fuerza=0.9)])
    if t > tl_: img = ladrido(img, cam, pb["boca"], t, fase=1.0, texto=True, s=0.8)
    return img, dict(grain=3, overlay=lambda im: numero_juego(im, 3, t), tint=((255, 0, 30), 0.06 * seg(t, tl_, tl_ + 0.4)))

# 6 · tu salón: por detrás de tu perro, que ladra a la ventana; fuera, mamá con su vela: "Hijo… ábreme, tengo frío."
def noche(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(5, 2, [0.1, 1.6])
    esc = escena_pueblo_b(amb=0.36)
    L = sala_b(esc, cortina=0.0, luz=0.35, fuera=[(0.0, 1.0, math.pi, dict(av=AV_MAMA, vela=True))], t=t)
    pb = perro_b(esc, 0.0, -1.6, 0.0, TU_PERRO, ladra=_ladra(t, 0.15, 8.0), t=t)
    cam = Camara(ojo=(lerp(0.6, 0.45, k), lerp(1.3, 1.35, k), lerp(-3.9, -3.4, k)), mira=(0.0, 1.45, 1.0), fov=lerp(56, 50, k))
    img = R(esc, cam, L + [Luz((0.2, 2.0, 1.6), (255, 170, 90), 2.4, fuerza=0.8)])
    img = ladrido(img, cam, pb["boca"], t, fase=1.0 - 0.6 * seg(t, fr[1] - 0.2, fr[1] + 0.2), texto=t < fr[1] - 0.2, s=0.7)
    return img, dict(grain=3)

# 7 · giro: desde la ventana, hacia dentro; tu perro deja de ladrar a la ventana, se gira… y le ladra a la mamá que está contigo,
#     de pie junto al pasillo oscuro, con los ojos encendidos
def giro(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(6, 3, [0.1, 1.0, 2.4])
    tg = fr[1] + 0.6                                         # "se giró…"
    tm = fr[-1] + 0.2                                        # "…y le ladró"
    esc = escena_pueblo_b(amb=0.34)
    luzc = lerp(0.35, 0.12, seg(t, tm - 0.3, tm + 0.2))
    L = sala_b(esc, cortina=0.0, luz=luzc, t=t, enfrente=False, muebles=False)
    avatar_bloque(esc, AV_TU, -0.15, -3.2, yaw=0.6, cabeza_yaw=0.9 * ease(seg(t, tm + 0.4, tm + 1.0)))
    mx, mz = 2.0, -4.4
    revela = t > tm
    avatar_bloque(esc, MAMA_MIRA if revela else AV_MAMA, mx, mz, yaw=-0.35)
    dx, dz = 0.75, -2.5
    gira = ease(seg(t, tg, tg + 0.7))
    yaw = lerp(0.0, math.atan2(mx - dx, mz - dz) + 2 * math.pi, gira)
    lad = _ladra(t, 0.05, 8.0) if t < tg else _ladra(t, tm, 8.0)
    pb = perro_b(esc, dx, dz, yaw, TU_PERRO, ladra=lad, ojos="brillan" if revela else "normal", t=t)
    ojo = (lerp(0.4, 0.6, k), lerp(2.3, 2.15, k), lerp(-0.6, -0.9, k))
    cam = Camara(ojo=ojo, mira=(lerp(1.0, 1.4, k), 1.15, -4.4), fov=lerp(62, 54, k))
    img = R(esc, cam, L + [ROJIZA((mx - 0.2, 2.2, mz + 1.2), 0.9 * seg(t, tm, tm + 0.3), 3.5)])
    if t < tg or t > tm: img = ladrido(img, cam, pb["boca"], t, fase=1.0, texto=t > tm, s=0.7)
    if revela: img = placa(img, cam, (mx, 2.75, mz), tr("MAMÁ"), (255, 70, 90), size=44, minimo=40)
    return img, dict(grain=4, tint=((255, 0, 30), 0.14 * seg(t, tm, tm + 0.5)),
                     flash=((255, 255, 255), 0.35) if abs(t - tm) < 0.06 else None, glitch=0.25 if abs(t - tm) < 0.15 and fi % 2 == 0 else 0.0)

# 8 · por qué: la calle entera; todos los perros ladran a la vez… y en cada ventana hay dos siluetas iguales
def razon(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(7, 3, [0.1, 2.4, 3.6])
    ap = seg(t, fr[-1] - 0.2, fr[-1] + 0.4)
    casas = {}
    for i in list(range(6)) + list(range(10, 16)):
        dosv = ap >= 1 or (ap > 0 and (i + fi) % 3 == 0)
        casas[i] = dict(luz=0.6, sil=(((-0.22, "v"), (0.22, "v")) if dosv else ((0.0, "v"),), ((-0.22, "v"), (0.22, "v")) if dosv else ()))
    esc = escena_pueblo_b(amb=0.36)
    L, info = calle_b(esc, t=t, casas=casas, luz=0.6, faroles=(0, 1, 2))
    bocas = perros_calle(esc, info, t=t, ladra=lambda kk: _ladra(t, 0.1 + 0.07 * (kk % 10), 8.0 + (kk % 3)), ojos="brillan")
    cam = Camara(ojo=(lerp(-0.6, -1.0, k), lerp(1.8, 1.5, k), lerp(5.0, 0.0, k)), mira=(-3.0, 1.3, lerp(-6.0, -12.0, k)), fov=54)
    img = R(esc, cam, L)
    for kk in (0, 10, 1, 11):
        if kk in bocas: img = ladrido(img, cam, bocas[kk][0], t + kk * 0.3, fase=0.8, texto=False, s=0.5)
    return img, dict(grain=4, tint=((255, 0, 30), 0.05 + 0.08 * ap))

# 9 · cierre: la plaza del pozo al amanecer, con los perros sentados alrededor, callados
def final(t, D, fi):
    esc = escena_pueblo_b(amb=0.5)
    L = plaza_b(esc, t=t, sil_alto=False, luz=0.3)
    for j in range(6):
        a = j / 6 * 2 * math.pi
        perro_b(esc, 2.6 * math.sin(a), 2.6 * math.cos(a), a, PERRO_COLS[j % len(PERRO_COLS)], t=t + j)
    a = 0.4 + t * 0.05
    cam = Camara(ojo=(16.0 * math.sin(a), 7.0, 16.0 * math.cos(a)), mira=(0.0, 2.0, -4.0), fov=58)
    img = R(esc, cam, L, CIELO_ALBA)
    return img, dict(grain=3, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, dos=dos, abuela=abuela, tres=tres, noche=noche, giro=giro, razon=razon, final=final)
PAUSA = dict(arranque=0.1, uno=0.1, dos=0.1, abuela=0.12, tres=0.1, noche=0.1, giro=0.25, razon=0.25, final=1.2)
