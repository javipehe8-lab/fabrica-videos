"""HILOS MALDITOS 2 — "Mi papá llama a casa todas las noches a las 3:07." Fondo: el pasillo de la casa, que no se acaba
(pasillo_infinito sin números de puerta). Pieza nueva en hilos.py: telefono_fijo (fijo inalámbrico con identificador)."""
import math
from motor import *
from motor3d import *
import hilos
from hilos import tarjeta_post, cabecera_post, tarjeta_edit, telefono_fijo, sigueme

G = __import__("guionhilo2")
PIJAMA = (78, 92, 120)
NUMERO = "55 5613 0407"

def _auricular(esc, cab, u):
    esc.add(caja(u(10), u(46), u(14), (24, 24, 28)), cadena(cab, mover(u(30), -u(8), u(4)), rot_z(0.25)))

TEL = dict(STAND, a2u=-150, a2l=-120)        # brazo doblado: el auricular pegado a la oreja

def papa(esc, x, z, yaw=0.0, telefono=True, cara="neutral"):
    humano(esc, TEL if telefono else STAND, x=x, z=z, yaw=yaw, ropa=PIJAMA, pantalon=PIJAMA, piel=(200, 186, 172),
           pelo=(70, 66, 62), cara=cara, extra_cabeza=_auricular if telefono else None)

def fondo(fi, figura=None, abierta=None):
    return hilos.FONDOS[G.FONDO](fi / FPS, figura=figura, numeros=False, abierta=abierta)

def _historia(fi, t, figura=None, abierta=None, **fx):
    img = fondo(fi, figura=figura, abierta=abierta)
    return img, dict(grain=7, overlay=lambda im: cabecera_post(im, G.POST), **fx)

def titulo(t, D, fi):
    # GANCHO desde el fotograma 0: el padre en pijama, de pie al fondo del pasillo, con el teléfono en la oreja,
    # siempre a la misma distancia aunque avanzamos. La tarjeta del post ya está encima.
    cerca = lerp(3.4, 2.7, ease(seg(t, 0.0, D)))
    fig = (lambda esc: papa(esc, 0.0, -cerca)) if t < D * 0.85 or (fi // 3) % 4 else None
    img = fondo(fi, figura=fig)
    p = lerp(0.94, 1.0, ease_out(seg(t, 0.0, 0.25)))
    return img, dict(grain=6, tint=((255, 0, 30), 0.10 * max(0.0, 1 - t)),
                     overlay=lambda im: tarjeta_post(im, G.POST, p=p, t=t, cy=1480))

def fijo(t, D, fi):
    img = fondo(fi)
    return img, dict(grain=7, dark=0.3, overlay=lambda im: cabecera_post(telefono_fijo(im, t, hora="21:40"), G.POST))

def regla(t, D, fi):
    img = fondo(fi)
    son = t < D * 0.45
    return img, dict(grain=7, dark=0.3, overlay=lambda im: cabecera_post(
        telefono_fijo(im, t, hora="03:07", numero=NUMERO, sonando=son, en_llamada=not son, segundos=int(max(0, t - D * 0.45))), G.POST))

def ronca(t, D, fi):
    # la puerta de su cuarto pasa a la derecha, entornada, a oscuras
    return _historia(fi, t, abierta=lambda n, z: 0.12 if n % 4 == 0 else 0.0)

def numero(t, D, fi):
    img = fondo(fi)
    return img, dict(grain=8, dark=0.35, overlay=lambda im: cabecera_post(
        telefono_fijo(im, t, hora="03:07", numero=NUMERO, sonando=True), G.POST))

def contesto(t, D, fi):
    img = fondo(fi)
    return img, dict(grain=9, dark=0.4, glitch=0.2 if fi % 9 == 0 else 0.0, tint=((255, 0, 30), 0.12 * seg(t, D * 0.5, D * 0.6)),
                     overlay=lambda im: cabecera_post(telefono_fijo(im, t, hora="03:07", numero=NUMERO, en_llamada=True, segundos=int(t) + 1), G.POST))

def llave(t, D, fi):
    # al fondo, una puerta cerrada; alguien la mira desde dentro: solo la cara asomando no, nada. Pasillo y oscuridad.
    return _historia(fi, t, dark=0.25)

def anoche(t, D, fi):
    img = fondo(fi)
    m = 7 + int(min(3, t / max(0.1, D * 0.6) * 3))
    return img, dict(grain=8, dark=0.4, overlay=lambda im: cabecera_post(telefono_fijo(im, t, hora=f"03:{m:02d}"), G.POST))

def puerta(t, D, fi):
    # todas las puertas cerradas… menos una, abierta de par en par. Y al fondo, de espaldas, se aleja él.
    k = seg(t, D * 0.55, D)
    fig = (lambda esc: papa(esc, 0.0, -lerp(6.0, 9.0, k), yaw=math.pi, telefono=False)) if k > 0 else None
    img, fx = _historia(fi, t, figura=fig, abierta=lambda n, z: 1.0 if n % 4 == 0 else 0.0)
    fx["tint"] = ((255, 0, 30), 0.10 * seg(t, D * 0.55, D * 0.7))
    return img, fx

def final(t, D, fi):
    fig = lambda esc: papa(esc, 0.0, -6.0, telefono=True)
    img = fondo(fi, figura=fig if (fi // 4) % 9 else None)
    p = ease_back(seg(t, 0.0, 0.3))
    return img, dict(grain=8, dark=0.35, overlay=lambda im: sigueme(tarjeta_edit(im, G.EDIT, G.POST, p=p, t=t, dur=D * 0.8, cy=600), t, D))

ESCENA_FN = dict(titulo=titulo, fijo=fijo, regla=regla, ronca=ronca, numero=numero, contesto=contesto,
                 llave=llave, anoche=anoche, puerta=puerta, final=final)
PAUSA = dict(titulo=0.5, fijo=0.3, regla=0.3, ronca=0.4, numero=0.4, contesto=0.6, llave=0.5, anoche=0.6, puerta=0.7, final=2.2)
