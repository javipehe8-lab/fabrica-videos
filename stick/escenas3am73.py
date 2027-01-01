"""Si oyes esto a las 3AM — 73: "Tu hermana canta en la ducha". A las tres tu hermana canta en la ducha sin parar… y sin
tomar aire nunca (pista). En el espejo empañado, desde adentro, un dedo escribe "NO SOY YO": detrás del vapor está tu
hermana de verdad, llorando, que pega la mano al vidrio y susurra "No lo limpies". Pasas la mano para verla bien. Giro:
la ducha sigue cantando, vacía… y en el espejo limpio, detrás de ti, está ella, con el pelo seco y la sonrisa de más.
Piezas nuevas reutilizables: cara_her (chica de pelo largo negro: mojado y pegado con gotas, o seco y esponjado; canta,
llora, susurra, ojos en blanco, sonrisa demasiado ancha, piel gris), bano_ducha (baño con la tina y la cortina a la
izquierda, translúcida, con silueta detrás o alguien que se asoma agarrándola al cuello; corrida y vacía; y el espejo
sobre el lavabo a la derecha), el espejo empañado (_espejo: vaho que deja ver lo de dentro por las letras escritas con
el dedo, la huella de una mano, gotas, o la franja que limpias), mano_limpia (tu mano en primera persona que pasa por el
vidrio), vapor (nubes de vapor que suben)."""
import math
from PIL import Image, ImageDraw, ImageFilter
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am48 import cara_vc, GENTE
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi
from escenas3am55 import notas
from escenas3am65 import _mano_abierta

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 214, 170)
FRIO = (190, 220, 255)
AZULEJO = (120, 168, 176)
PELO_H = (38, 28, 32)              # tu hermana: melena negra larga, pijama lila
PELO_M = (20, 16, 22)              # mojado
PIEL_H = (242, 212, 192)
PIJ_H = (176, 136, 214)
CORT = (150, 214, 208)             # la cortina de la ducha
LAGRIMA = (150, 205, 255)
GOTA = (200, 230, 255)
VAHO = (206, 216, 222)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- tu hermana ----------
def cara_her(F, c, r, t, ojos=1.0, mira=(0.0, 0.0), miedo=0.0, llora=0.0, canta=0.0, habla=0.0, ancha=0.0,
             blancos=False, gris=0.0, mojado=0.0, seco=0.0, noche=0.0, hombros=True):
    """tu hermana (cara_vc con melena negra larga). mojado 0-1: pelo pegado, brillante y con gotas; seco 0-1: pelo
    esponjado; canta: boca que se abre y cierra; llora: lágrimas y cejas de miedo; blancos: ojos en blanco; ancha:
    sonrisa demasiado ancha con todos los dientes"""
    hx, hy = c
    piel = _mix(PIEL_H, GRISP, gris)
    pelo = _mix(PELO_H, PELO_M, mojado)
    old = GENTE["mama"]
    GENTE["mama"] = dict(old, pelo=pelo, piel=piel, ropa=PIJ_H if hombros else piel)
    try:
        cara_vc(F, c, r, t, "mama", ojos=ojos, miedo=max(miedo, 0.8 * llora), habla=max(canta, habla), noche=noche, mira=mira)
    finally:
        GENTE["mama"] = old
    # la melena a los lados de la cara, hasta los hombros
    sw = lerp(0.3, 0.2, mojado) + 0.14 * seco
    for s_ in (-1, 1):
        xi = hx + s_ * r * 0.64
        xo = hx + s_ * r * (0.64 + sw + 0.32)
        pts = [(xi, hy - r * 0.55), (xo, hy - r * 0.2), (xo + s_ * r * 0.12 * seco, hy + r * 1.2),
               (hx + s_ * r * (0.9 + 0.3 * seco), hy + r * lerp(2.3, 2.6, mojado)), (xi + s_ * r * 0.05, hy + r * 1.4)]
        F.poly(pts, fill=pelo)
        if seco > 0.05:                                                                              # pelo esponjado
            for k in range(6):
                F.circle((xo + s_ * r * 0.06 * seco, hy - r * 0.2 + k * r * 0.42), r * 0.2 * seco, fill=pelo)
        if mojado > 0.05:                                                                            # brillo del pelo mojado
            F.line([(xi + s_ * r * 0.12, hy - r * 0.2), (xi + s_ * r * 0.2, hy + r * 1.2)], _mix(pelo, (150, 170, 200), 0.5 * mojado), r * 0.04)
            u = (t * 1.3 + (s_ + 1) * 0.37) % 1.0                                                    # una gota que cae de la punta
            F.ellipse((hx + s_ * r * 0.95, hy + r * (2.3 + 1.6 * u * u)), r * 0.035, r * 0.055, fill=GOTA)
    if seco > 0.05:
        for k in range(-3, 4): F.circle((hx + k * r * 0.26, hy - r * (0.98 + 0.05 * (k % 2))), r * 0.2 * seco, fill=pelo)
    if mojado > 0.05:                                                                                # mechones pegados a la frente
        for k in (-1, 1): F.line([(hx + k * r * 0.2, hy - r * 0.8), (hx + k * r * 0.3, hy - r * 0.35)], pelo, r * 0.09)
        rnd = random.Random(3)
        for i in range(6): F.circle((hx + rnd.uniform(-0.55, 0.55) * r, hy + rnd.uniform(-0.3, 0.7) * r), r * 0.028, fill=GOTA)
    if llora > 0.05:                                                                                 # lágrimas
        for s_ in (-1, 1):
            ex = hx + s_ * r * 0.32
            L_ = r * (0.3 + 0.5 * llora) * (0.8 + 0.2 * math.sin(t * 3 + s_))
            F.line([(ex + s_ * r * 0.04, hy + r * 0.16), (ex + s_ * r * 0.08, hy + r * 0.16 + L_)], LAGRIMA, r * 0.05)
            F.circle((ex + s_ * r * 0.08, hy + r * 0.2 + L_), r * 0.04, fill=LAGRIMA)
    if blancos:                                                                                      # ojos en blanco, sin pupila
        for s_ in (-1, 1):
            ex, ey = hx + s_ * r * 0.32, hy + r * 0.04
            F.ellipse((ex, ey), r * 0.18, r * 0.16, fill=(236, 236, 232), outline=(60, 44, 46), w=r * 0.025)
            F.arc((ex, ey + r * 0.03), r * 0.23, 20, 160, _mix(piel, (90, 80, 110), 0.6), r * 0.04)
    if ancha > 0.05:                                                                                 # la sonrisa de más
        my = hy + r * 0.66
        F.ellipse((hx, my), r * 0.3, r * 0.14, fill=piel)
        w_ = r * lerp(0.3, 0.7, ancha)
        F.d.chord([*F.P(hx - w_, my - r * 0.2), *F.P(hx + w_, my + r * (0.12 + 0.2 * ancha))], 0, 180, fill=(80, 18, 28))
        F.rect(hx - w_ * 0.86, my - r * 0.02, hx + w_ * 0.86, my + r * 0.065, fill=(238, 234, 222))
        n = int(6 + 8 * ancha)
        for k in range(1, n): F.line([(hx - w_ * 0.86 + k * w_ * 1.72 / n, my - r * 0.02), (hx - w_ * 0.86 + k * w_ * 1.72 / n, my + r * 0.065)], (150, 140, 130), r * 0.012)
        for s_ in (-1, 1): F.arc((hx + s_ * (w_ + r * 0.02), my - r * 0.03), r * 0.09, 90 - s_ * 60, 90 + s_ * 60, _osc(piel, 0.7), r * 0.025)

def _mano_gris(F, p, r, piel, lado=1):
    """una mano gris apoyada en un hombro: dedos largos y huesudos que bajan en diagonal hacia el pecho"""
    x, y = p
    F.ellipse((x, y), r * 0.34, r * 0.24, fill=piel, outline=(40, 40, 46), w=r * 0.03)
    for k in range(4):
        x0, y0 = x + lado * (k - 1.5) * r * 0.15, y + r * 0.05
        kn = (x0 + lado * r * 0.28, y0 + r * 0.42)                                            # nudillo
        tip = (kn[0] + lado * r * 0.08, kn[1] + r * (0.45 + 0.07 * (k % 2)))
        for col, w in (((40, 40, 46), 0.15), (piel, 0.105)):
            F.line([(x0, y0), kn, tip], col, r * w)
        F.circle(kn, r * 0.06, fill=_osc(piel, 0.88))
        F.ellipse((tip[0], tip[1] + r * 0.01), r * 0.05, r * 0.065, fill=(58, 56, 64))
    F.line([(x - lado * r * 0.28, y + r * 0.05), (x - lado * r * 0.45, y + r * 0.42)], piel, r * 0.12)   # pulgar

# ---------- el baño ----------
MX0, MY0, MX1, MY1 = 640, 430, 1060, 1240          # el espejo
ENC = 1290                                         # la encimera
ROD = 250                                          # la barra de la cortina
TUB = 1470                                         # el borde de la tina
PISO = 1640
TXT = (850, 1135)                                  # "NO SOY YO" en el vaho
HC, HR = (850, 840), 150                           # tu hermana, dentro del espejo
AC, AR = (470, 820), 168                           # la que canta, asomada a la cortina
YC, YR = (800, 965), 145                           # tú, en el espejo
SC, SR_ = (925, 740), 140                          # ella, detrás de ti

def _azulejos(F, x0, y0, x1, y1, col, paso=110, off=0):
    F.rect(x0, y0, x1, y1, fill=col)
    for x in range(int(x0 // paso) * paso + off, int(x1) + paso, paso): F.line([(x, y0), (x, y1)], _osc(col, 0.82), 5)
    for y in range(int(y0 // paso) * paso, int(y1) + paso, paso): F.line([(x0, y), (x1, y)], _osc(col, 0.82), 5)

def _capa(F):
    return Image.new("RGBA", F.img.size, (0, 0, 0, 0))

def _pega(F, ov):
    F.img = Image.alpha_composite(F.img.convert("RGBA"), ov).convert("RGB")
    F.d = ImageDraw.Draw(F.img)

def _cortina(F, t, x0, x1, alpha=1.0, y1=TUB + 60):
    """la cortina de la ducha entre x0 y x1 (pliegues, anillas), con transparencia"""
    ov = _capa(F); d = ImageDraw.Draw(ov)
    a = int(255 * alpha)
    n = max(2, int((x1 - x0) / 70))
    for i in range(n):
        u0, u1 = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        sway = math.sin(t * 1.1 + i) * 6
        col = _osc(CORT, 1.0 if i % 2 == 0 else 0.84)
        d.polygon([F.P(u0, ROD + 8), F.P(u1, ROD + 8), F.P(u1 + sway, y1 + (i % 2) * 14), F.P(u0 + sway, y1 + ((i + 1) % 2) * 14)],
                  fill=(*col, a))
    _pega(F, ov)
    for i in range(n + 1):
        F.circle((x0 + (x1 - x0) * i / n, ROD + 6), 11, outline=(200, 200, 206), w=4)
    for k in range(4):                                                                        # dibujo de la cortina: olas
        y = ROD + 260 + k * 300
        F.line([(x0 + 20, y), (x1 - 20, y + 10)], _mix(_osc(CORT, 1.12), (80, 150, 150), 0.0 + 0.3 * (1 - alpha)), 5)

def _silueta(F, c, r, k):
    """la sombra de alguien detrás de la cortina (borrosa)"""
    if k <= 0: return
    ov = _capa(F); d = ImageDraw.Draw(ov)
    hx, hy = c; a = int(245 * k)
    def E(x, y, rx, ry):
        px, py = F.P(x, y); d.ellipse((px - rx * F.z * S, py - ry * F.z * S, px + rx * F.z * S, py + ry * F.z * S), fill=(20, 26, 32, a))
    E(hx, hy, r * 0.85, r)
    E(hx, hy + r * 2.4, r * 1.5, r * 1.5)
    for s_ in (-1, 1): E(hx + s_ * r * 0.8, hy + r * 1.1, r * 0.35, r * 1.3)                    # la melena
    ov = ov.filter(ImageFilter.GaussianBlur(10 * S * F.z))
    _pega(F, ov)

def _espejo(F, t, dentro=None, fog=0.7, texto=0.0, limpio=None, palma=None, punto=None, gotas=1.0):
    """el espejo empañado: lo de dentro (dentro(G)) se ve borroso tras el vaho, y nítido donde el vaho se quitó
    (las letras, la huella de una mano, la franja limpia). limpio = (y, x_desde, x_hasta, alto)"""
    G = Frame(gradient((62, 84, 92), (30, 40, 46)), dict(x=F.cx, y=F.cy, z=F.z, sx=F.sx, sy=F.sy))
    _azulejos(G, -2000, -2000, 3000, 3000, _osc(AZULEJO, 0.62), paso=95, off=40)
    G.rect(912, 600, 1100, 1400, fill=(176, 172, 160))                                           # la puerta del baño, reflejada
    G.rect(935, 622, 1100, 1400, fill=(10, 10, 14))
    G.rect(640, 1180, 800, 1400, fill=_osc(AZULEJO, 0.5))
    if dentro: dentro(G)
    W_, H_ = F.img.size
    bx0, by0 = F.P(MX0, MY0); bx1, by1 = F.P(MX1, MY1)
    box = (int(max(0, bx0)), int(max(0, by0)), int(min(W_, bx1)), int(min(H_, by1)))
    if box[2] - box[0] > 8 and box[3] - box[1] > 8:
        crop = G.img.crop(box)
        if fog > 0.01:
            sm = crop.reduce(4).filter(ImageFilter.GaussianBlur(3 + 2 * F.z))
            sm = Image.blend(crop, sm.resize(crop.size, Image.BILINEAR), clamp(fog * 2.2))
            fogged = Image.blend(sm, Image.new("RGB", crop.size, VAHO), fog)
            mk = Image.new("L", crop.size, 0); d = ImageDraw.Draw(mk)
            ox, oy = box[0], box[1]
            def Q(x, y):
                px, py = F.P(x, y); return (px - ox, py - oy)
            if gotas > 0:                                                                        # gotitas del vaho
                rnd = random.Random(11)
                for i in range(70):
                    x, y = rnd.uniform(MX0, MX1), rnd.uniform(MY0, MY1); rr = rnd.uniform(2, 6) * F.z * S
                    px, py = Q(x, y); d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=int(150 * gotas))
            if texto > 0:
                full = tr("NO SOY YO"); fs = int(80 * F.z * S); f = font(fs)
                wfull = d.textlength(full, font=f)
                n = max(1, int(round(len(full) * min(1.0, texto))))
                vis = full[:n]
                cx, cy = Q(*TXT)
                d.text((cx - wfull / 2, cy), vis, font=f, fill=255, anchor="lm")
                for j, idx in enumerate((0, 3, 7)):                                              # chorreones de las letras
                    if idx < n:
                        xx = cx - wfull / 2 + d.textlength(full[:idx], font=f) + fs * 0.2
                        ln = fs * (0.4 + 0.5 * seg(t, 0.3 + j * 0.2, 2.5 + j * 0.3))
                        d.line([(xx, cy + fs * 0.3), (xx, cy + fs * 0.3 + ln)], fill=230, width=max(2, int(fs * 0.07)))
            if punto is not None:                                                                # la yema del dedo, desde dentro
                px, py = Q(*punto); rr = 16 * F.z * S
                d.ellipse((px - rr, py - rr * 1.2, px + rr, py + rr * 1.2), fill=255)
            if palma is not None:                                                                # la huella de una mano
                (x, y), k = palma
                if k > 0:
                    sc = 1.0 * k
                    def E(x_, y_, rx, ry):
                        px, py = Q(x_, y_); d.ellipse((px - rx * F.z * S, py - ry * F.z * S, px + rx * F.z * S, py + ry * F.z * S), fill=255)
                    rr = HR * 0.9
                    E(x, y, rr * 0.28 * sc, rr * 0.28 * sc)
                    for j in range(4):
                        aa = math.radians(-24 + j * 16)
                        E(x + math.sin(aa) * rr * 0.42 * sc, y - math.cos(aa) * rr * 0.42 * sc, rr * 0.065 * sc, rr * 0.19 * sc)
                    aa = math.radians(-70)
                    E(x + math.sin(aa) * rr * 0.26 * sc, y - math.cos(aa) * rr * 0.26 * sc, rr * 0.07 * sc, rr * 0.13 * sc)
            if limpio is not None:                                                               # la franja que limpias
                y, xa, xb, h = limpio
                if xb > xa:
                    a0 = Q(xa, y - h / 2); a1 = Q(xb, y + h / 2)
                    d.rectangle((a0[0], a0[1], a1[0], a1[1]), fill=255)
                    rnd = random.Random(7)
                    for i in range(int((xb - xa) / 24) + 1):                                     # bordes irregulares
                        x = xa + i * 24
                        for yy in (y - h / 2, y + h / 2):
                            px, py = Q(x, yy + rnd.uniform(-10, 10)); rr = rnd.uniform(8, 16) * F.z * S
                            d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=255)
            mk = mk.filter(ImageFilter.GaussianBlur(1.5 * S))
            crop = Image.composite(crop, fogged, mk)
        F.img.paste(crop, box[:2])
        F.d = ImageDraw.Draw(F.img)
    F.line([(MX0 + 50, MY0 + 130), (MX0 + 150, MY0 + 30)], (226, 236, 244), 6)                    # brillos
    F.line([(MX1 - 110, MY1 - 40), (MX1 - 40, MY1 - 110)], (226, 236, 244), 4)
    F.rect(MX0 - 16, MY0 - 16, MX1 + 16, MY1 + 16, outline=(176, 180, 186), w=16)

def bano_ducha(t, cam, borde=470, calpha=0.8, sil=0.0, agua=1.0, asoma=None, dentro=None, fog=0.7, texto=0.0,
               limpio=None, palma=None, punto=None, delante=None, lampara=1.0):
    """el baño a las 3: a la izquierda la tina con la ducha y la cortina (hasta x = borde; borde bajo = corrida),
    con la silueta de alguien detrás (sil) o alguien asomado agarrándola al cuello (asoma = kwargs de cara_her); a la
    derecha el espejo empañado sobre el lavabo"""
    F = Frame(gradient((44, 58, 64), (20, 26, 30)), cam)
    _azulejos(F, -2000, -2000, 3000, PISO, AZULEJO)
    F.rect(-2000, PISO, 3000, 4000, fill=(92, 96, 100))
    for j in range(5): F.line([(-2000, PISO + 60 + j * 110), (3000, PISO + 60 + j * 110)], (72, 76, 80), 5)
    # la ducha, por dentro
    _azulejos(F, -430, ROD, 490, TUB, _osc(AZULEJO, 0.72), paso=90)
    F.line([(-120, ROD - 60), (-120, 380), (-40, 420)], (180, 184, 190), 14)
    F.ellipse((-30, 430), 46, 18, fill=(190, 194, 200))
    if agua > 0:
        for i in range(9):
            x = -70 + i * 14
            for j in range(6):
                y = 450 + ((t * 900 + j * 180 + i * 37) % 1050)
                F.line([(x + (y - 450) * 0.04 * (i - 4), y), (x + (y - 440) * 0.04 * (i - 4), y + 60)], (190, 220, 240), 4 * agua)
    _silueta(F, (230, 800), 150, sil * (1 if borde > 300 else 0))
    if asoma is not None:
        _cortina(F, t, -430, borde, alpha=calpha)
        cara_her(F, AC, AR, t, **asoma)
        hx, hy = AC                                                                              # la cortina, agarrada al cuello
        F.poly([(borde, ROD + 8), (borde, hy + AR * 0.6), (hx - AR * 0.2, hy + AR * 0.92), (hx + AR * 0.5, hy + AR * 0.95),
                (hx + AR * 1.5, hy + AR * 1.6), (hx + AR * 1.7, TUB + 60), (-430, TUB + 60), (-430, ROD + 8)], fill=CORT)
        for k in range(5): F.line([(hx - AR * 0.1 + k * AR * 0.3, hy + AR * 1.0), (hx - AR * 0.5 + k * AR * 0.45, TUB + 40)], _osc(CORT, 0.84), 10)
        F.line([(hx - AR * 1.6, hy + AR * 1.1), (hx + AR * 0.2, hy + AR * 0.88)], _osc(CORT, 0.8), 8)
        pc = _mix(PIEL_H, GRISP, asoma.get("gris", 0.0))
        F.ellipse((hx + AR * 0.55, hy + AR * 1.05), AR * 0.24, AR * 0.2, fill=pc, outline=_osc(pc, 0.7), w=3)     # su mano
        for k in range(4): F.line([(hx + AR * (0.4 + k * 0.1), hy + AR * 0.95), (hx + AR * (0.36 + k * 0.1), hy + AR * 0.8)], pc, AR * 0.08)
    else:
        _cortina(F, t, -430, borde, alpha=calpha)
    F.line([(-440, ROD), (500, ROD)], (196, 198, 204), 12)                                       # la barra
    F.rect(-440, TUB, 500, PISO, fill=(236, 236, 232), outline=(170, 172, 176), w=6)              # la tina
    F.rect(-440, TUB - 10, 500, TUB + 24, fill=(248, 248, 246))
    _espejo(F, t, dentro, fog, texto, limpio, palma, punto)
    F.rect((MX0 + MX1) / 2 - 150, MY0 - 86, (MX0 + MX1) / 2 + 150, MY0 - 50, fill=_mix((90, 96, 100), (255, 244, 220), lampara), outline=(80, 86, 90), w=4)
    F.rect(MX0 - 60, ENC, MX1 + 80, ENC + 46, fill=(214, 214, 208))                                # encimera y lavabo
    F.rect(MX0 - 40, ENC + 46, MX1 + 60, PISO, fill=(84, 74, 66))
    for k in range(2): F.rect(MX0 - 10 + k * 230, ENC + 100, MX0 + 200 + k * 230, PISO - 40, outline=(60, 52, 46), w=6)
    F.line([(850, ENC), (850, ENC - 64), (800, ENC - 64)], (180, 184, 190), 14)                    # la llave
    F.rect(MX0 - 30, ENC - 80, MX0 + 30, ENC, fill=(238, 238, 238))                                # vaso
    if delante: delante(F)
    return F

def luz(img, F, amb=0.5, lampara=1.0, ducha=0.5, extra=()):
    L = [(*_scr(F, (MX0 + MX1) / 2, MY0 - 60), 1000 * F.z, 0.9 * lampara, CALIDO),
         (*_scr(F, 100, 800), 700 * F.z, ducha, FRIO)]
    return _luces_multi(img, L + list(extra), amb=amb)

_BLOB = {}
def vapor(img, t, k=1.0, n=7, seed=1):
    """nubes de vapor que suben despacio (en pantalla)"""
    if k <= 0: return img
    if "b" not in _BLOB:
        b = Image.new("L", (420, 420), 0); ImageDraw.Draw(b).ellipse((60, 60, 360, 360), fill=255)
        _BLOB["b"] = b.filter(ImageFilter.GaussianBlur(50))
    base = img.convert("RGBA")
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.uniform(-100, 1000); sp = rnd.uniform(40, 90); ph = rnd.uniform(0, 2000)
        y = 1900 - ((t * sp + ph) % 2200)
        x = x0 + math.sin(t * 0.4 + i) * 60
        a = _BLOB["b"].point(lambda v: int(v * 0.22 * k))
        lay = Image.new("RGBA", (420, 420), (230, 236, 240, 0)); lay.putalpha(a)
        base.alpha_composite(lay, (int(x), int(y)))
    return base.convert("RGB")

def mano_limpia(F, hand, t):
    """tu mano (primera persona), abierta sobre el vidrio, con la manga que sube desde abajo a la derecha"""
    x, y = hand
    pij = _osc(GENTE["tu"]["ropa"], 0.95)
    F.line([(x + 420, y + 900), (x + 200, y + 330), (x + 40, y + 60)], pij, 120)
    F.ellipse((x + 50, y + 80), 70, 40, fill=_osc(pij, 0.8))
    _mano_abierta(F, (x, y), 190, GENTE["tu"]["piel"], ang=-35 + 6 * math.sin(t * 9))

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 EL ESPEJO"), 200, 64, (255, 255, 255)), (tr("TE ESCRIBE…"), 280, 64, (255, 255, 255)),
                             (tr("NO LO"), 420, 120, (255, 40, 50)), (tr("LIMPIES"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LO HABRÍAS LIMPIADO?")
    fs = 70
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _badge(d, p, txt="3:00", y=250):
    if p <= 0: return
    d.rounded_rectangle((540 - 150 * p, y - 50, 540 + 150 * p, y + 50), 26, fill=(0, 0, 0))
    if p > 0.6: d.text((540, y), txt, font=font(76), fill=ROJO, anchor="mm")

CANTA = dict(mojado=1.0, canta=1.0, blancos=True, gris=0.25, hombros=False)      # la que canta en la ducha

def _her_llora(t, punto=None, habla=0.0, palma=0.0, senala=0.0):
    """dentro del espejo: tu hermana de verdad, en pijama, llorando; escribe con el dedo, pega la palma o señala"""
    def f(G):
        hx, hy = HC
        G.rect(hx - HR * 1.6, hy + HR * 1.9, hx + HR * 1.6, 1500, fill=PIJ_H)
        cara_her(G, HC, HR, t, llora=1.0, habla=habla, mira=(-0.3, 0.1))
        sh = (hx + HR * 1.25, hy + HR * 2.1)
        if punto is not None:                                                                     # el brazo que escribe
            G.line([sh, (hx + HR * 1.9, hy + HR * 2.6), punto], _osc(PIJ_H, 0.9), HR * 0.36)
            G.circle(punto, HR * 0.2, fill=PIEL_H)
        elif palma > 0.02:
            q = ease(palma); p = (lerp(hx + HR * 1.6, hx + HR * 0.9, q), lerp(hy + HR * 3.2, hy + HR * 0.4, q))
            G.line([sh, (hx + HR * 1.9, hy + HR * 2.2), p], _osc(PIJ_H, 0.9), HR * 0.36)
            _mano_abierta(G, p, HR * 0.9, PIEL_H)
        elif senala > 0.02:                                                                       # señala hacia la ducha
            q = ease(senala); p = (lerp(hx - HR * 1.4, hx - HR * 2.2, q), lerp(hy + HR * 3.0, hy + HR * 1.2, q))
            G.line([(hx - HR * 1.25, hy + HR * 2.1), p], _osc(PIJ_H, 0.9), HR * 0.36)
            G.circle(p, HR * 0.2, fill=PIEL_H)
            G.line([p, (p[0] - HR * 0.35 * q, p[1] - HR * 0.08)], PIEL_H, HR * 0.1)
    return f

def _tu_y_ella(t, ella=1.0, mano=1.0):
    """dentro del espejo limpio: tú, asustado… y detrás de ti, ella, con el pelo seco y la sonrisa de más"""
    def f(G):
        if ella > 0.02:
            G.rect(SC[0] - SR_ * 1.5, SC[1] + SR_ * 1.9, SC[0] + SR_ * 1.5, 1500, fill=_osc(PIJ_H, 0.85))
            cara_her(G, SC, SR_, t, seco=1.0, blancos=True, ancha=ella, gris=0.45, mira=(-0.4, 0.3))
            if mano > 0.02:
                G.line([(SC[0] + SR_ * 0.4, SC[1] + SR_ * 2.6), (YC[0] + YR * 1.3, YC[1] + YR * 1.35)], _osc(PIJ_H, 0.8), SR_ * 0.36)
        G.rect(YC[0] - YR * 1.6, YC[1] + YR * 1.9, YC[0] + YR * 1.6, 1500, fill=_osc(GENTE["tu"]["ropa"], 0.9))
        cara_vc(G, YC, YR, t, "tu", ojos=1.0, miedo=1.0, tiembla=1.0, mira=(0.5, -0.1))
        if ella > 0.02 and mano > 0.02:
            _mano_gris(G, (lerp(YC[0] + YR * 1.5, YC[0] + YR * 0.95, ease(mano)), YC[1] + YR * 1.42), YR * 1.35,
                       _mix(PIEL_H, GRISP, 0.55), lado=-1)
    return f

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: a la izquierda, tu hermana asomada a la cortina, pelo mojado, cantando con los ojos en blanco;
    a la derecha, en el espejo empañado, la misma hermana en pijama, llorando, escribiendo con el dedo"""
    k = ease(seg(t, 0, D))
    wr = seg(t, 0.0, D * 0.9)
    F = bano_ducha(t, dict(x=lerp(655, 665, k), y=lerp(905, 895, k), z=lerp(1.24, 1.29, k)), borde=AC[0] - AR * 1.05, calpha=1.0,
                   asoma=CANTA, fog=0.1, texto=0.35 + 0.65 * wr,
                   dentro=_her_llora(t, punto=(lerp(720, 985, wr), TXT[1])), punto=(lerp(720, 985, wr), TXT[1]))
    img = luz(F.finish(), F, amb=0.58, ducha=0.6, extra=[(*_scr(F, *AC), 360 * F.z, 0.6, CALIDO)])
    img = vapor(img, t, 0.7)
    mx, my = _scr(F, AC[0] - 80, AC[1] - 180)
    def ov(im):
        notas(ImageDraw.Draw(im), mx, my, t, 1.0, col=(255, 255, 255), s=0.9); return im
    return img, dict(grain=6, overlay=ov, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def aire(t, D, fi):
    """3:00, plano abierto: la cortina cerrada con la silueta detrás, el agua corre, las notas suben sin parar; el espejo,
    empañado y vacío"""
    k = ease(seg(t, 0, D))
    F = bano_ducha(t, dict(x=lerp(520, 540, k), y=lerp(1040, 1010, k), z=lerp(0.82, 0.88, k)), borde=470, calpha=0.55,
                   sil=1.0, fog=0.85)
    img = luz(F.finish(), F, amb=0.42, ducha=0.7)
    img = vapor(img, t, 1.0, n=9)
    p = ease_back(seg(t, 0.1, 0.4)); mx, my = _scr(F, 200, 620)
    p2 = ease_back(seg(t, D * 0.62, D * 0.72))
    def ov(im):
        d = ImageDraw.Draw(im)
        _badge(d, p)
        notas(d, mx, my, t, 1.0, s=1.0, n=4); notas(d, mx + 150, my + 80, t + 0.9, 0.8, s=0.8, n=3, seed=2)
        _pop(d, (540, 1180), tr("SIN TOMAR AIRE"), p2, col=AMAR, fs=92)
        return im
    return img, dict(grain=7, overlay=ov, dark=0.04)

def letras(t, D, fi):
    """primer plano del espejo empañado: una yema de dedo, desde dentro, escribe NO SOY YO; las letras chorrean"""
    k = ease(seg(t, 0, D)); wr = seg(t, D * 0.12, D * 0.85)
    pt = (lerp(720, 985, wr), TXT[1] + 6 * math.sin(t * 20))
    F = bano_ducha(t, dict(x=lerp(850, 850, k), y=lerp(1060, 1080, k), z=lerp(1.7, 1.85, k)), fog=0.86, texto=wr,
                   dentro=_her_llora(t, punto=pt), punto=pt if wr < 1 else None)
    img = luz(F.finish(), F, amb=0.45)
    img = vapor(img, t, 0.6, n=5, seed=3)
    return img, dict(grain=8, dark=0.05, tint=((40, 80, 255), 0.03))

def nosoy(t, D, fi):
    """el vaho se aclara: detrás de NO SOY YO, tu hermana de verdad, en pijama, llorando, señala la ducha"""
    k = ease(seg(t, 0, D)); cl = seg(t, D * 0.2, D * 0.6); sn = seg(t, D * 0.55, D * 0.8)
    F = bano_ducha(t, dict(x=lerp(820, 810, k), y=lerp(930, 910, k), z=lerp(1.35, 1.45, k)), fog=lerp(0.82, 0.42, cl), texto=1.0,
                   dentro=_her_llora(t, senala=sn))
    img = luz(F.finish(), F, amb=0.46, extra=[(*_scr(F, *HC), 380 * F.z, 0.5, FRIO)])
    img = vapor(img, t, 0.5, n=5, seed=4)
    mx, my = _scr(F, 380, 700)
    def ov(im):
        notas(ImageDraw.Draw(im), mx, my, t, 0.7, s=0.8, n=3); return im
    return img, dict(grain=8, overlay=ov, dark=0.05, tint=((255, 0, 30), 0.03 * sn))

def susurro(t, D, fi):
    """muy cerca: pega la palma al vidrio desde dentro (la huella se aclara) y susurra: NO LO LIMPIES"""
    k = ease(seg(t, 0, D)); pa = seg(t, D * 0.05, D * 0.35); hb = 1.0 if t > D * 0.42 else 0.0
    hp = (HC[0] + HR * 0.9, HC[1] + HR * 0.4)
    F = bano_ducha(t, dict(x=lerp(870, 880, k), y=lerp(900, 890, k), z=lerp(1.85, 2.1, k)), fog=0.5, texto=1.0,
                   dentro=_her_llora(t, palma=pa, habla=hb), palma=(hp, ease(seg(t, D * 0.28, D * 0.4))))
    img = luz(F.finish(), F, amb=0.44, extra=[(*_scr(F, *HC), 380 * F.z, 0.55, FRIO)])
    return img, dict(grain=8, dark=0.07, tint=((40, 80, 255), 0.04))

def mano(t, D, fi):
    """tu mano pasa por el vidrio: la franja limpia ya no la enseña a ella… enseña tu cara, asustada"""
    k = ease(seg(t, 0, D)); w = ease(seg(t, D * 0.35, D * 0.85))
    xa, xb = 660, lerp(660, 1050, w)
    hand = (xb - 20, YC[1] + 10 + 10 * math.sin(t * 7))
    def dentro(G):
        cara_vc(G, YC, YR, t, "tu", ojos=1.0, miedo=0.8, mira=(0.0, 0.0))
        G.rect(YC[0] - YR * 1.6, YC[1] + YR * 1.9, YC[0] + YR * 1.6, 1500, fill=_osc(GENTE["tu"]["ropa"], 0.9))
    hermana = _her_llora(t) if w < 0.02 else dentro
    F = bano_ducha(t, dict(x=lerp(840, 850, k), y=lerp(990, 1000, k), z=lerp(1.25, 1.32, k)), fog=0.6, texto=1.0,
                   dentro=hermana, limpio=(YC[1], xa, xb, 250) if w > 0.02 else None,
                   delante=(lambda F: mano_limpia(F, hand, t)) if t > D * 0.25 else None)
    img = luz(F.finish(), F, amb=0.44)
    return img, dict(grain=8, dark=0.06)

GA = 0.32                          # "La ducha sigue cantando." → la ducha vacía
GB = 0.62                          # "…ella" → aparece detrás de ti

def giro(t, D, fi):
    """giro: la cortina corrida, la ducha vacía sigue cantando (notas, agua)… corte al espejo limpio: tú, y detrás de
    ti, ella, con el pelo seco, los ojos en blanco y la sonrisa de más; su mano gris en tu hombro"""
    if t < D * GA:
        k = ease(seg(t, 0, D * GA))
        F = bano_ducha(t, dict(x=lerp(130, 150, k), y=lerp(960, 940, k), z=lerp(0.98, 1.05, k)), borde=-250, calpha=0.9,
                       fog=0.0, dentro=_tu_y_ella(t, ella=0.0))
        img = luz(F.finish(), F, amb=0.42, ducha=0.8)
        img = vapor(img, t, 1.0, n=8, seed=5)
        mx, my = _scr(F, 60, 900)
        def ov(im):
            d = ImageDraw.Draw(im)
            notas(d, mx, my, t, 1.0, s=1.1, n=4); notas(d, mx + 160, my + 120, t + 0.7, 0.9, s=0.9, n=3, seed=3)
            return im
        return img, dict(grain=8, overlay=ov, dark=0.05)
    tb = D * GB
    ap = seg(t, tb - 0.05, tb + 0.1); m = seg(t, tb + 0.2, tb + 0.7)
    push = ease(seg(t, D * GA, tb))
    sh = 14 * max(0.0, 1 - abs(t - tb) / 0.25)
    if t < tb:
        cam = dict(x=YC[0] + sh * noise(t * 40, 2), y=lerp(YC[1] + 40, YC[1] + 10, push), z=lerp(2.0, 2.3, push))
    else:
        q = ease(seg(t, tb, tb + 0.35))
        cam = dict(x=lerp(YC[0], 880, q) + sh * noise(t * 40, 2), y=lerp(YC[1] + 10, 900, q), z=lerp(2.3, 1.42, q))
    F = bano_ducha(t, cam, borde=-250, fog=0.0, dentro=_tu_y_ella(t, ella=ap, mano=m))
    img = luz(F.finish(), F, amb=0.42, extra=[(*_scr(F, *YC), 330 * F.z, 0.7, FRIO), (*_scr(F, *SC), 300 * F.z, 0.5 * ap, FRIO)])
    fl = 0.35 * max(0.0, 1 - abs(t - tb - 0.03) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.1 * ap), flash=((255, 255, 255), fl),
                     glitch=0.3 if abs(t - tb - 0.02) < 0.06 else 0.0)

def final(t, D, fi):
    """penumbra roja: en el espejo, tú y ella detrás, sonriendo de más. La regla"""
    F = bano_ducha(t, dict(x=880, y=830, z=1.2), borde=-250, fog=0.0, dentro=_tu_y_ella(t))
    img = luz(F.finish(), F, amb=0.4, extra=[(*_scr(F, *YC), 330 * F.z, 0.7, FRIO), (*_scr(F, *SC), 300 * F.z, 0.5, FRIO)])
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.14 if pp > 0 else 0.08), dark=0.15,
                     glitch=0.3 if pp > 0 and fi % 6 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, aire=aire, letras=letras, nosoy=nosoy, susurro=susurro, mano=mano, giro=giro, final=final)
PAUSA = dict(dos=0.2, aire=0.2, letras=0.25, nosoy=0.25, susurro=0.3, mano=0.3, giro=0.6, final=1.0)
