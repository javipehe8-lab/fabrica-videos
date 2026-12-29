"""EN ESTE PUEBLO… 9 — La sombra del mediodía (29/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques a pleno sol (dato del 28/12: colores saturados de día, nada de calles oscuras): tú con tu sombra y
papá sin ella en la plaza, el pueblo entero mirándose los pies a las doce, la calle donde todos cierran las cortinas al paso del que no
tiene sombra, la casa verde que ya no tiene sombra, tu sombra que levanta el brazo antes que tú, papá volviendo del mercado sin sombra,
papá tocando la ventana… y su sombra, que entró primero y se levanta detrás de ti.
Piezas nuevas en bloques3d.py (sección SOMBRAS DE BLOQUES). Formato: pueblo.md (datos del 28/12). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _bx, _pt

AMENAZA = ("SI PAPÁ NO TIENE SOMBRA", "NO LO DEJES ENTRAR")          # + "EN ESTE PUEBLO…" arriba
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
CALIDA = lambda pos, f=1.0, alc=3.0: Luz(pos, (255, 214, 160), alc, fuerza=f)
VD = 0.12                                                          # VOZ_DELAY de render.py
SOL = (-40.0, 60.0, -40.0)                                         # sol detrás a la izquierda: las sombras caen hacia delante a la derecha
ANG = math.atan2(-SOL[0], -SOL[2])                                 # dirección de la sombra en el suelo (rot_y)
PAPA = dict(AV_PAPA, cara="sonrisa")
PAPA_MAL = dict(AV_PAPA, cara="censo")
TU = dict(AV_TU)

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo9", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def _fr(i, n, defecto):
    f = _frases(i) or []
    return f if len(f) >= n else defecto

def dia(sol=(26, 34, -70), tarde=False):
    modo_dia(True, sol=sol, cerros=(200, 110, 90) if tarde else (46, 130, 70))
    return escena_pueblo_b(amb=0.62, niebla=NIEBLA_TARDE if tarde else NIEBLA_DIA)

def R(esc, cam, L, cielo=CIELO_DIA, sol=SOL, fuerza=0.95, col=(255, 246, 225)):
    return render_bloques(esc, cam, luces_dia(L, sol, col, fuerza), cielo)

def con_bolsa(esc, av, x, z, yaw=0.0, pose=None, alto=1.0, cabeza_yaw=0.0, cabeza_inc=0.0):
    """avatar con la bolsa del mercado colgando de la mano izquierda"""
    inf = avatar_bloque(esc, av, x, z, yaw=yaw, pose=pose, alto=alto, cabeza_yaw=cabeza_yaw, cabeza_inc=cabeza_inc)
    M = cadena(mover(x, 0, z), rot_y(yaw), escala(alto))
    bolsa_b(esc, *_pt(M, -0.66, 0.55, 0.12), yaw=yaw, s=alto)
    return inf

# 1 · fotograma 0: la plaza a pleno sol; tú, con tu sombra bien negra en el suelo, y a tu lado papá con la bolsa del mercado, sonriendo…
#     y sin sombra (el anillo rojo del juego marca el sitio donde debería estar)
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = dia()
    L = plaza_b(esc, t=t, sil_alto=False)
    tx, tz = -0.95, 4.7
    px, pz = 0.95, 4.4
    avatar_bloque(esc, dict(TU, cara="miedo"), tx, tz, yaw=0.35, cabeza_yaw=0.35)
    sombra_b(esc, tx, tz, ANG, largo=0.95)
    con_bolsa(esc, PAPA, px, pz, yaw=-0.2, cabeza_yaw=0.08 * math.sin(t * 1.1))
    marca_b(esc, px + 0.25, pz + 0.3, 0.8, t)
    ojo = (lerp(0.25, 0.15, k), 2.9, lerp(11.6, 11.1, k))
    cam = Camara(ojo=ojo, mira=(0.15, 1.6, 4.8), fov=48)
    img = R(esc, cam, L + [CALIDA((0.0, 2.6, 8.0), 0.55, 7.0), ROJIZA((px, 2.2, pz + 1.0), 0.35, 2.4)])
    q = proyectar(cam, (px + 0.25, 0.0, pz + 1.0))
    p = 1.0 - seg(t, D - 0.6, D)
    def ov(im):
        im = rotulo_pueblo_b(im, AMENAZA, t, p=p, y=230)
        if q: im = flecha_juego(im, q[0], q[1] - 20, "¿SU SOMBRA?", t)
        return im
    return img, dict(grain=2, overlay=ov)

# 2 · bloque 1: la plaza vista desde arriba a las doce: todo el pueblo de pie alrededor del pozo, quieto, con la cabeza gacha
#     mirándose la sombra. La cámara baja despacio
FILAS = [(x, z) for z in (-4.5, -2.0, 2.0, 4.5) for x in (-5.0, -2.5, 2.5, 5.0)] + [(0.0, 3.6), (0.0, -3.6), (-4.0, 0.0), (4.0, 0.0)]
def uno(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(1, 2, [0.1, 0.9])
    baja = ease(seg(t, fr[1], fr[1] + 1.2))
    esc = dia()
    L = plaza_b(esc, t=t, sil_alto=False)
    for j, (vx, vz) in enumerate(FILAS):
        av = dict(VECINOS[j % len(VECINOS)], cara="normal")
        vecino_b(esc, vx, vz, yaw=0.15 * ((j * 7) % 5 - 2), k=j, av=av, cabeza_inc=0.55 * baja)
        sombra_b(esc, vx, vz, ANG, largo=0.9)
    cam = Camara(ojo=(lerp(7.5, 6.0, k), lerp(13.0, 10.5, k), lerp(16.0, 14.0, k)), mira=(0.0, 0.6, 0.0), fov=48)
    img = R(esc, cam, L)
    return img, dict(grain=2, overlay=lambda im: numero_juego(im, 1, t, y=300))

# 3 · bloque 2: la calle; por el centro viene alguien pálido que no tiene sombra. Los vecinos de las puertas (con su sombra) se dan la
#     vuelta y, casa por casa, las cortinas se cierran a su paso
def dos(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(2, 3, [0.1, 2.0, 3.0])
    wz = lerp(-24.0, -4.0, ease(seg(t, 0.0, D)))
    cierra = lambda zc: clamp((wz - zc + 4.0) / 3.0, 0.0, 1.0)
    casas = {}
    for i in range(6):
        c = cierra(CASAS_Zb[i] - (i % 2) * 1.5)
        casas[i] = dict(cortinas=(c, c), sil=((), ())); casas[10 + i] = dict(cortinas=(c, c), sil=((), ()))
    esc = dia()
    L, info = calle_b(esc, casas=casas, t=t, siluetas=False)
    for j, (vx, vz) in enumerate(((-2.9, -7.6), (2.9, -10.0), (-2.9, -15.0), (2.9, -2.0))):
        u = ease(seg(wz, vz - 7.0, vz - 4.5))
        vecino_b(esc, vx, vz, yaw=lerp(-math.copysign(math.pi / 2, vx) * 0.6, math.pi + math.copysign(0.5, vx), u), k=j + 1,
                 av=dict(VECINOS[(j + 2) % len(VECINOS)], cara="normal" if u < 0.5 else "miedo"))
        sombra_b(esc, vx, vz, ANG, largo=0.9)
    avatar_bloque(esc, dict(AV_LLEGADO, cabeza=(226, 222, 236), torso=(236, 236, 244), brazos=(236, 236, 244), piernas=(200, 200, 214), gorra=None),
                  0.0, wz, yaw=0.0, pose=dict(paso=t * 0.9))
    marca_b(esc, 0.0, wz, 0.7, t)
    cam = Camara(ojo=(lerp(0.6, 0.3, k), 2.5, 7.5), mira=(0.0, 1.3, -10.0), fov=46)
    img = R(esc, cam, L)
    return img, dict(grain=2, overlay=lambda im: numero_juego(im, 2, t))

# 4 · la casa verde: una fila de casas de colores, cada una con su sombra en el césped… menos la verde, que no tiene. Sus ventanas
#     están apagadas y, dentro, algo alto mira
FILA_CASAS = [(-11.0, COLS_CASA[0], TEJADOS[0]), (-5.4, COLS_CASA[1], TEJADOS[1]), (0.2, (110, 200, 60), (40, 110, 50)), (5.8, COLS_CASA[2], TEJADOS[2]),
              (11.4, COLS_CASA[4], TEJADOS[4])]
def verde(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(3, 2, [0.1, 2.6])
    rev = ease(seg(t, fr[1] - 0.2, fr[1] + 0.6))
    esc = dia()
    suelo_b(esc, calle=None, z0=40); cielo_b(esc)
    for i in range(-3, 3):
        esc.add(plano(2.0, 2.0, PIEDRA[i % 2]), mover(i * 2 + 1, 0.0, 3.0), False, True, 1.0)
    for cx, col, tej in FILA_CASAS:
        es_verde = col == (110, 200, 60)
        casa_b(esc, cx, 0.0, 0.0, col=col, tejado=tej, luz=0.06 if es_verde else 1.0, farol=not es_verde,
               sil=(((0.0, "alto"),), ((0.0, "alto"),)) if es_verde else ((), ()))
        if not es_verde:
            for s_ in range(5):
                sombra_caja_b(esc, cx - 2.5 + 0.9 * s_, -4.0 + 1.2 * s_, cx + 2.5 + 0.9 * s_, 0.0 + 1.2 * s_)
    cam = Camara(ojo=(lerp(-3.0, 0.4, k), lerp(8.5, 6.0, k), lerp(25.0, 17.0, k)), mira=(lerp(-1.5, 0.4, k), 2.2, 0.0), fov=66)
    img = R(esc, cam, [Luz((0.2, 2.5, 3.0), (255, 50, 70), 3.5, fuerza=0.5 * rev)])
    q = proyectar(cam, (0.2, 0.0, 1.2))
    def ov(im):
        if q and rev > 0: im = flecha_juego(im, q[0], q[1], "SIN SOMBRA", t, p=rev)
        return im
    return img, dict(grain=2, overlay=ov, tint=((255, 0, 30), 0.08 * rev))

# 5 · bloque 3: tú, quieto en la calle; tu sombra en el suelo… levanta el brazo sola y gira la cabeza, antes que tú
def tres(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(4, 2, [0.1, 2.6])
    sube = ease(seg(t, fr[0] + 1.0, fr[0] + 1.9))
    gira = ease(seg(t, fr[1] - 0.3, fr[1] + 0.3))
    esc = dia()
    L, info = calle_b(esc, t=t, siluetas=False)
    avatar_bloque(esc, dict(TU, cara="miedo" if gira > 0.5 else "normal"), 0.6, 2.0, yaw=0.25, cabeza_yaw=0.05 * math.sin(t * 9) * gira)
    sombra_b(esc, 0.6, 2.0, ANG, largo=1.25, brazo_izq=0.75 * sube + 0.08 * math.sin(t * 6) * sube, cabeza=-0.25 * gira)
    cam = Camara(ojo=(lerp(-2.8, -2.4, k), lerp(5.4, 4.9, k), lerp(8.4, 7.6, k)), mira=(1.3, 0.6, 3.0), fov=50)
    img = R(esc, cam, L)
    return img, dict(grain=2, overlay=lambda im: numero_juego(im, 3, t, y=300), tint=((255, 0, 30), 0.06 * gira),
                     glitch=0.15 if abs(t - fr[1]) < 0.1 and fi % 2 == 0 else 0.0)

# 6 · papá vuelve del mercado por la calle, a las doce, con su bolsa. Los vecinos (con su sombra) se apartan. Él… no tiene sombra
def mercado(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(5, 2, [0.1, 2.5])
    rev = ease(seg(t, fr[1] - 0.1, fr[1] + 0.4))
    pz = lerp(-9.0, -1.5, ease(seg(t, 0.0, D)))
    casas = {i: dict(cortinas=(rev, rev), sil=((), ())) for i in list(range(6)) + list(range(10, 16))}
    esc = dia()
    L, info = calle_b(esc, casas=casas, t=t, siluetas=False)
    con_bolsa(esc, PAPA, 0.2, pz, yaw=0.0, pose=dict(paso=t * 0.9))
    if rev > 0: marca_b(esc, 0.2, pz, 0.75, t)
    for j, (vx, vz) in enumerate(((-2.8, -4.0), (2.9, -6.5), (-3.0, 1.0))):
        vecino_b(esc, vx, vz, yaw=lerp(math.copysign(0.9, -vx), math.pi, rev), k=j + 3, av=dict(VECINOS[(j + 3) % len(VECINOS)], cara="normal"))
        sombra_b(esc, vx, vz, ANG, largo=0.9)
    cam = Camara(ojo=(lerp(-0.4, -0.2, k), 1.9, 5.2), mira=(0.1, 1.4, -6.0), fov=lerp(48, 42, rev))
    img = R(esc, cam, L)
    q = proyectar(cam, (0.2, 0.0, pz + 0.7))
    def ov(im):
        if q and rev > 0: im = flecha_juego(im, q[0], q[1], "PAPÁ", t, p=rev)
        return im
    return img, dict(grain=2, overlay=ov, tint=((255, 0, 30), 0.06 * rev))

# 7 · giro: dentro de casa, de espaldas, miras la ventana: fuera, a pleno sol, papá pega la cara al vidrio y toca con los nudillos,
#     sonriendo demasiado: "Hijo, ábreme… hace mucho calor"
def giro(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(6, 2, [0.1, 1.2])
    habla = t > fr[1] - 0.1
    modo_dia(True, sol=(20, 30, 70))
    esc = escena_pueblo_b(amb=0.62, niebla=NIEBLA_DIA)
    toc = dict(brazo=0.62, saluda=t * 2.2)
    L = sala_b(esc, cortina=0.0, luz=0.6, t=t, fuera=[(0.15, 0.7, math.pi, dict(av=PAPA_MAL if habla else PAPA, pose=toc))])
    avatar_bloque(esc, TU, -0.95, -1.7, yaw=math.pi + 0.35, cabeza_inc=-0.05)
    sombra_b(esc, -0.95, -1.7, math.pi + 0.2, largo=0.55, sesgo=0.5, col=(90, 56, 34))
    cam = Camara(ojo=(lerp(1.4, 1.1, k), 2.1, lerp(-4.7, -4.3, k)), mira=(-0.1, 1.85, 0.6), fov=lerp(54, 46, k))
    img = R(esc, cam, L + [Luz((0.1, 2.0, 1.6), (255, 250, 230), 4.0, fuerza=0.6)], sol=(20, 30, 70), fuerza=0.6)
    return img, dict(grain=2, tint=((255, 0, 30), 0.05 if habla else 0.0))

# 8 · por qué: el contraplano desde la ventana: tú, con miedo, de cara… y en el suelo detrás de ti una sombra que no es tuya, la de papá,
#     que se levanta del suelo hasta ponerse de pie, negra, con los ojos encendidos, y se inclina sobre ti
def razon(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(7, 3, [0.1, 1.4, 3.0])
    sube = ease(seg(t, fr[1] + 0.2, fr[2] + 0.9))
    tn = fr[2] + 0.9
    modo_dia(True, sol=(20, 30, 70))
    esc = escena_pueblo_b(amb=0.45, niebla=NIEBLA_DIA)
    L = sala_b(esc, cortina=0.0, luz=lerp(0.6, 0.1, sube), t=t, enfrente=False, muebles=False)
    avatar_bloque(esc, dict(TU, cara="miedo"), 0.5, -2.9, yaw=0.0, cabeza_yaw=0.12 * math.sin(t * 8) * sube)
    sombra_b(esc, -0.75, -4.1, math.pi + 0.35, largo=lerp(0.7, 0.15, sube), col=(18, 14, 26), sesgo=0.6)
    if sube > 0.02:
        avatar_bloque(esc, AV_SOMBRA, -0.85, -4.3, yaw=0.25, alto=lerp(0.15, 1.18, sube), cabeza_inc=0.35 * seg(t, tn - 0.4, tn),
                      pose=dict(mesa=0.5 * seg(t, tn - 0.5, tn)))
    cam = Camara(ojo=(lerp(0.45, 0.25, k), lerp(2.5, 2.35, k), -0.55), mira=(-0.2, 2.0, -4.0), fov=lerp(76, 68, k))
    img = R(esc, cam, L + [ROJIZA((-0.5, 2.6, -3.4), 0.9 * sube, 2.6)], sol=(20, 30, 70), fuerza=0.45)
    return img, dict(grain=3, tint=((255, 0, 30), 0.03 + 0.12 * sube), flash=((255, 255, 255), 0.35) if abs(t - tn) < 0.06 else None,
                     glitch=0.25 if abs(t - tn) < 0.15 and fi % 2 == 0 else 0.0)

# 9 · cierre: la plaza al atardecer, con sombras larguísimas; junto al pozo, papá con su bolsa… sin sombra. Encima, la tarjeta
def final(t, D, fi):
    esc = dia(sol=(-30, 14, -70), tarde=True)
    L = plaza_b(esc, t=t, sil_alto=False)
    for j, (vx, vz) in enumerate(((-3.0, 3.0), (3.0, 2.5), (-1.5, -3.0))):
        vecino_b(esc, vx, vz, yaw=0.3, k=j, av=dict(VECINOS[j], cara="normal"))
        sombra_b(esc, vx, vz, math.atan2(30, 70), largo=2.4)
    con_bolsa(esc, PAPA_MAL, 1.6, 0.8, yaw=0.0)
    cam = Camara(ojo=(1.5, 4.5 - t * 0.2, 11.0), mira=(0.0, 1.5, 0.0), fov=56)
    img = R(esc, cam, L, CIELO_TARDE, sol=(-30, 14, -70), col=(255, 190, 140), fuerza=0.8)
    return img, dict(grain=2, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, dos=dos, verde=verde, tres=tres, mercado=mercado, giro=giro, razon=razon, final=final)
PAUSA = dict(arranque=0.1, uno=0.12, dos=0.12, verde=0.12, tres=0.12, mercado=0.12, giro=0.25, razon=0.35, final=1.2)
