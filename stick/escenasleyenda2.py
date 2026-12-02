"""LEYENDAS 2 — La Pascualita (Chihuahua, México). Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guionleyenda2")

PX, PY, PZ = POS_PASCUALITA
JZ = 1.5                                   # Julián camina por la banqueta a esta z

def mundo(luz=1.0, dia=0.0, farola_on=1.0, parpadeo=1.0):
    if dia > 0: esc = escena(niebla=(tuple(int(lerp(a, b, dia)) for a, b in zip((20, 18, 28), (78, 86, 104))), 9.0, 45.0), amb=lerp(0.13, 0.3, dia))
    else: esc = escena(niebla=((20, 18, 28), 9.0, 42.0), amb=0.13)
    L = tienda_novias(esc, luz=luz, dia=dia, farola_on=farola_on, parpadeo=parpadeo)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def parp(t, fi):                             # el foco del escaparate tiembla un poco
    return 1.0 - 0.5 * (fi % 23 == 0) - 0.3 * (fi % 37 == 5)

# ---------- escenas ----------
def arranque(t, D, fi):
    a = ease(seg(t, 2.0, 3.0))                                     # baja a las manos (las venas)
    b = ease(seg(t, D * 0.72, D))                                  # y vuelve a la cara
    esc, L = mundo(parpadeo=parp(t, fi))
    H_, manos = criatura_pascualita(esc, t=t, mira=lerp(0.0, 0.7, a) * (1 - b), cabeza=0.06 * math.sin(t * 0.7))
    k = ease(min(1, t / 2.0))
    ojo = (lerp(-1.2, -1.32, k), lerp(1.6, 1.7, k), lerp(2.1, 1.8, k))
    mira = (PX, lerp(2.05, 1.95, k), PZ)
    if a > 0: ojo = tuple(lerp(o, n, a) for o, n in zip(ojo, (PX + 0.15, 1.8, PZ + 0.85))); mira = tuple(lerp(m, n, a) for m, n in zip(mira, (PX, 1.7, PZ + 0.2)))
    if b > 0: ojo = tuple(lerp(o, n, b) for o, n in zip(ojo, (PX + 0.05, 2.33, PZ + 0.62))); mira = tuple(lerp(m, n, b) for m, n in zip(mira, (PX, 2.32, PZ)))
    cam = Camara(ojo=ojo, mira=mira, fov=lerp(lerp(lerp(44, 48, k), 44, a), 38, b))
    L = L + [Luz((PX + 0.3, 1.2, PZ + 0.9), (120, 140, 190), 2.2, fuerza=0.5)]          # luz fría desde abajo
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    img = venas(img, cam, manos, p=seg(t, 2.6, 3.4) * (1 - b), col=(110, 60, 150))
    def rot(im):
        if t < 2.3: im = rotulo_leyenda(im, G.NOMBRE, G.PAISES, p=1.0, y=300, t=t, regla=G.REGLA0)
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.07))

def tienda(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(parpadeo=parp(t, fi))
    criatura_pascualita(esc, t=t, mira=0.8)
    cam = Camara(ojo=(lerp(4.0, 3.0, k), lerp(2.4, 2.1, k), lerp(10.0, 8.0, k)), mira=(-0.6, 2.1, -0.5), fov=52)
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.2, 0.6))
        if p > 0:
            d.text((W / 2, 1150), tr("CHIHUAHUA"), font=font(int(104 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            d.text((W / 2, 1245), tr("MÉXICO"), font=font(int(62 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
            banderas(img, G.PAISES, W / 2, 1295, w=int(110 * p) + 1, t=t)
        return img
    return img, dict(grain=8, overlay=rot)

def velador_(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(parpadeo=parp(t, fi))
    criatura_pascualita(esc, t=t, mira=lerp(0.9, 0.3, k), cabeza=lerp(0.25, 0.1, k))
    jx = lerp(2.6, 0.6, seg(t, 0, D))
    _, lz = velador(esc, walk(t, 0.6, 0.6), jx, JZ, yaw=-math.pi / 2, apunta=(-1, -0.35, -0.3))
    cam = Camara(ojo=(jx + 0.8, 1.65, JZ + 2.8), mira=(jx - 1.0, 1.6, JZ - 0.6), fov=54)
    img = fin(esc.render(cam, L + [lz, Luz((jx + 0.6, 2.6, JZ + 1.2), (140, 150, 200), 3.5, fuerza=0.6)]), esc, cam, 1.35)
    return img, dict(grain=8)

def regla(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(parpadeo=parp(t, fi))
    criatura_pascualita(esc, t=t, mira=0.2, cabeza=0.12)
    _, lz = velador(esc, dict(STAND, head=6, a2u=40, a2l=30), -0.55, JZ, yaw=math.pi - 0.3, apunta=(-0.4, -0.3, -1))
    cam = Camara(ojo=(lerp(0.9, 0.6, k), 1.85, lerp(4.2, 3.6, k)), mira=(PX + 0.2, 1.95, PZ), fov=48)   # desde la calle, detrás de Julián
    img = fin(esc.render(cam, L + [lz]), esc, cam, 1.35)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.4, 0.8))
        if p > 0:
            s = 0.6 + 0.4 * p
            d.text((W / 2, 300), tr("LA REGLA"), font=font(int(112 * s)), fill=(235, 40, 40), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
            for i, ln in enumerate((tr("SI TE MIRA…"), tr("NO LE SOSTENGAS"), tr("LOS OJOS"))):
                d.text((W / 2, 420 + i * 92 * s), ln, font=font(int(80 * s)), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def mirada(t, D, fi):
    corte = D * 0.48
    esc, L = mundo(parpadeo=parp(t, fi))
    if t < corte:                                                  # sus ojos lo siguen
        k = seg(t, 0.2, corte * 0.9)
        criatura_pascualita(esc, t=t, mira=lerp(1.0, -1.0, ease(k)), cabeza=lerp(0.2, -0.18, ease(k)))
        cam = Camara(ojo=(PX + 0.04, 2.34, PZ + lerp(0.62, 0.5, k)), mira=(PX, 2.33, PZ), fov=38)
        img = fin(esc.render(cam, L), esc, cam, 1.35)
        return img, dict(grain=8)
    k = ease(seg(t, corte, D))                                     # Julián se queda mirándola
    criatura_pascualita(esc, t=t, mira=-0.6)
    _, lz = velador(esc, dict(STAND, head=-3, a2u=40, a2l=30), -1.0, JZ, yaw=math.pi, cara="neutral", apunta=(0.1, -0.6, -1))
    cam = Camara(ojo=(-0.95 + 0.03 * math.sin(t * 2), 1.78, JZ - lerp(1.15, 0.9, k)), mira=(-1.0, 1.74, JZ), fov=40)
    img = fin(esc.render(cam, L + [lz]), esc, cam, 1.4)
    return img, dict(grain=9, tint=((255, 0, 30), 0.08 * k))

def parpadeo(t, D, fi):
    c1, c2, c3 = D * 0.28, D * 0.38, D * 0.68
    if t < c1:                                                     # parpadea
        esc, L = mundo()
        pp = ease(seg(t, c1 * 0.45, c1 * 0.75)) - ease(seg(t, c1 * 0.8, c1))
        criatura_pascualita(esc, t=t, mira=0.0, parpado=max(0.0, pp))
        cam = Camara(ojo=(PX, 2.345, PZ + 0.42), mira=(PX, 2.335, PZ), fov=34)
        img = fin(esc.render(cam, L), esc, cam, 1.35)
        return img, dict(grain=9)
    if t < c2:                                                     # se va la luz
        esc, L = mundo(luz=0.0)
        _, lz = velador(esc, dict(STAND, head=-3, a2u=40, a2l=30), -1.0, JZ, yaw=math.pi, linterna=0.25 * (fi % 3 == 0), apunta=(0.1, -0.4, -1))
        cam = Camara(ojo=(-0.55, 1.75, JZ + 1.6), mira=(PX, 1.6, PZ), fov=50)
        img = fin(esc.render(cam, L + ([lz] if lz else [])), esc, cam, 1.0)
        return img, dict(grain=12, glitch=0.3)
    if t < c3:                                                     # el escaparate, vacío
        k = ease(seg(t, c2, c3))
        esc, L = mundo(luz=0.6 + 0.4 * (fi % 5 != 0))
        _, lz = velador(esc, dict(STAND, head=-10, a1u=50, a1l=70, a2u=50, a2l=60) if k > 0.4 else dict(STAND, head=-3, a2u=40, a2l=30), -1.0, JZ, yaw=math.pi, cara="scared",
                        apunta=(0.1, -0.2, -1))
        cam = Camara(ojo=(-0.5, 1.8, JZ + lerp(1.6, 1.2, k)), mira=(PX, 1.6, PZ), fov=50)
        img = fin(esc.render(cam, L + [lz]), esc, cam, 1.35)
        return img, dict(grain=10)
    k = ease(seg(t, c3, D))                                        # está detrás de él
    esc, L = mundo(luz=0.7)
    _, lz = velador(esc, dict(STAND, head=-12, a1u=55, a1l=80, a2u=55, a2l=70), -1.0, JZ, yaw=math.pi, cara="scared", apunta=(0, -0.3, -1))
    criatura_pascualita(esc, x=-1.0 + 0.3, y=0.25, z=JZ + 0.45, yaw=math.pi, t=t, mira=0.0, cabeza=-0.3, brazo=lerp(0.2, 0.5, k), ramo=False)
    cam = Camara(ojo=(-0.9, 1.82, JZ - lerp(1.5, 1.15, k)), mira=(-0.8, 1.8, JZ + 0.3), fov=lerp(50, 44, k), roll=0.03 * math.sin(t * 22) * k)
    img = fin(esc.render(cam, L + [lz, Luz((-0.85, 1.9, JZ - 0.6), (150, 170, 230), 2.5, fuerza=0.7)]), esc, cam, 1.4)
    img = negro(img, seg(t, D * 0.93, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2), flash=((255, 255, 255), 0.5) if c3 <= t < c3 + 0.1 else None,
                     glitch=0.25 if fi % 4 == 0 else 0.0)

def nuevo(t, D, fi):
    k = ease(min(1, t / D))
    esc, L = mundo(luz=0.5, dia=1.0, farola_on=0.0)
    criatura_pascualita(esc, x=-2.35, t=t, mira=lerp(0.6, 0.0, seg(t, D * 0.6, D * 0.8)), cabeza=0.15)
    velador(esc, dict(STAND, a1u=6, a1l=4, a2u=-6, a2l=4, head=-2), -0.75, PZ, yaw=0.0, cara="scared", y=0.7, maniqui=True)
    cam = Camara(ojo=(lerp(-1.2, -1.55, k), lerp(1.7, 1.95, k), lerp(4.8, 3.2, k)), mira=(-1.55, lerp(1.8, 1.95, k), PZ), fov=52)
    img = fin(esc.render(cam, L), esc, cam, 1.25)
    img = negro(img, seg(t, D * 0.9, D))
    return img, dict(grain=8)

def final(t, D, fi):
    esc, L = mundo(parpadeo=parp(t, fi))
    criatura_pascualita(esc, t=t, mira=0.0)
    cam = Camara(ojo=(-1.4, 1.7, 2.6), mira=(PX, 1.9, PZ), fov=50)
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t))

ESCENA_FN = dict(arranque=arranque, tienda=tienda, velador=velador_, regla=regla, mirada=mirada, parpadeo=parpadeo, nuevo=nuevo, final=final)
PAUSA = dict(arranque=0.3, tienda=0.2, velador=0.2, regla=0.3, mirada=0.4, parpadeo=0.4, nuevo=0.5, final=1.3)
