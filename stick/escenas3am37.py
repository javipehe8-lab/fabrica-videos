"""Si oyes esto a las 3AM — 37: "El espejo empañado". A las tres, Mamá toca la puerta del baño. En el espejo empañado, escrito
con el dedo y con la letra de tu mamá: "NO ES MAMÁ". La voz: "Ábreme, mi amor. Soy yo". Le escribes a Mamá: "sí, soy yo. ábreme".
El vapor baja y aparece otra línea: "NI SU CELULAR". Detrás del vidrio esmerilado, la sombra escribe en un celular. Te llega
"ya leí el espejo"… y la manija gira.
Piezas nuevas reutilizables: bano_puerta (baño de frente: espejo empañado sobre el lavabo y la puerta con vidrio esmerilado y una
silueta detrás), letra_dedo (texto "escrito con el dedo" en el vaho, con gotas que chorrean), silueta_vidrio (sombra borrosa con
melena detrás de un vidrio esmerilado; puede tocar, escribir en un celular o pegar la cara), postit (nota con la letra de mamá)."""
import math
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am
from escenas3am2 import cara_palida
from escenas3am5 import _osc
from escenas3am14 import _azulejos, de_espaldas, QUIETO
from escenas3am21 import chat_grupo

ROJO = (255, 40, 40)
TUBO = (200, 230, 255)
PASILLO = (255, 200, 140)                    # luz cálida del pasillo, detrás del vidrio
AZUL = (150, 200, 255)
PIELC = (240, 232, 222)
LETRA = "/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf"   # "letra de mamá" (inclinada, a mano)
VAHO = (164, 178, 184)                       # el espejo empañado
CLARO = (30, 44, 50)                         # cristal limpio (donde pasó el dedo)
AZ = (52, 70, 74)
# disposición del baño (vista de frente)
MX0, MY0, MX1, MY1 = 70, 560, 620, 1070      # espejo
ENC = 1180                                    # encimera del lavabo
DX0, DX1, DY0, PISO = 690, 1040, 420, 1560   # puerta del baño
GX0, GX1, GY0, GY1 = 750, 980, 500, 1000     # vidrio esmerilado de la puerta
HX, HY = 730, 1060                           # manija
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient((22, 28, 32), (8, 10, 14)), "m": gradient((12, 12, 18), (4, 4, 6))}[k]
    return _BG[k]

def _mix(a, b, x): return tuple(int(lerp(a[i], b[i], clamp(x))) for i in range(3))

# ---------- piezas ----------
def letra_dedo(F, lineas, x0, y0, size=120, rev=1.0, t=0.0, gotea=1.0, col=CLARO, paso=1.15, seed=0):
    """texto escrito con el dedo en el vaho (letra inclinada, cada letra un poco torcida) con gotas que chorrean.
    rev: fracción de letras visibles (0-1). Devuelve la lista de centros de las letras"""
    total = sum(len(l) for l in lineas); vis = int(round(total * clamp(rev) + 0.4999 * (rev >= 1)))
    n = 0; cs = []
    fnt = font(size * F.z * S, LETRA)
    for li, ln in enumerate(lineas):
        y = y0 + li * size * paso
        x = x0
        for ci, ch in enumerate(ln):
            w = F.d.textlength(ch, font=fnt) / (F.z * S)
            if ch != " " and n < vis:
                dy = 8 * math.sin(ci * 2.3 + li + seed); dx = 3 * math.sin(ci * 1.7 + seed)
                px, py = F.P(x + w / 2 + dx, y + dy)
                F.d.text((px, py), ch, font=fnt, fill=col, anchor="mm")
                cs.append((x + w / 2, y + dy))
                # gotas: chorretones finos desde la base de algunas letras
                if gotea > 0 and (ci * 7 + li * 3 + seed) % 3 != 1:
                    L0 = (40 + 70 * ((ci * 13 + li * 5) % 5) / 4) * gotea * (0.6 + 0.4 * clamp(t / 3))
                    bx = x + w * (0.35 + 0.3 * ((ci * 3) % 2)); by = y + size * 0.36 + dy
                    F.line([(bx, by), (bx + 2, by + L0)], col, 7)
                    F.circle((bx + 2, by + L0 + 4), 7, fill=col)
            if ch != " ": n += 1
            x += w * 1.02
    return cs

def postit(F, x, y, s=1.0, luz=0.0):
    """nota de Mamá pegada al marco del espejo, con la misma letra"""
    F.poly([(x - 95 * s, y - 80 * s), (x + 95 * s, y - 88 * s), (x + 100 * s, y + 85 * s), (x - 92 * s, y + 90 * s)],
           fill=_mix((236, 214, 96), (255, 240, 140), luz), outline=(170, 150, 60), w=3)
    fnt = font(34 * s * F.z * S, LETRA)
    for k, (txt, dy) in enumerate(((tr("¡Buen día!"), -30), (tr("te quiero,"), 12), (tr("Mamá"), 54))):
        px, py = F.P(x + (10 * s if k == 2 else 0), y + dy * s)
        F.d.text((px, py), txt, font=fnt, fill=(40, 60, 150), anchor="mm")

def espejo(F, t, vaho=0.68, lineas2=0.0, rojo2=0.0, gotea=1.0):
    """el espejo: abajo el cristal limpio (oscuro), arriba el vaho con NO ES / MAMÁ; vaho = hasta dónde baja (0-1).
    lineas2: cuánto se ve la segunda frase (NI SU / CELULAR), que aparece al bajar el vaho"""
    F.rect(MX0, MY0, MX1, MY1, fill=(26, 38, 44))                                                  # reflejo oscuro
    F.rect(MX0 + 360, MY0 + 60, MX0 + 470, MY1, fill=(14, 20, 24))                                 # la puerta, reflejada
    yv = MY0 + (MY1 - MY0) * clamp(vaho)
    F.rect(MX0, MY0, MX1, yv, fill=VAHO)
    for k in range(9):                                                                              # borde del vaho, irregular
        xx = MX0 + k * (MX1 - MX0) / 8
        F.ellipse((xx, yv), 46, 18 + 8 * math.sin(k * 2.1 + t), fill=VAHO)
    for k in range(14):                                                                             # gotitas de condensación
        F.circle((MX0 + 30 + (k * 97) % (MX1 - MX0 - 60), MY0 + 30 + (k * 61) % max(40, yv - MY0 - 60)), 4, fill=(186, 198, 204))
    letra_dedo(F, [tr("NO ES")], MX0 + 70, MY0 + 105, 124, t=t, gotea=gotea)
    letra_dedo(F, [tr("MAMÁ")], MX0 + 100, MY0 + 240, 124, t=t, gotea=gotea, seed=2)
    if lineas2 > 0:
        col = _mix(CLARO, (150, 10, 20), rojo2)
        letra_dedo(F, [tr("NI SU"), tr("CELULAR")], MX0 + 36, MY0 + 362, 72, rev=lineas2, t=t * 0.6, gotea=gotea * 0.8, col=col, seed=5, paso=1.05)

def bano_puerta(F, t, vaho=0.68, lineas2=0.0, rojo2=0.0, sil=1.0, toca=0.0, cel=0.0, cara=0.0, manija=0.0, sacude=0.0, luz=1.0, nota=0.0):
    """el baño de frente: azulejos, espejo empañado con postit, lavabo con el reloj, y la puerta con el vidrio esmerilado
    (luz del pasillo y la silueta). Devuelve un dict con puntos de luz"""
    _azulejos(F, -900, -600, 2000, 2800, col=AZ)
    F.rect(-900, PISO, 2000, 2800, fill=(40, 46, 50)); F.line([(-900, PISO), (2000, PISO)], (70, 78, 82), 6)
    espejo(F, t, vaho, lineas2, rojo2)
    F.rect(MX0 - 16, MY0 - 16, MX1 + 16, MY1 + 16, outline=(150, 156, 160), w=16)
    F.rect(MX0 + 70, MY0 - 74, MX1 - 70, MY0 - 40, fill=_osc((236, 246, 255), 0.35 + 0.65 * luz), outline=(90, 96, 100), w=4)
    postit(F, MX1 - 44, MY1 - 66, 0.7, luz=nota)
    F.rect(MX0 - 60, ENC, MX1 + 40, ENC + 50, fill=(196, 196, 190))                               # encimera y mueble
    F.rect(MX0 - 40, ENC + 50, MX1 + 20, PISO, fill=(60, 56, 54))
    F.ellipse(((MX0 + MX1) / 2, ENC + 22), 200, 24, fill=(150, 156, 160))
    F.line([((MX0 + MX1) / 2, ENC), ((MX0 + MX1) / 2, ENC - 60), ((MX0 + MX1) / 2 + 50, ENC - 60)], (170, 176, 180), 14)
    reloj_3am(F, MX1 - 110, ENC - 34, 0.3)
    # la puerta
    global _SX, _CARA
    sx = noise(t * 50) * 10 * sacude; _SX, _CARA = sx, cara
    F.rect(DX0 - 26, DY0 - 26, DX1 + 26, PISO, fill=(70, 62, 56))
    F.rect(DX0 + sx, DY0, DX1 + sx, PISO, fill=(200, 196, 186), outline=(120, 116, 108), w=6)
    F.rect(DX0 + 40 + sx, 1100, DX1 - 40 + sx, 1480, outline=(170, 166, 156), w=6)
    vidrio(F, t, sx, sil, toca, cel, cara)
    # manija (gira hacia abajo)
    a = math.radians(-8 + 48 * ease(manija))
    F.circle((HX + sx, HY), 26, fill=(190, 180, 150), outline=(110, 100, 80), w=4)
    F.line([(HX + sx, HY), (HX + sx + math.cos(a) * 90, HY + math.sin(a) * 90)], (200, 190, 160), 18)
    F.rect(HX - 14 + sx, HY + 60, HX + 14 + sx, HY + 90, fill=(120, 110, 90))                     # pestillo
    gl = [(((GX0 + GX1) / 2, (GY0 + GY1) / 2), 380, 0.75), (((MX0 + MX1) / 2, MY0 - 60), 260, 0.7 * luz), ((MX1 - 110, ENC - 34), 110, 0.6)]
    if cel > 0: gl.append(((GX0 + 120, 820), 140, 0.9 * cel))
    return gl

def vidrio(F, t, sx=0.0, sil=1.0, toca=0.0, cel=0.0, cara=0.0):
    """vidrio esmerilado: luz cálida del pasillo y, detrás, una silueta con melena (borrosa: capas de tono).
    toca: palma pegada al vidrio; cel: un celular encendido entre sus manos; cara: la cara pegada al vidrio (se ve nítida)"""
    x0, x1 = GX0 + sx, GX1 + sx
    F.rect(x0, GY0, x1, GY1, fill=_osc(PASILLO, 0.85))
    for k in range(10):                                                                             # textura esmerilada
        F.line([(x0, GY0 + 30 + k * 50), (x1, GY0 + 50 + k * 50)], _osc(PASILLO, 0.78), 6)
    if sil > 0:
        cx = (x0 + x1) / 2 - 18 * (toca > 0) + 6 * math.sin(t * 0.9)
        cy = 700 - 20 * ease(cara)
        for k, (ex, a) in enumerate(((1.35, 0.25), (1.15, 0.45), (1.0, 0.75))):                    # capas: borroso
            col = _mix(_osc(PASILLO, 0.85), (26, 18, 16), a * sil)
            F.ellipse((cx, cy + 150 * ex), 120 * ex, 70 * ex, fill=col)                              # hombros
            F.rect(cx - 112 * ex, cy + 160, cx + 112 * ex, GY1, fill=col)
            F.ellipse((cx, cy), 70 * ex, 84 * ex, fill=col)                                          # cabeza
            F.poly([(cx - 70 * ex, cy - 10), (cx - 92 * ex, cy + 210), (cx + 92 * ex, cy + 210), (cx + 70 * ex, cy - 10)], fill=col)   # melena
        if toca > 0:
            hx, hy = cx + 62, 590 + 10 * math.sin(t * 20) * (toca > 0.5)
            for k, (ex, a) in enumerate(((1.25, 0.3), (1.0, 0.7))):
                col = _mix(_osc(PASILLO, 0.85), (110, 70, 58), a * toca)                              # la palma pegada: más clara
                F.ellipse((hx, hy), 42 * ex, 52 * ex, fill=col)
                for d in range(4): F.line([(hx - 30 + d * 20, hy - 30), (hx - 36 + d * 22, hy - 100 * ex)], col, 18 * ex)
        if cel > 0:
            px, py = GX0 + 120 + sx, 830
            F.ellipse((px, py - 60), 90, 60, fill=_mix((26, 18, 16), (120, 150, 190), 0.5 * cel))   # la cara, iluminada desde abajo
            F.rect(px - 34, py - 18, px + 34, py + 40, fill=_mix((26, 18, 16), (210, 235, 255), cel))
        if cara > 0:
            r = 66 * (1 + 0.15 * ease(cara))
            cara_palida(F, (cx, cy - 6), r, abre=0.4 + 0.6 * cara)
    pc = (200, 196, 186)                                                                            # recorta lo que se sale del vidrio
    F.rect(DX0 + sx + 4, GY0 - 120, x0, GY1 + 60, fill=pc); F.rect(x1, GY0 - 120, DX1 + sx - 4, GY1 + 60, fill=pc)
    F.rect(x0, GY0 - 120, x1, GY0, fill=pc); F.rect(x0, GY1, x1, GY1 + 60, fill=pc)
    F.rect(x0, GY0, x1, GY1, outline=(120, 116, 108), w=8)

_SX, _CARA = 0.0, 0.0
def esmerila(img, F):
    """desenfoca lo que hay tras el vidrio esmerilado (menos cuanto más pega la cara)"""
    from PIL import ImageFilter
    a = F.P(GX0 + _SX + 8, GY0 + 8); b = F.P(GX1 + _SX - 8, GY1 - 8)
    box = [int(round(v / S)) for v in (a[0], a[1], b[0], b[1])]
    box = [max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3])]
    if box[2] - box[0] < 4 or box[3] - box[1] < 4: return img
    r = 10 * F.z * (1 - 0.8 * clamp(_CARA))
    img.paste(img.crop(box).filter(ImageFilter.GaussianBlur(r)), box[:2])
    return img

def tu_espalda(F, x=330, hip=1800, sc=2.3, jit=0.0, t=0.0):
    """tú, de espaldas en primer plano, con la toalla en los hombros"""
    p = add(QUIETO, jitter(t, jit, 3)) if jit else QUIETO
    J = de_espaldas(F, p, x, hip, sc)
    sx, sy = J["sh"]
    F.ellipse((sx, sy + 8 * sc), 60 * sc, 22 * sc, fill=(236, 236, 240))                            # toalla
    F.rect(sx - 26 * sc, sy + 8 * sc, sx - 6 * sc, sy + 90 * sc, fill=(226, 226, 232))
    return J

def movil_mano(F, t, msgs, vib=0.0, sub=None):
    F.line([(150, 1800), (370, 1320)], TU.shirt, 84); F.circle((430, 1250), 64, fill=PIELC)
    return chat_grupo(F, t, msgs, tr("Mamá"), sub=sub or tr("en línea"), privado=True, vib=vib)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 EL ESPEJO"), 200, 64, (255, 255, 255)), (tr("TE AVISA…"), 280, 64, (255, 255, 255)),
                             (tr("CRÉELE"), 420, 120, (255, 40, 50)), (tr("AL ESPEJO"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _toc(t, ts, d=0.12):
    return 1.0 if any(0 <= t - a < d for a in ts) else 0.0

# ---------- escenas ----------
def puerta(t, D, fi):
    """primer fotograma: el espejo empañado con NO ES MAMÁ chorreando y, al lado, la silueta tras el vidrio de la puerta, tocando"""
    k = ease(seg(t, 0, D))
    toc = _toc(t, (0.15, 0.45, 0.75, 2.3, 2.6))
    F = Frame(fondo(), dict(x=lerp(550, 530, k), y=lerp(880, 860, k), z=lerp(1.16, 1.24, k)))
    gl = bano_puerta(F, t, toca=1.0, sacude=toc)
    hl = seg(t, 3.4, 3.7)
    img = iluminar(esmerila(F.finish(), F), F, [], glows=gl + [((330, 780), 330, 0.5 * hl)], amb=0.3, warm=TUBO)
    return img, dict(grain=8, flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.04 + 0.1 * hl))

def letra(t, D, fi):
    """primer plano del espejo: las letras chorrean; la nota de Mamá, con la misma letra, se ilumina"""
    k = ease(seg(t, 0, D))
    nota = seg(t, 2.5, 2.9)
    F = Frame(fondo(), dict(x=lerp(330, 400, k), y=lerp(780, 860, k), z=lerp(1.6, 1.75, k)))
    gl = bano_puerta(F, t + 2, nota=nota)
    # el dedo que repasa la última letra
    p = seg(t, 0.2, 1.8)
    if 0 < p < 1:
        fx, fy = lerp(MX0 + 160, MX0 + 470, p), MY0 + 270 + 30 * math.sin(p * 9)
        F.line([(fx + 90, fy + 330), (fx + 6, fy + 20)], PIELC, 44); F.circle((fx, fy), 24, fill=PIELC)
        F.ellipse((fx + 110, fy + 360), 80, 100, fill=PIELC); F.line([(fx + 160, fy + 330), (fx + 150, fy + 260)], PIELC, 36)
    img = iluminar(esmerila(F.finish(), F), F, [], glows=gl + [((MX1 - 44, MY1 - 66), 150, 0.7 * nota)], amb=0.3, warm=TUBO)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.08 * nota))

def voz(t, D, fi):
    """primer plano de la puerta: la silueta pegada al vidrio, la palma golpea; habla con voz de Mamá"""
    k = ease(seg(t, 0, D))
    toc = _toc(t, (0.1, 0.35, 2.1, 2.35))
    F = Frame(fondo(), dict(x=lerp(870, 860, k), y=lerp(800, 760, k), z=lerp(1.6, 1.85, k)))
    gl = bano_puerta(F, t, toca=1.0, sacude=toc)
    img = iluminar(esmerila(F.finish(), F), F, [], glows=gl, amb=0.26, warm=TUBO)
    return img, dict(grain=9, tint=((255, 0, 30), 0.08), flash=((255, 255, 255), 0.25 * toc))

def celular(t, D, fi):
    """chat con Mamá: '¿estás en la puerta del baño?' y responde al instante 'sí, soy yo. ábreme'"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(880, 820, k), z=lerp(1.06, 1.18, k)))
    msgs = [dict(txt=tr("¿estás en la puerta\ndel baño?"), de=None, p=seg(t, 0.2, 0.45), tk=2),
            dict(txt=tr("sí, soy yo.\nábreme"), de="Mamá", p=seg(t, 1.8, 2.05))]
    c = movil_mano(F, t, msgs, vib=1.0 if 1.8 < t < 2.2 else 0.0)
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03))

def dudas(t, D, fi):
    """pantalla partida: a la izquierda el espejo (NO), a la derecha el celular (SÍ)"""
    a = Frame(fondo(), dict(x=330 + 270 / 1.45, y=820, z=1.45))
    bano_puerta(a, t + 4)
    A = iluminar(esmerila(a.finish(), a), a, [], glows=[((330, 760), 420, 0.8)], amb=0.32, warm=TUBO)
    b = Frame(fondo("m"), dict(x=540 - 270 / 1.0, y=900, z=1.0))
    c = chat_grupo(b, t, [dict(txt=tr("sí, soy yo.\nábreme"), de="Mamá")], tr("Mamá"), sub=tr("en línea"), privado=True)
    B = iluminar(b.finish(), b, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    img = A.copy(); img.paste(B.crop((540, 0, 1080, 1920)), (540, 0))
    p1 = ease_back(seg(t, 0.1, 0.35)); p2 = ease_back(seg(t, 1.6, 1.85))
    def ov(im):
        d = ImageDraw.Draw(im)
        d.rectangle((532, 0, 548, 1920), fill=(0, 0, 0))
        for p, x, l1, l2, col in ((p1, 270, tr("SU LETRA:"), tr("NO"), (255, 40, 50)), (p2, 810, tr("SU CELULAR:"), tr("SÍ"), (60, 220, 120))):
            if p <= 0: continue
            d.text((x, 300), l1, font=font(int(56 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
            d.text((x, 440), l2, font=font(int(170 * p) + 1), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
        return im
    return img, dict(grain=8, overlay=ov)

def vapor(t, D, fi):
    """el vaho baja por el espejo y, al cubrir el cristal, aparece otra línea con su letra: NI SU CELULAR (en rojo al final)"""
    k = ease(seg(t, 0, D))
    v = lerp(0.68, 1.0, ease(seg(t, 0.1, 2.6)))
    l2 = seg(t, 2.6, 4.9); r2 = seg(t, 4.9, 5.2)
    F = Frame(fondo(), dict(x=lerp(345, 345, k), y=lerp(800, 900, k), z=lerp(1.65, 1.8, k),
                            sx=noise(t * 40) * 6 * r2 * (1 - seg(t, 5.4, D))))
    gl = bano_puerta(F, t + 6, vaho=v, lineas2=l2, rojo2=r2)
    img = iluminar(esmerila(F.finish(), F), F, [], glows=gl + [((330, 1000), 300, 0.4 * l2)], amb=0.3, warm=TUBO)
    return img, dict(grain=9, tint=((255, 0, 30), 0.04 + 0.16 * r2), flash=((255, 255, 255), 0.4 * max(0, 1 - abs(t - 4.95) / 0.15)))

def sombra(t, D, fi):
    """la puerta: la silueta, con la cabeza gacha, escribe en un celular (luz azul tras el vidrio); tu celular: 'escribiendo…'"""
    k = ease(seg(t, 0, D))
    cel = seg(t, 0.6, 1.2) * (0.85 + 0.15 * math.sin(t * 11))
    z2 = ease(seg(t, 4.1, 4.4))
    F = Frame(fondo(), dict(x=lerp(820, 830, k), y=lerp(860, 800, k + 0.3 * z2), z=lerp(1.35, 1.6, k) + 0.25 * z2))
    gl = bano_puerta(F, t, vaho=1.0, lineas2=1.0, rojo2=1.0, cel=cel)
    img = iluminar(esmerila(F.finish(), F), F, [], glows=gl, amb=0.24, warm=TUBO)
    def ov(im):
        p = ease_back(seg(t, 1.6, 1.9))
        if p <= 0: return im
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((70, 1080 - 70 * p, 520, 1080 + 70 * p), 24, fill=(20, 24, 32), outline=(90, 96, 110), width=4)
        if p > 0.9:
            d.text((110, 1050), tr("Mamá"), font=font(36), fill=(240, 242, 250), anchor="lm")
            dots = "." * (1 + int(t * 3) % 3)
            d.text((110, 1105), tr("escribiendo") + dots, font=font(32), fill=(120, 230, 150), anchor="lm")
        return im
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.05 + 0.1 * z2), flash=((150, 200, 255), 0.3 * max(0, 1 - abs(t - 4.2) / 0.15)))

def manija(t, D, fi):
    """'ya leí el espejo' en rojo… corte a la puerta: la manija baja sola y la cara se pega al vidrio"""
    if t < 2.25:
        k = ease(seg(t, 0, 2.25))
        F = Frame(fondo("m"), dict(x=540, y=lerp(860, 820, k), z=lerp(1.12, 1.22, k)))
        msgs = [dict(txt=tr("sí, soy yo.\nábreme"), de="Mamá"),
                dict(txt=tr("ya leí el espejo"), de="Mamá", p=seg(t, 0.15, 0.4), rojo=True)]
        c = movil_mano(F, t, msgs, vib=1.0 if t < 0.5 else 0.0)
        img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
        return img, dict(grain=9, tint=((255, 0, 30), 0.12 * seg(t, 0.3, 0.8)))
    tl = t - 2.25
    gira = seg(tl, 1.9, 2.4)
    cara = seg(tl, 1.95, 2.15)
    k = ease(seg(tl, 0, D - 2.25))
    F = Frame(fondo(), dict(x=lerp(820, 840, k), y=lerp(900, 840, k), z=lerp(1.4, 1.7, k) + 0.2 * cara,
                            sx=noise(t * 40) * 12 * cara * (1 - seg(tl, 2.6, 3.0))))
    gl = bano_puerta(F, t, vaho=1.0, lineas2=1.0, rojo2=1.0, sil=1.0, cara=cara, manija=gira, sacude=0.3 * gira)
    img = iluminar(esmerila(F.finish(), F), F, [], glows=gl, amb=0.22, warm=TUBO)
    return img, dict(grain=11, tint=((255, 0, 30), 0.08 + 0.18 * cara), flash=((255, 255, 255), 0.6 * max(0, 1 - abs(tl - 2.0) / 0.15)),
                     glitch=0.35 if 0 < tl - 2.0 < 0.3 and fi % 2 else 0.0)

def final(t, D, fi):
    """el baño entero: el espejo con las dos frases, la manija abajo y la cara tras el vidrio. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo(), dict(x=lerp(800, 560, k), y=lerp(840, 980, k), z=lerp(1.5, 1.0, k)))
    gl = bano_puerta(F, t, vaho=1.0, lineas2=1.0, rojo2=1.0, cara=1.0, manija=1.0, luz=0.6 + 0.4 * (math.sin(t * 13) > -0.6))
    img = iluminar(esmerila(F.finish(), F), F, [], glows=gl, amb=0.24, warm=TUBO)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(puerta=puerta, letra=letra, voz=voz, celular=celular, dudas=dudas, vapor=vapor, sombra=sombra, manija=manija, final=final)
PAUSA = dict(puerta=0.3, letra=0.3, voz=0.3, celular=0.3, dudas=0.3, vapor=0.4, sombra=0.3, manija=0.5, final=1.6)
