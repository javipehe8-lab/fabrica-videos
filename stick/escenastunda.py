"""BORRADOR (hecho el 16/12, sin emitir; EP=tunda) — La Tunda (Pacífico colombiano; el encuentro, en el manglar de Tumaco en 2012).
Formato: ver leyendas.md"""
import math, os
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guiontunda")

TX, TZ = POS_TUNDA                          # la Tunda, en la orilla de lodo entre las raíces
CX, CZ = 0.4, -6.4                          # la canoa de Wilson, parada en el canal frente a ella
_dv = np.array([TX - CX, TZ - CZ]); _dv /= np.linalg.norm(_dv)
YAW_W = math.atan2(_dv[0], _dv[1])          # Wilson mirando hacia ella
YAW_T = math.atan2(-_dv[0], -_dv[1])        # ella mirando hacia Wilson
YAW_C = math.pi * 0.82                      # la canoa, con la proa hacia el fondo del canal

def mundo(dia=0.0, **kw):
    if dia > 0:
        nb = tuple(int(lerp(a, b, dia)) for a, b in zip((10, 22, 28), (120, 128, 130)))
        esc = escena(niebla=(nb, 6.0, 40.0), amb=lerp(0.14, 0.34, dia))
    else:
        esc = escena(niebla=((10, 22, 28), 8.0, 46.0), amb=0.14)
    L = manglar(esc, dia=dia, **kw)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def frente(c, yaw, dist, dx=0.0, dy=0.0):
    """punto delante de una cara que mira hacia yaw"""
    return (c[0] + math.sin(yaw) * dist + math.cos(yaw) * dx, c[1] + dy, c[2] + math.cos(yaw) * dist - math.sin(yaw) * dx)

def luz_cara(c, yaw, col=(255, 226, 180), fuerza=1.0, alc=2.6):
    """luz fuerte casi frontal (el farol de Wilson): la cara más clara que el fondo"""
    return Luz(frente(c, yaw, 0.9, dx=0.2, dy=0.1), col, alc, fuerza=fuerza)

def wilson_canoa(esc, t, p=None, farol=1.0, yaw=YAW_W, x=CX, z=CZ, **kw):
    """la canoa parada en el canal y Wilson de pie en ella"""
    _, lz = canoa(esc, x, z, yaw=YAW_C, farol=farol)
    cab = pescador(esc, p or dict(STAND, a2u=-10), x, z, yaw=yaw, y=0.08, **kw)
    return cab, lz

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: primer plano de "la esposa" entre las raíces del manglar, iluminada por el farol; un ojo que no parpadea"""
    k = ease(min(1, t / D))
    esc, L = mundo()
    yaw = YAW_T
    c, _ = criatura_tunda(esc, TX, TZ, yaw=yaw, t=t, sonrisa=lerp(0.75, 1.0, ease(seg(t, D * 0.4, D * 0.9))), ojos=0.85 + 0.15 * math.sin(t * 5),
                          verdad=0.45 + 0.3 * ease(seg(t, D * 0.55, D)))
    dist = lerp(1.0, 0.82, k)
    o = frente(c, yaw, dist, dx=0.02 * math.sin(t * 1.1), dy=-0.02)
    cam = Camara(ojo=o, mira=(c[0], c[1] + 0.05, c[2]), fov=40, roll=0.012 * math.sin(t * 0.8))
    L = L + [luz_cara(c, yaw, fuerza=1.05), Luz((c[0] - 0.4, c[1] + 0.6, c[2] - 0.6), (120, 160, 220), 2.0, fuerza=0.4)]
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    def rot(im):
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=320, t=t)
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.04))

def manglar_(t, D, fi):
    """el canal del manglar de noche: Wilson llega en su potrillo con el farol; entre los mangles, una figura amarilla"""
    k = seg(t, 0, D)
    esc, L = mundo()
    z = lerp(3.0, -1.0, k)
    _, lz = canoa(esc, 0.3, z, yaw=math.pi, farol=1.0)
    pescador(esc, dict(STAND, a1u=50, a1l=40, a2u=40, a2l=50, body=8), 0.3, z + 0.5, yaw=math.pi, y=0.08)
    segmento(esc, (0.62, 1.25, z + 0.3), (0.85, -0.6, z + 1.6), 0.025, 0.02, (130, 100, 70), n=4)      # la palanca
    criatura_tunda(esc, TX, TZ, yaw=YAW_T, t=t, sonrisa=0.4)
    cam = Camara(ojo=(lerp(1.7, 1.4, ease(k)), 1.75, z + 2.9), mira=(-0.9, 1.1, -9.0), fov=lerp(58, 52, ease(k)))
    L = L + [lz, Luz((1.2, 1.8, z + 1.6), (255, 200, 140), 3.0, fuerza=0.7), Luz((TX + 0.8, 1.9, TZ + 0.6), (190, 210, 255), 2.4, fuerza=0.7)]
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.25, 0.65))
        if p > 0:
            bandera(img, "CO", W / 2 + int(205 * p), 290, int(120 * p) + 1, ondea=1.0, t=t)
            d.text((W / 2 - 70 * p, 330), tr("TUMACO"), font=font(int(110 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            d.text((W / 2, 435), tr("COLOMBIA · 2012"), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def llama(t, D, fi):
    """por encima del hombro de Wilson: entre las raíces, su esposa le hace señas y lo llama por su nombre"""
    k = ease(seg(t, 0, D))
    esc, L = mundo()
    _, lz = wilson_canoa(esc, t, dict(STAND, a2u=40, a2l=20))
    criatura_tunda(esc, TX, TZ, yaw=YAW_T, t=t, sonrisa=0.55, llama=ease(seg(t, 0.2, 0.8)))
    perp = np.array([_dv[1], -_dv[0]])
    o = (CX - _dv[0] * lerp(1.6, 1.15, k) - perp[0] * 0.5, 1.95, CZ - _dv[1] * lerp(1.6, 1.15, k) - perp[1] * 0.5)
    cam = Camara(ojo=o, mira=(TX, 1.3, TZ), fov=lerp(50, 42, k))
    L = L + [lz, Luz(frente((TX, 1.5, TZ), YAW_T, 1.4, dy=0.4), (255, 220, 170), 3.0, fuerza=0.9)]
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    return img, dict(grain=8, overlay=lambda im: grito_nombre(im, "¡WILSON!", seg(t, D * 0.45, D * 0.75), t, y=560))

def celular(t, D, fi):
    """Wilson saca el celular: un mensaje de su esposa, desde casa"""
    k = ease(seg(t, 0, D))
    esc, L = mundo()
    cab, lz = wilson_canoa(esc, t, dict(STAND, a1u=60, a1l=80, a2u=-10), cara="scared" if t > D * 0.55 else "neutral")
    h = tuple((cab @ np.array([0, 0, 0, 1.0]))[:3])
    o = frente(h, YAW_W, lerp(1.5, 1.25, k), dx=0.1, dy=-0.1)
    m = frente(h, YAW_W, 0.0, dx=-0.28, dy=-0.12)
    cam = Camara(ojo=o, mira=m, fov=46)
    L = L + [lz, Luz(frente(h, YAW_W, 0.4, dy=-0.35), (170, 200, 255), 1.6, fuerza=0.9)]               # luz del celular en la cara
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    p = seg(t, D * 0.1, D * 0.7)
    return img, dict(grain=8, overlay=lambda im: celular_sms(im, "Mi amor", ["¿Ya vienes?", "Te espero en casa"], p=p, t=t,
                                                             cx=300, cy=900, vib=1.0 if t < D * 0.25 else 0.0))

def tunda(t, D, fi):
    c1 = D * 0.5
    if t < c1:                                                    # ella no contesta: solo sonríe, quieta, sin parpadear
        k = ease(seg(t, 0, c1))
        esc, L = mundo()
        c, _ = criatura_tunda(esc, TX, TZ, yaw=YAW_T, t=0.5, sonrisa=lerp(0.6, 0.9, k), ojos=1.0, verdad=0.3 * k)
        o = frente(c, YAW_T, lerp(1.4, 1.05, k), dy=-0.12)
        cam = Camara(ojo=o, mira=(c[0], c[1] - 0.15, c[2]), fov=46)
        L = L + [luz_cara(c, YAW_T, fuerza=1.0)]
        img = fin(esc.render(cam, L), esc, cam, 1.3)
        return img, dict(grain=9)
    k = ease(seg(t, c1, D * 0.9))                                  # sale de entre las raíces: la pata de molinillo… y la cara de verdad
    esc, L = mundo()
    paso = seg(t, c1, D) * 1.4
    ax, az = TX + _dv[0] * -0.9 * k, TZ + _dv[1] * -0.9 * k
    c, _ = criatura_tunda(esc, ax, az, yaw=YAW_T, t=t, sonrisa=1.0, ojos=1.0, verdad=k, paso=paso, llama=0.6)
    base = frente((ax, 0.0, az), YAW_T, 1.3, dx=0.35)
    my = lerp(0.25, c[1] - 0.05, ease(seg(t, c1 + 0.25, D * 0.85)))
    o = (base[0], lerp(0.45, c[1] - 0.05, ease(seg(t, c1 + 0.25, D * 0.85))), base[2])
    o = frente((ax, o[1], az), YAW_T, lerp(1.3, 0.75, k), dx=lerp(0.35, 0.05, k))
    cam = Camara(ojo=o, mira=(ax, my, az), fov=50, roll=0.02 * math.sin(t * 9))
    L = L + [luz_cara((ax, my, az), YAW_T, fuerza=1.1), Luz(frente(c, YAW_T, 0.6, dy=-0.6), (255, 60, 60), 2.0, fuerza=0.45 * k)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.12 * k), flash=((255, 255, 255), 0.45) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

def giro(t, D, fi):
    c1 = D * 0.3
    if t < c1:                                                    # al amanecer, la canoa vacía flota entre los mangles, el farol apagado
        k = seg(t, 0, c1)
        esc, L = mundo(dia=0.75)
        canoa(esc, CX + 0.3 * k, CZ - 0.4 * k, yaw=YAW_C + 0.2 * k, farol=0.0)
        esc.add(prisma(0.11, 0.11, 0.07, (200, 196, 186), n=8), mover(CX - 1.0 + 0.2 * k, 0.03, CZ + 1.2))   # la gorra flotando
        cam = Camara(ojo=(CX + 4.2, lerp(3.4, 3.0, k), CZ + 5.4), mira=(CX - 0.5, 0.3, CZ - 0.5), fov=50)
        img = fin(esc.render(cam, L), esc, cam, 1.2)
        return img, dict(grain=8)
    k = ease(seg(t, c1, D * 0.9))                                  # de noche, entre las raíces: Wilson llama, sonriendo
    esc, L = mundo()
    cab = pescador(esc, dict(STAND, a2u=150 + 15 * math.sin(t * 7), a2l=30), TX, TZ, yaw=YAW_T, y=0.06, sonrisa=lerp(0.3, 1.0, k),
                   ojos_luz=k, gorra_=False)
    criatura_tunda(esc, TX - 1.2, TZ - 1.3, yaw=YAW_T + 0.3, t=t, sonrisa=1.0, verdad=1.0)
    h = tuple((cab @ np.array([0, 0, 0, 1.0]))[:3])
    o = frente(h, YAW_T, lerp(2.4, 0.95, k), dy=lerp(-0.3, -0.05, k))
    cam = Camara(ojo=o, mira=(h[0], h[1] - lerp(0.35, 0.1, k), h[2]), fov=48)
    L = L + [luz_cara(h, YAW_T, col=(220, 230, 255), fuerza=1.0, alc=3.2), Luz(frente(h, YAW_T, 1.6, dx=-1.2, dy=0.5), (255, 200, 150), 3.0, fuerza=0.5)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=9, tint=((255, 0, 30), 0.08 * k),
                     overlay=lambda im: grito_nombre(im, "¡MI AMOR!", seg(t, D * 0.62, D * 0.85), t, y=300))

def final(t, D, fi):
    esc, L = mundo()
    criatura_tunda(esc, TX, TZ, yaw=YAW_T, t=t, sonrisa=0.9, llama=1.0, verdad=0.5)
    cam = Camara(ojo=(1.2, 1.7, -2.0), mira=(TX, 1.6, TZ), fov=52)
    L = L + [Luz(frente((TX, 1.5, TZ), YAW_T, 1.4, dy=0.4), (255, 220, 170), 3.0, fuerza=0.8)]
    img = fin(esc.render(cam, L), esc, cam, 1.4)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, manglar=manglar_, llama=llama, celular=celular, tunda=tunda, giro=giro, final=final)
PAUSA = dict(arranque=0.3, manglar=0.2, llama=0.25, celular=0.3, tunda=0.4, giro=0.5, final=1.3)
