"""Si oyes esto a las 3AM — 40: "El cuento de mamá". Mamá trabaja de noche y le lee un cuento a tu hermanita por videollamada,
con la tablet apoyada en su cama. A las tres la sigues oyendo a través de la pared. Le escribes: "Colgué a las diez. ¿Con quién
está?". El cuento sigue: "Y su hermano… se despertó a las tres". Te levantas y la voz lee que te levantas. Te asomas: la tablet
dice "Llamada finalizada · 22:00", pero mamá sigue en la pantalla. Deja de leerle a tu hermanita y te mira a ti: "Y entró…
a escuchar el final".
Piezas nuevas reutilizables: tablet_llamada (tablet con una videollamada: top bar con la hora, la cara que lee con un libro y el
aviso de "Llamada finalizada"), cara_mama (cara de mamá en la pantalla: lee mirando abajo; mira, se pone gris y sonríe),
HERMANITA + hermanita_tumbada (niña con pijama rosa y coletas, dormida), dos_piezas (tu cuarto y el de tu hermanita, separados
por la pared, con la tablet encendida al otro lado), pasillo_tablet (pasillo con la puerta de tu hermanita entreabierta y luz azul)."""
import math
from PIL import ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am, CASA_A, CASA_B, PELO
from escenas3am3 import paredes, PISO
from escenas3am5 import _osc, COLCHON, HUECO
from escenas3am14 import de_espaldas, QUIETO
from escenas3am21 import tu_en_cama
from escenas3am23 import dos_cuartos, cama_hermano, HCAMA0, HCAMA1, MUROX0
from escenas3am37 import movil_mano, LETRA

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
LUNA = (170, 190, 255)
PANT = (140, 190, 255)                         # luz de la tablet
PIELM = (236, 206, 186)
GRIS = (168, 170, 172)
UNIF = (70, 160, 160)                          # el uniforme de hospital de mamá
HERMANITA = Fig(shirt=(236, 140, 190), scale=0.66)
TABX, TABY, TABW, TABH = -500, COLCHON - 118, 250, 176     # la tablet, de pie sobre la manta de tu hermanita
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "m": gradient((12, 12, 16), (4, 4, 6))}[k]
    return _BG[k]

def _mix(a, b, x): return tuple(int(lerp(a[i], b[i], clamp(x))) for i in range(3))
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- piezas ----------
def cara_mama(F, c, r, t, habla=1.0, mira=0.0, gris=0.0, sonrisa=0.0):
    """mamá en la pantalla, con su uniforme y un libro abierto. habla: lee (boca que se mueve, ojos abajo, al libro);
    mira 0-1: levanta los ojos, abiertos de más, hacia ti; gris: la piel se apaga; sonrisa: una sonrisa demasiado ancha"""
    hx, hy = c
    piel = _mix(PIELM, GRIS, gris)
    F.ellipse((hx, hy + r * 0.25), r * 1.12, r * 1.3, fill=PELO)                                       # melena por detrás
    F.ellipse((hx, hy + r * 1.95), r * 1.45, r * 0.62, fill=UNIF)                                      # hombros
    F.rect(hx - r * 0.22, hy + r * 0.8, hx + r * 0.22, hy + r * 1.45, fill=_osc(piel, 0.9))            # cuello
    F.poly([(hx - r * 0.3, hy + r * 1.38), (hx, hy + r * 1.7), (hx + r * 0.3, hy + r * 1.38)], fill=_osc(piel, 0.9))
    F.ellipse((hx, hy), r * 0.8, r * 0.98, fill=piel)                                                  # cara
    F.d.chord([*F.P(hx - r * 0.86, hy - r * 1.08), *F.P(hx + r * 0.86, hy + r * 0.1)], 180, 360, fill=PELO)   # flequillo
    up = clamp(mira)
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.02
        F.line([(ex - r * 0.17, ey - r * lerp(0.2, 0.32, up)), (ex + r * 0.17, ey - r * lerp(0.23, 0.36, up) + s_ * r * 0.03 * up)],
               _osc(PELO, 0.8), r * 0.07)                                                               # cejas
        wy = lerp(0.07, 0.2, up)
        F.ellipse((ex, ey), r * 0.17, r * wy, fill=_mix((250, 250, 250), (235, 235, 230), gris))
        pr = r * lerp(0.07, 0.1, up)
        F.circle((ex, ey + r * lerp(0.04, 0.0, up)), pr, fill=(20, 16, 14))
        if up > 0.6: F.circle((ex - pr * 0.3, ey - pr * 0.4), pr * 0.28, fill=(255, 255, 255))
        if up < 0.5: F.line([(ex - r * 0.18, ey - r * 0.04), (ex + r * 0.18, ey - r * 0.04)], _osc(piel, 0.7), r * 0.05)   # párpado (lee)
    F.line([(hx, hy + r * 0.1), (hx - r * 0.06, hy + r * 0.38), (hx + r * 0.04, hy + r * 0.42)], _osc(piel, 0.75), r * 0.05)   # nariz
    my = hy + r * 0.62
    if sonrisa > 0.02:
        w_ = r * lerp(0.25, 0.7, sonrisa)
        F.poly([(hx - w_, my - r * 0.1 * sonrisa), (hx, my + r * 0.12 + r * 0.2 * sonrisa), (hx + w_, my - r * 0.1 * sonrisa),
                (hx, my + r * 0.02)], fill=(20, 8, 10))
        for k in range(-4, 5):                                                                          # dientes
            F.line([(hx + k * w_ / 5.5, my + r * 0.01), (hx + k * w_ / 5.5, my + r * 0.07 * sonrisa)], (230, 226, 214), r * 0.05)
    else:
        a = habla * (0.5 + 0.5 * math.sin(t * 17) * (0.6 + 0.4 * math.sin(t * 5.3)))
        F.ellipse((hx, my), r * 0.17, r * (0.03 + 0.11 * a), fill=(120, 50, 56))
    # el libro abierto, abajo
    by = hy + r * 1.62
    for s_ in (-1, 1):
        F.poly([(hx, by - r * 0.08), (hx + s_ * r * 0.78, by - r * 0.2), (hx + s_ * r * 0.8, by + r * 0.42), (hx, by + r * 0.5)],
               fill=(244, 238, 222), outline=(150, 120, 90), w=r * 0.03)
        for k in range(3):
            yy = by + r * (0.02 + 0.12 * k)
            F.line([(hx + s_ * r * 0.12, yy), (hx + s_ * r * 0.64, yy - r * 0.08)], (170, 160, 150), r * 0.03)
    for s_ in (-1, 1): F.circle((hx + s_ * r * 0.86, by + r * 0.16), r * 0.14, fill=_osc(piel, 0.95))  # manos sujetando el libro

def tablet_llamada(F, t, cx=TABX, cy=TABY, w=TABW, h=TABH, habla=1.0, mira=0.0, gris=0.0, sonrisa=0.0, fin=0.0):
    """tablet de pie con la videollamada: barra de arriba (3:00 · Mamá), la cara que lee; fin 0-1: aviso gris
    'Llamada finalizada · 22:00' abajo (la cara sigue). Devuelve el centro"""
    F.poly([(cx - w * 0.18, cy + h / 2), (cx - w * 0.3, cy + h / 2 + 34), (cx + w * 0.3, cy + h / 2 + 34), (cx + w * 0.18, cy + h / 2)],
           fill=(40, 40, 46))                                                                           # funda doblada de soporte
    F.rect(cx - w / 2 - 12, cy - h / 2 - 12, cx + w / 2 + 12, cy + h / 2 + 12, fill=(18, 18, 22), outline=(80, 80, 90), w=3)
    F.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, fill=_mix((34, 52, 58), (20, 22, 26), gris))   # sala de descanso del hospital
    F.rect(cx + w * 0.2, cy - h * 0.38, cx + w * 0.44, cy - h * 0.02, fill=_mix((60, 84, 90), (30, 32, 36), gris))   # una ventanita detrás
    r = h * 0.25
    cara_mama(F, (cx, cy - h * 0.06), r, t, habla=habla, mira=mira, gris=gris, sonrisa=sonrisa)
    F.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + h * 0.13, fill=(10, 12, 16))
    F.text((cx - w * 0.36, cy - h / 2 + h * 0.066), "3:00", h * 0.1, ROJO)
    F.text((cx + w * 0.02, cy - h / 2 + h * 0.066), tr("Mamá"), h * 0.09, (236, 240, 244))
    F.circle((cx + w * 0.42, cy - h / 2 + h * 0.066), h * 0.03, fill=(90, 220, 120))
    if fin > 0:
        bh = h * 0.2 * ease_back(clamp(fin))
        F.rect(cx - w / 2, cy + h / 2 - bh, cx + w / 2, cy + h / 2, fill=(64, 66, 74))
        if fin > 0.6:
            F.circle((cx - w * 0.4, cy + h / 2 - bh / 2), h * 0.055, fill=(230, 60, 60))
            F.text((cx + w * 0.06, cy + h / 2 - bh / 2), tr("Llamada finalizada · 22:00"), h * 0.072, (240, 240, 244))
    return (cx, cy)

def hermanita_tumbada(F, t, face="closed"):
    J = HERMANITA.draw(F, pose(a1u=8, a1l=6, a2u=-6, a2l=6), HCAMA1 - 240, COLCHON - 12, f=-1, rot=90, snap=False, face=face, t=t)
    hx, hy = J["head"]; r = L["head"] * HERMANITA.scale
    for dx, dy in ((0.2, -1.15), (0.9, -0.75)):                                                       # coletas con lazo rosa
        F.circle((hx + dx * r, hy + dy * r), r * 0.42, fill=(70, 44, 30))
        F.circle((hx + dx * r * 0.7, hy + dy * r * 0.78), r * 0.16, fill=(255, 120, 170))
    F.poly([(HCAMA1 - 182, COLCHON - 38), (HCAMA0 - 8, COLCHON - 24), (HCAMA0 - 8, HUECO - 4), (HCAMA1 - 182, HUECO - 4)], fill=(190, 110, 160))
    F.line([(HCAMA1 - 182, COLCHON - 38), (HCAMA0 - 8, COLCHON - 24)], (226, 150, 196), 6)
    for k in range(5): F.circle((HCAMA1 - 330 - k * 70, COLCHON + 40 + (k % 2) * 30), 9, fill=(250, 220, 90))   # estrellitas de la manta
    return J

def cuarto_hermanita(F, t, tab=None, peluche=True):
    """el cuarto de tu hermanita (lado izquierdo de la pared): su cama, ella dormida y la tablet encendida"""
    F.rect(-980, 600, -780, 800, fill=(10, 14, 30), outline=(70, 66, 80), w=10)                        # ventanita con luna
    F.circle((-830, 640), 16, fill=(200, 210, 240))
    for k, (x, y) in enumerate(((-640, 640), (-560, 700), (-470, 620), (-380, 690))):                  # estrellas pegadas en la pared
        F.text((x, y), "★", 34, (120, 130, 90) if k % 2 else (130, 120, 80))
    reloj_3am(F, -230, 790, 0.32)
    cama_hermano(F, vacia=False)
    J = hermanita_tumbada(F, t)
    if peluche:                                                                                        # osito a los pies
        F.circle((HCAMA0 + 70, COLCHON - 46), 34, fill=(170, 120, 80)); F.circle((HCAMA0 + 70, COLCHON - 96), 26, fill=(170, 120, 80))
        for s_ in (-1, 1): F.circle((HCAMA0 + 70 + s_ * 20, COLCHON - 118), 10, fill=(150, 100, 64))
    c = tablet_llamada(F, t, **(tab or {}))
    return J, c

def dos_piezas(F, t, face="scared", sienta=0.0, jit=0.5, movil=True, tab=None, ondas=0.0):
    """corte: a la izquierda el cuarto de tu hermanita con la tablet; a la derecha tú, en tu cama. ondas: la voz que cruza
    la pared"""
    dos_cuartos(F, t, cama_h=False, poster=False)
    J2, c = cuarto_hermanita(F, t, tab=tab)
    J = tu_en_cama(F, t, face=face, movil=movil, jit=jit, sienta=sienta)
    if ondas > 0:
        for k in range(4):
            q = (t * 0.7 + k / 4) % 1
            F.arc((MUROX0, COLCHON - 150), 60 + 330 * q, 300, 420, _mix((170, 210, 255), (26, 28, 44), q + (1 - ondas)), 6)
    gl = [(c, 320, 0.95), ((825, PISO - 222), 120, 0.4), ((640, 640), 200, 0.3)]
    if movil: gl += [(J["a1h"], 220, 0.7), (J["head"], 140, 0.4)]
    return gl, J, c

DX0, DX1, DY0 = 620, 860, PISO - 600           # la puerta de tu hermanita, en el pasillo
def pasillo_tablet(F, t, abre=0.35):
    """pasillo a oscuras; a la derecha la puerta de tu hermanita entreabierta, con luz azul que sale por la rendija"""
    paredes(F, col=(28, 28, 42))
    for x in (120, 420): F.rect(x - 60, 600, x + 60, 740, fill=(52, 46, 40), outline=(30, 26, 22), w=6)   # cuadros
    F.rect(70, 620, 170, 720, fill=(120, 110, 140)); F.rect(370, 620, 470, 720, fill=(110, 130, 120))
    F.rect(DX0 - 22, DY0 - 22, DX1 + 22, PISO, fill=(46, 38, 32))
    F.rect(DX0, DY0, DX1, PISO, fill=_osc(PANT, 0.55))                                                # su cuarto, azul
    gap = (DX1 - DX0) * abre
    F.poly([(DX0 + gap, DY0), (DX1, DY0), (DX1, PISO), (DX0 + gap, PISO)], fill=(84, 66, 52), outline=(40, 30, 24), w=4)
    F.circle((DX0 + gap + 26, PISO - 290), 11, fill=(220, 196, 120))
    F.text((DX0 + gap + (DX1 - DX0 - gap) / 2, DY0 + 120), "★", 60, (250, 200, 220))                  # estrella en su puerta
    F.poly([(DX0, PISO), (DX0 + gap, PISO), (DX0 - 120, PISO + 300), (DX0 - 520, PISO + 300)], fill=_osc(PANT, 0.35))   # luz en el suelo
    return (DX0 + gap / 2, PISO - 300)

def cuento_txt(img, F, frases, t, x, y, p=1.0):
    """frases del cuento que flotan (letra inclinada, azul claro) desde (x, y) del mundo"""
    d = ImageDraw.Draw(img); sx, sy = _scr(F, x, y)
    for k, (txt, t0) in enumerate(frases):
        q = seg(t, t0, t0 + 2.0)
        if q <= 0 or q >= 1: continue
        a = math.sin(q * math.pi) * p
        col = _mix((0, 0, 0), (190, 220, 255), a)
        fs = 52
        d.text((sx + 40 * k - 80 * q, sy - 160 * q - 70 * k), txt, font=font(fs, LETRA), fill=col, anchor="mm",
               stroke_width=4, stroke_fill=_mix((0, 0, 0), (10, 14, 30), a))
    return img

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 OYES A MAMÁ"), 200, 64, (255, 255, 255)), (tr("LEER UN CUENTO…"), 280, 64, (255, 255, 255)),
                             (tr("NO ENTRES A"), 420, 110, (255, 40, 50)), (tr("ESCUCHAR EL FINAL"), 545, 110, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _pop(d, xy, txt, p, col=(255, 255, 255), fs=110):
    if p <= 0: return
    d.text(xy, txt, font=font(int(fs * p) + 1), fill=col, anchor="mm", stroke_width=max(1, int(10 * p)), stroke_fill=(0, 0, 0))

# ---------- escenas ----------
def cuento(t, D, fi):
    """primer fotograma: tu hermanita dormida y, grande, la tablet con mamá leyéndole un cuento (3:00 en la pantalla)"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(-370, -380, k), y=lerp(960, 945, k), z=lerp(1.65, 1.82, k)))
    J, c = cuarto_hermanita(F, t)
    img = iluminar(F.finish(), F, [], glows=[(c, 330, 1.0), ((TABX + 200, COLCHON - 40), 260, 0.5), ((-230, 790), 110, 0.5)], amb=0.3, warm=PANT)
    ov = lambda im: cuento_txt(im, F, [(tr("Había una vez…"), 1.4), (tr("…una niña que dormía…"), 3.3)], t, TABX + 20, TABY - 120)
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.04), flash=(ROJO, 0.15 * (1 - seg(t, 0, 0.3))))

def pared(t, D, fi):
    """corte de los dos cuartos: la tablet brilla al otro lado de la pared; las ondas de su voz llegan a tu cama"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo(), dict(x=lerp(-150, 150, k), y=lerp(1000, 1010, k), z=lerp(0.95, 1.1, k)))
    gl, J, c = dos_piezas(F, t, face="scared", ondas=1.0, jit=0.3)
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.24, warm=LUNA)
    ov = lambda im: cuento_txt(im, F, [(tr("…muy despacio…"), 0.3)], t, -60, COLCHON - 260)
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.05))

def mensaje(t, D, fi):
    """chat con Mamá: '¿sigues leyéndole a Sofi?' → 'Colgué a las 10' → '¿Con quién está?' (en rojo)"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(880, 800, k), z=lerp(1.06, 1.2, k)))
    msgs = [dict(txt=tr("¿sigues leyéndole\na Sofi?"), de=None, p=seg(t, 0.2, 0.45), tk=2),
            dict(txt=tr("Colgué a las 10"), de="Mamá", p=seg(t, 2.2, 2.45)),
            dict(txt=tr("¿Con quién está?"), de="Mamá", p=seg(t, 4.3, 4.55), rojo=True)]
    c = movil_mano(F, t, msgs, vib=1.0 if (2.2 < t < 2.6 or 4.3 < t < 4.7) else 0.0)
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    hit = max(0, 1 - abs(t - 4.4) / 0.15)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.1 * seg(t, 4.3, 4.8)), flash=(ROJO, 0.3 * hit))

def hermano(t, D, fi):
    """tu cama, con la pared a la izquierda: la voz sigue al otro lado… y cuando dice 'se despertó', te incorporas de golpe"""
    k = ease(seg(t, 0, D))
    s_ = ease(seg(t, 2.3, 2.7))
    F = Frame(fondo(), dict(x=lerp(150, 330, k), y=lerp(1020, 990, k), z=lerp(1.25, 1.7, k),
                            sx=noise(t * 40) * 10 * max(0, 1 - abs(t - 2.5) / 0.3)))
    gl, J, c = dos_piezas(F, t, face="scared", sienta=s_, ondas=1.0, jit=0.6 + 0.8 * s_)
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.22, warm=LUNA)
    hit = max(0, 1 - abs(t - 2.5) / 0.15)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.08 * s_), flash=((255, 255, 255), 0.3 * hit))

def pasillo(t, D, fi):
    """el pasillo: caminas hacia la puerta de tu hermanita; por la rendija sale luz azul… y las palabras del cuento"""
    u = ease(seg(t, 0.1, D))
    x = lerp(60, 470, u)
    F = Frame(fondo(), dict(x=lerp(300, 560, u), y=lerp(1010, 990, u), z=lerp(1.5, 1.75, u)))
    c = pasillo_tablet(F, t, abre=0.32)
    TU.draw(F, add(walk(t, amp=0.45, speed=0.6), jitter(t, 0.4, 3)), x, PISO, f=1, face="scared", t=t)
    img = iluminar(F.finish(), F, [], glows=[(c, 280, 0.8), ((DX0 - 200, PISO + 60), 300, 0.5)], amb=0.2, warm=PANT)
    ov = lambda im: cuento_txt(im, F, [(tr("…y se levantó…"), 1.4), (tr("…y cruzó el pasillo…"), 2.6)], t, DX0 - 160, DY0 + 230)
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.05 + 0.05 * u))

def asoma(t, D, fi):
    """desde la puerta: tu hermanita duerme y la tablet sigue con mamá leyendo… con el aviso 'Llamada finalizada · 22:00'"""
    fin = seg(t, 1.0, 1.4)
    k = ease(seg(t, 1.6, D))
    F = Frame(fondo(), dict(x=lerp(-330, TABX, k), y=lerp(970, TABY + 20, k), z=lerp(1.5, 3.4, k)))
    J, c = cuarto_hermanita(F, t, tab=dict(fin=fin))
    # el marco de la puerta y tus dedos, a la derecha (te asomas)
    img = iluminar(F.finish(), F, [], glows=[(c, 330, 1.0), ((-230, 790), 110, 0.4)], amb=0.26, warm=PANT)
    d = ImageDraw.Draw(img)
    d.rectangle((1000, 0, 1080, 1920), fill=(40, 32, 26)); d.rectangle((990, 0, 1004, 1920), fill=(24, 18, 14))
    for i in range(4):
        y0 = 980 + i * 52 - 40 * k
        d.rounded_rectangle((968, y0, 1040, y0 + 40), 18, fill=(214, 200, 186), outline=(120, 100, 90), width=3)
    bx, by = _scr(F, TABX, TABY + TABH / 2 - 18)
    p = ease_back(seg(t, 2.0, 2.3))
    def ov(im):
        dd = ImageDraw.Draw(im)
        if p > 0:
            dd.rounded_rectangle((bx - TABW / 2 * F.z - 10, by - 30 * F.z * 0.6 - 10, bx + TABW / 2 * F.z + 10, by + 30 * F.z * 0.6 + 10), 20,
                                 outline=(255, 220, 60), width=8)
            _pop(dd, (540, min(1380, by + 170)), tr("¿22:00?"), p, col=(255, 220, 60), fs=100)
        return im
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.04 + 0.06 * k))

def mira(t, D, fi):
    """primerísimo plano de la tablet: mamá deja de leer, levanta los ojos hacia ti y se pone gris"""
    m = ease(seg(t, 1.5, 2.1))
    g = seg(t, 1.8, 3.0)
    F = Frame(fondo(), dict(x=TABX, y=lerp(TABY + 10, TABY - 10, ease(seg(t, 0, D))), z=lerp(3.6, 4.4, ease(seg(t, 1.5, D))),
                            sx=noise(t * 40) * 8 * max(0, 1 - abs(t - 1.9) / 0.3)))
    cuarto_hermanita(F, t, tab=dict(fin=1.0, habla=1.0 - m, mira=m, gris=g, sonrisa=0.5 * seg(t, 2.6, 3.5)))
    img = iluminar(F.finish(), F, [], glows=[((TABX, TABY), 330, 1.0)], amb=0.3, warm=PANT)
    hit = max(0, 1 - abs(t - 1.9) / 0.15)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.1 * g), flash=((255, 255, 255), 0.35 * hit),
                     glitch=0.2 if 1.85 < t < 2.05 and fi % 2 else 0.0)

def voz(t, D, fi):
    """tú de espaldas en la puerta; la tablet te mira con una sonrisa enorme. Al final, la puerta se cierra detrás de ti"""
    k = ease(seg(t, 0, D))
    cierra = ease(seg(t, D - 0.8, D - 0.55))
    F = Frame(fondo(), dict(x=lerp(-470, -490, k), y=lerp(1010, 990, k), z=lerp(2.1, 2.4, k),
                            sx=noise(t * 40) * 12 * max(0, 1 - abs(t - (D - 0.55)) / 0.3)))
    J, c = cuarto_hermanita(F, t, tab=dict(fin=1.0, habla=0.0, mira=1.0, gris=1.0, sonrisa=0.6 + 0.4 * seg(t, 0, 1.2)))
    z = F.z
    wx = F.cx + (190 - 540) / z
    de_espaldas(F, add(QUIETO, jitter(t, 0.8, 3)), wx, F.cy + (1680 - 960) / z, 2.4 / z)
    img = iluminar(F.finish(), F, [], glows=[(c, 330, 1.0 - 0.3 * cierra)], amb=0.24 * (1 - 0.6 * cierra), warm=PANT)
    return img, dict(grain=10, tint=((255, 0, 30), 0.1 + 0.08 * cierra), flash=((255, 255, 255), 0.4 * max(0, 1 - abs(t - (D - 0.55)) / 0.12)),
                     glitch=0.25 if 0.6 < t < 0.8 and fi % 2 else 0.0)

def final(t, D, fi):
    """a oscuras: solo la tablet, con la cara gris sonriendo, y tu hermanita dormida. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo(), dict(x=lerp(TABX, -380, k), y=lerp(TABY, 1060, k), z=lerp(3.0, 1.35, k)))
    J, c = cuarto_hermanita(F, t, tab=dict(fin=1.0, habla=0.0, mira=1.0, gris=1.0, sonrisa=1.0))
    img = iluminar(F.finish(), F, [], glows=[(c, 330, 1.0)], amb=0.14, warm=PANT)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(cuento=cuento, pared=pared, mensaje=mensaje, hermano=hermano, pasillo=pasillo, asoma=asoma, mira=mira, voz=voz, final=final)
PAUSA = dict(cuento=0.25, pared=0.25, mensaje=0.25, hermano=0.25, pasillo=0.25, asoma=0.25, mira=0.3, voz=0.3, final=1.2)
