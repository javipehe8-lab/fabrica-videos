"""LEYENDAS 9 — El Sombrerón (Guatemala; el encuentro, en una casa colonial de Antigua Guatemala en 1998).
Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *
from turno3d import _caja_en

G = __import__("guionleyenda9")

SBX, SBZ = POS_SOMBRERON
SBX, SBZ, SBY = CAMA_X - 0.36, -2.74, 0.36    # de pie SOBRE la cama, junto a la almohada
YAW_SB = 0.45                 # de pie junto a la cabecera, mirando hacia la almohada (+x) y un poco a la cámara

def cuarto(t, **kw):
    esc = escena(niebla=((14, 10, 12), 7.0, 30.0), amb=kw.pop("amb", 0.13))
    L, pv = cuarto_antigua(esc, t=t, **kw)
    return esc, L, pv

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def frente(c, yaw, dist, dx=0.0, dy=0.0):
    """punto delante de una cara que mira hacia yaw"""
    return (c[0] + math.sin(yaw) * dist + math.cos(yaw) * dx, c[1] + dy, c[2] + math.cos(yaw) * dist - math.sin(yaw) * dx)

def luz_cara(c, yaw, col=(255, 200, 140), fuerza=1.0, alc=2.4):
    """luz de vela fuerte, casi frontal y desde abajo: la cara más clara que el fondo (regla del 10/12)"""
    return Luz(frente(c, yaw, 0.7, dx=0.15, dy=-0.25), col, alc, fuerza=fuerza)

def sombreron_cama(esc, t, **kw):
    """el Sombrerón junto a la almohada, con las manos en el pelo de Rosa"""
    cara_r = rosa_cama(esc, t=t, ojos=kw.pop("ojos_r", 0.0), susto=kw.pop("susto", 0.0))
    manos = (CAMA_X - 0.15, 0.86, POS_CARA_CAMA[2] + 0.1)
    c, H = criatura_sombreron(esc, SBX, SBZ, y=SBY, yaw=YAW_SB, t=t, manos_a=manos, **kw)
    return c, cara_r

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: Rosa dormida con las trenzas sobre la almohada y, junto a ella, la cara iluminada del Sombrerón, que le trenza el pelo"""
    k = ease(min(1, t / D))
    esc, L, pv = cuarto(t)
    c, cr = sombreron_cama(esc, t, sonrisa=0.55 + 0.4 * ease(seg(t, D * 0.4, D * 0.9)), ojos=0.85 + 0.15 * math.sin(t * 6), mira=(0.3, -0.3), inclina=0.35)
    yc = YAW_SB
    o = (lerp(0.66, 0.6, k) + 0.01 * math.sin(t * 1.1), lerp(1.34, 1.3, k), lerp(-1.5, -1.65, k))
    cam = Camara(ojo=o, mira=(0.33, 1.1, -2.72), fov=lerp(50, 46, k), roll=0.01 * math.sin(t * 0.8))
    L = L + [luz_cara(c, yc, fuerza=0.85)]
    img = fin(esc.render(cam, L), esc, cam, 1.12)
    def rot(im):
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=300, t=t, col_regla=(255, 60, 60))
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.03))

def antigua(t, D, fi):
    """la calle empedrada de Antigua de noche, el arco amarillo y el volcán; bajo una ventana encendida, un sombrero enorme y una guitarra"""
    k = ease(seg(t, 0, D))
    esc = escena(niebla=((18, 22, 38), 14.0, 120.0), amb=0.18)
    L = calle_antigua(esc, t=t)
    criatura_sombreron(esc, *POS_SOMB_CALLE, yaw=math.pi / 2 + 0.5, t=t, guitarra=1.0, sonrisa=0.8)
    cam = Camara(ojo=(lerp(-0.6, -0.2, k), 1.6, lerp(7.0, 3.5, k)), mira=(lerp(0.3, 1.2, k), 2.2, -20.0), fov=58)
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    def rot(img):
        d = ImageDraw.Draw(img)
        p = ease_back(seg(t, 0.25, 0.65))
        if p > 0:
            fs = int(92 * p) + 1
            tw = d.textlength(tr("ANTIGUA"), font=font(fs))
            bw = int(110 * p) + 1
            x0 = W / 2 - (tw + 24 + bw) / 2
            d.text((x0, 330), tr("ANTIGUA"), font=font(fs), fill=(255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
            bandera(img, "GT", x0 + tw + 24, 330 - bw // 3, bw, ondea=1.0, t=t)
            d.text((W / 2, 435), tr("GUATEMALA · 1998"), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        return img
    return img, dict(grain=8, overlay=rot)

def trenzas(t, D, fi):
    """por la mañana: Rosa sentada en la cama, con dos trenzas perfectas que nadie le hizo; su mamá, en la puerta, niega"""
    k = ease(seg(t, 0, D))
    esc, L, pv = cuarto(t, dia=0.7, vela_on=0.0, amb=0.22, ocupada=False, revuelta=0.6)
    cab = sentado(esc, -0.12, -1.85, yaw=-math.pi / 2, asiento=0.6, ropa=CAMISON, piel=PIEL_ROSA, pantalon=CAMISON,
                  cara="scared" if t > D * 0.3 else "neutral", brazos=(30, 50, 30, 50), extra_cabeza=trenzas_cabeza())
    mama_rosa(esc, dict(STAND, a1u=25, a1l=50, head=8 * math.sin(t * 7) if t > D * 0.45 else 0), x=-0.4, z=-2.9, yaw=0.6)
    h = tuple((cab @ np.array([0, 0, 0, 1.0]))[:3])
    cam = Camara(ojo=(lerp(-1.6, -1.35, k), 1.4, lerp(-0.9, -1.2, k)), mira=(lerp(-0.4, -0.2, k), h[1] - 0.3, lerp(-2.1, -1.95, k)), fov=lerp(56, 46, k))
    img = fin(esc.render(cam, L), esc, cam, 1.05)
    return img, dict(grain=7)

def tijeras_(t, D, fi):
    """las tijeras en la mesita; Rosa, de espaldas en el borde de la cama, mira la ventana: el atardecer se apaga"""
    k = ease(seg(t, 0, D))
    noche = ease(seg(t, D * 0.2, D * 0.85))
    esc, L, pv = cuarto(t, atardecer=1 - noche, vela_on=noche, ocupada=False, revuelta=0.6)
    sentado(esc, CAMA_X - 0.2, -1.65, yaw=-math.pi / 2 - 0.3, asiento=0.6, ropa=CAMISON, piel=PIEL_ROSA, pantalon=CAMISON,
            cara="neutral", brazos=(20, 40, 20, 40), extra_cabeza=trenzas_cabeza())
    mx, mz = MESITA
    cam = Camara(ojo=(mx + 0.15, lerp(1.2, 1.15, k), mz + 0.5), mira=(lerp(mx - 0.08, -0.9, k), lerp(0.6, 1.1, k), lerp(mz + 0.08, -1.0, k)), fov=lerp(44, 58, k))
    img = fin(esc.render(cam, L), esc, cam, 1.25)
    return img, dict(grain=8, tint=((255, 120, 40), 0.06 * (1 - noche)))

def noche(t, D, fi):
    c1 = D * 0.4
    if t < c1:                                                    # Rosa abre los ojos: una guitarra suena en el cuarto; a su lado, el ala de un sombrero
        k = ease(seg(t, 0, c1))
        esc, L, pv = cuarto(t)
        c, cr = sombreron_cama(esc, t, ojos_r=ease(seg(t, c1 * 0.3, c1 * 0.6)), susto=ease(seg(t, c1 * 0.6, c1)), sonrisa=0.6, ojos=1.0)
        cam = Camara(ojo=(cr[0] + 0.5, cr[1] + lerp(0.75, 0.62, k), cr[2] + 0.55), mira=(cr[0] - 0.3, cr[1] + 0.05, cr[2] - 0.05), fov=lerp(60, 54, k))
        L = L + [Luz((cr[0] + 0.4, cr[1] + 0.5, cr[2] + 0.3), (255, 190, 130), 2.0, fuerza=0.4)]
        img = fin(esc.render(cam, L), esc, cam, 1.3)
        return img, dict(grain=8, overlay=lambda im: notas(im, [(300, 520), (220, 640)], t, p=1.0))
    k = ease(seg(t, c1, D * 0.9))                                  # primer plano: la sonrisa se abre, las manos no dejan de trenzar
    esc, L, pv = cuarto(t)
    c, cr = sombreron_cama(esc, t, ojos_r=1.0, susto=1.0, sonrisa=1.0, boca=ease(seg(t, c1 + 0.2, D * 0.75)), ojos=1.0, inclina=0.5 * k, mira=(0.0, -0.3))
    yc = YAW_SB
    o = frente(c, yc, lerp(0.85, 0.62, k), dx=-0.18 + 0.02 * math.sin(t * 20), dy=-0.1)
    cam = Camara(ojo=o, mira=(c[0], c[1] - 0.05, c[2]), fov=52, roll=0.02 * math.sin(t * 9))
    L = L + [luz_cara(c, yc, fuerza=0.9), Luz(frente(c, yc, 0.5, dy=-0.4), (255, 60, 60), 2.0, fuerza=0.4 * k)]
    img = fin(esc.render(cam, L), esc, cam, 1.25)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.1 * k), flash=((255, 255, 255), 0.45) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

def giro(t, D, fi):
    """al amanecer: la cama vacía, la manta revuelta y un listón rojo en la almohada; la mamá, de espaldas… con dos trenzas"""
    k = ease(seg(t, 0, D * 0.9))
    esc, L, pv = cuarto(t, dia=0.75, vela_on=0.0, amb=0.26, ocupada=False, revuelta=1.0, con_tijeras=False)
    _caja_en(esc, CAMA_X + 0.05, 0.7, -2.82, CAMA_X + 0.13, 0.715, -2.62, LISTON, sesgo=0.05)                  # listón en la almohada
    mama_rosa(esc, dict(STAND, a1u=10, a2u=-10), x=CAMA_X - 0.95, z=-1.75, yaw=math.pi * 0.82, trenzas=True)
    cam = Camara(ojo=(lerp(-0.5, -0.6, k), 1.55, lerp(1.6, 0.4, k)), mira=(CAMA_X - 0.6, 1.1, -2.4), fov=lerp(58, 46, k))
    img = fin(esc.render(cam, L), esc, cam, 1.15)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=8, tint=((255, 0, 30), 0.05 * k))

def final(t, D, fi):
    esc = escena(niebla=((18, 22, 38), 14.0, 120.0), amb=0.18)
    L = calle_antigua(esc, t=t)
    c, H = criatura_sombreron(esc, *POS_SOMB_CALLE, yaw=-math.pi / 2 - 0.2, t=t, guitarra=1.0, sonrisa=0.9)
    cam = Camara(ojo=(c[0] - 2.2, 1.25, c[2] + 1.0), mira=(c[0], 0.85, c[2]), fov=50)
    L = L + [luz_cara(c, -math.pi / 2 - 0.2, fuerza=0.7)]
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LO CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, antigua=antigua, trenzas=trenzas, tijeras=tijeras_, noche=noche, giro=giro, final=final)
PAUSA = dict(arranque=0.15, antigua=0.1, trenzas=0.1, tijeras=0.1, noche=0.3, giro=0.25, final=0.8)
