"""EN ESTE PUEBLO… 6 — No se saluda a los que llegan de noche (22/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques de noche: el abuelo saludando en primer plano (y detrás, en el camino del bosque, los que llegan de
noche saludando), el camino entre pinos, la calle donde un vecino devuelve el saludo y lo siguen, el comedor de los del pozo con uno más
a la mesa, el cementerio, tu salón con el abuelo en la ventana, el giro visto desde la calle y la calle entera saludando desde las ventanas.
Piezas nuevas en bloques3d.py (sección SALUDO DE BLOQUES). Formato: pueblo.md (datos del 16/12: la persona y la amenaza en el fotograma 0,
rótulo = la regla con la consecuencia en amarillo). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _panel, _bx, _osc, _pt

AMENAZA = ("SI TE SALUDA DE NOCHE", "NO LE CONTESTES")      # + "EN ESTE PUEBLO…" arriba
CIELO_ALBA = ((30, 22, 80), (200, 100, 120))
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
VD = 0.12                                                   # VOZ_DELAY de render.py
ABUELO_MIRA = dict(AV_ABUELO, cara="mirada")

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo6", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def _fr(i, n, defecto):
    f = _frases(i) or []
    return f if len(f) >= n else defecto

def R(esc, cam, L, cielo=CIELO_PUEBLO):
    return render_bloques(esc, cam, L, cielo)

# 1 · fotograma 0: el abuelo en primer plano, iluminado por el farol, saludándote con la mano; detrás, en el camino del bosque,
#     los que llegan de noche (ojos que brillan, luz roja) saludando también
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.3)
    L = camino_bosque_b(esc, t=t, luz=0.6, pueblo=False)
    vx, vz = 0.45, 6.0
    vecino_b(esc, vx, vz, 0.0, av=ABUELO_MIRA, t=t, pose=saluda(t), cabeza_inc=lerp(0.05, -0.02, k))
    lleg = [(-1.3, -0.5), (-0.3, -6.0), (-1.4, -11.5)]
    for j, (lx, lz) in enumerate(lleg):
        avatar_bloque(esc, AV_LLEGADO, lx, lz, yaw=0.0, pose=saluda(t + j * 0.7), alto=1.05)
    ojo = (vx, 2.05, vz + 0.33 + lerp(2.1, 1.9, k))
    cam = Camara(ojo=ojo, mira=(vx - 0.3, 1.95, vz - 4.0), fov=52)
    img = R(esc, cam, L + [Luz((vx + 0.4, 2.3, vz + 1.1), (255, 180, 100), 2.4, fuerza=0.85), Luz((vx - 1.5, 3.5, vz + 1.0), (120, 130, 255), 3.0, fuerza=0.5)]
            + [ROJIZA((lx - 0.2, 2.6, lz + 1.6), 1.0, 4.5) for (lx, lz) in lleg])
    p = 1.0 - seg(t, D - 0.6, D)
    return img, dict(grain=3, tint=((255, 0, 40), 0.05), overlay=lambda im: rotulo_pueblo_b(im, AMENAZA, t, p=p, y=210))

# 2 · bloque 1: el camino del bosque a ras de suelo; uno de los que llegan baja andando entre los pinos… y saluda
def uno(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(1, 3, [0.1, 0.7, 3.6])
    ts = fr[-1]                                              # "Y saluda."
    esc = escena_pueblo_b(amb=0.38)
    L = camino_bosque_b(esc, t=t, luz=0.9)
    z = lerp(-16.0, -6.5, min(1, t / ts)) if t < ts else -6.5
    pose = dict(paso=t * 1.3) if t < ts else saluda(t)
    avatar_bloque(esc, AV_LLEGADO, 0.2, z, yaw=0.0, pose=pose, alto=1.05)
    cam = Camara(ojo=(lerp(1.4, 1.1, k), lerp(1.0, 1.2, k), lerp(9.0, 5.5, k)), mira=(0.0, 1.9, z - 2.0), fov=50)
    img = R(esc, cam, L + [ROJIZA((0.6, 2.8, z + 1.8), 0.9, 4.5)])
    hp = seg(t, ts, ts + 0.3)
    def ov(im):
        im = numero_juego(im, 1, t)
        return hola_juego(im, cam, (0.2, 3.3, z), t, p=hp, borde=(230, 40, 60)) if hp > 0 else im
    return img, dict(grain=3, overlay=ov)

# 3 · bloque 2: la calle; un vecino le devuelve el saludo… se da la vuelta, vuelve a casa, y el que llegó de noche lo sigue paso a paso
def dos(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(2, 3, [0.1, 0.6, 2.2])
    tv = fr[-1] - 0.1                                        # "Te sigue hasta tu casa."
    esc = escena_pueblo_b(amb=0.4)
    L, info = calle_b(esc, t=t, luz=0.8)
    vec = VECINOS[1]
    if t < tv:
        vecino_b(esc, 0.6, -3.0, math.pi, av=dict(vec, cara="normal"), pose=saluda(t), t=t)
        avatar_bloque(esc, AV_LLEGADO, -0.4, -12.0, yaw=0.0, pose=saluda(t), alto=1.05)
        lz = -12.0
    else:
        u = t - tv
        vz = -3.0 + 1.7 * u
        vecino_b(esc, 0.6, vz, 0.0, av=dict(vec, cara="miedo"), pose=dict(paso=u * 1.4), t=t)
        lz = -12.0 + 2.6 * u
        avatar_bloque(esc, AV_LLEGADO, -0.4 + 0.3 * min(1, u), min(lz, vz - 2.2), yaw=0.0, pose=dict(paso=u * 1.2), alto=1.05)
        lz = min(lz, vz - 2.2)
    cam = Camara(ojo=(lerp(3.2, 2.6, k), lerp(4.6, 3.8, k), lerp(5.0, 3.6, k)), mira=(0.0, 0.9, -6.5), fov=56)
    img = R(esc, cam, L + [ROJIZA((-0.2, 2.6, lz + 1.6), 0.9, 4.5)])
    hp = seg(t, 0.5, 0.8) * (1 - seg(t, tv - 0.2, tv + 0.1))
    def ov(im):
        im = numero_juego(im, 2, t)
        return hola_juego(im, cam, (0.6, 3.1, -3.0), t, p=hp, borde=(40, 170, 80)) if hp > 0 else im
    return img, dict(grain=3, overlay=ov)

# 4 · la casa del pozo, por la mañana: la familia desayuna… y en la cabecera, sentado, hay uno más que gira la cabeza hacia ti
def pozo(t, D, fi):
    fr = _fr(3, 3, [0.1, 1.6, 3.0])
    ta = fr[-1] + 0.35                                       # "…había uno más en su mesa."
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.5)
    fam = [(-1.5, AV_PAPA, dict(cabeza_inc=0.4, mesa=0.6)), (-0.3, AV_MAMA, dict(cabeza_inc=0.4, mesa=0.6)),
           (-0.9, AV_HERMANA, dict(cabeza_inc=0.4, mesa=0.6, frente=True))]
    aparece = t >= ta or (t > ta - 0.25 and fi % 2 == 0)
    gira = ease(seg(t, ta + 0.3, ta + 0.9))
    L, info = comedor_b(esc, familia=fam, t=t, col_pared=(150, 210, 140), col_mantel=(40, 110, 60), arbol=True, colgante=False,
                        extra=dict(ocupa=AV_LLEGADO if aparece else None, alto=1.05, cabeza_yaw=0.92 * gira, vapor=False))
    px, py, pz = info["plato"]
    sx, _, sz = info["silla"]
    cam = Camara(ojo=(lerp(-1.0, -0.4, k), lerp(2.3, 2.1, k), lerp(3.0, 2.2, k)), mira=(sx - 1.0, 1.3, sz - 0.3), fov=lerp(64, 58, k))
    img = R(esc, cam, L + ([ROJIZA((px + 0.2, 2.6, pz + 1.4), 0.5 * seg(t, ta, ta + 0.3), 3.0)] if aparece else []), CIELO_ALBA)
    return img, dict(grain=3, flash=((255, 255, 255), 0.4) if abs(t - ta) < 0.06 else None,
                     glitch=0.25 if abs(t - ta) < 0.15 and fi % 2 == 0 else 0.0, tint=((255, 0, 30), 0.08 * seg(t, ta, ta + 0.4)))

# 5 · bloque 3: el cementerio junto al bosque; entre las lápidas, alguien que ya murió te saluda
def tres(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(4, 2, [0.1, 2.4])
    ts = fr[1] - 0.6
    esc = escena_pueblo_b(amb=0.36)
    L = cementerio_b(esc, t=t)
    sx, sz = 2.2, -7.4
    sube = seg(t, ts - 0.4, ts + 0.2)
    avatar_bloque(esc, dict(VECINOS[2], cara="mirada"), sx, sz, yaw=-0.25, pose=saluda(t) if sube > 0.5 else None)
    cam = Camara(ojo=(lerp(-0.3, -0.1, k), lerp(1.7, 1.6, k), lerp(5.5, 1.5, k)), mira=(sx * 0.6, 1.6, sz - 3.0), fov=54)
    img = R(esc, cam, L + [ROJIZA((sx - 0.3, 2.6, sz + 1.6), 0.9, 4.5)])
    return img, dict(grain=3, overlay=lambda im: numero_juego(im, 3, t), tint=((255, 0, 30), 0.05 * sube))

# 6 · tu salón, de noche: por detrás de ti; fuera, en la calle, el abuelo te saluda con la mano: "Mijo… ¿no me saludas?"
def noche(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(5, 3, [0.1, 1.4, 2.6])
    esc = escena_pueblo_b(amb=0.34)
    L = sala_b(esc, cortina=0.0, luz=0.35, fuera=[(0.0, 1.8, math.pi, dict(av=AV_ABUELO, pose=saluda(t)))], t=t)
    avatar_bloque(esc, AV_TU, -0.6, -2.0, yaw=0.0)
    cam = Camara(ojo=(lerp(0.4, 0.2, k), lerp(1.7, 1.75, k), lerp(-4.4, -3.8, k)), mira=(0.0, 1.6, 1.0), fov=lerp(56, 48, k))
    img = R(esc, cam, L + [Luz((0.3, 2.4, 2.8), (255, 180, 100), 2.6, fuerza=0.85)])
    hp = seg(t, fr[-1] - 0.1, fr[-1] + 0.2)
    return img, dict(grain=3, overlay=(lambda im: hola_juego(im, cam, (0.0, 3.0, 1.8), t, texto="¡MIJO!", p=hp, borde=(230, 140, 30))) if hp > 0 else None)

# 7 · giro: desde la calle, por encima del hombro del abuelo; dentro, tú en la ventana sin moverte… y detrás de ti, junto al pasillo
#     oscuro, algo alto levanta la mano y le devuelve el saludo
def giro(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(6, 3, [0.1, 1.0, 2.4])
    tm = fr[-1] + 0.15                                       # "…alguien le devolvió el saludo."
    esc = escena_pueblo_b(amb=0.32)
    luzc = lerp(0.3, 0.1, seg(t, tm - 0.3, tm + 0.2))
    L = sala_b(esc, cortina=0.0, luz=luzc, t=t, enfrente=False, muebles=True)
    vecino_b(esc, -2.3, 2.6, math.pi + 0.3, av=AV_ABUELO, pose=saluda(t), t=t)
    avatar_bloque(esc, dict(AV_TU, cara="miedo"), -0.25, -1.0, yaw=0.0)
    revela = t > tm
    hx, hz = 1.95, -4.3
    avatar_bloque(esc, AV_LLEGADO, hx, hz, yaw=-0.3, pose=saluda(t) if revela else None, alto=1.1)
    cam = Camara(ojo=(lerp(-1.2, -0.9, k), lerp(2.1, 2.0, k), lerp(5.8, 4.6, k)), mira=(0.5, 1.75, -2.0), fov=lerp(50, 42, k))
    img = R(esc, cam, L + [ROJIZA((hx - 0.5, 2.4, hz + 1.5), 1.1 * seg(t, tm, tm + 0.3), 3.5), Luz((-0.8, 3.0, 3.6), (255, 180, 100), 3.0, fuerza=0.6)])
    hp = seg(t, tm + 0.1, tm + 0.4)
    return img, dict(grain=4, tint=((255, 0, 30), 0.14 * seg(t, tm, tm + 0.5)),
                     flash=((255, 255, 255), 0.35) if abs(t - tm) < 0.06 else None, glitch=0.25 if abs(t - tm) < 0.15 and fi % 2 == 0 else 0.0,
                     overlay=(lambda im: hola_juego(im, cam, (hx, 3.2, hz), t, p=hp, borde=(230, 40, 60), s=0.8)) if hp > 0 else None)

# 8 · por qué: la calle entera desde tu puerta; en todas las ventanas aparece algo alto… y en cada una salta un "¡HOLA!" del juego
def razon(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(7, 3, [0.1, 2.0, 3.2])
    ap = seg(t, fr[-1] - 0.2, fr[-1] + 0.6)
    casas = {}
    idx = list(range(6)) + list(range(10, 16))
    for j, i in enumerate(idx):
        on = ap > (j % 6) / 7
        casas[i] = dict(luz=0.6, sil=(((0.0, "alto"),), ((0.0, "alto"),)) if on else (((0.0, "v"),), ()))
    esc = escena_pueblo_b(amb=0.36)
    L, info = calle_b(esc, t=t, casas=casas, luz=0.6, faroles=(0, 1, 2))
    cam = Camara(ojo=(lerp(-0.6, -1.0, k), lerp(1.8, 1.6, k), lerp(6.0, 1.0, k)), mira=(-1.5, 1.6, lerp(-6.0, -12.0, k)), fov=54)
    img = R(esc, cam, L)
    def ov(im):
        for j, i in enumerate(idx):
            p = seg(ap, (j % 6) / 7, (j % 6) / 7 + 0.15)
            if p > 0 and i in info:
                v = info[i]["ventanas"][j % 2]
                im = hola_juego(im, cam, (v[0], v[1] + 1.4, v[2]), t + j, p=p, borde=(230, 40, 60), s=0.75)
        return im
    return img, dict(grain=4, tint=((255, 0, 30), 0.05 + 0.08 * ap), overlay=ov if ap > 0 else None)

# 9 · cierre: el camino del bosque al amanecer; muy al fondo, uno más baja saludando
def final(t, D, fi):
    esc = escena_pueblo_b(amb=0.5)
    L = camino_bosque_b(esc, t=t, luz=0.4)
    avatar_bloque(esc, AV_LLEGADO, 0.0, -24.0 + t * 0.6, yaw=0.0, pose=saluda(t, paso=t), alto=1.05)
    cam = Camara(ojo=(0.6, 5.0 - t * 0.2, 12.0), mira=(0.0, 1.5, -20.0), fov=56)
    img = R(esc, cam, L, CIELO_ALBA)
    return img, dict(grain=3, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, dos=dos, pozo=pozo, tres=tres, noche=noche, giro=giro, razon=razon, final=final)
PAUSA = dict(arranque=0.1, uno=0.1, dos=0.1, pozo=0.12, tres=0.1, noche=0.1, giro=0.25, razon=0.25, final=1.2)
