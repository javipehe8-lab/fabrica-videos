"""LEYENDAS 13 — La Calchona (sur de Chile; el encuentro, en una casa de campo en 1989). Formato: ver leyendas.md"""
import math
from PIL import ImageDraw
from motor import *
from motor3d import *
from escenarios3d import *
from turno3d import _caja_en

G = __import__("guionleyenda13")

def cuarto(t, amb=0.13, **kw):
    esc = escena(niebla=((12, 10, 10), 7.0, 30.0), amb=amb)
    L, pv = cuarto_calchona(esc, t=t, **kw)
    return esc, L, pv

def fuera(t, dia=0.0, **kw):
    cielo = tuple(int(a * (1 - dia) + b * dia) for a, b in zip((18, 24, 46), (190, 170, 170)))
    esc = escena(niebla=(cielo, 12.0, 95.0), amb=0.15 + 0.2 * dia)
    L = casa_campo_cl(esc, t=t, dia=dia, **kw)
    return esc, L

def fin(img, esc, cam, k=1.3, g=0.85):
    return aclarar(etiquetas(img, esc, cam), k, g)

def frente(c, yaw, dist, dx=0.0, dy=0.0):
    return (c[0] + math.sin(yaw) * dist + math.cos(yaw) * dx, c[1] + dy, c[2] + math.cos(yaw) * dist - math.sin(yaw) * dx)

def luz_cara(c, yaw, col=(255, 200, 140), fuerza=1.0, alc=2.4, dy=-0.2):
    """luz de vela fuerte, casi frontal y desde abajo: la cara más clara que el fondo (regla del 10/12)"""
    return Luz(frente(c, yaw, 0.7, dx=0.12, dy=dy), col, alc, fuerza=fuerza)

def yaw_hacia(desde, hacia):
    return math.atan2(hacia[0] - desde[0], hacia[2] - desde[2])

def rotulo_lugar(img, t, linea1, linea2, y=330):
    d = ImageDraw.Draw(img)
    p = ease_back(seg(t, 0.25, 0.65))
    if p > 0:
        fs = int(92 * p) + 1
        tw = d.textlength(tr(linea1), font=font(fs))
        bw = int(110 * p) + 1
        x0 = W / 2 - (tw + 24 + bw) / 2
        d.text((x0, y), tr(linea1), font=font(fs), fill=(255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
        bandera(img, "CL", x0 + tw + 24, y - bw // 3, bw, ondea=1.0, t=t)
        d.text((W / 2, y + 105), tr(linea2), font=font(int(66 * p) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    return img

def rotulo_simple(img, t, txt, y=330, col=(255, 214, 0), t0=0.15, fs=84):
    d = ImageDraw.Draw(img); p = ease_back(seg(t, t0, t0 + 0.35))
    if p > 0:
        d.text((W / 2, y), tr(txt), font=font(int(fs * p) + 1), fill=col, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    return img

MAMA0 = (0.4, -1.75)                 # la mamá delante de la cómoda (el espejo queda detrás, a su izquierda)

# ---------- escenas ----------
def arranque(t, D, fi):
    """fotograma 0: la mamá iluminada por la vela, untándose la crema en la mejilla con el pote en la mano; detrás, en el
    espejo de la cómoda, su reflejo es una cabeza de oveja negra con ojos de brasa que mira a cámara"""
    k = ease(min(1, t / D))
    esc, L, pv = cuarto(t)
    o = (lerp(0.42, 0.45, k), lerp(1.42, 1.42, k), lerp(-0.45, -0.6, k))
    ym = yaw_hacia((MAMA0[0], 0, MAMA0[1]), o) - 0.3
    c, H = mama_calchona(esc, MAMA0[0], MAMA0[1], yaw=ym, y=-0.42, t=t, unta=1.0, pote=1.0, sonrisa=0.0, susto=0.3)
    cc = oveja_espejo(esc, t=t, ojos=0.8 + 0.2 * math.sin(t * 5), boca=0.25 * seg(t, D * 0.5, D * 0.9), s=2.1)
    cam = Camara(ojo=o, mira=(0.72, 1.45, -2.8), fov=lerp(60, 57, k), roll=0.01 * math.sin(t * 0.8))
    L = L + [luz_cara(c, ym, fuerza=1.0), Luz((c[0] + 0.2, c[1] + 0.1, c[2] + 0.5), (255, 210, 170), 1.4, fuerza=0.6), Luz((ESPEJO_CL[0] - 0.1, ESPEJO_CL[1] - 0.1, ESPEJO_CL[2] + 0.7), (255, 190, 130), 1.6, fuerza=0.9)]
    img = fin(esc.render(cam, L), esc, cam, 1.15)
    def rot(im):
        if t < 2.9: im = rotulo_corto(im, G.NOMBRE, G.PAISES[0], regla=G.REGLA0, y=260, t=t, col_regla=(255, 60, 60))
        return im
    return img, dict(grain=8, overlay=rot, tint=((255, 0, 30), 0.03))

def crema(t, D, fi):
    """Matías espía por la puerta entreabierta: su mamá, de perfil ante el espejo, se unta la crema despacio"""
    k = ease(seg(t, 0, D))
    esc, L, pv = cuarto(t)
    c, H = mama_calchona(esc, 0.75, -2.35, yaw=-math.pi / 2 - 0.6, t=t, unta=0.6 + 0.4 * math.sin(t * 2.0) ** 2, pote=1.0, sonrisa=0.0)
    _caja_en(esc, -0.75, 0, -0.75, -0.6, 2.3, -0.6, (60, 42, 30))                                        # marco de la puerta (primer plano)
    cam = Camara(ojo=(lerp(-0.55, -0.45, k), 1.6, lerp(-0.45, -0.7, k)), mira=(0.7, 1.5, -2.35), fov=lerp(50, 44, k))
    L = L + [luz_cara(c, -math.pi / 2 - 0.6, fuerza=0.9, alc=1.8)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=8, overlay=lambda im: rotulo_lugar(im, t, "SUR DE CHILE", "1989"))

def esconde(t, D, fi):
    """Matías, de cara, mete el pote de crema bajo su chaleco; detrás, la cama de la mamá vacía, la ventana abierta y la
    cortina que se mueve; mechones de lana negra en el suelo"""
    k = ease(seg(t, 0, D))
    esc, L, pv = cuarto(t, ventana_abierta=1.0, cortina=1.0)
    for i, (lx, lz) in enumerate(((1.6, -1.0), (1.9, -0.6), (1.3, -0.3), (2.1, -1.4))):
        esc.add(esfera(0.06, LANA_CL, 1), cadena(mover(lx, 0.03, lz), escala(1.0, 0.5, 1.0)), sesgo=0.05)
    sube = ease(seg(t, D * 0.1, D * 0.5))
    p = dict(STAND, head=-4 + 4 * math.sin(t * 1.5), a2u=lerp(10, 55, sube), a2l=lerp(20, 80, sube), a1u=10, a1l=20)
    cab = matias(esc, p, 0.2, -0.2, yaw=0.0 + 0.35, cara="neutral", pote=True)
    o = (lerp(0.55, 0.5, k), lerp(1.55, 1.52, k), lerp(1.4, 1.05, k))
    cam = Camara(ojo=o, mira=(0.1, 1.3, -1.8), fov=lerp(54, 50, k))
    L = L + [Luz((0.9, 1.6, 0.9), (255, 186, 120), 2.8, fuerza=0.8)]
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=8, overlay=lambda im: rotulo_simple(im, t, "NUNCA ESCONDAS LA CREMA", y=330, t0=0.2, fs=70))

def tres(t, D, fi):
    """las tres de la mañana: la casa de campo bajo la luna; ante la puerta, bajo el farol, una oveja negra enorme llora"""
    k = ease(seg(t, 0, D))
    esc, L = fuera(t, luz=0.0, farol=1.0)
    c, H = criatura_calchona(esc, -1.3, 0.85, yaw=math.pi - 0.5 * (1 - seg(t, D * 0.55, D * 0.8)), t=t, ojos=1.0,
                             boca=0.6 * abs(math.sin(t * 3.2)), alto=1.2)
    o = (lerp(-0.2, -0.7, k), lerp(1.7, 1.5, k), lerp(7.5, 4.6, k))
    cam = Camara(ojo=o, mira=(-1.2, 1.0, 0.6), fov=lerp(50, 44, k))
    img = fin(esc.render(cam, L), esc, cam, 1.3)
    return img, dict(grain=9, overlay=lambda im: rotulo_simple(im, t, "3:00 A. M.", y=330, col=(255, 255, 255), fs=92))

def ventana(t, D, fi):
    c1 = D * 0.3
    esc, L, pv = cuarto(t, vela_on=0.0)
    vx, vy, vz = VEN_CL
    H_ = cadena(mover(2.3, vy - 0.05, vz), rot_y(-math.pi / 2 + 0.15), rot_x(-0.12), escala(1.25, 1.25, 0.8))
    boca = 0.25 + 0.75 * seg(t, D * 0.38, D * 0.5) * (0.6 + 0.4 * abs(math.sin(t * 6)))
    if t < c1:                                       # Matías se acerca a la ventana, de espaldas; la cabeza aparece en el vidrio
        k = ease(seg(t, 0, c1))
        matias(esc, dict(STAND, head=-4), lerp(0.8, 1.35, k), -0.9, yaw=math.pi / 2 + 0.1, cara="scared")
        cc = cabeza_oveja(esc, H_, t=t, ojos=ease(seg(t, c1 * 0.4, c1)), boca=0.2)
        cam = Camara(ojo=(lerp(-0.4, -0.1, k), 1.65, lerp(0.9, 0.7, k)), mira=(2.2, 1.5, -1.0), fov=50)
        L = L + [Luz((1.95, 1.5, -1.1), (160, 180, 255), 1.4, fuerza=0.7)]
        img = fin(esc.render(cam, L), esc, cam, 1.3)
        return img, dict(grain=9)
    k = ease(seg(t, c1, D * 0.85))                   # primer plano: la oveja pegada al vidrio, bala con la voz de la mamá
    cc = cabeza_oveja(esc, H_, t=t, ojos=1.0, boca=boca)
    matias(esc, dict(STAND, head=-4), 1.35, -0.9, yaw=math.pi / 2 + 0.1, cara="scared")
    o = (lerp(1.2, 1.45, k), lerp(1.6, 1.55, k), lerp(-0.25, -0.55, k))
    cam = Camara(ojo=o, mira=(2.3, vy - 0.02, vz), fov=lerp(52, 46, k), roll=0.02 * math.sin(t * 7))
    L = L + [Luz((1.95, 1.45, vz - 0.05), (255, 200, 150), 1.6, fuerza=0.9), Luz((1.9, 1.2, vz), (255, 60, 60), 1.4, fuerza=0.4 * k)]
    img = fin(esc.render(cam, L), esc, cam, 1.2)
    img = negro(img, seg(t, D * 0.95, D))
    return img, dict(grain=10, tint=((255, 0, 30), 0.08 * k), flash=((255, 255, 255), 0.35) if t < c1 + 0.08 else None,
                     glitch=0.2 if fi % 7 == 0 else 0.0)

def giro(t, D, fi):
    """al amanecer: Matías, de espaldas, frente al corral; dentro, una oveja negra con el chal rojo de su mamá se voltea…
    primer plano: tiene los ojos castaños de su mamá y le cae una lágrima"""
    c1 = D * 0.5
    esc, L = fuera(t, dia=0.85, luz=0.0, farol=0.0)
    gira = lerp(-1.2, 0.0, ease(seg(t, c1 * 0.5, c1 + 0.5)))
    c, H = criatura_calchona(esc, 6.0, 3.2, yaw=-0.6, t=t, ojos=1.0, humanos=1.0, chal=1.0, gira=gira, lagrima=seg(t, c1 + 0.3, D * 0.9), alto=1.15)
    matias(esc, dict(STAND, head=-8), 3.4, 5.6, yaw=math.pi * 0.72, cara="neutral")
    if t < c1:
        k = ease(seg(t, 0, c1))
        cam = Camara(ojo=(lerp(1.6, 2.0, k), 1.7, lerp(8.2, 7.6, k)), mira=(5.6, 0.9, 3.4), fov=lerp(48, 42, k))
    else:
        k = ease(seg(t, c1, D * 0.85))
        yc = -0.6
        cam = Camara(ojo=frente(c, yc, lerp(1.6, 0.85, k), dx=0.1, dy=0.05), mira=(c[0], c[1] - 0.05, c[2]), fov=46)
    L = L + [luz_cara(c, -0.6, col=(255, 230, 210), fuerza=0.5, dy=0.0)]
    img = fin(esc.render(cam, L), esc, cam, 1.08, 0.95)
    img = negro(img, seg(t, D * 0.96, D))
    def rot(im):
        if t < c1: im = rotulo_simple(im, t, "AL AMANECER", y=330, t0=0.1, fs=80)
        return im
    return img, dict(grain=7, overlay=rot)

def final(t, D, fi):
    esc, L, pv = cuarto(t)
    cc = oveja_espejo(esc, t=t, ojos=1.0, boca=0.2, s=1.55)
    cam = Camara(ojo=(0.3, 1.62, -0.9), mira=(0.8, 1.5, -3.0), fov=52)
    img = fin(esc.render(cam, L + [Luz((ESPEJO_CL[0], ESPEJO_CL[1] - 0.1, ESPEJO_CL[2] + 0.7), (255, 190, 130), 1.6, fuerza=0.8)]), esc, cam, 1.3)
    return img, dict(grain=7, overlay=lambda im: tarjeta_leyenda(im, G.NOMBRE, G.PAISES, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?")))

ESCENA_FN = dict(arranque=arranque, crema=crema, esconde=esconde, tres=tres, ventana=ventana, giro=giro, final=final)
PAUSA = dict(arranque=0.1, crema=0.1, esconde=0.1, tres=0.1, ventana=0.25, giro=0.2, final=0.6)
