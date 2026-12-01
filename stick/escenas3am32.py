"""Si oyes esto a las 3AM — 32: "El calendario de adviento". Cada mañana el calendario de adviento de tu escritorio amanece con
una ventanita abierta y, dentro, algo tuyo: tu diente de leche, tu llave, un mechón de tu pelo. Tu abuela no te lo mandó.
A las tres el cartón se rasga: en la ventanita 4 hay una foto tuya dormido, de hace un minuto. Y la 5 se abre desde dentro.
Piezas nuevas reutilizables: calendario (calendario de adviento de 24 ventanitas con solapas que se abren, objetos dentro,
dedos y un ojo que asoman), cuarto_cal (tu cuarto de lado: cama, ventana, escritorio con el calendario y el reloj; de día o
de noche), llamada_abuela (pantalla de nota de voz con la abuela, sobre el cuarto desenfocado) y polaroid (foto con fecha)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am
from escenas3am2 import PIEL
from escenas3am3 import paredes, PISO
from escenas3am15 import tu_cama
from escenas3am24 import _movil, ojos_ir, PX, PY

ROJO = (255, 40, 40)
LUNA = (170, 190, 255)
DIA = (210, 222, 255)
FLASH = (230, 240, 255)
ORO = (226, 186, 90)
CARTON = (150, 28, 38)
CREMA = (238, 224, 192)
# --- el calendario en el escritorio (coordenadas de mundo) ---
CX, CY, CS = 790, 830, 0.3
MESA = PISO - 330
ORDEN = [[7, 1, 15, 22], [12, 4, 19, 2], [24, 9, 5, 17], [3, 14, 11, 20], [18, 6, 23, 10], [13, 21, 8, 16]]
_BG = {}
def fondo(k="n"):
    if k not in _BG:
        _BG[k] = {"n": gradient((20, 20, 32), (6, 6, 10)), "d": gradient((70, 78, 104), (34, 36, 50)), "m": gradient((40, 28, 22), (16, 10, 8))}[k]
    return _BG[k]

def caja(n):
    """rectángulo (mundo) de la ventanita n"""
    for r, fila in enumerate(ORDEN):
        if n in fila:
            c = fila.index(n)
            x0, y0 = -270 + c * 140, -320 + r * 125
            return CX + x0 * CS, CY + y0 * CS, CX + (x0 + 115) * CS, CY + (y0 + 105) * CS
def centro(n):
    x0, y0, x1, y1 = caja(n); return (x0 + x1) / 2, (y0 + y1) / 2

# ---------- objetos de dentro ----------
def diente(F, c, s):
    x, y = c
    F.poly([(x - 26 * s, y - 22 * s), (x - 14 * s, y - 30 * s), (x, y - 24 * s), (x + 14 * s, y - 30 * s), (x + 26 * s, y - 22 * s),
            (x + 24 * s, y + 4 * s), (x + 16 * s, y + 30 * s), (x + 6 * s, y + 8 * s), (x - 6 * s, y + 8 * s), (x - 16 * s, y + 30 * s),
            (x - 24 * s, y + 4 * s)], fill=(244, 240, 226), outline=(150, 140, 120), w=2 * s)

def llave(F, c, s):
    x, y = c
    F.circle((x - 22 * s, y), 14 * s, outline=ORO, w=7 * s)
    F.line([(x - 8 * s, y), (x + 30 * s, y)], ORO, 7 * s)
    F.line([(x + 18 * s, y), (x + 18 * s, y + 12 * s)], ORO, 6 * s); F.line([(x + 28 * s, y), (x + 28 * s, y + 9 * s)], ORO, 6 * s)
    F.rect(x - 44 * s, y - 6 * s, x - 34 * s, y + 18 * s, fill=TU.shirt)                     # tu llavero verde

def mechon(F, c, s):
    x, y = c
    for k in range(-5, 6):                                                                     # mechón: hebras onduladas
        pts = []
        for j in range(7):
            u = j / 6
            pts.append((x + k * (1.2 + 3.2 * u) * s + math.sin(u * 5 + k) * 4 * s, y - 34 * s + 70 * u * s))
        F.line(pts, (150, 98, 60) if k % 2 else (120, 76, 46), 2.4 * s)
    F.rect(x - 8 * s, y - 30 * s, x + 8 * s, y - 22 * s, fill=(200, 30, 40))                  # lacito rojo

def foto_mini(F, c, s):
    x, y = c
    F.rect(x - 34 * s, y - 38 * s, x + 34 * s, y + 40 * s, fill=(246, 246, 240))
    F.rect(x - 28 * s, y - 32 * s, x + 28 * s, y + 22 * s, fill=(60, 70, 100))
    F.rect(x - 24 * s, y + 4 * s, x + 24 * s, y + 18 * s, fill=(170, 180, 210))              # la cama
    F.circle((x - 14 * s, y - 2 * s), 8 * s, fill=(240, 232, 222))                             # tu cabeza
    F.line([(x - 18 * s, y - 2 * s), (x - 11 * s, y - 2 * s)], (20, 20, 20), 1.5 * s)

OBJ = {"diente": diente, "llave": llave, "pelo": mechon, "foto": foto_mini}

# ---------- el calendario ----------
def ventanita(F, n, o=0.0, obj=None, ojo=0.0, mira=1.0, dedos=0.0, tiembla=0.0, t=0.0):
    x0, y0, x1, y1 = caja(n); w, h = x1 - x0, y1 - y0
    s = CS
    if o > 0:
        F.rect(x0, y0, x1, y1, fill=(14, 8, 8))                                                # el hueco
        F.line([(x0, y0 + 2), (x1, y0 + 2)], (4, 2, 2), 4 * s)
        if obj: OBJ[obj](F, ((x0 + x1) / 2, (y0 + y1) / 2), s * 1.05)
        if ojo > 0:                                                                            # un ojo, desde dentro
            ex = lerp(x1 - w * 0.2, x1 - w * 0.26, mira); ey = (y0 + y1) / 2
            rx, ry = w * 0.17, h * 0.13 * ojo
            arr = [(ex - rx + 2 * rx * u / 16, ey - ry * math.sin(math.pi * u / 16) ** 0.8) for u in range(17)]
            abj = [(ex + rx - 2 * rx * u / 16, ey + 0.9 * ry * math.sin(math.pi * u / 16) ** 0.8) for u in range(17)]
            F.poly(arr + abj, fill=(222, 214, 198))
            for v in (-1, 1): F.line([(ex + v * rx * 0.95, ey), (ex + v * rx * 0.55, ey + v * ry * 0.3)], (190, 60, 60), 0.6 * s)
            if ojo > 0.4:
                ix = ex - w * 0.05 * mira
                F.circle((ix, ey), min(ry * 0.85, h * 0.085), fill=(70, 58, 44))
                F.circle((ix, ey), h * 0.03, fill=(2, 2, 4))
                F.circle((ix + h * 0.025, ey - h * 0.03), h * 0.012, fill=(255, 255, 255))
            F.line(arr, (30, 20, 20), 1.4 * s)
    a = math.pi * 0.86 * o
    xr = x0 + w * math.cos(a) + (noise(t * 30, n) * 3 * s * tiembla)
    sk = math.sin(a) * h * 0.09
    pts = [(x0, y0), (xr, y0 - sk), (xr, y1 + sk), (x0, y1)]
    if xr >= x0:
        F.poly(pts, fill=CREMA, outline=(120, 90, 60), w=2 * s)
        if xr - x0 > w * 0.45:
            F.text(((x0 + xr) / 2, (y0 + y1) / 2), str(n), 58 * s * (xr - x0) / w, CARTON)
    else:
        F.poly(pts, fill=(186, 168, 132), outline=(120, 90, 60), w=2 * s)
    if dedos > 0:                                                                              # yemas pálidas por el borde
        for k in range(4):
            fy = y0 + h * (0.22 + k * 0.17)
            tip = (xr - w * 0.07 * dedos, fy + h * 0.03)
            dp = [(xr + w * 0.2, fy - h * 0.02), (xr + w * 0.02, fy - h * 0.03), tip]
            F.line(dp, (40, 30, 30), 8.5 * s); F.line(dp, (226, 218, 206), 6 * s)
            F.circle(tip, 2.2 * s, fill=(236, 228, 214))                                     # uña
    return xr

def calendario(F, t, est):
    """est: {n: dict(o=, obj=, ojo=, dedos=, tiembla=)}"""
    s = CS
    F.rect(CX - 300 * s, CY - 440 * s, CX + 300 * s, CY + 440 * s, fill=CARTON, outline=ORO, w=8 * s)
    F.rect(CX - 285 * s, CY - 425 * s, CX + 285 * s, CY + 425 * s, outline=(110, 18, 26), w=3 * s)
    F.text((CX, CY - 380 * s), tr("ADVIENTO"), 70 * s, ORO, stroke=3 * s, scol=(80, 10, 16))
    for i in range(14):                                                                         # copitos
        F.circle((CX + (((i * 97) % 560) - 280) * s, CY + (((i * 61) % 820) - 410) * s), 5 * s, fill=(240, 236, 230))
    for fila in ORDEN:
        for n in fila:
            e = est.get(n, {})
            ventanita(F, n, t=t, **e)

# ---------- tu cuarto ----------
def cuarto_cal(F, t, est, dia=0.0, tu=None, reloj=True):
    """tu cuarto de lado: cama a la izquierda (tú en ella), ventana, escritorio con el calendario y el reloj"""
    paredes(F, col=(int(lerp(28, 70, dia)), int(lerp(28, 74, dia)), int(lerp(44, 98, dia))))
    cielo = tuple(int(lerp(a, b, dia)) for a, b in zip((10, 14, 30), (150, 180, 230)))
    F.rect(160, 520, 440, 800, fill=cielo, outline=(70, 66, 80), w=12)
    F.line([(300, 520), (300, 800)], (70, 66, 80), 8)
    if dia < 0.5: F.circle((380, 580), 18, fill=(200, 210, 240))
    # escritorio
    F.rect(620, MESA, 1020, MESA + 30, fill=(96, 70, 50), outline=(50, 34, 22), w=4)
    for lx in (640, 1000): F.rect(lx - 10, MESA + 30, lx + 10, PISO, fill=(70, 50, 36))
    calendario(F, t, est)
    if reloj: reloj_3am(F, 950, MESA - 30, 0.22, on=True)
    # cama
    F.rect(40, PISO - 150, 560, PISO - 50, fill=(60, 72, 110)); F.rect(40, PISO - 172, 560, PISO - 140, fill=(140, 150, 190))
    F.rect(40, PISO - 300, 70, PISO, fill=(80, 60, 50))
    for lx in (52, 548): F.line([(lx, PISO - 50), (lx, PISO)], (40, 46, 70), 10)
    J = tu_cama(F, t, **(tu or {}))
    return J

def est_dia(n_abiertas, o_ult=1.0):
    objs = {1: "diente", 2: "llave", 3: "pelo", 4: "foto"}
    e = {}
    for n in range(1, n_abiertas + 1):
        e[n] = dict(o=o_ult if n == n_abiertas else 1.0, obj=objs.get(n))
    return e

def glows_noche(J=None, movil=0.0):
    g = [((380, 580), 260, 0.4), ((950, MESA - 30), 120, 0.5)]
    if J is not None and movil > 0: g += [(J["a1h"], 260, 0.9 * movil)]
    return g

def movil_mano(F, J, k=1.0):
    mx, my = J["a1h"]
    F.rect(mx - 6, my - 26, mx + 14, my + 8, fill=(20, 20, 26))
    F.rect(mx - 2, my - 22, mx + 10, my + 4, fill=tuple(int(v * k) for v in (220, 230, 255)))

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 SE ABRE"), 200, 64, (255, 255, 255)), (tr("UNA VENTANITA SOLA…"), 280, 64, (255, 255, 255)),
                             (tr("NO ABRAS"), 420, 120, (255, 40, 50)), (tr("LA SIGUIENTE"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def calendario_esc(t, D, fi):
    """primer fotograma: la ventanita 1 en la penumbra, muy cerca, abriéndose sola con un diente dentro.
    La cámara se abre al cuarto y amanece"""
    o = lerp(0.3, 1.0, ease_back(seg(t, 0.1, 0.8)))
    k = ease(seg(t, D * 0.35, D * 0.95))
    c1 = centro(1)
    F = Frame(fondo("n"), dict(x=lerp(c1[0], 560, k), y=lerp(c1[1], 1000, k), z=lerp(12.0, 1.05, k ** 0.6)))
    dia = seg(t, D * 0.4, D)
    J = cuarto_cal(F, t, {1: dict(o=o, obj="diente", tiembla=1 - seg(t, 0.6, 0.9))}, dia=dia,
                   tu=dict(face="closed" if t < D * 0.7 else "neutral", sienta=0.6 * ease(seg(t, D * 0.7, D))))
    img = iluminar(F.finish(), F, [], glows=[((300, 660), lerp(200, 700, dia), lerp(0.3, 0.9, dia)), (c1, 60, 0.5 * (1 - dia))],
                   amb=lerp(0.12, 0.4, dia), warm=DIA)
    return img, dict(grain=9, flash=(ROJO, 0.3 * (1 - seg(t, 0, 0.35))), tint=((255, 0, 30), 0.1 * (1 - k)))

def cosas(t, D, fi):
    """muy cerca de la ventanita 1, de día: dentro no hay chocolate, hay tu diente de leche"""
    k = ease(seg(t, 0, D))
    c1 = centro(1)
    F = Frame(fondo("d"), dict(x=lerp(CX, c1[0], k), y=lerp(CY, c1[1], k), z=lerp(4.0, 13.0, k)))
    cuarto_cal(F, t, {1: dict(o=1.0, obj="diente")}, dia=1.0)
    img = iluminar(F.finish(), F, [], glows=[((300, 660), 900, 0.85)], amb=0.45, warm=DIA)
    return img, dict(grain=8, tint=((255, 0, 30), 0.08 * seg(t, D * 0.5, D)))

def pelo(t, D, fi):
    """pasan los días: la cámara salta de la ventanita 1 (diente) a la 2 (llave) y a la 3 (mechón de pelo)"""
    cuts = (0.0, D * 0.3, D * 0.55)
    i = 2 if t >= cuts[2] else (1 if t >= cuts[1] else 0)
    n = i + 1
    tl = t - cuts[i]
    c = centro(n)
    F = Frame(fondo("d"), dict(x=c[0], y=c[1], z=lerp(10.5, 12.0, ease(seg(tl, 0, 1.4)))))
    est = est_dia(3)
    est[n]["o"] = ease_back(seg(tl, 0.0, 0.3)) if n > 1 else 1.0
    for m in range(n + 1, 4): est[m] = {}
    cuarto_cal(F, t, est, dia=1.0)
    img = iluminar(F.finish(), F, [], glows=[((300, 660), 900, 0.85)], amb=0.42, warm=DIA)
    hit = max(0, 1 - tl / 0.2) if i > 0 else 0
    return img, dict(grain=8, flash=((255, 255, 255), 0.25 * hit), tint=((255, 0, 30), 0.05 + 0.1 * (i == 2)))

def llamada_abuela(t, D, fi):
    """nota de voz de la abuela, sobre el calendario desenfocado; a 'Yo no te mandé nada' el fondo se acerca y enrojece"""
    habla = 1.0 if 1.6 < t < 4.9 else 0.0
    k = ease(seg(t, D * 0.62, D))
    Fb = Frame(fondo("d"), dict(x=CX, y=CY, z=lerp(1.9, 2.6, k)))
    cuarto_cal(Fb, t, est_dia(3), dia=1.0)
    bg = iluminar(Fb.finish(), Fb, [], glows=[((300, 660), 900, 0.85)], amb=0.4, warm=DIA)
    bg = bg.filter(ImageFilter.GaussianBlur(9))
    a = np.asarray(bg, np.float32) * (0.55 - 0.15 * k); a[..., 0] += 30 * k
    bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W * S, H * S))
    F = Frame(bg, dict())
    cx, cy = _movil(F, t, vib=0.0, mano=False)
    F.rect(cx - 226, cy - 414, cx + 226, cy + 414, fill=(18, 20, 30))
    F.text((cx - 150, cy - 385), "8:12", 30, (230, 230, 240))
    # avatar de la abuela
    ay = cy - 200
    F.circle((cx, ay), 112, fill=(70, 74, 96))
    F.circle((cx, ay + 10), 62, fill=(240, 222, 204))
    F.d.chord([*F.P(cx - 70, ay - 64), *F.P(cx + 70, ay + 40)], 180, 360, fill=(206, 206, 212))
    F.circle((cx, ay - 66), 26, fill=(206, 206, 212))                                            # moño
    for s_ in (-1, 1): F.circle((cx + s_ * 24, ay + 12), 16, outline=(60, 60, 70), w=4)          # gafas
    F.line([(cx - 8, ay + 12), (cx + 8, ay + 12)], (60, 60, 70), 4)
    F.arc((cx, ay + 34), 16, 20, 160, (150, 70, 70), 4)
    F.text((cx, cy - 20), tr("Abuela"), 62, (250, 250, 255))
    F.text((cx, cy + 46), tr("Nota de voz"), 32, (160, 166, 186))
    for i in range(18):                                                                          # forma de onda
        bx = cx - 190 + i * 22
        hgt = 10 + habla * (18 + 46 * abs(noise(t * 7 + i * 0.7, i)))
        F.rect(bx, cy + 190 - hgt, bx + 12, cy + 190 + hgt, fill=(110, 200, 140) if habla else (90, 96, 116))
    prog = seg(t, 1.6, 4.9)
    F.line([(cx - 190, cy + 300), (cx + 190, cy + 300)], (70, 72, 86), 8)
    F.line([(cx - 190, cy + 300), (cx - 190 + 380 * prog, cy + 300)], (110, 200, 140), 8)
    img = F.finish()
    return img, dict(grain=7, tint=((255, 0, 30), 0.1 * k))

def rasga(t, D, fi):
    """noche. El 3:00 rojo, muy cerca; la cámara se abre al cuarto: duermes. El cartón se rasga: la ventanita 4 se abre de golpe"""
    k = ease(seg(t, 0.2, D * 0.5))
    rip = D * 0.66
    o4 = ease_back(seg(t, rip, rip + 0.25))
    F = Frame(fondo("n"), dict(x=lerp(950, 530, k), y=lerp(MESA - 30, 1000, k), z=lerp(4.0, 1.12, k) + 0.12 * seg(t, rip, rip + 0.3),
                               sx=noise(t * 40) * 8 * max(0, 1 - abs(t - rip - 0.1) / 0.3)))
    est = est_dia(3); est[4] = dict(o=o4, obj="foto", tiembla=seg(t, rip - 0.6, rip))
    J = cuarto_cal(F, t, est, dia=0.0, tu=dict(face="closed" if t < rip + 0.2 else "scared",
                                               sienta=ease(seg(t, rip + 0.2, rip + 0.6)), jit=1.5 * seg(t, rip + 0.2, rip + 0.6)))
    img = iluminar(F.finish(), F, [], glows=glows_noche() + [((300, 1120), 260, 0.35)], amb=0.2, warm=LUNA)
    hit = max(0, 1 - abs(t - rip - 0.05) / 0.2)
    return img, dict(grain=10, tint=((255, 0, 30), 0.08 + 0.15 * hit), glitch=0.3 if 0 < t - rip < 0.2 else 0.0,
                     flash=((255, 255, 255), 0.2 * hit))

def foto(t, D, fi):
    """te sientas y enciendes la luz del celular hacia el escritorio; corte a la ventanita 4: una foto tuya dormido"""
    cut = D * 0.4
    if t < cut:
        F = Frame(fondo("n"), dict(x=560, y=1000, z=1.3))
        est = est_dia(4)
        J = cuarto_cal(F, t, est, dia=0.0, tu=dict(face="scared", sienta=1.0, jit=0.8))
        movil_mano(F, J, k=seg(t, 0.15, 0.3))
        on = seg(t, 0.15, 0.3)
        haz = [(J["a1h"], math.atan2(CY - J["a1h"][1], CX - J["a1h"][0]), 560, 0.35)] if on > 0 else []
        img = iluminar(F.finish(), F, haz, glows=glows_noche(J, on) + [((CX, CY), 160, 0.7 * on)], amb=0.14, warm=FLASH)
        return img, dict(grain=10)
    tl = t - cut
    c4 = centro(4)
    F = Frame(fondo("n"), dict(x=c4[0], y=c4[1], z=lerp(10.0, 13.0, ease(seg(tl, 0, D - cut)))))
    cuarto_cal(F, t, est_dia(4), dia=0.0)
    img = iluminar(F.finish(), F, [], glows=[(c4, 70, 1.0), ((CX, CY), 160, 0.5)], amb=0.12, warm=FLASH)
    return img, dict(grain=10, flash=((255, 255, 255), 0.3 * max(0, 1 - tl / 0.15)), tint=((255, 0, 30), 0.06))

def polaroid(t, k=0.0, sello=1.0, rojo=0.0):
    """la foto, a pantalla casi completa: tú dormido en tu cama, con flash, y la fecha de hoy en naranja"""
    F = Frame(fondo("n"), dict(x=250, y=1110, z=2.4))
    cuarto_cal(F, 0.0, est_dia(3), dia=0.0, tu=dict(face="closed"))
    ph = iluminar(F.finish(), F, [], glows=[((240, 1110), 330, 1.0)], amb=0.1, warm=FLASH)
    a = np.asarray(ph, np.float32) * np.array((1.05, 1.08, 1.15), np.float32) * 1.1
    ph = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop((90, 300, 990, 1200)).resize((780, 780))
    dedo = Image.new("L", ph.size, 0); ImageDraw.Draw(dedo).ellipse((560, -160, 900, 230), fill=235)   # un dedo tapa la esquina
    dedo = dedo.filter(ImageFilter.GaussianBlur(40))
    ph = Image.composite(Image.new("RGB", ph.size, (232, 214, 200)), ph, dedo)
    d = ImageDraw.Draw(ph)
    col = (255, 150, 40) if rojo < 0.5 else (255, 50, 40)
    d.text((750, 740), tr("HOY · 02:59"), font=font(46), fill=col, anchor="rm", stroke_width=2, stroke_fill=(90, 30, 0))
    # sobre la mesa
    bg = Image.new("RGB", (W, H), (26, 18, 14))
    pol = Image.new("RGB", (860, 1000), (238, 236, 228))
    pol.paste(ph, (40, 40))
    pol = pol.rotate(-3 + 1.5 * k, resample=Image.BICUBIC, expand=True, fillcolor=(26, 18, 14))
    sc = lerp(0.98, 1.12, k)
    pol = pol.resize((int(pol.width * sc), int(pol.height * sc)))
    bg.paste(pol, (540 - pol.width // 2, 860 - pol.height // 2))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.75 * np.clip(((xx - 540) ** 2 + (yy - 860) ** 2) / 900 ** 2, 0, 1)
    return Image.fromarray(np.clip(np.asarray(bg, np.float32) * v[..., None], 0, 255).astype(np.uint8))

def esta(t, D, fi):
    k = ease(seg(t, 0, D))
    rojo = 1.0 if t > D * 0.5 and (fi // 4) % 2 == 0 else 0.0
    img = polaroid(t, k=k, rojo=rojo)
    return img, dict(grain=9, flash=((255, 255, 255), 0.6 * max(0, 1 - t / 0.2)), tint=((255, 0, 30), 0.05 + 0.08 * seg(t, D * 0.5, D)))

def cinco(t, D, fi):
    """la ventanita 5, muy cerca: tiembla, unas yemas pálidas empujan el borde y se abre desde dentro; un ojo te mira"""
    c5 = centro(5)
    k = ease(seg(t, 0, D))
    o = 0.42 * ease(seg(t, D * 0.35, D * 0.75))
    golpe = seg(t, D * 0.72, D * 0.76)
    x0, y0, x1, y1 = caja(5)
    F = Frame(fondo("n"), dict(x=lerp(c5[0], x1 - (x1 - x0) * 0.25, k), y=c5[1], z=lerp(9.0, 17.0, k) + 1.2 * golpe))
    est = est_dia(4)
    est[5] = dict(o=o, ojo=ease(seg(t, D * 0.55, D * 0.62)) * (1 + 0.3 * golpe), mira=golpe, dedos=seg(t, D * 0.3, D * 0.45),
                  tiembla=seg(t, 0, D * 0.35) * (1 - seg(t, D * 0.35, D * 0.4)) * 3)
    cuarto_cal(F, t, est, dia=0.0)
    img = iluminar(F.finish(), F, [], glows=[(c5, 90, 0.85), ((CX, CY), 200, 0.4)], amb=0.1, warm=FLASH)
    hit = max(0, 1 - abs(t - D * 0.74) / 0.15)
    return img, dict(grain=11, tint=((255, 0, 30), 0.08 + 0.2 * hit), glitch=0.35 if 0 < t - D * 0.72 < 0.2 else 0.0,
                     flash=((255, 255, 255), 0.25 * hit))

def final(t, D, fi):
    """tu cuarto de noche: tú sentado en la cama, con el celular; en el escritorio, la ventanita 5 entreabierta y un ojo. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo("n"), dict(x=lerp(CX, 560, k), y=lerp(CY, 830, k), z=lerp(3.0, 1.25, k)))
    est = est_dia(4); est[5] = dict(o=0.42, ojo=1.0, mira=1.0, dedos=1.0)
    J = cuarto_cal(F, t, est, dia=0.0, tu=dict(face="scared", sienta=1.0, jit=1.2))
    movil_mano(F, J, k=0.8)
    img = iluminar(F.finish(), F, [], glows=glows_noche(J, 0.8) + [(centro(5), 70, 0.6)], amb=0.14, warm=LUNA)
    x0, y0, x1, y1 = caja(5)
    img = ojos_ir(img, F, [(x1 - (x1 - x0) * 0.26, (y0 + y1) / 2)], k=0.8, r=3)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(calendario=calendario_esc, cosas=cosas, pelo=pelo, abuela=llamada_abuela, rasga=rasga, foto=foto, esta=esta,
                 cinco=cinco, final=final)
PAUSA = dict(calendario=0.2, cosas=0.2, pelo=0.2, abuela=0.3, rasga=0.4, foto=0.2, esta=0.4, cinco=0.6, final=1.7)
