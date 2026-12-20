"""HILOS MALDITOS 7 — "En las fotos de Navidad, mi mamá sale dos veces." Fondo nuevo: la calle de casas iguales con luces
de Navidad (hilos.calle), con alguien quieto en una ventana de cada cuatro casas. En el gancho: la copia de prueba del
fotógrafo, con la mamá sonriendo en el sofá y su doble pálida, sin sonreír, detrás de la ventana.
Piezas nuevas en hilos.py: calle, mama, sala_foto, foto_familiar, prueba_foto."""
import math
from functools import lru_cache
from PIL import Image
from motor import *
from motor3d import *
import hilos
from hilos import tarjeta_post, cabecera_post, tarjeta_edit, sigueme, movil_2d, prueba_foto, video_rec

G = __import__("guionhilo7")

def fondo(fi, figura=None, **kw):
    return hilos.FONDOS[G.FONDO](fi / FPS, figura=figura, **kw)

CAM_MEDIO = ((0.3, 1.2, 0.9), (0.3, 1.12, -2.0), 72)          # plano medio: la mamá a la izq., la ventana a la der.

@lru_cache(None)
def medio(doble_z=-2.1, doble=True, sofa_doble=False, sonrisa=1.0, alto=1150):
    return hilos.foto_familiar(doble_z=doble_z, doble=doble, sofa_doble=sofa_doble, sonrisa=sonrisa, ancho=960, alto=alto, cam=CAM_MEDIO)

@lru_cache(None)
def sala(doble_z=-2.35, doble=True):
    return hilos.foto_familiar(cerca=0.0, doble_z=doble_z, doble=doble, ancho=960, alto=700)

@lru_cache(None)
def afuera():
    """el EDIT: la ventana de la sala de noche, vista desde dentro; afuera, la mamá sonriendo y saludando."""
    return hilos.foto_familiar(mama_ok=False, familia=False, doble=False, ventana_mama=True, ancho=960, alto=720,
                               cam=((0.8, 1.5, -0.4), (0.8, 1.5, -2.3), 60))

def _flash(img, k):
    if k <= 0: return img
    return Image.blend(img.convert("RGB"), Image.new("RGB", img.size, (255, 255, 255)), min(1.0, k))

# ---------- escenas ----------
def titulo(t, D, fi):
    # GANCHO desde el fotograma 0: la foto de prueba con la mamá sonriendo y la otra en la ventana, con círculo rojo.
    img = fondo(fi)
    p = lerp(0.94, 1.0, ease_out(seg(t, 0.0, 0.25)))
    def ov(im):
        im = prueba_foto(im, medio(), num="17/40", t=t, cy=700, ancho=960, p=p, resalta=(0.76, 0.42, 0.13))
        return tarjeta_post(im, G.POST, p=p, t=t, cy=1655)
    return img, dict(grain=6, tint=((255, 0, 30), 0.06 * max(0.0, 1 - t)), overlay=ov)

def _hist(fi, **fx):
    return fondo(fi), dict(grain=7, **fx)

def fotografo(t, D, fi):
    # la foto de grupo de esa noche, con flash al entrar
    img, fx = _hist(fi, dark=0.3)
    k = ease_out(seg(t, 0.0, 0.3))
    def ov(im):
        im = prueba_foto(im, sala(doble=False), num="01/40", t=t, cy=1520, ancho=860, p=k)
        return _flash(cabecera_post(im, G.POST), 0.8 * (1 - seg(t, 0.05, 0.4)) if t > 0.05 else 0)
    fx["overlay"] = ov
    return img, fx

def cortina(t, D, fi):
    # la cortina abierta: círculo en la ventana vacía
    img, fx = _hist(fi, dark=0.3)
    fx["overlay"] = lambda im: cabecera_post(prueba_foto(im, sala(doble=False), num="02/40", t=t, cy=1520, ancho=860, ang=-2,
                                                         resalta=(0.63, 0.32, 0.17) if t > D * 0.15 else None), G.POST)
    return img, fx

def fotos(t, D, fi):
    # llega la foto: la mamá sonriendo… y la otra en la ventana (círculo al decirlo)
    img, fx = _hist(fi, dark=0.25)
    k = ease_out(seg(t, 0.0, 0.3))
    res = (0.76, 0.42, 0.13) if t > D * 0.63 else None
    fx["overlay"] = lambda im: cabecera_post(prueba_foto(im, medio(alto=820), num="17/40", t=t, cy=1525, ancho=780, p=k, ang=2,
                                                         resalta=res), G.POST)
    return img, fx

def llamada(t, D, fi):
    img, fx = _hist(fi, dark=0.35)
    fx["overlay"] = lambda im: cabecera_post(movil_2d(im, "FOTÓGRAFO", t, sonando=t < D * 0.25, segundos=int(t) + 2, cy=1480,
                                                      hora="22:41"), G.POST)
    return img, fx

def cerca(t, D, fi):
    # pasa las fotos: la de afuera, cada vez más pegada al vidrio
    img, fx = _hist(fi, dark=0.3)
    i = min(2, int(seg(t, 0, D) * 3))
    dz, num = ((-3.6, "08/40"), (-2.8, "23/40"), (-2.12, "39/40"))[i]
    ti = t - i * D / 3
    fx["overlay"] = lambda im: cabecera_post(prueba_foto(im, sala(doble_z=dz), num=num, t=t, cy=1520, ancho=860,
                                                         p=ease_out(seg(ti, 0.0, 0.2)), ang=(-2, 1.5, -1)[i]), G.POST)
    if ti < 0.12: fx["glitch"] = 0.15
    return img, fx

def ultima(t, D, fi):
    # la última: la ventana vacía y la del sofá ya no sonríe (es la otra)
    gira = seg(t, D * 0.62, D * 0.7)
    glitch = 0.3 if (D * 0.64 < t < D * 0.72 and fi % 2) else 0.0
    img, fx = _hist(fi, dark=0.3, glitch=glitch, tint=((255, 0, 30), 0.14 * seg(t, D * 0.65, D * 0.9)))
    k = ease_out(seg(t, 0.0, 0.3))
    foto = medio(doble=False, sofa_doble=True, alto=820) if gira > 0.5 else medio(doble=False, alto=820)
    res = (0.24, 0.5, 0.15) if gira > 0.5 else (0.76, 0.42, 0.13)
    fx["overlay"] = lambda im: cabecera_post(prueba_foto(im, foto, num="40/40", t=t, cy=1525, ancho=780, p=k, resalta=res), G.POST)
    return img, fx

def final(t, D, fi):
    # EDIT y, debajo, hoy: la ventana de la sala y la mamá afuera, sonriendo, pidiendo que le abran
    img = fondo(fi)
    p = ease_back(seg(t, 0.0, 0.3))
    def ov(im):
        im = tarjeta_edit(im, G.EDIT, G.POST, p=p, t=t, dur=D * 0.7, cy=560)
        kf = seg(t, D * 0.7, D * 0.78)
        if kf > 0: im = video_rec(im, afuera(), hora="03:12", t=t, cy=1110, ancho=560, alto=420, p=kf)
        return sigueme(im, t, D)
    return img, dict(grain=8, dark=0.35, overlay=ov)

ESCENA_FN = dict(titulo=titulo, fotografo=fotografo, cortina=cortina, fotos=fotos, llamada=llamada, cerca=cerca,
                 ultima=ultima, final=final)
PAUSA = dict(titulo=0.3, fotografo=0.2, cortina=0.2, fotos=0.3, llamada=0.3, cerca=0.2, ultima=0.5, final=2.0)
