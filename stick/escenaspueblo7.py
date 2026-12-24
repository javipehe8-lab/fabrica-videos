"""EN ESTE PUEBLO… 7 — El pozo (24/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques de noche: mamá en primer plano enseñándote la moneda (y detrás, el pozo que brilla en rojo con algo
empapado asomándose), la plaza donde los vecinos echan monedas al pozo, la puerta con la moneda devuelta y el rastro de agua, el comedor
de la casa azul con el abuelo empapado a la mesa, el pozo por dentro lleno de monedas, tu salón al amanecer con mamá y la moneda con tu
cara, el giro (tú, empapado, con los ojos encendidos) y la plaza entera echando monedas junto a tu lápida.
Piezas nuevas en bloques3d.py (sección POZO DE BLOQUES). Formato: pueblo.md (datos del 16/12 y 22/12). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _panel, _bx, _osc, _pt

AMENAZA = ("SI EL POZO TE DEVUELVE", "UNA MONEDA, NO LA TOQUES")      # + "EN ESTE PUEBLO…" arriba
CIELO_AZUL = ((12, 22, 100), (74, 46, 170))                         # datos del 22/12: cielo azul oscuro saturado, nada de gris
CIELO_ALBA = ((30, 22, 90), (210, 110, 130))
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
DORADA = lambda pos, f=1.0, alc=2.5: Luz(pos, (255, 200, 90), alc, fuerza=f)
VD = 0.12                                                          # VOZ_DELAY de render.py
MAMA = dict(AV_MAMA)

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo7", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def _fr(i, n, defecto):
    f = _frases(i) or []
    return f if len(f) >= n else defecto

def R(esc, cam, L, cielo=CIELO_AZUL):
    return render_bloques(esc, cam, L, cielo)

def mano(x, z, yaw, alto=1.0, fw=0.85, y=1.6):
    """punto delante de la mano derecha levantada (pose brazo≈0.55) de un avatar en (x, z) mirando a yaw"""
    return _pt(cadena(mover(x, 0, z), rot_y(yaw), escala(alto)), 0.61, y, fw)

# 1 · fotograma 0: mamá en primer plano te enseña una moneda de oro que brilla (le ilumina la cara); detrás, en la plaza, el pozo brilla
#     en rojo y algo empapado, con los ojos encendidos, se asoma por el borde
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.58)
    L = plaza_b(esc, t=t, sil_alto=False)
    Lp = agua_pozo_b(esc, 0, 0, brillo=0.9 + 0.1 * math.sin(t * 5))
    sube = ease(seg(t, 2.6, D))
    ax, az, ay = 0.9, 1.6, -0.15
    avatar_bloque(esc, AV_ABUELO_POZO, ax, az, yaw=ay, pose=dict(mesa=1.25), alto=1.05)          # empapado, junto al pozo, te ofrece la moneda
    gotas_b(esc, ax, az, t, alto=1.0, n=5)
    cp = _pt(cadena(mover(ax, 0, az), rot_y(ay), escala(1.05)), 0.0, 1.5 + 0.03 * math.sin(t * 3), 0.85)
    moneda_b(esc, *cp, s=0.42, yaw=ay + 0.25 * math.sin(t * 2.2))
    mx, mz = -0.2, 5.2
    avatar_bloque(esc, dict(MAMA, cara="miedo"), mx, mz, yaw=-0.06, cabeza_inc=0.03, cabeza_yaw=0.05 * math.sin(t * 1.3))
    ojo = (lerp(-0.1, -0.13, k), lerp(2.05, 2.0, k), lerp(mz + 3.35, mz + 3.15, k))
    cam = Camara(ojo=ojo, mira=(0.3, 2.05, 0.0), fov=34)
    img = R(esc, cam, L + [Lp, DORADA((cp[0], cp[1] + 0.1, cp[2] + 0.5), 1.0, 2.0), Luz((mx + 0.4, 2.4, mz + 1.4), (255, 190, 120), 2.6, fuerza=0.8),
                         Luz((mx - 1.2, 3.0, mz + 1.5), (130, 140, 255), 3.5, fuerza=0.5), ROJIZA((ax - 0.4, 1.0, az + 0.6), 1.0, 3.5)])
    p = 1.0 - seg(t, D - 0.6, D)
    return img, dict(grain=3, tint=((255, 0, 40), 0.04), overlay=lambda im: rotulo_pueblo_b(im, AMENAZA, t, p=p, y=210))

# 2 · bloque 1: la plaza; los vecinos, en corro alrededor del pozo, echan su moneda uno tras otro ("+1" del juego al caer)
VEC_POZO = [(-2.0, 1.6), (2.1, 1.3), (0.2, 2.6), (-1.6, -1.9), (1.9, -1.7)]
def uno(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(1, 2, [0.1, 0.9])
    esc = escena_pueblo_b(amb=0.45)
    L = plaza_b(esc, t=t, sil_alto=False)
    Lp = agua_pozo_b(esc, 0, 0, brillo=0.6)
    tiros = []
    for j, (vx, vz) in enumerate(VEC_POZO[:4]):
        yaw = math.atan2(-vx, -vz)
        t0 = fr[1] + 0.6 + j * 0.62
        u = seg(t, t0, t0 + 0.55)
        vecino_b(esc, vx, vz, yaw, k=j, pose=dict(brazo=0.55 * (1 - u) + 0.1) if t > t0 - 0.4 else None, t=t)
        h = mano(vx, vz, yaw)
        if 0 < u < 1:
            x = lerp(h[0], 0.0, u); z = lerp(h[2], 0.0, u); y = lerp(h[1], 0.85, u) + 1.1 * math.sin(math.pi * u)
            moneda_b(esc, x, y, z, s=0.3, yaw=t * 9, inclina=t * 7)
        tiros.append(t0 + 0.55)
    cam = Camara(ojo=(lerp(5.0, 4.4, k), lerp(6.4, 5.6, k), lerp(9.0, 8.0, k)), mira=(0.0, 0.6, 0.0), fov=50)
    img = R(esc, cam, L + [Lp])
    def ov(im):
        im = numero_juego(im, 1, t)
        for j, tt in enumerate(tiros):
            im = mas_uno(im, cam, (0.0, 1.6, 0.0), t, p=(t - tt) / 1.0)
        return im
    return img, dict(grain=3, overlay=ov)

# 3 · bloque 2: a ras de suelo, la puerta de una casa al amanecer; un rastro de agua sale de la calle y acaba en una moneda que brilla
#     en el escalón… y gira sola
def dos(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(2, 3, [0.1, 1.0, 3.2])
    esc = escena_pueblo_b(amb=0.42)
    L, info = calle_b(esc, t=t, luz=0.9)
    px, pz = -CALLE_X + 0.55, -0.4
    pts = [(lerp(2.6, px + 0.6, j / 9), lerp(-9.0, pz, j / 9) + 0.2 * math.sin(j)) for j in range(10)]
    rastro_agua_b(esc, pts)
    gira = seg(t, fr[2] - 0.4, fr[2] + 0.4)
    moneda_b(esc, px + 0.1, 0.22 + 0.3 * math.sin(math.pi * gira), pz, s=0.55, yaw=math.pi / 2 - 0.5, inclina=lerp(-math.pi / 2, -0.25, ease(gira)) + 0.6 * gira * math.sin(t * 9))
    cam = Camara(ojo=(lerp(-1.6, -2.1, k), lerp(0.55, 0.5, k), lerp(2.6, 1.6, k)), mira=(px + 0.2, 0.55, pz - 0.4), fov=lerp(54, 46, k))
    img = R(esc, cam, L + [DORADA((px + 0.5, 0.6, pz), 1.0, 2.0)])
    return img, dict(grain=3, overlay=lambda im: numero_juego(im, 2, t), tint=((255, 0, 30), 0.06 * gira))

# 4 · la casa azul, de noche: la familia cena con la moneda en la mesa… y de golpe, en la cabecera, empapado, está el abuelo, que gira
#     la cabeza hacia ti
def casa(t, D, fi):
    fr = _fr(3, 3, [0.1, 1.85, 3.36])
    ta = fr[-1] + 0.3                                       # "…el abuelo volvió a cenar."
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.5)
    fam = [(-1.5, VECINOS[0] | dict(cara="normal"), dict(cabeza_inc=0.35, mesa=0.6)), (-0.3, VECINOS[3 % len(VECINOS)] | dict(cara="normal"), dict(cabeza_inc=0.35, mesa=0.6)),
           (-0.9, AV_HERMANA, dict(cabeza_inc=0.35, mesa=0.6, frente=True))]
    aparece = t >= ta or (t > ta - 0.25 and fi % 2 == 0)
    gira = ease(seg(t, ta + 0.3, ta + 0.9))
    L, info = comedor_b(esc, familia=fam, t=t, col_pared=(70, 130, 230), col_mantel=(30, 60, 140), arbol=True, colgante=True,
                        extra=dict(ocupa=AV_ABUELO_POZO if aparece else None, alto=1.0, cabeza_yaw=0.95 * gira, vapor=not aparece))
    px, py, pz = info["plato"]
    sx, _, sz = info["silla"]
    moneda_b(esc, 0.55, py + 0.05, -1.9, s=0.22, inclina=-math.pi / 2)
    if aparece: gotas_b(esc, sx, sz, t, alto=0.6, n=4)
    cam = Camara(ojo=(lerp(-1.0, -0.4, k), lerp(2.3, 2.1, k), lerp(3.0, 2.2, k)), mira=(sx - 1.0, 1.3, sz - 0.3), fov=lerp(64, 58, k))
    img = R(esc, cam, L + ([ROJIZA((px + 0.2, 2.6, pz + 1.4), 0.5 * seg(t, ta, ta + 0.3), 3.0)] if aparece else []) + [DORADA((0.55, py + 0.4, -1.6), 0.5, 1.5)])
    return img, dict(grain=3, flash=((255, 255, 255), 0.4) if abs(t - ta) < 0.06 else None,
                     glitch=0.25 if abs(t - ta) < 0.15 and fi % 2 == 0 else 0.0, tint=((255, 0, 30), 0.08 * seg(t, ta, ta + 0.4)))

# 5 · bloque 3: el pozo por dentro, desde arriba; el agua está llena de monedas… y del fondo sube una con tu cara
def tres(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(4, 3, [0.1, 1.0, 3.2])
    tc = fr[1] + 1.0                                        # "…trae tu cara"
    sube = ease(seg(t, tc - 0.6, tc + 0.6))
    esc = escena_pueblo_b(amb=0.5)
    L = interior_pozo_b(esc, t=t, cara=AV_TU if sube > 0 else None, cara_y=lerp(-0.4, 0.12, sube), cara_s=lerp(0.4, 0.75, sube))
    cam = Camara(ojo=(0.05, lerp(8.0, 5.2, k), 0.35), mira=(0.0, 0.0, 0.0), fov=58)
    img = R(esc, cam, L + [Luz((0.0, 0.8, 0.0), (255, 60, 70), 2.4, fuerza=0.7 * sube)])
    p2 = seg(t, fr[2] - 0.1, fr[2] + 0.3)
    def ov(im):
        im = numero_juego(im, 3, t)
        return moneda_icono(im, W / 2, 1060, 150, cara=AV_TU, t=t, p=p2) if p2 > 0 else im
    return img, dict(grain=3, overlay=ov, tint=((255, 0, 30), 0.06 * sube))

# 6 · tu salón, al amanecer: mamá, empapada de rocío, vuelve del pozo y te enseña la moneda; en primer plano, la moneda trae tu cara
def manana(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(5, 2, [0.1, 3.0])
    esc = escena_pueblo_b(amb=0.48)
    L = sala_b(esc, cortina=0.0, luz=0.6, t=t)
    mx, mz, my = 0.15, -1.0, math.pi
    avatar_bloque(esc, dict(MAMA, cara="miedo"), mx, mz, yaw=my, pose=dict(brazo=0.55))
    cp = mano(mx, mz, my)
    moneda_b(esc, cp[0], cp[1] + 0.12, cp[2], s=0.42, yaw=my, cara=AV_TU)
    cam = Camara(ojo=(lerp(0.4, 0.25, k), lerp(1.75, 1.8, k), lerp(-4.7, -4.2, k)), mira=(0.0, 1.5, 1.0), fov=lerp(60, 52, k))
    img = R(esc, cam, L + [DORADA((cp[0], cp[1] + 0.2, cp[2] - 0.5), 0.9, 2.2), Luz((0.3, 2.4, 2.8), (255, 190, 140), 3.0, fuerza=0.7)], CIELO_ALBA)
    p2 = seg(t, fr[-1] - 0.1, fr[-1] + 0.3)
    return img, dict(grain=3, overlay=(lambda im: moneda_icono(im, W / 2, 1020, 190, cara=AV_TU, t=t, p=p2)) if p2 > 0 else None)

# 7 · giro: desde los ojos de mamá (su mano con la moneda en primer plano): tú, en medio del salón, goteando agua… y cuando te pregunta
#     cuándo te moriste, se te encienden los ojos
def giro(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(6, 3, [0.1, 1.75, 2.65])
    tm = fr[-1] + 0.75                                      # "¿cuándo te moriste?"
    revela = t > tm
    esc = escena_pueblo_b(amb=0.4)
    L = sala_b(esc, cortina=0.0, luz=lerp(0.6, 0.15, seg(t, tm - 0.2, tm + 0.2)), t=t)
    tx, tz = -0.15, -3.0
    avatar_bloque(esc, dict(AV_TU_MOJADO, cara="mirada" if revela else "normal"), tx, tz, yaw=0.05, cabeza_inc=lerp(0.12, 0.0, seg(t, tm - 0.4, tm)))
    gotas_b(esc, tx, tz, t, n=8)
    ojo = (lerp(0.35, 0.25, k), 1.75, lerp(-0.7, -1.2, k))
    temb = 0.012 * math.sin(t * 31)
    moneda_b(esc, ojo[0] + 0.42 + temb, 1.32, ojo[2] - 0.75, s=0.2, yaw=math.pi + 0.3, cara=AV_TU)
    cam = Camara(ojo=ojo, mira=(tx, lerp(1.3, 1.65, k), tz), fov=lerp(64, 50, k))
    img = R(esc, cam, L + [ROJIZA((tx, 2.2, tz + 1.4), 1.0 * seg(t, tm, tm + 0.3), 3.2), DORADA((ojo[0] + 0.4, 1.4, ojo[2] - 0.9), 0.5, 1.2)], CIELO_ALBA)
    return img, dict(grain=4, tint=((255, 0, 30), 0.14 * seg(t, tm, tm + 0.5)),
                     flash=((255, 255, 255), 0.35) if abs(t - tm) < 0.06 else None, glitch=0.25 if abs(t - tm) < 0.15 and fi % 2 == 0 else 0.0)

# 8 · por qué: la plaza desde arriba; todo el pueblo, en corro, echa monedas al pozo que brilla en rojo… junto a una lápida nueva con tu
#     gorra encima. Al final, todos se giran hacia ti con los ojos encendidos
def razon(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(7, 3, [0.1, 1.9, 4.4])
    tg = fr[-1] + 0.5                                       # "…y tú volviste anoche."
    esc = escena_pueblo_b(amb=0.42)
    L = plaza_b(esc, t=t, sil_alto=False)
    Lp = agua_pozo_b(esc, 0, 0, brillo=0.8 + 0.2 * math.sin(t * 4))
    gira = ease(seg(t, tg, tg + 0.35))
    cam_xz = (lerp(6.0, 4.4, k), lerp(8.5, 6.4, k))
    tiros = []
    n = 7
    for j in range(n):
        a = 2 * math.pi * j / n + 0.3
        vx, vz = 2.3 * math.cos(a), 2.3 * math.sin(a)
        y0 = math.atan2(-vx, -vz); y1 = math.atan2(cam_xz[0] - vx, cam_xz[1] - vz)
        t0 = 0.3 + j * 0.45
        u = seg(t, t0, t0 + 0.5)
        vecino_b(esc, vx, vz, lerp(y0, y1, gira), k=j, av=dict(VECINOS[j % len(VECINOS)], cara="mirada" if gira > 0.5 else "normal"),
                 pose=dict(brazo=0.5 * (1 - u) + 0.05) if gira < 0.5 else None, t=t)
        if 0 < u < 1:
            h = mano(vx, vz, y0)
            moneda_b(esc, lerp(h[0], 0, u), lerp(h[1], 0.85, u) + 0.9 * math.sin(math.pi * u), lerp(h[2], 0, u), s=0.28, yaw=t * 9, inclina=t * 7)
        tiros.append(t0 + 0.5)
    lx, lz = 1.7, 2.6
    lapida_b(esc, lx, lz, 0.5, col=(170, 160, 190), alto=1.0)
    _bx(esc, cadena(mover(lx, 0, lz), rot_y(0.5)), -0.38, 1.3, -0.33, 0.38, 1.46, 0.33, AV_TU["gorra"])
    _bx(esc, cadena(mover(lx, 0, lz), rot_y(0.5)), -0.36, 1.32, 0.33, 0.36, 1.4, 0.6, AV_TU["gorra"])
    for j in range(3): moneda_b(esc, lx - 0.3 + j * 0.3, 0.06, lz + 0.8, s=0.2, inclina=-math.pi / 2, yaw=j)
    cam = Camara(ojo=(cam_xz[0], lerp(7.5, 4.6, k), cam_xz[1]), mira=(0.3, 0.6, 0.8), fov=54)
    img = R(esc, cam, L + [Lp, ROJIZA((0.0, 2.6, 1.6), 0.6 + 0.6 * gira, 5.0)])
    def ov(im):
        for tt in tiros: im = mas_uno(im, cam, (0.0, 1.6, 0.0), t, p=(t - tt) / 1.0)
        return im
    return img, dict(grain=4, tint=((255, 0, 30), 0.05 + 0.1 * gira), overlay=ov, flash=((255, 255, 255), 0.3) if abs(t - tg) < 0.06 else None)

# 9 · cierre: el pozo al amanecer, con su luz roja; encima, la tarjeta
def final(t, D, fi):
    esc = escena_pueblo_b(amb=0.5)
    L = plaza_b(esc, t=t, sil_alto=False)
    Lp = agua_pozo_b(esc, 0, 0, brillo=0.8)
    cam = Camara(ojo=(1.5, 4.5 - t * 0.2, 9.0), mira=(0.0, 1.0, 0.0), fov=56)
    img = R(esc, cam, L + [Lp], CIELO_ALBA)
    return img, dict(grain=3, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, dos=dos, casa=casa, tres=tres, manana=manana, giro=giro, razon=razon, final=final)
PAUSA = dict(arranque=0.1, uno=0.15, dos=0.1, casa=0.12, tres=0.1, manana=0.1, giro=0.35, razon=0.3, final=1.2)
