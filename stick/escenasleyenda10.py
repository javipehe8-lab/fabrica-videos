"""LEYENDAS 10 — La Santa Compaña (Galicia, España; el encuentro, en la aldea de la abuela de Diego en la Nochebuena de 2003).
Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guionleyenda10")

NIEBLA_GAL = ((20, 24, 34), 6.0, 38.0)
ZP = -2.0                                       # z del tío en la fila cuando pasa delante de la casa

def mundo(t, amb=0.14, niebla=NIEBLA_GAL, **kw):
    esc = escena(niebla=niebla, amb=amb)
    L = aldea_galicia(esc, t=t, **kw)
    return esc, L

def fin(img, esc, cam, k=1.25, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def frente(c, yaw, dist, dx=0.0, dy=0.0):
    return (c[0] + math.sin(yaw) * dist + math.cos(yaw) * dx, c[1] + dy, c[2] + math.cos(yaw) * dist - math.sin(yaw) * dx)

def luz_cara(c, yaw, col=(255, 196, 130), fuerza=1.0, alc=2.4):
    """luz de vela fuerte, casi frontal y desde abajo: la cara más clara que el fondo (regla del 10/12)"""
    return Luz(frente(c, yaw, 0.7, dx=0.12, dy=-0.3), col, alc, fuerza=fuerza)

def rotulo_lugar(img, t, linea1, linea2, y=330):
    d = ImageDraw.Draw(img)
    p = ease_back(seg(t, 0.25, 0.65))
    if p > 0:
        fs = int(92 * p) + 1
        tw = d.textlength(tr(linea1), font=font(fs))
        bw = int(110 * p) + 1
        x0 = W / 2 - (tw + 24 + bw) / 2
        d.text((x0, y), tr(linea1), font=font(fs), fill=(255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
        bandera(img, "ES", x0 + tw + 24, y - bw // 3, bw, ondea=1.0, t=t)
        d.text((W / 2, y + 105), tr(linea2), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    return img

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: la cara del tío Manuel bajo la capucha, iluminada por su vela, con los ojos que brillan; detrás, la fila de velas"""
    k = ease(min(1, t / D))
    esc, L = mundo(t)
    Lp, caras = procesion(esc, t, z0=ZP, n=9, vel=0.2, caras={0: "tio"}, ojos=1.0)
    c, ll = caras[0]
    o = (c[0] + 0.3 + 0.01 * math.sin(t * 1.1), c[1] + 0.0, c[2] + lerp(1.6, 1.4, k))
    cam = Camara(ojo=o, mira=(c[0] - 0.25, c[1] - 0.3, c[2] - 3.0), fov=lerp(44, 41, k), roll=0.012 * math.sin(t * 0.8))
    L = L + Lp + [luz_cara(c, 0.0, fuerza=0.65)]
    img = fin(esc.render(cam, L), esc, cam, 1.15, 0.88)
    def rot(im):
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=250, t=t, col_regla=(255, 60, 60))
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.03))

def aldea(t, D, fi):
    """la aldea de la abuela en Nochebuena: corredoira entre muros, la casa con la ventana encendida, el hórreo y el cruceiro"""
    k = ease(seg(t, 0, D))
    esc, L = mundo(t)
    diego(esc, dict(STAND), CASA_X0 - 0.45, 0.75, yaw=-math.pi / 2)
    cam = Camara(ojo=(lerp(-1.1, -0.9, k), 2.3, lerp(9.5, 7.5, k)), mira=(lerp(1.6, 1.4, k), 1.2, -5.0), fov=58)
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    return img, dict(grain=8, overlay=lambda im: rotulo_lugar(im, t, "GALICIA", "NOCHEBUENA · 2003"))

def velas(t, D, fi):
    """Diego, de espaldas junto al muro, mira el camino: por la niebla se acerca una fila de velas"""
    k = ease(seg(t, 0, D))
    esc, L = mundo(t)
    Lp, _ = procesion(esc, t, z0=-7.5, n=9, vel=0.35)
    cab = humano(esc, dict(STAND, head=-3, a1u=10, a2u=-10), x=0.9, z=0.9, yaw=math.pi + 0.15, ropa=(46, 74, 60), piel=(196, 150, 118),
                 pantalon=(44, 56, 86), cara="ninguna", extra_cabeza=lambda e, cb, u: cara_diego(e, cb, u))
    cam = Camara(ojo=(lerp(1.55, 1.35, k), 1.78, lerp(2.6, 2.1, k)), mira=(lerp(-0.1, 0.1, k), 1.3, -6.0), fov=lerp(52, 44, k))
    L = L + [Luz((1.9, 1.6, 0.2), (255, 190, 120), 2.5, fuerza=0.4)]
    img = fin(esc.render(cam, L + Lp), esc, cam, 1.25)
    return img, dict(grain=8)

def tio(t, D, fi):
    c1 = D * 0.5
    if t < c1:                                                     # la fila pasa delante de Diego: entre las capuchas, la cara del tío
        k = ease(seg(t, 0, c1))
        esc, L = mundo(t)
        Lp, caras = procesion(esc, t, z0=-0.2, n=8, vel=0.3, caras={1: "tio"}, ojos=0.0, gira=0.35)
        c, ll = caras[1]
        cam = Camara(ojo=(c[0] + 0.75, c[1] - 0.02, c[2] + lerp(1.2, 0.95, k)), mira=(c[0], c[1] - 0.1, c[2]), fov=lerp(50, 44, k))
        L = L + Lp + [luz_cara(c, 0.6, fuerza=0.5)]
        img = fin(esc.render(cam, L), esc, cam, 1.15, 0.9)
        return img, dict(grain=8, tint=((40, 60, 255), 0.04))
    k = ease(seg(t, c1, D))                                        # por la ventana: el tío, en la cocina, cenando y riéndose
    esc, L = mundo(t, dentro=True)
    tio_manuel(esc, *POS_TIO_MESA, yaw=-math.pi / 2, t=t, come=1.0)
    vx, vy, vz = VEN_CASA
    cam = Camara(ojo=(vx - lerp(1.8, 1.1, k), 1.5, vz + 0.2), mira=(POS_TIO_MESA[0], 1.2, vz), fov=lerp(34, 28, k))
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    return img, dict(grain=7, flash=((255, 255, 255), 0.25) if t < c1 + 0.06 else None)

def llama(t, D, fi):
    c1 = D * 0.42
    if t < c1:                                                     # "¡TÍO MANUEL!": la fila se detiene y todas las capuchas se voltean
        k = ease(seg(t, 0, c1))
        gira = 1.35 * ease(seg(t, c1 * 0.3, c1 * 0.85))
        esc, L = mundo(t)
        Lp, caras = procesion(esc, 0.0, z0=0.6, n=9, vel=0.0, caras={1: "tio"}, gira=gira, ojos=1.0)
        cam = Camara(ojo=(lerp(2.4, 2.1, k), 1.65, 1.8), mira=(0.0, 1.4, -4.5), fov=lerp(58, 52, k), roll=0.01 * math.sin(t * 7))
        img = fin(esc.render(cam, L + Lp), esc, cam, 1.3)
        return img, dict(grain=8, overlay=lambda im: grito_nombre(im, "¡TÍO MANUEL!", p=ease(seg(t, 0.05, 0.45)), t=t, y=520))
    k = ease(seg(t, c1, D * 0.9))                                  # el tío se vuelve y le ofrece la vela
    esc, L = mundo(t)
    yaw = 1.2
    Lp, _ = procesion(esc, 0.0, z0=0.6, n=9, vel=0.0, salta=(1,), gira=1.35)
    c, ll = encapuchado(esc, 0.1, 0.6 - 1.5, yaw=yaw, t=t, cara="tio", ojos=1.0, brazo=ease(seg(t, c1 + 0.1, D * 0.7)),
                        boca=0.5 * ease(seg(t, D * 0.62, D * 0.8)), semilla=1)
    o = frente(c, yaw, lerp(1.15, 0.8, k), dx=-0.1, dy=-0.08)
    cam = Camara(ojo=o, mira=(c[0], c[1] - 0.15, c[2]), fov=50, roll=0.015 * math.sin(t * 9))
    L = L + Lp + [luz_cara(c, yaw, fuerza=0.55), Luz(frente(c, yaw, 0.5, dy=-0.5), (255, 60, 60), 2.0, fuerza=0.35 * k)]
    img = fin(esc.render(cam, L), esc, cam, 1.1, 0.9)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.08 * k), flash=((255, 255, 255), 0.4) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

def giro(t, D, fi):
    c1 = D * 0.32
    if t < c1:                                                     # el tío, vivo, brindando en la cocina
        k = ease(seg(t, 0, c1))
        esc, L = mundo(t, dentro=True)
        tio_manuel(esc, *POS_TIO_MESA, yaw=-math.pi / 2, t=t, come=1.0)
        vx, vy, vz = VEN_CASA
        cam = Camara(ojo=(vx - 1.3, 1.5, vz - 0.2), mira=(POS_TIO_MESA[0], 1.15, vz), fov=lerp(38, 34, k))
        img = fin(esc.render(cam, L), esc, cam, 1.2)
        return img, dict(grain=7)
    k = ease(seg(t, c1, D * 0.92))                                 # Nochebuena siguiente: en la fila, con la vela… va Diego
    esc, L = mundo(t, luz_casa=0.6)
    Lp, caras = procesion(esc, t - c1, z0=ZP + 0.6, n=8, vel=0.2, caras={0: "diego"}, ojos=ease(seg(t, D * 0.6, D * 0.85)))
    c, ll = caras[0]
    o = (c[0] - 0.1, c[1] - 0.05, c[2] + lerp(2.6, 1.3, k))
    cam = Camara(ojo=o, mira=(c[0], c[1] - 0.12, c[2] - 2.0), fov=46)
    L = L + Lp + [luz_cara(c, 0.0, fuerza=0.55)]
    img = fin(esc.render(cam, L), esc, cam, 1.1, 0.9)
    img = negro(img, seg(t, D * 0.95, D))
    def rot(im):
        d = ImageDraw.Draw(im); p = ease_back(seg(t, c1 + 0.1, c1 + 0.45))
        if p > 0 and t < D * 0.75:
            d.text((W / 2, 330), tr("NOCHEBUENA · 2004"), font=font(int(80 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        return im
    return img, dict(grain=9, overlay=rot, tint=((255, 0, 30), 0.06 * k), flash=((255, 255, 255), 0.3) if c1 <= t < c1 + 0.06 else None)

def final(t, D, fi):
    esc, L = mundo(t)
    Lp, _ = procesion(esc, t, z0=-3.0, n=9, vel=0.3)
    cam = Camara(ojo=(1.0, 1.7, 4.0), mira=(-0.2, 1.4, -8.0), fov=50)
    img = fin(esc.render(cam, L + Lp), esc, cam, 1.3)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, aldea=aldea, velas=velas, tio=tio, llama=llama, giro=giro, final=final)
PAUSA = dict(arranque=0.1, aldea=0.1, velas=0.1, tio=0.1, llama=0.25, giro=0.2, final=0.6)
