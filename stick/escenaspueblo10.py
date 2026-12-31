"""EN ESTE PUEBLO… 10 — La mamá de la ventana (31/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques a pleno sol, a la hora de la siesta (dato del 28/12: colores saturados de día, nada de calles
oscuras): mamá dormida en el sofá y, en la ventana de detrás, mamá pegada al vidrio; la calle vacía con todo el pueblo dormido; un vecino
que pasea a esa hora mientras el de verdad duerme; el abuelo de la casa amarilla que se levantó y no era él; la copia que mira por el vidrio
mientras dentro cierran la cortina; mamá dormida en tu sofá; mamá en la ventana ("¡Hijo, esa no soy yo!")… y la del sofá, que abre los ojos.
Piezas nuevas en bloques3d.py (sección SIESTA DE BLOQUES). Formato: pueblo.md (datos del 28/12). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _bx, _pt, _osc

AMENAZA = ("SI MAMÁ DUERME Y TE MIRA", "NO LA DESPIERTES")          # + "EN ESTE PUEBLO…" arriba
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
CALIDA = lambda pos, f=1.0, alc=3.0: Luz(pos, (255, 214, 160), alc, fuerza=f)
VD = 0.12                                                          # VOZ_DELAY de render.py
SOL = (-40.0, 60.0, -40.0)                                         # sol de la calle
SOL_SALA = (20.0, 30.0, 70.0)                                      # sol delante de la ventana del salón
VEN = (-0.15, 1.75, 0.95, 2.75)                                     # ventana grande del salón
ANG = math.atan2(-SOL[0], -SOL[2])
SOFA_Z = -1.55                                                     # sofá contra la pared de la ventana, mirando al salón
MAMA_X, MAMA_Z = -0.5, -1.45
TU = dict(AV_TU)
MAMA_FUERA = dict(AV_MAMA, cara="miedo")
ABUELO = dict(AV_ABUELO, cara="normal")
ABUELO_MAL = dict(AV_ABUELO, cara="censo")

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo10", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def _fr(i, n, defecto):
    f = _frases(i) or []
    return f if len(f) >= n else defecto

def dia(sol=(26, 34, -70), tarde=False, amb=0.62):
    modo_dia(True, sol=sol, cerros=(200, 110, 90) if tarde else (46, 130, 70))
    return escena_pueblo_b(amb=amb, niebla=NIEBLA_TARDE if tarde else NIEBLA_DIA)

def R(esc, cam, L, cielo=CIELO_DIA, sol=SOL, fuerza=0.95, col=(255, 246, 225)):
    return render_bloques(esc, cam, luces_dia(L, sol, col, fuerza), cielo)

def salon(esc, t, cortina=0.0, fuera=(), luz=0.7, mama=AV_MAMA_DORMIDA, cabeza_inc=0.12, cabeza_yaw=0.3):
    """tu salón de día con la ventana grande; el sofá contra la ventana y mamá dormida sentada en él (mirando al salón)"""
    L = sala_b(esc, cortina=cortina, luz=luz, t=t, fuera=fuera, muebles=False, ven=VEN)
    sofa_b(esc, 0.0, SOFA_Z, yaw=math.pi)
    _bx(esc, np.eye(4), 1.9, 0, -2.0, 2.6, 0.7, -1.3, (110, 70, 40))                        # mesita con lámpara
    _bx(esc, np.eye(4), 2.1, 0.7, -1.8, 2.4, 1.3, -1.5, _osc((255, 220, 150), 0.3 + 0.7 * luz), emite=True)
    _bx(esc, np.eye(4), -1.6, 0, -4.4, 1.6, 0.05, -2.6, (60, 170, 200))                     # alfombra
    inf = avatar_bloque(esc, mama, MAMA_X, MAMA_Z, SENT_Y, yaw=math.pi, pose=dict(sentado=1), cabeza_inc=cabeza_inc, cabeza_yaw=cabeza_yaw)
    return L + [CALIDA((2.25, 1.6, -2.3), 0.6 * luz, 4.0)], inf

def fuera_mama(t, golpea=0.0, av=MAMA_FUERA, x=0.8):
    """mamá fuera, pegada al vidrio con las dos manos (golpea 0-1: golpes en el vidrio)"""
    m = 1.35 + 0.12 * golpea * math.sin(t * 16)
    return [(x, 0.4, math.pi, dict(av=av, pose=dict(mesa=m), cabeza_inc=-0.08))]

# 1 · fotograma 0: tu salón a pleno sol. Mamá dormida en el sofá, de cara, grande e iluminada… y en la ventana, justo detrás, mamá pegada
#     al vidrio, con las manos en el cristal y los ojos muy abiertos (luz roja del juego detrás)
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    modo_dia(True, sol=SOL_SALA)
    esc = escena_pueblo_b(amb=0.64, niebla=NIEBLA_DIA)
    L, inf = salon(esc, t, fuera=fuera_mama(t, 0.3), cabeza_inc=0.12 + 0.04 * math.sin(t * 1.6))
    cam = Camara(ojo=(lerp(-0.2, -0.15, k), 1.6, lerp(-4.85, -4.65, k)), mira=(0.12, 1.78, 0.0), fov=lerp(60, 57, k))
    img = R(esc, cam, L + [ROJIZA((0.8, 2.0, 1.8), 0.7, 2.6), CALIDA((0.8, 2.0, -0.6), 0.6, 1.8), CALIDA((MAMA_X, 2.2, -3.2), 0.6, 2.6)],
            sol=SOL_SALA, fuerza=0.65)
    q = proyectar(cam, inf["cabeza"])
    qf = proyectar(cam, (1.0, 2.4, 0.4))
    p = 1.0 - seg(t, D - 0.6, D)
    def ov(im):
        if q: im = zzz_juego(im, q[0] + 90, q[1] - 40, t, s=1.1)
        im = rotulo_pueblo_b(im, AMENAZA, t, p=p, y=200)
        return im
    return img, dict(grain=2, overlay=ov)

# 2 · bloque 1: la calle a las tres de la tarde: vacía, a pleno sol; en cada casa, zetas que suben (todo el pueblo duerme). Reloj del juego
def uno(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(1, 3, [0.1, 1.0, 3.5])
    esc = dia()
    L, info = calle_b(esc, t=t, siluetas=False)
    cam = Camara(ojo=(lerp(0.0, 0.0, k), lerp(3.4, 3.0, k), lerp(14.0, 9.0, k)), mira=(0.0, 1.6, -14.0), fov=52)
    img = R(esc, cam, L)
    zs = []
    for kk in list(range(0, 4)) + list(range(10, 14)):
        for v in info[kk]["ventanas"][:1]:
            q = proyectar(cam, (v[0], v[1] + 1.4, v[2]))
            if q and 0 < q[0] < W: zs.append((q, 3.2 / max(q[2], 2.0)))
    def ov(im):
        for j, (q, s) in enumerate(zs): im = zzz_juego(im, q[0], q[1], t + j * 0.37, p=seg(t, fr[1] - 0.1, fr[1] + 0.5), s=clamp(s * 1.6, 0.4, 1.4))
        im = numero_juego(im, 1, t, y=300)
        im = reloj_juego(im, "3:00 PM", t, p=seg(t, 0.3, 0.7), y=520)
        return im
    return img, dict(grain=2, overlay=ov)

# 3 · bloque 2: por la calle vacía pasea un vecino (no mueve las piernas: se desliza) con los ojos que brillan. La flecha salta a su casa:
#     en la ventana, zetas: el de verdad sigue dormido
def dos(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(2, 3, [0.1, 2.0, 3.2])
    rev = ease(seg(t, fr[2] - 0.2, fr[2] + 0.4))
    vz = lerp(-8.0, -1.0, ease(seg(t, 0.0, D)))
    esc = dia()
    L, info = calle_b(esc, t=t, siluetas=False, casas={11: dict(cortinas=(0.0, 0.0), sil=(((0.0, "v"),), ()))})
    av = dict(VECINOS[2], cara="censo")
    vecino_b(esc, 1.0, vz, yaw=0.0, av=av, cabeza_yaw=0.6 * ease(seg(t, fr[1], fr[1] + 0.6)))
    sombra_b(esc, 1.0, vz, ANG, largo=0.9)
    cam = Camara(ojo=(lerp(-1.6, -1.2, k), 2.3, 6.5), mira=(lerp(0.8, 2.0, rev), 1.6, -3.0), fov=50)
    img = R(esc, cam, L + [ROJIZA((1.0, 2.3, vz + 1.0), 0.4, 2.2)])
    qv = proyectar(cam, (1.0, 2.5, vz))
    w = info[11]["ventanas"][0]
    qw = proyectar(cam, (w[0], w[1] + 0.6, w[2]))
    def ov(im):
        if qw: im = zzz_juego(im, qw[0], qw[1] - 40, t, s=1.1)
        if rev < 0.5 and qv: im = flecha_juego(im, qv[0], qv[1] - 40, "¿VECINO?", t, p=seg(t, fr[0] + 0.6, fr[0] + 1.0))
        if rev >= 0.5 and qw: im = flecha_juego(im, qw[0], qw[1] - 20, "EL DE VERDAD", t, p=rev)
        im = numero_juego(im, 2, t)
        return im
    return img, dict(grain=2, overlay=ov, tint=((255, 0, 30), 0.05 * rev))

# 4 · la casa amarilla, con la puerta abierta. En la puerta, el abuelo recién levantado, en pijama de bloques… cuando la cámara llega,
#     sonríe demasiado y le brillan los ojos. Detrás, en la ventana, su familia lo mira con miedo
def amarilla(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(3, 3, [0.1, 2.4, 3.6])
    rev = ease(seg(t, fr[2] - 0.15, fr[2] + 0.3))
    esc = dia()
    suelo_b(esc, calle=(-3.0, 3.0), z0=20, z1=-40); cielo_b(esc)
    info = casa_b(esc, 0.0, -3.0, 0.0, col=(240, 200, 40), tejado=(190, 80, 30), cortinas=(0.0, 0.0), sil=(((0.0, "v"), (0.25, "v")), ((0.0, "v"),)), farol=True)
    casa_b(esc, -8.0, -4.0, 0.25, col=COLS_CASA[0], tejado=TEJADOS[0], sil=((), ()))
    casa_b(esc, 8.0, -4.0, -0.25, col=COLS_CASA[1], tejado=TEJADOS[1], sil=((), ()))
    puerta_abierta_b(esc, info["M"], 0.0, 1.0)
    avatar_bloque(esc, ABUELO_MAL if rev > 0.5 else ABUELO, 0.0, -2.55, yaw=0.0, cabeza_inc=lerp(0.3, -0.05, ease(seg(t, fr[1], fr[1] + 0.6))))
    sombra_b(esc, 0.0, -2.55, ANG, largo=0.9)
    cam = Camara(ojo=(lerp(1.4, 0.3, k), lerp(2.4, 2.0, k), lerp(6.5, 2.6, k)), mira=(0.0, 1.8, -3.0), fov=52)
    img = R(esc, cam, [ROJIZA((0.0, 2.2, -1.2), 0.9 * rev, 3.0)], sol=(30.0, 50.0, 60.0))
    return img, dict(grain=2, tint=((255, 0, 30), 0.08 * rev), flash=((255, 255, 255), 0.25) if abs(t - fr[2]) < 0.06 else None)

# 5 · bloque 3: fuera de una casa rosa, una vecina-copia pega la cara al vidrio; dentro, la cortina se cierra de golpe. Ella gira la cabeza
#     despacio hacia ti
def tres(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(4, 4, [0.1, 2.0, 3.0, 4.6])
    cierra = ease(seg(t, fr[2] - 0.1, fr[2] + 0.5))
    gira = ease(seg(t, fr[3] - 0.2, fr[3] + 0.8))
    esc = dia()
    suelo_b(esc, calle=(-14.0, -8.0), z0=20, z1=-40); cielo_b(esc)
    info = casa_b(esc, 0.0, -2.0, 0.0, col=(236, 80, 150), tejado=(120, 30, 80), cortinas=(cierra, 0.0), sil=((), ()), farol=False)
    casa_b(esc, 9.0, -3.0, -0.2, col=COLS_CASA[5], tejado=TEJADOS[5], sil=((), ()))
    w = info["ventanas"][0]
    vecino_b(esc, w[0], -1.35, yaw=math.pi, av=dict(AV_VECINA, cara="censo"), pose=dict(mesa=1.3), cabeza_yaw=lerp(0.0, math.pi * 0.85, gira))
    sombra_b(esc, w[0], -1.35, ANG, largo=0.9)
    cam = Camara(ojo=(lerp(-3.4, -2.8, k), lerp(2.2, 2.0, k), lerp(4.6, 3.6, k)), mira=(w[0] + 0.2, 1.9, -1.6), fov=52)
    img = R(esc, cam, [ROJIZA((w[0], 2.3, 0.3), 0.6 * gira, 2.4)], sol=(30.0, 50.0, 60.0))
    return img, dict(grain=2, overlay=lambda im: numero_juego(im, 3, t, y=300), tint=((255, 0, 30), 0.07 * gira),
                     glitch=0.15 if abs(t - fr[3]) < 0.1 and fi % 2 == 0 else 0.0)

# 6 · tu salón, plano abierto desde el pasillo: mamá dormida en el sofá, tú de pie mirándola; zetas; reloj "3:00 PM"
def siesta(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(5, 2, [0.1, 1.6])
    modo_dia(True, sol=SOL_SALA)
    esc = escena_pueblo_b(amb=0.62, niebla=NIEBLA_DIA)
    L, inf = salon(esc, t)
    avatar_bloque(esc, TU, 1.4, -3.0, yaw=math.pi - 0.6, cabeza_inc=0.2)
    cam = Camara(ojo=(lerp(-2.3, -2.0, k), 2.3, -4.8), mira=(0.3, 1.2, -1.8), fov=66)
    img = R(esc, cam, L, sol=SOL_SALA, fuerza=0.65)
    q = proyectar(cam, inf["cabeza"])
    def ov(im):
        if q: im = zzz_juego(im, q[0] - 30, q[1] - 90, t, s=1.0)
        im = reloj_juego(im, "3:00 PM", t, p=seg(t, fr[1] - 0.2, fr[1] + 0.2), y=330)
        return im
    return img, dict(grain=2, overlay=ov)

# 7 · giro: detrás de ti, miras a la ventana: mamá sigue dormida en el sofá… y fuera, pegada al vidrio, otra mamá que golpea el cristal:
#     "¡Hijo, esa no soy yo!"
def giro(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(6, 3, [0.1, 1.7, 2.9])
    aparece = ease(seg(t, fr[1] - 0.7, fr[1] + 0.2))
    habla = seg(t, fr[2] - 0.1, fr[2] + 0.1)
    modo_dia(True, sol=SOL_SALA)
    esc = escena_pueblo_b(amb=0.62, niebla=NIEBLA_DIA)
    L, inf = salon(esc, t, fuera=fuera_mama(t, habla, x=lerp(3.4, 0.8, aparece)))
    cam = Camara(ojo=(lerp(0.6, 0.2, k), 2.2, -4.85), mira=(lerp(0.2, 0.15, k), 1.6, 0.0), fov=lerp(66, 58, k))
    img = R(esc, cam, L + [ROJIZA((0.8, 2.0, 1.8), 0.3 + 0.5 * habla, 2.6), CALIDA((0.8, 2.0, -0.6), 0.6, 1.8)], sol=SOL_SALA, fuerza=0.65)
    q = proyectar(cam, inf["cabeza"])
    def ov(im):
        if q: im = zzz_juego(im, q[0] - 20, q[1] - 80, t, s=0.9)
        return im
    return img, dict(grain=2, overlay=ov, tint=((255, 0, 30), 0.04 * habla))

# 8 · por qué: la cortina se cierra y mamá desaparece tras la tela roja; el salón se queda en penumbra; la cámara se acerca a la del sofá…
#     que abre los ojos (brillan) y levanta la cabeza, sonriendo demasiado
def razon(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(7, 3, [0.1, 2.4, 3.6])
    cierra = ease(seg(t, fr[0] + 0.3, fr[0] + 1.3))
    ojos = t > fr[2] + 0.3
    levanta = ease(seg(t, fr[2] + 0.3, fr[2] + 0.9))
    modo_dia(True, sol=SOL_SALA)
    esc = escena_pueblo_b(amb=lerp(0.62, 0.4, cierra), niebla=NIEBLA_DIA)
    L, inf = salon(esc, t, cortina=3.0 * cierra, fuera=fuera_mama(t, 1.0 - cierra) if cierra < 0.9 else (), luz=lerp(0.7, 0.25, cierra),
                   mama=AV_MAMA_OJOS if ojos else AV_MAMA_DORMIDA, cabeza_inc=lerp(0.38, -0.12, levanta), cabeza_yaw=lerp(0.25, 0.0, levanta))
    acerca = ease(seg(t, fr[1], D))
    cam = Camara(ojo=(lerp(0.0, -0.8, acerca), lerp(2.0, 1.75, acerca), lerp(-4.85, -3.6, acerca)), mira=(lerp(0.15, MAMA_X, acerca), lerp(1.6, 1.8, acerca), 0.0), fov=lerp(62, 50, acerca))
    img = R(esc, cam, L + [ROJIZA((MAMA_X, 1.9, -2.6), 0.9 * levanta, 2.4)], sol=SOL_SALA, fuerza=lerp(0.65, 0.3, cierra))
    tn = fr[2] + 0.3
    return img, dict(grain=3, tint=((255, 0, 30), 0.03 + 0.12 * levanta), flash=((255, 255, 255), 0.35) if abs(t - tn) < 0.06 else None,
                     glitch=0.25 if abs(t - tn) < 0.15 and fi % 2 == 0 else 0.0)

# 9 · cierre: tu casa por fuera al atardecer, con la cortina roja cerrada; por la rendija, dos ojos que brillan. Encima, la tarjeta
def final(t, D, fi):
    esc = dia(sol=(-30, 14, -70), tarde=True)
    suelo_b(esc, calle=(-3.0, 3.0), z0=20, z1=-40); cielo_b(esc)
    casa_b(esc, 0.0, -3.0, 0.0, col=(50, 160, 230), tejado=(40, 60, 160), cortinas=(1.0, 0.6), sil=((), ((0.0, "alto"),)))
    casa_b(esc, -8.0, -4.0, 0.25, col=COLS_CASA[2], tejado=TEJADOS[2], sil=((), ()))
    casa_b(esc, 8.0, -4.0, -0.25, col=COLS_CASA[4], tejado=TEJADOS[4], sil=((), ()))
    cam = Camara(ojo=(0.8, 3.2 - t * 0.1, 9.5), mira=(0.0, 1.8, -3.0), fov=56)
    img = R(esc, cam, [ROJIZA((1.5, 2.0, -2.0), 0.6, 2.5)], CIELO_TARDE, sol=(-30, 14, -70), col=(255, 190, 140), fuerza=0.8)
    return img, dict(grain=2, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, dos=dos, amarilla=amarilla, tres=tres, siesta=siesta, giro=giro, razon=razon, final=final)
PAUSA = dict(arranque=0.1, uno=0.12, dos=0.12, amarilla=0.12, tres=0.12, siesta=0.12, giro=0.25, razon=0.35, final=1.2)
