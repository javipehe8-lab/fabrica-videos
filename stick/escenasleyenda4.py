"""LEYENDAS 4 — La Lechuza (norte de México; el encuentro, en un rancho de Coahuila). Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guionleyenda4")

VX, VY, VZ = POS_VENTANA                    # la lechuza en la repisa de la ventana
RX, RZ = 1.05, -1.55                        # Ramón, dentro, frente a la ventana

def mundo(luz=1.0, dia=0.0, puerta=0.0):
    if dia > 0:
        nb = tuple(int(lerp(a, b, dia)) for a, b in zip((20, 22, 40), (120, 100, 110)))
        esc = escena(niebla=(nb, 10.0, 60.0), amb=lerp(0.14, 0.3, dia))
    else:
        esc = escena(niebla=((20, 22, 40), 9.0, 55.0), amb=0.14)
    L = rancho(esc, luz=luz, dia=dia, puerta=puerta)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def ramon(esc, p, x, z, yaw=0.0, cara="neutral", farol=None, sombrero=False):
    return llanero(esc, p, x, z, yaw=yaw, cara=cara, camisa=(120, 52, 46), pantalon=(52, 60, 80), farol=farol, sombrero=sombrero)

def gira_buho(t, f=0.7):
    """giro de cabeza a saltos, como un ave"""
    k = int(t * f * 2)
    return 0.22 * math.sin(k * 2.3)

# ---------- escenas ----------
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo()
    c, _ = criatura_lechuza(esc, VX, VY, VZ, t=t, sonrisa=lerp(0.4, 1.0, ease(seg(t, 0.5, D * 0.8))), gira=0.06 * math.sin(t * 0.8),
                            ojos=0.85 + 0.15 * math.sin(t * 6))
    cx, cy, cz = c
    dist = lerp(1.45, 1.15, k)
    cam = Camara(ojo=(cx + 0.03 * math.sin(t * 1.2), cy - 0.02, cz + dist), mira=(cx, cy - 0.01, cz), fov=40, roll=0.015 * math.sin(t * 0.8))
    L = L + [Luz((cx + 0.2, cy - 0.45, cz + 0.5), (140, 160, 230), 1.4, fuerza=0.6)]        # luz fría desde abajo
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    def rot(im):
        if t < 2.8: im = rotulo_leyenda(im, G.NOMBRE, G.PAISES, p=1.0, y=270, t=t, regla=G.REGLA0)
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.06))

def origen(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo()
    criatura_lechuza(esc, *POS_TECHO, t=t, sonrisa=0.8, alto=1.1, gira=gira_buho(t))
    cam = Camara(ojo=(lerp(4.2, 3.2, k), lerp(1.4, 1.7, k), lerp(10.5, 8.0, k)), mira=(0.4, 2.1, -1.0), fov=52)
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.2, 0.6))
        if p > 0:
            d.text((W / 2, 1110), tr("MÉXICO"), font=font(int(104 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            banderas(img, G.PAISES, W / 2, 1190, w=int(140 * p) + 1, t=t)
        return img
    return img, dict(grain=8, overlay=rot)

def ramon_(t, D, fi):
    k = seg(t, 0, D)
    esc, L = mundo()
    rz = lerp(7.5, 2.2, k)
    _, lz = ramon(esc, walk(t, 0.7, 0.7), -1.3, rz, yaw=math.pi, farol=1.0, sombrero=True)
    p = mezquite(esc, -6.5, -1.5, semilla=2)                                      # en el mezquite, algo mira
    criatura_lechuza(esc, p[0], p[1] - 0.05, p[2], yaw=0.6, t=t, alto=0.75, sonrisa=0.6, gira=gira_buho(t))
    cam = Camara(ojo=(1.6, 1.9, rz + 3.4), mira=(-1.6, 1.4, rz - 3.0), fov=55)
    img = fin(esc.render(cam, L + ([lz] if lz else [])), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.3, 0.7))
        if p > 0:
            d.text((W / 2, 330), tr("COAHUILA"), font=font(int(110 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            d.text((W / 2, 435), tr("MÉXICO · 1994"), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def ventana(t, D, fi):
    c = D * 0.5
    if t < c:                                                     # dentro: Ramón en la mesa; algo enorme baja a la ventana
        k = ease(seg(t, 0, c))
        esc, L = mundo()
        ramon(esc, dict(STAND, head=-5), -1.3, -2.0, yaw=0.9)
        ba = ease_out(seg(t, 0.1, c * 0.8))
        criatura_lechuza(esc, VX, VY + 1.4 * (1 - ba), VZ + 0.4 * (1 - ba), yaw=math.pi, t=t, alas=1 - ba, sonrisa=0.6,
                         gira=0.0)
        cam = Camara(ojo=(2.7, 1.75, -3.6), mira=(lerp(0.0, 0.6, k), 1.4, -0.5), fov=lerp(60, 52, k))
        img = fin(esc.render(cam, L), esc, cam, 1.4)
        return img, dict(grain=9, flash=((255, 255, 255), 0.25) if abs(t - c * 0.8) < 0.06 else None)
    k = ease(seg(t, c, D))                                        # la cara, desde dentro
    esc, L = mundo()
    cc, _ = criatura_lechuza(esc, VX, VY, VZ, yaw=math.pi, t=t, sonrisa=0.7, gira=gira_buho(t, 0.5) * 0.5)
    cx, cy, cz = cc
    cam = Camara(ojo=(cx - 0.05, cy - 0.05, cz - lerp(1.5, 0.95, k)), mira=(cx, cy - 0.08, cz), fov=44)
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 * k))

def insulto(t, D, fi):
    c = D * 0.45
    esc, L = mundo()
    if t < c:                                                     # por encima del hombro de Ramón: se miran
        k = ease(seg(t, 0, c))
        ramon(esc, dict(STAND, head=4), RX, RZ, yaw=0.0)
        criatura_lechuza(esc, VX, VY, VZ, yaw=math.pi, t=t, sonrisa=0.6, gira=0.0)
        cam = Camara(ojo=(RX - 0.55, 1.75, RZ - lerp(1.5, 1.1, k)), mira=(VX, 1.5, 0.0), fov=48)
        img = fin(esc.render(cam, L), esc, cam, 1.4)
        return img, dict(grain=9)
    k = ease(seg(t, c, D))                                        # le grita: contraplano desde fuera, detrás de la lechuza
    ramon(esc, dict(STAND, head=-4, a2u=88, a2l=6, body=6), RX, RZ, yaw=0.0, cara="scared")
    criatura_lechuza(esc, VX, VY, VZ, yaw=math.pi, t=t, sonrisa=0.4, gira=0.15 * k)
    cam = Camara(ojo=(VX + 0.6, 1.85, lerp(1.3, 1.0, k)), mira=(RX - 0.2, 1.5, RZ), fov=50, roll=0.01 * math.sin(t * 18) * k)
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    return img, dict(grain=9, tint=((255, 0, 30), 0.08 * k))

def techo(t, D, fi):
    c1, c2 = D * 0.2, D * 0.6
    if t < c1:                                                    # se ríe
        k = ease(seg(t, 0, c1))
        esc, L = mundo()
        cc, _ = criatura_lechuza(esc, VX, VY, VZ, yaw=math.pi, t=t, sonrisa=1.0, boca=0.6 + 0.4 * abs(math.sin(t * 14)),
                                 gira=0.08 * math.sin(t * 22), inclina=-0.3)
        cx, cy, cz = cc
        cam = Camara(ojo=(cx, cy - 0.04, cz - lerp(0.8, 0.62, k)), mira=(cx, cy - 0.06, cz), fov=42, roll=0.02 * math.sin(t * 25))
        img = fin(esc.render(cam, L), esc, cam, 1.35)
        return img, dict(grain=10, tint=((255, 0, 30), 0.12), glitch=0.2 if fi % 5 == 0 else 0.0)
    if t < c2:                                                    # la ventana, vacía
        k = ease(seg(t, c1, c2))
        esc, L = mundo()
        ramon(esc, dict(STAND, head=4, a1u=30, a2u=30), RX, RZ, yaw=0.0)
        cam = Camara(ojo=(RX - 1.0, 1.75, RZ - lerp(1.4, 1.7, k)), mira=(VX + 0.1, 1.5, 0.0), fov=48)
        img = fin(esc.render(cam, L), esc, cam, 1.4)
        return img, dict(grain=9, flash=((255, 255, 255), 0.4) if t < c1 + 0.08 else None)
    k = ease(seg(t, c2, D))                                       # algo camina sobre el techo
    esc, L = mundo(luz=1.0 - 0.3 * (fi % 9 == 0))
    cab = ramon(esc, dict(STAND, head=-38, a1u=20, a2u=20), RX - 0.3, RZ - 0.6, yaw=0.0, cara="scared")[0]
    hx, hy, hz = (cab @ np.array([0, 0, 0, 1.0]))[:3]
    cam = Camara(ojo=(hx + 0.35, hy - 0.45, hz + 1.0), mira=(hx, hy + 0.45, hz - 0.5), fov=lerp(62, 54, k),
                 roll=0.02 * math.sin(t * 17))
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    img = negro(img, seg(t, D * 0.94, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.12 + 0.06 * k), overlay=lambda im: polvo(im, t, p=1.0, n=34))

def amanecer(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(luz=0.0, dia=1.0, puerta=1.0)
    esc.add(prisma(0.24, 0.24, 0.02, (150, 120, 80), n=10), mover(-1.0, 0.03, 0.9), sesgo=0.2)        # el sombrero de Ramón, en el suelo
    esc.add(prisma(0.1, 0.11, 0.09, (150, 120, 80), n=8), mover(-1.0, 0.12, 0.9), sesgo=0.25)
    criatura_lechuza(esc, POS_TECHO[0] - 0.55, POS_TECHO[1], POS_TECHO[2], t=t, sonrisa=0.9, alto=0.9, gira=0.1)
    criatura_lechuza(esc, POS_TECHO[0] + 0.45, POS_TECHO[1], POS_TECHO[2], t=t, sonrisa=0.2, alto=0.85, gira=-0.05,
                     cara="ramon", ojos=0.75, yaw=-0.08)
    ra = (POS_TECHO[0] + 0.45, POS_TECHO[1] + 0.8, POS_TECHO[2] + 0.1)
    c = D * 0.38
    if t < c:                                                     # la puerta abierta y el sombrero en el suelo
        k = ease(seg(t, 0, c))
        cam = Camara(ojo=(lerp(0.6, 0.3, k), 1.5, lerp(4.0, 3.4, k)), mira=(-1.1, lerp(0.5, 1.0, k), 0.2), fov=55)
    else:                                                         # en el techo, dos lechuzas; la nueva tiene su cara
        k = ease(seg(t, c, D))
        cam = Camara(ojo=(lerp(0.9, ra[0] - 0.05, k), lerp(3.3, ra[1] + 0.02, k), lerp(3.4, ra[2] + 1.0, k)),
                     mira=(lerp(0.9, ra[0], k), lerp(3.7, ra[1] - 0.03, k), ra[2]), fov=lerp(50, 42, k))
    L = L + [Luz((ra[0], ra[1], ra[2] + 1.2), (240, 190, 160), 2.5, fuerza=0.5)]
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    img = negro(img, seg(t, D * 0.92, D))
    return img, dict(grain=8)

def final(t, D, fi):
    esc, L = mundo()
    criatura_lechuza(esc, *POS_TECHO, t=t, sonrisa=1.0, alto=1.1, gira=gira_buho(t))
    cam = Camara(ojo=(1.2, 3.6, 2.4), mira=(1.0, 3.3, -0.2), fov=50)
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, origen=origen, ramon=ramon_, ventana=ventana, insulto=insulto, techo=techo, amanecer=amanecer, final=final)
PAUSA = dict(arranque=0.3, origen=0.2, ramon=0.2, ventana=0.3, insulto=0.3, techo=0.4, amanecer=0.5, final=1.3)
