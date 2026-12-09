"""LEYENDAS 5 — La Misa de las Ánimas (España y Colombia; el encuentro, en un pueblo de Boyacá en la Nochebuena de 1978).
Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guionleyenda5")

XS = (1.3, 2.45, 3.55)                       # sitios en cada banca (x, a cada lado del pasillo)

def mundo(velas=1.0, puerta=0.0, t=0.0, dia=0.0, exterior=False):
    esc = escena(niebla=((10, 8, 14), 5.0, 26.0) if not exterior else ((12, 14, 26), 12.0, 70.0), amb=0.08)
    L = iglesia(esc, velas=velas, puerta=puerta, t=t, dia=dia, exterior=exterior)
    return esc, L

def gente(esc, t, filas=range(10), gira=0.0, ojos=1.0, salta=(), lucia_en=None, cerca=None, gira_fn=None, velas=True):
    """llena las bancas de difuntos. salta: sitios (fila, lado, i) vacíos. gira_fn(fila, lado, i) -> giro de cabeza."""
    caras = {}
    for f in filas:
        zb = banca_z(f)
        for s in (-1, 1):
            for i, x in enumerate(XS):
                if (f, s, i) in salta: continue
                if lucia_en == (f, s, i): continue
                if cerca is not None and abs(zb - cerca[1]) < 0.5 and abs(s * x - cerca[0]) < 0.4: continue
                sem = f * 7 + i * 3 + (s > 0)
                g = gira_fn(f, s, i) if gira_fn else gira
                caras[(f, s, i)] = anima(esc, s * x + 0.05 * math.sin(sem), zb, t=t, gira=g, ojos=ojos, semilla=sem,
                                         vela_=velas and (sem % 5 == 1), alto=0.96 + 0.06 * ((sem * 5) % 3) / 2)
    return caras

def centro(Mc, dy=0.0):
    return tuple((Mc @ np.array([0, dy, 0, 1.0]))[:3])

def fin(img, esc, cam, k=1.15, g=0.9):
    return aclarar(etiquetas(img, esc, cam), k, g)

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: primer plano de una difunta con mantilla, a la luz de su vela; detrás, las bancas llenas"""
    k = ease(min(1, t / D))
    esc, L = mundo(t=t)
    gente(esc, t, filas=range(3, 9))
    Mc = anima(esc, -1.3, banca_z(2), yaw=math.pi + 0.0, t=t, mujer=True, semilla=4, vela_=True, ojos=0.8 + 0.2 * math.sin(t * 5),
               gira=math.pi + 0.05 * math.sin(t * 0.7), boca=0.25 + 0.35 * ease(seg(t, D * 0.5, D)))
    cx, cy, cz = centro(Mc)
    dist = lerp(1.35, 1.1, k)
    cam = Camara(ojo=(cx + 0.03 * math.sin(t * 1.1), cy - 0.02, cz + dist), mira=(cx, cy + 0.02, cz), fov=42, roll=0.012 * math.sin(t * 0.8))
    L = L + [Luz((cx + 0.08, cy - 0.5, cz + 0.45), (255, 170, 90), 1.6, fuerza=0.9),           # la vela, desde abajo
             Luz((cx - 0.6, cy + 0.4, cz + 0.6), (120, 140, 220), 2.0, fuerza=0.35)]
    img = fin(esc.render(cam, L), esc, cam)
    def rot(im):
        if t < 2.9: im = rotulo_leyenda(im, G.NOMBRE, G.PAISES, p=1.0, y=270, t=t, regla=G.REGLA0)
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.05))

def plaza(t, D, fi):
    """la plaza del pueblo: Lucía cruza hacia la iglesia; la puerta, entornada, deja salir la luz de las velas"""
    k = seg(t, 0, D)
    esc, L = mundo(puerta=0.55, t=t, exterior=True)
    gente(esc, t, filas=range(4))                                  # por la puerta abierta se ven las bancas llenas
    lz = lerp(11.0, 6.5, k)
    lucia(esc, walk(t, 0.9, 0.9), -0.25, lz, yaw=math.pi)
    L = L + [Luz((-0.25, 2.2, lz + 2.0), (150, 160, 210), 4.0, fuerza=0.5)]
    cam = Camara(ojo=(lerp(1.6, 1.2, ease(k)), 2.0, lerp(17.0, 13.0, ease(k))), mira=(0.3, 3.4, -2.0), fov=62)
    img = fin(esc.render(cam, L), esc, cam)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.25, 0.65))
        if p > 0:
            bandera(img, "CO", W / 2 + int(190 * p), 290, int(120 * p) + 1, ondea=1.0, t=t)
            d.text((W / 2 - 60 * p, 330), tr("BOYACÁ"), font=font(int(110 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            d.text((W / 2, 435), tr("COLOMBIA · NOCHEBUENA 1978"), font=font(int(58 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def llena(t, D, fi):
    """desde la puerta: todas las bancas llenas, de espaldas; al final, uno de la última fila gira la cabeza del todo"""
    k = ease(seg(t, 0, D))
    esc, L = mundo(puerta=1.0, t=t)
    g = math.pi * ease(seg(t, D * 0.55, D * 0.85))
    gente(esc, t, filas=range(10), gira_fn=lambda f, s, i: g if (f, s, i) == (9, -1, 0) else 0.0)
    lucia(esc, dict(STAND, head=4), 0.4, lerp(-1.0, -1.7, k), yaw=math.pi)
    cam = Camara(ojo=(0.95, 2.15, lerp(0.5, -0.4, k)), mira=(-0.3, 1.2, -9.0), fov=lerp(62, 56, k))
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 * seg(t, D * 0.7, D)))

def caras(t, D, fi):
    c = D * 0.55
    if t < c:                                                     # de lado a lado por delante de una banca: caras grises, quietas
        k = ease(seg(t, 0, c))
        esc, L = mundo(t=t)
        cs = gente(esc, t, filas=range(3, 10), velas=False)
        zb = banca_z(3)
        cx = lerp(-3.6, -1.2, k)
        cam = Camara(ojo=(cx, 1.2, zb - 0.62), mira=(cx + 0.15, 1.14, zb + 0.3), fov=56)
        L = L + [Luz((cx, 0.9, zb - 0.5), (255, 170, 100), 2.4, fuerza=0.6)]
        img = fin(esc.render(cam, L), esc, cam)
        return img, dict(grain=9)
    k = ease(seg(t, c, D))                                        # desde el altar: todos miran hacia aquí; Lucía, sola en la puerta
    esc, L = mundo(puerta=1.0, t=t)
    gente(esc, t, filas=range(10), ojos=0.5 + 0.5 * k)
    lucia(esc, dict(STAND, head=4, a1u=30, a2u=-30), 0.0, -0.5, yaw=0.0, cara="scared")
    cam = Camara(ojo=(0.0, lerp(2.9, 2.6, k), -13.6), mira=(0.0, 1.0, -2.0), fov=lerp(60, 50, k))
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=9, flash=((255, 255, 255), 0.3) if t < c + 0.08 else None)

def mira(t, D, fi):
    c1, c2 = D * 0.32, D * 0.6
    if t < c1:                                                    # corre por el pasillo hacia la puerta
        k = seg(t, 0, c1)
        esc, L = mundo(puerta=1.0, t=t)
        gente(esc, t, filas=range(10))
        lz = lerp(-6.5, -2.0, k)
        lucia(esc, run(t, 0.9), 0.0, lz, yaw=0.0, cara="scared")
        cam = Camara(ojo=(0.5, 1.6, lz + 2.6), mira=(0.0, 1.2, lz - 2.0), fov=58, roll=0.02 * math.sin(t * 16))
        img = fin(esc.render(cam, L), esc, cam)
        return img, dict(grain=9)
    if t < c2:                                                    # en la puerta mira atrás: todos han girado la cabeza hacia ella
        k = ease(seg(t, c1, c2))
        esc, L = mundo(puerta=1.0, t=t)
        gente(esc, t, filas=range(10), gira=math.pi * ease(seg(t, c1, c1 + 0.35)), ojos=1.0)
        cab = lucia(esc, dict(STAND, head=6, a1u=20, a2u=-20), 0.1, 0.2, yaw=math.pi + 0.3)
        cam = Camara(ojo=(0.9, 1.85, lerp(1.6, 1.3, k)), mira=(-0.3, 1.3, -6.0), fov=56)
        img = fin(esc.render(cam, L), esc, cam)
        return img, dict(grain=10, tint=((255, 0, 30), 0.06 * k))
    k = ease(seg(t, c2, D))                                       # una de ellas, de pie justo delante: "Siéntate, Lucía"
    esc, L = mundo(puerta=1.0, t=t, velas=1.0 - 0.3 * (fi % 11 == 0))
    gente(esc, t, filas=range(10), gira=math.pi)
    Mc = anima(esc, 0.05, -0.75, yaw=0.0, t=t, mujer=True, semilla=6, de_pie=True, boca=0.5 + 0.5 * abs(math.sin(t * 9)),
               ojos=1.0, alto=1.02)
    cx, cy, cz = centro(Mc)
    cam = Camara(ojo=(cx + 0.02, cy - 0.03, cz + lerp(0.95, 0.68, k)), mira=(cx, cy - 0.06, cz), fov=44, roll=0.02 * math.sin(t * 20))
    L = L + [Luz((cx + 0.3, cy - 0.3, cz + 0.8), (120, 140, 220), 2.2, fuerza=0.55)]
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=10, tint=((255, 0, 30), 0.14), flash=((255, 255, 255), 0.45) if t < c2 + 0.08 else None,
                     glitch=0.2 if fi % 6 == 0 else 0.0)

def siguiente(t, D, fi):
    """un año después: en la primera banca, entre los difuntos, Lucía (pálida, con su ruana roja)"""
    k = ease(seg(t, 0, D))
    esc, L = mundo(t=t)
    gente(esc, t, filas=range(10), lucia_en=(0, -1, 0))
    Mc = lucia(esc, None, -XS[0], banca_z(0), yaw=math.pi, sentada=True, muerta=True, t=t, gira=0.0)
    cx, cy, cz = centro(Mc)
    cam = Camara(ojo=(lerp(cx + 1.2, cx + 0.03, k), lerp(cy + 0.35, cy - 0.02, k), lerp(cz - 3.6, cz - 0.95, k)), mira=(cx, cy - 0.06, cz), fov=lerp(56, 44, k))
    L = L + [Luz((cx + 0.2, cy - 0.4, cz - 0.6), (255, 170, 100), 2.0, fuerza=0.6 * k)]
    img = fin(esc.render(cam, L), esc, cam)
    img = negro(img, seg(t, D * 0.93, D))
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.15, 0.5)) * (1 - seg(t, D * 0.45, D * 0.55))
        if p > 0:
            d.text((W / 2, 340), tr("NOCHEBUENA · 1979"), font=font(int(84 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def final(t, D, fi):
    esc, L = mundo(t=t)
    gente(esc, t, filas=range(10), ojos=1.0)
    cam = Camara(ojo=(0.0, 2.7, -13.6), mira=(0.0, 1.2, -3.0), fov=56)
    img = fin(esc.render(cam, L), esc, cam)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, plaza=plaza, llena=llena, caras=caras, mira=mira, siguiente=siguiente, final=final)
PAUSA = dict(arranque=0.3, plaza=0.2, llena=0.3, caras=0.3, mira=0.4, siguiente=0.5, final=1.3)
