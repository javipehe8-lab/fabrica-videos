"""HILOS MALDITOS 5 — "Grabé a mi hermana sonámbula mirando mi cama." Fondo nuevo: un dormitorio que no acaba, visto con
la visión nocturna del celular (hilos.dormitorio). En el gancho: Lucía en camisón, plano medio, a cámara, con los ojos
brillando. Piezas nuevas en hilos.py: vision_nocturna, cama_simple, dormitorio, sonambula, video_rec."""
import math, random
from functools import lru_cache
from PIL import ImageDraw
from motor import *
from motor3d import *
import hilos
from hilos import (tarjeta_post, cabecera_post, tarjeta_edit, sigueme, foto_3d, sonambula, cama_simple, video_rec,
                   vision_nocturna, fnt)

G = __import__("guionhilo5")

def fondo(fi, figura=None, **kw):
    return hilos.FONDOS[G.FONDO](fi / FPS, figura=figura, **kw)

def _lucia(z, yaw=0.0, ojos=1.0, cabeza=4, x=0.0, alto=0.92):
    return lambda esc: sonambula(esc, x, z, yaw=yaw, ojos=ojos, cabeza=cabeza, alto=alto)

# ---------- el cuarto, grabado desde el librero ----------
TIERRA = (70, 52, 36)

def cuarto(e, ocupada=False, hermana=True, h_yaw=-math.pi / 2, h_ojos=1.0, yo=False):
    """mi cuarto: cama contra la pared del fondo, ventana a la derecha, Lucía de pie junto a la cama mirándola."""
    e.add(plano(6, 6, (120, 110, 96)), mover(0, 0, -0.5), fondo=True)
    e.add(pared(3.0, 2.8, (150, 146, 136)), mover(-1.4, 0, -2.4), fondo=True)                  # pared del fondo (con hueco de ventana)
    e.add(pared(1.2, 2.8, (150, 146, 136)), mover(1.6, 0, -2.4), fondo=True)
    e.add(caja(0.9, 0.04, 0.3, (200, 200, 196), base=True), mover(0.55, 0.98, -2.3))                 # alféizar
    e.add(caja(0.9, 1.0, 0.04, (150, 146, 136), base=True), mover(0.55, 0, -2.4))
    e.add(caja(0.9, 0.7, 0.04, (150, 146, 136), base=True), mover(0.55, 2.1, -2.4))
    e.add(pared(6, 2.8, (140, 136, 128)), cadena(mover(-3.0, 0, -0.5), rot_y(math.pi / 2)), fondo=True)
    e.add(pared(1.4, 1.6, (16, 18, 26)), mover(0.55, 0.8, -3.2), emite=True, fondo=True)       # la noche (5.º piso: solo cielo)
    for xx in (0.1, 1.0): e.add(caja(0.06, 1.1, 0.12, (200, 200, 196)), mover(xx, 1.0, -2.38))  # marco
    e.add(caja(0.96, 0.06, 0.2, (200, 200, 196)), mover(0.55, 1.0, -2.36))
    e.add(caja(0.96, 0.06, 0.12, (200, 200, 196)), mover(0.55, 2.1, -2.38))
    cama_simple(e, -1.2, -1.35, yaw=0.0, ocupada=ocupada, deshecha=not ocupada, sabana=(110, 110, 120), cabeza=(220, 200, 180))
    e.add(caja(0.45, 0.5, 0.4, (80, 60, 44), base=True), mover(-0.35, 0, -2.1))                # mesita
    if hermana: sonambula(e, 0.05, -1.1, yaw=h_yaw, ojos=h_ojos, cabeza=10, alto=0.9)
    if yo:                                                                                      # alguien entra por la ventana
        humano(e, dict(STAND, a1u=-60, a1l=-20, a2u=60, a2l=-20, body=25, head=-15), x=0.55, z=-2.75, yaw=0.0,
               ropa=TIERRA, pantalon=(54, 40, 30), piel=(120, 100, 86), pelo=(24, 20, 18), y=0.15,
               extra_cabeza=lambda ee, cab, u: [ee.add(caja(u(3.5), u(3.5), u(2), (255, 255, 255)),
                                                       cadena(cab, mover(dx * u(11), u(3), u(L["head"] * 0.75))), emite=True) for dx in (-1, 1)])
        for k in range(5): e.add(caja(0.12, 0.02, 0.18, TIERRA), mover(0.5 + 0.1 * math.sin(k), 0.01, -2.1 + k * 0.4))   # tierra en el suelo
    return [Luz((1.6, 1.9, 1.2), (230, 230, 230), 8.0, fuerza=1.0), Luz((0.55, 1.6, -2.7), (150, 160, 190), 2.5, fuerza=0.6)]

def _foto_cuarto(ojo=(1.9, 2.0, 1.6), mira=(-0.4, 0.8, -1.4), fov=100, **kw):
    tmp = Escena(); tmp.etiquetas = []; Lz = cuarto(tmp, **kw)
    img = foto_3d(lambda e: cuarto(e, **kw), ojo=ojo, mira=mira, fov=fov, luces=Lz, niebla=((6, 6, 6), 4.0, 12.0), amb=0.12,
                  flash=False, ancho=900, alto=620)
    return vision_nocturna(img, grano=0.05)

@lru_cache(None)
def foto_cama_ocupada(): return _foto_cuarto(ocupada=True, hermana=False)
@lru_cache(None)
def foto_mira(): return _foto_cuarto(ocupada=False, hermana=True, ojo=(1.5, 1.8, 0.9), mira=(-0.4, 1.0, -1.3), fov=78)
@lru_cache(None)
def foto_vacia(): return _foto_cuarto(ocupada=False, hermana=True)
@lru_cache(None)
def foto_ventana(): return _foto_cuarto(ocupada=False, hermana=True, h_yaw=0.0, yo=True)

@lru_cache(None)
def foto_tierra():
    """foto de la mañana: el pasillo con huellas de tierra que llegan hasta la puerta de mi cuarto."""
    def d(e):
        e.add(plano(3, 8, (150, 120, 90)), mover(0, 0, -2), fondo=True)
        for s in (-1, 1): e.add(pared(8, 2.6, (200, 194, 180)), cadena(mover(s * 1.1, 0, -2), rot_y(-s * math.pi / 2)), fondo=True)
        e.add(pared(2.2, 2.6, (190, 184, 170)), mover(0, 0, -5.5), fondo=True)
        e.add(caja(0.9, 2.05, 0.06, (120, 84, 56), base=True), mover(-1.06, 0, -3.6))           # puerta de mi cuarto
        r = random.Random(5)
        for k in range(9):                                                                       # pisadas descalzas
            z = 0.3 - k * 0.45; x = -0.15 + (0.18 if k % 2 else -0.05) - k * 0.06
            e.add(caja(0.11, 0.015, 0.24, TIERRA), mover(x, 0.01, z))
            e.add(caja(0.05, 0.015, 0.06, TIERRA), mover(x + r.uniform(-0.1, 0.1), 0.01, z + 0.3))
        return [Luz((0, 2.4, -1.0), (255, 236, 210), 6.0, fuerza=1.0)]
    tmp = Escena(); tmp.etiquetas = []; Lz = d(tmp)
    return foto_3d(d, ojo=(0.0, 1.5, 1.4), mira=(-0.3, 0.3, -3.0), fov=95, luces=Lz, niebla=((30, 28, 26), 4.0, 12.0), amb=0.3,
                   flash=True, ancho=900, alto=620)

def _hora(h0, h1, t, D):
    """reloj del video que corre de h0 a h1 (minutos desde medianoche) a lo largo de la escena"""
    m = int(lerp(h0, h1, ease(seg(t, D * 0.15, D * 0.8))))
    return f"{m // 60:02d}:{m % 60:02d}"

# ---------- escenas ----------
def titulo(t, D, fi):
    # GANCHO desde el fotograma 0: Lucía en camisón, plano medio, a cámara, con los ojos abiertos que brillan.
    # Se acerca sola por el pasillo de camas. La tarjeta del post ya está encima (tercio inferior).
    z = -lerp(1.75, 1.45, ease(seg(t, 0.0, D)))
    ojos = 1.0 if (fi // 2) % 11 else 0.4
    img = fondo(fi, figura=_lucia(z, ojos=ojos), ojo_y=1.2, mira_y=1.45)
    p = lerp(0.94, 1.0, ease_out(seg(t, 0.0, 0.25)))
    return img, dict(grain=6, tint=((255, 0, 30), 0.08 * max(0.0, 1 - t)),
                     overlay=lambda im: tarjeta_post(im, G.POST, p=p, t=t, cy=1590))

def _hist(fi, figura=None, kw=None, **fx):
    img = fondo(fi, figura=figura, **(kw or {}))
    return img, dict(grain=7, **fx)

def lucia(t, D, fi):
    # al fondo del pasillo de camas, Lucía de pie. Se acerca (a saltos: cuando parpadea la imagen).
    paso = int(seg(t, 0.0, D) * 4) / 4
    img, fx = _hist(fi, _lucia(-lerp(5.0, 3.4, paso)), kw=dict(mira_y=0.55))
    fx["overlay"] = lambda im: cabecera_post(rec_pantalla(im, "03:12", t), G.POST)
    return img, fx

def rec_pantalla(im, hora, t):
    """el plano entero es el video del celular: REC y hora en las esquinas"""
    d = ImageDraw.Draw(im)
    if (t * 1.6) % 1 < 0.6: d.ellipse((80, 432, 116, 468), fill=(235, 30, 30))
    d.text((130, 450), "REC", font=fnt(42, "Black"), fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((1000, 450), hora, font=fnt(46, "Bold"), fill=(255, 255, 255), anchor="rm", stroke_width=3, stroke_fill=(0, 0, 0))
    for (x, y, sx, sy) in ((60, 420, 1, 1), (1020, 420, -1, 1), (60, 1860, 1, -1), (1020, 1860, -1, -1)):
        d.line((x, y, x + sx * 70, y), fill=(255, 255, 255), width=6); d.line((x, y, x, y + sy * 70), fill=(255, 255, 255), width=6)
    return im

def tierra(t, D, fi):
    # foto de la mañana: tierra en el pasillo, pisadas descalzas hasta mi puerta
    img, fx = _hist(fi, _lucia(-6.0), dark=0.35)
    k = ease_out(seg(t, 0.0, 0.35))
    fx["overlay"] = lambda im: cabecera_post(video_rec(im, foto_tierra(), hora="07:02", t=t, cy=lerp(1900, 1540, k), rotulo="FOTO",
                                                       resalta=(0.42, 0.75, 0.16) if t > D * 0.6 else None), G.POST)
    return img, fx

def graba(t, D, fi):
    # el video del celular, desde el librero: yo dormido en mi cama
    img, fx = _hist(fi, None, dark=0.4)
    k = ease_out(seg(t, 0.0, 0.3))
    fx["overlay"] = lambda im: cabecera_post(video_rec(im, foto_cama_ocupada(), hora="23:58", t=t, cy=lerp(1900, 1540, k)), G.POST)
    return img, fx

def mira(t, D, fi):
    # 3:12: entra y se queda de pie mirando la cama; el reloj del video corre dos horas
    img, fx = _hist(fi, None, dark=0.4)
    hora = _hora(3 * 60 + 12, 5 * 60 + 12, t, D)
    fx["glitch"] = 0.15 if fi % 13 == 0 else 0.0
    fx["overlay"] = lambda im: cabecera_post(video_rec(im, foto_mira(), hora=hora, t=t, cy=1540), G.POST)
    return img, fx

def vacia(t, D, fi):
    # plano abierto del video: la cama está vacía, deshecha. Círculo rojo.
    img, fx = _hist(fi, None, dark=0.4)
    k = seg(t, D * 0.5, D * 0.56)
    fx["tint"] = ((255, 0, 30), 0.12 * seg(t, D * 0.5, D * 0.8))
    fx["overlay"] = lambda im: cabecera_post(video_rec(im, foto_vacia(), hora="04:26", t=t, cy=1540,
                                                       resalta=(0.36, 0.62, 0.2) if k > 0 else None), G.POST)
    return img, fx

def voltea(t, D, fi):
    # 5:40: Lucía, de cerca, gira la cabeza hacia el celular… y habla
    gira = ease(seg(t, D * 0.15, D * 0.35))
    glitch = 0.3 if (D * 0.33 < t < D * 0.4 and fi % 2) else 0.0
    img, fx = _hist(fi, _lucia(-1.55, yaw=lerp(1.3, 0.0, gira), ojos=1.0 if gira > 0.8 else 0.0), kw=dict(ojo_y=1.2, mira_y=1.45),
                    glitch=glitch, tint=((255, 0, 30), 0.12 * seg(t, D * 0.35, D * 0.6)))
    fx["overlay"] = lambda im: cabecera_post(rec_pantalla(im, "05:40", t), G.POST)
    return img, fx

def final(t, D, fi):
    # EDIT, y debajo el video de las 5:41: alguien entra por la ventana del quinto piso
    fig = _lucia(-7.0) if (fi // 4) % 7 else None
    img = fondo(fi, figura=fig)
    p = ease_back(seg(t, 0.0, 0.3))
    def ov(im):
        im = tarjeta_edit(im, G.EDIT, G.POST, p=p, t=t, dur=D * 0.7, cy=560)
        kf = seg(t, D * 0.7, D * 0.78)
        if kf > 0: im = video_rec(im, foto_ventana(), hora="05:41", t=t, cy=1130, ancho=620, alto=428, p=kf,
                                  resalta=(0.87, 0.28, 0.1) if t > D * 0.8 else None)
        return sigueme(im, t, D)
    return img, dict(grain=8, dark=0.35, overlay=ov)

ESCENA_FN = dict(titulo=titulo, lucia=lucia, tierra=tierra, graba=graba, mira=mira, vacia=vacia, voltea=voltea, final=final)
PAUSA = dict(titulo=0.5, lucia=0.3, tierra=0.3, graba=0.3, mira=0.5, vacia=0.6, voltea=0.6, final=2.2)
