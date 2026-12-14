"""LEYENDAS 7 — Grýla (Islandia, especial Navidad; el encuentro, en una granja islandesa en la Nochebuena de 1996).
Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guionleyenda7")

VCX, VCY = (VEN_X0 + VEN_X1) / 2, (VEN_Y0 + VEN_Y1) / 2     # centro de la ventana
PX = -1.3                                                   # centro de la puerta

def mundo(vela_on=1.0, puerta=0.0, t=0.0, **kw):
    esc = escena(niebla=((18, 24, 46), 10.0, 62.0), amb=0.16)
    L = granja_islandia(esc, vela_on=vela_on, puerta=puerta, t=t, **kw)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def gryla_ventana(esc, t, z=0.62, y=VCY + 0.02, sonrisa=0.6, ojos=1.0, boca=0.0, ladea=0.0):
    """la cabeza de Grýla asomada a la ventana desde fuera, mirando hacia dentro; los dedos agarran la repisa"""
    H_ = cadena(mover(VCX, y, z), rot_y(math.pi), rot_x(0.08), rot_z(ladea))
    c = cabeza_gryla(esc, H_, t=t, ojos=ojos, sonrisa=sonrisa, boca=boca)
    for lado in (-1, 1):                                                                 # dedos huesudos sobre la repisa
        for f in range(4):
            x0 = VCX + lado * (0.42 + f * 0.07)
            segmento(esc, (x0, VEN_Y0 + 0.02, 0.35), (x0, VEN_Y0 + 0.05, 0.08), 0.03, 0.025, PIEL_GRY, n=4, sesgo=0.05)
            segmento(esc, (x0, VEN_Y0 + 0.05, 0.08), (x0, VEN_Y0 - 0.02, -0.04), 0.025, 0.008, (70, 56, 44), n=4, sesgo=0.06)
    return c

CARAS = [(0.62, 1.2, 0.85), (1.45, 1.95, 0.8), (0.9, 1.9, 0.9), (1.5, 1.25, 0.85), (1.05, 1.45, 0.95), (0.55, 1.9, 0.75),
         (1.25, 1.12, 0.8), (0.8, 1.55, 0.8), (1.6, 1.6, 0.75), (1.2, 2.05, 0.75), (0.5, 1.5, 0.75), (1.35, 1.6, 0.8), (0.95, 1.12, 0.8)]

def caras_ventana(esc, n, t, zf=0.3):
    """las n primeras caritas de los muchachos de Yule asomadas a la ventana (desde fuera, mirando hacia dentro)"""
    for i in range(min(n, len(CARAS))):
        x, y, s = CARAS[i]
        cabeza_duende(esc, x, y, zf + 0.04 * (i % 3), yaw=math.pi, s=s, t=t, semilla=i, ojos=0.85 + 0.15 * math.sin(t * 5 + i))

def contador(img, n, p=1.0, col=(255, 214, 0), y=520):
    """número grande que cuenta las caras"""
    if n <= 0 or p <= 0: return img
    d = ImageDraw.Draw(img)
    d.text((W / 2, y), str(n), font=font(int(230 * p) + 1), fill=col, anchor="mm", stroke_width=16, stroke_fill=(0, 0, 0))
    return img

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: desde dentro, la cara enorme de Grýla llena la ventana, iluminada por la vela de la repisa"""
    k = ease(min(1, t / D))
    esc, L = mundo(t=t, arbol=False)
    c = gryla_ventana(esc, t, sonrisa=lerp(0.55, 1.0, ease(seg(t, D * 0.4, D * 0.9))), ojos=0.85 + 0.15 * math.sin(t * 6))
    cam = Camara(ojo=(VCX + 0.04 * math.sin(t * 1.1), VCY - 0.05, lerp(-2.15, -1.9, k)), mira=(VCX, VCY + 0.12, 0.3), fov=48,
                 roll=0.012 * math.sin(t * 0.8))
    L = L + [Luz((VCX - 0.2, VEN_Y0 + 0.3, -0.15), (255, 190, 120), 1.6, fuerza=0.6),           # la vela, de cara
             Luz((VCX + 0.3, VCY + 0.2, -0.7), (255, 220, 180), 2.2, fuerza=0.3)]
    img = fin(esc.render(cam, L), esc, cam, 1.1, 0.9)
    def rot(im):
        im = nieve(im, t, n=40, p=1.0)
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=330, t=t)
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.04))

def granja(t, D, fi):
    """la granja roja en la nieve, con la aurora; Andrés llega por el sendero; a lo lejos, en el monte, dos ojos que brillan"""
    k = seg(t, 0, D)
    esc, L = mundo(t=t)
    az = lerp(9.0, 4.0, k)
    andres(esc, walk(t, 0.7, 0.7), -0.9, az, yaw=math.pi)
    criatura_gryla(esc, -8.5, -17.0, yaw=0.45, alto=13.0, t=t, ojos=1.0, sonrisa=0.8)
    cam = Camara(ojo=(lerp(3.4, 3.0, ease(k)), 1.9, lerp(15.0, 13.5, ease(k))), mira=(-1.6, 3.4, -4.0), fov=lerp(62, 58, ease(k)))
    L = L + [Luz((-6.5, 13.0, -11.0), (230, 220, 255), 9.0, fuerza=0.9)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    def rot(img):
        img = nieve(img, t, n=70)
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.25, 0.65))
        if p > 0:
            bandera(img, "IS", W / 2 + int(225 * p), 290, int(120 * p) + 1, ondea=1.0, t=t)
            d.text((W / 2 - 70 * p, 330), tr("ISLANDIA"), font=font(int(110 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            d.text((W / 2, 435), tr("NOCHEBUENA · 1996"), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def caras(t, D, fi):
    c1 = D * 0.55
    if t < c1:                                                    # por encima del hombro de Andrés: van apareciendo caritas
        k = seg(t, 0, c1)
        n = int(1 + 8 * k)
        esc, L = mundo(t=t)
        andres(esc, dict(STAND, head=-5), VCX - 0.95, -2.4, yaw=0.3)
        caras_ventana(esc, n, t)
        cam = Camara(ojo=(VCX - 1.35, 1.8, lerp(-3.9, -3.6, k)), mira=(VCX - 0.1, 1.5, 0.0), fov=48)
        L = L + [Luz((VCX, 1.6, 0.9), (255, 200, 140), 2.2, fuerza=0.8)]
        img = fin(esc.render(cam, L), esc, cam, 1.35)
        return img, dict(grain=8, overlay=lambda im: contador(im, n, 0.8 + 0.2 * math.sin(t * 9)))
    k = ease(seg(t, c1, D))                                       # la ventana llena: trece
    n = min(13, int(9 + 5 * seg(t, c1, D * 0.9)))
    esc, L = mundo(t=t)
    caras_ventana(esc, n, t)
    cam = Camara(ojo=(VCX, VCY - 0.1, lerp(-1.9, -1.55, k)), mira=(VCX, VCY - 0.12, 0.3), fov=50, roll=0.01 * math.sin(t * 7))
    L = L + [Luz((VCX, VEN_Y0 + 0.3, -0.2), (255, 200, 140), 2.0, fuerza=0.9), Luz((VCX, VCY, 0.9), (200, 220, 255), 2.0, fuerza=0.5)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=9, overlay=lambda im: contador(nieve(im, t, n=30), n, 1.0, col=(255, 214, 0) if n < 13 else (255, 60, 60)))

def puerta(t, D, fi):
    """tocan: la puerta tiembla; Andrés va y abre; fuera, en la nieve, unos harapos enormes y una pezuña"""
    k = seg(t, 0, D)
    golpe = 0.02 * math.sin(t * 60) * (1 - seg(t, 0.0, D * 0.35))
    ab = ease(seg(t, D * 0.62, D * 0.88))
    esc, L = mundo(t=t, puerta=max(0.0, golpe) + ab)
    ax, az = lerp(-0.1, PX + 0.3, ease(seg(t, D * 0.2, D * 0.6))), lerp(-2.0, -1.0, ease(seg(t, D * 0.2, D * 0.6)))
    andres(esc, walk(t, 0.6, 0.6) if D * 0.2 < t < D * 0.6 else dict(STAND, a2u=60 * ab), ax, az, yaw=math.atan2(PX - ax + 1e-3, 0.5 - az) if t < D * 0.6 else 0.0)
    criatura_gryla(esc, PX, 2.4, yaw=math.pi, alto=5.0, t=t, saco=False)
    cam = Camara(ojo=(lerp(1.3, 1.0, k), 1.7, -3.9), mira=(PX, 1.2, 0.0), fov=54)
    L = L + [Luz((PX, 1.6, 1.2), (220, 200, 180), 3.2, fuerza=1.0 * ab)]
    img = fin(esc.render(cam, L), esc, cam, 1.1, 0.9)
    return img, dict(grain=8, glitch=0.15 if (t < D * 0.3 and fi % 5 == 0) else 0.0)

def gryla(t, D, fi):
    c1 = D * 0.45
    if t < c1:                                                    # por encima del hombro de Andrés: la cara baja hasta la puerta
        k = ease(seg(t, 0, c1 * 0.85))
        esc, L = mundo(t=t, puerta=1.0)
        andres(esc, dict(STAND, head=12, a1u=30, a2u=30), PX + 0.1, -1.05, yaw=0.0, cara="scared")
        H_ = cadena(mover(PX, lerp(2.9, 1.45, k), 1.1), rot_y(math.pi), rot_x(0.25 * (1 - k)))
        cabeza_gryla(esc, H_, t=t, sonrisa=0.7, ojos=1.0)
        esc.add(prisma(0.9, 1.4, 2.4, (64, 52, 44), n=8), mover(PX, 2.4, 2.4))                    # el cuerpo, detrás
        cam = Camara(ojo=(PX + 0.55, 1.85, -2.6), mira=(PX, 1.4, 0.5), fov=50)
        L = L + [Luz((PX, 1.5, -0.3), (255, 196, 130), 2.6, fuerza=1.0)]
        img = fin(esc.render(cam, L), esc, cam, 1.3)
        return img, dict(grain=9, overlay=lambda im: nieve(im, t, n=30))
    k = ease(seg(t, c1, D))                                       # primer plano: abre la boca
    esc, L = mundo(t=t, puerta=1.0)
    H_ = cadena(mover(PX, 1.45, 1.1), rot_y(math.pi))
    c = cabeza_gryla(esc, H_, t=t, sonrisa=1.0, boca=ease(seg(t, c1 + 0.3, D * 0.8)), ojos=1.0)
    cam = Camara(ojo=(PX + 0.02 * math.sin(t * 20), 1.38, lerp(-0.9, -0.55, k)), mira=(PX, 1.35, 1.0), fov=50, roll=0.02 * math.sin(t * 9))
    L = L + [Luz((PX, 1.4, 0.0), (255, 200, 140), 2.2, fuerza=1.1), Luz((PX, 0.9, 0.3), (255, 60, 60), 1.6, fuerza=0.4 * k)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    img = negro(img, seg(t, D * 0.93, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.12 * k), flash=((255, 255, 255), 0.45) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

def catorce(t, D, fi):
    """un año después: la ventana vacía (la vela apagada); se asoman catorce caras… la última es la de Andrés, pálido y sonriendo"""
    c1 = D * 0.5
    if t < c1:
        k = seg(t, 0, c1)
        n = min(13, int(1 + 13 * k))
        esc, L = mundo(t=t, vela_on=0.25, arbol=False)
        caras_ventana(esc, n, t)
        cam = Camara(ojo=(VCX - 0.3, 1.6, lerp(-3.2, -2.6, k)), mira=(VCX, 1.5, 0.0), fov=50)
        L = L + [Luz((VCX, VCY, 0.9), (200, 220, 255), 2.4, fuerza=0.7), Luz((VCX, VCY, -0.6), (255, 220, 180), 2.0, fuerza=0.5)]
        img = fin(esc.render(cam, L), esc, cam, 1.35)
        return img, dict(grain=8, overlay=lambda im: contador(nieve(im, t, n=30), n))
    k = ease(seg(t, c1, D * 0.85))
    esc, L = mundo(t=t, vela_on=0.25, arbol=False)
    caras_ventana(esc, 13, t, zf=0.42)
    cabeza_duende(esc, VCX, VCY - 0.02, 0.2, yaw=math.pi, s=1.25, t=t, semilla=99, andres=True, ojos=1.0, sonrisa=lerp(0.3, 1.0, k))
    cam = Camara(ojo=(VCX, VCY - 0.02, lerp(-1.6, -0.75, k)), mira=(VCX, VCY - 0.05, 0.3), fov=48)
    L = L + [Luz((VCX, VCY - 0.1, -0.4), (255, 236, 220), 1.8, fuerza=1.0), Luz((VCX, VCY, 0.9), (200, 220, 255), 2.4, fuerza=0.5)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=9, tint=((255, 0, 30), 0.08), overlay=lambda im: contador(nieve(im, t, n=30), 14, ease_back(seg(t, c1, c1 + 0.3)), col=(255, 50, 50)))

def final(t, D, fi):
    esc, L = mundo(t=t)
    criatura_gryla(esc, 3.0, -8.5, yaw=-0.25, alto=7.5, t=t, ojos=1.0, sonrisa=0.9)
    cam = Camara(ojo=(2.0, 1.9, 9.0), mira=(0.5, 3.6, -3.0), fov=58)
    L = L + [Luz((3.0, 7.0, -4.5), (255, 220, 170), 5.0, fuerza=0.7)]
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(nieve(im, t, n=50), G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, granja=granja, caras=caras, puerta=puerta, gryla=gryla, catorce=catorce, final=final)
PAUSA = dict(arranque=0.2, granja=0.15, caras=0.2, puerta=0.2, gryla=0.35, catorce=0.35, final=1.1)
