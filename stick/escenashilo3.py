"""HILOS MALDITOS 3 — "En el ático de nuestra casa nueva había fotos de nosotros." Fondo: el hueco de una escalera que no
acaba, visto desde arriba (el punto de vista de quien hace las fotos); al fondo del hueco, siempre a la misma distancia, la
cama con la familia dormida. Piezas nuevas en hilos.py: foto_3d, polaroid, cama_doble, anuncio_venta, caja_zapatos."""
import math
from functools import lru_cache
from motor import *
from motor3d import *
import hilos
from hilos import (tarjeta_post, cabecera_post, tarjeta_edit, sigueme, foto_3d, polaroid, cama_doble, anuncio_venta,
                   caja_zapatos, FAMILIA)
from escenarios3d import sentado

G = __import__("guionhilo3")

Y_CAMA = -6.4
def _cama_fondo(esc):
    cama_doble(esc, 0.0, Y_CAMA, -0.75, ocupantes=FAMILIA)

def fondo(fi, cama=True):
    luz = [Luz((0.0, Y_CAMA + 2.2, -0.75), (150, 170, 230), 4.5, fuerza=1.3)] if cama else []
    return hilos.FONDOS[G.FONDO](fi / FPS, figura=_cama_fondo if cama else None, hueco=1.3, luces=luz)

# ---------- fotos (se hacen una vez) ----------
@lru_cache(None)
def foto_dormidos():
    return foto_3d(lambda e: cama_doble(e, 0, 0, 0, ocupantes=FAMILIA), ojo=(0.0, 4.6, 0.5), mira=(0.0, 0.4, -0.15), fov=46, amb=0.22)

@lru_cache(None)
def foto_kinder():
    def d(e):
        e.add(plano(12, 12, (120, 116, 106)), mover(0, 0, 0), fondo=True)
        e.add(pared(10, 2.2, (170, 120, 90)), mover(0, 0, -1.6), fondo=True)
        for k in range(-6, 7): e.add(caja(0.06, 1.4, 0.06, (40, 60, 44), base=True), mover(k * 0.35, 0, -1.2))
        e.add(caja(5.0, 0.06, 0.06, (40, 60, 44)), mover(0, 1.35, -1.2))
        humano(e, STAND, x=0.0, z=0.0, yaw=0.5, ropa=(230, 190, 90), pantalon=(60, 70, 110), pelo=(90, 60, 30), alto=0.62,
               piel=(206, 190, 176))
        e.add(caja(0.26, 0.3, 0.12, (200, 60, 90), base=True), cadena(mover(0, 0, 0), rot_y(0.5), mover(0, 0.48, -0.13)))
    return foto_3d(d, ojo=(3.2, 1.3, 7.5), mira=(0.0, 0.55, 0.0), fov=17, amb=0.55, flash=False,
                   luces=[Luz((2, 6, 4), (255, 244, 220), 20, fuerza=1.2)], niebla=((200, 200, 190), 12, 30))

@lru_cache(None)
def foto_esposa():
    return foto_3d(lambda e: cama_doble(e, 0, 0, 0, ocupantes=[FAMILIA[0]], sabana=(190, 170, 160)),
                   ojo=(-0.45, 1.75, -0.45), mira=(-0.45, 0.5, -0.6), fov=46, amb=0.12)

@lru_cache(None)
def foto_post():
    def d(e):
        e.add(plano(8, 8, (90, 70, 60)), mover(0, 0, 0), fondo=True)
        e.add(caja(1.3, 0.05, 0.7, (110, 80, 56)), mover(0, 0.75, -0.55))
        for sx in (-0.6, 0.6): e.add(caja(0.05, 0.75, 0.6, (90, 66, 46), base=True), mover(sx, 0, -0.55))
        e.add(caja(0.42, 0.02, 0.3, (50, 50, 56)), mover(0, 0.79, -0.5))
        e.add(caja(0.42, 0.28, 0.02, (190, 220, 255)), cadena(mover(0, 0.8, -0.66), rot_x(-0.25), mover(0, 0.14, 0)), emite=True)
        sentado(e, 0.0, 0.05, yaw=math.pi, ropa=(70, 90, 120), pelo=(30, 28, 26), brazos=(-60, -40, 60, 40))
    return foto_3d(d, ojo=(0.35, 2.7, 1.1), mira=(0.0, 0.7, -0.4), fov=55, amb=0.18,
                   luces=[Luz((0, 1.1, -0.5), (180, 210, 255), 2.5, fuerza=1.2)])

# ---------- escenas ----------
def _historia(fi, t, cama=True, **fx):
    img = fondo(fi, cama=cama)
    return img, dict(grain=7, overlay=lambda im: cabecera_post(im, G.POST), **fx)

def titulo(t, D, fi):
    # GANCHO desde el fotograma 0: la polaroid de la familia dormida, hecha desde el techo, con la fecha de anoche,
    # sobre el hueco de la escalera (al fondo, la misma cama). La tarjeta del post ya está encima.
    img = fondo(fi)
    p = lerp(0.94, 1.0, ease_out(seg(t, 0.0, 0.25)))
    def ov(im):
        im = polaroid(im, foto_dormidos(), "29·11·26", cx=540, cy=640, ang=-4 + 1.5 * math.sin(t * 0.8), p=1.0, ancho=500,
                      resalta=seg(t, D * 0.5, D * 0.6), t=t)
        return tarjeta_post(im, G.POST, p=p, t=t, cy=1480)
    return img, dict(grain=6, tint=((255, 0, 30), 0.10 * max(0.0, 1 - t)), overlay=ov)

def barata(t, D, fi):
    img = fondo(fi, cama=False)
    return img, dict(grain=7, dark=0.3, overlay=lambda im: cabecera_post(
        anuncio_venta(im, "$2,900,000", "$1,450,000", t=t, p=seg(t, 0, 0.3), cy=1530), G.POST))

def trampilla(t, D, fi):
    # el punto de vista de alguien que mira hacia abajo… y al fondo, la cama
    img, fx = _historia(fi, t, dark=0.2)
    fx["tint"] = ((255, 0, 30), 0.06 * seg(t, D * 0.6, D))
    return img, fx

def zapatos(t, D, fi):
    img = fondo(fi, cama=False)
    return img, dict(grain=7, dark=0.35, overlay=lambda im: cabecera_post(
        caja_zapatos(im, t=t, cy=1530, p=seg(t, 0, 0.3), abierta=seg(t, D * 0.35, D * 0.6)), G.POST))

def _dos_fotos(im, t, D, k1, k2, res=0.0):
    im = polaroid(im, foto_kinder(), "02·09·22", cx=330, cy=1480, ang=6, p=k1, ancho=400, resalta=res, t=t)
    im = polaroid(im, foto_esposa(), "17·10·22", cx=760, cy=1540, ang=-5, p=k2, ancho=400, resalta=res, t=t)
    return im

def fechas(t, D, fi):
    img = fondo(fi, cama=False)
    return img, dict(grain=7, dark=0.35, overlay=lambda im: cabecera_post(
        _dos_fotos(im, t, D, seg(t, 0.0, 0.3), seg(t, D * 0.3, D * 0.45), res=seg(t, D * 0.75, D * 0.85)), G.POST))

def lejos(t, D, fi):
    img = fondo(fi, cama=False)
    return img, dict(grain=8, dark=0.4, overlay=lambda im: cabecera_post(_dos_fotos(im, t, D, 1.0, 1.0, res=1.0), G.POST))

def ultima(t, D, fi):
    img = fondo(fi)
    k = ease_out(seg(t, 0.0, 0.4))
    return img, dict(grain=8, dark=0.35, tint=((255, 0, 30), 0.10 * seg(t, D * 0.7, D * 0.8)), overlay=lambda im: cabecera_post(
        polaroid(im, foto_dormidos(), "29·11·26", cx=540, cy=lerp(1900, 1500, k), ang=lerp(12, -3, k), p=k, ancho=520,
                 resalta=seg(t, D * 0.7, D * 0.8), t=t), G.POST))

def angulo(t, D, fi):
    # la foto se aparta y vemos lo mismo que el fotógrafo: desde arriba, hacia la cama
    img = fondo(fi)
    k = ease(seg(t, 0.0, D * 0.35))
    def ov(im):
        if k < 1: im = polaroid(im, foto_dormidos(), "29·11·26", cx=540, cy=lerp(1500, 2400, k), ang=lerp(-3, -20, k), p=1.0, ancho=520)
        return cabecera_post(im, G.POST)
    return img, dict(grain=9, dark=0.25, glitch=0.2 if fi % 11 == 0 else 0.0,
                     tint=((255, 0, 30), 0.14 * seg(t, D * 0.5, D)), overlay=ov)

def final(t, D, fi):
    img = fondo(fi)
    p = ease_back(seg(t, 0.0, 0.3))
    def ov(im):
        im = tarjeta_edit(im, G.EDIT, G.POST, p=p, t=t, dur=D * 0.7, cy=560)
        kf = ease_out(seg(t, D * 0.72, D * 0.8))
        if kf > 0: im = polaroid(im, foto_post(), "30·11·26", cx=540, cy=1110, ang=-3, p=kf, ancho=320)
        return sigueme(im, t, D)
    return img, dict(grain=8, dark=0.35, overlay=ov)

ESCENA_FN = dict(titulo=titulo, barata=barata, trampilla=trampilla, zapatos=zapatos, fechas=fechas,
                 ultima=ultima, angulo=angulo, final=final)
PAUSA = dict(titulo=0.5, barata=0.3, trampilla=0.4, zapatos=0.4, fechas=0.3, ultima=0.6, angulo=0.7, final=2.2)
