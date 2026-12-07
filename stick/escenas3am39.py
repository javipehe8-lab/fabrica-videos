"""Si oyes esto a las 3AM — 39: "El rastreador de la mochila". Compartes cuarto con tu hermanito. A las tres, la app del
rastreador que le pusiste a su mochila marca: CEMENTERIO. Pero la mochila cuelga de tu puerta, con el bolsillo abierto, sin
el rastreador… y lleno de tierra. En el mapa el rastreador sale del cementerio, camina, cruza tu calle y entra en tu casa.
Alerta: "Rastreador desconocido viaja contigo". Reproducir sonido: pita debajo de tu cama. Una manita gris llena de tierra
te lo devuelve y, con la voz de tu hermanito (que duerme delante de ti): "Te toca. Ahora búscame tú".
Piezas nuevas reutilizables: app_rastreo (celular con la app de rastreadores: mapa con el cementerio y tu casa, el punto que
camina por las calles, aviso de "rastreador desconocido" y botón de reproducir sonido), rastreador (disco blanco que parpadea),
mochila (mochila colgada de un gancho, con el bolsillo abierto y tierra que cae), manita (mano pequeña y gris, con tierra,
que sale de debajo de la cama), cuarto_hermanos (cuarto compartido: cama de tu hermanito, la tuya alta, la puerta con la mochila)."""
import math
from PIL import ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am, CASA_A, CASA_B
from escenas3am2 import cara_palida, PIEL
from escenas3am3 import paredes, PISO
from escenas3am5 import _osc, cama_alta, CAMA_X0, CAMA_X1, COLCHON, HUECO
from escenas3am21 import tu_en_cama
from escenas3am23 import cama_hermano, hermano_tumbado, HCAMA0, HCAMA1
from escenas3am38 import pie_descalzo

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
LUNA = (170, 190, 255)
TIERRA = (92, 66, 42)
TIERRA2 = (60, 42, 28)
MOCHI = (200, 70, 60)                       # la mochila roja de tu hermanito
BLANCO = (236, 238, 242)
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "m": gradient((12, 12, 16), (4, 4, 6))}[k]
    return _BG[k]

def _mix(a, b, x): return tuple(int(lerp(a[i], b[i], clamp(x))) for i in range(3))
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- piezas ----------
def rastreador(F, x, y, r, t=0.0, luz=0.0):
    """el rastreador: disco blanco con el centro gris; luz: parpadeo (anillo que se abre)"""
    if luz > 0:
        ph = (t * 1.6) % 1
        F.circle((x, y), r * (1.2 + 1.4 * ph), outline=_mix((255, 255, 255), (10, 10, 14), ph), w=max(2, r * 0.12))
    F.ellipse((x, y + r * 0.14), r * 1.02, r * 0.92, fill=(150, 152, 158))
    F.circle((x, y), r, fill=BLANCO, outline=(120, 122, 128), w=max(1, r * 0.06))
    F.circle((x, y), r * 0.62, fill=_mix((206, 208, 214), (255, 255, 255), luz * (0.5 + 0.5 * math.sin(t * 14))))
    F.circle((x - r * 0.3, y - r * 0.35), r * 0.16, fill=(255, 255, 255))

def mochila(F, x, y, s=1.0, t=0.0, abierta=1.0, tierra=1.0):
    """mochila roja colgada del gancho (x, y) por el asa. El bolsillo de delante, abierto: dentro, el hueco redondo del
    rastreador vacío; tierra que rebosa y cae al suelo"""
    F.rect(x - 14 * s, y - 10 * s, x + 14 * s, y + 6 * s, fill=(170, 160, 120))                      # gancho
    F.line([(x - 50 * s, y + 70 * s), (x, y), (x + 50 * s, y + 70 * s)], _osc(MOCHI, 0.6), 12 * s)   # asa
    F.ellipse((x, y + 150 * s), 100 * s, 90 * s, fill=MOCHI, outline=_osc(MOCHI, 0.5), w=5 * s)             # parte de arriba, redonda
    F.rect(x - 100 * s, y + 150 * s, x + 100 * s, y + 330 * s, fill=MOCHI)
    F.line([(x - 100 * s, y + 150 * s), (x - 100 * s, y + 330 * s), (x + 100 * s, y + 330 * s), (x + 100 * s, y + 150 * s)], _osc(MOCHI, 0.5), 5 * s)
    F.arc((x, y + 150 * s), 70 * s, 200, 340, _osc(MOCHI, 0.6), 4 * s)                                 # costura de la cremallera de arriba
    for sx_ in (-1, 1): F.line([(x + sx_ * 64 * s, y + 70 * s), (x + sx_ * 64 * s, y + 330 * s)], _osc(MOCHI, 0.7), 10 * s)  # tirantes
    F.text((x, y + 140 * s), "★", 50 * s, (250, 220, 90))                                           # parche de estrella
    # bolsillo
    py0, py1 = y + 200 * s, y + 320 * s
    F.rect(x - 78 * s, py0, x + 78 * s, py1, fill=_osc(MOCHI, 0.82), outline=_osc(MOCHI, 0.45), w=4 * s)
    if abierta > 0:
        F.ellipse((x, py0 + 6 * s), 70 * s, 26 * s * abierta, fill=(10, 8, 8))                        # la boca, abierta
        F.poly([(x - 78 * s, py0), (x + 78 * s, py0), (x + 70 * s, py0 - 70 * s * abierta), (x - 70 * s, py0 - 70 * s * abierta)],
               fill=(120, 124, 132), outline=_osc(MOCHI, 0.45), w=3 * s)                             # solapa doblada: el forro gris
        hx, hy = x, py0 - 36 * s * abierta
        F.circle((hx, hy), 26 * s * abierta, fill=(96, 100, 108))                                      # el hueco del rastreador: vacío
        F.circle((hx, hy), 26 * s * abierta, outline=(70, 72, 78), w=3 * s)
        for i in range(-2, 3): F.line([(x + i * 26 * s, py0 - 4 * s), (x + i * 26 * s + 8 * s, py0 + 6 * s)], (210, 210, 200), 3 * s)  # cremallera
        if tierra > 0:
            for i, (dx, r_) in enumerate(((-44, 18), (-20, 22), (6, 20), (30, 24), (52, 16))):           # tierra que rebosa
                F.circle((x + dx * s, py0 + 8 * s), r_ * s * tierra, fill=TIERRA if i % 2 else TIERRA2)
            for i in range(9):                                                                         # granos que caen
                ph = (t * 0.9 + i / 9) % 1
                gx = x + (-50 + (i * 37) % 100) * s
                F.circle((gx, py0 + 20 * s + ph * (PISO - py0 - 20 * s)), (5 + i % 3) * s, fill=TIERRA if i % 2 else TIERRA2)
            F.ellipse((x, PISO + 10), 110 * s * tierra, 18 * s * tierra, fill=TIERRA2)                  # montoncito en el suelo
    else:
        F.line([(x - 70 * s, py0 + 6 * s), (x + 70 * s, py0 + 6 * s)], (210, 210, 200), 4 * s)

def manita(F, x, y, s=1.0, t=0.0, empuja=0.0):
    """mano pequeña, gris y con tierra, que sale de la oscuridad hacia la derecha; (x, y) = muñeca, apoyada en el suelo"""
    for k in range(6):                                                                                # antebrazo flaco que se pierde en lo negro
        a0 = x - 420 * s + k * 70 * s
        F.line([(a0, y + 4 * s), (a0 + 74 * s, y + 3 * s)], _osc(PIEL, 0.12 + 0.11 * k), 26 * s)
    F.ellipse((x + 34 * s, y - 4 * s), 40 * s, 24 * s, fill=_osc(PIEL, 0.82), outline=_osc(PIEL, 0.45), w=3 * s)   # palma
    for i, dy in enumerate((-20, -7, 6, 18)):                                                         # dedos cortos, de niño
        L_ = (40 - abs(i - 1.5) * 6) * s * (1 + 0.15 * empuja)
        F.line([(x + 64 * s, y + dy * s), (x + 64 * s + L_, y + dy * s + 3 * s)], _osc(PIEL, 0.82), 12 * s)
        F.circle((x + 64 * s + L_, y + dy * s + 3 * s), 5 * s, fill=(40, 30, 24))                    # uñas negras de tierra
    F.line([(x + 30 * s, y + 18 * s), (x + 52 * s, y + 30 * s)], _osc(PIEL, 0.82), 12 * s)                        # pulgar
    for dx, dy, r_ in ((10, -6, 9), (34, 8, 7), (-60, 2, 8), (-150, -2, 10), (50, -14, 6)):           # manchas de tierra
        F.circle((x + dx * s, y + dy * s), r_ * s, fill=TIERRA)

# ---------- el celular: app de rastreadores ----------
_CAM = [(-161, -232), (-76, -232), (-76, -150), (116, -150), (116, 60), (181, 60), (181, 150)]   # del cementerio a tu casa
def _camino(u):
    segs = [(a, b, math.dist(a, b)) for a, b in zip(_CAM, _CAM[1:])]
    tot = sum(d for _, _, d in segs); r = clamp(u) * tot
    for a, b, d in segs:
        if r <= d: return (lerp(a[0], b[0], r / d), lerp(a[1], b[1], r / d))
        r -= d
    return _CAM[-1]

def _icono_mochila(F, x, y, s, col=MOCHI):
    F.rect(x - 11 * s, y - 10 * s, x + 11 * s, y + 14 * s, fill=col, outline=(255, 255, 255), w=2 * s)
    F.arc((x, y - 10 * s), 7 * s, 180, 360, (255, 255, 255), 3 * s)

def app_rastreo(F, cx, cy, s=1.0, t=0.0, u=0.0, vib=0.0, alerta=0.0, sonido=0.0, toca=0.0, casa_roja=0.0, mano=True, desconocido=0.0):
    """el celular con la app BUSCAR. u: posición del rastreador (0 = cementerio, 1 = tu casa); alerta 0-1: el aviso de
    'rastreador desconocido' baja desde arriba; sonido: la tarjeta de abajo pasa a 'REPRODUCIR SONIDO' (toca: el dedo la pulsa).
    Devuelve el punto del rastreador (mundo)"""
    cx += noise(t * 60) * 12 * vib
    X = lambda a: cx + a * s
    Y = lambda b: cy + b * s
    if mano:
        F.line([(X(-390), Y(980)), (X(-170), Y(480))], TU.shirt, 84 * s); F.circle((X(-110), Y(420)), 64 * s, fill=(240, 232, 222))
    F.rect(X(-250), Y(-440), X(250), Y(440), fill=(20, 20, 26), outline=(90, 90, 100), w=8 * s)
    F.rect(X(-226), Y(-414), X(226), Y(414), fill=(16, 20, 28))
    F.text((X(-150), Y(-385)), "3:00", 36 * s, ROJO)
    F.rect(X(150), Y(-396), X(196), Y(-374), outline=(200, 200, 210), w=3 * s); F.rect(X(154), Y(-392), X(166), Y(-378), fill=(220, 60, 60))
    F.rect(X(-226), Y(-360), X(226), Y(-292), fill=(30, 36, 48))
    F.text((X(0), Y(-326)), tr("BUSCAR · RASTREADORES"), 26 * s, (210, 216, 228))
    top, bot = -292, 230
    F.rect(X(-226), Y(top), X(226), Y(bot), fill=(70, 74, 88))                                   # calles
    cols = ((-226, -96), (-56, 96), (136, 226)); rows = ((top, -172), (-128, 40), (80, bot))
    for i, (x0, x1) in enumerate(cols):
        for j, (y0, y1) in enumerate(rows):
            F.rect(X(x0), Y(y0), X(x1), Y(y1), fill=(38, 42, 54))
            if (i + j) % 2 == 1: F.rect(X(x0 + 14), Y(y0 + 14), X(x1 - 14), Y(y1 - 14), fill=(44, 50, 62))
    # el cementerio: manzana verde con cruces
    F.rect(X(-226), Y(top), X(-96), Y(-172), fill=(36, 70, 48))
    for k, (gx, gy) in enumerate(((-200, -262), (-170, -262), (-140, -262), (-115, -262), (-200, -200), (-125, -200))):
        F.line([(X(gx), Y(gy - 13)), (X(gx), Y(gy + 13))], (200, 206, 196), 5 * s); F.line([(X(gx - 8), Y(gy - 5)), (X(gx + 8), Y(gy - 5))], (200, 206, 196), 5 * s)
    F.text((X(-161), Y(-182)), tr("CEMENTERIO"), 17 * s, (200, 230, 200))
    # tu casa
    hx, hy = 181, 140
    hc = _mix((200, 204, 214), ROJO, casa_roja)
    if casa_roja > 0: F.circle((X(hx), Y(hy)), 60 * s * (1 + 0.1 * math.sin(t * 14)), fill=_mix((38, 42, 54), (120, 20, 26), casa_roja))
    F.poly([(X(hx - 30), Y(hy)), (X(hx), Y(hy - 28)), (X(hx + 30), Y(hy))], fill=hc); F.rect(X(hx - 22), Y(hy), X(hx + 22), Y(hy + 30), fill=hc)
    F.text((X(hx), Y(hy + 56)), tr("TU CASA"), 20 * s, hc)
    # el recorrido: puntos detrás del rastreador
    n = int(u * 40)
    for k in range(n):
        px, py = _camino(k / 40)
        F.circle((X(px), Y(py)), 4 * s, fill=(230, 120, 120))
    px, py = _camino(u)
    ph = (t * 1.2) % 1
    F.circle((X(px), Y(py)), (30 + 40 * ph) * s, outline=_mix((255, 80, 80), (70, 74, 88), ph), w=4 * s)
    F.poly([(X(px - 12), Y(py + 26)), (X(px), Y(py + 46)), (X(px + 12), Y(py + 26))], fill=(255, 255, 255))
    F.circle((X(px), Y(py)), 30 * s, fill=(255, 255, 255)); F.circle((X(px), Y(py)), 25 * s, fill=(230, 60, 60))
    _icono_mochila(F, X(px), Y(py), s * 0.9)
    if desconocido > 0:                                                                          # el otro: un punto gris con "?", en tu casa
        qx, qy = hx - 44, hy - 34
        F.circle((X(qx), Y(qy)), (26 + 30 * ph) * s * desconocido, outline=_mix((200, 200, 210), (70, 74, 88), ph), w=4 * s)
        F.circle((X(qx), Y(qy)), 24 * s * desconocido, fill=(120, 122, 130), outline=(255, 255, 255), w=3 * s)
        F.text((X(qx), Y(qy + 2)), "?", 34 * s * desconocido, (255, 255, 255))
    # tarjeta de abajo
    F.rect(X(-226), Y(bot), X(226), Y(414), fill=(30, 34, 46))
    if sonido <= 0:
        F.circle((X(-160), Y(322)), 44 * s, fill=(230, 60, 60)); _icono_mochila(F, X(-160), Y(322), s * 1.5)
        F.text((X(40), Y(290)), tr("Mochila"), 42 * s, (240, 242, 246))
        est = tr("Cementerio · ahora") if u < 0.03 else (tr("EN TU CASA") if u > 0.97 else tr("En movimiento · ahora"))
        F.text((X(40), Y(350)), est, (34 if u > 0.97 else 27) * s, (255, 110, 110) if u < 0.03 or u > 0.97 else (240, 200, 120))
    else:
        pr = 1 - 0.08 * toca
        F.rect(X(-196 * pr), Y(270), X(196 * pr), Y(380), fill=_mix((40, 140, 230), (90, 190, 255), toca), outline=(255, 255, 255), w=3 * s)
        F.text((X(0), Y(325)), tr("REPRODUCIR SONIDO"), 32 * s, (255, 255, 255))
        if toca > 0:
            for k in range(3):
                q = (t * 1.8 + k / 3) % 1
                F.arc((X(0), Y(325)), (120 + 160 * q) * s, 200, 340, _mix((150, 210, 255), (30, 34, 46), q), 5 * s)
    if alerta > 0:                                                                               # aviso que baja desde arriba
        a = ease_back(clamp(alerta))
        by = lerp(-560, -250, a)
        F.rect(X(-216), Y(by - 120), X(216), Y(by + 70), fill=(40, 40, 46), outline=(255, 90, 90), w=4 * s)
        F.poly([(X(-170), Y(by - 82)), (X(-140), Y(by - 30)), (X(-200), Y(by - 30))], fill=(255, 200, 60))
        F.text((X(-170), Y(by - 50)), "!", 30 * s, (40, 40, 46))
        F.text((X(30), Y(by - 74)), tr("Rastreador desconocido"), 28 * s, (235, 235, 240))
        F.text((X(0), Y(by + 16)), tr("VIAJA CONTIGO"), 54 * s, ROJO)
    if sonido > 0 and toca > 0:                                                                  # el dedo
        F.circle((X(60), Y(360 + 30 * (1 - toca))), 56 * s, fill=(232, 222, 210), outline=(150, 130, 120), w=3 * s)
    return (X(px), Y(py))

# ---------- el cuarto ----------
PX0, PX1, PY0 = 860, 1130, 640              # tu puerta (con la mochila colgada)
GX, GY = 995, 720                           # el gancho de la mochila
BIP = (430, PISO - 34)                      # donde pita, debajo de tu cama
def cuarto_hermanos(F, t, tu=True, face="scared", sienta=0.0, jit=0.5, movil=True, ojos=0.0, bip=0.0, mochi=True, zzz=0.0):
    """cuarto compartido: a la izquierda tu hermanito dormido en su cama; a la derecha tu cama alta (hueco negro debajo) y la
    puerta con su mochila colgada. bip 0-1: el rastreador pita bajo la cama. Devuelve las luces"""
    paredes(F, col=(26, 28, 44))
    F.rect(-560, 560, -330, 800, fill=(10, 14, 30), outline=(70, 66, 80), w=12)                      # ventana con luna
    F.line([(-445, 560), (-445, 800)], (70, 66, 80), 8); F.circle((-390, 610), 18, fill=(200, 210, 240))
    F.rect(-240, 600, -110, 760, fill=(40, 60, 110), outline=(20, 20, 30), w=5)                      # dibujo de un cohete
    F.poly([(-175, 630), (-150, 690), (-150, 730), (-200, 730), (-200, 690)], fill=(200, 200, 210))
    reloj_3am(F, 0, 700, 0.42)
    F.rect(PX0 - 26, PY0 - 26, PX1 + 26, PISO, fill=(50, 40, 34))                                   # la puerta
    F.rect(PX0, PY0, PX1, PISO, fill=(70, 50, 40), outline=(36, 26, 20), w=4)
    F.rect(PX0 + 34, PY0 + 330, PX1 - 34, PISO - 50, outline=(56, 40, 32), w=5)
    F.circle((PX0 + 36, 1000), 15, fill=(190, 170, 120))
    if mochi: mochila(F, GX, GY, 0.8, t)
    cama_hermano(F, vacia=False)
    hermano_tumbado(F, t)
    cama_alta(F, ojos=ojos, t=t)
    J = tu_en_cama(F, t, face=face, movil=movil, jit=jit, sienta=sienta) if tu else None
    if bip > 0:
        rastreador(F, BIP[0], BIP[1], 16, t, luz=bip)
        for k in range(3):
            q = (t * 1.7 + k / 3) % 1
            F.arc(BIP, 30 + 140 * q, 190, 350, _mix((255, 255, 255), (4, 4, 7), q), 5)
    if zzz > 0:
        for k in range(3):
            q = (t * 0.5 + k / 3) % 1
            F.text((-120 + 40 * k + 30 * q, 960 - 90 * q - 30 * k), "z", (34 + 12 * k) * zzz, _mix((200, 210, 255), (26, 28, 44), q))
    gl = [((-445, 680), 240, 0.4), ((0, 700), 160, 0.5), ((GX, GY + 200), 220, 0.3), ((-300, 1060), 280, 0.3)]
    if J is not None and movil: gl += [(J["a1h"], 240, 0.8), (J["head"], 150, 0.4)]
    if bip > 0: gl += [(BIP, 200, 0.8 * bip)]
    return gl, J

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 ALGO"), 200, 64, (255, 255, 255)), (tr("VIAJA CONTIGO…"), 280, 64, (255, 255, 255)),
                             (tr("NO LO BUSQUES"), 420, 110, (255, 40, 50)), (tr("BAJO LA CAMA"), 545, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _pop(d, xy, txt, p, col=(255, 255, 255), fs=110):
    if p <= 0: return
    d.text(xy, txt, font=font(int(fs * p) + 1), fill=col, anchor="mm", stroke_width=max(1, int(10 * p)), stroke_fill=(0, 0, 0))

def aviso_mini(img, p):
    """notificación sobre el cuarto: MOCHILA DE TU HERMANITO · CEMENTERIO"""
    if p <= 0: return img
    d = ImageDraw.Draw(img); y = 690 - 30 * (1 - p)
    d.rounded_rectangle((90, y - 80, 990, y + 80), 30, fill=(28, 30, 38), outline=(255, 90, 90), width=4)
    d.ellipse((120, y - 50, 220, y + 50), fill=(230, 60, 60))
    d.polygon([(150, y + 30), (170, y + 62), (190, y + 30)], fill=(230, 60, 60))
    d.rectangle((152, y - 24, 188, y + 18), fill=(255, 255, 255)); d.rectangle((158, y - 16, 182, y + 12), fill=(230, 60, 60))
    t1 = tr("MOCHILA DE TU HERMANITO"); fs = 40
    while fs > 20 and d.textlength(t1, font=font(fs)) > 720: fs -= 2
    d.text((600, y - 32), t1, font=font(fs), fill=(230, 232, 240), anchor="mm")
    d.text((600, y + 30), tr("CEMENTERIO · AHORA"), font=font(54), fill=(255, 70, 70), anchor="mm")
    return img

# ---------- escenas ----------
def app(t, D, fi):
    """primer fotograma: tu hermanito dormido, grande, y la notificación roja: su mochila está en el cementerio.
    Corte al mapa: el rastreador, dentro del cementerio"""
    cut = 2.6
    if t < cut:
        k = ease(seg(t, 0, cut))
        F = Frame(fondo(), dict(x=lerp(-250, -235, k), y=lerp(1010, 1000, k), z=lerp(2.3, 2.5, k)))
        gl, J = cuarto_hermanos(F, t, zzz=1.0)
        img = iluminar(F.finish(), F, [], glows=gl + [((-180, 1040), 300, 0.6)], amb=0.3, warm=LUNA)
        return img, dict(grain=8, overlay=lambda im: aviso_mini(im, 1.0), tint=((255, 0, 30), 0.05),
                         flash=(ROJO, 0.15 * (1 - seg(t, 0, 0.3))))
    tt = t - cut
    k = ease(seg(tt, 1.6, 2.6))
    tgt = (540 - 161, 820 - 232)
    F = Frame(fondo("m"), dict(x=lerp(540, tgt[0] + 40, k), y=lerp(900, tgt[1] + 60, k), z=lerp(1.05, 2.0, k)))
    p = app_rastreo(F, 540, 820, 1.0, t, u=0.0)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9), (p, 140, 0.6)], amb=0.4, warm=AZUL)
    hit = max(0, 1 - abs(tt - 1.9) / 0.15)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.08 * k), flash=((255, 255, 255), 0.4 * max(0, 1 - tt / 0.2) + 0.25 * hit))

def mochila_esc(t, D, fi):
    """la puerta de tu cuarto: la mochila de tu hermanito, colgada. La cámara baja al bolsillo: abierto, sin el rastreador,
    lleno de tierra que cae al suelo"""
    k = ease(seg(t, 0.3, 2.6))
    F = Frame(fondo(), dict(x=lerp(900, GX, k), y=lerp(980, GY + 150, k), z=lerp(1.25, 2.7, k)))
    gl, J = cuarto_hermanos(F, t, movil=False)
    img = iluminar(F.finish(), F, [], glows=gl + [((GX, GY + 200), 260, 0.75)], amb=0.3, warm=LUNA)
    hx, hy = _scr(F, GX, GY + 0.8 * 164)
    p = ease_back(seg(t, 2.1, 2.35))
    def ov(im):
        d = ImageDraw.Draw(im)
        if p > 0:
            d.ellipse((hx - 56, hy - 56, hx + 56, hy + 56), outline=(255, 220, 60), width=8)
            _pop(d, (hx, hy - 130), tr("SIN RASTREADOR"), p, col=(255, 220, 60), fs=76)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.04 + 0.08 * seg(t, 3.5, 4.0)),
                     flash=((255, 255, 255), 0.3 * max(0, 1 - abs(t - 3.6) / 0.15)))

def camina(t, D, fi):
    """el mapa: el rastreador sale del cementerio y camina por las calles, dejando su rastro de puntos"""
    u = 0.62 * ease(seg(t, 0.5, D - 0.2))
    px, py = _camino(u)
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=lerp(540, 540 + px * 0.5, k), y=lerp(900, 820 + py * 0.5 + 40, k), z=lerp(1.05, 1.45, k)))
    p = app_rastreo(F, 540, 820, 1.0, t, u=u)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9), (p, 140, 0.7)], amb=0.4, warm=AZUL)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.05 * k))

def casa(t, D, fi):
    """sigue: cruza tu calle y llega a TU CASA, que se pone roja"""
    u = 0.62 + 0.38 * ease(seg(t, 0.0, 1.55))
    llega = seg(t, 1.55, 1.75)
    px, py = _camino(u)
    F = Frame(fondo("m"), dict(x=540 + px * 0.6, y=820 + py * 0.6 + 40, z=lerp(1.45, 2.2, ease(seg(t, 0.2, D))),
                               sx=noise(t * 40) * 12 * max(0, 1 - abs(t - 1.65) / 0.3)))
    p = app_rastreo(F, 540, 820, 1.0, t, u=u, casa_roja=llega)
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9), (p, 160, 0.8)], amb=0.4, warm=AZUL)
    hit = max(0, 1 - abs(t - 1.62) / 0.15)
    return img, dict(grain=9, tint=((255, 0, 30), 0.06 + 0.16 * llega), flash=(ROJO, 0.35 * hit))

def alerta(t, D, fi):
    """el celular vibra: baja el aviso 'Rastreador desconocido · VIAJA CONTIGO'; en el mapa, un punto gris con ? en tu casa"""
    a = seg(t, 0.15, 0.55)
    vib = 1.0 if t < 1.2 or 3.9 < t < 4.6 else 0.0
    k = ease(seg(t, 3.9, 4.6))
    F = Frame(fondo("m"), dict(x=540, y=lerp(860, 560, k), z=lerp(1.08, 1.75, k)))
    p = app_rastreo(F, 540, 820, 1.0, t, u=1.0, vib=vib, alerta=a, casa_roja=1.0, desconocido=seg(t, 1.4, 1.8))
    img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9), ((540, 570), 260, 0.8)], amb=0.4, warm=AZUL)
    hit = max(0, 1 - abs(t - 4.2) / 0.15)
    return img, dict(grain=9, tint=((255, 0, 30), 0.07 + 0.1 * k), flash=(ROJO, 0.3 * hit))

def sonar(t, D, fi):
    """pulsas REPRODUCIR SONIDO… corte: el cuarto. Bajo tu cama, en el hueco negro, algo parpadea y pita"""
    cut = 1.95
    if t < cut:
        k = ease(seg(t, 0, cut))
        F = Frame(fondo("m"), dict(x=540, y=lerp(900, 1020, k), z=lerp(1.05, 1.3, k)))
        app_rastreo(F, 540, 820, 1.0, t, u=1.0, sonido=1.0, toca=ease(seg(t, 0.9, 1.15)), casa_roja=1.0, desconocido=1.0)
        img = iluminar(F.finish(), F, [], glows=[((540, 820), 700, 0.9)], amb=0.4, warm=AZUL)
        return img, dict(grain=8, tint=((255, 0, 30), 0.05))
    tt = t - cut
    k = ease(seg(tt, 0.2, D - cut))
    F = Frame(fondo(), dict(x=lerp(420, BIP[0] + 20, k), y=lerp(1060, BIP[1] - 60, k), z=lerp(1.3, 2.3, k)))
    bip = 1.0 if tt > 0.1 else 0.0
    gl, J = cuarto_hermanos(F, t, sienta=1.0, jit=1.2, bip=bip, face="scared")
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.22, warm=LUNA)
    bx, by = _scr(F, BIP[0] + 60, BIP[1] - 110)
    def ov(im):
        d = ImageDraw.Draw(im)
        for a in (0.15, 0.75, 1.35, 1.95, 2.55):
            q = seg(tt, a, a + 0.1) * (1 - seg(tt, a + 0.4, a + 0.5))
            _pop(d, (bx + (30 if int(a * 10) % 2 else -30), by), tr("¡BIP!"), ease_back(q), fs=96)
        return im
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.05 + 0.08 * k), flash=((255, 255, 255), 0.35 * max(0, 1 - tt / 0.2)))

def mano(t, D, fi):
    """a ras de suelo: del hueco negro sale una manita gris llena de tierra y empuja el rastreador hacia tus pies"""
    sale = ease(seg(t, 0.4, 1.4))
    emp = ease(seg(t, 1.4, 3.0))
    vuelve = ease(seg(t, 3.4, 4.3))
    F = Frame(fondo(), dict(x=lerp(590, 620, ease(seg(t, 0, D))), y=PISO - 90, z=lerp(2.0, 2.2, ease(seg(t, 0, D))),
                            sx=noise(t * 40) * 6 * max(0, 1 - abs(t - 3.0) / 0.3)))
    cuarto_hermanos(F, t, tu=False, mochi=False)
    rx = lerp(410, 690, emp)
    for i in range(int(emp * 10)):                                                                    # rastro de tierra
        F.circle((lerp(430, rx - 30, i / 10), PISO - 4 + (i % 2) * 4), 5 + i % 3, fill=TIERRA)
    wx = lerp(250, 440, sale) + (rx - 410 - 60) * (1 - vuelve) * (emp > 0) - 260 * vuelve
    manita(F, wx, PISO - 22, 1.0, t, empuja=emp)
    rastreador(F, rx, PISO - 22, 22, t, luz=1.0)
    pie_descalzo(F, 880 + noise(t * 30) * 3, PISO + 2, 0.8, f=-1)
    F.rect(CAMA_X0 - 40, HUECO - 30, CAMA_X1 + 10, HUECO + 6, fill=(78, 56, 42), outline=(40, 28, 20), w=3)   # borde de la cama, encima
    img = iluminar(F.finish(), F, [], glows=[((rx, PISO - 30), 150, 0.5), ((wx + 40, PISO - 30), 160, 0.45), ((860, PISO - 60), 200, 0.35)], amb=0.24, warm=LUNA)
    return img, dict(grain=10, tint=((255, 0, 30), 0.06 + 0.06 * emp), flash=((255, 255, 255), 0.3 * max(0, 1 - abs(t - 0.5) / 0.15)))

def voz(t, D, fi):
    """el cuarto entero: tu hermanito duerme (zzz) en su cama… y bajo la tuya brillan dos ojitos. Habla con su voz"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(110, 170, k), y=lerp(1000, 1060, k), z=lerp(1.0, 1.12, k),
                            sx=noise(t * 40) * 10 * (1 - seg(t, 0, 0.4))))
    gl, J = cuarto_hermanos(F, t, sienta=1.0, jit=1.5, ojos=0.0, bip=0.0, zzz=1.0)
    cara_palida(F, (484, PISO - 70), 38 * ease(seg(t, 0.1, 0.6)) + 1, abre=0.3 + 0.4 * abs(math.sin(t * 9)) * (t < 2.0))   # asoma bajo tu cama
    rastreador(F, 690, PISO - 22, 22, t, luz=1.0)
    img = iluminar(F.finish(), F, [], glows=gl + [((484, PISO - 70), 130, 0.75), ((690, PISO - 30), 150, 0.6), ((-300, 1050), 300, 0.5)],
                   amb=0.22, warm=LUNA)
    return img, dict(grain=10, tint=((255, 0, 30), 0.12), flash=((255, 255, 255), 0.45 * (1 - seg(t, 0, 0.2))),
                     glitch=0.25 if 0.9 < t < 1.1 and fi % 2 else 0.0)

def final(t, D, fi):
    """a oscuras: el rastreador parpadea en el suelo, dos ojitos bajo la cama. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo(), dict(x=lerp(560, 300, k), y=lerp(PISO - 90, 1050, k), z=lerp(2.2, 0.95, k)))
    gl, J = cuarto_hermanos(F, t, sienta=1.0, jit=1.5, ojos=0.0, zzz=1.0)
    cara_palida(F, (484, PISO - 70), 38, abre=0.3)
    rastreador(F, 690, PISO - 22, 22, t, luz=1.0)
    img = iluminar(F.finish(), F, [], glows=gl + [((484, PISO - 70), 130, 0.75), ((690, PISO - 30), 150, 0.6)], amb=0.16, warm=LUNA)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(app=app, mochila=mochila_esc, camina=camina, casa=casa, alerta=alerta, sonar=sonar, mano=mano, voz=voz, final=final)
PAUSA = dict(app=0.3, mochila=0.3, camina=0.3, casa=0.3, alerta=0.3, sonar=0.4, mano=0.4, voz=0.5, final=1.4)
