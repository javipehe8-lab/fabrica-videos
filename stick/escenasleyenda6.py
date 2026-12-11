"""LEYENDAS 6 — La Xtabay (Yucatán, México; el encuentro, en un camino blanco cerca de Valladolid en 1983).
Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guionleyenda6")

XX, XZ = POS_XTABAY                         # la Xtabay, delante de la ceiba
MX, MZ = 0.1, -4.6                          # Mateo, en el camino, frente a ella
_dv = np.array([XX - MX, XZ - MZ]); _dv /= np.linalg.norm(_dv)
YAW_M = math.atan2(_dv[0], _dv[1])          # Mateo mirando hacia ella
YAW_X = math.atan2(-_dv[0], -_dv[1])        # ella mirando hacia Mateo

def mundo(dia=0.0, **kw):
    if dia > 0:
        nb = tuple(int(lerp(a, b, dia)) for a, b in zip((16, 20, 34), (130, 104, 112)))
        esc = escena(niebla=(nb, 10.0, 60.0), amb=lerp(0.14, 0.32, dia))
    else:
        esc = escena(niebla=((16, 20, 34), 9.0, 55.0), amb=0.14)
    L = monte_yucatan(esc, dia=dia, **kw)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def frente(c, yaw, dist, dx=0.0, dy=0.0):
    """punto delante de una cara que mira hacia yaw"""
    return (c[0] + math.sin(yaw) * dist + math.cos(yaw) * dx, c[1] + dy, c[2] + math.cos(yaw) * dist - math.sin(yaw) * dx)

def luz_cara(c, yaw, col=(236, 236, 255), fuerza=1.0, alc=2.6):
    """luz fuerte casi frontal (la luna de cara): la cara más clara que el fondo"""
    return Luz(frente(c, yaw, 0.9, dx=0.25, dy=0.25), col, alc, fuerza=fuerza)

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: primer plano de la cara de la Xtabay, iluminada por la luna, entre el pelo negro; detrás, el tronco de la ceiba"""
    k = ease(min(1, t / D))
    esc, L = mundo()
    yaw = 0.3
    c, _ = criatura_xtabay(esc, XX, XZ, yaw=yaw, t=t, peina=1.0, sonrisa=lerp(0.35, 0.8, ease(seg(t, D * 0.45, D * 0.9))),
                           ojos=0.85 + 0.15 * math.sin(t * 5), mira=(0.0, 0.0))
    dist = lerp(0.8, 0.66, k)
    o = frente(c, yaw, dist, dx=0.02 * math.sin(t * 1.1), dy=-0.06)
    cam = Camara(ojo=o, mira=(c[0], c[1] - 0.07, c[2]), fov=40, roll=0.012 * math.sin(t * 0.8))
    L = L + [luz_cara(c, yaw, fuerza=0.95), Luz((c[0] - 0.5, c[1] + 0.6, c[2] - 0.5), (120, 140, 220), 2.0, fuerza=0.4)]
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    def rot(im):
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=320, t=t)
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.04))

def camino(t, D, fi):
    """el camino blanco entre albarradas: Mateo vuelve con su farol; al fondo, bajo la ceiba, una figura blanca"""
    k = seg(t, 0, D)
    esc, L = mundo()
    mz = lerp(7.0, 3.6, k)
    _, lz = campesino(esc, walk(t, 0.7, 0.7), 0.3, mz, yaw=math.pi, farol=1.0)
    criatura_xtabay(esc, XX, XZ, yaw=0.6, t=t, peina=1.0)
    cam = Camara(ojo=(lerp(1.9, 1.5, ease(k)), 2.0, mz + 3.6), mira=(-1.6, 1.5, -9.0), fov=lerp(56, 50, ease(k)))
    L = L + [lz, Luz((XX + 0.6, 1.8, XZ + 0.8), (200, 210, 255), 2.4, fuerza=0.7)]
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.25, 0.65))
        if p > 0:
            bandera(img, "MX", W / 2 + int(215 * p), 290, int(120 * p) + 1, ondea=1.0, t=t)
            d.text((W / 2 - 70 * p, 330), tr("YUCATÁN"), font=font(int(110 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            d.text((W / 2, 435), tr("MÉXICO · 1983"), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def ceiba_(t, D, fi):
    c1 = D * 0.5
    if t < c1:                                                    # por encima del hombro de Mateo: ella se peina bajo la ceiba
        k = ease(seg(t, 0, c1))
        esc, L = mundo()
        _, lz = campesino(esc, dict(STAND, a2u=-10), MX, MZ, yaw=YAW_M, farol=1.0)
        criatura_xtabay(esc, XX, XZ, yaw=YAW_X, t=t, peina=1.0, gira=-0.25 * (1 - k), mira=(0, -1))
        perp = np.array([_dv[1], -_dv[0]])
        o = (MX - _dv[0] * lerp(1.7, 1.2, k) + perp[0] * 0.55, 1.85, MZ - _dv[1] * lerp(1.7, 1.2, k) + perp[1] * 0.55)
        cam = Camara(ojo=o, mira=(XX, 1.35, XZ), fov=lerp(50, 44, k))
        L = L + [lz, Luz((XX + _dv[0] * -1.0, 2.0, XZ - _dv[1] * 1.0), (220, 226, 255), 3.0, fuerza=0.8)]
        img = fin(esc.render(cam, L), esc, cam, 1.35)
        return img, dict(grain=8)
    k = ease(seg(t, c1, D))                                       # ella levanta la mirada y le pregunta su nombre
    esc, L = mundo()
    c, _ = criatura_xtabay(esc, XX, XZ, yaw=YAW_X, t=t, peina=0.0, sonrisa=0.45, ojos=0.9)
    o = frente(c, YAW_X, lerp(1.05, 0.85, k), dx=0.05, dy=-0.12)
    cam = Camara(ojo=o, mira=(c[0], c[1] - 0.12, c[2]), fov=44)
    L = L + [luz_cara(c, YAW_X, col=(255, 214, 160), fuerza=0.9), Luz(frente(c, YAW_X, 1.0, dy=0.6), (210, 220, 255), 2.6, fuerza=0.6)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=8)

def nombre(t, D, fi):
    """Mateo, a la luz de su farol, sonríe como hechizado… y le dice su nombre"""
    k = ease(seg(t, 0, D))
    esc, L = mundo()
    cab, lz = campesino(esc, dict(STAND, a2u=-10), MX, MZ, yaw=YAW_M, farol=1.0, sonrisa=ease(seg(t, D * 0.25, D * 0.7)))
    criatura_xtabay(esc, XX, XZ, yaw=YAW_X, t=t)
    h = tuple((cab @ np.array([0, 0, 0, 1.0]))[:3])
    o = frente(h, YAW_M, lerp(1.9, 1.45, k), dx=-0.25, dy=-0.12)
    cam = Camara(ojo=o, mira=(h[0], h[1] - 0.22, h[2]), fov=44)
    L = L + [lz, Luz(frente(h, YAW_M, 0.8, dy=-0.4), (255, 190, 120), 2.0, fuerza=0.7)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=8)

def pelo(t, D, fi):
    c1 = D * 0.5
    if t < c1:                                                    # primer plano: el pelo se levanta solo, la sonrisa se abre
        k = ease(seg(t, 0, c1))
        esc, L = mundo()
        c, _ = criatura_xtabay(esc, XX, XZ, yaw=YAW_X, t=t, sonrisa=lerp(0.45, 1.0, k), pelo_vivo=ease(seg(t, 0.1, c1 * 0.9)), ojos=1.0)
        o = frente(c, YAW_X, lerp(1.25, 1.0, k), dy=-0.18)
        cam = Camara(ojo=o, mira=(c[0], c[1] - 0.15, c[2]), fov=50, roll=0.015 * math.sin(t * 9))
        L = L + [luz_cara(c, YAW_X, fuerza=1.1), Luz(frente(c, YAW_X, 0.8, dy=-0.5), (255, 60, 70), 2.0, fuerza=0.35 * k)]
        img = fin(esc.render(cam, L), esc, cam, 1.3)
        return img, dict(grain=10, tint=((255, 0, 30), 0.1 * k))
    k = seg(t, c1, D)                                             # ella se adentra en el monte; Mateo la sigue y deja el farol en el camino
    esc, L = mundo()
    dirv = np.array([-0.93, -0.37])
    yaw_ = math.atan2(dirv[0], dirv[1])
    xp = (XX + dirv[0] * 3.2 * k, XZ + dirv[1] * 3.2 * k)
    criatura_xtabay(esc, xp[0], xp[1], yaw=yaw_, t=t, pelo_vivo=1.0, paso=t * 0.9, gira=math.pi * 0.85 * ease(seg(k, 0.0, 0.3)) * (1 - seg(k, 0.6, 0.9)),
                    sonrisa=1.0, ojos=1.0)
    mp = (MX + (XX - MX) * 0.45 + 0.6 + dirv[0] * 3.4 * k, MZ + (XZ - MZ) * 0.45 + 0.9 + dirv[1] * 3.4 * k)
    campesino(esc, walk(t, 0.6, 0.6), mp[0], mp[1], yaw=yaw_, sonrisa=1.0)
    esc.add(caja(0.1, 0.16, 0.1, (40, 36, 30)), mover(0.4, 0.09, -4.3))                         # el farol, abandonado en el camino
    esc.add(caja(0.075, 0.1, 0.075, (255, 214, 130)), mover(0.4, 0.09, -4.3), emite=True, sesgo=0.05)
    cam = Camara(ojo=(lerp(0.2, -0.3, k), 1.6, lerp(-3.4, -4.4, k)), mira=(-5.0, 1.2, -13.5), fov=50)
    L = L + [Luz((0.4, 0.3, -4.3), (255, 196, 120), 6.0, fuerza=0.9), Luz((xp[0] + 0.6, 2.0, xp[1] + 1.2), (200, 210, 255), 3.0, fuerza=0.8)]
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    return img, dict(grain=10, tint=((255, 0, 30), 0.12), flash=((255, 255, 255), 0.4) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

ESPINOS = [(-1.4, -1.7, 1.2, 1), (0.9, -0.5, 1.1, 2), (-0.7, 0.4, 1.0, 3), (0.8, -2.2, 1.3, 4), (-1.0, -2.6, 1.1, 5),
           (0.2, -3.3, 1.2, 6), (1.5, 0.6, 1.0, 7), (-1.6, -0.6, 1.2, 8), (0.0, 1.2, 1.1, 9)]

def espinas(t, D, fi):
    """al amanecer, entre los espinos del monte: Mateo tumbado, sonriendo; mechones de pelo negro enredados en las ramas"""
    k = ease(seg(t, 0, D * 0.85))
    esc, L = mundo(dia=0.8, camino=False, con_ceiba=False)
    for (x, z, s, sem) in ESPINOS: espino(esc, x, z, s=s, semilla=sem)
    transformado(esc, cadena(mover(0.0, 0.11, 0.3), rot_x(-math.pi / 2)),
                 lambda e: campesino(e, dict(STAND, a1u=40, a2u=-60), 0.0, 0.0, sonrisa=1.0, sombrero=False)[0])
    esc.add(prisma(0.24, 0.24, 0.02, (206, 184, 128), n=10), mover(0.9, 0.04, -1.9))                 # el sombrero, tirado
    for i in range(10):                                                                          # pelo negro enredado en los espinos
        x, z, s, _ = ESPINOS[i % len(ESPINOS)]
        a = i * 1.3
        p0 = (0.35 * math.cos(a), 0.15, -0.9 + 0.5 * math.sin(a))
        p1 = (x + 0.4 * math.cos(a), 0.55 * s, z + 0.4 * math.sin(a))
        segmento(esc, p0, p1, 0.012, 0.008, (14, 10, 12), n=3, sesgo=0.05)
    cam = Camara(ojo=(lerp(1.8, 0.45, k), lerp(4.2, 1.9, k), lerp(1.8, -0.4, k)), mira=(0.0, 0.15, -1.3), fov=lerp(58, 48, k))
    L = L + [Luz((0.5, 1.6, -0.6), (255, 200, 170), 3.0, fuerza=0.7)]
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    img = negro(img, seg(t, D * 0.94, D))
    return img, dict(grain=8)

def final(t, D, fi):
    esc, L = mundo()
    criatura_xtabay(esc, XX, XZ, yaw=0.6, t=t, peina=1.0, ojos=1.0)
    cam = Camara(ojo=(1.4, 1.9, 2.0), mira=(-3.0, 2.2, -10.0), fov=56)
    L = L + [Luz((XX + 0.6, 1.8, XZ + 0.8), (200, 210, 255), 2.4, fuerza=0.7)]
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, camino=camino, ceiba=ceiba_, nombre=nombre, pelo=pelo, espinas=espinas, final=final)
PAUSA = dict(arranque=0.3, camino=0.2, ceiba=0.3, nombre=0.3, pelo=0.4, espinas=0.5, final=1.3)
