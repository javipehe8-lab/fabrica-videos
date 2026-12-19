"""Si oyes esto a las 3AM — 55: "El monitor de la abuela". La abuela se queda a cuidar a tu hermanita y se duerme roncando
en el sillón, a tu lado. A las tres, por el monitor de bebé, la abuela le canta su canción de cuna a tu hermanita. La
sacudes y no despierta; deja de roncar y su boca dormida se mueve con la canción. En la pantalla, la otra levanta la cara
hacia la cámara (ojos que brillan en la visión nocturna) y las dos susurran a la vez: "Ven tú solito, mijo". Giro: en el
monitor ya no hay nadie junto a la cuna… y la canción suena en el pasillo.
Piezas nuevas reutilizables: chal (chal de lana sobre los hombros), sillon (sillón orejero), feed_nv (imagen de cámara de
visión nocturna verde: la cuna con la bebé y alguien inclinado encima, o vacía), monitor_bebe (el receptor del monitor de
bebé con pantalla, antena y luces de nivel), notas (notas musicales que flotan), sala_abuela (la abuela dormida en el
sillón, con la luz verde del monitor), pasillo_oscuro (la puerta al pasillo a oscuras, con una silueta de moño y ojos)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motor import *
from escenas3am1 import TU
from escenas3am40 import _pop, _mix
from escenas3am48 import cara_vc, GENTE
from escenas3am51 import _luces_multi, zetas

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
VERDE = (120, 255, 150)
CHAL = (150, 40, 52)
SILLON = (92, 62, 72)
PIEL_TU = (240, 224, 206)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- piezas ----------
def chal(F, c, r, col=CHAL):
    """chal de lana sobre los hombros de una cara de cara_vc (c = centro de la cara, r = su radio)"""
    hx, hy = c
    F.poly([(hx - r * 1.55, hy + r * 1.75), (hx - r * 0.35, hy + r * 1.22), (hx + r * 0.35, hy + r * 1.22), (hx + r * 1.55, hy + r * 1.75),
            (hx + r * 1.2, hy + r * 2.9), (hx, hy + r * 2.35), (hx - r * 1.2, hy + r * 2.9)], fill=col, outline=_osc(col, 0.6), w=r * 0.03)
    for k in range(1, 5):                                                                               # puntos de lana
        q = k / 5
        F.line([(hx - r * lerp(0.35, 1.45, q), hy + r * lerp(1.25, 1.85, q)), (hx - r * lerp(0.1, 1.1, q), hy + r * lerp(1.5, 2.75, q))], _osc(col, 0.75), r * 0.03)
        F.line([(hx + r * lerp(0.35, 1.45, q), hy + r * lerp(1.25, 1.85, q)), (hx + r * lerp(0.1, 1.1, q), hy + r * lerp(1.5, 2.75, q))], _osc(col, 0.75), r * 0.03)
    F.circle((hx, hy + r * 1.35), r * 0.1, fill=(214, 180, 90))                                          # broche

def abuela(F, c, r, t, chal_col=CHAL, **kw):
    cara_vc(F, c, r, t, "abuela", **kw)
    chal(F, c, r, chal_col)

def sillon(F, cx, cy, s=1.0, col=SILLON):
    """sillón orejero detrás de la abuela (cx, cy = centro del respaldo)"""
    F.ellipse((cx, cy - 120 * s), 330 * s, 360 * s, fill=col, outline=_osc(col, 0.6), w=6 * s)          # respaldo
    for sd in (-1, 1):                                                                                  # orejas
        F.ellipse((cx + sd * 300 * s, cy - 180 * s), 110 * s, 230 * s, fill=_osc(col, 1.1), outline=_osc(col, 0.6), w=6 * s)
    for k in range(-2, 3):                                                                              # capitoné
        for j in range(3): F.circle((cx + k * 110 * s, cy - 330 * s + j * 130 * s), 9 * s, fill=_osc(col, 0.65))

def notas(d, x, y, t, k=1.0, col=(255, 255, 255), s=1.0, n=3, seed=0):
    """notas musicales que suben y se balancean (dibujadas, sin fuente)"""
    if k <= 0: return
    for i in range(n):
        q = (t * 0.45 + i / n + seed * 0.13) % 1
        a = min(1, q * 4, (1 - q) * 3) * k
        if a <= 0.05: continue
        nx = x + math.sin(q * 6 + i * 2) * 50 * s + i * 30 * s
        ny = y - q * 300 * s
        sz = s * (0.8 + 0.4 * (i % 2))
        cc = tuple(int(v * a) for v in col)
        d.ellipse((nx - 18 * sz, ny - 13 * sz, nx + 18 * sz, ny + 13 * sz), fill=cc, outline=(0, 0, 0), width=max(1, int(3 * sz)))
        d.line([(nx + 15 * sz, ny), (nx + 15 * sz, ny - 70 * sz)], fill=cc, width=max(2, int(7 * sz)))
        d.line([(nx + 15 * sz, ny - 70 * sz), (nx + 42 * sz, ny - 48 * sz)], fill=cc, width=max(2, int(7 * sz)))

# --- la cámara del cuarto de la bebé (mundo 600 x 760) ---
FW, FH = 600, 760
def _cuna_nv(F, t):
    F.rect(-200, -200, 900, 1100, fill=(70, 70, 76))                                                   # pared
    for xx in range(-60, 700, 90):
        for yy in range(-40, 560, 90): F.circle((xx + (yy // 90 % 2) * 45, yy), 7, fill=(84, 84, 92))   # lunares
    F.rect(-200, 560, 900, 1100, fill=(54, 54, 58))                                                    # suelo

def _cuna_frente(F, t):
    top, colchon = 520, 640
    F.rect(30, colchon, 570, colchon + 40, fill=(200, 200, 200))
    F.circle((180, colchon - 22), 34, fill=(210, 206, 200), outline=(110, 110, 110), w=3)               # la bebé
    for dx in (-12, 12): F.line([(180 + dx - 6, colchon - 26), (180 + dx + 6, colchon - 26)], (40, 40, 40), 3)
    F.ellipse((330, colchon - 16), 140, 26 + 4 * math.sin(t * 2.2), fill=(150, 150, 160), outline=(90, 90, 100), w=3)
    F.rect(20, top, 580, top + 20, fill=(222, 222, 222))
    for bx in range(40, 580, 42): F.line([(bx, top + 10), (bx, 760)], (222, 222, 222), 9)

def feed_nv(t, w, h, modo="canta", foco=(300, 400), zoom=1.0, habla=0.0, sube=0.0, ojos_luz=0.0, sway=1.0):
    """imagen de la cámara del cuarto de la bebé en visión nocturna (w x h). modo: 'canta' (la abuela inclinada sobre
    la cuna, cantando con los ojos cerrados), 'mira' (levanta la cara hacia la cámara: sube 0-1, ojos_luz = brillo de los
    ojos), 'vacio' (solo la cuna)"""
    w, h = int(w), int(h)
    z = zoom * w / FW
    cx = foco[0] + (W / 2 - w / 2) / z; cy = foco[1] + (H / 2 - h / 2) / z
    F = Frame(Image.new("RGB", (w * S, h * S), (60, 60, 64)), dict(x=cx, y=cy, z=z))
    _cuna_nv(F, t)
    eyes = []
    if modo in ("canta", "mira"):
        su = ease(sube) if modo == "mira" else 0.0
        bal = math.sin(t * 1.6) * 10 * sway * (1 - su)
        hc = (300 + bal, lerp(420, 300, su))
        r = 120
        lad = lerp(0.45, 0.0, su) + 0.08 * math.sin(t * 1.6) * (1 - su)
        F.ellipse((300, 720), 220, 200, fill=(120, 120, 126))                                           # cuerpo
        abuela(F, hc, r, t, chal_col=(130, 120, 124), ojos=1.0 if (modo == "mira" and su > 0.6) else 0.0,
               habla=habla, ladea=lad, mira=(0, 0))
        if modo == "mira":
            a = math.radians(lad * 16)
            for sd in (-1, 1):
                dx, dy = sd * r * 0.32, r * 0.04
                eyes.append(_scr(F, hc[0] + dx * math.cos(a) - dy * math.sin(a), hc[1] + dx * math.sin(a) + dy * math.cos(a)))
        for sd in (-1, 1):                                                                              # manos en la baranda
            F.ellipse((300 + sd * 150, 522), 40, 26, fill=(200, 196, 190), outline=(90, 90, 90), w=3)
    _cuna_frente(F, t)
    img = F.finish()
    a = np.asarray(img, np.float32).mean(axis=2)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = np.clip(1.25 - np.hypot((xx - w / 2) / (w * 0.62), (yy - h / 2) / (h * 0.62)), 0.25, 1)
    a = a * vig * (0.92 + 0.08 * (np.sin(yy * 1.1) > 0)) + np.random.default_rng(int(t * 30)).normal(0, 9, a.shape)
    a = np.clip(a / 255, 0, 1) ** 0.9
    out = np.stack([a * 90, a * 255, a * 120], axis=2)
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    if eyes and ojos_luz > 0:                                                                            # ojos que brillan
        glow = Image.new("L", (w, h), 0); gd = ImageDraw.Draw(glow)
        rr = 14 * z * ojos_luz
        for ex, ey in eyes: gd.ellipse((ex - rr * 2.4, ey - rr * 2.4, ex + rr * 2.4, ey + rr * 2.4), fill=int(180 * ojos_luz))
        glow = glow.filter(ImageFilter.GaussianBlur(max(1, rr * 1.3)))
        arr = np.asarray(img, np.float32) + np.asarray(glow, np.float32)[..., None] * np.array([0.9, 1.0, 0.9])
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for ex, ey in eyes: d.ellipse((ex - rr, ey - rr * 0.8, ex + rr, ey + rr * 0.8), fill=(250, 255, 250))
    return img

def monitor_bebe(img, cx, cy, w, h, feed, t, nivel=0.0, hora="3:00", etiqueta="CUARTO BEBÉ", mano=True, rojo=0.0):
    """el receptor del monitor de bebé en tu mano: carcasa blanca con antena, la pantalla con la cámara en visión
    nocturna, la etiqueta, la hora y las luces de nivel que bailan con lo que se oye"""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle((x1 - w * 0.22, y0 - h * 0.16, x1 - w * 0.12, y0 + 20), 12, fill=(206, 208, 214), outline=(70, 72, 80), width=4)   # antena
    col = _mix((232, 234, 238), (255, 120, 120), rojo)
    d.rounded_rectangle((x0, y0, x1, y1), int(w * 0.09), fill=col, outline=(70, 72, 80), width=6)
    sx0, sy0, sx1, sy1 = x0 + w * 0.07, y0 + w * 0.07, x1 - w * 0.07, y1 - h * 0.22
    d.rounded_rectangle((sx0 - 6, sy0 - 6, sx1 + 6, sy1 + 6), 14, fill=(20, 22, 24))
    sw, sh = int(sx1 - sx0), int(sy1 - sy0)
    fe = feed if feed.size == (sw, sh) else feed.resize((sw, sh), Image.BILINEAR)
    img.paste(fe, (int(sx0), int(sy0)))
    fs = max(14, int(w * 0.055))
    d.text((sx0 + 14, sy0 + 12), tr(etiqueta), font=font(fs), fill=(220, 255, 220), anchor="la", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((sx1 - 14, sy0 + 12), hora, font=font(fs), fill=(220, 255, 220), anchor="ra", stroke_width=3, stroke_fill=(0, 0, 0))
    if int(t * 2) % 2 == 0: d.ellipse((sx1 - 14 - fs * 3.6, sy0 + 12 + fs * 0.2, sx1 - 14 - fs * 2.9, sy0 + 12 + fs * 0.9), fill=(255, 50, 50))
    n = nivel * 5                                                                                       # luces de nivel
    lw = (x1 - x0) * 0.1
    for k in range(5):
        c = [(90, 230, 120), (90, 230, 120), (190, 240, 90), (255, 190, 60), (255, 60, 50)][k]
        lx = cx - lw * 2.6 + k * lw * 1.15
        d.rounded_rectangle((lx, y1 - h * 0.15, lx + lw * 0.85, y1 - h * 0.11), 4, fill=c if n > k else (110, 112, 118))
    for r_ in range(2):                                                                                 # rejilla del altavoz
        for c_ in range(7): d.ellipse((cx - lw * 2.4 + c_ * lw * 0.8 - 4, y1 - h * 0.075 + r_ * 16 - 4, cx - lw * 2.4 + c_ * lw * 0.8 + 4, y1 - h * 0.075 + r_ * 16 + 4), fill=(110, 112, 118))
    if mano:                                                                                            # tus dedos
        for j in range(3):
            fy = y0 + h * (0.45 + j * 0.13)
            d.rounded_rectangle((x0 - 26, fy, x0 + 34, fy + h * 0.1), 22, fill=PIEL_TU, outline=(150, 120, 100), width=3)
        d.rounded_rectangle((x1 - 30, y0 + h * 0.55, x1 + 24, y0 + h * 0.72), 22, fill=PIEL_TU, outline=(150, 120, 100), width=3)
    return img

def nivel_canto(t, on=1.0):
    return on * max(0.15, 0.55 + 0.3 * math.sin(t * 4.1) + 0.15 * math.sin(t * 11.3))

def sala_abuela(t, cam, ac=(330, 1080), r=230, abu_kw=None, mano=0.0, verde=1.0, lamp=0.5):
    """la sala a las 3: la abuela dormida en su sillón, con el chal y la cabeza caída. La luz verde del monitor la
    ilumina desde la derecha. mano 0-1: tu brazo que entra por la derecha y la sacude del hombro"""
    F = Frame(gradient((26, 22, 30), (8, 8, 12)), cam)
    F.rect(-600, -600, 1700, 1500, fill=(30, 26, 34))                                                   # pared
    F.rect(-600, 1500, 1700, 2600, fill=(26, 20, 22))                                                   # suelo
    F.rect(760, 300, 1080, 700, fill=(10, 14, 28), outline=(60, 54, 64), w=14)                           # ventana
    F.circle((960, 400), 30, fill=(210, 214, 200))
    F.line([(920, 300), (920, 700)], (60, 54, 64), 10); F.line([(760, 500), (1080, 500)], (60, 54, 64), 10)
    F.rect(-80, 520, 260, 820, fill=(70, 56, 46), outline=(40, 30, 26), w=8)                            # cuadro de la familia
    F.rect(-60, 540, 240, 800, fill=(96, 84, 74))
    for i, x in enumerate((20, 90, 170)): F.circle((x, 640 + (i % 2) * 20), 30, fill=(150, 126, 110))
    sillon(F, ac[0], ac[1] + r * 0.9, s=r / 230)
    kw = dict(ojos=0.0, ladea=-0.45, noche=0.25)
    kw.update(abu_kw or {})
    if mano > 0:
        sh = 10 * math.sin(t * 38) * mano
        ac = (ac[0] + sh, ac[1])
    F.ellipse((ac[0], ac[1] + r * 3.0), r * 1.7, r * 1.0, fill=(76, 60, 84))                            # regazo con la manta
    abuela(F, ac, r, t, **kw)
    F.ellipse((ac[0], ac[1] + r * 3.3), r * 1.5, r * 0.5, fill=(110, 70, 60), outline=(70, 40, 34), w=4)   # manta
    for sd in (-1, 1): F.ellipse((ac[0] + sd * r * 1.45, ac[1] + r * 2.6), r * 0.35, r * 0.7, fill=_osc(SILLON, 1.1), outline=_osc(SILLON, 0.6), w=5)
    if mano > 0:                                                                                        # tu brazo
        m = ease(mano)
        hand = (lerp(1250, ac[0] + r * 1.0, m), lerp(1900, ac[1] + r * 1.75, m))
        F.line([(1300, 2100), hand], (20, 20, 26), 96); F.line([(1300, 2100), hand], (70, 110, 200), 80)
        F.ellipse(hand, 70, 56, fill=PIEL_TU, outline=(150, 120, 100), w=5)
        for j in range(4): F.ellipse((hand[0] - 70, hand[1] - 36 + j * 24), 34, 13, fill=PIEL_TU, outline=(150, 120, 100), w=3)
    img = F.finish()
    L = [(*_scr(F, ac[0] + r * 1.2, ac[1]), 900 * F.z, 0.9 * verde, (80, 255, 120)),
         (*_scr(F, ac[0] - r * 2.4, ac[1] - r * 0.4), 700 * F.z, lamp, (255, 190, 120))]
    img = _luces_multi(img, L, amb=0.2)
    return img, F

def pasillo_oscuro(t, cam, fig=0.0, cerca=0.0, ojos=1.0):
    """desde la sala: la puerta abierta al pasillo, negra. fig 0-1: al fondo aparece una silueta con moño, el chal y
    los anteojos que brillan; cerca 0-1: se acerca a la puerta"""
    F = Frame(gradient((24, 22, 30), (8, 8, 12)), cam)
    F.rect(-600, -600, 1700, 1600, fill=(30, 26, 34))
    F.rect(-600, 1600, 1700, 2600, fill=(24, 20, 22))
    F.rect(250, 380, 830, 1610, fill=(96, 76, 64), outline=(40, 30, 26), w=8)                           # marco
    F.rect(290, 420, 790, 1610, fill=(4, 4, 6))                                                         # el pasillo, negro
    F.poly([(290, 420), (420, 560), (660, 560), (790, 420)], fill=(10, 10, 14))
    F.poly([(290, 1610), (420, 1380), (660, 1380), (790, 1610)], fill=(12, 10, 12))
    F.rect(420, 560, 660, 1380, fill=(2, 2, 4))
    for i in range(3): F.rect(300 + i * 8, 1500 + i * 30, 780 - i * 8, 1510 + i * 30, fill=(18, 14, 16))   # rodapié
    eyes = []
    if fig > 0:
        q = ease(cerca)
        s = lerp(0.55, 1.35, q)
        hx, hy = 540, lerp(820, 830, q)
        col = (20, 30, 24)
        F.ellipse((hx, hy + 330 * s), 170 * s, 300 * s, fill=col)                                       # cuerpo con chal
        F.poly([(hx - 170 * s, hy + 180 * s), (hx + 170 * s, hy + 180 * s), (hx, hy + 360 * s)], fill=(24, 12, 14))
        F.ellipse((hx, hy), 82 * s, 98 * s, fill=col)                                                   # cabeza
        F.circle((hx + 4 * s, hy - 104 * s), 42 * s, fill=col)                                          # moño
        for sd in (-1, 1):
            F.circle((hx + sd * 30 * s, hy), 25 * s, outline=_mix((40, 40, 40), (170, 230, 180), fig), w=5 * s)   # anteojos
            eyes.append(_scr(F, hx + sd * 30 * s, hy))
    img = F.finish()
    img = _luces_multi(img, [(*_scr(F, 540, 1700), 1100 * F.z, 0.9, (80, 255, 120))], amb=0.5)
    if eyes and ojos > 0:
        d = ImageDraw.Draw(img)
        a = fig * ojos * (0.75 + 0.25 * math.sin(t * 9))
        for ex, ey in eyes:
            rr = 13 * F.z * (1 + cerca)
            d.ellipse((ex - rr, ey - rr * 0.7, ex + rr, ey + rr * 0.7), fill=tuple(int(v * a) for v in (240, 255, 240)))
    return img, F

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 760), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 EL MONITOR"), 200, 64, (255, 255, 255)), (tr("CANTA CON LA VOZ"), 280, 64, (255, 255, 255)),
                             (tr("DE QUIEN DUERME…"), 360, 64, (255, 255, 255)),
                             (tr("NO ENTRES"), 500, 120, (255, 40, 50)), (tr("TÚ SOLO"), 640, 130, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ ENTRARÍAS?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 835), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 910, 850, 1000), 26, fill=(230, 30, 50))
    d.text((540, 955), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: la abuela dormida en el sillón, cara grande, roncando… y a su lado el monitor en tu mano: en la
    pantalla verde, la abuela inclinada sobre la cuna, cantándole a tu hermanita"""
    k = ease(seg(t, 0, D))
    img, F = sala_abuela(t, dict(x=lerp(560, 540, k), y=lerp(1120, 1100, k), z=lerp(1.0, 1.05, k)), ac=(320, 1080), r=225)
    fe = feed_nv(t, 440, 520, "canta", foco=(300, 430), zoom=1.5, habla=0.8)
    img = monitor_bebe(img, 805, 1020, 500, 710, fe, t, nivel=nivel_canto(t))
    d = ImageDraw.Draw(img)
    zetas(d, 30, 860, t, 1.0, fs=80)
    notas(d, 820, 640, t, 1.0, col=VERDE, s=0.9)
    return img, dict(grain=6)

def nana(t, D, fi):
    """el monitor de cerca, casi toda la pantalla: la abuela inclinada sobre la cuna, con los ojos cerrados, cantando;
    la bebé dormida y las notas que salen del altavoz"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((20, 18, 26), (6, 6, 10)), dict(x=540, y=960, z=1.0))
    img = F.finish()
    fe = feed_nv(t, 760, 860, "canta", foco=(300, lerp(470, 440, k)), zoom=lerp(1.0, 1.12, k), habla=1.0)
    img = monitor_bebe(img, 540, 930, 900, 1180, fe, t, nivel=nivel_canto(t))
    notas(ImageDraw.Draw(img), 860, 1420, t, 1.0, col=VERDE, s=1.2, n=4)
    return img, dict(grain=7)

def sacudes(t, D, fi):
    """tu mano la sacuda del hombro: la abuela no despierta, sigue roncando con la boca abierta"""
    k = ease(seg(t, 0, D))
    m = seg(t, 0.0, 0.35) * (1 if t < D * 0.85 else 1 - seg(t, D * 0.85, D))
    img, F = sala_abuela(t, dict(x=440, y=lerp(1300, 1280, k), z=lerp(1.35, 1.45, k)), ac=(320, 1080), r=225,
                         abu_kw=dict(ladea=-0.45 + 0.1 * math.sin(t * 38) * m), mano=max(0.001, m))
    zetas(ImageDraw.Draw(img), 520, 640, t, 1.0, fs=95)
    return img, dict(grain=7)

def boca(t, D, fi):
    """la cara dormida de cerca: los ronquidos paran… y la boca empieza a moverse con la canción, con los ojos cerrados.
    En la esquina, el monitor: la de la pantalla canta igual"""
    k = ease(seg(t, 0, D))
    h = seg(t, D * 0.3, D * 0.55)
    img, F = sala_abuela(t, dict(x=lerp(330, 320, k), y=lerp(1110, 1130, k), z=lerp(2.0, 2.4, k)), ac=(320, 1080), r=225,
                         abu_kw=dict(habla=h, ladea=-0.45))
    d = ImageDraw.Draw(img)
    zetas(d, 700, 1150, t, 1 - seg(t, 0, D * 0.3), fs=110)
    notas(d, 640, 1500, t, h, col=VERDE, s=1.1)
    fe = feed_nv(t, 280, 320, "canta", foco=(300, 430), zoom=1.4, habla=1.0)
    img = monitor_bebe(img, 860, 560, 330, 460, fe, t, nivel=nivel_canto(t), mano=False)
    return img, dict(grain=8, tint=((255, 0, 30), 0.05 * h))

def cara(t, D, fi):
    """el monitor de cerca: la de la pantalla deja de cantar y levanta la cara hacia la cámara; sus ojos brillan"""
    su = seg(t, D * 0.15, D * 0.6)
    F = Frame(gradient((20, 18, 26), (6, 6, 10)), dict(x=540, y=960, z=1.0))
    img = F.finish()
    zoom = lerp(1.15, 1.7, ease(seg(t, D * 0.3, D)))
    fe = feed_nv(t, 760, 860, "mira", foco=(300, lerp(440, 330, ease(su))), zoom=zoom, habla=0.6 * (1 - su), sube=su,
                 ojos_luz=seg(t, D * 0.55, D * 0.7))
    img = monitor_bebe(img, 540, 930, 900, 1180, fe, t, nivel=nivel_canto(t, 1 - su))
    hit = seg(t, D * 0.58, D * 0.66)
    return img, dict(grain=8, tint=((255, 0, 30), 0.06 * hit), glitch=0.2 if abs(t - D * 0.6) < 0.05 else 0.0)

def voz(t, D, fi):
    """las dos a la vez: arriba la del monitor, de frente, con los ojos encendidos; abajo la abuela dormida, ojos
    cerrados. Las dos bocas dicen lo mismo"""
    sp = seg(t, D * 0.42, D)                                         # cuándo habla la voz
    hb = sp * (0.6 + 0.4 * math.sin(t * 7))
    img, F = sala_abuela(t, dict(x=320, y=lerp(1085, 1075, seg(t, 0, D)), z=1.5), ac=(320, 1080), r=225,
                         abu_kw=dict(habla=max(0.25, hb), ladea=-0.3), lamp=0.25)
    fe = feed_nv(t, 520, 390, "mira", foco=(300, 330), zoom=1.9, habla=max(0.25, hb), sube=1.0, ojos_luz=1.0)
    img = monitor_bebe(img, 540, 510, 600, 560, fe, t, nivel=nivel_canto(t, 0.4 + 0.6 * sp), mano=False, rojo=0.0)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.07 * sp), dark=0.04)

def pasillo(t, D, fi):
    """el monitor en tu mano: junto a la cuna ya no hay nadie. Delante, la puerta al pasillo, negra: de ahí salen las
    notas… y al fondo, dos ojos y un moño"""
    k = ease(seg(t, 0, D))
    fg = seg(t, D * 0.5, D * 0.8)
    img, F = pasillo_oscuro(t, dict(x=540, y=lerp(1000, 960, k), z=lerp(1.0, 1.12, k)), fig=fg, cerca=0.15 * seg(t, D * 0.6, D))
    notas(ImageDraw.Draw(img), 520, 1100, t, seg(t, D * 0.35, D * 0.5), col=VERDE, s=1.0, n=4, seed=2)
    fe = feed_nv(t, 310, 280, "vacio", foco=(300, 520), zoom=1.2)
    img = monitor_bebe(img, 860, 1230, 360, 440, fe, t, nivel=nivel_canto(t, 0.2), rojo=0.0)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 * fg))

def final(t, D, fi):
    """la silueta de la abuela en la puerta del pasillo, más cerca, con los anteojos encendidos. La regla"""
    img, F = pasillo_oscuro(t, dict(x=540, y=560, z=1.15), fig=1.0, cerca=1.0)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.14 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, nana=nana, sacudes=sacudes, boca=boca, cara=cara, voz=voz, pasillo=pasillo, final=final)
PAUSA = dict(dos=0.25, nana=0.15, sacudes=0.2, boca=0.25, cara=0.3, voz=0.3, pasillo=0.35, final=1.2)
