"""HILOS MALDITOS 4 — "En el velorio de mi abuelo olvidaron tapar un espejo." Fondo: el túnel de la autopista de vuelta
del pueblo (luces de sodio en bucle). En el gancho, en medio del carril: el ataúd con dos cirios y el abuelo de pie a su lado,
mirando a cámara. Piezas nuevas en hilos.py: ataud, vela, difunto, sala_velorio, espejo_2d, retrovisor_2d, tele_apagada."""
import math
from functools import lru_cache
from PIL import ImageOps
from motor import *
from motor3d import *
import hilos
from hilos import (tarjeta_post, cabecera_post, tarjeta_edit, sigueme, foto_3d, ataud, difunto, sala_velorio, espejo_2d,
                   retrovisor_2d, tele_apagada, TRAJE)
from escenarios3d import sentado

G = __import__("guionhilo4")

def _velorio_carril(z, x=1.75, quieto=True):
    """el ataúd atravesado en el carril y el abuelo de pie detrás, mirando al carro."""
    def fig(esc):
        ataud(esc, x - 0.1, 0, z + 0.55, col=(52, 30, 22), tapa=False)
        difunto(esc, x + 0.15, z, yaw=0.0)
    return fig

def fondo(fi, figura=None, faros=1.0):
    return hilos.FONDOS[G.FONDO](fi / FPS, figura=figura, faros=faros)

# ---------- reflejos y fotos (se hacen una vez) ----------
def _espejo(dibuja, ojo, mira, fov):
    # foto_3d recibe las luces antes de dibujar: se dibuja una vez en una escena aparte para recogerlas
    tmp = Escena(); tmp.etiquetas = []; L = dibuja(tmp) or []
    img = foto_3d(dibuja, ojo=ojo, mira=mira, fov=fov, luces=L, niebla=((10, 8, 8), 3.0, 9.0), amb=0.10, flash=False,
                  ancho=400, alto=540)
    return ImageOps.mirror(img)

@lru_cache(None)
def refl_sala(abuelo):
    return _espejo(lambda e: sala_velorio(e, abuelo=abuelo), ojo=(0.0, 1.62, 2.6), mira=(0.0, 1.3, -2.2), fov=60)

@lru_cache(None)
def refl_cerca():
    return _espejo(lambda e: sala_velorio(e, abuelo=True), ojo=(0.0, 1.62, 2.6), mira=(0.55, 1.5, -1.45), fov=18)

@lru_cache(None)
def foto_atras():
    """el asiento de atrás del carro, visto por el retrovisor: alguien sentado, de traje, a contraluz del túnel."""
    def d(e):
        e.add(pared(4, 2.0, (255, 150, 60)), mover(0, 0.4, -1.5), emite=True)                    # luneta: luz de sodio
        e.add(caja(1.5, 0.45, 0.6, (40, 38, 40), base=True), mover(0, 0, -0.9))                   # asiento
        e.add(caja(1.5, 0.75, 0.15, (46, 44, 46), base=True), mover(0, 0.45, -1.15))               # respaldo
        e.add(caja(1.6, 0.06, 1.6, (20, 20, 22)), mover(0, 1.45, -0.6))                            # techo
        sentado(e, 0.25, -0.95, yaw=0.0, asiento=0.45, ropa=TRAJE, pantalon=TRAJE, piel=hilos.PIEL_DIFUNTO,
                pelo=(214, 214, 210), brazos=(20, 70, 20, 70))
        e.add(caja(0.12, 0.28, 0.02, (236, 236, 232)), mover(0.25, 0.85, -0.9))
        return [Luz((0.3, 1.2, 0.6), (255, 170, 90), 3.0, fuerza=0.9)]
    tmp = Escena(); tmp.etiquetas = []; L = d(tmp)
    img = foto_3d(d, ojo=(0.0, 1.3, 2.0), mira=(0.0, 1.18, -1.0), fov=70, luces=L, niebla=((10, 8, 6), 3.0, 9.0), amb=0.08,
                  flash=False, ancho=780, alto=214)
    return ImageOps.mirror(img)

@lru_cache(None)
def foto_saluda():
    """lo que se refleja en la tele apagada: la sala oscura y un señor de traje con la mano levantada."""
    def d(e):
        e.add(plano(6, 6, (50, 44, 40)), mover(0, 0, -1), fondo=True)
        e.add(pared(6, 3, (70, 66, 60)), mover(0, 0, -2.4), fondo=True)
        difunto(e, 0.3, -1.4, yaw=0.0, p=dict(STAND, a2u=-150, a2l=20, a1u=4, a1l=2))
        return [Luz((0.0, 2.2, 1.0), (200, 200, 220), 5.0, fuerza=0.8)]
    tmp = Escena(); tmp.etiquetas = []; L = d(tmp)
    return foto_3d(d, ojo=(0.0, 1.2, 2.2), mira=(0.2, 1.15, -1.4), fov=56, luces=L, niebla=((6, 6, 8), 3.0, 9.0), amb=0.12,
                   flash=False, ancho=460, alto=280)

# ---------- escenas ----------
def titulo(t, D, fi):
    # GANCHO desde el fotograma 0: en medio del túnel, el ataúd abierto con dos cirios y el abuelo de pie a su lado,
    # mirando al carro. Se acerca solo. La tarjeta del post ya está encima.
    z = -lerp(5.6, 4.3, ease(seg(t, 0.0, D)))
    img = fondo(fi, figura=_velorio_carril(z) if (t < D * 0.85 or (fi // 3) % 3) else None)
    p = lerp(0.94, 1.0, ease_out(seg(t, 0.0, 0.25)))
    return img, dict(grain=6, tint=((255, 0, 30), 0.10 * max(0.0, 1 - t)),
                     overlay=lambda im: tarjeta_post(im, G.POST, p=p, t=t, cy=1590))

def _hist(fi, figura=None, **fx):
    img = fondo(fi, figura=figura)
    return img, dict(grain=7, **fx)

def pueblo(t, D, fi):
    # el espejo de la sala, y la tela negra que cae sobre él
    img, fx = _hist(fi, dark=0.3)
    fx["overlay"] = lambda im: cabecera_post(espejo_2d(im, refl_sala(False), cy=1560, ancho=580, alto=680, tapado=seg(t, D * 0.45, D * 0.75), t=t), G.POST)
    return img, fx

def olvido(t, D, fi):
    # el espejo del ropero, sin tapar: la sala con el ataúd
    img, fx = _hist(fi, dark=0.35)
    k = ease_out(seg(t, 0.0, 0.35))
    fx["overlay"] = lambda im: cabecera_post(espejo_2d(im, refl_sala(False), cy=lerp(1900, 1560, k), ancho=580, alto=680, t=t), G.POST)
    return img, fx

def reflejo(t, D, fi):
    # en el reflejo aparece él, de pie junto al ataúd (parpadea una vez antes de quedarse)
    img, fx = _hist(fi, dark=0.35)
    k = seg(t, D * 0.55, D * 0.62)
    con = k >= 1 or (k > 0 and (fi // 2) % 2)
    fx["tint"] = ((255, 0, 30), 0.10 * seg(t, D * 0.6, D * 0.8))
    fx["overlay"] = lambda im: cabecera_post(espejo_2d(im, refl_sala(bool(con)), cy=1560, ancho=580, alto=680, t=t), G.POST)
    return img, fx

def abuela(t, D, fi):
    # el reflejo se acerca a su cara… y la abuela lo tapa de un jalón
    img, fx = _hist(fi, dark=0.35)
    tap = seg(t, D * 0.3, D * 0.36)
    fx["glitch"] = 0.2 if (fi % 9 == 0 and tap < 1) else 0.0
    fx["tint"] = ((255, 0, 30), 0.12 * (1 - tap))
    fx["overlay"] = lambda im: cabecera_post(espejo_2d(im, refl_cerca(), cy=1560, ancho=580, alto=680, tapado=tap, t=t), G.POST)
    return img, fx

def tunel(t, D, fi):
    # vuelta a la ciudad por el túnel: el retrovisor, y en el asiento de atrás alguien de traje
    img, fx = _hist(fi, dark=0.15)
    k = seg(t, D * 0.55, D * 0.62)
    lleno = k >= 1 or (k > 0 and (fi // 2) % 2)
    vacio = foto_atras_vacio()
    fx["tint"] = ((255, 0, 30), 0.12 * seg(t, D * 0.6, D * 0.85))
    fx["overlay"] = lambda im: cabecera_post(retrovisor_2d(im, foto_atras() if lleno else vacio, cy=1560, t=t), G.POST)
    return img, fx

@lru_cache(None)
def foto_atras_vacio():
    def d(e):
        e.add(pared(4, 2.0, (255, 150, 60)), mover(0, 0.4, -1.5), emite=True)
        e.add(caja(1.5, 0.45, 0.6, (40, 38, 40), base=True), mover(0, 0, -0.9))
        e.add(caja(1.5, 0.75, 0.15, (46, 44, 46), base=True), mover(0, 0.45, -1.15))
        e.add(caja(1.6, 0.06, 1.6, (20, 20, 22)), mover(0, 1.45, -0.6))
        return [Luz((0.3, 1.2, 0.6), (255, 170, 90), 3.0, fuerza=0.9)]
    tmp = Escena(); tmp.etiquetas = []; L = d(tmp)
    img = foto_3d(d, ojo=(0.0, 1.3, 2.0), mira=(0.0, 1.18, -1.0), fov=70, luces=L, niebla=((10, 8, 6), 3.0, 9.0), amb=0.08,
                  flash=False, ancho=780, alto=214)
    return ImageOps.mirror(img)

def final(t, D, fi):
    # al fondo del túnel, otra vez: el ataúd y él, a la misma distancia
    fig = _velorio_carril(-11.0) if (fi // 4) % 7 else None
    img = fondo(fi, figura=fig)
    p = ease_back(seg(t, 0.0, 0.3))
    def ov(im):
        im = tarjeta_edit(im, G.EDIT, G.POST, p=p, t=t, dur=D * 0.7, cy=560)
        kf = seg(t, D * 0.7, D * 0.78)
        if kf > 0: im = tele_apagada(im, foto_saluda(), cy=1120, p=kf, reflejo=0.3 + 0.1 * math.sin(t * 3))
        return sigueme(im, t, D)
    return img, dict(grain=8, dark=0.35, overlay=ov)

ESCENA_FN = dict(titulo=titulo, pueblo=pueblo, olvido=olvido, reflejo=reflejo, abuela=abuela, tunel=tunel, final=final)
PAUSA = dict(titulo=0.5, pueblo=0.3, olvido=0.4, reflejo=0.6, abuela=0.6, tunel=0.7, final=2.2)
