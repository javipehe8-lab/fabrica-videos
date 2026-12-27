"""HILOS MALDITOS 8 — "Mi mamá roncaba en el sofá. Su reflejo me miraba." Fondo nuevo: un pasillo infinito de repisas con
teles viejas apagadas (hilos.teles), una de cada siete prendida. En el gancho: la tele apagada con el reflejo de la mamá
derecha, con los ojos abiertos de más y la sonrisa demasiado ancha; debajo, la de verdad dormida en el sofá.
Piezas nuevas en hilos.py: teles, sala_tele, foto_sala_tele, reflejo, celular_negro; mama(dormida=, ancha=)."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw
from motor import *
from motor3d import *
import hilos
from hilos import tarjeta_post, cabecera_post, tarjeta_edit, sigueme, tele_apagada, polaroid, celular_negro, reflejo, fnt

G = __import__("guionhilo8")

def fondo(fi, figura=None, **kw):
    return hilos.FONDOS[G.FONDO](fi / FPS, figura=figura, **kw)

@lru_cache(None)
def sala(quien="dormida", cerca=0.0, ancho=960, alto=720):
    return hilos.foto_sala_tele(quien, cerca, ancho=ancho, alto=alto)

@lru_cache(None)
def refl(quien="mira", cerca=1.0, ancho=960, alto=720):
    return reflejo(sala(quien, cerca, ancho, alto), k=1.0, azul=0.10)

@lru_cache(None)
def barras():
    """la tele prendida otra vez: carta de ajuste de colores."""
    im = Image.new("RGB", (960, 720)); d = ImageDraw.Draw(im)
    cols = ((236, 236, 236), (236, 236, 30), (30, 236, 236), (30, 236, 30), (236, 30, 236), (236, 30, 30), (30, 30, 236))
    for i, c in enumerate(cols): d.rectangle((i * 960 // 7, 0, (i + 1) * 960 // 7, 540), fill=c)
    d.rectangle((0, 540, 960, 720), fill=(20, 20, 30)); d.rectangle((0, 560, 320, 720), fill=(10, 40, 100))
    return im

@lru_cache(None)
def abuela():
    return hilos.foto_abuela(sonrisa=0.0, cerca=0.8, ancho=720, alto=720)

def panel(img, foto, cx=540, cy=1500, ancho=900, p=1.0, etiqueta=None, col=(60, 60, 70)):
    """la escena real, en un recuadro con borde y una etiqueta arriba a la izquierda."""
    if p <= 0.01: return img
    img = img.convert("RGB"); w = int(ancho * (0.85 + 0.15 * ease_out(p))); h = int(w * foto.size[1] / foto.size[0])
    x0, y0 = int(cx - w / 2), int(cy - h / 2); d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8), 20, fill=(14, 14, 16), outline=(200, 196, 186), width=4)
    img.paste(foto.resize((w, h)).convert("RGB"), (x0, y0))
    if etiqueta: _tag(d, x0 + 20, y0 + 20, etiqueta, col)
    return img

def _tag(d, x, y, txt, col):
    f = fnt(34, "Black"); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((x, y, x + tw + 36, y + 56), 28, fill=col)
    d.text((x + 18, y + 29), txt, font=f, fill=(255, 255, 255), anchor="lm")

def tele(img, foto, cy=1500, ancho=900, alto=640, p=1.0, k=0.85, etiqueta=None, col=(196, 22, 40)):
    img = tele_apagada(img, foto, cx=540, cy=cy, ancho=ancho, alto=alto, p=p, reflejo=k)
    if etiqueta and p > 0.9: _tag(ImageDraw.Draw(img), 540 - ancho // 2 + 20, cy - alto // 2 + 20, etiqueta, col)
    return img

# ---------- escenas ----------
def titulo(t, D, fi):
    # GANCHO desde el fotograma 0: el reflejo sonriendo en la tele apagada (grande) y la mamá real dormida debajo.
    img = fondo(fi)
    p = lerp(0.95, 1.0, ease_out(seg(t, 0.0, 0.25)))
    def ov(im):
        im = tele(im, refl("sonrie", 1.0, 960, 820), cy=600, ancho=960, alto=820, p=1.0, k=0.92, etiqueta="EN LA TELE APAGADA")
        im = panel(im, sala("dormida", 0.55, 960, 380), cy=1215, ancho=760, etiqueta="EN EL SOFÁ", col=(40, 110, 70))
        return tarjeta_post(im, G.POST, p=p, t=t, cy=1690)
    return img, dict(grain=6, tint=((255, 0, 30), 0.05 * max(0.0, 1 - t)), overlay=ov)

def _hist(fi, **fx):
    return fondo(fi), dict(grain=7, **fx)

def costumbre(t, D, fi):
    # la sala de noche: la mamá dormida y la luz de la tele que parpadea sobre ella
    img, fx = _hist(fi, dark=0.3)
    k = ease_out(seg(t, 0.0, 0.3)); fl = 0.08 + 0.06 * math.sin(t * 11) * math.sin(t * 3.7)
    def ov(im):
        f = Image.blend(sala("dormida", 0.5), Image.new("RGB", (960, 720), (120, 150, 255)), max(0.0, fl))
        return cabecera_post(panel(im, f, cy=1500, ancho=900, p=k), G.POST)
    fx["overlay"] = ov
    return img, fx

def apagar(t, D, fi):
    # clic: la tele se apaga (línea blanca que se cierra) y en el negro se ve la sala, normal
    img, fx = _hist(fi, dark=0.3)
    ap = seg(t, D * 0.2, D * 0.3)
    def ov(im):
        if ap < 1:
            im = tele(im, Image.new("RGB", (960, 720), (200, 210, 240)), cy=1500, k=1.0 - ap)
            d = ImageDraw.Draw(im); hh = int(320 * (1 - ap))
            if ap > 0: d.rectangle((90, 1500 - max(3, hh), 990, 1500 + max(3, hh)), fill=(245, 248, 255))
        else:
            im = tele(im, refl("dormida", 0.5), cy=1500, k=0.55 + 0.25 * seg(t, D * 0.3, D * 0.8))
            d = ImageDraw.Draw(im); d.text((960, 1210), "2:40", font=fnt(40, "Black"), fill=(255, 90, 80), anchor="rm")
        return cabecera_post(im, G.POST)
    fx["overlay"] = ov
    if abs(t - D * 0.25) < 0.06: fx["glitch"] = 0.2
    return img, fx

def reflejo_(t, D, fi):
    # primero la de verdad (dormida, cabeza caída); luego el reflejo: derecha, mirando a cámara
    cambio = D * 0.42
    glitch = 0.3 if (cambio < t < cambio + 0.15 and fi % 2) else 0.0
    img, fx = _hist(fi, dark=0.3, glitch=glitch, tint=((255, 0, 30), 0.1 * seg(t, cambio, D)))
    def ov(im):
        if t < cambio: im = panel(im, sala("dormida", 1.0), cy=1500, ancho=880, etiqueta="EN EL SOFÁ", col=(40, 110, 70))
        else:
            z = seg(t, cambio, D)
            im = tele(im, refl("mira", lerp(0.4, 1.0, ease_out(z))), cy=1500, k=0.9, etiqueta="EN LA TELE")
        return cabecera_post(im, G.POST)
    fx["overlay"] = ov
    return img, fx

def mano(t, D, fi):
    # en el reflejo se ve mi mano levantada abajo; ella no la levanta… y sonríe
    sonr = t > D * 0.68
    glitch = 0.35 if (D * 0.68 < t < D * 0.76 and fi % 2) else 0.0
    img, fx = _hist(fi, dark=0.3, glitch=glitch, tint=((255, 0, 30), 0.16 * seg(t, D * 0.68, D)))
    def ov(im):
        im = tele(im, refl("sonrie" if sonr else "mira", 1.0), cy=1500, k=0.92, etiqueta="EN LA TELE")
        a = ease_out(seg(t, 0.1, 0.6))
        if a > 0:                                                                        # mi mano (silueta oscura en el reflejo)
            d = ImageDraw.Draw(im); y = int(1820 - 260 * a)
            d.rounded_rectangle((700, y, 800, y + 200), 30, fill=(20, 18, 22))
            for i in range(4): d.rounded_rectangle((700 + i * 25, y - 70, 720 + i * 25, y + 20), 10, fill=(20, 18, 22))
            d.rounded_rectangle((790, y + 10, 840, y + 90), 18, fill=(20, 18, 22))
        return cabecera_post(im, G.POST)
    fx["overlay"] = ov
    return img, fx

def habla(t, D, fi):
    # la de verdad, dormida, habla sin abrir los ojos
    img, fx = _hist(fi, dark=0.35)
    sh = 6 * math.sin(t * 40) if t > D * 0.35 else 0
    fx["overlay"] = lambda im: cabecera_post(panel(im, sala("dormida", 1.0), cx=540 + sh, cy=1500, ancho=880,
                                                   etiqueta="EN EL SOFÁ", col=(40, 110, 70)), G.POST)
    return img, fx

def abuela_(t, D, fi):
    # la tele prendida otra vez (luz cálida) y la foto vieja de la abuela
    img, fx = _hist(fi, dark=0.3)
    k = ease_out(seg(t, D * 0.25, D * 0.5))
    def ov(im):
        if k <= 0.01:
            im = tele(im, barras(), cy=1500, k=0.95 + 0.05 * math.sin(t * 13))
        else:
            im = polaroid(im, abuela(), fecha="mamá Lupe · 1998", cx=540, cy=1500, ang=-4, p=k, ancho=560, t=t)
        return cabecera_post(im, G.POST)
    fx["overlay"] = ov
    return img, fx

def final(t, D, fi):
    # EDIT y, debajo, la pantalla negra del celular con ella detrás, sonriendo
    img = fondo(fi)
    p = ease_back(seg(t, 0.0, 0.3))
    def ov(im):
        im = tarjeta_edit(im, G.EDIT, G.POST, p=p, t=t, dur=D * 0.65, cy=560)
        kf = seg(t, D * 0.62, D * 0.72)
        if kf > 0: im = celular_negro(im, refl("sonrie", 1.0, 480, 984), t=t, cx=540, cy=1150, ancho=250, p=kf, k=0.95)
        return sigueme(im, t, D)
    return img, dict(grain=8, dark=0.35, overlay=ov)

ESCENA_FN = dict(titulo=titulo, costumbre=costumbre, apagar=apagar, reflejo=reflejo_, mano=mano, habla=habla,
                 abuela=abuela_, final=final)
PAUSA = dict(titulo=0.3, costumbre=0.2, apagar=0.3, reflejo=0.3, mano=0.3, habla=0.3, abuela=0.3, final=1.6)
