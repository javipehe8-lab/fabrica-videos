"""Si oyes esto a las 3AM — 33: "El apagón". A las tres se va la luz solo en tu casa; toda la calle sigue iluminada.
Tu vecino de enfrente te manda audios: "¿Por qué solo tu casa tiene luz?", "¿Quién está contigo en la ventana?".
Él te mira desde su ventana… pero mira detrás de ti. En el reflejo del cristal, sobre tu hombro, una cara te sonríe.
Piezas nuevas reutilizables: enfrente (fila de casas al otro lado de la calle, todas con luz, farolas y el vecino en la
ventana grande de la casa del centro), ventana_pov (tu ventana por dentro con la calle detrás, luz del cuarto on/off),
cuarto_lado (tu cuarto a oscuras de lado, tú en la ventana y algo detrás), reflejo (lo que refleja el cristal a oscuras:
tú y, sobre tu hombro, una cara pálida con sonrisa) y nota_voz (pantalla de audio de WhatsApp con avatar)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, reloj_3am
from escenas3am3 import PISO
from escenas3am10 import cara_sonrisa
from escenas3am24 import _movil, ojos_ir

ROJO = (255, 40, 40)
CALIDA = (255, 200, 130)
PANTALLA = (150, 200, 255)
VECI = Fig(shirt=(70, 100, 150), limb=(226, 214, 200), scale=1.0)           # el vecino: pijama azul
COSA = Fig(shirt=(10, 10, 14), limb=(18, 18, 24), scale=1.45)               # lo que está detrás de ti: alto y negro
WX0, WY0, WX1, WY1 = 600, 360, 1020, 1000                                    # tu ventana (cuarto de lado)
VX0, VY0, VX1, VY1 = 90, 250, 990, 1170                                      # tu ventana (primera persona)
_BG = {}
def fondo(k="n"):
    if k not in _BG:
        _BG[k] = {"n": gradient((14, 16, 30), (6, 6, 12)), "k": gradient((0, 0, 0), (0, 0, 0))}[k]
    return _BG[k]

def _c(col, k):
    return tuple(int(v * k) for v in col)

# ---------- piezas ----------
def vecino_fig(F, t, x, y, sc=1.0, modo="movil", mira=0.0):
    """el vecino de pie: con el celular delante de la cara (movil) o señalando hacia ti, asustado (senala)"""
    if modo == "senala":
        p = pose(body=-4, head=-8, a1u=128 + 6 * math.sin(t * 9), a1l=4, a2u=60, a2l=80, l1u=4, l1l=-2, l2u=-4, l2l=-2)
    else:
        p = pose(body=0, head=6, a1u=60, a1l=80, a2u=-10, a2l=4, l1u=4, l1l=-2, l2u=-4, l2l=-2)
    old = VECI.scale; VECI.scale = sc
    J = VECI.draw(F, add(p, jitter(t, 0.6, 5)), x, y, f=-1, face="scared", t=t, snap=False)
    VECI.scale = old
    hx, hy = J["head"]; r = L["head"] * sc
    F.d.chord([*F.P(hx - r * 1.02, hy - r * 1.1), *F.P(hx + r * 1.02, hy + r * 0.1)], 180, 360, fill=(70, 50, 36))   # pelo
    if modo == "movil":
        mx, my = J["a1h"]
        F.rect(mx - 9 * sc, my - 22 * sc, mx + 9 * sc, my + 6 * sc, fill=(16, 16, 20))
        F.rect(mx - 6 * sc, my - 19 * sc, mx + 6 * sc, my + 3 * sc, fill=PANTALLA)
    return J

def casa(F, hx, base, s, luz=1.0, var=0, grande=False):
    """una casa de dos plantas al otro lado de la calle; devuelve los centros de sus ventanas encendidas"""
    w, h = 200 * s, 560 * s
    pared = ((58, 50, 60), (50, 54, 66), (62, 54, 48), (46, 50, 58))[var % 4]
    F.rect(hx - w, base - h, hx + w, base, fill=pared)
    F.poly([(hx - w - 30 * s, base - h), (hx, base - h - 200 * s), (hx + w + 30 * s, base - h)], fill=(34, 26, 30))
    F.rect(hx - 40 * s, base - 200 * s, hx + 40 * s, base, fill=(30, 22, 20))                                        # puerta
    vs = []
    tonos = ((255, 208, 140), (255, 190, 110), (250, 220, 170), (255, 200, 150))
    filas = [(base - 300 * s, base - 160 * s)] + ([] if grande else [(base - 500 * s, base - 360 * s)])
    for (y0, y1) in filas:
        for xx in (hx - 130 * s, hx + 70 * s):
            col = _c(tonos[(var + int(xx)) % 4], 0.35 + 0.65 * luz)
            F.rect(xx, y0, xx + 60 * s, y1, fill=col, outline=(30, 26, 30), w=6 * s)
            F.line([(xx + 30 * s, y0), (xx + 30 * s, y1)], (30, 26, 30), 4 * s)
            vs.append((xx + 30 * s, (y0 + y1) / 2))
    return vs

def enfrente(F, t, cx=540, base=1250, s=1.0, quien=1.0, modo="movil", luz=1.0):
    """la calle de enfrente: todas las casas con luz, farolas, y en la casa del centro la ventana grande con el vecino"""
    F.rect(cx - 3000 * s, base - 3000 * s, cx + 3000 * s, base, fill=(14, 16, 32))                                 # cielo
    F.circle((cx + 520 * s, base - 1000 * s), 46 * s, fill=(200, 210, 240))
    F.rect(cx - 3000 * s, base, cx + 3000 * s, base + 3000 * s, fill=(30, 30, 38))                                 # calle
    F.rect(cx - 3000 * s, base, cx + 3000 * s, base + 30 * s, fill=(70, 70, 80))                                   # acera
    glows = []
    for k in (-3, -2, -1, 1, 2, 3):
        glows += [(v, 60 * s, 0.8) for v in casa(F, cx + k * 460 * s, base, s, luz, var=k + 3)]
    # casa del centro (la del vecino): ventana grande arriba
    vs = casa(F, cx, base, s, luz, var=1, grande=True)
    glows += [(v, 60 * s, 0.8) for v in vs]
    x0, y0, x1, y1 = cx - 130 * s, base - 520 * s, cx + 130 * s, base - 330 * s
    F.rect(x0, y0, x1, y1, fill=_c((190, 140, 90), 0.4 + 0.6 * luz))
    F.circle((cx, y0 + 22 * s), 10 * s, fill=(255, 240, 200))
    if quien > 0:
        vecino_fig(F, t, cx + 20 * s, y1 + 60 * s, sc=1.25 * s, modo=modo)
    pared = (50, 54, 66)
    F.rect(x0 - 70 * s, y1, x1 + 70 * s, base - 320 * s + 20 * s, fill=pared)                                        # recorte bajo la ventana
    F.rect(cx - 200 * s, y1, cx + 200 * s, base - 300 * s - 6 * s, fill=pared)
    F.rect(x0, y0, x1, y1, outline=(40, 34, 36), w=10 * s)
    F.rect(x0 - 16 * s, y1, x1 + 16 * s, y1 + 16 * s, fill=(80, 76, 80))
    glows.append(((cx, (y0 + y1) / 2), 200 * s, 0.9))
    for k in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):                                                                     # farolas
        fx = cx + k * 460 * s
        F.line([(fx, base + 60 * s), (fx, base - 640 * s)], (24, 24, 30), 12 * s)
        F.line([(fx, base - 640 * s), (fx + 50 * s, base - 660 * s)], (24, 24, 30), 10 * s)
        F.ellipse((fx + 56 * s, base - 650 * s), 26 * s, 12 * s, fill=(255, 236, 190))
        glows.append(((fx + 56 * s, base - 600 * s), 260 * s, 0.6))
    return glows

def ventana_pov(F, t, luz_cuarto=0.0, reloj=True, quien=1.0, modo="movil", cx=540):
    """tu ventana por dentro, en primera persona: la calle iluminada detrás y tu cuarto (luz on/off)"""
    glows = enfrente(F, t, cx=cx, base=1180, s=1.0, quien=quien, modo=modo)
    col = _c((70, 64, 58), 0.4 + 0.6 * luz_cuarto) if luz_cuarto > 0 else (16, 16, 26)
    F.rect(-900, -400, 2000, VY0, fill=col); F.rect(-900, VY1, 2000, 2600, fill=col)
    F.rect(-900, -400, VX0, 2600, fill=col); F.rect(VX1, -400, 2000, 2600, fill=col)
    F.rect(VX0 - 24, VY0 - 24, VX1 + 24, VY1 + 24, outline=(70, 66, 76), w=24)
    F.rect(VX0 - 70, VY1 + 20, VX1 + 70, VY1 + 60, fill=(90, 80, 72))
    if reloj: reloj_3am(F, 540, VY1 - 10, 0.55, on=luz_cuarto > 0)
    return glows

def cuarto_lado(F, t, cosa=0.0, cara=0.0, abre=0.0, tu_face="scared", movil=1.0):
    """tu cuarto a oscuras de lado: la ventana con la calle encendida, tú pegado al cristal con el celular
    y, detrás, algo alto (cosa: 0 = invisible en lo negro, 1 = se ve; cara: su sonrisa)"""
    glows = enfrente(F, t, cx=810, base=980, s=0.34, quien=1.0, modo="movil")
    col = (22, 24, 38)
    F.rect(-900, -400, 2000, WY0, fill=col); F.rect(-900, WY1, 2000, PISO, fill=col)
    F.rect(-900, WY0, WX0, WY1, fill=col); F.rect(WX1, WY0, 2000, WY1, fill=col)
    F.rect(-900, PISO, 2000, 3000, fill=(12, 12, 20)); F.line([(-900, PISO), (2000, PISO)], (40, 42, 60), 6)
    F.rect(WX0 - 18, WY0 - 18, WX1 + 18, WY1 + 18, outline=(64, 60, 70), w=18)
    F.line([((WX0 + WX1) / 2, WY0), ((WX0 + WX1) / 2, WY1)], (64, 60, 70), 12)
    F.rect(WX0 - 50, WY1 + 10, WX1 + 50, WY1 + 44, fill=(80, 72, 66))
    reloj_3am(F, WX0 + 40, WY1 - 4, 0.2, on=False)
    F.rect(-500, PISO - 190, 160, PISO - 120, fill=(70, 80, 110)); F.rect(-500, PISO - 120, 160, PISO, fill=(56, 44, 36))   # cama
    CJ = None
    if cosa > 0:
        p = pose(body=10 * cara, head=18 * cara, a1u=20 + 40 * cara, a1l=30, a2u=10, a2l=10, l1u=4, l1l=-2, l2u=-4, l2l=-2)
        old = COSA.limb; COSA.limb = _c((18, 18, 24), 1.0)
        CJ = COSA.draw(F, add(p, jitter(t, 0.3, 7)), 360 + 60 * cara, PISO, f=1, face="none" if cara < 0.5 else "closed", t=t, stretch=1.15)
        COSA.limb = old
        hx, hy = CJ["head"]; r = L["head"] * 1.45
        if cara > 0.05:
            cara_sonrisa(F, (hx, hy), r, abre=abre, sonrisa=cara, t=t)
        else:
            F.circle((hx, hy), r * 1.05, fill=(12, 12, 16))
    TJ = TU.draw(F, add(pose(body=2, head=4, a1u=60, a1l=78, a2u=-10, a2l=4, l1u=4, l1l=-2, l2u=-4, l2l=-2), jitter(t, 0.8, 2)),
                 560, PISO, f=1, face=tu_face, t=t)
    mx, my = TJ["a1h"]
    if movil > 0:
        F.rect(mx - 12, my - 28, mx + 12, my + 6, fill=(16, 16, 20)); F.rect(mx - 9, my - 25, mx + 9, my + 3, fill=_c(PANTALLA, movil))
    glows += [((mx, my), 200, 0.8 * movil), (((WX0 + WX1) / 2, 700), 300, 0.5)]
    return glows, TJ, CJ

def reflejo_capa(cam, t, cosa=0.0, abre=0.0, mira=0.0):
    """lo que refleja el cristal a oscuras (sobre negro): tu cara de frente, asustada, y sobre tu hombro la otra cara"""
    F = Frame(fondo("k"), cam)
    if cosa > 0:
        F.ellipse((700, 980), 230, 420, fill=_c((20, 20, 26), 1))                                                     # hombros de la cosa
        cara_sonrisa(F, (690 + 4 * noise(t * 2, 3), 470), 150, abre=abre, sonrisa=min(1.0, 0.5 + cosa), t=t)
    F.ellipse((300, 1260), 280, 190, fill=(40, 70, 56))                                                              # tus hombros
    F.circle((300, 920), 170, fill=(150, 146, 140))                                                                    # tu cara de frente, en penumbra
    F.d.chord([*F.P(126, 740), *F.P(474, 980)], 180, 360, fill=(30, 24, 20))                                           # pelo
    for dx in (-58, 58):
        F.circle((300 + dx, 912), 28, fill=(210, 210, 210)); F.circle((300 + dx + 8 * mira, 914), 10, fill=(10, 10, 12))
    F.ellipse((300, 1000), 26, 36, fill=(30, 12, 14))                                                                  # boca abierta
    F.rect(200, 1080, 280, 1200, fill=(16, 16, 20)); F.rect(210, 1090, 270, 1190, fill=PANTALLA)                    # el celular
    return F.finish()

def con_reflejo(img, F, refl, a_tu=0.3, a_cosa=0.0):
    """suma el reflejo sobre el cristal de la ventana (primera persona)"""
    x0, y0 = F.P(VX0, VY0); x1, y1 = F.P(VX1, VY1)
    m = np.zeros((H, W), np.float32)
    m[max(0, int(y0 / S)):max(0, int(y1 / S)), max(0, int(x0 / S)):max(0, int(x1 / S))] = 1
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32)[..., None] / 255
    r = np.asarray(refl.resize((W, H)), np.float32)
    xx = np.arange(W, dtype=np.float32)[None, :, None]
    lado = np.clip((xx - W * 0.45) / (W * 0.14), 0, 1)                                                                  # mezcla suave entre zonas
    al = a_tu * (1 - lado) + max(a_tu, a_cosa) * lado
    a = np.asarray(img, np.float32) * (1 - 0.35 * m * (r > 8)) + r * al * m * np.array((0.9, 0.95, 1.1), np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def nota_voz(t, nombre, hora, h0, h1, rojo=0.0):
    """pantalla de audio del vecino sobre tu ventana desenfocada; la onda se mueve mientras habla (h0-h1)"""
    Fb = Frame(fondo("n"), dict(x=540, y=760, z=1.0))
    gl = ventana_pov(Fb, t, luz_cuarto=0.0, reloj=False)
    bg = iluminar(Fb.finish(), Fb, [], glows=gl, amb=0.25, warm=CALIDA).filter(ImageFilter.GaussianBlur(10))
    a = np.asarray(bg, np.float32) * (0.5 - 0.15 * rojo); a[..., 0] += 40 * rojo
    bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W * S, H * S))
    F = Frame(bg, dict())
    cx, cy = _movil(F, t, vib=0.0, mano=False)
    F.rect(cx - 226, cy - 414, cx + 226, cy + 414, fill=(14, 20, 24))
    F.text((cx - 150, cy - 385), hora, 34, ROJO)
    ay = cy - 200
    F.circle((cx, ay), 112, fill=(60, 80, 110))                                                                        # avatar del vecino
    F.circle((cx, ay + 14), 62, fill=(226, 214, 200))
    F.d.chord([*F.P(cx - 66, ay - 50), *F.P(cx + 66, ay + 30)], 180, 360, fill=(70, 50, 36))
    for s_ in (-1, 1): F.circle((cx + s_ * 22, ay + 14), 7, fill=(30, 30, 34))
    F.ellipse((cx, ay + 46), 12, 9, fill=(70, 30, 30))
    F.text((cx, cy - 20), nombre, 52, (250, 250, 255))
    F.text((cx, cy + 46), tr("Nota de voz"), 32, (160, 166, 186))
    habla = 1.0 if h0 < t < h1 else 0.0
    for i in range(18):
        bx = cx - 190 + i * 22
        hgt = 10 + habla * (18 + 46 * abs(noise(t * 7 + i * 0.7, i)))
        F.rect(bx, cy + 190 - hgt, bx + 12, cy + 190 + hgt, fill=(80, 210, 140) if habla else (90, 96, 116))
    prog = seg(t, h0, h1)
    F.line([(cx - 190, cy + 300), (cx + 190, cy + 300)], (70, 72, 86), 8)
    F.line([(cx - 190, cy + 300), (cx - 190 + 380 * prog, cy + 300)], (80, 210, 140), 8)
    return F.finish()

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 SOLO SE"), 200, 64, (255, 255, 255)), (tr("APAGA TU CASA…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE ASOMES"), 420, 116, (255, 40, 50)), (tr("A LA VENTANA"), 545, 116, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def apagon(t, D, fi):
    """primer fotograma: tu ventana con la luz del cuarto parpadeando y el 3:00 rojo; clic: tu casa a oscuras,
    la calle sigue encendida"""
    off = 1.55
    luz = 0.0 if t >= off else (0.55 + 0.45 * (noise(t * 9, 2) > -0.6))
    k = ease(seg(t, 0, D))
    F = Frame(fondo("n"), dict(x=540, y=lerp(800, 760, k), z=lerp(1.12, 1.0, k)))
    gl = ventana_pov(F, t, luz_cuarto=luz, reloj=True)
    if luz > 0: gl = gl + [((540, VY1 - 10), 160, 0.9), ((540, 1500), 900, 0.5 * luz)]
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.15 + 0.4 * luz, warm=CALIDA)
    hit = max(0, 1 - abs(t - off) / 0.25)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.1 * hit), glitch=0.3 if 0 < t - off < 0.15 else 0.0)

def calle(t, D, fi):
    """te asomas: la cámara recorre la calle de enfrente, toda encendida; al final se aleja: tu cuarto, negro"""
    k = ease(seg(t, 0, D * 0.7)); k2 = ease(seg(t, D * 0.68, D))
    F = Frame(fondo("n"), dict(x=lerp(-200, 540, k), y=lerp(780, 760, k2), z=lerp(1.6, 0.92, k2)))
    gl = ventana_pov(F, t, luz_cuarto=0.0, reloj=True)
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.2, warm=CALIDA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.08 * k2))

def audio(t, D, fi):
    img = nota_voz(t, tr("Vecino de enfrente"), "3:01", 2.65, 4.95, rojo=0.6 * seg(t, 4.2, 4.9))
    return img, dict(grain=7)

def oscuras(t, D, fi):
    """tu cuarto de lado, negro: tú, pegado al cristal con el celular; enfrente todo brilla. Detrás de ti, en lo negro,
    algo alto que casi no se ve"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("n"), dict(x=lerp(640, 600, k), y=lerp(880, 860, k), z=lerp(1.25, 1.5, k)))
    gl, TJ, CJ = cuarto_lado(F, t, cosa=1.0, cara=0.0)
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.1, warm=PANTALLA)
    return img, dict(grain=10, tint=((255, 0, 30), 0.05))

def senala(t, D, fi):
    """zoom a su ventana: el vecino con el celular… levanta el brazo y señala, aterrado, a un lado de ti"""
    k = ease(seg(t, 0, D * 0.5))
    modo = "senala" if t > D * 0.42 else "movil"
    cxv, cyv = 540, 1180 - 425
    F = Frame(fondo("n"), dict(x=cxv, y=lerp(760, cyv + 20, k), z=lerp(1.0, 3.2, k) + 0.25 * seg(t, D * 0.7, D)))
    gl = ventana_pov(F, t, luz_cuarto=0.0, reloj=True, modo=modo)
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.24, warm=CALIDA)
    hit = max(0, 1 - abs(t - D * 0.44) / 0.2)
    return img, dict(grain=10, tint=((255, 0, 30), 0.06 + 0.12 * hit), flash=((255, 255, 255), 0.15 * hit))

def audio2(t, D, fi):
    img = nota_voz(t, tr("Vecino de enfrente"), "3:02", 1.35, 3.45, rojo=0.3 + 0.5 * seg(t, 1.4, 3.4))
    return img, dict(grain=8, glitch=0.2 if 1.4 < t < 3.4 and fi % 7 == 0 else 0.0)

def reflejo(t, D, fi):
    """tu ventana de cerca: en el cristal negro, tu reflejo con el celular. Al final, sobre tu hombro, algo pálido"""
    k = ease(seg(t, 0, D))
    cam = dict(x=lerp(540, 560, k), y=lerp(760, 720, k), z=lerp(1.05, 1.3, k))
    F = Frame(fondo("n"), cam)
    gl = ventana_pov(F, t, luz_cuarto=0.0, reloj=True, quien=1.0, modo="senala")
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.12, warm=CALIDA)
    a_c = 0.18 * seg(t, D * 0.7, D)
    img = con_reflejo(img, F, reflejo_capa(cam, t, cosa=1.0 if a_c > 0 else 0.0, mira=1.0), a_tu=0.3, a_cosa=a_c)
    return img, dict(grain=10, tint=((255, 0, 30), 0.04))

def cara(t, D, fi):
    """la cara aparece entera en el reflejo, sobre tu hombro, sonriendo; la cámara se le acerca"""
    rev = 1.7
    k = ease(seg(t, rev, D))
    cam = dict(x=lerp(560, 660, k), y=lerp(720, 560, k), z=lerp(1.3, 2.3, k))
    F = Frame(fondo("n"), cam)
    gl = ventana_pov(F, t, luz_cuarto=0.0, reloj=True, quien=1.0, modo="senala")
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.1, warm=CALIDA)
    a_c = lerp(0.18, 0.85, ease(seg(t, rev, rev + 0.2)))
    img = con_reflejo(img, F, reflejo_capa(cam, t, cosa=1.0, abre=0.3 * seg(t, 3.0, D), mira=1.0), a_tu=0.3, a_cosa=a_c)
    hit = max(0, 1 - abs(t - rev - 0.05) / 0.25)
    return img, dict(grain=11, tint=((255, 0, 30), 0.08 + 0.18 * hit), flash=((255, 255, 255), 0.35 * hit),
                     glitch=0.35 if 0 < t - rev < 0.2 else 0.0)

def final(t, D, fi):
    """tu cuarto de lado: tú en la ventana y, detrás, la cosa alta inclinada sobre tu hombro, sonriendo. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo("n"), dict(x=lerp(560, 600, k), y=lerp(780, 860, k), z=lerp(2.0, 1.35, k)))
    gl, TJ, CJ = cuarto_lado(F, t, cosa=1.0, cara=1.0, abre=0.2)
    gl = gl + [(CJ["head"], 160, 0.6)]
    img = iluminar(F.finish(), F, [], glows=gl, amb=0.12, warm=PANTALLA)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(apagon=apagon, calle=calle, audio=audio, oscuras=oscuras, senala=senala, audio2=audio2, reflejo=reflejo,
                 cara=cara, final=final)
PAUSA = dict(apagon=0.2, calle=0.2, audio=0.3, oscuras=0.3, senala=0.3, audio2=0.3, reflejo=0.3, cara=0.6, final=1.7)
