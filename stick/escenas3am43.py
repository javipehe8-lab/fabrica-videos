"""Si oyes esto a las 3AM — 43: "La videollamada de la abuela". Nochebuena: la abuela duerme en el sofá, tapada hasta la
cabeza con la manta roja de cuadros. A las tres te videollama desde afuera, en la nieve: "Ábreme, mijo… hace mucho frío".
Gira la cámara: te graba por la ventana. Detrás de ti el sofá está vacío… y la manta está de pie, justo a tu espalda.
Piezas nuevas reutilizables: cara_abuela (primer plano de la abuela: moño gris, gafas, chal, nieve en el pelo; habla,
tiembla, mira), porche_abuela (videollamada desde el porche nevado), salon_navidad (salón con ventana nevada, árbol, sofá y
bulto bajo la manta), bulto_manta, manta_pie (la manta de cuadros de pie, con ojos en el hueco y mano gris), ventana_ext (tu
salón visto desde afuera por la ventana, contigo de frente con el celular), tu_frente (tú de frente con el celular),
movil_video (celular en tu mano con la videollamada dentro), ui_video (barra de videollamada a pantalla completa)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am
from escenas3am40 import _pop, _mix
from escenas3am41 import luces, _copos

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
LUNA = (170, 190, 255)
CALIDO = (255, 200, 140)
MANTA = (150, 34, 40)                    # la manta roja de cuadros de la abuela (la pista)
MANTA_L = (196, 70, 62)
MANTA_O = (92, 20, 26)
CHAL = (112, 86, 124)
CANAS = (200, 200, 208)
PIEL_A = (236, 218, 204)
FRIA = (196, 212, 232)
GRISM = (150, 152, 158)                  # la mano de la cosa
PIELT = (240, 232, 222)
FLOOR = 1300
YO = Fig(shirt=TU.shirt, scale=1.45)          # tú, a la escala del salón
SOFA0, SOFA1 = 600, 1060
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient((30, 30, 48), (12, 12, 20)), "n": gradient((14, 20, 44), (6, 8, 18)),
                  "o": gradient((10, 10, 16), (3, 3, 6))}[k]
    return _BG[k]

def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- la abuela (la de afuera) ----------
def cara_abuela(F, c, r, t, habla=0.0, mira=(0.0, 0.0), frio=1.0, tiembla=1.0):
    """primer plano de la abuela: chal morado, canas con moño, gafas, mejillas rojas de frío y nieve en el pelo"""
    hx, hy = c
    hx += tiembla * noise(t * 30, 4) * r * 0.012
    piel = _mix(PIEL_A, FRIA, 0.55 * frio)
    F.ellipse((hx, hy + r * 2.05), r * 1.75, r * 0.95, fill=CHAL)                                    # chal
    for k in range(-5, 6):
        F.line([(hx + k * r * 0.3, hy + r * 1.3), (hx + k * r * 0.34, hy + r * 2.8)], _mix(CHAL, (60, 40, 70), 0.4), r * 0.025)
    F.ellipse((hx, hy - r * 0.05), r * 0.98, r * 1.1, fill=CANAS)                                    # pelo por detrás
    F.circle((hx + r * 0.05, hy - r * 1.12), r * 0.42, fill=CANAS, outline=(150, 150, 160), w=r * 0.03)   # moño
    F.rect(hx - r * 0.24, hy + r * 0.8, hx + r * 0.24, hy + r * 1.35, fill=_mix(piel, (0, 0, 0), 0.12))      # cuello
    F.ellipse((hx, hy + r * 0.06), r * 0.8, r * 0.96, fill=piel)                                    # cara
    F.d.chord([*F.P(hx - r * 0.88, hy - r * 1.02), *F.P(hx + r * 0.88, hy + r * 0.05)], 180, 360, fill=CANAS)   # peinado
    for k in range(3):                                                                               # arrugas
        F.arc((hx, hy - r * 0.05 + k * r * 0.07), r * 0.36, 215, 325, _mix(piel, (0, 0, 0), 0.25), r * 0.02)
    for s_ in (-1, 1):
        F.ellipse((hx + s_ * r * 0.5, hy + r * 0.42), r * 0.17, r * 0.1, fill=_mix(piel, (230, 110, 120), 0.6))   # mejillas
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.12
        F.ellipse((ex, ey), r * 0.15, r * 0.11, fill=(250, 250, 248))
        F.circle((ex + mira[0] * r * 0.07, ey + mira[1] * r * 0.05), r * 0.07, fill=(40, 30, 26))
        F.circle((ex + mira[0] * r * 0.07 - r * 0.02, ey + mira[1] * r * 0.05 - r * 0.025), r * 0.02, fill=(255, 255, 255))
        F.line([(ex - r * 0.16, ey - r * 0.2), (ex + r * 0.15, ey - r * 0.17 - s_ * r * 0.03)], (150, 150, 158), r * 0.05)   # cejas tristes
        F.circle((ex, ey), r * 0.25, outline=(176, 146, 84), w=r * 0.035)                            # gafas
    F.line([(hx - r * 0.07, hy + r * 0.1), (hx + r * 0.07, hy + r * 0.1)], (176, 146, 84), r * 0.03)
    F.line([(hx, hy + r * 0.2), (hx - r * 0.07, hy + r * 0.48), (hx + r * 0.05, hy + r * 0.52)], _mix(piel, (0, 0, 0), 0.25), r * 0.04)
    my = hy + r * 0.7
    a = habla * (0.5 + 0.5 * math.sin(t * 16) * (0.6 + 0.4 * math.sin(t * 5.1)))
    if a > 0.05:
        F.ellipse((hx, my), r * 0.17, r * (0.04 + 0.13 * a), fill=(90, 34, 40))
    else:
        F.arc((hx, my + r * 0.12), r * 0.2, 220, 320, (120, 60, 66), r * 0.045)                      # boca temblorosa
    rnd = np.random.default_rng(5)                                                                    # nieve en el pelo y el chal
    for _ in range(26):
        ang = rnd.uniform(math.pi * 1.05, math.pi * 1.95); rr = rnd.uniform(0.85, 1.05)
        F.circle((hx + math.cos(ang) * r * rr, hy - r * 0.05 + math.sin(ang) * r * 1.1 * rr), r * rnd.uniform(0.02, 0.04), fill=(246, 248, 255))
    for _ in range(18):
        F.circle((hx + rnd.uniform(-1.5, 1.5) * r, hy + r * rnd.uniform(1.4, 1.9)), r * rnd.uniform(0.02, 0.04), fill=(240, 244, 255))
    return (hx, hy)

def vaho(img, F, c, r, k):
    """el vaho de la respiración, delante de la boca"""
    if k <= 0.02: return img
    x, y = _scr(F, c[0], c[1] + r * 0.75); rr = r * F.z
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i in range(4):
        q = i / 3
        d.ellipse((x - rr * (0.25 + 0.2 * q), y + rr * (0.1 + 0.3 * q) - rr * 0.15, x + rr * (0.25 + 0.25 * q), y + rr * (0.1 + 0.3 * q) + rr * 0.15),
                  fill=(230, 236, 250, int(70 * k * (1 - 0.6 * q))))
    ov = ov.filter(ImageFilter.GaussianBlur(14))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

def porche_abuela(t, cerca=0.0, habla=0.0, mira=(0.0, 0.0), sx=0.0, respira=1.0):
    """la imagen de su cámara (1080x1920): el porche de tu casa de noche, nevando; tu puerta con la corona de Navidad y
    el farol; la abuela en primer plano, temblando. cerca 0-1: se pega a la cámara"""
    z = lerp(1.0, 1.55, ease(cerca))
    F = Frame(fondo("n"), dict(x=lerp(540, 520, cerca), y=lerp(980, 1040, cerca), z=z, sx=sx))
    F.rect(-900, -400, 2000, 1560, fill=(40, 36, 50))                                                # fachada (tablas)
    for y in range(-400, 1560, 70): F.line([(-900, y), (2000, y)], (30, 27, 38), 4)
    F.rect(600, 330, 1020, 1560, fill=(86, 54, 40), outline=(40, 26, 20), w=10)                      # tu puerta
    for yy in (430, 900): F.rect(650, yy, 970, yy + 380, outline=(64, 40, 30), w=8)
    F.circle((660, 1000), 14, fill=(206, 176, 100))
    F.circle((810, 700), 120, fill=(34, 86, 44)); F.circle((810, 700), 66, fill=(86, 54, 40))           # corona
    for k in range(12):
        a_ = k / 12 * 2 * math.pi; F.circle((810 + math.cos(a_) * 94, 700 + math.sin(a_) * 94), 10, fill=(210, 40, 40) if k % 2 else (240, 200, 80))
    F.poly([(780, 800), (810, 770), (840, 800), (830, 850), (810, 812), (790, 850)], fill=(200, 30, 40))
    F.rect(140, 420, 250, 600, fill=(30, 28, 30), outline=(70, 66, 60), w=6); F.rect(160, 440, 230, 580, fill=(255, 214, 150))   # farol
    F.rect(-900, 1560, 2000, 3000, fill=(196, 204, 226))                                             # nieve del suelo
    luces(F, [(560, 300), (810, 250), (1060, 300)], t, r=12)
    r = 260
    c = cara_abuela(F, (440, 1060), r, t, habla=habla, mira=mira)
    _copos(F, t, n=60, y0=-200, y1=2200, seed=4)
    img = iluminar(F.finish(), F, [], glows=[((195, 510), 240, 0.9), ((440, 1100), 520, 0.75), ((810, 700), 200, 0.35)],
                   amb=0.3, warm=CALIDO)
    img = vaho(img, F, c, r, respira * (0.55 + 0.45 * math.sin(t * 2.4)) if habla < 0.1 else 0.9)
    return img

def ui_video(img, t, nombre="Abuela", hora="3:00", botones=True):
    """encima del vídeo a pantalla completa: barra de arriba (nombre y hora en rojo) y el botón de colgar"""
    a = np.asarray(img, np.float32); a[:420] *= np.linspace(0.4, 1, 420)[:, None, None]
    img = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(img)
    d.text((60, 250), tr(nombre), font=font(66), fill=(250, 250, 255), anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((60, 325), hora, font=font(54), fill=ROJO, anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0))
    d.ellipse((1000, 238, 1024, 262), fill=(90, 220, 120))
    if botones:
        for x, col in ((330, (60, 62, 74)), (540, (226, 46, 52)), (750, (60, 62, 74))):
            d.ellipse((x - 62, 1790 - 62, x + 62, 1790 + 62), fill=col)
        d.line([(510, 1800), (525, 1785), (555, 1785), (570, 1800)], fill=(255, 255, 255), width=12)
        d.rounded_rectangle((316, 1755, 344, 1800), 14, fill=(240, 240, 246)); d.line([(330, 1806), (330, 1822)], fill=(240, 240, 246), width=6)
        d.rounded_rectangle((722, 1768, 768, 1812), 8, fill=(240, 240, 246)); d.polygon([(768, 1790), (790, 1774), (790, 1806)], fill=(240, 240, 246))
    return img

def movil_video(img, vid, t, box=(80, 640, 480, 1360), vib=0.0):
    """tu mano sujetando el celular con la videollamada dentro (en coordenadas de pantalla)"""
    x0, y0, x1, y1 = box
    dx = noise(t * 50) * 10 * vib
    x0 += dx; x1 += dx
    d = ImageDraw.Draw(img)
    d.line([(x0 - 60, 1950), (x0 + 120, y1 - 40)], fill=(8, 8, 12), width=150)                       # brazo (sudadera)
    d.line([(x0 - 60, 1950), (x0 + 120, y1 - 40)], fill=TU.shirt, width=132)
    d.rounded_rectangle((x0, y0, x1, y1), 44, fill=(16, 16, 20), outline=(90, 90, 100), width=6)
    sw, sh = int(x1 - x0 - 36), int(y1 - y0 - 50)
    sc = vid.resize((sw, sh), Image.BILINEAR)
    a = np.asarray(sc, np.float32)                                                                    # la barra de la llamada
    a[:int(sh * 0.14)] *= 0.45
    sc = Image.fromarray(a.astype(np.uint8))
    m = Image.new("L", sc.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, sh - 1), 30, fill=255)
    img.paste(sc, (int(x0 + 18), int(y0 + 25)), m)
    d = ImageDraw.Draw(img)
    d.text((x0 + 40, y0 + 60), tr("Abuela"), font=font(40), fill=(250, 250, 255), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((x0 + 40, y0 + 105), "3:00", font=font(36), fill=ROJO, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    d.ellipse((x0 + sw / 2 - 18, y1 - 110, x0 + sw / 2 + 54, y1 - 38), fill=(226, 46, 52))
    for (fx, fy) in ((x1 + 6, y0 + 300), (x1 + 10, y0 + 380), (x1 + 6, y0 + 460)):                  # dedos
        d.ellipse((fx - 30, fy - 34, fx + 30, fy + 34), fill=(8, 8, 12)); d.ellipse((fx - 25, fy - 29, fx + 25, fy + 29), fill=PIELT)
    d.ellipse((x0 - 46, y1 - 260, x0 + 40, y1 - 140), fill=(8, 8, 12)); d.ellipse((x0 - 40, y1 - 254, x0 + 34, y1 - 146), fill=PIELT)   # pulgar
    return img

# ---------- el salón ----------
def _plaid(F, x0, x1, y0, y1, hw, base=MANTA):
    """rayas de cuadros dentro de una forma: hw(y) = (xa, xb) bordes de la forma a la altura y"""
    for k in range(1, 7):
        y = lerp(y0, y1, k / 7)
        xa, xb = hw(y)
        if xb - xa > 8: F.line([(xa + 4, y), (xb - 4, y)], MANTA_O if k % 2 else MANTA_L, 7)
    for k in range(1, 6):
        q = k / 6; pts = []
        for j in range(9):
            y = lerp(y0, y1, j / 8); xa, xb = hw(y); pts.append((lerp(xa, xb, q), y))
        F.line(pts, MANTA_O if k % 2 else MANTA_L, 6)

def bulto_manta(F, t, x0=SOFA0 + 10, x1=SOFA1 - 10, y=FLOOR - 228, canas=True):
    """la abuela dormida: un bulto largo bajo la manta roja de cuadros, tapada hasta la cabeza (solo asoma un poco de canas)"""
    cx, rx, ry = (x0 + x1) / 2, (x1 - x0) / 2, 92
    if canas: F.circle((x0 + 40, y - 40), 44, fill=CANAS, outline=(140, 140, 150), w=3)
    pts = [(cx + math.cos(a_) * rx, y + 10 - abs(math.sin(a_)) * ry * (1.0 + 0.25 * math.exp(-((a_ - 3.6) ** 2) * 4)))
           for a_ in np.linspace(math.pi, 2 * math.pi, 28)]
    pts += [(x1 + 20, y + 70), (x0 - 20, y + 70)]
    F.poly(pts, fill=MANTA, outline=(40, 10, 14), w=4)
    def hw(yy):
        u = clamp((y + 10 - yy) / ry)
        w_ = rx * math.sqrt(max(0, 1 - u * u)); return (cx - w_, cx + w_)
    _plaid(F, 0, 0, y - ry + 20, y + 60, hw)
    F.poly([(x1 + 20, y + 70), (x1 - 10, y + 70), (x1 + 30, y + 200), (x1 + 60, y + 190)], fill=_mix(MANTA, (0, 0, 0), 0.2))   # cae al suelo

def sofa(F, t, lleno=True, abolla=0.0):
    x0, x1 = SOFA0, SOFA1
    F.rect(x0, FLOOR - 330, x1, FLOOR - 170, fill=(70, 60, 92), outline=(30, 26, 40), w=5)
    F.rect(x0 - 30, FLOOR - 230, x1 + 30, FLOOR - 60, fill=(84, 72, 110), outline=(30, 26, 40), w=5)
    for xx in (x0 - 30, x1 - 10): F.rect(xx, FLOOR - 260, xx + 40, FLOOR - 60, fill=(76, 64, 100), outline=(30, 26, 40), w=4)
    for xx in (x0, x1 - 20): F.rect(xx, FLOOR - 60, xx + 20, FLOOR, fill=(30, 24, 20))
    F.ellipse((x0 + 70, FLOOR - 250), 60, 32, fill=(220, 214, 200), outline=(120, 110, 100), w=3)    # almohada
    if lleno: bulto_manta(F, t)
    elif abolla > 0:
        F.ellipse((x0 + 70, FLOOR - 246), 40, 12, fill=(170, 164, 150))                              # hueco en la almohada
        F.ellipse(((x0 + x1) / 2, FLOOR - 226), 200, 16, fill=(64, 54, 86))                          # hundido donde estaba
    F.ellipse((SOFA0 + 160, FLOOR + 22), 44, 14, fill=(170, 120, 150)); F.ellipse((SOFA0 + 250, FLOOR + 26), 44, 14, fill=(170, 120, 150))   # pantuflas

def arbol(F, t, x=1230, k=1.0):
    F.rect(x - 18, FLOOR - 120, x + 18, FLOOR - 20, fill=(70, 46, 30))
    F.rect(x - 60, FLOOR - 60, x + 60, FLOOR, fill=(150, 30, 40))
    for i, (w_, y0, y1) in enumerate(((230, FLOOR - 120, FLOOR - 380), (190, FLOOR - 300, FLOOR - 560), (140, FLOOR - 480, FLOOR - 730))):
        F.poly([(x - w_, y0), (x + w_, y0), (x, y1)], fill=(28, 74, 46))
    out = luces(F, [(x - 200, FLOOR - 160), (x + 160, FLOOR - 300), (x - 140, FLOOR - 420), (x + 110, FLOOR - 560), (x - 70, FLOOR - 640)], t, r=11)
    F.poly([(x, FLOOR - 790), (x + 18, FLOOR - 740), (x + 52, FLOOR - 740), (x + 24, FLOOR - 714), (x + 34, FLOOR - 676),
            (x, FLOOR - 700), (x - 34, FLOOR - 676), (x - 24, FLOOR - 714), (x - 52, FLOOR - 740), (x - 18, FLOOR - 740)], fill=(255, 214, 70))
    return out

VX0, VY0, VX1, VY1 = 40, 470, 440, 1000                 # la ventana del salón (vista de lado)
def salon_navidad(F, t, lleno=True, abolla=0.0, abu_fuera=0.0, reloj=True):
    """el salón de lado: ventana nevada a la izquierda, el sofá con el bulto bajo la manta, el árbol a la derecha"""
    F.rect(-900, -400, 2400, FLOOR, fill=(36, 34, 54))
    F.rect(-900, FLOOR, 2400, 3200, fill=(34, 26, 26)); F.line([(-900, FLOOR), (2400, FLOOR)], (60, 46, 44), 6)
    F.rect(-200, FLOOR + 10, 1100, FLOOR + 70, fill=(70, 34, 38))                                     # alfombra
    F.rect(VX0, VY0, VX1, VY1, fill=(12, 18, 40))                                                     # la ventana
    rnd = np.random.default_rng(9)
    for _ in range(24):
        x = rnd.uniform(VX0 + 10, VX1 - 10); y0 = rnd.uniform(0, 1); v = rnd.uniform(40, 80)
        F.circle((x + 8 * math.sin(t + x), VY0 + ((y0 * (VY1 - VY0) + t * v) % (VY1 - VY0))), 4, fill=(200, 210, 236))
    F.rect(VX0, VY1 - 60, VX1, VY1, fill=(190, 200, 224))                                             # nieve en el alféizar de fuera
    if abu_fuera > 0:                                                                                 # la abuela de verdad, afuera
        cx, cy = 200, 800
        F.ellipse((cx, cy + 130), 110, 60, fill=_mix((12, 18, 40), CHAL, abu_fuera))
        F.ellipse((cx, cy), 56, 64, fill=_mix((12, 18, 40), CANAS, abu_fuera))
        F.ellipse((cx, cy + 8), 44, 52, fill=_mix((12, 18, 40), FRIA, abu_fuera))
        F.circle((cx, cy - 64), 24, fill=_mix((12, 18, 40), CANAS, abu_fuera))
        for s_ in (-1, 1):
            F.circle((cx + s_ * 18, cy), 14, outline=_mix((12, 18, 40), (176, 146, 84), abu_fuera), w=4)
            F.circle((cx + s_ * 18, cy), 4.5, fill=(30, 24, 22))
        F.arc((cx, cy + 40), 14, 210, 330, (90, 40, 46), 4)
        F.rect(cx + 50, cy + 40, cx + 84, cy + 104, fill=(20, 20, 24)); F.rect(cx + 54, cy + 44, cx + 80, cy + 100, fill=_mix((12, 18, 40), AZUL, abu_fuera))
    F.rect(VX0 - 20, VY0 - 20, VX1 + 20, VY0, fill=(220, 220, 226)); F.rect(VX0 - 20, VY1, VX1 + 20, VY1 + 24, fill=(220, 220, 226))
    for xx in (VX0 - 20, (VX0 + VX1) / 2 - 8, VX1): F.rect(xx, VY0, xx + 20 if xx != (VX0 + VX1) / 2 - 8 else xx + 16, VY1, fill=(220, 220, 226))
    F.rect(VX0, (VY0 + VY1) / 2 - 8, VX1, (VY0 + VY1) / 2 + 8, fill=(220, 220, 226))
    out = luces(F, [(VX0 - 30, VY0 - 30), ((VX0 + VX1) / 2, VY0 - 60), (VX1 + 30, VY0 - 30)], t, r=11)
    if reloj: reloj_3am(F, 830, 640, 0.32)
    out += arbol(F, t)
    sofa(F, t, lleno=lleno, abolla=abolla)
    return out

def manta_pie(F, t, x, k=1.0, h=600, ojos=1.0, mano=0.0, f=-1, mano_a=None):
    """la manta roja de cuadros, de pie como una persona tapada entera; en el hueco de la cara, dos ojos; una mano gris
    de dedos largos sale hacia mano_a (punto de mundo) con mano 0-1"""
    if k <= 0.01: return None
    yt = FLOOR - h * k
    hr = 78
    F.circle((x, yt + hr), hr, fill=MANTA, outline=(40, 10, 14), w=4)
    body = [(x - 165, FLOOR), (x - 130, yt + 200), (x - hr, yt + hr + 10), (x + hr, yt + hr + 10), (x + 130, yt + 200), (x + 170, FLOOR)]
    F.poly(body, fill=MANTA, outline=(40, 10, 14), w=4)
    F.circle((x, yt + hr), hr - 4, fill=MANTA)
    def hw(yy):
        if yy < yt + 200: u = clamp((yy - yt - hr) / (200 - hr)); w_ = lerp(hr, 130, u)
        else: u = clamp((yy - yt - 200) / (FLOOR - yt - 200)); w_ = lerp(130, 168, u)
        return (x - w_, x + w_)
    _plaid(F, 0, 0, yt + hr + 20, FLOOR - 10, hw)
    for dx in (-90, -20, 60, 120):                                                                    # pliegues
        F.line([(x + dx * 0.6, yt + 240), (x + dx, FLOOR - 4)], MANTA_O, 5)
    fx = x + f * 22
    F.ellipse((fx, yt + hr + 8), 46, 56, fill=(4, 3, 5))                                              # el hueco de la cara
    F.circle((x - f * 30, yt + 12), 22, fill=CANAS)                                                   # un mechón de canas
    if ojos > 0:
        for s_ in (-1, 1):
            ex, ey = fx + s_ * 17, yt + hr
            F.ellipse((ex, ey), 9, 7 * ojos, fill=(220, 214, 196)); F.circle((ex + f * 2, ey), 2.5, fill=(0, 0, 0))
    if mano > 0 and mano_a is not None:
        sx_, sy_ = x + f * 110, yt + 230
        ex_ = lerp(sx_, mano_a[0], ease(mano)); ey_ = lerp(sy_, mano_a[1], ease(mano))
        F.line([(sx_, sy_), (ex_, ey_)], MANTA, 34)
        F.line([(sx_ + f * 20, sy_ + 10), (ex_, ey_)], GRISM, 16)
        for j in range(4):                                                                            # dedos largos
            F.line([(ex_, ey_), (ex_ + f * (26 + 6 * j), ey_ + 8 + 12 * j), (ex_ + f * (40 + 6 * j), ey_ + 40 + 10 * j)], GRISM, 7)
    return (fx, yt + hr)

TU_X = 330
TU_X2 = 560                                    # junto a la ventana, de espaldas al sofá
def tu_pie(F, t, face="scared", jit=0.4, f=1, x=TU_X, rigido=0.0):
    """tú de pie con el celular delante, iluminándote la cara"""
    p = add(pose(a1u=lerp(80, 70, rigido), a1l=lerp(80, 90, rigido), a2u=-15, a2l=30, l1u=5, l1l=-2, l2u=-5, l2l=-2), jitter(t, jit, 3))
    J = YO.draw(F, p, x, FLOOR, f=f, face=face, t=t)
    hx, hy = J["a1h"]
    F.rect(hx - 10, hy - 60, hx + 20, hy + 8, fill=(16, 16, 22)); F.rect(hx - 4, hy - 54, hx + 14, hy + 2, fill=AZUL)
    return J

# ---------- tu salón visto desde afuera ----------
WX0, WY0, WX1, WY1 = 170, 500, 910, 1240
def tu_frente(F, x, y_hom, sc, t, susto=0.5):
    """tú de frente (de cintura para arriba) con el celular delante del pecho, la cara azul por la pantalla"""
    ink = (8, 8, 12)
    hip, neck = (x, y_hom + 170 * sc), (x, y_hom)
    sh = 20 * sc
    for col, w_ in ((ink, 40 * sc), (TU.shirt, 28 * sc)):
        F.line([hip, neck], col, w_)
        for s_ in (-1, 1):
            F.line([(x + s_ * sh, y_hom + 10 * sc), (x + s_ * 42 * sc, y_hom + 80 * sc), (x + s_ * 12 * sc, y_hom + 70 * sc)], col, w_ * 0.55)
    hx, hy = x, y_hom - 45 * sc; r = 34 * sc
    F.circle((hx, hy), r + 4 * sc, fill=ink); F.circle((hx, hy), r, fill=_mix(PIELT, AZUL, 0.35))
    F.d.chord([*F.P(hx - r, hy - r - 3 * sc), *F.P(hx + r, hy + r * 0.1)], 180, 360, fill=(60, 42, 30))
    for s_ in (-1, 1):
        F.ellipse((hx + s_ * 12 * sc, hy + 2 * sc), 6.5 * sc, 7.5 * sc, fill=(255, 255, 255))
        F.circle((hx + s_ * 12 * sc, hy + 4 * sc), 3 * sc, fill=(10, 10, 14))
    F.ellipse((hx, hy + 20 * sc), 5 * sc, (4 + 5 * susto) * sc, fill=(30, 10, 14))
    F.rect(x - 18 * sc, y_hom + 40 * sc, x + 18 * sc, y_hom + 88 * sc, fill=(16, 16, 22))               # el celular (de espaldas)
    return (hx, hy)

def ventana_ext(t, cam, modo="lleno", sube=0.0, ojos=1.0, mano=0.0, gira_sx=0.0):
    """lo que graba la abuela: tu fachada nevada y, por la ventana iluminada, tú de frente con el celular. Detrás, el sofá.
    modo 'lleno' (el bulto bajo la manta), 'vacio' (sofá vacío), 'pie' (la manta de pie detrás de ti, sube 0-1)"""
    F = Frame(fondo("n"), dict(cam, sx=gira_sx))
    # dentro
    F.rect(WX0, WY0, WX1, WY1, fill=(56, 44, 50))
    F.rect(WX0, 1120, WX1, WY1, fill=(40, 30, 30))
    out = []
    tx = 290                                                                                          # el árbol, al fondo a la izquierda
    for w_, y0, y1 in ((110, 1120, 960), (90, 1010, 850), (66, 900, 760)): F.poly([(tx - w_, y0), (tx + w_, y0), (tx, y1)], fill=(26, 66, 42))
    out += luces(F, [(tx - 90, 1080), (tx + 70, 990), (tx - 60, 920), (tx + 40, 840)], t, r=8)
    sx0, sx1, sy = 600, 900, 1080                                                                     # el sofá, al fondo a la derecha
    F.rect(sx0, sy - 120, sx1, sy - 40, fill=(70, 60, 92)); F.rect(sx0 - 14, sy - 60, sx1 + 14, sy + 30, fill=(84, 72, 110))
    if modo == "lleno":
        F.ellipse((750, sy - 70), 140, 52, fill=MANTA); F.circle((630, sy - 92), 24, fill=CANAS)
        for k in range(-2, 3): F.line([(750 + k * 45, sy - 110), (750 + k * 45, sy - 30)], MANTA_O, 4)
    else:
        F.ellipse((750, sy - 58), 110, 8, fill=(60, 50, 80))
    fig = None
    if modo == "pie" and sube > 0:                                                                    # la manta de pie, tras tu hombro
        fx_, fy_ = lerp(700, 640, ease(sube)), lerp(1120, 690, ease(sube))
        F.poly([(fx_ - 110, 1260), (fx_ - 80, fy_ + 120), (fx_ - 58, fy_ + 50), (fx_ + 58, fy_ + 50), (fx_ + 80, fy_ + 120), (fx_ + 110, 1260)], fill=MANTA)
        F.circle((fx_, fy_ + 50), 62, fill=MANTA)
        for k in range(-2, 3): F.line([(fx_ + k * 30, fy_ + 110), (fx_ + k * 40, 1250)], MANTA_O if k % 2 else MANTA_L, 6)
        for j in range(1, 5): F.line([(fx_ - 70 - j * 8, fy_ + 80 + j * 70), (fx_ + 70 + j * 8, fy_ + 80 + j * 70)], MANTA_O, 5)
        F.ellipse((fx_ - 10, fy_ + 58), 36, 44, fill=(4, 3, 5))
        F.circle((fx_ + 30, fy_ - 4), 16, fill=CANAS)
        if ojos > 0:
            for s_ in (-1, 1):
                F.ellipse((fx_ - 10 + s_ * 14, fy_ + 52), 8, 6 * ojos, fill=(220, 214, 196)); F.circle((fx_ - 10 + s_ * 14, fy_ + 52), 2.5, fill=(0, 0, 0))
        fig = (fx_ - 10, fy_ + 52)
    c = tu_frente(F, 470, 900, 1.6, t, susto=0.3 + 0.7 * (modo != "lleno"))
    if mano > 0 and fig is not None:                                                                  # la mano gris en tu hombro
        ex_, ey_ = lerp(640, 530, ease(mano)), lerp(1000, 905, ease(mano))
        F.line([(650, 1010), (ex_, ey_)], GRISM, 14)
        for j in range(4): F.line([(ex_, ey_), (ex_ - 22 - 4 * j, ey_ - 4 + 10 * j), (ex_ - 30 - 4 * j, ey_ + 24 + 8 * j)], GRISM, 6)
    # fuera (tapa lo que sobra de dentro)
    for r_ in ((-900, -400, 2000, WY0), (-900, WY1, 2000, 3000), (-900, WY0, WX0, WY1), (WX1, WY0, 2000, WY1)):
        F.rect(*r_, fill=(40, 36, 50))
    for y in range(-400, 3000, 70):
        if not (WY0 - 10 < y < WY1 + 10): F.line([(-900, y), (2000, y)], (30, 27, 38), 4)
        else:
            F.line([(-900, y), (WX0, y)], (30, 27, 38), 4); F.line([(WX1, y), (2000, y)], (30, 27, 38), 4)
    F.rect(WX0 - 24, WY0 - 24, WX1 + 24, WY0, fill=(220, 220, 226)); F.rect(WX0 - 40, WY1, WX1 + 40, WY1 + 34, fill=(220, 220, 226))
    F.rect(WX0 - 24, WY0, WX0, WY1, fill=(220, 220, 226)); F.rect(WX1, WY0, WX1 + 24, WY1, fill=(220, 220, 226))
    F.poly([(WX0 - 40, WY1 + 4), (WX1 + 40, WY1 + 4), (WX1 + 10, WY1 - 20), (WX0 - 10, WY1 - 20)], fill=(236, 240, 250))   # nieve
    out += luces(F, [(WX0 - 40, WY0 - 40), ((WX0 + WX1) / 2, WY0 - 80), (WX1 + 40, WY0 - 40)], t, r=13)
    F.rect(-900, 1560, 2000, 3000, fill=(196, 204, 226))
    _copos(F, t, n=70, y0=-200, y1=2200, seed=7)
    gl = [((c[0], c[1] + 30), 170, 0.9), ((tx, 960), 200, 0.5), ((540, 880), 420, 0.35)]
    if fig: gl.append((fig, 90, 0.35))
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.32, warm=CALIDO)
    return img, F, c, fig

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 LA ABUELA"), 200, 64, (255, 255, 255)), (tr("TE LLAMA DESDE AFUERA…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE"), 420, 120, (255, 40, 50)), (tr("GIRES"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ TE HABRÍAS GIRADO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=(255, 214, 0), anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _gl(out, it=0.45, r=70):
    return [(p, r, it) for p, col in out]

# ---------- escenas ----------
def abuela(t, D, fi):
    """primer fotograma: el salón a oscuras con la abuela dormida bajo la manta en el sofá y, delante, tu celular con la
    videollamada: la abuela, en la nieve, afuera. Las dos a la vez"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(610, 640, k), y=lerp(1000, 1010, k), z=lerp(1.45, 1.58, k)))
    out = salon_navidad(F, t)
    img = iluminar(F.finish(), F, [], glows=[((830, FLOOR - 240), 300, 0.65), ((650, FLOOR - 270), 120, 0.5), ((1230, FLOOR - 400), 300, 0.5)] + _gl(out),
                   amb=0.34, warm=LUNA)
    vid = porche_abuela(t, cerca=0.6, mira=(0.0, 0.3))
    vib = 1.0 if (t % 1.2) < 0.4 and t < D * 0.5 else 0.0
    def ov(im): return movil_video(im, vid, t, box=(50, 630, 560, 1490), vib=vib)
    return img, dict(grain=7, overlay=ov, flash=(ROJO, 0.18 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.03))

def nieve(t, D, fi):
    """su cámara a pantalla completa: la abuela tiembla en tu porche, nevando, con tu puerta y la corona detrás"""
    c = 0.2 * ease(seg(t, 0, D))
    mx = math.sin(t * 1.6) * 0.8
    img = ui_video(porche_abuela(t, cerca=c, mira=(mx, 0.2)), t)
    return img, dict(grain=8, tint=((255, 0, 30), 0.02))

def abreme(t, D, fi):
    """se pega a la cámara y te habla, con vaho"""
    c = lerp(0.2, 0.75, ease(seg(t, 0, D * 0.7)))
    img = ui_video(porche_abuela(t, cerca=c, habla=1.0 if 0.15 < t < D * 0.85 else 0.0, mira=(0.0, 0.0)), t)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.04 * seg(t, D * 0.6, D)))

def sofa_esc(t, D, fi):
    """el salón de lado: tú con el celular, mirando el sofá; la cámara se acerca al bulto, tapado hasta la cabeza"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(640, 760, k), y=lerp(1040, 1060, k), z=lerp(0.95, 1.6, k)))
    out = salon_navidad(F, t)
    J = tu_pie(F, t, face="scared", jit=0.3)
    img = iluminar(F.finish(), F, [], glows=[((830, FLOOR - 240), 300, 0.6), (J["head"], 150, 0.6), ((1230, FLOOR - 400), 300, 0.4)] + _gl(out),
                   amb=0.3, warm=LUNA)
    pp = ease_back(seg(t, D * 0.55, D * 0.65))
    a = _scr(F, SOFA0 + 50, FLOOR - 330)
    def ov(im):
        _pop(ImageDraw.Draw(im), (a[0] + 40, a[1] - 70), tr("¿LA ABUELA?"), pp, col=(255, 214, 0), fs=72)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.03 + 0.04 * k))

def ventana(t, D, fi):
    """la abuela gira la cámara de golpe: tu fachada, la ventana iluminada… y tú dentro, de frente, con el celular"""
    tg = D * 0.3
    if t < tg:
        sx = -1400 * ease(seg(t, tg - 0.25, tg))
        img = ui_video(porche_abuela(t, cerca=0.6, mira=(0.9, 0.0), sx=sx), t)
        return img, dict(grain=8, glitch=0.3 if t > tg - 0.2 else 0.0)
    q = t - tg
    k = ease(seg(q, 0.3, D - tg))
    cam = dict(x=lerp(540, 540, k), y=lerp(960, 900, k), z=lerp(0.92, 1.08, k))
    img, F, c, _ = ventana_ext(t, cam, modo="lleno", gira_sx=1400 * (1 - ease(seg(q, 0, 0.25))))
    img = ui_video(img, t)
    pp = ease_back(seg(q, D * 0.35, D * 0.45))
    a = _scr(F, c[0], c[1])
    def ov(im):
        d = ImageDraw.Draw(im)
        if pp > 0:
            d.line([(a[0] - 200, a[1] - 250), (a[0] - 50, a[1] - 70)], fill=(255, 214, 0), width=int(9 * pp) + 1)
            _pop(d, (a[0] - 230, a[1] - 300), tr("TÚ"), pp, col=(255, 214, 0), fs=100)
        return im
    return img, dict(grain=8, overlay=ov, glitch=0.3 if q < 0.2 else 0.0, tint=((255, 0, 30), 0.03))

def vacio(t, D, fi):
    """zoom a la ventana: tú… y detrás, el sofá vacío, sin la manta. Un círculo amarillo lo marca"""
    k = ease(seg(t, 0, D * 0.8))
    cam = dict(x=lerp(540, 600, k), y=lerp(900, 930, k), z=lerp(1.08, 1.55, k))
    tv = D * 0.45
    img, F, c, _ = ventana_ext(t, cam, modo="lleno" if t < tv else "vacio")
    img = ui_video(img, t, botones=False)
    pp = ease_back(seg(t, tv + 0.2, tv + 0.4))
    a = _scr(F, 750, 1040)
    def ov(im):
        d = ImageDraw.Draw(im)
        if pp > 0:
            rx, ry = 190 * F.z * pp, 80 * F.z * pp
            d.ellipse((a[0] - rx, a[1] - ry, a[0] + rx, a[1] + ry), outline=(255, 214, 0), width=10)
            _pop(d, (a[0], a[1] - 80 * F.z - 70), tr("VACÍO"), pp, col=(255, 214, 0), fs=96)
        return im
    hit = max(0, 1 - abs(t - tv) / 0.15)
    return img, dict(grain=9, overlay=ov, flash=((255, 255, 255), 0.3 * hit), tint=((255, 0, 30), 0.03 + 0.05 * seg(t, tv, D)))

def detras(t, D, fi):
    """en la pantalla, la manta se alza detrás de ti y su mano gris va a tu hombro. Corte: el salón por dentro. Está ahí"""
    tc = D * 0.6
    if t < tc:
        k = ease(seg(t, 0, tc))
        cam = dict(x=lerp(600, 570, k), y=lerp(930, 860, k), z=lerp(1.55, 1.85, k))
        img, F, c, fig = ventana_ext(t, cam, modo="pie", sube=seg(t, 0.1, tc * 0.6), mano=seg(t, tc * 0.6, tc))
        img = ui_video(img, t, botones=False)
        return img, dict(grain=10, tint=((255, 0, 30), 0.04 + 0.06 * seg(t, 0, tc)))
    q = t - tc
    k = ease(seg(q, 0, D - tc))
    F = Frame(fondo("a"), dict(x=lerp(480, 500, k), y=lerp(960, 930, k), z=lerp(1.25, 1.45, k), sx=noise(t * 40) * 12 * max(0, 1 - q / 0.4)))
    out = salon_navidad(F, t, lleno=False, abolla=1.0, abu_fuera=1.0)
    J = tu_pie(F, t, face="scared", jit=0.15, f=-1, rigido=1.0, x=TU_X2)
    manta_pie(F, t, TU_X2 + 200, h=640, mano=1.0, f=-1, mano_a=(J["neck"][0] + 20, J["neck"][1] + 10))
    img = iluminar(F.finish(), F, [], glows=[(J["head"], 170, 0.7), ((TU_X2 + 200, FLOOR - 560), 160, 0.35), ((200, 820), 170, 0.5)] + _gl(out, 0.3),
                   amb=0.26, warm=LUNA)
    hit = max(0, 1 - q / 0.2)
    return img, dict(grain=10, flash=((255, 255, 255), 0.5 * hit), glitch=0.35 if q < 0.18 else 0.0, tint=((255, 0, 30), 0.08))

def final(t, D, fi):
    """el salón por dentro, en penumbra: tú, quieto, con el celular; la manta de pie a tu espalda, la mano en tu hombro;
    afuera, la abuela de verdad en la ventana. La regla"""
    k = ease(seg(t, 0, D * 0.35))
    F = Frame(fondo("a"), dict(x=lerp(500, 480, k), y=lerp(930, 780, k), z=lerp(1.45, 1.25, k)))
    out = salon_navidad(F, t, lleno=False, abolla=1.0, abu_fuera=1.0)
    J = tu_pie(F, t, face="scared", jit=0.12, f=-1, rigido=1.0, x=TU_X2)
    manta_pie(F, t, TU_X2 + 200, h=640, mano=1.0, f=-1, mano_a=(J["neck"][0] + 20, J["neck"][1] + 10), ojos=0.6 + 0.4 * (math.sin(t * 3) > -0.8))
    img = iluminar(F.finish(), F, [], glows=[(J["head"], 160, 0.6), ((200, 820), 170, 0.45)] + _gl(out, 0.25), amb=0.2, warm=LUNA)
    pp = ease_back(seg(t, D * 0.36, D * 0.46)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(abuela=abuela, nieve=nieve, abreme=abreme, sofa=sofa_esc, ventana=ventana, vacio=vacio, detras=detras, final=final)
PAUSA = dict(abuela=0.25, nieve=0.25, abreme=0.3, sofa=0.3, ventana=0.25, vacio=0.3, detras=0.35, final=1.2)
