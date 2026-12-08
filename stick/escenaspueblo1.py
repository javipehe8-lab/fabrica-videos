"""EN ESTE PUEBLO… 1 — Las cortinas abiertas. Rehecho el 8/12/2026 en estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques de noche: casas de colores con ventanas iluminadas, vecinos-avatar que miran con ojos que brillan.
Piezas en bloques3d.py (sección PUEBLO DE BLOQUES). Formato: pueblo.md. LÍMITES: bloques.md."""
import math
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _panel, _bx, _osc

AMENAZA = ("TODAS ABIERTAS.", "MENOS UNA.")
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
COL_PLACA = (255, 230, 120)
NOMBRES = ["vecino_07", "vecina_13", "vecino_22", "vecina_31", "vecino_48", "vecina_56", "vecino_64", "vecina_71", "vecino_89"]

def R(esc, cam, L):
    return render_bloques(esc, cam, L, CIELO_PUEBLO)

def _num(n, t, extra=None):
    def ov(im):
        im = numero_juego(im, n, t)
        return extra(im) if extra else im
    return ov

def _chat(img, msgs, t, y=1060, p=1.0):
    return chat_juego(img, msgs, y=y, w=1000, size=42, t=t, p=p)

# 1 · fotograma 0: la calle de bloques; todas las ventanas abiertas con alguien mirando… menos una casa, y los vecinos plantados delante
CERRADA0 = 10
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.4)
    L, info = calle_b(esc, t=t, casas={CERRADA0: dict(cortinas=(1.0, 1.0), sil=((), ()), col=(230, 196, 50))})
    zc = CASAS_Zb[0]
    ojo = (lerp(-2.6, -2.2, k), lerp(5.2, 4.8, k), lerp(15.5, 14.5, k))
    vec = [(1.9, zc + 3.0, 0), (2.4, zc + 0.1, 1), (1.6, zc - 2.6, 3), (0.6, zc + 1.4, 4), (0.8, zc - 1.2, 5)]
    for (x, z, kk) in vec:                               # miran la casa cerrada… con la cabeza girada del todo hacia ti
        cy = math.atan2(ojo[0] - x, ojo[2] - z) - math.pi / 2
        vecino_b(esc, x, z, math.pi / 2, kk, cabeza_yaw=cy)
    cam = Camara(ojo=ojo, mira=(3.0, 1.0, zc - 1.0), fov=lerp(60, 56, k))
    img = R(esc, cam, L + [ROJIZA((1.0, 2.6, zc + 1.0), 0.8, 5.0)])
    for i, (x, z, kk) in enumerate(vec): img = placa(img, cam, (x, 2.8, z), NOMBRES[i], COL_PLACA, minimo=30)
    p = 1.0 - seg(t, D - 0.6, D)
    def ov(im):
        im = rotulo_pueblo_b(im, AMENAZA, t, p=p, y=300)
        return _chat(im, [("vecina_13", tr("¿por qué las cerraste?"), (255, 120, 170), 1.0)], t, y=1290, p=p) if p > 0 else im
    return img, dict(grain=3, tint=((255, 0, 40), 0.06), overlay=ov)

# 2 · llegas con tu maleta a tu casa azul; la vecina te para en la puerta
def llegas(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    L, info = calle_b(esc, t=t, casas={2: dict(col=(50, 160, 230), sil=((), ()), luz=0.3)})
    c = D * 0.55; w = seg(t, 0, c)
    tz = lerp(-1.5, -5.6, ease(w))
    yaw = math.pi if w < 1 else -math.pi / 2 + 0.3
    avatar_bloque(esc, AV_TU, -2.3, tz, 0.0, yaw=yaw, pose=dict(paso=t * 1.6) if w < 1 else {})
    _bx(esc, cadena(mover(-2.3, 0, tz), rot_y(yaw)), 0.48, 0.1, -0.2, 0.75, 0.75, 0.25, (200, 60, 50))          # maleta
    ap = ease(seg(t, c * 0.5, c))
    vecino_b(esc, lerp(-1.0, -1.2, ap), lerp(-9.0, -7.0, ap), 0.6, av=AV_VECINA, alto=0.9)
    cam = Camara(ojo=(lerp(2.6, 2.0, k), 2.4, lerp(0.5, -1.5, k)), mira=(-2.0, 1.4, -6.8), fov=58)
    img = R(esc, cam, L + [Luz((-1.0, 2.6, -6.0), (255, 190, 110), 5.0, fuerza=0.7)])
    img = placa(img, cam, (-2.3, 2.75, tz), tr("TÚ"), NARANJA)
    img = placa(img, cam, (lerp(-1.0, -1.2, ap), 2.5, lerp(-9.0, -7.0, ap)), "vecina_88", (255, 120, 170))
    llega = seg(t, 0.1, 0.4) * (1 - seg(t, 2.2, 2.6))
    def ov(im):
        im = toast(im, tr("Llegaste a: EL PUEBLO"), p=llega, y=300, col=(255, 214, 0), icono="!")
        if t > D * 0.62: im = _chat(im, [("vecina_88", tr("nunca las cierres"), (255, 120, 170), seg(t, D * 0.62, D * 0.72))], t)
        return im
    return img, dict(grain=3, overlay=ov)

# 3 · bloque 1: desde tu salón, los vecinos pasan… y se paran a mirar dentro
def uno(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    a1 = seg(t, 0.4, D * 0.45); a2 = seg(t, D * 0.35, D * 0.8)
    v1x = lerp(-5.0, -0.45, ease_out(a1)); v2x = lerp(5.5, 0.55, ease_out(a2))
    fuera = [(v1x, 1.4, math.pi if a1 >= 1 else math.pi / 2, dict(k=0, pose=dict(paso=t * 1.6) if a1 < 1 else None)),
             (v2x, 1.8, math.pi if a2 >= 1 else -math.pi / 2, dict(k=1, alto=1.05, pose=dict(paso=t * 1.6) if a2 < 1 else None))]
    L = sala_b(esc, cortina=0.0, fuera=fuera, t=t)
    avatar_bloque(esc, AV_TU, -1.3, -3.0, 0.0, yaw=0.15)
    cam = Camara(ojo=(lerp(1.0, 0.6, k), 2.6, lerp(-4.7, -4.3, k)), mira=(-0.2, 1.6, 1.5), fov=60)
    img = R(esc, cam, L)
    return img, dict(grain=3, overlay=_num(1, t))

# 4 · bloque 2: Nochebuena: velas en todas las ventanas; los vecinos van con velas a la iglesia y suena la campana
def dos(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    casas = {i: dict(velas=(1 + (i * 7) % 3, 1 + (i * 5) % 3)) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas, campana=0.4 * math.sin(t * 2.4))
    for j in range(8):
        vz = -4.0 - j * 1.5 - t * 0.7
        _, lv = vecino_b(esc, (-0.8 if j % 2 else 0.8), vz, math.pi, k=j, vela=True, t=t + j, pose=dict(paso=t * 1.2 + j * 0.3, brazo=0.42))
        if j < 4 and lv: L.append(lv)
    cam = Camara(ojo=(0.8, lerp(8.0, 5.5, k), lerp(9.0, 4.0, k)), mira=(0.0, lerp(3.0, 4.5, k), -36.0), fov=58)
    img = R(esc, cam, L)
    return img, dict(grain=3, overlay=_num(2, t))

# 5 · una ventana: tres velas, dos personas… y una tercera silueta, más alta, aparece detrás
def velas(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    alta = seg(t, D * 0.5, D * 0.56)
    sil1 = [(-0.3, "v"), (0.3, "v")] + ([(0.0, "alto")] if alta > 0 else [])
    L, info = calle_b(esc, t=t, casas={12: dict(velas=(0, 3), sil=((), sil1), col=(160, 90, 230))}, faroles=(2,))
    w = info[12]["ventanas"][1]
    cam = Camara(ojo=(lerp(-0.6, 0.6, k), 1.9, w[2] + 0.2), mira=(w[0], 1.85, w[2]), fov=lerp(50, 42, k))
    img = R(esc, cam, L + [Luz((w[0] - 1.2, 1.6, w[2]), (255, 170, 90), 3.0, fuerza=0.6)])
    return img, dict(grain=4, flash=((255, 255, 255), 0.35) if abs(t - D * 0.52) < 0.05 else None, tint=((255, 0, 30), 0.08 * alta))

# 6 · bloque 3: el pueblo entero en la calle, frente a una casa con las cortinas cerradas
CERRADA = 4
def tres(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.38)
    L, info = calle_b(esc, t=t, casas={CERRADA: dict(cortinas=(1.0, 1.0), sil=((), ()), luz=0.8)}, faroles=(3, 4))
    z0 = CASAS_Zb[CERRADA]; n = 0; j0 = 0
    for fila, (xx, nfil) in enumerate(((-1.6, 5), (-0.2, 5), (1.2, 4))):
        for j in range(nfil):
            zz = z0 - 2.6 + j * 1.3 + (0.5 if fila % 2 else 0.0)
            _, lv = vecino_b(esc, xx + 0.2 * math.sin(j * 2.3), zz, -math.pi / 2 + 0.2 * math.sin(j + fila), k=j + fila * 2, vela=(j + fila) % 3 == 0,
                             t=t + j, alto=0.92 + 0.05 * ((j + fila) % 3))
            if lv and n < 3: L.append(lv); n += 1
    cam = Camara(ojo=(lerp(3.2, 2.8, k), lerp(6.8, 6.0, k), lerp(z0 + 12.5, z0 + 10.5, k)), mira=(-3.6, 1.2, z0 - 0.6), fov=56)
    img = R(esc, cam, L)
    return img, dict(grain=3, overlay=_num(3, t))

# 7 · la familia que las cerró: tres avatares grises sentados a la mesa, quietos, cubiertos de polvo (once años)
def familia(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.3)
    L = sala_b(esc, cortina=0.0, luz=0.25, muebles=False, t=t, col_fachada=(236, 80, 120), col_dentro=(150, 140, 150))
    I = np.eye(4)
    for (fx, kk) in ((-1.0, 0), (0.0, 1), (1.0, 2)):                       # sentados: medio cuerpo por debajo de la mesa
        avatar_bloque(esc, AV_FAMILIA[kk], fx, -2.9, -0.55, yaw=0.0, alto=0.95 if kk != 2 else 0.8)
        _bx(esc, I, fx - 0.2, 0.86, -2.15, fx + 0.2, 0.9, -1.85, (220, 216, 210), sesgo=0.1)          # platos
    _bx(esc, I, -1.7, 0, -2.4, 1.7, 0.82, -1.6, (100, 70, 50))
    _bx(esc, I, -1.75, 0.8, -2.45, 1.75, 0.86, -1.55, (170, 166, 160), sesgo=0.05)                     # mantel con polvo
    for i in range(6): _bx(esc, I, -3.3 + i * 0.1, 2.6 - i * 0.12, -4.7, -3.25 + i * 0.1, 2.65 - i * 0.12, -4.6, (200, 200, 210), sesgo=0.1)  # telaraña de bloques
    cam = Camara(ojo=(0.05, lerp(1.9, 1.75, k), lerp(3.6, 2.4, k)), mira=(0.0, 1.25, -2.9), fov=lerp(54, 50, k))
    img = R(esc, cam, L + [Luz((0.0, 2.6, -1.2), (170, 190, 255), 5.0, fuerza=0.7)])
    def ov(im):
        if t < D * 0.45: return im
        d = ImageDraw.Draw(im); q = ease_back(seg(t, D * 0.45, D * 0.6))
        im = _panel(im, (540 - 300 * q, 300, 540 + 300 * q, 420), 30, fill=(14, 10, 34, 220), outline=(255, 255, 255, 120), width=4)
        ImageDraw.Draw(im).text((540, 360), tr("AUSENTES: 11 AÑOS"), font=fj(int(50 * q) + 1), fill=(255, 90, 110), anchor="mm")
        return im
    return img, dict(grain=5, overlay=ov)

# 8 · bloque 4: frente a frente con un vecino, a través del vidrio (por encima de tu hombro)
def cuatro(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    L = sala_b(esc, cortina=0.0, fuera=[(0.2, 0.8, math.pi, dict(k=3))], t=t)
    avatar_bloque(esc, AV_TU, -0.75, -1.3, 0.0, yaw=0.1)
    cam = Camara(ojo=(lerp(0.7, 0.5, k), 2.75, lerp(-4.8, -4.0, k)), mira=(0.0, 1.9, 1.0), fov=lerp(52, 44, k))
    img = R(esc, cam, L + [Luz((0.1, 2.0, 2.2), (200, 200, 255), 2.5, fuerza=0.5)])
    return img, dict(grain=3, overlay=_num(4, t))

# 9 · contraplano desde fuera: el vecino no te mira a ti… detrás de ti, en el salón, hay algo altísimo
def detras(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    ap = ease(seg(t, D * 0.2, D * 0.55))
    luz = 1.0 if (fi % 11) or ap < 0.5 else 0.4
    L = sala_b(esc, cortina=0.0, fuera=[(1.0, 1.0, math.pi + 0.3, dict(k=3))], t=t, luz=luz * 0.7)
    avatar_bloque(esc, dict(AV_TU, cara="miedo"), -0.35, -1.2, 0.0, yaw=0.0)
    habitante_b(esc, lerp(2.0, 0.6, ap), lerp(-4.4, -2.6, ap), yaw=-0.1, alto=1.1, inclina=0.3 * ap)
    cam = Camara(ojo=(lerp(-1.3, -1.0, k), 2.4, lerp(4.4, 3.4, k)), mira=(0.0, 1.9, -2.0), fov=lerp(48, 40, k))
    img = R(esc, cam, L + [ROJIZA((0.6, 2.6, -1.8), 0.8 * ap, 4.0)])
    return img, dict(grain=5, tint=((255, 0, 30), 0.12 * ap), flash=((255, 255, 255), 0.4) if abs(t - D * 0.55) < 0.05 else None,
                     glitch=0.3 if abs(t - D * 0.55) < 0.12 and fi % 2 == 0 else 0.0)

# 10 · giro: la plaza del pozo desde arriba; en cada ventana, detrás de cada vecino, una silueta más alta
def giro(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    L = plaza_b(esc, t=t, sil_alto=True)
    o0, m0 = np.array((-6.9, 1.95, -1.0)), np.array((-9.5, 1.85, -1.0))      # empieza pegado a una ventana… y se aleja hasta ver toda la plaza
    o1, m1 = np.array((3.0, 8.5, 13.0)), np.array((0.0, 1.5, -3.0))
    cam = Camara(ojo=tuple(o0 + (o1 - o0) * k), mira=tuple(m0 + (m1 - m0) * k), fov=lerp(42, 62, k))
    img = R(esc, cam, L)
    return img, dict(grain=4, tint=((255, 0, 30), 0.06))

# 11 · tu ventana desde fuera: dos velas… y tú vives solo
def tuvela(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b()
    L = sala_b(esc, cortina=0.0, velas=2, t=t, luz=0.7)
    avatar_bloque(esc, AV_TU, 0.0, -3.0, 0.0, yaw=0.0)
    cam = Camara(ojo=(lerp(0.4, 0.15, k), lerp(1.9, 1.8, k), lerp(3.6, 2.4, k)), mira=(0.0, 1.5, -1.5), fov=lerp(54, 46, k))
    img = R(esc, cam, L)
    def ov(im):
        q = ease_back(seg(t, D * 0.3, D * 0.45))
        if q <= 0: return im
        im = _panel(im, (540 - 330 * q, 300, 540 + 330 * q, 430), 30, fill=(14, 10, 34, 220), outline=(255, 255, 255, 120), width=4)
        ImageDraw.Draw(im).text((540, 365), tr("JUGADORES EN TU CASA: 2"), font=fj(int(46 * q) + 1), fill=(255, 90, 110), anchor="mm")
        return im
    return img, dict(grain=4, overlay=ov, tint=((255, 0, 30), 0.06 * seg(t, D * 0.4, D)))

# 12 · todo el pueblo frente a tu casa… y la cortina se cierra sola por dentro
def cortina(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.38)
    c = ease(seg(t, D * 0.6, D * 0.84))
    fuera = []
    for j in range(10):
        fx = -3.0 + (j % 5) * 1.5 + (0.7 if j >= 5 else 0)
        fz = 3.0 + (1.7 if j >= 5 else 0.0) + 0.2 * math.sin(j * 1.7)
        fuera.append((fx, fz, math.pi + 0.15 * math.sin(j * 2.1), dict(k=j, vela=j % 3 == 1, alto=0.92 + 0.05 * (j % 3))))
    L = sala_b(esc, cortina=c, velas=2, fuera=fuera, t=t, luz=0.8)
    cam = Camara(ojo=(lerp(1.2, 0.7, k), lerp(6.8, 6.0, k), lerp(12.5, 10.5, k)), mira=(0.0, 1.4, 0.0), fov=52)
    img = R(esc, cam, L + [Luz((0.0, 2.4, 4.0), (255, 190, 110), 5.0, fuerza=0.5)])
    img = negro_b(img, seg(t, D * 0.93, D))
    return img, dict(grain=4, tint=((255, 0, 30), 0.12 * c))

def negro_b(img, k):
    if k <= 0: return img
    return Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), clamp(k))

# 13 · cierre
def final(t, D, fi):
    esc = escena_pueblo_b()
    L, info = calle_b(esc, t=t, casas={2: dict(cortinas=(1.0, 1.0), sil=((), ()), col=(50, 160, 230))})
    for i, (x, z) in enumerate(((-1.6, -0.4), (-1.0, 1.0), (-1.9, 2.2))): vecino_b(esc, x, z, -math.pi / 2, k=i + 2)
    cam = Camara(ojo=(2.0, 2.6, 8.0 - t * 0.3), mira=(-1.5, 2.0, -12.0), fov=58)
    img = R(esc, cam, L)
    return img, dict(grain=3, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, llegas=llegas, uno=uno, dos=dos, velas=velas, tres=tres, familia=familia, cuatro=cuatro,
                 detras=detras, giro=giro, tuvela=tuvela, cortina=cortina, final=final)
PAUSA = dict(arranque=0.2, llegas=0.2, uno=0.2, dos=0.15, velas=0.3, tres=0.2, familia=0.35, cuatro=0.15, detras=0.3, giro=0.2,
             tuvela=0.3, cortina=0.45, final=1.6)
