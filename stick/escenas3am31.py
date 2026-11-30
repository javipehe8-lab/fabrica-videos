"""Si oyes esto a las 3AM — 31: "El filtro de la videollamada". Videollamada a las tres con tu amigo (Diego); te pones un
filtro de orejas de gato. Detrás de ti, la puerta del armario entreabierta y una rendija negra. El filtro pone otras orejas
(y bigotes) en la rendija: hay una segunda cara. Tu amigo susurra "No te gires. Está parpadeando". Bajo las orejas, dos ojos
parpadean. La llamada se corta y la pantalla negra te refleja… con una cara pálida pegada a tu hombro.
Piezas nuevas reutilizables: selfie (lo que ve tu cámara frontal: tú en primer plano y el armario detrás), orejas_ar (filtro
de orejas de gato con nariz y bigotes, pintado nítido encima de la imagen), amigo_vid (la cámara de tu amigo), ui_llamada
(interfaz de videollamada con la ventanita del otro, la hora y los botones), cuarto_armario (tu cuarto visto de lado: cama
baja, tú sentado con el móvil delante y el armario entreabierto detrás) y reflejo_negro (pantalla apagada que hace de espejo)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, CASA_A, CASA_B
from escenas3am2 import cara_palida, PIEL
from escenas3am3 import paredes, PISO
from escenas3am24 import _movil, ojos_ir, reloj_hora, PX, PY

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
LUNA = (170, 190, 255)
ROSA = (255, 150, 186)
CALIDA = (255, 200, 140)
AMIGO_N = "Diego"
# --- la cámara frontal (coordenadas de mundo = pantalla con la cámara en 540, 960, z 1) ---
HX, HY, R = 400, 1000, 205              # tu cabeza
GX0, GX1, GY0 = 820, 990, 260           # la rendija negra del armario
G = (905, 860)                          # la cara que no ves (centro)
RO = 92                                 # su tamaño
YO_G = Fig(shirt=TU.shirt, scale=R / 33)
AMIGO = Fig(shirt=(232, 128, 52), scale=1.0)
_BG = {}
def fondo(k="s"):
    if k not in _BG:
        _BG[k] = {"s": gradient((34, 36, 54), (14, 15, 24)), "a": gradient(CASA_A, CASA_B), "m": gradient((10, 10, 14), (4, 4, 6)),
                  "w": gradient((70, 50, 40), (30, 22, 18)), "n": gradient((8, 8, 12), (2, 2, 4))}[k]
    return _BG[k]

def _sp(F, x, y):
    px, py = F.P(x, y); return px / S, py / S

# ---------- el filtro ----------
def orejas_ar(img, F, c, r, a=1.0, bigotes=True, col=(250, 246, 250)):
    """filtro de orejas de gato (pintado después de la luz: brilla como un filtro). c, r en coordenadas de mundo"""
    if a <= 0: return img
    cx, cy = _sp(F, *c); r = r * F.z
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    A = int(255 * clamp(a))
    for s_ in (-1, 1):
        out = [(cx + s_ * 0.98 * r, cy - 0.42 * r), (cx + s_ * 0.80 * r, cy - 1.42 * r), (cx + s_ * 0.22 * r, cy - 0.88 * r)]
        inn = [(cx + s_ * 0.86 * r, cy - 0.58 * r), (cx + s_ * 0.78 * r, cy - 1.18 * r), (cx + s_ * 0.40 * r, cy - 0.86 * r)]
        d.polygon(out, fill=col + (A,), outline=(30, 20, 30, A), width=max(2, int(r * 0.04)))
        d.polygon(inn, fill=ROSA + (A,))
    if bigotes:
        ny = cy + 0.2 * r
        d.ellipse((cx - 0.12 * r, ny - 0.08 * r, cx + 0.12 * r, ny + 0.08 * r), fill=ROSA + (A,), outline=(60, 20, 40, A), width=max(1, int(r * 0.02)))
        for s_ in (-1, 1):
            for k in (-1, 0, 1):
                d.line([(cx + s_ * 0.22 * r, ny + 0.06 * r + k * 0.06 * r), (cx + s_ * 0.95 * r, ny - 0.02 * r + k * 0.2 * r)],
                       fill=(250, 250, 250, A), width=max(2, int(r * 0.025)))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

def ojos_negro(img, F, c, r, abre=1.0, k=1.0):
    """dos ojos en la oscuridad, sin cara: blanco sucio y pupila diminuta. abre 0 = cerrados (una raya)"""
    if k <= 0: return img
    cx, cy = _sp(F, *c); r = r * F.z
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    A = int(255 * clamp(k))
    for s_ in (-1, 1):
        ex, ey = cx + s_ * 0.34 * r, cy - 0.12 * r
        rx, ry = 0.17 * r, max(0.012 * r, 0.11 * r * abre)
        d.ellipse((ex - rx, ey - ry, ex + rx, ey + ry), fill=(214, 210, 196, A))
        if abre > 0.4:
            pr = 0.035 * r
            d.ellipse((ex - pr, ey - pr, ex + pr, ey + pr), fill=(4, 4, 6, A))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

# ---------- tu cámara frontal ----------
def armario_fondo(F):
    F.rect(-900, -400, 2000, 3000, fill=(40, 42, 62))                                           # pared
    F.rect(-900, -400, 2000, 160, fill=(26, 28, 42)); F.line([(-900, 160), (2000, 160)], (56, 58, 80), 6)   # techo
    F.rect(60, 330, 300, 620, fill=(58, 60, 84), outline=(80, 78, 96), w=8)                         # póster
    F.circle((180, 470), 60, fill=(90, 96, 130))
    F.rect(560, GY0 - 40, 1200, 2200, fill=(70, 54, 44), outline=(36, 26, 20), w=6)               # armario
    F.rect(590, GY0, GX0, 2200, fill=(86, 66, 52), outline=(44, 32, 24), w=5)                      # puerta cerrada
    F.circle((GX0 - 30, 1080), 12, fill=(196, 168, 96))
    F.rect(GX0, GY0, GX1, 2200, fill=(3, 3, 5))                                                      # la rendija
    F.poly([(GX1, GY0), (1130, GY0 - 50), (1130, 2300), (GX1, 2200)], fill=(98, 76, 60), outline=(44, 32, 24), w=5)   # puerta abierta
    F.line([(GX1, GY0), (GX1, 2200)], (130, 100, 76), 5)

def selfie(t, cam=None, cara="happy", otras=0.0, ojos=0.0, abre=1.0, mias=1.0, fantasma=0.0, sway=1.0, cerca=0.0):
    """lo que ve tu cámara frontal. otras: orejas del filtro en la rendija; ojos/abre: los ojos de debajo;
    mias: tus orejas; fantasma: destello de las otras orejas (primer fotograma); cerca 0-1: la cara se ha acercado a tu hombro"""
    F = Frame(fondo("s"), cam or dict(x=540, y=960, z=1.0))
    armario_fondo(F)
    sw = sway * (6 * math.sin(t * 1.7) + 3 * noise(t * 0.8, 2))
    J = YO_G.draw(F, pose(head=sw, body=sw * 0.3, a1u=6, a1l=4, a2u=-6, a2l=4), HX, HY + 143 * YO_G.scale, f=1,
                  face=cara, t=t, snap=False)
    hx, hy = J["head"]
    fc = (hx + 9 * YO_G.scale * 0.55, hy)                                                           # centro de tu cara
    img = iluminar(F.finish(), F, [], glows=[((hx + 40, hy + 60), 520, 1.0), ((180, 470), 200, 0.2)], amb=0.3, warm=AZUL)
    oc = (lerp(G[0], hx + R * 1.05, ease(cerca)), lerp(G[1], hy - R * 0.25, ease(cerca)))
    orr = lerp(RO, R * 0.95, ease(cerca))
    img = ojos_negro(img, F, oc, orr, abre=abre, k=ojos)
    if fantasma > 0: img = orejas_ar(img, F, oc, orr, a=fantasma, bigotes=False)
    img = orejas_ar(img, F, oc, orr, a=otras)
    img = orejas_ar(img, F, fc, R, a=mias)
    return img, F, J

def amigo_vid(t, cara="happy", cerca=0.0, rie=0.0):
    """la cámara de tu amigo: su cuarto con la lámpara cálida y él en primer plano; cerca 0-1 se acerca a la pantalla"""
    sc = lerp(4.6, 9.5, ease(cerca))
    F = Frame(fondo("w"), dict(x=540, y=960, z=1.0))
    F.rect(-900, -400, 2000, 3000, fill=(76, 56, 46))
    F.rect(620, 300, 1000, 760, fill=(40, 70, 110), outline=(30, 24, 20), w=10)                     # póster
    F.circle((180, 520), 70, fill=(255, 220, 160))                                                  # lámpara
    bote = rie * abs(math.sin(t * 9)) * 18
    hy = lerp(860, 1000, ease(cerca)) - bote
    old = AMIGO.scale; AMIGO.scale = sc
    J = AMIGO.draw(F, pose(head=rie * 6 * math.sin(t * 9), a1u=6, a1l=4, a2u=-6, a2l=4), 540, hy + 143 * sc, f=1, face=cara, t=t, snap=False)
    AMIGO.scale = old
    x, y = J["head"]; r = 33 * sc
    F.d.chord([*F.P(x - r - 4 * sc, y - r - 6 * sc), *F.P(x + r + 4 * sc, y + r - 12 * sc)], 180, 360, fill=(40, 28, 22))   # pelo
    img = iluminar(F.finish(), F, [], glows=[((180, 520), 520, 0.9), ((x, y + 40), 420, 0.8)], amb=0.4, warm=CALIDA)
    return img

def _redondea(im, rad):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), rad, fill=255)
    return m

def ui_llamada(img, t, nombre=AMIGO_N, pip=None, hora="03:00", botones=1.0, pip_box=(770, 150, 1040, 630)):
    """encima del vídeo: barra de arriba (nombre y hora en rojo), ventanita del otro y botones de abajo"""
    d = ImageDraw.Draw(img)
    a = np.asarray(img, np.float32); a[:440] *= np.linspace(0.45, 1, 440)[:, None, None]
    img = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(img)
    d.text((60, 280), nombre, font=font(64), fill=(250, 250, 255), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((60, 350), hora, font=font(52), fill=ROJO, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    if pip is not None:
        x0, y0, x1, y1 = pip_box
        p = pip.resize((x1 - x0, y1 - y0), Image.BILINEAR)
        d.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 30, fill=(240, 240, 246))
        img.paste(p, (x0, y0), _redondea(p, 26))
    if botones > 0:
        d = ImageDraw.Draw(img)
        y = 1790
        for x, col in ((330, (60, 62, 74)), (540, (226, 46, 52)), (750, (60, 62, 74))):
            d.ellipse((x - 62, y - 62, x + 62, y + 62), fill=col)
        d.line([(510, 1800), (525, 1785), (555, 1785), (570, 1800)], fill=(255, 255, 255), width=12)      # colgar
        d.rounded_rectangle((316, 1755, 344, 1800), 14, fill=(240, 240, 246)); d.line([(330, 1806), (330, 1822)], fill=(240, 240, 246), width=6)  # micro
        d.rounded_rectangle((722, 1768, 768, 1812), 8, fill=(240, 240, 246)); d.polygon([(768, 1790), (790, 1774), (790, 1806)], fill=(240, 240, 246))  # cámara
        # el filtro activo: una carita de gato
        d.ellipse((900, 1745, 990, 1835), fill=(255, 214, 0))
        for s_ in (-1, 1): d.polygon([(945 + s_ * 40, 1770), (945 + s_ * 36, 1730), (945 + s_ * 12, 1752)], fill=(255, 214, 0))
        for s_ in (-1, 1): d.ellipse((945 + s_ * 17 - 6, 1780, 945 + s_ * 17 + 6, 1794), fill=(40, 30, 0))
    return img

# ---------- tu cuarto, visto de lado ----------
CAMA_Y = PISO - 130
SENTADO = Fig(shirt=TU.shirt, scale=1.25)
AX0, AX1, AY0 = 600, 1000, 540           # armario del cuarto
RX0, RX1 = 790, 850                      # su rendija
def cuarto_armario(F, t, face="neutral", jit=0.3, movil=1.0, cara_k=0.0, ojos=0.0):
    """tú sentado en la cama baja, mirando a la izquierda con el móvil delante; detrás, el armario entreabierto.
    cara_k 0-1: la cara pálida sale de la rendija y se pega a tu hombro"""
    paredes(F, col=(28, 30, 46))
    F.rect(240, 520, 470, 760, fill=(10, 14, 30), outline=(70, 66, 80), w=12)                     # ventana con luna
    F.line([(355, 520), (355, 760)], (70, 66, 80), 8); F.circle((410, 570), 16, fill=(200, 210, 240))
    F.rect(AX0 - 20, AY0 - 30, AX1 + 20, PISO, fill=(70, 54, 44), outline=(36, 26, 20), w=5)
    F.rect(AX0, AY0, RX0, PISO, fill=(86, 66, 52), outline=(44, 32, 24), w=4)
    F.circle((RX0 - 22, PISO - 380), 9, fill=(196, 168, 96))
    F.rect(RX0, AY0, RX1, PISO, fill=(3, 3, 5))
    F.poly([(RX1, AY0), (940, AY0 - 30), (940, PISO + 26), (RX1, PISO)], fill=(98, 76, 60), outline=(44, 32, 24), w=4)
    # cama baja
    F.rect(40, CAMA_Y, 700, CAMA_Y + 70, fill=(60, 72, 110)); F.rect(40, CAMA_Y - 20, 700, CAMA_Y + 6, fill=(140, 150, 190))
    F.rect(10, CAMA_Y - 220, 44, PISO, fill=(80, 60, 50))
    for lx in (60, 680): F.rect(lx - 8, CAMA_Y + 70, lx + 8, PISO, fill=(40, 46, 70))
    p = add(pose(l1u=90, l1l=-90, l2u=84, l2l=-88, a1u=74, a1l=24, a2u=40, a2l=60, head=-4), jitter(t, jit, 3))
    J = SENTADO.joints(p, 500, CAMA_Y - 12, f=-1, snap=False)
    hx, hy = J["head"]
    if cara_k > 0:                                                                                  # cuello pálido desde la rendija
        tx, ty = lerp((RX0 + RX1) / 2, hx + 62, ease(cara_k)), lerp(PISO - 520, hy - 26, ease(cara_k))
        F.line([((RX0 + RX1) / 2, PISO - 420), ((RX0 + RX1) / 2 - 10, lerp(PISO - 500, hy + 60, ease(cara_k))), (tx + 8, ty + 40)], PIEL, 18)
        cara_palida(F, (tx, ty), 40 * lerp(0.9, 1.15, ease(cara_k)), abre=0.6)
    J = SENTADO.draw(F, p, 500, CAMA_Y - 12, f=-1, face=face, t=t, snap=False)
    if movil > 0:
        mx, my = J["a1h"]
        F.rect(mx - 12, my - 40, mx + 8, my + 4, fill=(20, 20, 26)); F.rect(mx - 8, my - 36, mx + 4, my, fill=_mezcla(AZUL, movil))
    return J

def _mezcla(c, k): return tuple(int(v * clamp(k)) for v in c)

def glows_cuarto(J, movil=1.0):
    g = [((410, 570), 220, 0.35)]
    if movil > 0: g += [(J["a1h"], 300, 0.9 * movil), (J["head"], 180, 0.55 * movil)]
    return g

# ---------- la pantalla negra ----------
def reflejo_negro(t, k=1.0, cara=1.0, tic=0.0):
    """la pantalla apagada hace de espejo: tu cara asustada y, pegada a tu hombro, la cara pálida"""
    F = Frame(fondo("n"), dict(x=540, y=960 + 10 * tic, z=1.0 + 0.03 * tic))
    F.rect(-900, -400, 2000, 3000, fill=(18, 20, 30))
    if cara > 0:
        cx, cy = HX + R * 1.2 + 14 * tic, HY - R * 0.4
        F.line([(cx + 40, cy + 150), (cx + 120, cy + 600), (cx + 160, 2200)], PIEL, 70)
        cara_palida(F, (cx, cy), R * 0.98 * lerp(0.92, 1.0, cara), abre=0.4 + 0.5 * tic)
    YO_G.draw(F, pose(head=3 * noise(t * 6, 1), a1u=6, a2u=-6), HX, HY + 143 * YO_G.scale, f=1, face="scared", t=t, snap=False)
    img = F.finish()
    a = np.asarray(img, np.float32) * (0.32 * k)
    a = a * np.array((0.85, 0.95, 1.15), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)                                                  # brillo del cristal
    band = np.exp(-((xx * 0.8 + yy * 0.45 - 900) / 160) ** 2) * 22
    a = a + band[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if cara > 0 and k > 0.3:                                                                        # sus ojos cogen la luz
        cx, cy = HX + R * 1.2 + 14 * tic, HY - R * 0.4; rr = R * 0.98
        img = ojos_ir(img, F, [(cx - 0.3 * rr, cy + 0.02 * rr), (cx + 0.3 * rr, cy + 0.02 * rr)], k=0.55 * k, r=5)
    return img

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 EL FILTRO"), 200, 64, (255, 255, 255)), (tr("VE DOS CARAS…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE"), 420, 120, (255, 40, 50)), (tr("GIRES"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _pip_amigo(t, cara="happy", rie=0.0):
    return amigo_vid(t, cara=cara, rie=rie)

# ---------- escenas ----------
def llamada(t, D, fi):
    """primer fotograma: la rendija negra del armario, muy cerca, y unas orejas de gato que parpadean en lo oscuro.
    La cámara se abre a la videollamada entera y tú te pones el filtro"""
    k = ease(seg(t, D * 0.12, D * 0.6))
    cam = dict(x=lerp(G[0], 540, k), y=lerp(G[1] - 40, 960, k), z=lerp(2.6, 1.0, k))
    fan = 0.85 if (t < D * 0.4 and (t < 0.25 or noise(t * 9, 5) > 0.1)) else 0.0
    mias = ease_back(seg(t, D * 0.62, D * 0.72))
    img, F, J = selfie(t, cam=cam, cara="neutral" if t < D * 0.7 else "happy", fantasma=fan, mias=mias)
    pip = _pip_amigo(t, cara="happy") if k > 0.5 else None
    img = ui_llamada(img, t, pip=pip, botones=k)
    return img, dict(grain=9, flash=(ROJO, 0.35 * (1 - seg(t, 0, 0.3))), glitch=0.3 if fan and fi % 3 == 0 else 0.0,
                     tint=((255, 0, 30), 0.08 * (1 - k)))

def risa(t, D, fi):
    k = ease(seg(t, 0, D))
    img, F, J = selfie(t, cam=dict(x=lerp(540, 600, k), y=lerp(960, 900, k), z=lerp(1.0, 1.06, k)), cara="happy")
    img = ui_llamada(img, t, pip=_pip_amigo(t, cara="happy", rie=1.0 if t > D * 0.4 else 0.0))
    return img, dict(grain=8)

def armario(t, D, fi):
    """el cuarto de lado: tú en la cama con el móvil delante; detrás, la rendija del armario. La cámara se va a la rendija"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(520, (RX0 + RX1) / 2, k), y=lerp(1000, PISO - 420, k), z=lerp(1.05, 1.9, k)))
    J = cuarto_armario(F, t, face="happy" if t < D * 0.35 else "neutral")
    img = iluminar(F.finish(), F, [], glows=glows_cuarto(J), amb=0.2, warm=LUNA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 * k))

def otras(t, D, fi):
    """muy cerca de la pantalla: el filtro pone otras orejas y otros bigotes en la rendija negra"""
    k = ease(seg(t, 0, D * 0.8))
    o = ease_back(seg(t, D * 0.38, D * 0.5))
    titila = 0.75 + 0.25 * (noise(t * 14, 9) > -0.4)
    img, F, J = selfie(t, cam=dict(x=lerp(540, 760, k), y=lerp(960, 880, k), z=lerp(1.0, 1.55, k)), cara="happy" if t < D * 0.6 else "neutral",
                       otras=o * titila, sway=0.6)
    img = ui_llamada(img, t, pip=_pip_amigo(t, cara="happy" if t < D * 0.6 else "neutral"), botones=1 - k)
    hit = max(0, 1 - abs(t - D * 0.45) / 0.18)
    return img, dict(grain=10, tint=((255, 0, 30), 0.05 + 0.12 * hit), glitch=0.3 if 0 < t - D * 0.44 < 0.18 else 0.0)

def calla(t, D, fi):
    """su cámara a pantalla completa: deja de reír y se acerca, muy serio; en tu ventanita, las orejas de la rendija"""
    c = 0.55 * ease(seg(t, D * 0.25, D))
    img = amigo_vid(t, cara="happy" if t < D * 0.15 else "scared", cerca=c)
    pip, _, _ = selfie(t, cara="neutral", otras=1.0, sway=0.5)
    img = ui_llamada(img, t, pip=pip, botones=0.0)
    return img, dict(grain=9, tint=((255, 0, 30), 0.06 * c))

def susurra(t, D, fi):
    c = lerp(0.55, 1.0, ease(seg(t, 0, D * 0.6)))
    img = amigo_vid(t, cara="talk" if 0.15 < t < D * 0.75 else "scared", cerca=c)
    pip, _, _ = selfie(t, cara="neutral", otras=1.0, ojos=0.6, abre=1.0, sway=0.3)
    img = ui_llamada(img, t, pip=pip, botones=0.0)
    return img, dict(grain=10, tint=((255, 0, 30), 0.08))

def parpadea(t, D, fi):
    """la rendija, muy cerca: bajo las orejas del filtro, dos ojos abiertos… se cierran… y se abren de golpe"""
    k = ease(seg(t, 0, D))
    cierra = seg(t, D * 0.48, D * 0.58) * (1 - seg(t, D * 0.72, D * 0.76))
    abre = 1 - cierra
    golpe = seg(t, D * 0.72, D * 0.76)
    img, F, J = selfie(t, cam=dict(x=G[0] - 40, y=G[1] - 10, z=lerp(2.2, 2.9, k) + 0.25 * golpe), cara="scared",
                       otras=1.0, ojos=lerp(0.55, 1.0, seg(t, 0, D * 0.4)), abre=abre * (1 + 0.35 * golpe), sway=0.3)
    hit = max(0, 1 - abs(t - D * 0.74) / 0.15)
    return img, dict(grain=11, tint=((255, 0, 30), 0.06 + 0.18 * hit), glitch=0.35 if 0 < t - D * 0.72 < 0.2 else 0.0,
                     flash=((255, 255, 255), 0.25 * hit))

def negro(t, D, fi):
    """las otras orejas ya están junto a las tuyas; la llamada se corta; en la pantalla negra, la cara pegada a tu hombro"""
    cut = D * 0.28
    if t < cut:
        img, F, J = selfie(t, cara="scared", otras=1.0, ojos=1.0, cerca=ease(seg(t, 0, cut * 0.9)), sway=0.2)
        img = ui_llamada(img, t, pip=amigo_vid(t, cara="scared", cerca=1.0), botones=1.0)
        return img, dict(grain=12, glitch=0.5 if t > cut * 0.6 else 0.15, tint=((255, 0, 30), 0.12))
    tt = t - cut
    rk = ease(seg(tt, 0.5, (D - cut) * 0.55))
    tic = max(0, 1 - abs(tt - (D - cut) * 0.62) / 0.2)
    img = reflejo_negro(t, k=rk, cara=1.0, tic=tic)
    d = ImageDraw.Draw(img)
    fa = 1 - seg(tt, 0.6, 1.3)
    if fa > 0:
        d.text((540, 820), tr("LLAMADA FINALIZADA"), font=font(62), fill=tuple(int(240 * fa) for _ in range(3)), anchor="mm")
        d.text((540, 900), "03:04", font=font(52), fill=(int(255 * fa), int(40 * fa), int(40 * fa)), anchor="mm")
    return img, dict(grain=11, flash=((255, 255, 255), 0.3 * max(0, 1 - tt / 0.15) + 0.2 * tic),
                     tint=((255, 0, 30), 0.15 * tic), glitch=0.3 if tic > 0.6 else 0.0)

def final(t, D, fi):
    """el cuarto de lado: tú, quieto, sin girarte; la cara pálida ya está en tu hombro. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo("a"), dict(x=lerp(640, 590, k), y=lerp(900, 1010, k), z=lerp(2.3, 1.55, k)))
    J = cuarto_armario(F, t, face="scared", jit=1.2, movil=0.25, cara_k=1.0)
    hx, hy = J["head"]
    img = iluminar(F.finish(), F, [], glows=glows_cuarto(J, movil=0.4) + [((hx + 60, hy - 20), 160, 0.3)], amb=0.16, warm=LUNA)
    tx, ty = hx + 62, hy - 26
    img = ojos_ir(img, F, [(tx - 12, ty), (tx + 12, ty)], k=0.7, r=3.5)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(llamada=llamada, risa=risa, armario=armario, otras=otras, calla=calla, susurra=susurra, parpadea=parpadea,
                 negro=negro, final=final)
PAUSA = dict(llamada=0.3, risa=0.3, armario=0.3, otras=0.5, calla=0.3, susurra=0.5, parpadea=0.6, negro=0.7, final=1.9)
