"""LEYENDAS 11 — La Patasola (Colombia; el encuentro, en una finca cafetera de Antioquia en 1991).
Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *

G = __import__("guionleyenda11")

NIEBLA_F = ((16, 24, 32), 7.0, 42.0)
NIEBLA_DIA = ((150, 176, 196), 14.0, 80.0)
POS_MAMA0 = (3.66, 2.25)            # la mamá en la punta del corredor (fotograma 0)
POS_PATA0 = (4.3, 1.15)            # la Patasola entre los cafetos, junto a la esquina de la casa
POS_CAMILO = (3.3, 2.4)            # Camilo en la punta del corredor, mirando al cafetal

CLAROS = ((4.4, 1.1, 1.3), (7.6, -2.6, 1.2), (6.0, -4.0, 2.2))

def mundo(t, amb=0.14, niebla=NIEBLA_F, **kw):
    esc = escena(niebla=niebla, amb=amb)
    L = finca_cafetera(esc, t=t, claros=CLAROS, **kw)
    return esc, L

def fin(img, esc, cam, k=1.25, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def frente(c, yaw, dist, dx=0.0, dy=0.0):
    return (c[0] + math.sin(yaw) * dist + math.cos(yaw) * dx, c[1] + dy, c[2] + math.cos(yaw) * dist - math.sin(yaw) * dx)

def luz_cara(c, yaw, col=(255, 210, 160), fuerza=1.0, alc=2.4, dy=0.1):
    """luz fuerte casi frontal: la cara más clara que el fondo (regla del 10/12)"""
    return Luz(frente(c, yaw, 0.75, dx=0.12, dy=dy), col, alc, fuerza=fuerza)

def brinco(t, f=1.6, alto=0.32):
    """altura del brinco de la Patasola (salta en una pierna)"""
    return alto * abs(math.sin(t * f * math.pi))

def rotulo_lugar(img, t, linea1, linea2, y=330):
    d = ImageDraw.Draw(img)
    p = ease_back(seg(t, 0.25, 0.65))
    if p > 0:
        fs = int(92 * p) + 1
        tw = d.textlength(tr(linea1), font=font(fs))
        bw = int(110 * p) + 1
        x0 = W / 2 - (tw + 24 + bw) / 2
        d.text((x0, y), tr(linea1), font=font(fs), fill=(255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
        bandera(img, "CO", x0 + tw + 24, y - bw // 3, bw, ondea=1.0, t=t)
        d.text((W / 2, y + 105), tr(linea2), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    return img

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: la mamá en el corredor, iluminada por el bombillo; detrás, entre los cafetos, la Patasola con SU cara
    (ojos rojos, colmillos, pelo suelto) brincando en una sola pierna"""
    k = ease(min(1, t / D))
    esc, L = mundo(t)
    mx, mz = POS_MAMA0
    cm, _ = madre_finca(esc, mx, mz, yaw=0.15, t=t, susto=0.0)
    px, pz = POS_PATA0
    cp, _ = madre_finca(esc, px, pz, yaw=-0.3, t=t, patasola=1.0, salto=0.12 + brinco(t, 1.3, 0.1), alto=1.15)
    o = (lerp(3.95, 3.9, k), 1.5, lerp(3.9, 3.7, k))
    cam = Camara(ojo=o, mira=(3.95, 2.05, 0.6), fov=lerp(50, 48, k), roll=0.01 * math.sin(t * 0.9))
    L = L + [luz_cara(cm, 0.15, fuerza=0.55), luz_cara(cp, -0.3, col=(190, 215, 255), fuerza=1.05, alc=2.4)]
    img = fin(esc.render(cam, L), esc, cam, 1.2, 0.86)
    def rot(im):
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=250, t=t, col_regla=(255, 60, 60))
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.03))

def finca(t, D, fi):
    """la finca de noche: la casa encalada con la puerta encendida, el cafetal en la ladera, las montañas y la luna"""
    k = ease(seg(t, 0, D))
    esc, L = mundo(t)
    camilo(esc, dict(STAND), -2.9, 0.9, yaw=0.3)
    madre_finca(esc, -2.3, -3.0, yaw=0.4, t=t)
    cam = Camara(ojo=(lerp(-4.6, -4.0, k), lerp(2.8, 2.5, k), lerp(10.5, 8.8, k)), mira=(lerp(1.6, 1.2, k), 1.4, -3.0), fov=56)
    img = fin(esc.render(cam, L), esc, cam, 1.35)
    return img, dict(grain=8, overlay=lambda im: rotulo_lugar(im, t, "ANTIOQUIA", "FINCA CAFETERA · 1991"))

def voz(t, D, fi):
    """Camilo en la punta del corredor mira el cafetal oscuro: entre los cafetos, su mamá lo llama con la mano"""
    k = ease(seg(t, 0, D))
    esc, L = mundo(t)
    cx, cz = POS_CAMILO
    camilo(esc, dict(STAND, head=-4), 3.95, 3.3, yaw=math.pi / 2 + 0.5)
    cp, _ = madre_finca(esc, 7.6, -2.6, yaw=-1.1, t=t, patasola=0.0, una=True, llama=1.0, sonrisa=0.0, pelo_vivo=0.0, ojos=0.0)
    cam = Camara(ojo=(lerp(3.55, 3.65, k), 1.75, lerp(4.5, 4.3, k)), mira=(7.6, 1.45, -2.6), fov=lerp(44, 28, k))
    L = L + [Luz((7.0, 2.4, -1.4), (150, 180, 240), 3.5, fuerza=0.75)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    q = ease(seg(t, D * 0.3, D * 0.55))
    return img, dict(grain=8, tint=((40, 60, 255), 0.04),
                     overlay=lambda im: grito_nombre(im, "¡CAMILOOO!", p=q, t=t, x=700, y=560, col=(214, 180, 255)))

def cocina(t, D, fi):
    """dentro de la cocina: la mamá de verdad junto al fogón, se voltea asustada y niega con la cabeza; Camilo en la puerta"""
    k = ease(seg(t, 0, D))
    esc, L = mundo(t)
    gira = -0.5 * (1 - ease(seg(t, 0.1, 0.6))) + 0.18 * math.sin(t * 9) * ease(seg(t, D * 0.55, D * 0.7)) * (1 - seg(t, D * 0.85, D))
    cm, _ = madre_finca(esc, -1.6, -2.75, yaw=0.45, t=t, gira=gira, susto=ease(seg(t, 0.3, 0.8)))
    camilo(esc, dict(STAND, a1u=20, a2u=-20), -1.25, -0.25, yaw=math.pi - 0.2, cara="scared")
    o = (lerp(1.3, 1.0, k), 1.5, lerp(-0.6, -0.9, k))
    cam = Camara(ojo=o, mira=(-1.45, 1.3, -2.3), fov=lerp(50, 40, k))
    L = L + [luz_cara(cm, 0.45, col=(255, 190, 130), fuerza=0.5)]
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    return img, dict(grain=7, flash=((255, 255, 255), 0.25) if t < 0.06 else None)

def contesta(t, D, fi):
    c1 = D * 0.36
    if t < c1:                                                     # "¡SOY CAMILO!": grita hacia el cafetal
        k = ease(seg(t, 0, c1))
        esc, L = mundo(t)
        cx, cz = POS_CAMILO
        camilo(esc, dict(STAND, head=-6, a1u=40, a1l=60, a2u=-40, a2l=60), cx, cz, yaw=math.pi / 2 + 0.25)
        cam = Camara(ojo=(lerp(5.0, 4.7, k), 1.55, lerp(2.3, 2.0, k)), mira=(cx, 1.5, cz), fov=lerp(48, 42, k), roll=0.01 * math.sin(t * 6))
        img = fin(esc.render(cam, L + [Luz((cx + 0.9, 1.7, cz + 0.4), (255, 220, 170), 2.5, fuerza=0.8)]), esc, cam, 1.3)
        return img, dict(grain=8, overlay=lambda im: grito_nombre(im, "¡SOY CAMILO!", p=ease(seg(t, 0.05, 0.4)), t=t, y=520))
    k = ease(seg(t, c1, D * 0.82))                                 # sale brincando del cafetal con la cara de su mamá
    esc, L = mundo(t)
    px, pz = lerp(7.8, 4.05, k), lerp(-2.4, 0.95, k)
    yaw = math.atan2(POS_CAMILO[0] - px, POS_CAMILO[1] - pz)
    cp, _ = madre_finca(esc, px, pz, yaw=yaw, t=t, patasola=1.0, salto=brinco(t - c1, 2.2, 0.38) * (1 - seg(t, D * 0.8, D * 0.86)), alto=1.08,
                        sonrisa=lerp(0.6, 1.0, ease(seg(t, D * 0.7, D * 0.85))))
    o = (POS_CAMILO[0] + 0.15, 1.6, POS_CAMILO[1] + 0.05)
    cam = Camara(ojo=o, mira=(cp[0], cp[1] - lerp(0.5, 0.12, k), cp[2]), fov=lerp(44, 40, k), roll=0.02 * math.sin(t * 8))
    L = L + [luz_cara(cp, yaw, col=(170, 200, 255), fuerza=0.75), Luz(frente(cp, yaw, 0.5, dy=-0.5), (255, 60, 60), 2.0, fuerza=0.35 * k)]
    img = fin(esc.render(cam, L), esc, cam, 1.15, 0.88)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.08 * k), flash=((255, 255, 255), 0.4) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

def giro(t, D, fi):
    """a la mañana siguiente: la mamá le sirve el café a Camilo… la cámara baja: debajo de la falda, una sola pierna con pezuña;
    sube otra vez y ella voltea a mirarnos con los ojos rojos"""
    c1 = D * 0.36
    esc, L = mundo(t, dia=1.0, niebla=NIEBLA_DIA, amb=0.35, bombillo=0.0, luz=0.6)
    mx, mz = 1.9, -2.3                                             # plano subjetivo de Camilo, sentado a la mesa
    p_ojos = ease(seg(t, D * 0.78, D * 0.9))
    yaw = -2.4
    cm, _ = madre_finca(esc, mx, mz, yaw=yaw, t=t, una=True, taza=ease(seg(t, 0.0, c1 * 0.8)) * (1 - p_ojos), sonrisa=0.55 * p_ojos,
                        pelo_vivo=0.0, patasola=0.5 * p_ojos)
    if t < c1:
        k = ease(seg(t, 0, c1))
        cam = Camara(ojo=(0.9, 1.2, -3.4), mira=(lerp(1.7, 1.85, k), 1.45, -2.3), fov=lerp(54, 48, k))
    else:
        k = ease(seg(t, c1, D * 0.7))                               # baja hasta el pie… y vuelve a subir a su cara
        k2 = ease(seg(t, D * 0.76, D * 0.9))
        my = lerp(lerp(1.25, 0.2, k), 1.68, k2)
        oy = lerp(lerp(1.2, 0.5, k), 1.6, k2)
        cam = Camara(ojo=(lerp(0.9, 1.15, k2), oy, lerp(-3.4, -3.1, k2)), mira=(mx, my, mz), fov=lerp(lerp(48, 40, k), 30, k2))
    img = fin(esc.render(cam, L + [luz_cara(cm, yaw, fuerza=0.3)]), esc, cam, 1.08, 0.95)
    img = negro(img, seg(t, D * 0.96, D))
    def rot(im):
        d = ImageDraw.Draw(im); p = ease_back(seg(t, 0.1, 0.45))
        if p > 0 and t < c1:
            d.text((W / 2, 1240), tr("A LA MAÑANA SIGUIENTE"), font=font(int(74 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        return im
    return img, dict(grain=7, overlay=rot, tint=((255, 0, 30), 0.1 * p_ojos),
                     flash=((255, 255, 255), 0.3) if D * 0.78 <= t < D * 0.78 + 0.06 else None)

def final(t, D, fi):
    esc, L = mundo(t)
    madre_finca(esc, 6.5 - 0.3 * t, -6.0 + 0.2 * t, yaw=-0.6, t=t, patasola=1.0, salto=brinco(t, 1.6, 0.35))
    cam = Camara(ojo=(1.2, 1.9, 4.5), mira=(5.0, 1.3, -6.0), fov=50)
    img = fin(esc.render(cam, L + [Luz((5.5, 2.5, -4.5), (150, 180, 240), 3.5, fuerza=0.5)]), esc, cam, 1.3)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, finca=finca, voz=voz, cocina=cocina, contesta=contesta, giro=giro, final=final)
PAUSA = dict(arranque=0.1, finca=0.1, voz=0.1, cocina=0.1, contesta=0.25, giro=0.2, final=0.6)
