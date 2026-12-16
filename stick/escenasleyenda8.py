"""LEYENDAS 8 — La Siguanaba (El Salvador; el encuentro, en un río de las afueras de San Salvador en 2015).
Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guionleyenda8")

SX, SZ = POS_SIGUANABA                      # la Siguanaba, lavando en las piedras de la orilla
YAW_S = -math.pi / 2                        # de espaldas al camino (mira al río, hacia -x)
TXX, TXZ = 4.6, -3.6                        # el taxi, parado en el camino de tierra
NX, NZ = 2.7, -4.6                          # Nelson, de pie junto al taxi
_dv = np.array([SX - NX, SZ - NZ]); _dv /= np.linalg.norm(_dv)
YAW_N = math.atan2(_dv[0], _dv[1])          # Nelson mirando hacia ella
YAW_T = math.atan2(SX - TXX, SZ - TXZ)      # el taxi con los faros hacia ella
GIRA_MAX = math.pi * 0.86                   # la cabeza se voltea por encima del hombro hasta mirar a Nelson

def mundo(**kw):
    esc = escena(niebla=((12, 18, 28), 8.0, 50.0), amb=0.14)
    L = rio_noche(esc, **kw)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def frente(c, yaw, dist, dx=0.0, dy=0.0):
    """punto delante de una cara que mira hacia yaw"""
    return (c[0] + math.sin(yaw) * dist + math.cos(yaw) * dx, c[1] + dy, c[2] + math.cos(yaw) * dist - math.sin(yaw) * dx)

def luz_cara(c, yaw, col=(236, 236, 255), fuerza=1.0, alc=2.6):
    """luz fuerte casi frontal: la cara más clara que el fondo (regla del 10/12)"""
    return Luz(frente(c, yaw, 0.9, dx=0.2, dy=0.2), col, alc, fuerza=fuerza)

def nelson(esc, p=None, x=NX, z=NZ, yaw=YAW_N, **kw):
    return pescador(esc, p or STAND, x, z, yaw=yaw, y=0.1, camisa=(206, 206, 196), pantalon=(44, 46, 56), piel=(160, 116, 86), gorra_=False, **kw)

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: de espaldas, el pelo largo y el vestido azul de la esposa; la cabeza volteada por encima del hombro: cara de yegua"""
    k = ease(min(1, t / D))
    esc, L = mundo()
    L = L + taxi(esc, TXX, TXZ, yaw=YAW_T)
    g = GIRA_MAX
    c, _ = criatura_siguanaba(esc, SX, SZ, yaw=YAW_S, t=t, gira=g, boca=ease(seg(t, D * 0.5, D * 0.85)) * 0.8, ojos=0.85 + 0.15 * math.sin(t * 6))
    yc = YAW_S + g
    o = frente(c, yc, lerp(1.55, 1.35, k), dx=0.35 + 0.02 * math.sin(t * 1.1), dy=-0.12)
    cam = Camara(ojo=o, mira=(c[0], c[1] - 0.2, c[2]), fov=44, roll=0.012 * math.sin(t * 0.8))
    L = L + [luz_cara(c, yc, fuerza=0.75), Luz((c[0] - 0.6, c[1] + 0.7, c[2] - 0.6), (140, 170, 230), 2.4, fuerza=0.5)]
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    def rot(im):
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=300, t=t, col_regla=(255, 60, 60))
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.04))

def taxi_(t, D, fi):
    """el taxi llega por el camino de tierra junto al río; en la orilla, una mujer de azul, de espaldas"""
    k = ease(seg(t, 0, D))
    esc, L = mundo()
    tz = lerp(-14.0, -6.0, k)
    L = L + taxi(esc, 4.4, tz, yaw=0.0)
    criatura_siguanaba(esc, SX, SZ, yaw=YAW_S, t=t, gira=0.0)
    cam = Camara(ojo=(lerp(7.0, 6.4, k), 1.7, 1.5), mira=(lerp(1.0, 0.2, k), 1.0, -8.0), fov=54)
    L = L + [Luz((SX + 1.2, 2.0, SZ + 0.5), (190, 210, 255), 3.0, fuerza=0.8)]
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.25, 0.65))
        if p > 0:
            fs = int(100 * p) + 1
            tw = d.textlength(tr("SAN SALVADOR"), font=font(fs))
            bw = int(110 * p) + 1
            x0 = W / 2 - (tw + 24 + bw) / 2
            d.text((x0, 330), tr("SAN SALVADOR"), font=font(fs), fill=(255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
            bandera(img, "SV", x0 + tw + 24, 330 - bw // 3, bw, ondea=1.0, t=t)
            d.text((W / 2, 435), tr("EL SALVADOR · 2015"), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def rio(t, D, fi):
    """por encima del hombro de Nelson: ella lava en las piedras, de espaldas, a la luz de los faros"""
    k = ease(seg(t, 0, D))
    esc, L = mundo()
    L = L + taxi(esc, TXX, TXZ, yaw=YAW_T)
    nelson(esc, dict(STAND, a1u=10, a2u=-10), cara="neutral")
    criatura_siguanaba(esc, SX, SZ, yaw=YAW_S, t=t, gira=0.0, paso=None)
    perp = np.array([_dv[1], -_dv[0]])
    o = (NX - _dv[0] * lerp(1.5, 1.05, k) + perp[0] * 0.45, 1.85, NZ - _dv[1] * lerp(1.5, 1.05, k) + perp[1] * 0.45)
    cam = Camara(ojo=o, mira=(SX, 1.2, SZ), fov=lerp(50, 40, k))
    L = L + [Luz((SX + 1.4, 1.8, SZ + 0.4), (200, 214, 255), 3.2, fuerza=0.5)]
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    return img, dict(grain=8)

def celular(t, D, fi):
    """Nelson saca el celular: un mensaje de su esposa, desde casa"""
    k = ease(seg(t, 0, D))
    esc, L = mundo()
    L = L + taxi(esc, TXX, TXZ, yaw=YAW_T)
    cab = nelson(esc, dict(STAND, a1u=60, a1l=80, a2u=-10), cara="scared" if t > D * 0.55 else "neutral")
    criatura_siguanaba(esc, SX, SZ, yaw=YAW_S, t=t, gira=0.0)
    h = tuple((cab @ np.array([0, 0, 0, 1.0]))[:3])
    o = frente(h, YAW_N, lerp(1.5, 1.25, k), dx=0.1, dy=-0.1)
    m = frente(h, YAW_N, 0.0, dx=-0.28, dy=-0.12)
    cam = Camara(ojo=o, mira=m, fov=46)
    L = L + [Luz(frente(h, YAW_N, 0.4, dy=-0.35), (170, 200, 255), 1.6, fuerza=0.45)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    p = seg(t, D * 0.1, D * 0.7)
    return img, dict(grain=8, overlay=lambda im: celular_sms(im, "Mi esposa", ["Ya me dormí", "¿A qué hora vienes?"], p=p, t=t,
                                                             cx=300, cy=900, hora="2:07 a. m.", vib=1.0 if t < D * 0.25 else 0.0))

def llama(t, D, fi):
    c1 = D * 0.45
    if t < c1:                                                    # Nelson la llama; la cabeza empieza a voltearse… sin que el cuerpo se mueva
        k = ease(seg(t, 0, c1))
        esc, L = mundo()
        L = L + taxi(esc, TXX, TXZ, yaw=YAW_T)
        g = GIRA_MAX * 0.55 * ease(seg(t, c1 * 0.4, c1))
        c, _ = criatura_siguanaba(esc, SX, SZ, yaw=YAW_S, t=t, gira=g)
        o = (SX + 1.5 - 0.3 * k, 1.75, SZ + 0.7 - 0.2 * k)
        cam = Camara(ojo=o, mira=(SX, 1.45, SZ), fov=42)
        L = L + [Luz((SX + 1.0, 2.0, SZ + 0.6), (210, 220, 255), 3.0, fuerza=0.9)]
        img = fin(esc.render(cam, L), esc, cam, 1.35)
        return img, dict(grain=9, overlay=lambda im: grito_nombre(im, "¡MARTA!", seg(t, 0.1, c1 * 0.6), t, y=420))
    k = ease(seg(t, c1, D * 0.9))                                  # primer plano: la cara de yegua abre la boca
    esc, L = mundo()
    c, _ = criatura_siguanaba(esc, SX, SZ, yaw=YAW_S, t=t, gira=GIRA_MAX, boca=ease(seg(t, c1 + 0.3, D * 0.8)), ojos=1.0)
    yc = YAW_S + GIRA_MAX
    o = frente(c, yc, lerp(1.35, 1.0, k), dx=0.03 * math.sin(t * 20), dy=-0.05)
    cam = Camara(ojo=o, mira=(c[0], c[1] - 0.22, c[2]), fov=48, roll=0.02 * math.sin(t * 9))
    L = L + [luz_cara(c, yc, fuerza=0.8), Luz(frente(c, yc, 0.6, dy=-0.5), (255, 60, 60), 2.0, fuerza=0.45 * k)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.12 * k), flash=((255, 255, 255), 0.45) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

def giro(t, D, fi):
    """en casa: su esposa lo espera junto a la ventana, de espaldas… y al final la cabeza empieza a voltearse"""
    k = ease(seg(t, 0, D * 0.9))
    esc = escena(niebla=((10, 10, 14), 6.0, 30.0), amb=0.16)
    luz = 0.75 + 0.25 * (math.sin(t * 13) > -0.6)
    L = casa_salvador(esc, luz=luz)
    g = 0.0 if t < D * 0.7 else GIRA_MAX * 0.5 * ease(seg(t, D * 0.7, D * 0.95))
    criatura_siguanaba(esc, 0.0, -2.9, yaw=math.pi, y=0.0, t=t, gira=g)
    nelson(esc, dict(STAND, a1u=20, a2u=-20), x=0.45, z=lerp(1.4, 0.6, k), yaw=math.pi)
    cam = Camara(ojo=(0.9, 1.75, lerp(2.3, 1.5, k)), mira=(0.0, 1.45, -2.9), fov=lerp(56, 44, k))
    L = L + [Luz((0.3, 1.8, -2.2), (255, 214, 170), 2.2, fuerza=0.6)]
    img = fin(esc.render(cam, L), esc, cam, 1.25)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=9, tint=((255, 0, 30), 0.06 * k))

def final(t, D, fi):
    esc, L = mundo()
    L = L + taxi(esc, TXX, TXZ, yaw=YAW_T)
    criatura_siguanaba(esc, SX, SZ, yaw=YAW_S, t=t, gira=GIRA_MAX, ojos=1.0)
    cam = Camara(ojo=(SX + 2.8, 1.7, SZ + 2.2), mira=(SX, 1.5, SZ), fov=50)
    L = L + [Luz((SX + 1.2, 2.0, SZ + 0.6), (210, 220, 255), 3.0, fuerza=0.8)]
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, taxi=taxi_, rio=rio, celular=celular, llama=llama, giro=giro, final=final)
PAUSA = dict(arranque=0.15, taxi=0.1, rio=0.15, celular=0.15, llama=0.3, giro=0.25, final=0.8)
