"""EN ESTE PUEBLO… 1 — Las cortinas abiertas. Formato: ver pueblo.md. Piezas en pueblo3d.py"""
import math
from motor import *
from motor3d import *
from pueblo3d import *
from pueblo3d import _b

AMENAZA = ("TODAS ABIERTAS.", "MENOS UNA.")
SENTADO_TU = (0.0, -2.75)                     # tú, en el sofá del salón

def _num(n, t):
    return lambda im: numero_bloque(im, n, t)

def _anciana(esc, x, z, yaw, **kw):
    return vecino(esc, x, z, yaw, ropa=(60, 50, 56), piel=(176, 140, 116), rebozo=(46, 40, 52), alto=0.93, **kw)

# 1 · fotograma 0: la calle de noche, todas las ventanas abiertas con alguien mirando… menos una casa, y alguien plantado delante
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    L, info = calle_pueblo(esc, t=t, casas={11: dict(cortinas=("cerrada", "cerrada"), siluetas=(None, None), col=(196, 184, 156)),
                                            10: dict(col=(92, 126, 150))})
    vecino(esc, 1.9, -0.6, math.pi / 2, ropa=(50, 46, 44))
    vecino(esc, 1.5, -2.0, math.pi / 2 + 0.15, ropa=(70, 56, 50), alto=0.95)
    cam = Camara(ojo=(lerp(-2.0, -1.4, k), lerp(1.8, 1.7, k), lerp(5.4, 4.2, k)), mira=(3.4, 1.6, -0.2), fov=lerp(70, 64, k))
    img = fin(esc.render(cam, L + [Luz((1.0, 2.6, 1.5), (255, 170, 110), 4.0, fuerza=0.5)]), esc, cam)
    p = 1.0 - seg(t, D - 0.6, D)
    return img, dict(grain=7, overlay=lambda im: rotulo_pueblo(im, AMENAZA, t, p=p))

# 2 · llegas con la maleta a tu casa azul; la vecina te para
def llegas(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    L, info = calle_pueblo(esc, t=t, casas={2: dict(col=(92, 126, 150), siluetas=(None, None), luz=0.25)})
    c = D * 0.55
    w = seg(t, 0, c)
    tz = lerp(-4.0, -7.0, ease(w))
    tu(esc, walk(t, 0.7, 0.8) if w < 1 else STAND, -2.2, tz, yaw=math.pi + 0.5 * (1 - w) if w < 1 else -math.pi / 2 + 0.2, maleta=True)
    ap = ease(seg(t, c * 0.6, c))
    _anciana(esc, lerp(-1.3, -1.5, ap), lerp(-9.6, -8.6, ap), 0.35, head=-4)
    cam = Camara(ojo=(lerp(2.6, 2.2, k), 1.6, lerp(-3.4, -4.2, k)), mira=(-1.9, 1.3, -8.0), fov=56)
    img = fin(esc.render(cam, L + [Luz((-1.0, 2.4, -6.5), (255, 180, 110), 4.0, fuerza=0.6)]), esc, cam)
    return img, dict(grain=7)

# 3 · bloque 1: desde el sofá, los vecinos pasan… y se paran a mirar dentro
def uno(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    a1 = seg(t, 0.4, D * 0.45); a2 = seg(t, D * 0.35, D * 0.8)
    v1x = lerp(-4.5, -0.35, ease_out(a1)); v2x = lerp(4.8, 0.45, ease_out(a2))
    fuera = [(v1x, 1.3, math.pi if a1 >= 1 else math.pi / 2, dict(ropa=(70, 60, 50))),
             (v2x, 1.6, math.pi if a2 >= 1 else -math.pi / 2, dict(ropa=(50, 56, 70), alto=1.03))]
    L = sala(esc, cortina=0.0, fuera=fuera, t=t)
    sentado(esc, *SENTADO_TU, yaw=0.0, asiento=0.42, ropa=(52, 76, 64), piel=(200, 160, 128), pelo=(52, 36, 26))
    cam = Camara(ojo=(lerp(1.0, 0.7, k), 1.55, lerp(-4.2, -3.9, k)), mira=(0.0, 1.45, 1.5), fov=56)
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=7, overlay=_num(1, t))

# 4 · bloque 2: Nochebuena, velas en todas las ventanas; posada con velas camino de la iglesia
def dos(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    casas = {i: dict(velas=(1 + (i * 7) % 3, 1 + (i * 5) % 3)) for i in list(range(7)) + list(range(10, 17))}
    L, info = calle_pueblo(esc, t=t, casas=casas, campana=0.35 * math.sin(t * 2.2))
    for j in range(6):
        vz = -6.0 - j * 1.3 - t * 0.6
        _, lv = vecino(esc, (-0.6 if j % 2 else 0.6), vz, math.pi, vela=True, t=t + j, ropa=(60 + 8 * j, 52, 50), alto=0.92 + 0.03 * (j % 3))
        if j < 3 and lv: L.append(lv)
    cam = Camara(ojo=(0.6, lerp(7.5, 5.0, k), lerp(9.0, 3.0, k)), mira=(0.0, lerp(2.5, 3.5, k), -30.0), fov=56)
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=7, overlay=_num(2, t))

# 5 · una ventana: tres velas, dos personas… y una tercera silueta, más alta, aparece detrás
def velas(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    alta = seg(t, D * 0.55, D * 0.62)
    sil1 = [-0.22, 0.24] + ([(0.0, True)] if alta > 0 else [])
    L, info = calle_pueblo(esc, t=t, casas={12: dict(velas=(0, 3), siluetas=(None, sil1), col=(196, 184, 156))}, faroles_luz=(2,))
    w = info[12]["ventanas"]
    mz = w[1][2]
    cam = Camara(ojo=(lerp(-1.0, 0.6, k), 1.6, mz + 0.3), mira=(3.6, 1.55, mz), fov=lerp(50, 44, k))
    img = fin(esc.render(cam, L + [Luz((2.4, 1.4, mz), (255, 180, 100), 3.0, fuerza=0.6)]), esc, cam)
    return img, dict(grain=8, flash=((255, 255, 255), 0.3) if abs(t - D * 0.56) < 0.05 else None, tint=((255, 0, 30), 0.07 * alta))

# 6 · bloque 3: el pueblo entero en la calle, frente a una casa con las cortinas cerradas
CERRADA = 4                                    # casa de la familia (lado izquierdo, z = -19.8)
def tres(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    L, info = calle_pueblo(esc, t=t, casas={CERRADA: dict(cortinas=("cerrada", "cerrada"), siluetas=(None, None), luz=0.8)},
                           faroles_luz=(3, 4))
    z0 = CASAS_Z[CERRADA]
    n = 0
    for fila, (xx, nfil) in enumerate(((-0.8, 5), (0.6, 5), (2.0, 4))):
        for j in range(nfil):
            zz = z0 - 2.6 + j * 1.3 + (0.4 if fila % 2 else 0.0)
            _, lv = vecino(esc, xx + 0.15 * math.sin(j * 2.3), zz, -math.pi / 2 + 0.25 * math.sin(j + fila), vela=(j + fila) % 3 == 0, t=t + j,
                           ropa=COLORES_CASA[(j * 3 + fila) % 8], piel=(180, 140, 112), alto=0.9 + 0.04 * ((j + fila) % 4))
            if lv and n < 3: L.append(lv); n += 1
    cam = Camara(ojo=(lerp(3.0, 2.6, k), lerp(3.8, 3.2, k), lerp(z0 + 7.5, z0 + 5.5, k)), mira=(-3.5, 1.6, z0 - 0.4), fov=56)
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=7, overlay=_num(3, t))

# 7 · la familia que las cerró: sentada a la mesa, quieta, mirando a la ventana (once años)
def familia(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo(amb=0.13)
    L = sala(esc, cortina=0.0, luz=0.35, muebles=False, t=t, col_fachada=(168, 110, 96))
    GRIS = (120, 120, 116); PIEL = (168, 166, 158)
    _b(esc, np.eye(4), -1.3, 0, -2.25, 1.3, 0.76, -1.55, (82, 66, 54))
    _b(esc, np.eye(4), -1.35, 0.74, -2.3, 1.35, 0.78, -1.5, (150, 146, 136), sesgo=0.05)       # mantel con polvo
    for (fx, fz, al) in ((-0.85, -2.7, 1.0), (0.0, -2.85, 1.04), (0.85, -2.7, 0.8)):
        sentado(esc, fx, fz, yaw=0.0, asiento=0.46, ropa=GRIS, piel=PIEL, pantalon=(70, 70, 70), pelo=(90, 90, 88), alto=al,
                brazos=(30, 70, 30, 70))
        _b(esc, np.eye(4), fx - 0.14, 0.78, -1.95, fx + 0.14, 0.8, -1.75, (200, 196, 186), sesgo=0.1)  # platos
    cam = Camara(ojo=(0.05, lerp(1.6, 1.5, k), lerp(3.0, 1.2, k)), mira=(0.0, 1.1, -2.6), fov=lerp(52, 46, k))
    img = fin(esc.render(cam, L + [Luz((0.0, 2.3, -1.0), (170, 190, 220), 4.0, fuerza=0.6)]), esc, cam)
    return img, dict(grain=9)

# 8 · bloque 4: frente a frente con un vecino, a través del vidrio (por encima de tu hombro)
def cuatro(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    L = sala(esc, cortina=0.0, fuera=[(0.1, 0.75, math.pi, dict(ropa=(56, 50, 48), head=6))], t=t)
    tu(esc, dict(STAND, head=-2), -0.15, -0.95, 0.0)
    cam = Camara(ojo=(lerp(-0.75, -0.55, k), 1.8, lerp(-2.4, -2.0, k)), mira=(0.1, 1.6, 1.0), fov=lerp(54, 48, k))
    img = fin(esc.render(cam, L + [Luz((0.1, 1.7, 2.0), (200, 200, 230), 2.5, fuerza=0.5)]), esc, cam)
    return img, dict(grain=7, overlay=_num(4, t))

# 9 · contraplano desde fuera: el vecino no te mira a ti… detrás de ti, en el salón, hay algo altísimo
def detras(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    ap = ease(seg(t, D * 0.25, D * 0.6))
    luz = 1.0 if (fi % 11) or ap < 0.5 else 0.4
    L = sala(esc, cortina=0.0, fuera=[(0.25, 0.85, math.pi, dict(ropa=(56, 50, 48), head=6))], t=t, luz=luz)
    tu(esc, dict(STAND, head=-2), -0.15, -0.95, 0.0)
    habitante(esc, lerp(2.1, 0.55, ap), lerp(-4.3, -2.2, ap), yaw=-0.15, t=t, alto=1.22, inclina=0.3 * ap)
    cam = Camara(ojo=(lerp(0.75, 0.6, k), 1.85, lerp(2.4, 1.9, k)), mira=(0.0, 1.6, -2.0), fov=lerp(52, 46, k))
    img = fin(esc.render(cam, L + [Luz((0.6, 2.4, -1.8), (190, 200, 230), 3.5, fuerza=0.7 * ap)]), esc, cam)
    return img, dict(grain=9, tint=((255, 0, 30), 0.1 * ap), flash=((255, 255, 255), 0.35) if abs(t - D * 0.6) < 0.05 else None)

# 10 · giro: el pueblo desde arriba; en cada ventana, detrás de cada vecino, una silueta más alta
def giro(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    casas = {i: dict(siluetas=([-0.15, (0.18, True)], [0.1, (-0.2, True)])) for i in list(range(7)) + list(range(10, 17))}
    L, info = calle_pueblo(esc, t=t, casas=casas)
    cz = lerp(4.0, -12.0, k)                                  # travelling lateral por la calle: ventana tras ventana
    cam = Camara(ojo=(-1.6, 1.7, cz), mira=(3.5, 1.6, cz - 2.5), fov=60)
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=8, tint=((255, 0, 30), 0.05))

# 11 · tu ventana desde fuera: dos velas… y tú vives solo
def tuvela(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    L = sala(esc, cortina=0.0, velas=2, t=t, luz=0.7)
    sentado(esc, *SENTADO_TU, yaw=0.0, asiento=0.42, ropa=(52, 76, 64), piel=(200, 160, 128), pelo=(52, 36, 26))
    cam = Camara(ojo=(lerp(0.3, 0.12, k), lerp(1.5, 1.4, k), lerp(2.4, 1.6, k)), mira=(0.0, 1.05, -1.5), fov=lerp(52, 48, k))
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=8)

# 12 · todo el pueblo frente a tu casa… y la cortina se cierra sola por dentro
def cortina(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo()
    c = ease(seg(t, D * 0.62, D * 0.85))
    fuera = []
    for j in range(9):
        fx = -2.6 + (j % 5) * 1.3 + (0.6 if j >= 5 else 0)
        fz = 2.6 + (1.4 if j >= 5 else 0.0) + 0.2 * math.sin(j * 1.7)
        fuera.append((fx, fz, math.pi + 0.15 * math.sin(j * 2.1), dict(vela=j % 3 == 1, ropa=COLORES_CASA[(j * 3) % 8], alto=0.9 + 0.04 * (j % 4))))
    L = sala(esc, cortina=c, velas=2, fuera=fuera, t=t, luz=0.8)
    cam = Camara(ojo=(lerp(1.4, 0.9, k), lerp(2.4, 2.1, k), lerp(7.5, 6.2, k)), mira=(0.0, 1.5, 0.0), fov=52)
    img = fin(esc.render(cam, L + [Luz((0.0, 2.2, 3.5), (255, 180, 110), 4.0, fuerza=0.4)]), esc, cam)
    img = negro(img, seg(t, D * 0.93, D))
    return img, dict(grain=8, tint=((255, 0, 30), 0.12 * c))

# 13 · cierre
def final(t, D, fi):
    esc = escena_pueblo()
    L, info = calle_pueblo(esc, t=t, casas={2: dict(cortinas=("cerrada", "cerrada"), siluetas=(None, None), col=(92, 126, 150))})
    cam = Camara(ojo=(1.5, 2.2, 6.0 - t * 0.3), mira=(-1.0, 1.8, -12.0), fov=56)
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=7, overlay=lambda im: tarjeta_pueblo(im, t))

ESCENA_FN = dict(arranque=arranque, llegas=llegas, uno=uno, dos=dos, velas=velas, tres=tres, familia=familia, cuatro=cuatro,
                 detras=detras, giro=giro, tuvela=tuvela, cortina=cortina, final=final)
PAUSA = dict(arranque=0.3, llegas=0.3, uno=0.3, dos=0.2, velas=0.4, tres=0.3, familia=0.5, cuatro=0.2, detras=0.4, giro=0.3,
             tuvela=0.4, cortina=0.6, final=1.6)
