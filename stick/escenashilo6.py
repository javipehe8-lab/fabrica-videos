"""HILOS MALDITOS 6 — "El video de mi abuela muerta le habló a mi hija." Fondo nuevo: la mesa de Nochebuena que no acaba
(hilos.mesa), con una silla roja cada cinco. En el gancho: la abuela Rosa en la tele, plano medio a cámara, con la cara
iluminada y la sonrisa quieta. Piezas nuevas en hilos.py: mesa, silla, abuela, sala_abuela, foto_abuela, tele_video, usb_2d."""
import math
from functools import lru_cache
from motor import *
from motor3d import *
import hilos
from hilos import (tarjeta_post, cabecera_post, tarjeta_edit, sigueme, foto_3d, polaroid, tele_video, usb_2d, silla,
                   SILLA_ROJA)

G = __import__("guionhilo6")

def fondo(fi, figura=None, **kw):
    return hilos.FONDOS[G.FONDO](fi / FPS, figura=figura, **kw)

@lru_cache(None)
def abu(mira=0.0, sonrisa=1.0, cabeza_yaw=0.0, brazo=0.0, cerca=0.55):
    return hilos.foto_abuela(mira=mira, sonrisa=sonrisa, cabeza_yaw=cabeza_yaw, brazo=brazo, cerca=cerca)

@lru_cache(None)
def foto_sofi():
    """polaroid de Sofi (4 años) sentada en su silla roja, en la mesa de Nochebuena, con flash."""
    s = 0.6 * 1.75 / 3.06; y = 0.5 - (L["ul"] + L["ll"] + 6) / 100 * s
    def d(e):
        e.add(plano(6, 6, (90, 62, 42)), mover(0, 0, -1), fondo=True)
        e.add(pared(6, 3, (70, 96, 74)), mover(0, 0, -1.8), fondo=True)
        e.add(prisma(0.3, 0.3, 0.06, (30, 96, 46), n=10), cadena(mover(0.0, 1.6, -1.77), rot_x(math.pi / 2)))   # corona
        silla(e, 0, -1.0, yaw=0.0, col=SILLA_ROJA)
        humano(e, dict(STAND, l1u=90, l1l=-90, l2u=90, l2l=-90, a1u=25, a1l=50, a2u=25, a2l=50), x=0, z=-1.0, y=y, yaw=0.0,
               alto=0.6, ropa=(236, 130, 168), pantalon=(236, 130, 168), pelo=(70, 44, 30), piel=(236, 206, 186))
        for sx in (-1, 1):                                                                                   # mesa a los lados
            e.add(caja(0.9, 0.05, 0.6, (232, 228, 216)), mover(sx * 0.95, 0.74, -0.75))
        return [Luz((0.3, 1.6, 0.8), (255, 236, 210), 5.0, fuerza=0.9)]
    tmp = Escena(); tmp.etiquetas = []; Lz = d(tmp)
    return foto_3d(d, ojo=(0.0, 1.0, 0.7), mira=(0.0, 0.78, -1.0), fov=50, luces=Lz, niebla=((30, 24, 20), 3.0, 10.0), amb=0.35,
                   flash=True, ancho=600, alto=560)

def _min(seg_):
    return f"{seg_ // 60}:{seg_ % 60:02d}"

# ---------- escenas ----------
def titulo(t, D, fi):
    # GANCHO desde el fotograma 0: la abuela en la tele, plano medio, cara iluminada, ojos muy abiertos y sonrisa quieta.
    img = fondo(fi)
    p = lerp(0.94, 1.0, ease_out(seg(t, 0.0, 0.25)))
    def ov(im):
        im = tele_video(im, abu(cerca=0.7), t=t, cy=640, ancho=1000, alto=800, p=p, progreso=0.02, tiempo="0:04")
        return tarjeta_post(im, G.POST, p=p, t=t, cy=1590)
    return img, dict(grain=6, tint=((255, 0, 30), 0.06 * max(0.0, 1 - t)), overlay=ov)

def _hist(fi, figura=None, kw=None, **fx):
    img = fondo(fi, figura=figura, **(kw or {}))
    return img, dict(grain=7, **fx)

def usb(t, D, fi):
    # su foto de siempre y, después, el USB que apareció este año
    img, fx = _hist(fi, dark=0.3)
    k = ease_out(seg(t, 0.0, 0.3)); ku = seg(t, D * 0.5, D * 0.65)
    def ov(im):
        im = polaroid(im, abu(sonrisa=0.5, cerca=0.0), fecha="ROSA · 1939 – 2021", cx=540, cy=680, ang=-4, p=k, ancho=470)
        im = usb_2d(im, "PARA LA CENA\nDE NAVIDAD", t=t, cy=1480, p=ku, ang=6)
        return cabecera_post(im, G.POST)
    fx["overlay"] = ov
    return img, fx

def etiqueta(t, D, fi):
    # la letra de la abuela en la cinta, con círculo rojo
    img, fx = _hist(fi, dark=0.3)
    fx["overlay"] = lambda im: cabecera_post(usb_2d(im, "PARA LA CENA\nDE NAVIDAD", t=t, cy=1450, p=1.0, ang=-3,
                                                   resalta=seg(t, D * 0.3, D * 0.5)), G.POST)
    return img, fx

def saluda(t, D, fi):
    # en la tele: saluda con la mano y los ojos van de silla en silla
    img, fx = _hist(fi)
    mira = (-1.0, 0.0, 1.0, 0.0)[int(seg(t, 0.0, D) * 6) % 4]
    brazo = 1.0 if (t * 2.2) % 1 < 0.5 else 0.7
    sec = int(lerp(40, 360, seg(t, 0, D)))
    fx["overlay"] = lambda im: cabecera_post(tele_video(im, abu(mira=mira, brazo=brazo), t=t, cy=1500, ancho=820, alto=615,
                                                        progreso=lerp(0.05, 0.45, seg(t, 0, D)), tiempo=_min(sec)), G.POST)
    return img, fx

def mantel(t, D, fi):
    # la mesa de esa noche, con el mantel rojo; la tele arriba, pequeña, con la abuela mirando la mesa
    img, fx = _hist(fi, kw=dict(mira_y=0.75))
    fx["overlay"] = lambda im: cabecera_post(tele_video(im, abu(mira=0.0, sonrisa=1.0), t=t, cy=1530, ancho=740, alto=555,
                                                        progreso=lerp(0.5, 0.8, seg(t, 0, D)), tiempo=_min(int(lerp(400, 560, seg(t, 0, D))))), G.POST)
    return img, fx

def silla_roja(t, D, fi):
    # se queda callada, voltea hacia la silla roja… y le habla
    gira = seg(t, D * 0.25, D * 0.4)
    yaw = lerp(0.0, -0.55, ease(gira))
    son = 1.0 if gira < 0.5 else 0.0
    kyaw = round(yaw / 0.11) * 0.11
    glitch = 0.3 if (D * 0.38 < t < D * 0.45 and fi % 2) else 0.0
    img, fx = _hist(fi, glitch=glitch, tint=((255, 0, 30), 0.14 * seg(t, D * 0.4, D * 0.7)))
    fx["overlay"] = lambda im: cabecera_post(tele_video(im, abu(mira=-1.0 if gira > 0 else 0.0, sonrisa=son, cabeza_yaw=kyaw, cerca=0.6),
                                                        t=t, cy=1500, ancho=880, alto=660, progreso=0.97, tiempo="12:41",
                                                        glow=1.0 + 0.3 * math.sin(t * 20) * seg(t, D * 0.4, D * 0.6)), G.POST)
    return img, fx

def hija(t, D, fi):
    # la foto de Sofi en su silla roja (nació en diciembre de 2021) y, abajo, la tele: la abuela sigue mirando
    img, fx = _hist(fi, dark=0.35)
    k = ease_out(seg(t, 0.0, 0.3))
    def ov(im):
        im = polaroid(im, foto_sofi(), fecha="SOFI · NACIÓ 19/12/2021", cx=540, cy=650, ang=3, p=k, ancho=400,
                      resalta=seg(t, D * 0.45, D * 0.6), t=t)
        im = tele_video(im, abu(mira=0.0, sonrisa=0.0, cerca=0.8), t=t, cy=1520, ancho=700, alto=525, progreso=0.98, tiempo="12:44",
                        pausa=True, glow=0.7)
        return cabecera_post(im, G.POST)
    fx["overlay"] = ov
    return img, fx

def final(t, D, fi):
    # EDIT y, debajo, el final nuevo del video: la abuela sonríe a cámara
    img = fondo(fi)
    p = ease_back(seg(t, 0.0, 0.3))
    def ov(im):
        im = tarjeta_edit(im, G.EDIT, G.POST, p=p, t=t, dur=D * 0.7, cy=560)
        kf = seg(t, D * 0.7, D * 0.78)
        if kf > 0: im = tele_video(im, abu(mira=0.0, sonrisa=1.0, cerca=0.7), t=t, cy=1110, ancho=560, alto=420, p=kf,
                                   progreso=1.0, tiempo="13:05")
        return sigueme(im, t, D)
    return img, dict(grain=8, dark=0.35, overlay=ov)

ESCENA_FN = dict(titulo=titulo, usb=usb, etiqueta=etiqueta, saluda=saluda, mantel=mantel, silla=silla_roja, hija=hija, final=final)
PAUSA = dict(titulo=0.3, usb=0.2, etiqueta=0.2, saluda=0.2, mantel=0.2, silla=0.5, hija=0.4, final=2.0)
