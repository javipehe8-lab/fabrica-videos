"""LEYENDAS 1 — El Silbón (llanos de Venezuela y Colombia). Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *
from escenarios3d import llano as llano3d, _caja_en

G = __import__("guionleyenda1")

def mundo(luna_pos=(7.0, 17.0, -56.0), luna_r=3.0, amb=0.16, niebla=None, semilla=1):
    esc = noche_llano(amb=amb) if niebla is None else noche_llano(niebla=niebla, amb=amb)
    L = llano3d(esc, luna_pos=luna_pos, luna_r=luna_r, semilla=semilla)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

# ---------- escenas ----------
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(luna_pos=(5.5, 17.5, -52.0), luna_r=3.6)
    criatura_silbon(esc, 0.4, -7.0, yaw=0.0, t=t, inclina=0.1 + 0.15 * k)
    cam = Camara(ojo=(lerp(-0.2, 0.0, k), 0.55, lerp(0.5, -1.2, k)), mira=(0.4, 2.6, -7.0), fov=lerp(58, 52, k))
    img = fin(esc.render(cam, L + [Luz((0.4, 2.0, -4.5), (120, 140, 200), 4.5, fuerza=0.5)]), esc, cam, 1.35)
    return img, dict(grain=8, overlay=lambda im: rotulo_leyenda(im, G.NOMBRE, G.PAISES, p=1.0, y=330, t=t))

def llano(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(luna_pos=(-12.0, 20.0, -70.0), luna_r=4.0)
    criatura_silbon(esc, 0.3, -19.0, yaw=0.0, t=t, alto=3.8)
    cam = Camara(ojo=(lerp(3.0, 2.2, k), lerp(5.5, 4.8, k), 6.0), mira=(0.2, 1.8, -19.0), fov=54)
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.2, 0.6))
        if p > 0:
            d.text((W / 2, 380), tr("LOS LLANOS"), font=font(int(96 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            d.text((W / 2, 480), tr("VENEZUELA · COLOMBIA"), font=font(int(56 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
            banderas(img, G.PAISES, W / 2, 545, w=int(120 * p) + 1, t=t)
        return img
    return img, dict(grain=8, overlay=rot)

def arriero(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(luna_pos=(-6.0, 15.0, -50.0))
    z = lerp(-3.0, -1.0, k)
    _, lz = llanero(esc, walk(t, 0.6, 0.6), 0.1, z, yaw=0.0)
    cam = Camara(ojo=(lerp(1.4, 1.2, k), 1.55, z + lerp(3.6, 3.0, k)), mira=(0.0, 1.25, z - 1.0), fov=50)
    img = fin(esc.render(cam, L + [lz]), esc, cam, 1.35)
    return img, dict(grain=8)

def cerca(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(luna_pos=(-6.0, 15.0, -50.0))
    gira = ease(seg(t, 0.2, 0.9))
    alivio = seg(t, D * 0.62, D * 0.8)
    _, lz = llanero(esc, dict(STAND, head=lerp(0, -4, alivio), a2u=8, a2l=10), 0.1, -1.0, yaw=lerp(0.0, -0.55, gira) + 0.25 * alivio)
    cam = Camara(ojo=(lerp(0.9, 0.75, k), 1.66, lerp(0.95, 0.7, k)), mira=(0.0, 1.5, -1.1), fov=lerp(48, 42, k))
    img = fin(esc.render(cam, L + [lz]), esc, cam, 1.35)
    def rot(img):
        img = notas(img, [(780, 760), (900, 640), (820, 520)], t, p=seg(t, 0.15, D * 0.7), tam=1.2)
        d = ImageDraw.Draw(img)
        for i, s in enumerate(("DO", "RE", "MI")):
            q = ease_back(seg(t, 0.4 + i * 0.35, 0.7 + i * 0.35))
            if q > 0: d.text((180 + i * 170, 560 - i * 70), tr(s), font=font(int(78 * q) + 1), fill=(230, 236, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def lejos(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(luna_pos=None)
    asoma = ease(seg(t, D * 0.55, D * 0.85))
    _, lz = llanero(esc, dict(STAND, head=-6, a2u=10, a2l=12, a1u=8), 0.0, 0.0, yaw=math.pi, cara="neutral",
                    farol=1.0 - 0.6 * (fi % 4 == 0) * (t > D * 0.5))
    if asoma > 0:                                   # detrás de él, sale de la oscuridad
        criatura_silbon(esc, 0.15, 2.0, yaw=math.pi, t=t, alto=lerp(2.0, 3.4, asoma), inclina=0.35, ojos=asoma)
    cam = Camara(ojo=(lerp(0.9, 0.6, k), lerp(1.6, 1.45, k), lerp(-3.8, -3.0, k)), mira=(0.05, lerp(1.6, 2.2, asoma), 0.6), fov=lerp(48, 56, asoma))
    img = esc.render(cam, L + [lz])
    img = fin(img, esc, cam, 1.35)
    img = notas(img, [(260, 520), (330, 470)], t, p=seg(t, 0.2, 1.2) * (1 - seg(t, D * 0.5, D * 0.6)), tam=0.45)
    return img, dict(grain=9, glitch=0.25 if D * 0.55 < t < D * 0.62 and fi % 2 == 0 else 0.0)

def detras(t, D, fi):
    gira = ease(seg(t, 0.0, D * 0.35))
    abre = ease(seg(t, D * 0.35, D * 0.8))
    esc, L = mundo(luna_pos=(-2.0, 22.0, 50.0), luna_r=4.0)
    _, lz = llanero(esc, dict(SCARED, head=-25) if gira > 0.5 else dict(STAND, head=-6, a2u=10), 0.0, 0.0,
                    yaw=lerp(math.pi, 0.0, gira), cara="scared" if gira > 0.5 else "neutral", farol=0.7)
    criatura_silbon(esc, 0.15, 1.3, yaw=math.pi, t=t, alto=3.5, inclina=0.35 + 0.45 * abre, brazo=abre, saco=True)
    cam = Camara(ojo=(-2.3, 0.5, -1.5), mira=(0.1, 2.2, 0.9), fov=lerp(64, 58, abre), roll=0.05 * math.sin(t * 25) * abre)
    img = fin(esc.render(cam, L + [lz]), esc, cam, 1.35)
    img = negro(img, seg(t, D * 0.88, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.18 * abre), glitch=0.3 if abre > 0.7 and fi % 3 == 0 else 0.0,
                     flash=((255, 255, 255), 0.45) if D * 0.35 <= t < D * 0.4 else None)

def sombrero(t, D, fi):
    k = ease(min(1, t / D))
    aleja = seg(t, 0.0, D)
    esc, L = mundo(luna_pos=(4.0, 9.0, -60.0), luna_r=3.0, niebla=((44, 48, 66), 6.0, 40.0), amb=0.22)
    esc.add(prisma(0.42, 0.42, 0.03, (150, 120, 80), n=10), cadena(mover(0.25, 0.04, -2.5), rot_z(0.12)))      # el sombrero en el camino
    esc.add(prisma(0.17, 0.19, 0.16, (150, 120, 80), n=8), cadena(mover(0.24, 0.2, -2.5), rot_z(0.12)))
    _caja_en(esc, -0.6, 0.0, -2.15, -0.42, 0.12, -1.85, (40, 36, 30))                                              # el farol volcado, apagado
    criatura_silbon(esc, 0.2, lerp(-9.0, -14.0, aleja), yaw=math.pi, t=t, alto=3.4, paso=t * 0.8, saco=True, ojos=0.0)
    cam = Camara(ojo=(lerp(0.9, 0.7, k), 1.1, lerp(1.8, 1.4, k)), mira=(0.1, 0.25, -6.0), fov=50)
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    img = negro(img, seg(t, D * 0.9, D))
    return img, dict(grain=9)

def final(t, D, fi):
    esc, L = mundo(luna_pos=(-4.0, 16.0, -50.0), luna_r=3.4)
    criatura_silbon(esc, 0.0, -6.0, yaw=0.0, t=t, inclina=0.3)
    cam = Camara(ojo=(0.6, 0.8, 1.0), mira=(0.0, 2.4, -6.0), fov=55)
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t))

ESCENA_FN = dict(arranque=arranque, llano=llano, arriero=arriero, cerca=cerca, lejos=lejos, detras=detras, sombrero=sombrero, final=final)
PAUSA = dict(arranque=0.3, llano=0.2, arriero=0.2, cerca=0.3, lejos=0.4, detras=0.4, sombrero=0.5, final=1.3)
