"""Si oyes esto a las 3AM — 75: "Mamá cuenta hasta diez". Mamá duerme abrazada a ti; a las tres, desde el armario
entreabierto, su voz cuenta como cuando juegan a las escondidas. Pista: tú siempre te escondes bajo la cama. La sacudes y no
despierta ("siete… ocho…"); te metes bajo la cama, como siempre. "Nueve… diez": el armario se abre, vacío. Giro: a tu lado,
bajo la cama, la copia gris de mamá te sonríe: "Te encontré".
Piezas nuevas reutilizables: cuarto_armario (cuarto de noche visto de lado: la cama a la izquierda con almohada, mamá y tú
abrazados bajo la cobija y el hueco oscuro de debajo de la cama; a la derecha un armario de dos puertas con la derecha
entreabierta, y lo que haya dentro queda tapado por las puertas), copia_mama (cara_mama de la 52 en gris, sonrisa
demasiado ancha y ojos en blanco, de pie con camisón), mama_tapa_ojos (mamá de pie contando con las manos en los ojos)."""
import math
from PIL import ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am48 import cara_vc
from escenas3am51 import _luces_multi
from escenas3am52 import cara_mama, PIJ_L, PIELM
from escenas3am66 import mano_larga

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 200, 140)
FRIO = (150, 170, 255)
PARED = (96, 110, 150)
PISO = (104, 76, 58)
MADERA = (150, 98, 62)
COBIJA = (214, 120, 80)
SABANA = (236, 236, 242)
NEGRO = (6, 5, 9)
PIJ_G = (120, 116, 132)          # el camisón de la copia, apagado

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

SUELO = 1600
CT, CB = 1170, 1330              # colchón: arriba y abajo (debajo, el hueco hasta el suelo)
BX0, BX1 = -200, 660             # la cama de izquierda a derecha
MC, MR = (250, 1035), 135        # mamá en la almohada
YC, YR = (478, 1092), 100        # tú
AX0, AX1, AY0 = 620, 1090, 430   # el armario
AMID = 800                       # donde se juntan las dos puertas
KC, KR = (882, 800), 112         # la copia dentro del armario
UC, UR = (250, 1478), 78         # tú, debajo de la cama
UK, UKR = (450, 1476), 80        # la copia, debajo de la cama

# ---------- piezas ----------
def copia_mama(F, c, r, t, ancha=0.9, blancos=1.0, habla=0.0, cuerpo=True, piso=SUELO):
    """mamá gris: camisón hasta el suelo, sonrisa demasiado ancha y ojos en blanco (blancos 0-1)"""
    hx, hy = c
    if cuerpo:
        F.poly([(hx - r * 1.5, hy + r * 2.0), (hx + r * 1.5, hy + r * 2.0), (hx + r * 1.85, piso), (hx - r * 1.85, piso)], fill=PIJ_G)
    cara_mama(F, c, r, t, ropa="pijama", sonrisa=0.0, ancha=ancha, habla=habla, ojos=1.0, gris=1.0, ojos_vivos=False, cuerpo=True)
    if blancos > 0:
        for s_ in (-1, 1):
            F.ellipse((hx + s_ * r * 0.32, hy + r * 0.04), r * 0.18, r * 0.2 * blancos, fill=(236, 240, 232))

def mama_tapa_ojos(F, c, r, t, piso=SUELO):
    """mamá de pie, de frente, con las dos manos tapándose los ojos (contando) y sonriendo"""
    hx, hy = c
    F.poly([(hx - r * 1.5, hy + r * 2.0), (hx + r * 1.5, hy + r * 2.0), (hx + r * 1.8, piso), (hx - r * 1.8, piso)], fill=PIJ_L)
    cara_mama(F, c, r, t, ropa="pijama", sonrisa=0.9, habla=0.0)
    for s_ in (-1, 1):
        sh = (hx + s_ * r * 1.4, hy + r * 2.1)
        el = (hx + s_ * r * 1.5, hy + r * 1.35)
        hnd = (hx + s_ * r * 0.3, hy + r * 0.02)
        F.line([sh, el, hnd], _osc(PIJ_L, 0.9), r * 0.36)
        F.ellipse(hnd, r * 0.3, r * 0.22, fill=PIELM, outline=_osc(PIELM, 0.7), w=r * 0.02)

def armario(F, t, aj=1.0, dentro=None, noche=1.0, mano=0.0):
    """armario de dos puertas; aj 0-1: cuánto se abre la puerta derecha (1 = entreabierta, 2 = abierta del todo).
    dentro: kwargs de copia_mama (se dibuja detrás de las puertas); mano 0-1: la mano gris agarra el canto de la puerta"""
    m = _mix(MADERA, (34, 30, 44), 0.6 * noche)
    F.rect(AX0 - 20, AY0 - 40, AX1 + 20, AY0, fill=_osc(m, 0.8))                                        # cornisa
    F.rect(AX0, AY0, AX1, SUELO, fill=NEGRO)                                                           # el hueco negro
    if dentro is not None: copia_mama(F, KC, KR, t, **dentro)
    F.rect(AX0, AY0, AMID, SUELO - 10, fill=m, outline=_osc(m, 0.6), w=6)                              # puerta izquierda
    F.rect(AX0 + 40, AY0 + 50, AMID - 40, 900, outline=_osc(m, 0.75), w=6)
    F.rect(AX0 + 40, 960, AMID - 40, SUELO - 60, outline=_osc(m, 0.75), w=6)
    F.circle((AMID - 30, 1010), 12, fill=(200, 180, 120))
    g = 190 * aj
    x0 = AMID + g
    if x0 < AX1 + 200:                                                                                 # la puerta derecha, de canto
        w_ = max(40, (AX1 - AMID) * (1 - 0.55 * min(aj, 1.8) / 1.8))
        F.poly([(x0, AY0 - 20 * min(aj, 1)), (x0 + w_, AY0 - 60 * min(aj, 1)), (x0 + w_, SUELO + 40 * min(aj, 1)), (x0, SUELO - 10)],
               fill=_osc(m, 1.12), outline=_osc(m, 0.6), w=6)
    if mano > 0:                                                                                       # la mano gris en el canto
        mano_larga(F, (AMID + 30, 930), 95, gris=1.0, abre=lerp(0.6, 1.0, mano), t=t, pulsera=False, ang=-95)

def cuarto_armario(t, cam, noche=1.0, aj=1.0, dentro=None, mano=0.0, mama=None, tu=None, abrazo=1.0, bajo=None, bajo_copia=None,
                   sacude=0.0, mano_copia=0.0):
    """el cuarto de lado. mama/tu: kwargs de cara_mama / cara_vc en la cama (None = no está); bajo: kwargs de cara_vc para ti
    debajo de la cama; bajo_copia: kwargs de copia_mama (sin cuerpo) a tu lado debajo de la cama; sacude: tu mano en su hombro"""
    F = Frame(gradient((34, 34, 52), (14, 14, 22)), cam)
    pared = _mix((206, 196, 170), _mix(PARED, (30, 36, 60), 0.5), noche)
    F.rect(-2000, -2000, 3000, SUELO, fill=pared)
    rnd = random.Random(8)
    for i in range(30):                                                                                # papel tapiz de lunitas
        x, y = rnd.uniform(-500, 1500), rnd.uniform(-300, 1500)
        F.circle((x, y), 8, fill=_osc(pared, 1.1))
    F.rect(-2000, SUELO, 3000, 4000, fill=_mix(PISO, (30, 26, 40), 0.55 * noche))
    # ventana con luna, a la izquierda, arriba
    F.rect(-170, 420, 230, 820, fill=_mix((150, 200, 255), (20, 26, 50), noche), outline=(236, 232, 222), w=16)
    F.line([(30, 420), (30, 820)], (236, 232, 222), 12); F.line([(-170, 620), (230, 620)], (236, 232, 222), 12)
    if noche > 0.5: F.circle((120, 520), 44, fill=(240, 240, 220))
    armario(F, t, aj=aj, dentro=dentro, noche=noche, mano=mano)
    # la cama: hueco de abajo, cabecera, colchón
    F.rect(BX0, CB, BX1, SUELO, fill=_mix((40, 30, 30), NEGRO, noche))
    if bajo is not None: cara_vc(F, UC, UR, t, "tu", noche=noche * 0.6, **bajo)
    if bajo_copia is not None:
        copia_mama(F, UK, UKR, t, cuerpo=False, **bajo_copia)
        if mano_copia > 0:                                                                             # su mano, en tu hombro
            mano_larga(F, (lerp(UK[0] - 40, UC[0] + 70, ease(mano_copia)), UC[1] + 95), 60, gris=1.0, abre=1.0, t=t, pulsera=False, ang=-60)
    made = _mix(MADERA, (50, 40, 48), 0.5 * noche)
    F.rect(BX0, CB - 20, BX1, CB + 10, fill=_osc(made, 0.85), outline=_osc(made, 0.55), w=6)             # larguero
    F.rect(BX1 - 50, CB - 40, BX1, SUELO, fill=made, outline=_osc(made, 0.55), w=6)                     # pata
    F.rect(-260, 800, -60, SUELO, fill=made, outline=_osc(made, 0.55), w=8)                             # cabecera
    sab = _mix(SABANA, (46, 52, 84), 0.55 * noche)
    F.rect(BX0, CT, BX1, CB - 20, fill=sab)
    F.ellipse((MC[0] + 60, MC[1] + 110), 240, 66, fill=sab, outline=_osc(sab, 0.85), w=4)             # almohada
    if mama is not None:
        mc = (MC[0] + sacude * 6 * math.sin(t * 38), MC[1])
        cara_mama(F, mc, MR, t, ropa="pijama", **mama)
    if tu is not None: cara_vc(F, YC, YR, t, "tu", noche=noche * 0.6, **tu)
    cob = _mix(COBIJA, (40, 36, 70), 0.55 * noche)
    top = CT - 20
    F.poly([(BX0 - 60, top + 30), (MC[0] - 40, top - 6), (YC[0], top + 4), (BX1 + 20, top + 24), (BX1 + 40, CB + 40), (BX0 - 60, CB + 40)], fill=cob)
    F.line([(BX0 - 60, top + 30), (MC[0] - 40, top - 6), (YC[0], top + 4), (BX1 + 20, top + 24)], sab, 18)
    for k in range(5): F.line([(BX0 + 60 + k * 160, top + 50), (BX0 + 40 + k * 170, CB + 30)], _osc(cob, 0.86), 6)
    if mama is not None and abrazo > 0:                                                                # su brazo, encima de la cobija
        sh = (MC[0] + MR * 0.9, MC[1] + MR * 1.6)
        end = (lerp(MC[0] + MR * 1.5, YC[0] + 90, abrazo), lerp(CT + 30, CT + 20, abrazo))
        F.line([sh, (lerp(sh[0], end[0], 0.5), CT - 5), end], _mix(PIJ_L, (50, 46, 80), 0.5 * noche), 46)
        F.ellipse(end, 34, 26, fill=_mix(PIELM, (60, 56, 80), 0.45 * noche))
    if sacude > 0:                                                                                     # tu mano en su hombro
        h = (MC[0] + MR * 0.85 + 8 * math.sin(t * 38), MC[1] + MR * 1.35)
        F.line([(YC[0] - 10, CT + 10), h], _mix((60, 160, 130), (30, 40, 60), 0.4 * noche), 40)
        F.ellipse(h, 36, 28, fill=_mix((240, 224, 206), (60, 56, 80), 0.4 * noche))
    return F

def luz(img, F, amb=0.42, cama=0.75, armario_=0.0, bajo=0.0, extra=()):
    L_ = [(*_scr(F, MC[0] + 100, MC[1] + 20), 520 * F.z, cama, (255, 214, 170)),
          (*_scr(F, 60, 620), 700 * F.z, 0.35, FRIO)]
    if armario_ > 0: L_.append((*_scr(F, KC[0], KC[1] + 60), 360 * F.z, armario_, FRIO))
    if bajo > 0: L_.append((*_scr(F, (UC[0] + UK[0]) / 2, UC[1]), 380 * F.z, bajo, FRIO))
    return _luces_multi(img, L_ + list(extra), amb=amb)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 MAMÁ"), 200, 64, (255, 255, 255)), (tr("CUENTA HASTA DIEZ…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE"), 420, 120, (255, 40, 50)), (tr("ESCONDAS"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ TE HABRÍAS ESCONDIDO?")
    fs = 70
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

DUERME = dict(dormido=True, sonrisa=0.15)
MALA = dict(ancha=0.9, blancos=1.0)

def _numeros(t, D, nums, t0, paso, col, xy=(540, 300), fs=130):
    """los números que cuenta la voz, uno detrás de otro"""
    def ov(im):
        d = ImageDraw.Draw(im)
        for i, n in enumerate(nums):
            a = t0 + i * paso
            p = ease_back(seg(t, a, a + 0.18)) * (1 - seg(t, a + paso * 0.85, a + paso))
            if i == len(nums) - 1: p = ease_back(seg(t, a, a + 0.18))
            _pop(d, xy, tr(n), p, col=col, fs=fs)
        return im
    return ov

# ---------- escenas ----------
def dos(t, D, fi):
    """primer fotograma: mamá dormida en la almohada, abrazándote; tú, despierto, con los ojos muy abiertos; al fondo, en el
    armario entreabierto, la misma mamá gris con los ojos en blanco y la sonrisa demasiado ancha, agarrada a la puerta"""
    k = ease(seg(t, 0, D))
    F = cuarto_armario(t, dict(x=lerp(565, 570, k), y=lerp(1010, 1000, k), z=lerp(1.12, 1.17, k)), dentro=dict(MALA, habla=0.6),
                       mano=1.0, mama=DUERME, tu=dict(miedo=1.0, mira=(1.0, -0.3)))
    img = luz(F.finish(), F, amb=0.42, cama=0.85, armario_=1.0)
    return img, dict(grain=6, tint=((255, 0, 30), 0.03), flash=(ROJO, 0.12 * (1 - seg(t, 0, 0.3))))

def cuenta(t, D, fi):
    """acercamiento al hueco del armario: la copia cuenta moviendo la boca; salen UNO, DOS, TRES"""
    k = ease(seg(t, 0, D))
    F = cuarto_armario(t, dict(x=lerp(820, 900, k), y=lerp(980, 900, k), z=lerp(1.5, 1.9, k)), dentro=dict(MALA, habla=1.0, ancha=0.7),
                       mano=1.0, mama=DUERME, tu=dict(miedo=1.0))
    img = luz(F.finish(), F, amb=0.38, cama=0.6, armario_=0.85)
    ov = _numeros(t, D, ["UNO…", "DOS…", "TRES…"], 0.15, 0.8, (255, 255, 255), xy=(540, 330))
    return img, dict(grain=7, overlay=ov, tint=((255, 0, 30), 0.04))

def juego(t, D, fi):
    """el recuerdo, de día: mamá de pie tapándose los ojos y contando, riendo; tú asomas de debajo de la cama"""
    k = ease(seg(t, 0, D))
    F = cuarto_armario(t, dict(x=lerp(500, 520, k), y=lerp(1250, 1235, k), z=lerp(0.95, 1.02, k)), noche=0.0, aj=0.0,
                       bajo=dict(miedo=0.0, sonrisa=0.8, mira=(1.0, 0.0)))
    mama_tapa_ojos(F, (760, 880), 115, t)
    img = _luces_multi(F.finish(), [(*_scr(F, 540, 900), 1400 * F.z, 0.9, CALIDO)], amb=0.75)
    p1 = ease_back(seg(t, D * 0.08, D * 0.22)); p2 = ease_back(seg(t, D * 0.5, D * 0.64))
    def ov(im):
        d = ImageDraw.Draw(im)
        _pop(d, (540, 300), tr("HASTA DIEZ"), p1, col=(255, 255, 255), fs=104)
        _pop(d, (540, 420), tr("TÚ, BAJO LA CAMA"), p2, col=AMAR, fs=92)
        return im
    return img, dict(grain=4, overlay=ov, tint=((255, 190, 110), 0.08))

def sacude(t, D, fi):
    """de cerca, en la cama: tu mano sacude el hombro de mamá, que sigue dormida; al fondo, los ojos en blanco del armario.
    SIETE… OCHO… en rojo"""
    k = ease(seg(t, 0, D)); s_ = seg(t, 0.2, D * 0.45) * (1 - seg(t, D * 0.55, D * 0.65))
    F = cuarto_armario(t, dict(x=lerp(540, 570, k), y=lerp(1000, 980, k), z=lerp(1.35, 1.45, k)), dentro=dict(MALA, habla=0.8),
                       mano=1.0, mama=DUERME, tu=dict(miedo=1.0, tiembla=1.0, mira=(-1.0, 0.0)), sacude=s_)
    img = luz(F.finish(), F, amb=0.4, cama=0.85, armario_=0.7)
    ov = _numeros(t, D, ["SIETE…", "OCHO…"], 3.0, 1.35, ROJO, xy=(540, 320))
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.05))

def bajo(t, D, fi):
    """te escurres de su abrazo (desapareces de la almohada) y la cámara baja al hueco de debajo de la cama: tus ojos en la
    oscuridad; arriba, el brazo de mamá abraza la cobija vacía"""
    k = ease(seg(t, D * 0.3, D * 0.75)); sale = seg(t, D * 0.1, D * 0.35)
    tu = dict(miedo=1.0) if sale < 0.5 else None
    abajo = dict(miedo=1.0, mira=(1.0, -0.2)) if t > D * 0.45 else None
    F = cuarto_armario(t, dict(x=lerp(400, 420, k), y=lerp(1060, 1390, k), z=lerp(1.45, 1.75, k)), dentro=dict(MALA, habla=0.5),
                       mano=1.0, mama=DUERME, tu=tu, abrazo=lerp(1.0, 0.75, sale), bajo=abajo)
    img = luz(F.finish(), F, amb=0.38, cama=0.75, armario_=0.5, bajo=0.55 * seg(t, D * 0.45, D * 0.7))
    return img, dict(grain=8, tint=((255, 0, 30), 0.04))

def diez(t, D, fi):
    """a ras de suelo: tus ojos bajo la cama, y al fondo el armario… NUEVE… DIEZ; la puerta se abre del todo: no hay nadie"""
    k = ease(seg(t, 0, D)); ab = ease(seg(t, 2.4, 3.6))
    F = cuarto_armario(t, dict(x=lerp(590, 610, k), y=lerp(1310, 1290, k), z=lerp(1.18, 1.25, k)),
                       dentro=dict(MALA, habla=0.8) if t < 1.4 else None, mano=1.0 if t < 1.4 else 0.0, aj=lerp(1.0, 1.8, ab),
                       mama=DUERME, abrazo=0.75, bajo=dict(miedo=1.0, tiembla=0.6, mira=(1.0, -0.4)))
    img = luz(F.finish(), F, amb=0.36, cama=0.6, armario_=0.6 if t < 1.4 else 0.0, bajo=0.5)
    ov = _numeros(t, D, ["NUEVE…", "DIEZ"], 0.15, 1.2, ROJO, xy=(540, 320), fs=150)
    return img, dict(grain=8, overlay=ov, tint=((255, 0, 30), 0.04 + 0.04 * ab))

GRAB = 0.64                          # "[COSA] Te encontré"
def giro(t, D, fi):
    """debajo de la cama, de cerca: tu cara… la cámara se corre a la derecha y, en la oscuridad, a tu lado, la copia gris
    de mamá con la sonrisa enorme; su mano te agarra el hombro"""
    tg = D * GRAB
    push = ease(seg(t, 0, tg)); r_ = seg(t, tg - 0.1, tg + 0.3)
    sh = 14 * max(0.0, 1 - abs(t - tg - 0.06) / 0.25)
    F = cuarto_armario(t, dict(x=lerp(260, 350, push) + sh * noise(t * 40, 2), y=lerp(1460, 1440, push), z=lerp(2.5, 2.2, push)),
                       aj=1.8, mama=DUERME, abrazo=0.75, bajo=dict(miedo=1.0, tiembla=1.0, mira=(1.0, 0.0)),
                       bajo_copia=dict(ancha=lerp(0.5, 1.0, r_), blancos=1.0, habla=0.4 * r_) if t >= tg - 0.1 else None,
                       mano_copia=seg(t, tg + 0.2, tg + 0.9))
    img = luz(F.finish(), F, amb=0.3, cama=0.2, bajo=0.45 + 0.35 * r_)
    fl = 0.35 * max(0.0, 1 - abs(t - tg - 0.05) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.05 + 0.08 * r_), flash=((255, 255, 255), fl),
                     glitch=0.3 if abs(t - tg - 0.04) < 0.05 else 0.0)

def final(t, D, fi):
    """debajo de la cama: tú y la copia de mamá sonriendo, juntas. La regla"""
    F = cuarto_armario(t, dict(x=350, y=1330, z=2.0), aj=1.8, mama=DUERME, abrazo=0.75, bajo=dict(miedo=1.0, tiembla=1.0, mira=(1.0, 0.0)),
                       bajo_copia=dict(ancha=1.0, blancos=1.0), mano_copia=1.0)
    img = luz(F.finish(), F, amb=0.3, cama=0.2, bajo=0.8)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.02 * math.sin(t * 25))
    return img, dict(grain=9, tint=((255, 0, 30), 0.12), dark=0.1, glitch=0.3 if pp > 0 and fi % 7 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(dos=dos, cuenta=cuenta, juego=juego, sacude=sacude, bajo=bajo, diez=diez, giro=giro, final=final)
PAUSA = dict(dos=0.15, cuenta=0.15, juego=0.2, sacude=0.2, bajo=0.2, diez=0.3, giro=0.5, final=0.9)
