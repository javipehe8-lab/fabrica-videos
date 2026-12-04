"""LEYENDAS 3 — El Hombre del Saco (España y Chile; el encuentro, en Valparaíso). Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *
from turno3d import _caja_en

G = __import__("guionleyenda3")

SZ = -4.6                                   # el saco está en este escalón
SX = 0.25
TZ = -3.5                                   # Tomás se para aquí
ga = alt_escalera

def mundo(faroles=(1.0, 1.0, 1.0), dia=0.0, fi=0):
    if dia > 0:
        nb = tuple(int(lerp(a, b, dia)) for a, b in zip((24, 28, 48), (96, 106, 128)))
        esc = escena(niebla=(nb, 8.0, 46.0), amb=lerp(0.13, 0.32, dia))
    else:
        esc = escena(niebla=((24, 28, 48), 7.0, 40.0), amb=0.13)
    f = tuple(v * (1.0 - 0.45 * (fi % 29 == 0 and i == 1)) for i, v in enumerate(faroles))       # un farol que titila
    L = escalera_cerro(esc, faroles=f, dia=dia)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

KNEEL = dict(body=28, head=18, a1u=70, a1l=20, a2u=70, a2l=20, l1u=88, l1l=-88, l2u=-5, l2l=-95)

# ---------- escenas ----------
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(fi=fi)
    cz = -6.0; cy = ga(cz)
    H_, _ = criatura_hombre_saco(esc, 0.0, cz, y=cy, t=t, sonrisa=lerp(0.55, 1.0, ease(seg(t, 0.4, D * 0.8))), gira=0.04 * math.sin(t * 0.9))
    hx, hy, hz = (H_ @ np.array([0, 0, 0, 1.0]))[:3]
    dist = lerp(1.45, 1.2, k)
    cam = Camara(ojo=(hx + 0.02 * math.sin(t * 1.3), hy - 0.06, hz + dist), mira=(hx, hy - lerp(0.08, 0.06, k), hz), fov=40, roll=0.015 * math.sin(t * 0.8))
    L = L + [Luz((hx + 0.3, hy - 0.55, hz + 0.6), (140, 160, 230), 1.6, fuerza=0.55)]       # luz fría desde abajo
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    def rot(im):
        if t < 2.6: im = rotulo_leyenda(im, G.NOMBRE, G.PAISES, p=1.0, y=270, t=t, regla=G.REGLA0)
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.06))

def origen(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(fi=fi)
    cz = -7.2
    criatura_hombre_saco(esc, 0.35, cz, y=ga(cz), t=t, sonrisa=0.8)
    cam = Camara(ojo=(lerp(0.9, 0.6, k), lerp(1.4, 1.7, k), lerp(4.5, 3.2, k)), mira=(0.2, ga(cz) + 1.3, cz), fov=52)
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.2, 0.6))
        if p > 0:
            d.text((W / 2, 1110), tr("ESPAÑA · CHILE"), font=font(int(96 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            banderas(img, G.PAISES, W / 2, 1185, w=int(120 * p) + 1, t=t)
        return img
    return img, dict(grain=8, overlay=rot)

def tomas(t, D, fi):
    k = seg(t, 0, D)
    esc, L = mundo(fi=fi)
    tz = lerp(1.2, -2.6, k)
    caminante(esc, walk(t, 0.7, 0.7), SX, tz, yaw=math.pi, y=ga(tz))
    saco_vivo(esc, SX, ga(SZ), SZ, t=t, mueve=0.0, yaw=math.pi)
    cam = Camara(ojo=(1.15, ga(tz + 2.4) + 1.9, tz + 2.6), mira=(0.0, ga(tz - 2.0) + 1.0, tz - 2.5), fov=55)
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.3, 0.7))
        if p > 0:
            d.text((W / 2, 330), tr("VALPARAÍSO"), font=font(int(104 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            d.text((W / 2, 430), tr("CHILE · 1987"), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def saco(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(fi=fi)
    tz = lerp(-2.3, TZ, ease(seg(t, 0, D * 0.45)))
    pose = walk(t, 0.6, 0.7) if t < D * 0.45 else dict(STAND, head=20)
    caminante(esc, pose, SX - 0.05, tz, yaw=math.pi, y=ga(tz))
    mv = 0.25 + 0.75 * seg(t, D * 0.35, D * 0.5)
    saco_vivo(esc, SX, ga(SZ), SZ, t=t * 1.4, mueve=mv, yaw=math.pi)
    sy = ga(SZ)
    cz_ = lerp(SZ - 1.5, SZ - 1.0, k)
    cam = Camara(ojo=(lerp(0.9, 0.7, k), ga(cz_) + lerp(1.0, 0.7, k), cz_), mira=(SX - 0.1, sy + lerp(0.7, 0.35, k), SZ + 0.9), fov=56)
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    return img, dict(grain=9)

def voz(t, D, fi):
    c = D * 0.5
    esc, L = mundo(fi=fi)
    sy = ga(SZ)
    if t < c:                                                     # el saco, de cerca: la boca se afloja
        k = ease(seg(t, 0, c))
        caminante(esc, dict(STAND, head=20), SX - 0.05, TZ, yaw=math.pi, y=ga(TZ))
        saco_vivo(esc, SX, sy, SZ, t=t * 1.6, mueve=1.0, yaw=math.pi)
        cam = Camara(ojo=(SX + 0.55, sy + 0.75, SZ + lerp(1.35, 1.05, k)), mira=(SX, sy + 0.3, SZ + 0.3), fov=50)
        img = fin(esc.render(cam, L), esc, cam, 1.4)
        return img, dict(grain=9)
    k = ease(seg(t, c, D))                                        # Tomás oye a su madre
    cab = caminante(esc, dict(STAND, head=6), SX - 0.05, TZ, yaw=math.pi, y=ga(TZ), cara="scared")
    hx, hy, hz = (cab @ np.array([0, 0, 0, 1.0]))[:3]
    saco_vivo(esc, SX, sy, SZ, t=t * 1.6, mueve=0.6, yaw=math.pi)
    cam = Camara(ojo=(hx + 0.15, hy - 0.02, hz - lerp(1.1, 0.8, k)), mira=(hx, hy - 0.12, hz), fov=44)
    img = fin(esc.render(cam, L + [Luz((hx + 0.3, hy - 0.6, hz - 0.6), (150, 170, 230), 1.8, fuerza=0.6)]), esc, cam, 1.4)
    return img, dict(grain=9, tint=((255, 0, 30), 0.08 * k))

def abre(t, D, fi):
    c1, c2 = D * 0.3, D * 0.48
    sy = ga(SZ)
    if t < c1:                                                    # se arrodilla y lo abre
        k = ease(seg(t, 0, c1))
        esc, L = mundo(fi=fi)
        caminante(esc, KNEEL, SX - 0.05, TZ - 0.15, yaw=math.pi, y=ga(TZ) - 0.36, cara="scared")
        saco_vivo(esc, SX, sy, SZ, t=t, mueve=0.3 * (1 - k), abierto=k, yaw=math.pi)
        cam = Camara(ojo=(SX + 0.7, ga(TZ) + 1.35, TZ + 0.9), mira=(SX, sy + 0.3, SZ + 0.2), fov=50)
        img = fin(esc.render(cam, L), esc, cam, 1.4)
        return img, dict(grain=9)
    if t < c2:                                                    # dentro: nada
        k = ease(seg(t, c1, c2))
        esc, L = mundo(fi=fi)
        saco_vivo(esc, SX, sy, SZ, t=t, mueve=0.0, abierto=1.0, yaw=math.pi)
        b = (SX, sy + 0.33, SZ + 0.56)
        cam = Camara(ojo=(b[0] + 0.05, b[1] + lerp(0.6, 0.4, k), b[2] + 0.45), mira=b, fov=48)
        img = fin(esc.render(cam, L), esc, cam, 1.3)
        return img, dict(grain=10)
    k = ease(seg(t, c2, D))                                       # detrás de él, sonriendo
    esc, L = mundo(fi=fi)
    caminante(esc, dict(KNEEL, head=-10, a1u=40, a2u=40), SX - 0.05, TZ - 0.15, yaw=math.pi, y=ga(TZ) - 0.36, cara="scared")
    saco_vivo(esc, SX, sy, SZ, t=t, mueve=0.0, abierto=1.0, yaw=math.pi)
    cz = TZ + 0.75
    H_, _ = criatura_hombre_saco(esc, SX + 0.05, cz, y=ga(cz) - 0.1 * (1 - k), yaw=math.pi, t=t, inclina=0.3 + 0.5 * k, brazo=0.3 + 0.7 * k,
                                 sonrisa=1.0, saco=False, alto=2.25)
    cam = Camara(ojo=(SX - 0.3, ga(TZ) + 1.1, TZ - lerp(2.0, 1.6, k)), mira=(SX, ga(TZ) + lerp(1.3, 1.65, k), TZ + 0.6), fov=lerp(54, 46, k),
                 roll=0.02 * math.sin(t * 20) * k)
    img = fin(esc.render(cam, L + [Luz((SX, ga(TZ) + 0.8, TZ - 1.2), (150, 170, 230), 3.0, fuerza=0.6)]), esc, cam, 1.4)
    img = negro(img, seg(t, D * 0.93, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.18), flash=((255, 255, 255), 0.5) if c2 <= t < c2 + 0.1 else None,
                     glitch=0.25 if fi % 4 == 0 else 0.0)

def amanecer(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(faroles=(0, 0, 0), dia=1.0, fi=fi)
    sy = ga(SZ)
    saco_vivo(esc, SX, sy, SZ, t=t * 0.8, mueve=0.35, lleno=1.0, yaw=math.pi)
    esc.add(esfera(0.13, (132, 40, 36), 1), cadena(mover(SX - 0.55, ga(SZ + 0.7) + 0.06, SZ + 0.75), escala(1, 0.5, 1)), sesgo=0.1)   # el gorro de Tomás
    cam = Camara(ojo=(lerp(1.1, 0.7, k), sy + lerp(1.6, 1.0, k), SZ + lerp(3.2, 1.9, k)), mira=(SX - 0.1, sy + 0.35, SZ), fov=52)
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    img = negro(img, seg(t, D * 0.9, D))
    return img, dict(grain=8)

def final(t, D, fi):
    esc, L = mundo(fi=fi)
    cz = -6.5
    criatura_hombre_saco(esc, 0.3, cz, y=ga(cz), t=t, sonrisa=1.0)
    cam = Camara(ojo=(0.6, ga(cz) + 1.6, cz + 3.3), mira=(0.3, ga(cz) + 1.6, cz), fov=50)
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LO CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, origen=origen, tomas=tomas, saco=saco, voz=voz, abre=abre, amanecer=amanecer, final=final)
PAUSA = dict(arranque=0.3, origen=0.2, tomas=0.2, saco=0.3, voz=0.4, abre=0.4, amanecer=0.5, final=1.3)
