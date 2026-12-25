"""LEYENDAS 12 — La Pisadeira (Brasil; el encuentro, en una casa colonial de Minas Gerais en Año Nuevo de 1999).
Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *
from turno3d import _caja_en

G = __import__("guionleyenda12")

PX, PY, PZ = POS_PECHO
CAB_Y = 1.42                       # sentada en lo alto de la cabecera (giro y final)

def cuarto(t, **kw):
    esc = escena(niebla=((14, 12, 14), 7.0, 30.0), amb=kw.pop("amb", 0.13))
    L, pv = cuarto_antigua(esc, t=t, pared=PARED_MINAS, con_tijeras=False, **kw)
    return esc, L, pv

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def frente(c, yaw, dist, dx=0.0, dy=0.0):
    return (c[0] + math.sin(yaw) * dist + math.cos(yaw) * dx, c[1] + dy, c[2] + math.cos(yaw) * dist - math.sin(yaw) * dx)

def luz_cara(c, yaw, col=(255, 200, 140), fuerza=1.0, alc=2.4, dy=-0.2):
    """luz de vela fuerte, casi frontal y desde abajo: la cara más clara que el fondo (regla del 10/12)"""
    return Luz(frente(c, yaw, 0.7, dx=0.12, dy=dy), col, alc, fuerza=fuerza)

def yaw_hacia(desde, hacia):
    return math.atan2(hacia[0] - desde[0], hacia[2] - desde[2])

def plato_vacio(esc):
    mx, mz = MESITA
    esc.add(prisma(0.16, 0.12, 0.03, (236, 232, 222), n=14), mover(mx - 0.1, 0.62, mz + 0.08), sesgo=0.02)
    esc.add(caja(0.12, 0.01, 0.015, (190, 190, 196)), cadena(mover(mx - 0.1, 0.645, mz + 0.08), rot_y(0.6)), sesgo=0.06)   # tenedor

def pisadeira_pecho(esc, t, yaw, **kw):
    """la abuela paralizada y la Pisadeira sentada en su pecho, con las manos en sus hombros"""
    cara_a = abuela_cama(esc, t=t, ojos=kw.pop("ojos_a", 1.0), susto=kw.pop("susto", 1.0), gira=kw.pop("gira_a", 0.5), tiembla=1.0)
    dz = kw.pop("dz", 0.0)
    manos = kw.pop("manos", ((PX - 0.2, 0.8, PZ - 0.28), (PX + 0.2, 0.8, PZ - 0.28)))
    c, H = criatura_pisadeira(esc, PX, PY, PZ + dz, yaw=yaw, t=t, manos=manos, **kw)
    return c, cara_a

def rotulo_lugar(img, t, linea1, linea2, y=330):
    d = ImageDraw.Draw(img)
    p = ease_back(seg(t, 0.25, 0.65))
    if p > 0:
        fs = int(92 * p) + 1
        tw = d.textlength(tr(linea1), font=font(fs))
        bw = int(110 * p) + 1
        x0 = W / 2 - (tw + 24 + bw) / 2
        d.text((x0, y), tr(linea1), font=font(fs), fill=(255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
        bandera(img, "BR", x0 + tw + 24, y - bw // 3, bw, ondea=1.0, t=t)
        d.text((W / 2, y + 105), tr(linea2), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    return img

def rotulo_simple(img, t, txt, y=330, col=(255, 214, 0), t0=0.15, fs=84):
    d = ImageDraw.Draw(img); p = ease_back(seg(t, t0, t0 + 0.35))
    if p > 0:
        d.text((W / 2, y), tr(txt), font=font(int(fs * p) + 1), fill=col, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    return img

# ---------- escenas ----------
CAM0 = (1.7, 1.42, -1.55)

def arranque(t, D, fi):
    """fotograma 0: la abuela con los ojos abiertos de par en par, sin poder moverse; sentada en su pecho, la Pisadeira mira a
    cámara con los ojos amarillos y la sonrisa torcida, los dedos larguísimos en los hombros de la abuela"""
    k = ease(min(1, t / D))
    esc, L, pv = cuarto(t)
    yc = yaw_hacia((PX, 0, PZ), CAM0)
    c, ca = pisadeira_pecho(esc, t, yc, sonrisa=0.6 + 0.35 * ease(seg(t, D * 0.3, D * 0.9)), ojos=0.85 + 0.15 * math.sin(t * 6),
                            inclina=0.5, dedos=1.0, gira_a=0.95, dz=0.12,
                            manos=((PX - 0.24, 0.78, PZ - 0.05), (PX + 0.26, 0.82, PZ - 0.32)))
    o = (lerp(CAM0[0], CAM0[0] - 0.08, k), lerp(CAM0[1], CAM0[1] - 0.04, k), lerp(CAM0[2], CAM0[2] - 0.12, k))
    cam = Camara(ojo=o, mira=(PX + 0.0, 1.3, PZ - 0.1), fov=lerp(57, 54, k), roll=0.01 * math.sin(t * 0.8))
    L = L + [luz_cara(c, yc, fuerza=0.95), Luz((ca[0] + 0.45, ca[1] + 0.25, ca[2] + 0.1), (255, 196, 140), 1.2, fuerza=0.9)]
    img = fin(esc.render(cam, L), esc, cam, 1.15)
    def rot(im):
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=260, t=t, col_regla=(255, 60, 60))
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.03))

def cena(t, D, fi):
    """el cuarto de la abuela en Año Nuevo: ella se acuesta con las manos en la panza, el plato vacío en la mesita;
    por la ventana, los fuegos artificiales cambian de color"""
    k = ease(seg(t, 0, D))
    fw = [(255, 90, 90), (90, 200, 255), (255, 214, 80), (160, 255, 140)]
    i = int(t * 2.2) % 4; f = 0.5 + 0.5 * abs(math.sin(t * 2.2 * math.pi))
    cielo = tuple(16 + (v - 16) * f * 0.8 for v in fw[i])
    esc, L, pv = cuarto(t, cielo=cielo)
    abuela_cama(esc, t=t, ojos=1.0, susto=0.0, gira=0.2)
    plato_vacio(esc)
    L = L + [Luz((-2.0, 1.8, -1.0), fw[i], 4.0, fuerza=0.5 * f)]
    cam = Camara(ojo=(lerp(1.5, 1.05, k), lerp(1.75, 1.5, k), lerp(0.9, -0.6, k)), mira=(lerp(-0.2, 0.3, k), 0.95, -2.4), fov=56)
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=8, overlay=lambda im: rotulo_lugar(im, t, "MINAS GERAIS", "AÑO NUEVO · 1999"))

def regla(t, D, fi):
    """la abuela cierra los ojos; a los pies de la cama, por encima del piecero, asoman dos ojos amarillos que suben despacio"""
    k = ease(seg(t, 0, D))
    esc, L, pv = cuarto(t)
    abuela_cama(esc, t=t, ojos=1 - ease(seg(t, D * 0.25, D * 0.5)), susto=0.0, gira=0.15)
    plato_vacio(esc)
    sube = ease(seg(t, D * 0.35, D * 0.95))
    c, H = criatura_pisadeira(esc, CAMA_X + 0.05, lerp(-0.05, 0.22, sube), CAMA_Z1 + 0.42, yaw=math.pi, t=t, sonrisa=0.4 + 0.4 * sube,
                              ojos=sube, inclina=0.3)
    cam = Camara(ojo=(lerp(1.05, 1.0, k), lerp(1.45, 1.4, k), lerp(-3.0, -2.9, k)), mira=(0.5, lerp(0.85, 0.95, k), -1.2), fov=lerp(50, 42, k))
    L = L + [Luz((c[0], c[1] + 0.1, c[2] - 0.5), (200, 210, 255), 1.6, fuerza=0.45 * sube)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=8, overlay=lambda im: rotulo_simple(im, t, "NUNCA TE ACUESTES LLENO", y=330, t0=0.2, fs=72))

def unas(t, D, fi):
    """las tres de la mañana: la nieta, con una vela, se queda quieta en medio del cuarto oscuro y mira hacia la cama;
    cae polvo de las vigas"""
    k = ease(seg(t, 0, D))
    esc, L, pv = cuarto(t, vela_on=0.0)
    cab, lv = nieta_minas(esc, dict(STAND, head=-10 + 6 * math.sin(t * 1.3), a2u=50, a2l=70, a1u=10), 1.1, 0.9, yaw=math.pi + 0.45,
                          cara="scared", t=t)
    abuela_cama(esc, t=t, ojos=1.0, susto=1.0, gira=0.3)
    L = [l for l in L] + [lv]
    cam = Camara(ojo=(lerp(0.55, 0.65, k), lerp(1.25, 1.3, k), lerp(-0.5, -0.3, k)), mira=(1.1, 1.45, 0.9), fov=lerp(54, 46, k))
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    img = polvo(img, t, p=0.8, n=30)
    return img, dict(grain=9, overlay=lambda im: rotulo_simple(im, t, "3:00 A. M.", y=330, col=(255, 255, 255), fs=92))

def encima(t, D, fi):
    c1 = D * 0.36
    if t < c1:                                         # la nieta se acerca con la vela: algo flaco y encorvado sobre la abuela, de espaldas
        k = ease(seg(t, 0, c1))
        esc, L, pv = cuarto(t, vela_on=0.0)
        c, ca = pisadeira_pecho(esc, t, yaw=-2.2, sonrisa=0.5, gira_a=0.3)
        o = (lerp(1.7, 1.35, k), 1.45, lerp(-0.2, -0.85, k))
        cam = Camara(ojo=o, mira=(PX, 1.0, PZ - 0.2), fov=lerp(54, 48, k), roll=0.015 * math.sin(t * 5))
        L = L + [Luz((o[0] - 0.15, 1.15, o[2] - 0.3), (255, 180, 110), 3.4, fuerza=0.95)]
        img = fin(esc.render(cam, L), esc, cam, 1.3)
        return img, dict(grain=8)
    k = ease(seg(t, c1, D * 0.8))                      # primer plano: gira la cabeza hacia nosotros y sonríe
    esc, L, pv = cuarto(t, vela_on=0.0)
    o = (1.3, 1.5, -1.65)
    yc = yaw_hacia((PX, 0, PZ), o)
    g = lerp(-1.2, 0.0, ease(seg(t, c1, c1 + 0.7)))
    c, ca = pisadeira_pecho(esc, t, yc, gira=g, sonrisa=lerp(0.5, 1.0, k), boca=0.5 * abs(math.sin((t - c1) * 9)) * seg(t, D * 0.55, D * 0.9),
                            inclina=0.6, dedos=1.0)
    oc = frente(c, yc, lerp(0.95, 0.7, k), dx=0.15, dy=-0.12)
    cam = Camara(ojo=oc, mira=(c[0], c[1] - 0.12, c[2]), fov=52, roll=0.02 * math.sin(t * 9))
    L = L + [luz_cara(c, yc, fuerza=0.95), Luz(frente(c, yc, 0.5, dy=-0.4), (255, 60, 60), 2.0, fuerza=0.4 * k)]
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.08 * k), flash=((255, 255, 255), 0.4) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

def giro(t, D, fi):
    """a la mañana siguiente: la nieta sentada en la cama, ojerosa; la abuela le acerca un plato enorme… la cámara sube:
    en lo alto de la cabecera, en cuclillas, la Pisadeira espera sonriendo; la abuela nos mira con ojos amarillos"""
    c1 = D * 0.45
    esc, L, pv = cuarto(t, dia=0.7, vela_on=0.0, amb=0.24, ocupada=False, revuelta=0.6)
    sentado(esc, -0.12, -1.85, yaw=-math.pi / 2, asiento=0.6, ropa=(120, 156, 200), piel=(176, 128, 96), pantalon=(96, 126, 170),
            cara="neutral", brazos=(30, 50, 30, 50), extra_cabeza=pelo_nieta())
    br = ease(seg(t, D * 0.8, D * 0.92))
    abuela_pie(esc, dict(STAND, a1u=60, a1l=40, a2u=60, a2l=40), -0.95, -1.85, yaw=math.pi / 2, brillo=br, cara="neutral")
    ap = ease(seg(t, c1 * 0.6, D * 0.75))
    c, H = criatura_pisadeira(esc, CAMA_X - 0.1, CAB_Y, CAMA_Z0 + 0.06, yaw=0.35, t=t, sonrisa=0.9, ojos=ap, inclina=0.4, dedos=1.0)
    if t < c1:
        k = ease(seg(t, 0, c1))
        cam = Camara(ojo=(lerp(0.4, 0.3, k), 1.45, lerp(0.7, 0.4, k)), mira=(-0.5, 1.0, -1.85), fov=lerp(52, 48, k))
    else:
        k = ease(seg(t, c1, D * 0.8))
        cam = Camara(ojo=(lerp(0.3, 1.45, k), lerp(1.45, 1.7, k), lerp(0.4, -0.7, k)), mira=(lerp(-0.5, CAMA_X - 0.2, k), lerp(1.0, 1.75, k), lerp(-1.85, -2.95, k)),
                     fov=lerp(48, 52, k))
    L = L + [luz_cara(c, 0.35, col=(230, 220, 255), fuerza=0.6 * ap, dy=0.0)]
    img = fin(esc.render(cam, L), esc, cam, 1.08, 0.95)
    img = negro(img, seg(t, D * 0.96, D))
    def rot(im):
        if t < c1: im = rotulo_simple(im, t, "A LA MAÑANA SIGUIENTE", y=330, t0=0.1, fs=74)
        return im
    return img, dict(grain=7, overlay=rot, tint=((255, 0, 30), 0.1 * br))

def final(t, D, fi):
    esc, L, pv = cuarto(t)
    abuela_cama(esc, t=t, ojos=1.0, susto=1.0, gira=0.4, tiembla=1.0)
    c, H = criatura_pisadeira(esc, CAMA_X - 0.1, CAB_Y, CAMA_Z0 + 0.06, yaw=0.5, t=t, sonrisa=1.0, inclina=0.4, dedos=1.0)
    cam = Camara(ojo=(1.4, 1.7, -0.6), mira=(0.4, 1.4, -2.9), fov=52)
    img = fin(esc.render(cam, L + [luz_cara(c, 0.5, fuerza=0.7)]), esc, cam, 1.3)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, cena=cena, regla=regla, unas=unas, encima=encima, giro=giro, final=final)
PAUSA = dict(arranque=0.1, cena=0.1, regla=0.1, unas=0.1, encima=0.25, giro=0.2, final=0.6)
