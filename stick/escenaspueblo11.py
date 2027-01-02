"""EN ESTE PUEBLO… 11 — Los espejos tapados (02/01/2027). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques al atardecer (dato del 28/12: colores saturados, nada de calles oscuras): tu hermana delante del espejo
destapado y su reflejo pegado al vidrio, mirándote; la calle al atardecer con los vecinos llevando sábanas a casa; una sábana que se cae sola
junto a un vecino dormido (su reflejo gira la cabeza); la casa verde, con la familia-reflejo fuera y la de verdad atrapada en el espejo; una
vecina que tapa el espejo con los ojos cerrados; la sábana del cuarto de tu hermana que se cae; su reflejo que golpea el vidrio ("¡Tápalo,
rápido!")… y la hermana de fuera, que se gira cuando lo tapas.
Piezas nuevas en bloques3d.py (sección ESPEJOS DE BLOQUES). Formato: pueblo.md (datos del 28/12). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _bx, _osc

AMENAZA = ("SI SU REFLEJO SE MUEVE", "NO LO MIRES")               # + "EN ESTE PUEBLO…" arriba
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
CALIDA = lambda pos, f=1.0, alc=3.0: Luz(pos, (255, 214, 160), alc, fuerza=f)
VD = 0.12                                                          # VOZ_DELAY de render.py
SOL_T = (-30.0, 14.0, -70.0)                                       # sol del atardecer (calle)
SOL_IN = (30.0, 20.0, -60.0)                                       # luz de la tarde que entra en los cuartos
HER = AV_HERMANA_NORMAL
TU = dict(AV_TU)

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo11", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def _fr(i, n, defecto):
    f = _frases(i) or []
    return f if len(f) >= n else defecto

def tarde(amb=0.62):
    modo_dia(True, sol=SOL_T, cerros=(200, 110, 90))
    return escena_pueblo_b(amb=amb, niebla=NIEBLA_TARDE)

def cuarto(amb=0.5):
    modo_dia(True, sol=SOL_T, cerros=(200, 110, 90))
    return escena_pueblo_b(amb=amb, niebla=((255, 200, 170), 30.0, 90.0))

def R(esc, cam, L, cielo=CIELO_TARDE, sol=SOL_IN, fuerza=0.35, col=(255, 200, 150)):
    return render_bloques(esc, cam, luces_dia(L, sol, col, fuerza), cielo)

def pegada(t, golpea=0.0):
    """pose del reflejo pegado al vidrio, con las manos en el cristal (golpea 0-1: golpes)"""
    return dict(mesa=1.35 + 0.15 * golpea * math.sin(t * 17))

# 1 · fotograma 0: el cuarto de tu hermana al atardecer. Ella delante, grande e iluminada, tranquila, mirándote; detrás, el espejo destapado
#     (la sábana en el suelo)… y su reflejo NO le da la espalda: está pegado al vidrio, mirándote, con cara de miedo (luz roja detrás)
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = cuarto(0.5)
    gente = [dict(av=HER, x=0.3, z=-3.05, yaw=math.pi - 0.05, alto=0.8, cabeza_yaw=-0.1 + 0.03 * math.sin(t * 1.4),
                  refl=dict(av=AV_HERMANA_MIEDO, x=-0.5, z=0.85, yaw=math.pi, pose=pegada(t, 0.35), cabeza_yaw=0.0, cabeza_inc=-0.05))]
    L, info = cuarto_espejo_b(esc, tela=0.0, gente=gente, t=t, col_pared=(236, 90, 150), muebles=(("cama", 2.2, -3.4, (90, 200, 230)), ("lampara", -2.7, -4.3)))
    cam = Camara(ojo=(0.12, 1.95, lerp(-4.85, -4.75, k)), mira=(-0.02, 1.72, 0.0), fov=lerp(55, 53, k))
    img = R(esc, cam, L + [ROJIZA((-0.62, 2.0, 1.6), 0.9, 2.2), CALIDA((0.34, 2.2, -4.4), 0.55, 1.8)])
    img = brillo_espejo(img, cam, t=t, a=0.12)
    p = 1.0 - seg(t, D - 0.6, D)
    return img, dict(grain=2, overlay=lambda im: rotulo_pueblo_b(im, AMENAZA, t, p=p, y=200), tint=((255, 0, 30), 0.03))

# 2 · bloque 1: la calle al atardecer; en cada puerta, un vecino con una sábana blanca doblada en los brazos. Reloj del juego "7:00 PM"
def uno(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(1, 2, [0.1, 0.9])
    esc = tarde()
    L, info = calle_b(esc, t=t, siluetas=False)
    for j, (x, z, yaw) in enumerate(((-2.6, -3.0, 0.9), (2.6, -7.0, -0.9), (-2.6, -12.0, 0.9), (2.6, -17.0, -0.9), (-2.4, 3.0, 1.2))):
        con_sabana(esc, dict(VECINOS[j % len(VECINOS)], cara="normal"), x, z, yaw=yaw)
    cam = Camara(ojo=(0.0, lerp(3.4, 2.8, k), lerp(12.0, 8.0, k)), mira=(0.0, 1.5, -14.0), fov=52)
    img = R(esc, cam, L, sol=SOL_T, fuerza=0.8, col=(255, 190, 140))
    def ov(im):
        im = numero_juego(im, 1, t, y=300)
        im = reloj_juego(im, "7:00 PM", t, p=seg(t, fr[1] - 0.1, fr[1] + 0.3), y=520, col=(255, 190, 90))
        return im
    return img, dict(grain=2, overlay=ov)

# 3 · bloque 2: el cuarto morado de un vecino; él duerme en la silla junto al espejo. La sábana se desliza sola y cae… y su reflejo gira la
#     cabeza hacia ti (ojos que brillan) mientras él sigue dormido
def dos(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(2, 3, [0.1, 1.0, 3.3])
    cae = ease(seg(t, fr[1], fr[1] + 1.2))
    gira = ease(seg(t, fr[2] - 0.2, fr[2] + 0.5))
    esc = cuarto(0.5)
    v = dict(VECINOS[1], cara="dormida")
    gente = [dict(av=v, x=-0.95, z=-1.2, yaw=math.pi + 0.5, y=SENT_Y, pose=dict(sentado=1), cabeza_inc=0.3,
                  refl=dict(av=dict(VECINOS[1], cara="censo"), cabeza_inc=lerp(0.3, -0.05, gira), cabeza_yaw=lerp(0.0, -2.64, gira)))]
    silla_b(esc, -0.95, -1.2, math.pi + 0.5)
    silla_b(esc, -0.95, 1.2, -0.5)
    L, info = cuarto_espejo_b(esc, tela=1.0 - cae, gente=gente, t=t, col_pared=(140, 80, 220), col_suelo=(120, 80, 60),
                              muebles=(("lampara", -2.7, -4.3), ("cuadro", -1.8, 2.0, (255, 200, 80))), ven_tarde=False)
    cam = Camara(ojo=(lerp(0.5, 0.4, k), 1.9, lerp(-4.8, -4.5, k)), mira=(-0.4, 1.5, 0.0), fov=62)
    img = R(esc, cam, L + [ROJIZA((-0.95, 2.2, 2.0), 0.7 * gira, 2.4)])
    img = brillo_espejo(img, cam, t=t, a=0.1 * cae)
    qr = proyectar(cam, info[0][1]) if info[0][1] else None
    def ov(im):
        if gira > 0.3 and qr: im = flecha_juego(im, qr[0], qr[1] - 60, "¿REFLEJO?", t, p=gira)
        return numero_juego(im, 2, t)
    return img, dict(grain=2, overlay=ov, tint=((255, 0, 30), 0.06 * gira))

# 4 · la casa verde: la familia de pie delante del espejo, mirándote, con los ojos que brillan y sonrisa ancha; dentro del espejo, la familia
#     de verdad, pegada al vidrio con cara de miedo
def verde(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(3, 3, [0.1, 1.9, 3.8])
    rev = ease(seg(t, fr[1] - 0.1, fr[1] + 0.4))
    esc = cuarto(0.5)
    fam = [(dict(VECINOS[0]), -1.15, 1.0), (dict(VECINOS[3]), 1.15, 1.0), (dict(AV_HERMANA, torso=(60, 200, 120), gorra=(255, 200, 40)), 0.0, 0.78)]
    gente = []
    for av, x, alto in fam:
        fuera = dict(av, cara="normal" if rev < 0.5 else "censo")
        gente.append(dict(av=fuera, x=x * 0.95, z=-2.4, yaw=math.pi, alto=alto, refl=False))
        gente.append(dict(av=dict(av, cara="miedo"), x=x * 0.42, z=0.85, yaw=math.pi, alto=alto, solo=True, pose=pegada(t + x, rev)))
    L, info = cuarto_espejo_b(esc, esp=(-1.2, 1.2, 0.2, 2.8), tela=0.0, gente=gente, t=t, col_pared=(80, 200, 90), col_suelo=(160, 100, 56),
                              muebles=(("lampara", -2.7, -4.3), ("cuadro", 1.9, 2.0, (255, 120, 60))))
    cam = Camara(ojo=(lerp(0.3, 0.0, k), 2.6, -4.85), mira=(0.0, 1.45, 0.0), fov=lerp(64, 60, k))
    img = R(esc, cam, L + [ROJIZA((0.0, 1.8, 1.6), 0.9 * rev, 2.6)])
    img = brillo_espejo(img, cam, esp=(-1.2, 1.2, 0.2, 2.8), t=t, a=0.1)
    return img, dict(grain=2, tint=((255, 0, 30), 0.07 * rev), flash=((255, 255, 255), 0.25) if abs(t - fr[1]) < 0.06 else None)

# 5 · bloque 3: el cuarto naranja de una vecina: ella levanta la sábana y tapa el espejo con los ojos cerrados, de lado; su reflejo la mira
#     (ojos que brillan) hasta que la tela lo cubre
def tres(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(4, 4, [0.1, 0.9, 3.2, 4.1])
    tapa = ease(seg(t, fr[2] - 0.2, fr[2] + 0.9))
    esc = cuarto(0.5)
    gente = [dict(av=dict(AV_VECINA, cara="dormida"), x=-1.25, z=-0.75, yaw=math.pi / 2 + 0.2, pose=dict(brazo=0.55 + 0.35 * tapa),
                  refl=dict(av=dict(AV_VECINA, cara="censo"), x=-0.35, z=0.7, yaw=math.pi, pose=dict(), cabeza_yaw=-0.35))]
    L, info = cuarto_espejo_b(esc, tela=lerp(0.05, 1.0, tapa), gente=gente, t=t, col_pared=(250, 140, 40), col_suelo=(130, 80, 50),
                              muebles=(("lampara", 2.7, -4.3), ("cuadro", -2.0, 2.0, (60, 160, 255))))
    cam = Camara(ojo=(lerp(2.6, 2.2, k), 1.9, lerp(-3.8, -3.4, k)), mira=(-0.3, 1.6, 0.0), fov=56)
    img = R(esc, cam, L + [ROJIZA((-0.35, 2.0, 1.8), 0.7 * (1 - tapa), 2.4)])
    img = brillo_espejo(img, cam, t=t, a=0.12 * (1 - tapa))
    return img, dict(grain=2, overlay=lambda im: numero_juego(im, 3, t, y=300), tint=((255, 0, 30), 0.05 * (1 - tapa)),
                     glitch=0.15 if abs(t - fr[2]) < 0.1 and fi % 2 == 0 else 0.0)

# 6 · el cuarto rosa de tu hermana, plano abierto desde la puerta (tú de espaldas en primer plano): ella de pie frente al espejo tapado…
#     y la sábana se desliza sola hasta el suelo
def tarde_(t, D, fi):
    k = ease(min(1, t / D))
    cae = ease(seg(t, 1.2, 2.6))
    esc = cuarto(0.5)
    gente = [dict(av=HER, x=0.1, z=-1.4, yaw=0.0, cabeza_inc=0.05, alto=0.8)]
    L, info = cuarto_espejo_b(esc, tela=1.0 - cae, gente=gente, t=t, col_pared=(236, 90, 150), muebles=(("cama", 2.2, -3.4, (90, 200, 230)), ("lampara", -2.7, -4.3)))
    cam = Camara(ojo=(lerp(0.6, 0.3, k), 2.4, -4.85), mira=(0.0, 1.4, 0.0), fov=lerp(66, 62, k))
    img = R(esc, cam, L)
    img = brillo_espejo(img, cam, t=t, a=0.1 * cae)
    return img, dict(grain=2)

# 7 · giro: de espaldas a ti, tu hermana frente al espejo; su reflejo, de cara, pega las manos al vidrio y golpea: "¡Tápalo, rápido!"
def giro(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(6, 4, [0.1, 1.6, 3.1, 4.6])
    golpea = seg(t, fr[2] - 0.1, fr[2] + 0.2)
    grita = seg(t, fr[3] - 0.1, fr[3] + 0.1)
    esc = cuarto(0.5)
    refl = dict(av=AV_HERMANA_MIEDO if t > fr[1] else HER, pose=pegada(t, golpea) if t > fr[2] - 0.3 else None, z=lerp(1.3, 0.75, ease(seg(t, fr[1], fr[2]))),
                x=lerp(0.45, -0.35, ease(seg(t, fr[1] - 0.4, fr[1] + 0.4))), yaw=lerp(0.0, math.pi, ease(seg(t, fr[1] - 0.4, fr[1] + 0.2))))
    gente = [dict(av=HER, x=0.45, z=-1.3, yaw=0.0, alto=0.8, refl=refl)]
    L, info = cuarto_espejo_b(esc, tela=0.0, gente=gente, t=t, col_pared=(236, 90, 150), muebles=(("cama", 2.2, -3.4, (90, 200, 230)), ("lampara", -2.7, -4.3)))
    cam = Camara(ojo=(lerp(0.3, 0.0, k), 2.3, lerp(-4.7, -4.3, k)), mira=(0.0, 1.5, 0.0), fov=lerp(58, 54, k))
    img = R(esc, cam, L + [ROJIZA((-0.35, 2.0, 2.0), 0.3 + 0.6 * grita, 2.6)])
    img = brillo_espejo(img, cam, t=t, a=0.12)
    return img, dict(grain=2, tint=((255, 0, 30), 0.03 + 0.05 * grita), shake=4 * golpea if golpea < 1 else 0)

# 8 · por qué: la sábana sube y tapa el espejo (el reflejo sigue golpeando detrás de la tela); la cámara se acerca a tu hermana… que gira la
#     cabeza hacia ti: ojos que brillan y sonrisa ancha
def razon(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(7, 3, [0.1, 2.6, 4.4])
    tapa = ease(seg(t, fr[0] + 0.3, fr[0] + 1.5))
    tn = fr[2] + 0.2
    gira = ease(seg(t, tn, tn + 0.6))
    esc = cuarto(lerp(0.62, 0.45, tapa))
    gente = [dict(av=AV_HERMANA_OTRA if t > tn else HER, x=0.45, z=-1.3, yaw=lerp(0.0, math.pi - 0.1, gira), cabeza_yaw=0.0, alto=0.8,
                  refl=dict(av=AV_HERMANA_MIEDO, pose=pegada(t, 1.0), x=-0.35, z=0.75, yaw=math.pi, cabeza_yaw=0.0))]
    L, info = cuarto_espejo_b(esc, tela=tapa, gente=gente, t=t, luz=lerp(1.0, 0.5, tapa), col_pared=(236, 90, 150),
                              muebles=(("cama", 2.2, -3.4, (90, 200, 230)), ("lampara", -2.7, -4.3)))
    acerca = ease(seg(t, fr[1], D))
    cam = Camara(ojo=(lerp(0.0, 0.35, acerca), lerp(2.3, 1.75, acerca), lerp(-4.3, -3.6, acerca)), mira=(lerp(0.0, 0.45, acerca), lerp(1.5, 1.6, acerca), lerp(0.0, -1.3, acerca)),
                 fov=lerp(54, 34, acerca))
    img = R(esc, cam, L + [ROJIZA((0.45, 1.8, -2.4), 0.9 * gira, 2.4)], fuerza=lerp(0.55, 0.35, tapa))
    return img, dict(grain=3, tint=((255, 0, 30), 0.03 + 0.12 * gira), flash=((255, 255, 255), 0.35) if abs(t - tn) < 0.06 else None,
                     glitch=0.25 if abs(t - tn) < 0.15 and fi % 2 == 0 else 0.0, shake=3 * seg(t, fr[0], fr[2]) * (1 - gira))

# 9 · cierre: tu casa por fuera al atardecer; en la ventana de arriba, una silueta con ojos que brillan. Encima, la tarjeta
def final(t, D, fi):
    esc = tarde()
    suelo_b(esc, calle=(-3.0, 3.0), z0=20, z1=-40); cielo_b(esc)
    casa_b(esc, 0.0, -3.0, 0.0, col=(236, 90, 150), tejado=(120, 30, 80), cortinas=(0.0, 0.0), sil=((), ((0.0, "alto"),)))
    casa_b(esc, -8.0, -4.0, 0.25, col=COLS_CASA[3], tejado=TEJADOS[3], sil=((), ()))
    casa_b(esc, 8.0, -4.0, -0.25, col=COLS_CASA[1], tejado=TEJADOS[1], sil=((), ()))
    cam = Camara(ojo=(0.8, 3.2 - t * 0.1, 9.5), mira=(0.0, 1.8, -3.0), fov=56)
    img = R(esc, cam, [ROJIZA((1.5, 2.0, -2.0), 0.6, 2.5)], sol=SOL_T, col=(255, 190, 140), fuerza=0.8)
    return img, dict(grain=2, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, dos=dos, verde=verde, tres=tres, tarde=tarde_, giro=giro, razon=razon, final=final)
PAUSA = dict(arranque=0.1, uno=0.12, dos=0.12, verde=0.12, tres=0.12, tarde=0.12, giro=0.25, razon=0.35, final=1.2)
