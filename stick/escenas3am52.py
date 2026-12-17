"""Si oyes esto a las 3AM — 52: "La clave de Nochebuena". Por las estafas con voz falsa, tu familia tiene una clave.
A las tres mamá te escribe desde afuera: se le cerró la puerta. Le pides la clave y te la da: "villancico". Es la buena.
Vas a su cuarto por las llaves… y mamá duerme en su cama. La despiertas y le pides la clave: "¿Qué clave?".
La clave solo la sabe la de verdad… y está afuera, llorando. La de la cama se sienta despacio, sonriendo.
Piezas nuevas reutilizables: cara_mama (mamá de frente: abrigo camel con bufanda verde o pijama lila; dormida, llorando,
con el celular en la mano o con la sonrisa demasiado ancha), entrada_mama (la entrada en Nochebuena: puerta de vidrio
con mamá afuera y, por la puerta del pasillo, mamá en su cama) y cuarto_mama (mamá en su cama, de cerca, con la
lamparita y el reloj; se puede sentar)."""
import math
from PIL import ImageDraw
from motor import *
from escenas3am1 import PELO, reloj_3am
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import _mano, _bokeh_luces, GRISP
from escenas3am51 import (_luces_multi, _sombra, arbol, nieve, zetas, WIN, DOOR, HALL, PARED, MADERA)

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
LUNA = (170, 190, 255)
VERDE = (60, 200, 110)
PIELM = (238, 204, 180)
CAMEL = (176, 128, 84)
BUF_V = (40, 140, 92)
PIJ_L = (176, 150, 214)
COBIJA = (88, 96, 160)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- mamá ----------
def cara_mama(F, c, r, t, ropa="abrigo", sonrisa=0.5, ancha=0.0, habla=0.0, ojos=0.0, dormido=False, gris=0.0, llora=0.0,
              mira=(0.0, 0.0), rim=None, cuerpo=True, telefono=0.0, ojos_vivos=True):
    """mamá de frente. ropa 'abrigo' (camel con bufanda verde: la de afuera) o 'pijama' (lila: la de la cama).
    sonrisa 0-1: sonrisa dulce; ancha 0-1: sonrisa demasiado ancha, con dientes; habla: la boca se mueve;
    ojos 0-1: de tiernos a abiertos de más; llora 0-1: cejas de pena y lágrimas; telefono 0-1: el celular en la mano"""
    hx, hy = c
    piel = _mix(PIELM, GRISP, gris)
    pelo = _mix(PELO, (44, 38, 36), gris * 0.6)
    if rim:
        F.ellipse((hx, hy + r * 2.1), r * 1.86, r * 1.06, fill=rim)
        F.ellipse((hx, hy - r * 0.05), r * 1.16, r * 1.2, fill=rim)
    F.ellipse((hx, hy - r * 0.05), r * 1.06, r * 1.1, fill=pelo)                                       # melena por detrás
    for s_ in (-1, 1):
        F.poly([(hx + s_ * r * 0.6, hy - r * 0.6), (hx + s_ * r * 1.08, hy - r * 0.1), (hx + s_ * r * 1.12, hy + r * 1.25 + 6 * math.sin(t * 1.5 + s_)),
                (hx + s_ * r * 0.55, hy + r * 1.1)], fill=pelo)
    if cuerpo:
        if ropa == "abrigo":
            ab = _mix(CAMEL, (70, 66, 64), gris * 0.5)
            F.ellipse((hx, hy + r * 2.15), r * 1.8, r * 1.0, fill=ab)
            for s_ in (-1, 1):                                                                         # solapas
                F.poly([(hx + s_ * r * 0.42, hy + r * 1.15), (hx + s_ * r * 0.08, hy + r * 2.1), (hx + s_ * r * 0.85, hy + r * 1.65)], fill=_osc(ab, 1.2))
            F.rect(hx - r * 0.24, hy + r * 0.72, hx + r * 0.24, hy + r * 1.08, fill=_osc(piel, 0.86))
            bf = _mix(BUF_V, (60, 70, 64), gris * 0.5)
            F.ellipse((hx, hy + r * 1.12), r * 0.66, r * 0.24, fill=bf, outline=_osc(bf, 0.6), w=r * 0.02)    # bufanda
            F.poly([(hx - r * 0.1, hy + r * 1.15), (hx - r * 0.42, hy + r * 1.22), (hx - r * 0.48, hy + r * 2.05), (hx - r * 0.18, hy + r * 2.05)], fill=bf)
            for k in range(3): F.line([(hx - r * (0.2 + k * 0.1), hy + r * 2.03), (hx - r * (0.2 + k * 0.1), hy + r * 2.17)], bf, r * 0.035)
        else:
            pj = _mix(PIJ_L, (90, 86, 100), gris * 0.6)
            F.ellipse((hx, hy + r * 2.1), r * 1.7, r * 1.0, fill=pj)
            F.rect(hx - r * 0.24, hy + r * 0.72, hx + r * 0.24, hy + r * 1.15, fill=_osc(piel, 0.86))
            for s_ in (-1, 1):                                                                         # cuello del pijama
                F.poly([(hx, hy + r * 1.28), (hx + s_ * r * 0.42, hy + r * 1.05), (hx + s_ * r * 0.5, hy + r * 1.38)], fill=(240, 236, 248), outline=_osc(pj, 0.6), w=r * 0.015)
            for k in range(3): F.circle((hx, hy + r * (1.5 + k * 0.25)), r * 0.04, fill=(240, 236, 248))      # botones
    F.ellipse((hx, hy), r * 0.8, r * 0.98, fill=piel)                                                  # cara
    F.d.chord([*F.P(hx - r * 0.86, hy - r * 1.1), *F.P(hx + r * 0.86, hy + r * 0.0)], 180, 360, fill=pelo)   # flequillo
    for s_ in (-1, 1): F.circle((hx + s_ * r * 0.48, hy + r * 0.38), r * 0.13, fill=_mix((240, 160, 160), piel, 0.5 + 0.5 * gris))
    up = clamp(ojos)
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.04
        cy_in = -r * lerp(0.2, 0.34, up) - r * 0.1 * llora                                             # cejas (de pena si llora)
        F.line([(hx + s_ * r * 0.15, hy + cy_in), (hx + s_ * r * 0.5, hy - r * lerp(0.17, 0.3, up) + r * 0.04 * llora)], _osc(pelo, 0.8), r * 0.07)
        if dormido:
            F.arc((ex, ey - r * 0.05), r * 0.15, 20, 160, (60, 40, 34), r * 0.04)
            continue
        wy = lerp(0.11, 0.2, up)
        F.ellipse((ex, ey), r * 0.17, r * wy, fill=_mix((250, 250, 250), (226, 228, 224), gris))
        pr = r * lerp(0.075, 0.05, up)
        px, py = ex + mira[0] * r * 0.07, ey + r * 0.01 + mira[1] * r * 0.04
        F.circle((px, py), pr, fill=(20, 16, 14))
        if ojos_vivos: F.circle((px - pr * 0.35, py - pr * 0.4), pr * 0.3, fill=(255, 255, 255))
        if up < 0.5:
            F.d.arc([*F.P(ex - r * 0.19, ey - r * 0.13), *F.P(ex + r * 0.19, ey + r * 0.11)], 195, 345, fill=(40, 30, 26), width=int(F.k(r * 0.035)))
        if llora > 0.05:                                                                               # lágrimas
            dy = r * (0.2 + 0.35 * ((t * 0.7 + (0.5 if s_ > 0 else 0)) % 1))
            F.line([(ex + s_ * r * 0.05, ey + r * 0.13), (ex + s_ * r * 0.07, ey + dy)], (150, 200, 255), r * 0.04 * llora)
            F.circle((ex + s_ * r * 0.07, ey + dy), r * 0.035 * llora, fill=(170, 214, 255))
    F.line([(hx, hy + r * 0.12), (hx - r * 0.06, hy + r * 0.4), (hx + r * 0.04, hy + r * 0.44)], _osc(piel, 0.75), r * 0.05)   # nariz
    my = hy + r * 0.64
    if ancha > 0.05:                                                                                   # la sonrisa demasiado ancha
        sw = lerp(0.34, 0.74, ancha)
        top = [(hx + q * r * sw, my - r * 0.06 * ancha + r * 0.08 * (1 - q * q)) for q in (-1, -0.5, 0, 0.5, 1)]
        low = [(hx + q * r * sw, my + r * (0.1 + 0.3 * ancha + 0.08 * habla * abs(math.sin(t * 14))) * (1 - q * q)) for q in (1, 0.5, 0, -0.5, -1)]
        F.poly(top + low, fill=(24, 8, 12))
        for k in range(-5, 6):
            a = (hx + k * r * sw / 6.2, my + r * 0.07 * (1 - (k / 6.2) ** 2))
            F.line([a, (a[0], a[1] + r * 0.09 * ancha)], (232, 228, 216), r * 0.045)
        F.line(top, _mix((170, 70, 80), (80, 40, 44), gris), r * 0.05)
    elif habla > 0.02:
        o = habla * (0.5 + 0.5 * math.sin(t * 15) * (0.6 + 0.4 * math.sin(t * 4.7)))
        F.ellipse((hx, my + r * 0.04), r * 0.18, r * (0.04 + 0.12 * o), fill=(90, 24, 34))
    else:
        cv = sonrisa - 0.6 * llora                                                                     # >0 sonríe, <0 pena
        F.line([(hx - r * 0.24, my - r * 0.04 * cv), (hx, my + r * 0.07 * cv), (hx + r * 0.24, my - r * 0.04 * cv)], (170, 70, 80), r * 0.05)
    if telefono > 0.02:                                                                                # el celular en la mano, junto a la cara
        px_, py_ = hx + r * 0.95, hy + lerp(r * 2.2, r * 0.9, ease(telefono))
        F.rect(px_ - r * 0.2, py_ - r * 0.36, px_ + r * 0.2, py_ + r * 0.36, fill=(20, 22, 28), outline=(90, 92, 104), w=r * 0.02)
        F.rect(px_ - r * 0.16, py_ - r * 0.3, px_ + r * 0.16, py_ + r * 0.3, fill=(170, 210, 255))
        F.ellipse((px_ - r * 0.05, py_ + r * 0.3), r * 0.26, r * 0.2, fill=_osc(piel, 0.95), outline=_osc(piel, 0.65), w=r * 0.02)
    return (hx, hy)

# ---------- la entrada: mamá afuera, y mamá en su cama al fondo del pasillo ----------
PA = (300, 980)                           # mamá de afuera
PC = (835, 1010)                          # mamá en la cama (por la puerta del pasillo)
RA, RC = 225, 165

def cama_pasillo(F, t, pc, hall_luz=1.0):
    """dentro del marco de la puerta del cuarto: pared cálida, cabecera, almohada y mamá con la cobija hasta el cuello"""
    h0, hy0, h1, hy1 = HALL
    F.rect(h0, hy0, h1, hy1, fill=_mix((236, 196, 140), (20, 18, 24), 1 - hall_luz))
    F.rect(h0 + 30, PC[1] - RC * 1.6, h1 - 30, PC[1] + RC * 0.2, fill=_mix((110, 66, 44), (20, 14, 12), 1 - hall_luz), outline=(70, 40, 26), w=6)
    F.ellipse((PC[0], PC[1] + RC * 0.75), RC * 1.5, RC * 0.5, fill=_mix((236, 236, 244), (40, 40, 50), 1 - hall_luz))   # almohada
    if pc is not None:
        cara_mama(F, PC, RC, t, ropa="pijama", **pc)
    cy = PC[1] + RC * 1.05
    F.poly([(h0 - 40, cy + 30), (PC[0] - RC * 0.6, cy), (PC[0] + RC * 0.6, cy), (h1 + 40, cy + 30), (h1 + 40, hy1), (h0 - 40, hy1)],
           fill=_mix(COBIJA, (16, 16, 26), 1 - hall_luz))                                              # cobija hasta el cuello
    F.line([(PC[0] - RC * 0.6, cy), (PC[0] + RC * 0.6, cy)], _mix((140, 150, 210), (30, 30, 40), 1 - hall_luz), 10)
    for k in range(3): F.line([(h0 + 60 + k * 140, cy + 140), (h0 + 120 + k * 140, hy1)], _osc(_mix(COBIJA, (16, 16, 26), 1 - hall_luz), 0.8), 8)

def entrada_mama(t, cam, pa=None, pc=None, golpe=0.0, hall_luz=1.0):
    """pa: kwargs de cara_mama para la de afuera (detrás del vidrio); pc: para la de la cama (None = no está)"""
    F = Frame(_bokeh_luces("calido"), cam)
    x0, y0, x1, y1 = WIN
    nieve(F, x0, y0, x1, y1, t)
    luces(F, [(x0 - 10, y0 + 40), ((x0 + x1) / 2, y0 + 90), (x1 + 10, y0 + 40)], t, r=12)
    if pa is not None:
        cara_mama(F, PA, RA, t, ropa="abrigo", **pa)
        if golpe > 0:
            off = 18 * abs(math.sin(t * 9)) * golpe
            for s_ in (-1, 1): _mano(F, PA[0] + s_ * 150, 1190 - off, 1.5, piel=PIELM)
    F.rect(-2000, -2000, 3000, DOOR[1], fill=PARED)
    F.rect(-2000, -2000, DOOR[0], 4000, fill=PARED)
    F.rect(DOOR[2], -2000, 3000, 4000, fill=PARED)
    for r_ in ((DOOR[0], DOOR[1], DOOR[2], y0), (DOOR[0], y1, DOOR[2], DOOR[3]), (DOOR[0], y0, x0, y1), (x1, y0, DOOR[2], y1)):
        F.rect(*r_, fill=MADERA)
    F.rect(x0 - 12, y0 - 12, x1 + 12, y1 + 12, outline=(60, 34, 20), w=14)
    for k in range(2):
        F.line([(x0 + 20, y0 + 150 + k * 60), (x0 + 120 + k * 50, y0 + 30)], (230, 236, 255), 4)
    for k in range(3): F.rect(DOOR[0] + 60, y1 + 80 + k * 200, DOOR[2] - 60, y1 + 240 + k * 200, outline=_osc(MADERA, 0.75), w=6)
    F.circle((DOOR[2] - 50, 1460), 18, fill=(210, 170, 60))
    F.rect(DOOR[0] - 20, DOOR[1] - 20, DOOR[2] + 20, DOOR[1], fill=(50, 30, 20))
    h0, hy0, h1, hy1 = HALL
    cama_pasillo(F, t, pc, hall_luz)
    F.rect(h0 - 30, hy0 - 30, h1 + 30, hy0, fill=(50, 30, 20)); F.rect(h0 - 30, hy0, h0, hy1, fill=(50, 30, 20)); F.rect(h1, hy0, h1 + 30, hy1, fill=(50, 30, 20))
    arbol(F, 572, 1760, 520, t)
    return F

def luz_entrada(img, F, hall_luz=1.0, amb=0.45, pc_sombra=1.0):
    lights = [(*_scr(F, PA[0], PA[1] - 40), 560 * F.z, 1.0, CALIDO), (*_scr(F, 572, 1500), 330 * F.z, 0.9, (255, 220, 160))]
    if hall_luz > 0: lights.append((*_scr(F, PC[0], PC[1] - 60), 420 * F.z, hall_luz, (255, 214, 150)))
    img = _luces_multi(img, lights, amb=amb)
    if pc_sombra < 1:
        cx, cy = _scr(F, PC[0], PC[1])
        img = _sombra(img, cx, cy, RC * 0.8 * F.z, RC * 0.9 * F.z, k=pc_sombra)
    return img

# ---------- el cuarto de mamá, de cerca ----------
def cuarto_mama(t, cam, sentada=0.0, **kw):
    """mamá en su cama vista desde los pies: lamparita y reloj 3:00 en la mesita. sentada 0-1: se incorpora y la
    cobija le cae hasta la cintura"""
    F = Frame(gradient((40, 30, 40), (12, 10, 16)), cam)
    F.rect(-400, 1500, 1500, 3000, fill=(54, 40, 36))                                                  # suelo
    F.rect(120, 560, 960, 1040, fill=(104, 62, 40), outline=(64, 36, 22), w=10)                          # cabecera
    for k in range(4): F.line([(220 + k * 210, 600), (220 + k * 210, 1000)], (84, 48, 30), 8)
    F.rect(-150, 1050, 60, 1500, fill=(70, 50, 40), outline=(40, 28, 22), w=4)                          # mesita
    F.rect(-110, 900, -10, 1050, fill=(130, 110, 80))                                                  # lamparita
    F.poly([(-150, 900), (30, 900), (0, 770), (-120, 770)], fill=(250, 220, 160), outline=(170, 140, 90), w=3)
    reloj_3am(F, -40, 1010 + 0 * t, 0.3)
    F.ellipse((540, 1080), 330, 110, fill=(236, 236, 244))                                             # almohada
    hy = lerp(1000, 760, ease(sentada))
    cara_mama(F, (540, hy), 300, t, ropa="pijama", **kw)
    cy = lerp(1300, 1680, ease(sentada))                                                               # la cobija
    F.poly([(-300, cy + 60), (300, cy), (780, cy), (1400, cy + 60), (1400, 3000), (-300, 3000)], fill=COBIJA)
    F.line([(300, cy), (780, cy)], (140, 150, 210), 14)
    for k in range(4): F.line([(100 + k * 260, cy + 220), (180 + k * 260, 2600)], _osc(COBIJA, 0.8), 10)
    return F

def luz_cuarto(img, F, amb=0.42, luna=0.0):
    L = [(*_scr(F, -40, 860), 1100 * F.z, 1.0, CALIDO)]
    if luna > 0: L.append((*_scr(F, 900, 900), 800 * F.z, luna, LUNA))
    return _luces_multi(img, L, amb=amb)

# ---------- el celular ----------
def burbuja(d, p, quien, texto, y=470, tuyo=False, grande=False, ok=False):
    """mensaje que aparece arriba. tuyo: burbuja verde a la derecha"""
    if p <= 0: return
    a = ease_back(p)
    fs = 58 if grande else 40
    w_ = max(d.textlength(texto, font=font(fs)), d.textlength(quien, font=font(32))) + 90 + (90 if ok else 0)
    w_ = min(w_, 960)
    x0 = 1040 - w_ if tuyo else 40; x1 = x0 + w_
    h = (170 if grande else 140) * a
    col = (30, 120, 70) if tuyo else (26, 28, 34)
    d.rounded_rectangle((x0, y - h / 2, x1, y + h / 2), 34, fill=col, outline=(110, 112, 124), width=4)
    if a < 0.6: return
    d.text((x0 + 45, y - h / 2 + 34), quien, font=font(32), fill=(190, 200, 210), anchor="lm")
    d.text((x0 + 45, y + 22 if grande else y + 18), texto, font=font(fs), fill=(255, 255, 255), anchor="lm")
    if ok:                                                                                             # palomita verde: la clave es la buena
        cx, cy = x1 - 70, y + 10
        d.ellipse((cx - 40, cy - 40, cx + 40, cy + 40), fill=VERDE)
        d.line([(cx - 20, cy), (cx - 5, cy + 18), (cx + 22, cy - 16)], fill=(255, 255, 255), width=10)

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: las dos mamás a la vez, grandes: una detrás del vidrio de la puerta de la calle, con abrigo y
    el celular en la mano, iluminada por las luces del porche; la otra dormida en su cama, al fondo del pasillo"""
    k = ease(seg(t, 0, D))
    F = entrada_mama(t, dict(x=585, y=lerp(1000, 1015, k), z=lerp(1.1, 1.15, k)),
                     pa=dict(sonrisa=0.4, telefono=1.0, mira=(0.3, 0.0)), pc=dict(dormido=True, sonrisa=0.2))
    img = luz_entrada(F.finish(), F, amb=0.6)
    pz = seg(t, 2.05, 2.4)
    def ov(im):
        d = ImageDraw.Draw(im)
        cx, cy = _scr(F, 900, 760)
        zetas(d, cx, cy + 120, t, seg(t, 2.0, 2.4), fs=70)              # después del rótulo, para no pisarlo
        burbuja(d, pz, tr("Mamá · 3:00"), tr("Se me cerró la puerta. Ábreme"))
        return im
    return img, dict(grain=6, overlay=ov, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def clave(t, D, fi):
    """mamá detrás del vidrio, de cerca, con frío; tú le pides la clave de la familia"""
    k = ease(seg(t, 0, D))
    F = entrada_mama(t, dict(x=lerp(310, 300, k), y=lerp(1000, 990, k), z=lerp(1.7, 1.9, k)),
                     pa=dict(sonrisa=0.1, telefono=1.0, mira=(0.4, 0.2), llora=0.2), pc=None, hall_luz=0.0)
    img = luz_entrada(F.finish(), F, hall_luz=0.0, amb=0.6)
    p1 = seg(t, D * 0.55, D * 0.7)
    def ov(im):
        d = ImageDraw.Draw(im)
        burbuja(d, 1.0, tr("Mamá · 3:00"), tr("Se me cerró la puerta. Ábreme"), y=330)
        burbuja(d, p1, tr("Tú"), tr("¿Cuál es la clave?"), y=500, tuyo=True)
        return im
    return img, dict(grain=7, overlay=ov)

def villancico(t, D, fi):
    """la respuesta: VILLANCICO. Es la buena (palomita verde). Mamá, aliviada, pega el celular al vidrio"""
    k = ease(seg(t, 0, D))
    F = entrada_mama(t, dict(x=300, y=lerp(990, 1010, k), z=lerp(1.9, 2.05, k)),
                     pa=dict(sonrisa=0.8, telefono=1.0, mira=(0.0, 0.0)), pc=None, hall_luz=0.0)
    img = luz_entrada(F.finish(), F, hall_luz=0.0, amb=0.62)
    p = seg(t, 0.05, 0.35); po = seg(t, D * 0.5, D * 0.6)
    def ov(im):
        d = ImageDraw.Draw(im)
        burbuja(d, p, tr("Mamá · 3:01"), tr("VILLANCICO"), y=430, grande=True, ok=po > 0.5)
        return im
    return img, dict(grain=7, overlay=ov)

def cuarto(t, D, fi):
    """vas por las llaves: en su cuarto, a la luz de la lamparita, mamá duerme en su cama. Zzz"""
    k = ease(seg(t, 0, D))
    F = cuarto_mama(t, dict(x=lerp(460, 520, k), y=lerp(1080, 1040, k), z=lerp(0.8, 1.0, k)), dormido=True, sonrisa=0.2)
    img = luz_cuarto(F.finish(), F, amb=0.4)
    zx, zy = _scr(F, 760, 760)
    def ov(im):
        zetas(ImageDraw.Draw(im), zx, zy, t, seg(t, 0.2, 0.6), fs=80)
        return im
    return img, dict(grain=8, overlay=ov, dark=0.08)

def despierta(t, D, fi):
    """la despiertas y le pides la clave. Abre los ojos de golpe, sin brillo: '¿Qué clave?'"""
    k = ease(seg(t, 0, D))
    th = D * 0.2; hb = D * 0.68
    ab = t > th
    F = cuarto_mama(t, dict(x=540, y=lerp(1020, 1000, k), z=lerp(1.35, 1.6, k)),
                    dormido=not ab, ojos=0.9 if ab else 0.0, sonrisa=0.0, habla=0.8 if t > hb and t < D * 0.85 else 0.0,
                    ojos_vivos=False, gris=0.15 * k)
    img = luz_cuarto(F.finish(), F, amb=0.4)
    hit = max(0.0, 1 - abs(t - th) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.04 * k), flash=((255, 255, 255), 0.15 * hit))

def vidrio(t, D, fi):
    """la de verdad sabía la clave… y está afuera: mamá llora y golpea el vidrio. '¿Con quién hablas?'"""
    k = ease(seg(t, 0, D))
    sh = 8 * abs(math.sin(t * 9)) * (0.4 + 0.6 * k)
    F = entrada_mama(t, dict(x=300 + sh * noise(t * 20, 2), y=1000, z=lerp(1.65, 1.85, k)),
                     pa=dict(sonrisa=0.0, llora=1.0, mira=(0.0, 0.0), habla=0.6), pc=None, golpe=1.0, hall_luz=0.0)
    img = luz_entrada(F.finish(), F, hall_luz=0.0, amb=0.55)
    pops = [ease_back(seg(t, D * q, D * q + 0.18)) for q in (0.1, 0.4)]
    pm = seg(t, D * 0.6, D * 0.72)
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((230, 860)[i], (1250, 1180)[i]), tr("¡TOC!"), p, col=(255, 255, 255), fs=100 + 20 * i)
        burbuja(d, pm, tr("Mamá · 3:02"), tr("¿Con quién estás hablando?"), y=430)
        return im
    hit = max(0.0, 1 - min(abs(t - D * q) for q in (0.1, 0.4)) / 0.12)
    return img, dict(grain=8, overlay=ov, flash=((255, 255, 255), 0.15 * hit))

def sonrie(t, D, fi):
    """la de la cama se sienta despacio, sin dejar de mirarte, y la sonrisa se le estira. Gris, ojos sin brillo"""
    k = ease(seg(t, 0, D))
    st = seg(t, D * 0.1, D * 0.6); sm = seg(t, D * 0.45, D * 0.85)
    F = cuarto_mama(t, dict(x=540, y=lerp(1000, 820, st), z=lerp(1.3, 1.55, k)), sentada=st,
                    ojos=1.0, ancha=sm, gris=0.2 + 0.35 * sm, ojos_vivos=False, sonrisa=0.0)
    img = luz_cuarto(F.finish(), F, amb=0.34, luna=0.5)
    return img, dict(grain=10, tint=((255, 0, 30), 0.04 + 0.07 * sm), glitch=0.2 if abs(t - D * 0.7) < 0.06 else 0.0)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 MAMÁ"), 200, 64, (255, 255, 255)), (tr("SABE LA CLAVE…"), 280, 64, (255, 255, 255)),
                             (tr("PÍDESELA A LA"), 420, 100, (255, 40, 50)), (tr("DE ADENTRO"), 545, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿A CUÁL LE CREES?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def final(t, D, fi):
    """las dos mamás: la de afuera llorando contra el vidrio; la de la cama sentada, gris, sonriendo demasiado. La regla"""
    F = entrada_mama(t, dict(x=585, y=820, z=1.08),
                     pa=dict(sonrisa=0.0, llora=1.0), pc=dict(ojos=1.0, ancha=0.9, gris=0.45, ojos_vivos=False, sonrisa=0.0))
    img = luz_entrada(F.finish(), F, amb=0.38)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), dark=0.2, glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, clave=clave, villancico=villancico, cuarto=cuarto, despierta=despierta, vidrio=vidrio, sonrie=sonrie, final=final)
PAUSA = dict(dos=0.25, clave=0.2, villancico=0.3, cuarto=0.25, despierta=0.3, vidrio=0.25, sonrie=0.35, final=1.2)
