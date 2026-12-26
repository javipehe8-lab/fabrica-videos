"""EN ESTE PUEBLO… 8 — Las fotos de grupo (26/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques de noche: mamá en primer plano con su cámara (y detrás de su hombro, su doble sonriendo con los ojos
encendidos), la plaza donde todos se dan la vuelta ante una cámara, la foto de la fiesta con los dos que nadie conocía, la calle donde esos
dos saludan a todos por su nombre, el camino del bosque con tu foto (sales dos veces), la cocina con el flash, la foto de mamá detrás de ti
y el giro: mamá era la que sacaba la foto… y algo te respira en la nuca.
Piezas nuevas en bloques3d.py (sección FOTOS DE BLOQUES). Formato: pueblo.md (datos del 24/12). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from PIL import ImageFilter, ImageEnhance
from motor import *
from bloques3d import *
from bloques3d import _panel, _bx, _osc, _pt

AMENAZA = ("SI MAMÁ SALE DOS VECES", "NO MIRES ATRÁS")               # + "EN ESTE PUEBLO…" arriba
CIELO_AZUL = ((12, 22, 100), (74, 46, 170))                         # datos del 22/12: cielo azul oscuro saturado, nada de gris
CIELO_ALBA = ((30, 22, 90), (210, 110, 130))
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
CALIDA = lambda pos, f=1.0, alc=3.0: Luz(pos, (255, 196, 130), alc, fuerza=f)
VD = 0.12                                                          # VOZ_DELAY de render.py
MAMA = dict(AV_MAMA)
OTRA = dict(AV_MAMA_OTRA)
TU = dict(AV_TU)
TU_DOBLE = dict(AV_TU, cabeza=(236, 196, 160), cara="censo")

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo8", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def _fr(i, n, defecto):
    f = _frases(i) or []
    return f if len(f) >= n else defecto

def R(esc, cam, L, cielo=CIELO_AZUL):
    return render_bloques(esc, cam, L, cielo)

_FOTOS = {}
def foto(nombre, hacer):
    """las fotos (renders 3D recortados en cuadrado) se hacen una vez por proceso"""
    if nombre not in _FOTOS: _FOTOS[nombre] = hacer()
    return _FOTOS[nombre]

def cuadrado(img, cy=None):
    cy = H // 2 if cy is None else cy
    return img.crop((0, cy - W // 2, W, cy + W // 2))

# ---------- las tres fotos de la historia ----------
CAM_FIESTA = Camara(ojo=(0.0, 3.6, 9.5), mira=(0.0, 1.7, 0.0), fov=52)
FORASTEROS_XZ = [(-1.3, 0.4), (1.3, 0.4)]
def _fiesta():
    esc = escena_pueblo_b(amb=0.62)
    L = plaza_b(esc, t=0.0, sil_alto=False)
    for z, y in ((3.0, 3.9), (-1.5, 4.3)): banderines_b(esc, -6.0, 6.0, z, y, t=0.0)
    filas = [(-0.8, 3.6), (0.8, 3.6), (-2.4, 3.3), (2.4, 3.3), (-2.6, 2.0), (0.0, 2.0), (2.6, 2.0)]
    for j, (x, z) in enumerate(filas):
        avatar_bloque(esc, dict(VECINOS[j % len(VECINOS)], cara="sonrisa" if j % 2 else "normal"), x, z, yaw=0.0,
                      pose=dict(brazo=0.9, saluda=j) if j in (2, 6) else None)
    for k, (x, z) in enumerate(FORASTEROS_XZ):
        avatar_bloque(esc, AV_FORASTEROS[k], x, z, yaw=0.0, alto=1.15, cabeza_inc=-0.05)
    img = R(esc, CAM_FIESTA, L + [Luz((0.0, 4.0, 7.5), (255, 240, 220), 11.0, fuerza=1.0), ROJIZA((0.0, 3.0, 1.2), 0.7, 3.5)])
    return cuadrado(img)

CAM_TU = Camara(ojo=(0.0, 2.0, 5.2), mira=(0.0, 1.85, 0.0), fov=40)
def _tu_doble():
    esc = escena_pueblo_b(amb=0.6)
    L = camino_bosque_b(esc, pueblo=False)
    avatar_bloque(esc, TU, 0.25, 1.2, yaw=0.0, pose=dict(brazo=0.9, saluda=1.0))
    avatar_bloque(esc, TU_DOBLE, -0.55, 0.1, yaw=0.15, cabeza_inc=0.1)
    img = R(esc, CAM_TU, L + [Luz((0.0, 2.6, 4.0), (255, 240, 220), 7.0, fuerza=1.0), ROJIZA((-0.5, 2.4, 0.9), 0.7, 2.5)])
    return cuadrado(img)

CAM_COCINA = Camara(ojo=(0.0, 1.95, 0.4), mira=(0.0, 1.8, -4.0), fov=44)
def _cocina_foto():
    esc = escena_pueblo_b(amb=0.62)
    L = cocina_b(esc, t=0.0)
    avatar_bloque(esc, dict(TU, cara="miedo"), 0.3, -2.6, yaw=0.0)
    avatar_bloque(esc, OTRA, -0.5, -3.6, yaw=0.12, alto=1.04, cabeza_inc=0.1)
    img = R(esc, CAM_COCINA, L + [Luz((0.0, 2.0, -0.2), (255, 255, 245), 6.0, fuerza=1.3)])
    return cuadrado(img)

# 1 · fotograma 0: mamá en primer plano con su cámara (cara iluminada por el farol) y, detrás de su hombro, su doble: misma ropa, ojos que
#     brillan y sonrisa demasiado ancha, con luz roja. La calle de casas de colores con las ventanas encendidas detrás
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(0, 2, [0.1, 2.9])
    esc = escena_pueblo_b(amb=0.6)
    L, info = calle_b(esc, t=t, luz=1.0)
    mx, mz = 0.24, 2.0
    acerca = ease(seg(t, fr[1], fr[1] + 1.2))
    ox, oz = -0.36, lerp(0.9, 1.15, acerca)
    avatar_bloque(esc, OTRA, ox, oz, yaw=0.15, alto=1.13, cabeza_inc=0.16, cabeza_yaw=0.1 * math.sin(t * 0.9))
    fl = 1.0 if abs(t - (fr[1] + 0.9)) < 0.07 else 0.15
    _, fp = con_camara(esc, MAMA, mx, mz, yaw=-0.05, flash=fl, cabeza_yaw=0.04 * math.sin(t * 1.3))
    ojo = (lerp(0.0, 0.02, k), 1.85, lerp(mz + 3.0, mz + 2.75, k))
    cam = Camara(ojo=ojo, mira=(-0.02, 2.3, 0.0), fov=42)
    img = R(esc, cam, L + [CALIDA((mx + 0.6, 2.4, mz + 1.3), 0.55, 2.6), Luz((mx - 1.0, 2.8, mz + 1.6), (130, 140, 255), 3.2, fuerza=0.45),
                         ROJIZA((ox - 0.3, 2.3, oz + 0.9), 1.2, 2.4)])
    p = 1.0 - seg(t, D - 0.6, D)
    return img, dict(grain=3, tint=((255, 0, 40), 0.04), flash=((255, 255, 255), 0.45) if fl > 0.5 else None,
                     overlay=lambda im: rotulo_pueblo_b(im, AMENAZA, t, p=p, y=210))

# 2 · bloque 1: la plaza vista desde el que hace la foto: la cámara sube en primer plano… y todos los vecinos se dan la vuelta a la vez.
#     Uno se queda con la cabeza girada del todo, mirándote
VEC_FILA = [(-2.2, 2.6), (-1.1, 2.2), (0.0, 2.7), (1.1, 2.2), (2.2, 2.6)]
def uno(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(1, 2, [0.1, 0.9])
    tv = fr[1] + 1.5                                       # "…todos se dan la vuelta"
    esc = escena_pueblo_b(amb=0.5)
    L = plaza_b(esc, t=t, sil_alto=False)
    for j, (vx, vz) in enumerate(VEC_FILA):
        u = ease(seg(t, tv + 0.08 * j, tv + 0.08 * j + 0.35))
        av = dict(VECINOS[j % len(VECINOS)], cara="normal" if u < 0.5 else "mirada")
        vecino_b(esc, vx, vz, yaw=lerp(0.0, math.pi, u), k=j, av=av, t=t, cabeza_yaw=lerp(0.0, math.pi, u) if j == 2 else 0.0)
    sube = ease(seg(t, fr[1] - 0.1, fr[1] + 0.6))
    ojo = (lerp(-0.9, -0.6, k), 2.5, lerp(11.5, 10.5, k))
    flash = 1.0 if abs(t - (tv + 0.6)) < 0.07 else 0.25
    avatar_bloque(esc, dict(VECINOS[4], cara="sonrisa"), 0.7, 5.8, yaw=math.pi + 0.1, pose=dict(mesa=lerp(0.2, 1.75, sube)))
    cpos = _pt(cadena(mover(0.7, 0, 5.8), rot_y(math.pi + 0.1)), 0.0, lerp(1.0, 1.9, sube), 0.78)
    camara_b(esc, *cpos, yaw=math.pi + 0.1, flash=flash)
    cam = Camara(ojo=ojo, mira=(0.2, 1.5, 1.5), fov=52)
    img = R(esc, cam, L + [CALIDA((0.0, 2.6, 5.0), 0.6, 6.0)] + ([Luz((0.7, 2.0, 4.8), (255, 255, 250), 9.0, fuerza=1.4)] if flash > 0.5 else []))
    return img, dict(grain=3, overlay=lambda im: numero_juego(im, 1, t), flash=((255, 255, 255), 0.4) if flash > 0.5 else None)

# 3 · la foto de la fiesta: la foto instantánea sobre la mesa; todos sonríen bajo los banderines… y detrás, dos que nadie conocía.
#     La cámara se acerca a ellos y los marca en rojo
def _uv(cam, p):
    q = proyectar(cam, p)
    return (q[0] / W, (q[1] - (H - W) / 2) / W)

def foto_esc(t, D, fi):
    fr = _fr(2, 2, [0.1, 2.4])
    tz = fr[1] + 0.2
    ph = foto("fiesta", _fiesta)
    z = ease(seg(t, tz, tz + 1.0))
    fondo = ph.resize((W, W)).resize((W, H)).filter(ImageFilter.GaussianBlur(22))
    fondo = ImageEnhance.Brightness(fondo).enhance(0.32)
    w0, w1 = 900, 1500
    w = lerp(w0, w1, z); m = w * 0.06; fw = w - 2 * m
    fu, fv = _uv(CAM_FIESTA, (0.0, 2.2, 0.4))
    cx0, cy0 = W / 2, 900
    cx = lerp(cx0, W / 2 - (fu - 0.5) * fw - 0 * m, z)
    cy = lerp(cy0, 860 - (m + fv * fw - w * 0.6), z)
    ang = lerp(-4.0, 0.0, z)
    def ov(im):
        im = foto_polaroid(im, ph, cx, cy, w, ang=ang, p=seg(t, 0.0, 0.3) if t < 0.3 else 1.0, pie="FIESTA DEL PUEBLO")
        mk = seg(t, tz + 1.0, tz + 1.3)
        if mk > 0:
            d = ImageDraw.Draw(im)
            for (x, zz) in FORASTEROS_XZ:
                u, v = _uv(CAM_FIESTA, (x, 2.28, zz))
                px = cx - w / 2 + m + u * fw; py = cy - w * 0.6 + m + v * fw
                r = 0.06 * fw * (0.6 + 0.4 * mk)
                d.ellipse((px - r, py - r * 1.15, px + r, py + r * 1.15), outline=(240, 30, 50), width=10)
            d.text((W / 2, 1270), tr("¿QUIÉNES SON?"), font=font(int(96 * ease_back(mk)) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        return im
    return fondo, dict(grain=4, overlay=ov, tint=((255, 0, 30), 0.06 * z))

# 4 · bloque 2: la calle; en la puerta de una casa, los dos de la foto saludan a la vecina que pasa por su nombre… y luego te miran a ti
def dos(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(3, 4, [0.1, 1.0, 2.4, 4.5])
    esc = escena_pueblo_b(amb=0.5)
    L, info = calle_b(esc, t=t, luz=1.0, siluetas=False)
    pz = CASAS_Zb[2]
    gira = ease(seg(t, fr[3] + 0.1, fr[3] + 0.5))
    for j, dz in enumerate((-0.75, 0.75)):
        fx, fzz = -CALLE_X + 1.1, pz + dz
        po = saluda(t, 1.2) if t > fr[2] - 0.2 else None
        avatar_bloque(esc, AV_FORASTEROS[j], fx, fzz, yaw=math.pi / 2 + 0.25 - 0.35 * gira, pose=po, alto=1.06, cabeza_yaw=0.55 * gira)
    vz = lerp(pz + 3.5, pz + 0.6, ease(seg(t, 0.0, fr[2] + 0.4)))
    para = t > fr[2] + 0.4
    avatar_bloque(esc, dict(AV_VECINA, cara="normal"), -0.3, vz, yaw=math.pi + (-0.9 if para else 0.0),
                  pose=None if para else dict(paso=t * 1.6))
    cam = Camara(ojo=(lerp(3.0, 2.7, k), 1.9, lerp(pz + 7.8, pz + 6.8, k)), mira=(-2.0, 1.6, pz - 0.2), fov=50)
    img = R(esc, cam, L + [CALIDA((-CALLE_X + 2.0, 2.6, pz), 0.7, 4.0), ROJIZA((-CALLE_X + 1.6, 2.4, pz + 0.2), 0.5 + 0.6 * gira, 3.0)])
    def ov(im):
        im = numero_juego(im, 2, t)
        if t > fr[2] + 0.1:
            im = hola_juego(im, cam, (-CALLE_X + 1.1, 2.9, pz - 0.75), t, texto="¡HOLA, MARTA!", p=seg(t, fr[2] + 0.1, fr[2] + 0.45))
        if t > fr[3] + 0.4:
            im = hola_juego(im, cam, (-CALLE_X + 1.1, 2.9, pz + 0.75), t, texto="¡HOLA…!", p=seg(t, fr[3] + 0.4, fr[3] + 0.75), borde=(230, 30, 60))
        return im
    return img, dict(grain=3, overlay=ov, tint=((255, 0, 30), 0.07 * gira))

# 5 · bloque 3: en el camino del bosque miras tu foto por encima del hombro: sales dos veces. Y entre tú y la cámara… asoma el otro
def tres(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(4, 3, [0.1, 1.0, 4.1])
    esc = escena_pueblo_b(amb=0.5)
    L = camino_bosque_b(esc, t=t, pueblo=False)
    avatar_bloque(esc, TU, 0.0, 1.0, yaw=math.pi, pose=dict(mesa=1.0), cabeza_inc=0.3)
    asoma = ease(seg(t, fr[2] - 0.2, fr[2] + 0.5))
    if asoma > 0:
        avatar_bloque(esc, TU_DOBLE, lerp(-1.0, -0.05, asoma), 2.6, yaw=lerp(0.7, 0.35, asoma), cabeza_inc=0.12)
    cam = Camara(ojo=(lerp(0.75, 0.6, k), 2.25, lerp(4.4, 4.1, k)), mira=(-0.05, 1.3, -1.0), fov=56)
    img = R(esc, cam, L + [Luz((0.3, 2.0, 2.2), (255, 230, 200), 3.0, fuerza=0.6), ROJIZA((-1.0, 2.2, 3.6), 0.9 * asoma, 2.6)])
    ph = foto("tu_doble", _tu_doble)
    pp = seg(t, fr[1] - 0.1, fr[1] + 0.3)
    def ov(im):
        im = numero_juego(im, 3, t)
        if pp > 0: im = foto_polaroid(im, ph, W / 2 + 40 + 130 * asoma, 1020 - 120 * asoma, 640, ang=3.0, p=pp)
        return im
    return img, dict(grain=3, overlay=ov, tint=((255, 0, 30), 0.1 * asoma), glitch=0.2 if abs(t - fr[2] - 0.2) < 0.1 and fi % 2 == 0 else 0.0)

# 6 · la cocina, de noche: mamá te hace una foto con la cámara delante de la cara… flash. En el destello, detrás de ti, hay alguien
def cocina(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(5, 2, [0.1, 2.9])
    tf = fr[1] + 0.2
    destello = 0 <= t - tf < 0.2
    esc = escena_pueblo_b(amb=0.5)
    L = cocina_b(esc, t=t, luz=0.7)
    avatar_bloque(esc, dict(TU, cara="sonrisa"), 0.4, -3.9, yaw=-0.45, pose=dict(brazo=0.9, saluda=t))
    if destello: avatar_bloque(esc, OTRA, -0.15, -4.4, yaw=-0.3, alto=1.06, cabeza_inc=0.12)
    _, fp = con_camara(esc, MAMA, -0.5, -1.9, yaw=2.7, alta=True, flash=1.0 if destello else 0.2)
    cam = Camara(ojo=(lerp(2.5, 2.3, k), 2.1, lerp(-0.55, -0.7, k)), mira=(-0.05, 1.55, -2.85), fov=70)
    img = R(esc, cam, L + ([Luz(fp, (255, 255, 250), 6.0, fuerza=0.9), ROJIZA((0.6, 2.4, -3.6), 0.8, 2.5)] if destello else []))
    return img, dict(grain=3, flash=((255, 255, 255), 0.5 * (1 - (t - tf) / 0.2)) if destello else None)

# 7 · giro: la foto de la cocina en grande: tú… y detrás de ti, mamá, sonriendo. Luego la foto baja y mamá, con la cámara en las manos,
#     te mira con miedo: "Hijo… no te des la vuelta."
def giro(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(6, 3, [0.1, 2.95, 3.8])
    baja = ease(seg(t, fr[1] - 0.35, fr[1] + 0.25))
    esc = escena_pueblo_b(amb=0.5)
    L = cocina_b(esc, t=t, luz=0.85)
    mira_te = ease(seg(t, fr[1] - 0.3, fr[1] + 0.2))
    con_camara(esc, dict(MAMA, cara="miedo" if mira_te > 0.5 else "normal"), 0.0, -2.4, yaw=0.0, cabeza_inc=lerp(0.45, 0.0, mira_te))
    cam = Camara(ojo=(lerp(0.15, 0.08, k), 1.95, lerp(0.5, 0.0, k)), mira=(0.0, 1.9, -2.4), fov=46)
    img = R(esc, cam, L + [CALIDA((0.5, 2.2, -0.9), 0.6, 2.6)])
    ph = foto("cocina", _cocina_foto)
    def ov(im):
        if baja < 1:
            im = foto_polaroid(im, ph, W / 2, lerp(930, 2300, baja), lerp(980, 700, baja), ang=lerp(-2.0, 8.0, baja), p=seg(t, 0.0, 0.3) if t < 0.3 else 1.0)
        return im
    return img, dict(grain=3, overlay=ov, tint=((255, 0, 30), 0.06 * mira_te))

# 8 · por qué: el contraplano desde la cámara de mamá: tú, con miedo… y detrás de ti, en la penumbra, la otra mamá se inclina hasta tu
#     nuca con los ojos encendidos y la sonrisa ancha
def razon(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(7, 3, [0.1, 2.0, 3.65])
    tn = fr[2] + 0.45                                      # "…te respira en la nuca"
    esc = escena_pueblo_b(amb=0.42)
    parpadeo = 0.15 if (fr[1] < t < fr[1] + 0.5 and fi % 4 < 2) else 1.0
    L = cocina_b(esc, t=t, luz=lerp(0.8, 0.35, seg(t, fr[1], fr[2])) * parpadeo)
    avatar_bloque(esc, dict(TU, cara="miedo"), 0.0, -3.0, yaw=0.0, cabeza_yaw=0.1 * math.sin(t * 7) * seg(t, fr[1], fr[2]))
    se = ease(seg(t, fr[1] - 0.2, tn))
    avatar_bloque(esc, OTRA, lerp(-0.5, -0.62, se), lerp(-4.2, -3.6, se), yaw=0.3, alto=1.05, cabeza_inc=lerp(0.1, 0.42, se), cabeza_yaw=lerp(0.0, 0.35, se))
    ojo = (lerp(0.15, 0.05, k), 1.95, lerp(0.9, 0.4, k))
    camara_b(esc, ojo[0] + 0.55, 1.45, ojo[2] - 0.8, yaw=math.pi - 0.2, s=0.6, flash=0.2)
    cam = Camara(ojo=ojo, mira=(-0.25, 1.95, -3.2), fov=lerp(50, 44, k))
    img = R(esc, cam, L + [ROJIZA((-0.4, 2.6, -2.6), 0.25 + 0.9 * seg(t, fr[2] - 0.3, tn), 2.6), CALIDA((0.4, 2.2, -1.6), 0.5, 2.2)])
    return img, dict(grain=4, tint=((255, 0, 30), 0.04 + 0.12 * seg(t, fr[2], tn)), flash=((255, 255, 255), 0.35) if abs(t - tn) < 0.06 else None,
                     glitch=0.25 if abs(t - tn) < 0.15 and fi % 2 == 0 else 0.0)

# 9 · cierre: la plaza con los banderines de la fiesta al amanecer; encima, la tarjeta
def final(t, D, fi):
    esc = escena_pueblo_b(amb=0.5)
    L = plaza_b(esc, t=t, sil_alto=False)
    for z, y in ((3.0, 3.9), (-1.5, 4.3)): banderines_b(esc, -6.0, 6.0, z, y, t=t)
    cam = Camara(ojo=(1.5, 4.5 - t * 0.2, 9.5), mira=(0.0, 1.5, 0.0), fov=56)
    img = R(esc, cam, L, CIELO_ALBA)
    return img, dict(grain=3, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, foto=foto_esc, dos=dos, tres=tres, cocina=cocina, giro=giro, razon=razon, final=final)
PAUSA = dict(arranque=0.1, uno=0.12, foto=0.12, dos=0.12, tres=0.12, cocina=0.15, giro=0.3, razon=0.35, final=1.2)
