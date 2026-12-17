"""EN ESTE PUEBLO… 4 — El censo (17/12/2026). Estilo BLOKITOS (juego de bloques INVENTADO, diseño 100 % propio).
Todo el pueblo es un mundo de bloques de noche: la calle con el del censo en primer plano (y el que sobra detrás), tu puerta con la familia
en fila, el del censo visto desde el umbral con su hoja, la plaza del pozo, la calle desde arriba con una silueta de más en cada ventana,
tu cena de Nochebuena con cuatro sillas, el giro en la mesa y el del censo que se va por la calle.
Piezas nuevas en bloques3d.py (sección CENSO DE BLOQUES). Formato: pueblo.md (datos del 16/12: la persona y la amenaza en el fotograma 0,
rótulo = la regla con la consecuencia en amarillo). LÍMITES: bloques.md."""
import json, math, os
import numpy as np
from motor import *
from bloques3d import *
from bloques3d import _panel, _bx, _osc, _pt

AMENAZA = ("SI CUENTA UNO DE MÁS", "NO LO CORRIJAS")     # + "EN ESTE PUEBLO…" arriba
CIELO_ALBA = ((30, 22, 80), (200, 100, 120))
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)
ROJO_UI = (255, 90, 110)
VD = 0.12                                                 # VOZ_DELAY de render.py

def _frases(i):
    try:
        return [f["start"] + VD for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vozpueblo4", "tiempos.json"),
                                                      encoding="utf-8"))[i]["frases"]]
    except Exception:
        return None

def _fr(i, n, defecto):
    f = _frases(i) or []
    return f if len(f) >= n else defecto

def R(esc, cam, L, cielo=CIELO_PUEBLO):
    return render_bloques(esc, cam, L, cielo)

def _cartel(im, txt, q, y=520, col=ROJO_UI, fs=50):
    """cartel de juego (panel morado con borde) que entra con rebote"""
    if q <= 0: return im
    hw = 20 + ImageDraw.Draw(im).textlength(txt, font=fj(fs)) / 2 + 30
    im = _panel(im, (540 - hw * q, y - 60, 540 + hw * q, y + 60), 30, fill=(14, 10, 34, 220), outline=(255, 255, 255, 120), width=4)
    ImageDraw.Draw(im).text((540, y), txt, font=fj(int(fs * q) + 1), fill=col, anchor="mm")
    return im

def _mira(ojo, pos):
    return math.atan2(ojo[0] - pos[0], ojo[2] - pos[2])

def negro_b(img, k):
    if k <= 0: return img
    return Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), clamp(k))

FAM_VECINA = [AV_PAPA, AV_MAMA, AV_HERMANA]               # una familia cualquiera (bloques 1 y 2)
FAM_POZO = [dict(AV_PAPA, torso=(90, 140, 50)), dict(AV_MAMA, torso=(50, 200, 180), brazos=(50, 200, 180)), dict(AV_HERMANA, torso=(160, 90, 230), gorra=None)]

# 1 · fotograma 0: el del censo en primer plano, la cara iluminada por su vela, sonriéndote; detrás, en la calle apagada,
#     el que sobra (alto, cara hueca, luz roja) con su "+1" encima
def arranque(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.3)
    casas = {i: dict(luz=0.14, sil=((), ())) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas, luz=0.35, faroles=(1,))
    vx, vz = -0.55, 3.0
    vi, lv = censista_b(esc, vx, vz, 0.0, t=t, cabeza_inc=lerp(0.04, -0.04, k))
    hx, hz = 0.85, lerp(-1.2, -0.8, k)
    habitante_b(esc, hx, hz, yaw=-0.35, alto=1.3)
    ojo = (vx + 0.08, 2.15, vz + 0.33 + lerp(2.05, 1.9, k))
    cam = Camara(ojo=ojo, mira=(vx + 0.2, 2.45, vz - 4.0), fov=52)
    img = R(esc, cam, L + [lv, Luz((vx + 0.1, 1.55, vz + 0.9), (255, 170, 90), 2.2, fuerza=0.75), Luz((vx - 1.5, 3.5, vz + 1.0), (120, 130, 255), 3.0, fuerza=0.5),
                           ROJIZA((hx - 0.3, 2.6, hz + 1.4), 1.1, 4.0)])
    p = 1.0 - seg(t, D - 0.6, D)
    return img, dict(grain=3, tint=((255, 0, 40), 0.05), overlay=lambda im: rotulo_pueblo_b(im, AMENAZA, t, p=p, y=210))

# 2 · bloque 1: tu puerta abierta; la familia en fila delante; el del censo (de espaldas, por encima del hombro) cuenta con el dedo: 1, 2, 3
def uno(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.42)
    suelo_b(esc, z0=16, z1=-30, calle=(-20.0, 20.0)); cielo_b(esc, luna_pos=(14, 26, -60))
    info = casa_b(esc, 0.0, -1.5, 0.0, col=COLS_CASA[1], tejado=TEJADOS[1], col_cort=CORTINAS[2], sil=((), ()), t=t)
    puerta_abierta_b(esc, info["M"], 0.0, 1.0)
    casa_b(esc, -7.2, -3.0, 0.35, col=COLS_CASA[5], tejado=TEJADOS[3], luz=0.5, t=t)
    casa_b(esc, 7.2, -3.0, -0.35, col=COLS_CASA[2], tejado=TEJADOS[4], luz=0.5, t=t)
    fam = ((-1.15, 0.35, 1.0), (0.0, 0.45, 1.0), (1.05, 0.4, 0.74))
    for (x, z, al), av in zip(fam, FAM_VECINA):
        avatar_bloque(esc, av, x, z, yaw=0.0, alto=al)
    cx, cz = 0.9, 3.7
    _, lv = censista_b(esc, cx, cz, math.pi, t=t)
    cam = Camara(ojo=(lerp(3.6, 3.2, k), lerp(3.6, 3.3, k), lerp(8.4, 7.6, k)), mira=(0.0, 1.4, 0.0), fov=52)
    img = R(esc, cam, [Luz((10, 30, -10), (150, 150, 255), 120, fuerza=0.5), lv, Luz(info["farol"], (255, 190, 110), 7.0, fuerza=0.9),
                       Luz((0.0, 2.2, 2.2), (255, 200, 140), 4.0, fuerza=0.6)])
    fr = _fr(1, 3, [0.1, 0.8, 2.2])
    for j, ((x, z, al), _) in enumerate(zip(fam, FAM_VECINA)):
        if t > fr[2] + 0.35 + j * 0.45: img = placa(img, cam, (x, 2.45 * al + 0.35, z), str(j + 1), AMARILLO, size=56, minimo=60)
    return img, dict(grain=3, overlay=lambda im: numero_juego(im, 1, t))

# 3 · bloque 2: desde tu umbral, el del censo te mira desde arriba; su hoja dice 4 personas… y sois 3. Firma y la puerta se cierra
def dos(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    casas = {i: dict(luz=0.5) for i in range(10, 16)}
    L, info = calle_b(esc, t=t, casas=casas, luz=0.6, faroles=(0, 1))
    cx, cz = -1.7, 0.2
    _, lv = censista_b(esc, cx, cz, -math.pi / 2 - 0.35, t=t, cabeza_inc=0.1)
    cam = Camara(ojo=(-4.0, lerp(1.0, 1.1, k), lerp(-1.1, -0.9, k)), mira=(-1.7, 1.75, 0.35), fov=lerp(56, 50, k))
    img = R(esc, cam, L + [lv, Luz((cx - 1.2, 2.2, cz - 0.6), (255, 170, 90), 2.8, fuerza=0.8)])
    fr = _fr(2, 4, [0.1, 0.8, 2.3, 3.4])
    tf = fr[3] if len(fr) > 3 else fr[-1] + 0.8
    def ov(im):
        im = numero_juego(im, 2, t)
        q = ease_back(seg(t, fr[1] - 0.1, fr[1] + 0.25))
        im = hoja_censo(im, q, casa="CASA 7", nombres=("PAPÁ", "MAMÁ", "HIJA"), total=4, total_mal=True, firma=seg(t, tf, tf + 0.7), y=1260, t=t)
        return puerta_cierra(im, seg(t, D - 0.75, D - 0.1))
    return img, dict(grain=3, overlay=ov, tint=((255, 0, 30), 0.06 * seg(t, fr[1], fr[1] + 0.5)))

# 4 · la plaza del pozo, desde arriba: la familia de junto al pozo dice "somos 3"; él sonríe, tacha a uno… y uno deja de estar
def pozo(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.42)
    L = plaza_b(esc, t=t, sil_alto=False, luz=0.5)
    fr = _fr(3, 3, [0.1, 1.5, 2.6])
    tt = fr[2] + 0.35
    ap = seg(t, tt, tt + 0.35)
    fam = ((-7.4, -3.55), (-7.4, -2.5), (-7.4, -1.45))
    for j, ((x, z), av) in enumerate(zip(fam, FAM_POZO)):
        if j == 1 and (ap >= 1 or (ap > 0 and fi % 2 == 0)): continue
        avatar_bloque(esc, av, x, z, yaw=math.pi / 2, alto=0.78 if j == 2 else 1.0)
    _, lv = censista_b(esc, -5.0, -2.5, -math.pi / 2, t=t)
    cam = Camara(ojo=(lerp(-0.6, -1.6, k), lerp(5.6, 4.8, k), lerp(5.2, 4.0, k)), mira=(-7.0, 0.4, -2.5), fov=lerp(50, 44, k))
    img = R(esc, cam, L + [lv, Luz((-6.0, 3.0, 0.5), (255, 190, 110), 6.0, fuerza=0.7)])
    def ov(im):
        qs = ease_back(seg(t, 0.25, 0.55)) if t < fr[1] + 0.2 else 0.0
        im = _cartel(im, tr("SOMOS 3"), qs, y=330, col=(255, 255, 255), fs=58)
        q = ease_back(seg(t, fr[1] - 0.1, fr[1] + 0.2))
        return hoja_censo(im, q, casa="CASA 2", nombres=("PADRE", "MADRE", "HIJA"), tachar={1: tt}, y=1180, t=t)
    return img, dict(grain=3, overlay=ov, flash=((255, 255, 255), 0.35) if 0 < ap < 0.3 else None,
                     glitch=0.3 if 0 < ap < 0.8 and fi % 2 == 0 else 0.0, tint=((255, 0, 30), 0.1 * ap))

# 5 · bloque 3: el pueblo desde arriba; en cada ventana, junto a cada familia… una silueta de más
def tres(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    ap = seg(t, D * 0.35, D * 0.55)
    casas = {}
    for i in list(range(6)) + list(range(10, 16)):
        extra = ap >= 1 or (ap > 0 and (i + fi) % 3 == 0)
        a, b = ((-0.22, "v"), (0.22, "alto")) if extra else ((0.0, "v"), None)
        casas[i] = dict(sil=((a,) + ((b,) if b else ()), ((0.2, "v"),) + (((-0.22, "alto"),) if extra else ())))
    L, info = calle_b(esc, t=t, casas=casas, luz=0.9)
    cam = Camara(ojo=(lerp(0.9, 0.5, k), 2.3, lerp(4.0, -0.5, k)), mira=(-4.6, 1.9, lerp(-4.0, -8.0, k)), fov=54)
    img = R(esc, cam, L)
    return img, dict(grain=3, overlay=lambda im: numero_juego(im, 3, t), tint=((255, 0, 30), 0.06 * ap))

# 6 · tu cena: mamá, papá y tu hermana detrás de la mesa… y tú, en la silla de la cabecera. Contó cuatro: 1, 2, 3, 4
CENA_FAM = ((0.0, AV_MAMA, {}), (-1.3, AV_PAPA, {}), (1.3, AV_HERMANA, dict(alto=0.78)))
TU_SILLA = (2.9, -2.1)

def cena(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.45)
    L, info = comedor_b(esc, familia=[(x, av, dict(kw)) for x, av, kw in CENA_FAM], t=t, extra=dict(ocupa=AV_TU, vapor=False),
                        col_pared=(120, 190, 230), col_mantel=(180, 30, 50), arbol=True)
    cam = Camara(ojo=(lerp(0.2, 0.5, k), lerp(2.4, 2.2, k), lerp(4.4, 3.6, k)), mira=(0.6, 1.3, -2.4), fov=56)
    img = R(esc, cam, L)
    fr = _fr(5, 3, [0.1, 1.9, 3.4])
    marcas = [(fr[1] + 0.05, (0.0, 2.45, -3.15), "1 · " + tr("MAMÁ")), (fr[1] + 0.5, (-1.3, 2.45, -3.15), "2 · " + tr("PAPÁ")),
              (fr[1] + 0.95, (1.3, 1.85, -3.15), "3 · " + tr("HERMANA")), (fr[2] + 0.05, (TU_SILLA[0] + 0.05, 2.45, TU_SILLA[1]), "4 · " + tr("TÚ"))]
    for (ta, pos, txt) in marcas:
        if t > ta: img = placa(img, cam, pos, txt, NARANJA if "4" in txt else AMARILLO, size=40, minimo=40)
    return img, dict(grain=3, overlay=lambda im: _cartel(im, tr("PERSONAS:") + " 4", ease_back(seg(t, 0.6, 0.9)), y=330, col=AMARILLO, fs=58))

# 7 · giro: por encima de tu hombro; buscas al que sobra… la familia gira la cabeza hacia ti, con los ojos encendidos.
#     "Hijo… tú eras el de más." La hoja del año pasado: 3 personas… +1
def giro(t, D, fi):
    k = ease(min(1, t / D))
    fr = _fr(6, 2, [0.1, 1.7])
    tm = fr[1]
    gira = ease(seg(t, 0.9, 1.7))
    ojos = t > tm - 0.1
    ojo = (lerp(4.2, 3.7, k), lerp(2.35, 2.2, k), lerp(0.3, -0.3, k))
    esc = escena_pueblo_b(amb=0.4)
    fam = []
    for x, av, kw in CENA_FAM:
        kw = dict(kw); kw["cabeza_yaw"] = gira * _mira(ojo, (x, 0, -3.15))
        fam.append((x, dict(av, cara="mirada") if ojos else av, kw))
    L, info = comedor_b(esc, familia=fam, t=t, extra=dict(ocupa=AV_TU, vapor=False), col_pared=(120, 190, 230), col_mantel=(180, 30, 50),
                        arbol=True, lampara=lerp(1.0, 0.35, seg(t, tm - 0.3, tm + 0.3)))
    cam = Camara(ojo=ojo, mira=(lerp(-0.2, 0.0, k), lerp(1.45, 1.7, k), -3.0), fov=lerp(54, 40, k))
    img = R(esc, cam, L + [ROJIZA((0.0, 2.2, -1.0), 0.6 * seg(t, tm, tm + 0.4), 4.0)])
    def ov(im):
        q = ease_back(seg(t, tm + 1.0, tm + 1.3))
        return hoja_censo(im, q, casa="AÑO PASADO", nombres=("MAMÁ", "PAPÁ", "HERMANA"), total=None,
                          sello="+1 = TÚ" if t > tm + 1.5 else None, y=1150, t=t)
    return img, dict(grain=4, tint=((255, 0, 30), 0.14 * seg(t, tm, tm + 0.5)), overlay=ov,
                     flash=((255, 255, 255), 0.35) if abs(t - tm) < 0.06 else None, glitch=0.25 if abs(t - tm) < 0.15 and fi % 2 == 0 else 0.0)

# 8 · por qué: el del censo se va calle arriba con su vela; sobre cada puerta aparece un "+1"… y gira la cabeza del todo hacia ti
def razon(t, D, fi):
    k = ease(min(1, t / D))
    esc = escena_pueblo_b(amb=0.36)
    casas = {i: dict(luz=0.4, sil=((), ())) for i in list(range(6)) + list(range(10, 16))}
    L, info = calle_b(esc, t=t, casas=casas, luz=0.5, faroles=(0, 1, 2))
    fr = _fr(7, 2, [0.1, 1.9])
    cz = lerp(-1.0, -4.2, t / D)
    vuelta = ease(seg(t, fr[1] + 0.6, fr[1] + 1.3))
    _, lv = censista_b(esc, 0.3, cz, math.pi, t=t, paso=None if vuelta > 0 else t * 0.6, cabeza_yaw=math.pi * vuelta)
    cam = Camara(ojo=(lerp(0.9, 0.7, k), 1.9, lerp(7.5, 5.5, k)), mira=(0.2, 2.3, -14.0), fov=54)
    img = R(esc, cam, L + [lv])
    orden = [0, 10, 1, 11, 2, 12, 3, 13]
    for j, i in enumerate(orden):
        if t > fr[1] + 0.1 + j * 0.15 and info.get(i):
            px, py, pz = info[i]["puerta"]
            img = placa(img, cam, (px, 3.0, pz), "+1", (255, 60, 80), size=52, minimo=44)
    return img, dict(grain=4, tint=((255, 0, 30), 0.05 + 0.08 * vuelta), overlay=lambda im: negro_b(im, 0.0))

# 9 · cierre: la plaza del pozo al amanecer
def final(t, D, fi):
    esc = escena_pueblo_b(amb=0.5)
    L = plaza_b(esc, t=t, sil_alto=False, luz=0.3)
    a = 0.4 + t * 0.05
    cam = Camara(ojo=(16.0 * math.sin(a), 7.0, 16.0 * math.cos(a)), mira=(0.0, 2.0, -4.0), fov=58)
    img = R(esc, cam, L, CIELO_ALBA)
    return img, dict(grain=3, overlay=lambda im: tarjeta_pueblo_b(im, t))

ESCENA_FN = dict(arranque=arranque, uno=uno, dos=dos, pozo=pozo, tres=tres, cena=cena, giro=giro, razon=razon, final=final)
PAUSA = dict(arranque=0.1, uno=0.1, dos=0.1, pozo=0.12, tres=0.1, cena=0.1, giro=0.25, razon=0.25, final=1.2)
