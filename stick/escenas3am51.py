"""Si oyes esto a las 3AM — 51: "Los dos papás". Nochebuena. A las tres papá te escribe que olvidó las llaves, pero
papá ronca en su cuarto. Por el vidrio de la puerta de la calle está papá, con su bufanda, sonriendo. La puerta de su
cuarto se abre y papá, en pijama, se pone un dedo en la boca: "No abras. Yo no te escribí". Afuera, papá golpea el
vidrio. Y entonces lo oyes: los ronquidos siguen en su cuarto. Detrás del papá del pasillo, papá duerme en su cama.
Piezas nuevas reutilizables: papa_cara (el tío de la 50 vestido de papá: abrigo con bufanda o pijama de rayas, con
dedo en la boca, ojos cerrados, sonrisa que se estira), entrada (la entrada de la casa en Nochebuena: puerta de la calle
con vidrio y alguien detrás, el pasillo con la puerta del cuarto iluminada y alguien en ella, y el árbol en medio),
cuarto_papa (el pasillo con la puerta del cuarto abierta y papá dormido en la cama, al fondo), _luces_multi y _sombra."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import cara_tio, _mano, _bokeh_luces, PIEL_T, PELO_T, GRISP

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
LUNA = (170, 190, 255)
VERDE = (90, 220, 120)
ABRIGO = (58, 60, 72)
BUFANDA = (200, 30, 40)
PIJAMA = (120, 160, 220)
PARED = (70, 52, 48)
MADERA = (96, 58, 36)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- papá ----------
def papa_cara(F, c, r, t, ropa="abrigo", dedo=0.0, dormido=False, gris=0.0, **kw):
    """papá en primer plano. ropa 'abrigo' (llega de la cena: abrigo gris y bufanda roja) o 'pijama' (rayas azules).
    dedo 0-1: sube el índice a la boca ('shhh'); dormido: ojos cerrados"""
    hx, hy = c
    piel = _mix(PIEL_T, GRISP, gris)
    rim = kw.pop("rim", None)
    if rim:
        F.ellipse((hx, hy + r * 2.1), r * 1.86, r * 1.06, fill=rim)
        F.ellipse((hx, hy - r * 0.05), r * 0.92, r * 1.1, fill=rim)
    if ropa == "abrigo":
        ab = _mix(ABRIGO, (30, 30, 36), gris * 0.5)
        F.ellipse((hx, hy + r * 2.1), r * 1.8, r * 1.0, fill=ab)
        for s_ in (-1, 1):                                                                             # solapas
            F.poly([(hx + s_ * r * 0.45, hy + r * 1.1), (hx + s_ * r * 0.1, hy + r * 2.0), (hx + s_ * r * 0.85, hy + r * 1.6)], fill=_osc(ab, 1.3))
        F.rect(hx - r * 0.27, hy + r * 0.72, hx + r * 0.27, hy + r * 1.1, fill=_osc(piel, 0.86))
        bf = _mix(BUFANDA, (80, 40, 44), gris * 0.5)
        F.ellipse((hx, hy + r * 1.12), r * 0.62, r * 0.22, fill=bf, outline=_osc(bf, 0.6), w=r * 0.02)    # bufanda al cuello
        F.poly([(hx + r * 0.15, hy + r * 1.15), (hx + r * 0.45, hy + r * 1.2), (hx + r * 0.5, hy + r * 2.0), (hx + r * 0.2, hy + r * 2.0)], fill=bf)
        for k in range(3): F.line([(hx + r * (0.2 + k * 0.1), hy + r * 1.98), (hx + r * (0.2 + k * 0.1), hy + r * 2.12)], bf, r * 0.035)
    else:
        pj = _mix(PIJAMA, (60, 66, 80), gris * 0.5)
        F.ellipse((hx, hy + r * 2.1), r * 1.75, r * 1.0, fill=pj)
        for k in range(-5, 6):                                                                         # rayas del pijama
            F.line([(hx + k * r * 0.3, hy + r * 1.2), (hx + k * r * 0.34, hy + r * 3.0)], _osc(pj, 0.72), r * 0.06)
        F.rect(hx - r * 0.27, hy + r * 0.72, hx + r * 0.27, hy + r * 1.15, fill=_osc(piel, 0.86))
        for s_ in (-1, 1):                                                                             # cuello de la camisa
            F.poly([(hx, hy + r * 1.25), (hx + s_ * r * 0.42, hy + r * 1.05), (hx + s_ * r * 0.5, hy + r * 1.35)], fill=(236, 240, 248), outline=_osc(pj, 0.6), w=r * 0.015)
    cara_tio(F, c, r, t, cuerpo=False, gris=gris, **kw)
    if dormido:
        for s_ in (-1, 1):
            ex, ey = hx + s_ * r * 0.32, hy + r * 0.02
            F.ellipse((ex, ey), r * 0.2, r * 0.16, fill=piel)
            F.arc((ex, ey - r * 0.06), r * 0.14, 20, 160, _osc(piel, 0.5), r * 0.035)
    if dedo > 0.02:                                                                                    # 'shhh': el índice a la boca
        fy = lerp(hy + r * 1.9, hy + r * 1.05, ease(dedo))
        F.ellipse((hx + r * 0.08, fy), r * 0.22, r * 0.2, fill=_osc(piel, 0.95), outline=_osc(piel, 0.65), w=r * 0.02)
        F.line([(hx + r * 0.02, fy - r * 0.1), (hx, fy - r * 0.52)], _osc(piel, 0.65), r * 0.13)
        F.line([(hx + r * 0.02, fy - r * 0.1), (hx, fy - r * 0.52)], _osc(piel, 0.97), r * 0.09)

# ---------- luz ----------
def _luces_multi(img, lights, amb=0.4):
    """lights: [(cx, cy, radio, fuerza, color)] en coordenadas de pantalla"""
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.asarray(img, np.float32)
    kt = np.zeros((h, w), np.float32); add = np.zeros((h, w, 3), np.float32)
    for cx, cy, rad, f, col in lights:
        k = np.clip(1 - np.hypot(xx - cx, yy - cy) / rad, 0, 1) ** 1.4 * f
        kt = np.maximum(kt, k); add += k[..., None] * np.array(col, np.float32) * 0.1
    out = a * (amb + (1 - amb) * kt[..., None]) + add
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def _sombra(img, cx, cy, rx, ry, k=0.6):
    """oscurece una elipse suave (la cara a contraluz)"""
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.clip(1.6 - np.hypot((xx - cx) / rx, (yy - cy) / ry), 0, 1)[..., None]
    a = np.asarray(img, np.float32)
    return Image.fromarray(np.clip(a * (1 - m * (1 - k)), 0, 255).astype(np.uint8))

# ---------- la entrada ----------
WIN = (100, 600, 500, 1300)                 # el vidrio de la puerta de la calle
DOOR = (50, 480, 540, 2400)
HALL = (600, 540, 1070, 2400)              # la puerta del cuarto de papá
PA = (300, 980)                           # papá de afuera
PP = (835, 980)                           # papá del pasillo
RP = 225

def arbol(F, x, base, h, t):
    F.rect(x - 22, base - 40, x + 22, base, fill=(90, 56, 30))
    for i in range(3):
        y0 = base - 40 - i * h * 0.26; w_ = h * (0.42 - i * 0.1)
        F.poly([(x - w_, y0), (x + w_, y0), (x, y0 - h * 0.42)], fill=(30, 110 - i * 8, 60), outline=(16, 70, 40), w=3)
    luces(F, [(x - h * 0.36, base - 60), (x + h * 0.3, base - h * 0.3), (x - h * 0.22, base - h * 0.5), (x + h * 0.14, base - h * 0.72)], t, r=11)
    F.circle((x, base - 40 - h * 0.95), h * 0.06, fill=AMAR, outline=(200, 150, 0), w=3)

def nieve(F, x0, y0, x1, y1, t, n=40):
    rnd = np.random.default_rng(7)
    for i in range(n):
        x = lerp(x0, x1, rnd.random()) + math.sin(t * 1.3 + i) * 12
        y = y0 + ((rnd.random() * (y1 - y0) + t * (60 + 40 * rnd.random())) % (y1 - y0))
        F.circle((x, y), 4 + 4 * rnd.random(), fill=(235, 240, 255))

def entrada(t, cam, pa=None, pp=None, saluda=0.0, golpe=0.0, puerta_k=1.0, hall_luz=1.0):
    """la entrada en Nochebuena. pa / pp: kwargs de papa_cara para el de afuera y el del pasillo (None = no está).
    golpe 0-1: las dos manos golpean el vidrio; puerta_k 0-1: la puerta del cuarto
    se abre. Devuelve el Frame"""
    F = Frame(_bokeh_luces("calido"), cam)
    x0, y0, x1, y1 = WIN
    nieve(F, x0, y0, x1, y1, t)
    luces(F, [(x0 - 10, y0 + 40), ((x0 + x1) / 2, y0 + 90), (x1 + 10, y0 + 40)], t, r=12)               # luces del porche
    if pa is not None:
        papa_cara(F, PA, RP, t, ropa="abrigo", **pa)
        if golpe > 0:
            off = 18 * abs(math.sin(t * 9)) * golpe
            for s_ in (-1, 1): _mano(F, PA[0] + s_ * 135, 1190 - off, 1.5, gris=pa.get("gris", 0.0))
    # pared y puerta de la calle alrededor del vidrio
    F.rect(-2000, -2000, 3000, DOOR[1], fill=PARED)
    F.rect(-2000, -2000, DOOR[0], 4000, fill=PARED)
    F.rect(DOOR[2], -2000, 3000, 4000, fill=PARED)
    for r_ in ((DOOR[0], DOOR[1], DOOR[2], y0), (DOOR[0], y1, DOOR[2], DOOR[3]), (DOOR[0], y0, x0, y1), (x1, y0, DOOR[2], y1)):
        F.rect(*r_, fill=MADERA)
    F.rect(x0 - 12, y0 - 12, x1 + 12, y1 + 12, outline=(60, 34, 20), w=14)
    for k in range(2):                                                                                 # reflejos del vidrio
        F.line([(x0 + 20, y0 + 150 + k * 60), (x0 + 120 + k * 50, y0 + 30)], (230, 236, 255), 4)
    for k in range(3): F.rect(DOOR[0] + 60, y1 + 80 + k * 200, DOOR[2] - 60, y1 + 240 + k * 200, outline=_osc(MADERA, 0.75), w=6)
    F.circle((DOOR[2] - 50, 1460), 18, fill=(210, 170, 60))                                            # pomo
    F.rect(DOOR[0] - 20, DOOR[1] - 20, DOOR[2] + 20, DOOR[1], fill=(50, 30, 20))
    # el pasillo: la puerta del cuarto de papá
    h0, hy0, h1, hy1 = HALL
    F.rect(h0, hy0, h1, hy1, fill=_mix((250, 210, 150), (20, 18, 24), 1 - hall_luz))
    F.rect(h0, hy0 + 600, h1, hy1, fill=_mix((180, 130, 90), (14, 12, 18), 1 - hall_luz))              # suelo del cuarto
    F.rect(h0 - 30, hy0 - 30, h1 + 30, hy0, fill=(50, 30, 20)); F.rect(h0 - 30, hy0, h0, hy1, fill=(50, 30, 20)); F.rect(h1, hy0, h1 + 30, hy1, fill=(50, 30, 20))
    if pp is not None and puerta_k > 0.05:
        papa_cara(F, PP, RP, t, ropa="pijama", rim=_mix((255, 226, 170), (30, 26, 30), 1 - hall_luz), **pp)
    lw = (h1 - h0) * (1 - ease(puerta_k))                                                              # la hoja de la puerta
    F.poly([(h0, hy0), (h0 + max(lw, 30), hy0 + 20 * (1 - puerta_k)), (h0 + max(lw, 30), hy1), (h0, hy1)], fill=_osc(MADERA, 0.9), outline=(40, 24, 14), w=4)
    arbol(F, 572, 1760, 520, t)
    return F

def luz_entrada(img, F, hall_luz=1.0, pp_sombra=0.62, amb=0.42):
    lights = [(*_scr(F, PA[0], PA[1] - 40), 560 * F.z, 1.0, CALIDO), (*_scr(F, 572, 1500), 330 * F.z, 0.9, (255, 220, 160))]
    if hall_luz > 0: lights.append((*_scr(F, 835, 620), 460 * F.z, hall_luz, (255, 220, 160)))
    img = _luces_multi(img, lights, amb=amb)
    if pp_sombra < 1:
        cx, cy = _scr(F, PP[0], PP[1] + 30)
        img = _sombra(img, cx, cy, RP * 0.62 * F.z, RP * 0.8 * F.z, k=pp_sombra)
    return img

# ---------- el cuarto de papá, al fondo del pasillo ----------
def cuarto_papa(t, cam, pp=None, zzz=1.0, ppos=(300, 1060), pr=290):
    """el pasillo a oscuras con la puerta del cuarto abierta; al fondo, papá dormido en su cama, roncando. Delante, el
    papá del pasillo (pp: kwargs de papa_cara)"""
    F = Frame(gradient((26, 22, 30), (8, 8, 12)), cam)
    F.rect(520, 520, 1000, 1700, fill=(230, 196, 146))                                                 # el cuarto, iluminado por la lamparita
    F.rect(520, 1250, 1000, 1700, fill=(150, 108, 76))
    F.rect(600, 960, 960, 1150, fill=(110, 66, 44), outline=(70, 40, 26), w=6)                         # cabecera
    F.rect(560, 1150, 1000, 1400, fill=(80, 96, 150))                                                  # la cama
    F.ellipse((720, 1170), 110, 50, fill=(236, 236, 244))                                              # almohada
    F.ellipse((860, 1230), 220, 90, fill=(96, 112, 170))                                               # el bulto bajo la cobija
    papa_cara(F, (720, 1105), 82, t, ropa="pijama", dormido=True, sonrisa=0.0)
    F.rect(560, 1220, 1000, 1400, fill=(96, 112, 170))                                                 # la cobija hasta el cuello
    F.line([(560, 1222), (1000, 1222)], (140, 156, 210), 10)
    F.circle((960, 800), 40, fill=(255, 236, 180))                                                     # lamparita
    for r_ in ((480, 480, 520, 1700), (1000, 480, 1040, 1700), (480, 480, 1040, 520)): F.rect(*r_, fill=(50, 30, 20))
    if pp is not None:
        papa_cara(F, ppos, pr, t, ropa="pijama", rim=(255, 226, 170), **pp)
    return F

# ---------- pantalla del celular (aviso pequeño) ----------
def aviso(d, p, y=430):
    if p <= 0: return
    a = ease_back(p)
    x0, x1 = 120, 960; h = 150 * a
    d.rounded_rectangle((x0, y - h / 2, x1, y + h / 2), 34, fill=(24, 26, 32), outline=(90, 92, 104), width=4)
    if a < 0.6: return
    d.ellipse((x0 + 24, y - 46, x0 + 116, y + 46), fill=ABRIGO)
    d.text((x0 + 70, y), "P", font=font(48), fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 140, y - 30), tr("Papá · 3:00"), font=font(36), fill=(180, 184, 196), anchor="lm")
    d.text((x0 + 140, y + 26), tr("Llegué. Olvidé las llaves. Ábreme"), font=font(38), fill=(255, 255, 255), anchor="lm")

def zetas(d, x, y, t, k=1.0, fs=90):
    """'Z z z' que suben (ronquidos)"""
    if k <= 0: return
    for i in range(3):
        q = (t * 0.6 + i / 3) % 1
        d.text((x + q * 140 + i * 10, y - q * 260), "Z", font=font(int(fs * (0.6 + 0.6 * q))), fill=(255, 255, 255),
               anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: los dos papás a la vez, grandes: uno detrás del vidrio de la puerta de la calle, iluminado por
    las luces del porche; el otro en la puerta de su cuarto, a contraluz. El árbol en medio"""
    k = ease(seg(t, 0, D))
    F = entrada(t, dict(x=585, y=lerp(1000, 1015, k), z=lerp(1.1, 1.15, k)),
                pa=dict(sonrisa=1.0, ancha=0.1), pp=dict(sonrisa=0.0, mira=(-1.0, 0.0)))
    img = luz_entrada(F.finish(), F, pp_sombra=0.78, amb=0.58)
    pz = seg(t, 2.1, 2.5)
    rz = seg(t, D * 0.62, D * 0.7)
    def ov(im):
        d = ImageDraw.Draw(im)
        aviso(d, pz)
        cx, cy = _scr(F, 880, 700)
        zetas(d, cx, cy, t, rz, fs=80)
        return im
    return img, dict(grain=6, overlay=ov, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def puerta(t, D, fi):
    """papá detrás del vidrio, con su bufanda, saludándote. Cálido, nieve, luces del porche"""
    k = ease(seg(t, 0, D))
    F = entrada(t, dict(x=lerp(310, 300, k), y=lerp(990, 980, k), z=lerp(1.75, 1.95, k)),
                pa=dict(sonrisa=1.0, ancha=0.15, mira=(0.3, 0.0)), pp=None, hall_luz=0.0)
    img = luz_entrada(F.finish(), F, hall_luz=0.0, pp_sombra=1.0, amb=0.6)
    return img, dict(grain=7)

def pasillo(t, D, fi):
    """la puerta del cuarto de papá se abre; la luz de la lamparita recorta a papá, en pijama"""
    k = ease(seg(t, 0, D))
    pk = seg(t, D * 0.25, D * 0.6)
    F = entrada(t, dict(x=lerp(845, 835, k), y=lerp(1040, 990, k), z=lerp(1.45, 1.75, k)),
                pa=None, pp=dict(sonrisa=0.0, mira=(0.0, 0.2)), puerta_k=pk, hall_luz=0.25 + 0.75 * pk)
    img = luz_entrada(F.finish(), F, hall_luz=0.25 + 0.75 * pk, pp_sombra=0.75, amb=0.5)
    return img, dict(grain=8, dark=0.1 * (1 - pk))

def susurro(t, D, fi):
    """papá del pasillo, de cerca, con el dedo en la boca: 'No abras. Yo no te escribí'"""
    k = ease(seg(t, 0, D))
    th = D * 0.38
    F = entrada(t, dict(x=835, y=lerp(1060, 1090, k), z=lerp(1.95, 2.15, k)),
                pa=None, pp=dict(sonrisa=0.0, mira=(0.0, 0.0), habla=0.8 if t > th else 0.0, dedo=seg(t, 0.1, 0.7)))
    img = luz_entrada(F.finish(), F, pp_sombra=0.82, amb=0.5)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03))

def golpes(t, D, fi):
    """papá de afuera golpea el vidrio con las dos manos; su sonrisa se estira. TOC TOC"""
    k = ease(seg(t, 0, D))
    sh = 10 * abs(math.sin(t * 9)) * (0.4 + 0.6 * k)
    F = entrada(t, dict(x=300 + sh * noise(t * 20, 2), y=990, z=lerp(1.65, 1.85, k)),
                pa=dict(sonrisa=1.0, ancha=lerp(0.3, 0.75, k), gris=0.15 * k, ojos_vivos=False, mira=(0.0, 0.0)), pp=None,
                golpe=1.0, hall_luz=0.0)
    img = luz_entrada(F.finish(), F, hall_luz=0.0, pp_sombra=1.0, amb=0.52)
    pops = [ease_back(seg(t, D * q, D * q + 0.18)) for q in (0.08, 0.35, 0.6)]
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((230, 850, 560)[i], (480, 640, 420)[i]), tr("¡TOC!"), p, col=ROJO if i == 2 else (255, 255, 255), fs=100 + 20 * i)
        return im
    hit = max(0.0, 1 - min(abs(t - D * q) for q in (0.08, 0.35, 0.6)) / 0.12)
    return img, dict(grain=9, overlay=ov, flash=((255, 255, 255), 0.18 * hit), tint=((255, 0, 30), 0.03 + 0.03 * k))

def ronquido(t, D, fi):
    """el giro: delante, el papá del pasillo con el dedo en la boca; detrás de él, en la cama, papá sigue dormido. Zzz"""
    k = ease(seg(t, 0, D))
    rv = seg(t, D * 0.35, D * 0.55)
    F = cuarto_papa(t, dict(x=lerp(560, 640, rv), y=lerp(1060, 1080, rv), z=lerp(1.0, 1.18, k)),
                    pp=dict(sonrisa=0.0, dedo=1.0, mira=(0.0, 0.0), ojos_vivos=True))
    img = F.finish()
    img = _luces_multi(img, [(*_scr(F, 760, 1050), 560, 1.0, CALIDO)], amb=0.48)
    cx, cy = _scr(F, 300, 1080)
    img = _sombra(img, cx, cy, 290 * 0.62 * F.z, 290 * 0.8 * F.z, k=0.75)
    zx, zy = _scr(F, 790, 1010)
    def ov(im):
        d = ImageDraw.Draw(im)
        zetas(d, zx, zy, t, rv, fs=90)
        return im
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.03 + 0.04 * rv))

def sonrie(t, D, fi):
    """muy de cerca: el papá del pasillo baja el dedo y sonríe demasiado; los ojos sin brillo. Detrás, papá ronca"""
    k = ease(seg(t, 0, D))
    sm = seg(t, D * 0.25, D * 0.75)
    F = cuarto_papa(t, dict(x=lerp(360, 340, k), y=lerp(1120, 1140, k), z=lerp(1.75, 1.95, k)),
                    pp=dict(sonrisa=sm, ancha=sm, dedo=1 - sm, gris=0.35 * sm, ojos_vivos=sm < 0.3, mira=(0.0, 0.0)))
    img = F.finish()
    img = _luces_multi(img, [(*_scr(F, 760, 1050), 700, 1.0, CALIDO), (*_scr(F, 300, 1200), 600, 0.55, LUNA)], amb=0.42)
    zx, zy = _scr(F, 790, 1010)
    def ov(im):
        zetas(ImageDraw.Draw(im), min(zx, 900), zy, t, 1.0, fs=90)
        return im
    return img, dict(grain=10, overlay=ov, tint=((255, 0, 30), 0.04 + 0.06 * sm), glitch=0.2 if abs(t - D * 0.5) < 0.06 else 0.0)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 HAY"), 200, 64, (255, 255, 255)), (tr("DOS PAPÁS…"), 280, 64, (255, 255, 255)),
                             (tr("NO LE ABRAS"), 420, 110, (255, 40, 50)), (tr("A NINGUNO"), 545, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿A CUÁL LE ABRIRÍAS?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def final(t, D, fi):
    """los dos papás, grises, sonriendo demasiado. La regla"""
    F = entrada(t, dict(x=585, y=820, z=1.08),
                pa=dict(sonrisa=1.0, ancha=0.9, gris=0.4, ojos_vivos=False), pp=dict(sonrisa=1.0, ancha=0.9, gris=0.4, ojos_vivos=False))
    img = luz_entrada(F.finish(), F, pp_sombra=0.8, amb=0.36)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), dark=0.2, glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, puerta=puerta, pasillo=pasillo, susurro=susurro, golpes=golpes, ronquido=ronquido, sonrie=sonrie, final=final)
PAUSA = dict(dos=0.25, puerta=0.25, pasillo=0.25, susurro=0.3, golpes=0.25, ronquido=0.3, sonrie=0.35, final=1.2)
