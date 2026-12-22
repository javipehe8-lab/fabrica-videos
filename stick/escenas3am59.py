"""Si oyes esto a las 3AM — 59: "La tía que no se fue". Tu tía se fue en taxi a las once; la despediste en la puerta.
A las tres está en tu cocina lavando los platos de la cena, sonriendo… con la llave cerrada. Te escribe: "Ya llegué a mi
casa, mijo. Gracias por todo". La de la cocina te ofrece el trapo: "Ayúdame a secar, mijo". No lo tomas… pero entra mamá,
medio dormida, le sonríe y toma el trapo. La mano gris se cierra sobre su muñeca.
Piezas nuevas reutilizables: cara_tia (tía de frente: chongo con mechón de canas, aretes dorados, suéter rojo y delantal
de flores; sonrisa que se ensancha, ojos sin brillo, piel que se vuelve gris), cocina_tia (la cocina de frente con la
ventana, la lámpara colgante, el reloj de pared a las 3, la tarja con la llave, la pila de platos y el escurridor; la tía
lava, ofrece el trapo o agarra una muñeca; mamá puede entrar por la izquierda), taxi_tia (la tía diciendo adiós desde
la ventanilla de atrás de un taxi), aviso_chat (notificación de mensaje arriba de la pantalla) y celular_tia."""
import math
from PIL import ImageDraw
from motor import *
from escenas3am40 import _pop, _mix
from escenas3am41 import luces
from escenas3am50 import GRISP
from escenas3am51 import _luces_multi
from escenas3am52 import cara_mama, PIELM, PIJ_L

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
CALIDO = (255, 206, 150)
LUNA = (150, 170, 255)
PIEL_T = (232, 190, 160)
PELO_T = (52, 36, 32)
CANA = (200, 200, 206)
SUETER = (172, 36, 48)
DELANTAL = (236, 230, 212)
ORO = (226, 180, 60)
PARED = (58, 66, 74)
MADERA = (112, 76, 52)
ENCIMERA = (196, 192, 182)
CROMO = (196, 202, 212)
PIEL_TU = (240, 224, 206)

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)
def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- la tía ----------
def cara_tia(F, c, r, t, sonrisa=0.7, ancha=0.0, habla=0.0, ojos=0.0, gris=0.0, mira=(0.0, 0.0), ojos_vivos=True,
             cuerpo=True, rim=None):
    """la tía de frente: chongo con un mechón de canas, aretes dorados, suéter rojo y delantal de flores.
    sonrisa 0-1: sonrisa amable; ancha 0-1: sonrisa demasiado ancha, con dientes; habla: la boca se mueve;
    ojos 0-1: de tiernos a abiertos de más; gris 0-1: la piel se vuelve gris"""
    hx, hy = c
    piel = _mix(PIEL_T, GRISP, gris)
    pelo = _mix(PELO_T, (40, 38, 40), gris * 0.5)
    if rim:
        F.ellipse((hx, hy + r * 2.15), r * 1.85, r * 1.06, fill=rim)
        F.ellipse((hx, hy - r * 0.2), r * 1.0, r * 1.25, fill=rim)
    F.circle((hx, hy - r * 1.02), r * 0.44, fill=pelo, outline=_osc(pelo, 0.6), w=r * 0.02)          # chongo
    F.arc((hx, hy - r * 1.02), r * 0.3, 200, 330, _osc(pelo, 1.6), r * 0.04)
    F.ellipse((hx, hy - r * 0.12), r * 0.92, r * 1.0, fill=pelo)                                       # pelo por detrás
    if cuerpo:
        F.ellipse((hx, hy + r * 2.15), r * 1.75, r * 1.0, fill=_mix(SUETER, (80, 70, 74), gris * 0.5))   # suéter
        F.rect(hx - r * 0.24, hy + r * 0.72, hx + r * 0.24, hy + r * 1.2, fill=_osc(piel, 0.86))      # cuello
        F.d.chord([*F.P(hx - r * 0.5, hy + r * 0.95), *F.P(hx + r * 0.5, hy + r * 1.4)], 0, 180, fill=_osc(piel, 0.86))
        dl = _mix(DELANTAL, (120, 120, 118), gris * 0.5)
        for s_ in (-1, 1):                                                                             # tirantes del delantal
            F.line([(hx + s_ * r * 0.3, hy + r * 0.95), (hx + s_ * r * 0.62, hy + r * 1.5)], dl, r * 0.09)
        F.poly([(hx - r * 0.68, hy + r * 1.45), (hx + r * 0.68, hy + r * 1.45), (hx + r * 0.95, hy + r * 3.4), (hx - r * 0.95, hy + r * 3.4)],
               fill=dl, outline=_osc(dl, 0.75), w=r * 0.02)
        for i, (fx, fy) in enumerate(((-0.4, 1.75), (0.3, 1.9), (-0.1, 2.25), (0.5, 2.5), (-0.55, 2.6))):   # florecitas
            col = (214, 70, 90) if i % 2 == 0 else (90, 150, 90)
            for a in range(5):
                F.circle((hx + r * fx + math.cos(a * 1.26) * r * 0.05, hy + r * fy + math.sin(a * 1.26) * r * 0.05), r * 0.04, fill=_mix(col, dl, gris * 0.6))
        F.circle((hx, hy + r * 1.3), r * 0.05, fill=ORO)                                               # crucecita
        F.line([(hx, hy + r * 1.3), (hx, hy + r * 1.45)], ORO, r * 0.025)
    F.ellipse((hx, hy), r * 0.8, r * 0.98, fill=piel)                                                  # cara
    F.d.chord([*F.P(hx - r * 0.86, hy - r * 1.08), *F.P(hx + r * 0.86, hy - r * 0.02)], 180, 360, fill=pelo)   # pelo peinado hacia atrás
    F.line([(hx - r * 0.1, hy - r * 1.02), (hx - r * 0.5, hy - r * 0.75), (hx - r * 0.72, hy - r * 0.42)], _mix(CANA, pelo, gris * 0.3), r * 0.08)   # mechón de canas
    for s_ in (-1, 1):
        F.circle((hx + s_ * r * 0.82, hy + r * 0.32), r * 0.11, outline=ORO, w=r * 0.035)            # aretes
        F.circle((hx + s_ * r * 0.48, hy + r * 0.38), r * 0.13, fill=_mix((240, 150, 150), piel, 0.45 + 0.55 * gris))
    up = clamp(ojos)
    for s_ in (-1, 1):
        ex, ey = hx + s_ * r * 0.32, hy + r * 0.04
        F.line([(hx + s_ * r * 0.15, hy - r * lerp(0.2, 0.34, up)), (hx + s_ * r * 0.52, hy - r * lerp(0.15, 0.3, up))], _osc(pelo, 0.9), r * 0.065)
        wy = lerp(0.1, 0.2, up)
        F.ellipse((ex, ey), r * 0.17, r * wy, fill=_mix((250, 250, 250), (226, 228, 224), gris))
        pr = r * lerp(0.075, 0.05, up)
        px, py = ex + mira[0] * r * 0.07, ey + r * 0.01 + mira[1] * r * 0.04
        F.circle((px, py), pr, fill=(24, 16, 12))
        if ojos_vivos: F.circle((px - pr * 0.35, py - pr * 0.4), pr * 0.3, fill=(255, 255, 255))
        if up < 0.5:
            F.d.arc([*F.P(ex - r * 0.19, ey - r * 0.13), *F.P(ex + r * 0.19, ey + r * 0.11)], 195, 345, fill=(50, 34, 28), width=int(F.k(r * 0.035)))
        for k in (-1, 1):                                                                              # patas de gallo
            F.line([(ex + s_ * r * 0.2, ey + k * r * 0.02), (ex + s_ * r * 0.3, ey + k * r * 0.07)], _osc(piel, 0.78), r * 0.02)
    F.line([(hx, hy + r * 0.12), (hx - r * 0.06, hy + r * 0.4), (hx + r * 0.05, hy + r * 0.44)], _osc(piel, 0.75), r * 0.05)   # nariz
    F.circle((hx + r * 0.36, hy + r * 0.56), r * 0.025, fill=(90, 60, 50))                              # lunar
    labio = _mix((190, 40, 60), (90, 40, 50), gris)
    my = hy + r * 0.66
    if ancha > 0.05:                                                                                   # la sonrisa demasiado ancha
        sw = lerp(0.34, 0.76, ancha)
        top = [(hx + q * r * sw, my - r * 0.06 * ancha + r * 0.08 * (1 - q * q)) for q in (-1, -0.5, 0, 0.5, 1)]
        low = [(hx + q * r * sw, my + r * (0.1 + 0.3 * ancha + 0.08 * habla * abs(math.sin(t * 14))) * (1 - q * q)) for q in (1, 0.5, 0, -0.5, -1)]
        F.poly(top + low, fill=(24, 8, 12))
        for k in range(-5, 6):
            a = (hx + k * r * sw / 6.2, my + r * 0.07 * (1 - (k / 6.2) ** 2))
            F.line([a, (a[0], a[1] + r * 0.09 * ancha)], (232, 228, 216), r * 0.045)
        F.line(top, labio, r * 0.05)
    elif habla > 0.02:
        o = habla * (0.5 + 0.5 * math.sin(t * 15) * (0.6 + 0.4 * math.sin(t * 4.7)))
        F.ellipse((hx, my + r * 0.04), r * 0.2, r * (0.05 + 0.12 * o), fill=(90, 24, 34), outline=labio, w=r * 0.04)
    else:
        cv = sonrisa
        F.line([(hx - r * 0.26, my - r * 0.05 * cv), (hx, my + r * 0.07 * cv), (hx + r * 0.26, my - r * 0.05 * cv)], labio, r * 0.06)
    return (hx, hy)

def _mano(F, x, y, s, piel, dedos_abajo=False):
    F.ellipse((x, y), 44 * s, 38 * s, fill=piel, outline=_osc(piel, 0.7), w=3 * s)
    for k in range(4):
        dx = x - 30 * s + k * 20 * s
        F.line([(dx, y + (28 if dedos_abajo else -28) * s), (dx + 2 * s, y + (50 if dedos_abajo else -50) * s)], piel, 15 * s)

def trapo(F, x, y, t, s=1.0):
    """el trapo de cocina de cuadritos rojos colgando de la mano en (x, y)"""
    sw = math.sin(t * 2.2) * 8 * s
    pts = [(x - 60 * s, y), (x + 60 * s, y), (x + 70 * s + sw, y + 250 * s), (x - 55 * s + sw, y + 240 * s)]
    F.poly(pts, fill=(238, 236, 232), outline=(150, 40, 46), w=3 * s)
    for k in range(1, 5):
        q = k / 5
        F.line([(lerp(x - 60 * s, x + 60 * s, q), y), (lerp(x - 55 * s, x + 70 * s, q) + sw, y + 245 * s)], (200, 46, 56), 12 * s)
        F.line([(x - 60 * s + sw * q, y + 250 * s * q), (x + 62 * s + sw * q, y + 250 * s * q)], (200, 46, 56), 12 * s)

# ---------- la cocina ----------
TC = (540, 880)        # la tía
TR = 190
TOWEL = (735, 1075)    # la mano con el trapo
MC = (150, 1030)       # mamá (en primer plano, a la izquierda)
MR = 235

def cocina_tia(t, cam, tia=None, manos="lava", mama=None, mc=MC, mr=MR, brazo_m=0.0, agarra=0.0, luz=1.0, nieve=True):
    """la cocina de frente. tia: kwargs de cara_tia (None = vacía); manos 'lava' (frota un plato sobre la tarja),
    'trapo' (ofrece el trapo hacia ti) o None; mama: kwargs de cara_mama (pijama) en primer plano a la izquierda;
    brazo_m 0-1: mamá estira el brazo hasta el trapo; agarra 0-1: la mano gris de la tía se cierra sobre su muñeca"""
    F = Frame(gradient((26, 28, 40), (10, 10, 16)), cam)
    F.rect(-1200, -1200, 2300, 1300, fill=PARED)
    # ventana (detrás de la tía)
    F.rect(300, 560, 780, 1040, fill=(18, 26, 56))
    for k in range(5):                                                                                 # siluetas de árboles
        bx = 330 + k * 110
        F.poly([(bx - 60, 1040), (bx, 760 + 40 * (k % 2)), (bx + 60, 1040)], fill=(12, 18, 34))
    if nieve:
        for i in range(22):
            u = (t * 0.18 + i * 0.137) % 1
            F.circle((320 + (i * 97) % 440 + 10 * math.sin(t + i), 570 + u * 460), 4, fill=(190, 200, 230))
    F.rect(300, 560, 780, 1040, outline=(214, 212, 204), w=22)
    F.line([(540, 560), (540, 1040)], (214, 212, 204), 14); F.line([(300, 800), (780, 800)], (214, 212, 204), 14)
    luces(F, [(290, 575), (540, 600), (790, 575)], t, r=11, k=luz)
    # azulejos
    for y in range(1060, 1260, 60): F.line([(-1200, y), (300, y)], _osc(PARED, 0.85), 3); F.line([(780, y), (2300, y)], _osc(PARED, 0.85), 3)
    for x in range(-1200, 2300, 60):
        if not 300 <= x <= 780: F.line([(x, 1040), (x, 1260)], _osc(PARED, 0.85), 3)
    # alacenas
    for x0, x1 in ((-700, 250), (830, 1800)):
        F.rect(x0, 120, x1, 470, fill=MADERA, outline=_osc(MADERA, 0.6), w=6)
        for xd in range(int(x0), int(x1), 210):
            F.rect(xd + 12, 140, xd + 198, 450, outline=_osc(MADERA, 0.7), w=5)
            F.circle((xd + 180 if xd < 540 else xd + 30, 420), 9, fill=(200, 180, 120))
    # reloj de pared a las 3
    F.circle((960, 680), 74, fill=(236, 232, 222), outline=(60, 50, 44), w=8)
    for a in range(12):
        F.line([(960 + math.cos(a * math.pi / 6) * 60, 680 + math.sin(a * math.pi / 6) * 60),
                (960 + math.cos(a * math.pi / 6) * 68, 680 + math.sin(a * math.pi / 6) * 68)], (60, 50, 44), 4)
    F.line([(960, 680), (1005, 680)], (30, 26, 24), 9); F.line([(960, 680), (960, 622)], (30, 26, 24), 6)
    F.circle((960, 680), 7, fill=(200, 40, 40))
    # el refri a la izquierda
    F.rect(-260, 500, 230, 1300, fill=(186, 190, 196), outline=(90, 94, 100), w=6)
    F.line([(-260, 760), (230, 760)], (90, 94, 100), 5); F.line([(200, 560), (200, 720)], (90, 94, 100), 10)
    for i, (mx, my, mcol) in enumerate(((60, 600, (230, 60, 60)), (130, 650, (60, 160, 220)), (90, 860, (240, 200, 60)))):
        F.rect(mx - 22, my - 16, mx + 22, my + 16, fill=mcol)
    # lámpara colgante
    F.line([(540, -400), (540, 410)], (20, 20, 24), 6)
    F.poly([(500, 405), (580, 405), (632, 480), (448, 480)], fill=(50, 90, 70), outline=(24, 40, 30), w=4)
    F.ellipse((540, 482), 60, 14, fill=_mix((60, 50, 40), (255, 240, 200), luz))
    # la tía
    if tia is not None:
        cara_tia(F, TC, TR, t, **tia)
    # encimera y muebles de abajo
    F.poly([(-1200, 1250), (2300, 1250), (2300, 1335), (-1200, 1335)], fill=ENCIMERA)
    F.line([(-1200, 1335), (2300, 1335)], _osc(ENCIMERA, 0.6), 8)
    F.rect(-1200, 1340, 2300, 3200, fill=MADERA)
    for xd in range(-1200, 2300, 260):
        F.rect(xd + 14, 1370, xd + 246, 2400, outline=_osc(MADERA, 0.7), w=6)
        F.line([(xd + 100, 1420), (xd + 160, 1420)], (200, 180, 120), 10)
    F.ellipse((520, 1292), 215, 30, fill=(70, 74, 82))                                                 # tarja
    F.ellipse((520, 1296), 196, 23, fill=(24, 26, 32))
    # la llave (cerrada, seca)
    F.rect(690, 1150, 716, 1262, fill=CROMO, outline=(110, 114, 122), w=3)
    F.line([(703, 1155), (697, 1110), (660, 1100), (630, 1118), (628, 1150)], CROMO, 18)
    F.line([(703, 1195), (752, 1180)], CROMO, 12); F.circle((752, 1180), 9, fill=CROMO)
    # pila de platos sucios y escurridor
    for i in range(6):
        y = 1268 - i * 15
        F.ellipse((175, y), 120, 22, fill=(236, 234, 228), outline=(150, 146, 140), w=3)
        F.ellipse((150 + 30 * (i % 3), y - 2), 30, 7, fill=(150, 70, 40))                               # restos de mole
    F.rect(840, 1180, 1060, 1265, outline=(150, 156, 166), w=5)
    for k in range(4):
        F.ellipse((870 + k * 52, 1170), 16, 78, fill=(240, 238, 232), outline=(150, 146, 140), w=3)
    hx, hy = TC
    sh = [(hx - TR * 1.3, hy + TR * 1.75), (hx + TR * 1.3, hy + TR * 1.75)]
    sue = _mix(SUETER, (80, 70, 74), (tia or {}).get("gris", 0.0) * 0.5)
    piel_t = _mix(PIEL_T, GRISP, (tia or {}).get("gris", 0.0))
    if tia is not None and manos == "lava":
        p = (510 + 8 * math.sin(t * 2), 1222)
        F.line([sh[0], (420, 1240)], sue, TR * 0.36); F.line([sh[1], (p[0] + 60 + 36 * math.cos(t * 7), 1212)], sue, TR * 0.36)
        F.ellipse(p, 130, 46, fill=(240, 238, 232), outline=(150, 146, 140), w=4)                      # el plato
        F.ellipse((p[0] - 20, p[1] - 4), 50, 14, fill=(160, 80, 50))
        _mano(F, 420, 1236, 0.9, piel_t, dedos_abajo=True)
        sx, sy = p[0] + 40 + 36 * math.cos(t * 7), p[1] - 8 + 12 * math.sin(t * 7)
        F.rect(sx - 40, sy - 22, sx + 40, sy + 22, fill=(250, 214, 60), outline=(120, 150, 60), w=3)   # la esponja
        F.rect(sx - 40, sy - 22, sx + 40, sy - 8, fill=(90, 170, 80))
        _mano(F, sx + 10, sy - 18, 0.9, piel_t)
    if tia is not None and manos == "trapo":
        if agarra <= 0:
            F.line([sh[0], (420, 1250)], sue, TR * 0.36)
            _mano(F, 420, 1250, 0.9, piel_t, dedos_abajo=True)
        F.line([sh[1], TOWEL], sue, TR * 0.42)
        trapo(F, TOWEL[0], TOWEL[1] + 20, t, 1.05)
        _mano(F, TOWEL[0], TOWEL[1], 1.15, piel_t, dedos_abajo=True)
    # mamá
    if mama is not None:
        cara_mama(F, mc, mr, t, ropa="pijama", **mama)
        if brazo_m > 0:
            m = ease(brazo_m)
            s0 = (mc[0] + mr * 1.35, mc[1] + mr * 1.9)
            hand = (lerp(s0[0] + 40, TOWEL[0] - 30, m), lerp(s0[1] - 40, TOWEL[1] + 60, m))
            F.line([s0, hand], PIJ_L, mr * 0.34)
            _mano(F, hand[0], hand[1], 1.1, PIELM, dedos_abajo=True)
            if agarra > 0:                                                                             # la mano gris de la tía
                a = ease(agarra)
                gx, gy = lerp(420, hand[0] - 70, a), lerp(1250, hand[1] + 10, a)
                F.line([sh[0], (gx, gy)], sue, TR * 0.36)
                gp = _mix(piel_t, GRISP, 0.8)
                for j in range(4):                                                                     # dedos largos que rodean la muñeca
                    yj = gy - 34 + j * 24
                    F.line([(gx, yj), (gx + 60 + 40 * a, yj - 6), (gx + 90 + 50 * a, yj + 14)], (20, 20, 24), 22)
                    F.line([(gx, yj), (gx + 60 + 40 * a, yj - 6), (gx + 90 + 50 * a, yj + 14)], gp, 14)
                F.ellipse((gx, gy), 40, 46, fill=gp, outline=_osc(gp, 0.6), w=3)
    return F

def luz_cocina(img, F, luz=1.0, cara=TC, rim=0.0):
    L = [(*_scr(F, 540, 720), 820 * F.z, luz, CALIDO), (*_scr(F, 540, 820), 420 * F.z, 0.25, LUNA),
         (*_scr(F, *cara), 420 * F.z, 0.85 * luz, (255, 226, 190)), (*_scr(F, 960, 680), 180 * F.z, 0.3 * luz, CALIDO)]
    return _luces_multi(img, L, amb=0.36)

# ---------- el taxi de las once ----------
def taxi_tia(t, cam, adios=1.0):
    """la calle de noche, cálida: el taxi blanco con franja roja y, en la ventanilla de atrás, tu tía diciendo adiós"""
    F = Frame(gradient((30, 34, 62), (16, 14, 26)), cam)
    F.rect(-800, 300, 2000, 1180, fill=(70, 52, 50))                                                    # fachada de enfrente
    for wx in (40, 420, 800):
        F.rect(wx, 480, wx + 240, 760, fill=(250, 210, 140), outline=(40, 30, 28), w=10)
        luces(F, [(wx - 20, 470), (wx + 120, 500), (wx + 260, 470)], t, r=10)
    F.rect(-800, 1180, 2000, 1260, fill=(110, 110, 116))                                                # banqueta
    F.rect(-800, 1260, 2000, 3000, fill=(34, 34, 40))                                                   # calle
    F.line([(-800, 1700), (2000, 1700)], (200, 190, 120), 10)
    x0, x1, roof, belt, piso = 60, 1020, 760, 1040, 1330
    F.poly([(x0 + 150, belt), (x0 + 260, roof), (x1 - 220, roof), (x1 - 90, belt)], fill=(14, 16, 22))   # cabina
    cara_tia(F, (650, 905), 105, t, sonrisa=1.0, mira=(-0.3, 0.2))
    hw = math.sin(t * 9) * 26 * adios                                                                   # la mano que dice adiós
    _mano(F, 800 + hw, 860, 1.0, PIEL_T)
    F.line([(780, 1000), (800 + hw, 890)], SUETER, 34)
    F.line([(x0 + 150, belt), (x0 + 260, roof), (x1 - 220, roof), (x1 - 90, belt)], (220, 220, 214), 22)
    F.line([(500, roof), (480, belt)], (220, 220, 214), 22)                                             # poste entre ventanillas
    F.poly([(x0, belt), (x1, belt), (x1 + 20, piso - 60), (x0 - 20, piso - 60)], fill=(226, 226, 220), outline=(120, 120, 118), w=6)
    F.poly([(x0 - 10, belt + 120), (x1 + 10, belt + 110), (x1 + 14, belt + 150), (x0 - 14, belt + 160)], fill=(190, 30, 36))
    F.rect(470, roof - 60, 610, roof, fill=(230, 230, 220), outline=(120, 120, 118), w=4)
    F.text((540, roof - 30), "TAXI", 36, (30, 30, 30))
    F.rect(x1 - 10, belt + 30, x1 + 22, belt + 90, fill=(230, 40, 40))                                  # calavera
    for wx in (x0 + 190, x1 - 190):
        F.circle((wx, piso - 50), 92, fill=(18, 18, 22)); F.circle((wx, piso - 50), 40, fill=(120, 120, 126))
    img = F.finish()
    img = _luces_multi(img, [(*_scr(F, 650, 905), 380 * F.z, 0.9, CALIDO), (*_scr(F, 540, 600), 900 * F.z, 0.7, CALIDO)], amb=0.55)
    return img, F

# ---------- el celular ----------
def aviso_chat(img, y=100, texto="Ya llegué a mi casa, mijo"):
    """notificación de mensaje arriba de la pantalla"""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((50, y, 1030, y + 170), 40, fill=(34, 36, 46), outline=(110, 112, 124), width=4)
    d.ellipse((80, y + 35, 180, y + 135), fill=(214, 70, 90))
    d.text((130, y + 85), "R", font=font(54), fill=(255, 255, 255), anchor="mm")
    d.text((210, y + 55), tr("Tía Rosa"), font=font(44), fill=(255, 255, 255), anchor="lm")
    d.text((1000, y + 55), tr("ahora"), font=font(30), fill=(170, 176, 190), anchor="rm")
    d.text((210, y + 118), tr(texto), font=font(40), fill=(220, 224, 234), anchor="lm")
    return img

def celular_tia(img, t, p, x0=40, y0=600, w=540, h=820, hora="3:02", texto=("Ya llegué a mi casa,", "mijo. Gracias", "por todo."), vib=0.0):
    d = ImageDraw.Draw(img)
    x0 += vib * noise(t * 60, 3) * 10
    x1, y1 = x0 + w, y0 + h
    d.rounded_rectangle((x0, y0, x1, y1), 50, fill=(18, 18, 22), outline=(90, 92, 104), width=8)
    sx0, sy0, sx1, sy1 = x0 + 22, y0 + 22, x1 - 22, y1 - 22
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 34, fill=(20, 24, 34))
    d.rectangle((sx0, sy0 + 40, sx1, sy0 + 150), fill=(30, 34, 46))
    d.text((sx0 + 26, sy0 + 20), hora, font=font(30), fill=(230, 230, 240), anchor="lm")
    d.ellipse((sx0 + 24, sy0 + 62, sx0 + 100, sy0 + 138), fill=(214, 70, 90))
    d.text((sx0 + 62, sy0 + 100), "R", font=font(40), fill=(255, 255, 255), anchor="mm")
    d.text((sx0 + 120, sy0 + 84), tr("Tía Rosa"), font=font(44), fill=(255, 255, 255), anchor="lm")
    d.text((sx0 + 120, sy0 + 122), tr("en su casa"), font=font(26), fill=(150, 220, 160), anchor="lm")
    if p > 0:
        a = ease_back(p)
        bw, bh = (sx1 - sx0 - 40), 70 + 66 * len(texto)
        by0 = sy0 + 200
        d.rounded_rectangle((sx0 + 20, by0, sx0 + 20 + bw * a, by0 + bh * a), 30, fill=(44, 48, 62), outline=(110, 112, 124), width=3)
        if a > 0.7:
            for i, ln in enumerate(texto):
                d.text((sx0 + 44, by0 + 52 + i * 66), tr(ln), font=font(42), fill=(255, 255, 255), anchor="lm")
            d.text((sx0 + 20 + bw - 24, by0 + bh - 26), hora, font=font(24), fill=(170, 176, 190), anchor="rm")
    for j in range(3):
        fy = y0 + h * (0.5 + j * 0.12)
        d.rounded_rectangle((x1 - 30, fy, x1 + 40, fy + h * 0.09), 26, fill=PIEL_TU, outline=(150, 120, 100), width=3)
    d.rounded_rectangle((x0 - 34, y0 + h * 0.6, x0 + 30, y0 + h * 0.78), 26, fill=PIEL_TU, outline=(150, 120, 100), width=3)
    return img

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 660), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 ALGUIEN SIGUE"), 200, 64, (255, 255, 255)), (tr("LAVANDO LOS PLATOS…"), 280, 64, (255, 255, 255)),
                             (tr("NO LE AYUDES"), 420, 120, (255, 40, 50)), (tr("A SECAR"), 560, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE AYUDARÍAS?")
    fs = 72
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 735), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 810, 850, 900), 26, fill=(230, 30, 50))
    d.text((540, 855), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def cocina(t, D, fi):
    """primer fotograma: tu tía, grande, bajo la lámpara de la cocina, lavando un plato y sonriendo con los ojos sin brillo;
    arriba, su mensaje: ya llegó a su casa"""
    k = ease(seg(t, 0, D))
    F = cocina_tia(t, dict(x=540, y=lerp(1020, 990, k), z=lerp(1.22, 1.34, k)),
                   tia=dict(sonrisa=0.9, ojos=0.55, ojos_vivos=False, mira=(0.0, 0.2), gris=0.1), manos="lava")
    img = luz_cocina(F.finish(), F)
    pops = [ease_back(seg(t, q, q + 0.2)) * (1 - seg(t, q + 0.7, q + 0.9)) for q in (2.0, 2.9)]
    b = ease_back(seg(t, 2.0, 2.25))
    def ov(im):
        if b > 0: im = aviso_chat(im, y=int(230 - 200 * (1 - b)))
        d = ImageDraw.Draw(im)
        for i, p in enumerate(pops): _pop(d, ((230, 880)[i], (720, 760)[i]), tr("clinc…"), p, col=(255, 255, 255), fs=80)
        return im
    return img, dict(grain=6, overlay=ov, flash=(ROJO, 0.1 * (1 - seg(t, 0, 0.3))))

def taxi(t, D, fi):
    """el recuerdo: a las once, tu tía te dice adiós desde la ventanilla del taxi"""
    k = ease(seg(t, 0, D))
    img, F = taxi_tia(t, dict(x=lerp(560, 600, k), y=lerp(1000, 980, k), z=lerp(1.0, 1.08, k)))
    def ov(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((350, 250, 730, 350), 30, fill=(0, 0, 0))
        d.text((540, 300), "11:00 PM", font=font(64), fill=AMAR, anchor="mm")
        return im
    return img, dict(grain=5, overlay=ov, tint=((255, 170, 90), 0.08))

def platos(t, D, fi):
    """de cerca: frota el plato con la esponja… y la llave está cerrada, seca. Un círculo rojo la señala"""
    k = ease(seg(t, 0, D))
    F = cocina_tia(t, dict(x=lerp(560, 600, k), y=lerp(1080, 1110, k), z=lerp(1.45, 1.6, k)),
                   tia=dict(sonrisa=1.0, ojos=0.5, ojos_vivos=False, mira=(0.0, 0.3), gris=0.12), manos="lava")
    img = luz_cocina(F.finish(), F)
    c = ease_back(seg(t, D * 0.62, D * 0.75))
    fx, fy = _scr(F, 640, 1135)
    def ov(im):
        if c > 0:
            d = ImageDraw.Draw(im)
            rr = 120 * c * F.z / 1.5
            d.ellipse((fx - rr, fy - rr, fx + rr, fy + rr), outline=(255, 40, 50), width=10)
            _pop(d, (fx + 40, fy - rr - 70), tr("SIN AGUA"), c, col=(255, 60, 60), fs=86)
        return im
    return img, dict(grain=7, overlay=ov)

def mensaje(t, D, fi):
    """tu celular, grande: tu tía ya está en su casa. Detrás, la de la cocina sigue lavando y te mira"""
    k = ease(seg(t, 0, D))
    F = cocina_tia(t, dict(x=lerp(330, 320, k), y=1000, z=1.18),
                   tia=dict(sonrisa=1.0, ojos=0.6, ojos_vivos=False, mira=(-0.5, 0.2), gris=0.15), manos="lava")
    img = luz_cocina(F.finish(), F)
    p = seg(t, D * 0.06, D * 0.2)
    img = celular_tia(img, t, p, vib=seg(t, 0.0, 0.1) * (1 - seg(t, 0.4, 0.6)))
    return img, dict(grain=7)

def trapo_esc(t, D, fi):
    """deja de lavar y te ofrece el trapo, de cerca: 'Ayúdame a secar, mijo'"""
    k = ease(seg(t, 0, D))
    th = D * 0.36
    hb = 0.8 if th < t < D * 0.92 else 0.0
    F = cocina_tia(t, dict(x=lerp(600, 620, k), y=lerp(1000, 980, k), z=lerp(1.35, 1.5, k)),
                   tia=dict(sonrisa=1.0, habla=hb, ojos=0.7, ojos_vivos=False, mira=(0.0, 0.2), gris=0.18 + 0.08 * k), manos="trapo")
    img = luz_cocina(F.finish(), F)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 * k))

def atras(t, D, fi):
    """das un paso atrás (la cámara se aleja); ella sigue con el trapo estirado. Por la izquierda entra mamá, medio
    dormida, en pijama"""
    k = ease(seg(t, 0, D * 0.45))
    me = ease(seg(t, D * 0.55, D * 0.9))
    mama = dict(dormido=True, sonrisa=0.3, habla=0.6 * seg(t, D * 0.75, D * 0.85) * (1 - seg(t, D * 0.9, D)), mira=(0.6, 0.0)) if me > 0 else None
    F = cocina_tia(t, dict(x=lerp(620, 520, k), y=lerp(980, 1000, k), z=lerp(1.5, 1.08, k)),
                   tia=dict(sonrisa=1.0, ojos=0.8, ojos_vivos=False, mira=(0.0, 0.2), gris=0.26), manos="trapo",
                   mama=mama, mc=(lerp(-320, MC[0], me), MC[1]))
    img = luz_cocina(F.finish(), F)
    return img, dict(grain=8, dark=0.06, tint=((255, 0, 30), 0.04))

def mama(t, D, fi):
    """mamá le sonríe y estira la mano hasta el trapo. Lo toma… y la mano gris de la tía se cierra sobre su muñeca;
    la sonrisa de la tía se ensancha y la luz se apaga"""
    m = seg(t, D * 0.2, D * 0.68)
    g = seg(t, D * 0.76, D * 0.86)
    te = D * 0.76
    fl = 0.0
    if t > D * 0.88: fl = 0.6 if int(t * 14) % 4 == 0 else 0.2
    k = ease(seg(t, 0, D))
    F = cocina_tia(t, dict(x=lerp(500, 520, k), y=lerp(1000, 990, k), z=lerp(1.08, 1.16, k)),
                   tia=dict(sonrisa=1.0, ancha=lerp(0.0, 1.0, g), ojos=lerp(0.8, 1.0, g), ojos_vivos=False, mira=(-0.6, 0.3), gris=0.3 + 0.4 * g),
                   manos="trapo", mama=dict(sonrisa=0.7, ojos=0.1, mira=(0.8, -0.1)), brazo_m=m, agarra=g, luz=1.0 - fl)
    img = luz_cocina(F.finish(), F, luz=1.0 - fl)
    hit = max(0.0, 1 - abs(t - te) / 0.12)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.1 * g), flash=((255, 255, 255), 0.2 * hit), dark=0.25 * (fl > 0.4),
                     glitch=0.25 if abs(t - te - 0.05) < 0.06 else 0.0)

def final(t, D, fi):
    """la cocina en penumbra roja: la tía, gris, con la sonrisa demasiado ancha, sujeta la muñeca de mamá, que te mira
    asustada. La regla"""
    F = cocina_tia(t, dict(x=520, y=660, z=1.0), mc=(170, 900), mr=220,
                   tia=dict(sonrisa=0.0, ancha=1.0, ojos=1.0, ojos_vivos=False, mira=(-0.3, 0.3), gris=0.7),
                   manos="trapo", mama=dict(sonrisa=0.0, ojos=1.0, llora=0.4, mira=(0.3, 0.0)), brazo_m=1.0, agarra=1.0, luz=0.55)
    img = luz_cocina(F.finish(), F, luz=0.55)
    pp = ease_back(seg(t, D * 0.2, D * 0.3)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.16 * pp if pp > 0 else 0.08), dark=0.18,
                     glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0, overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(cocina=cocina, taxi=taxi, platos=platos, mensaje=mensaje, trapo=trapo_esc, atras=atras, mama=mama, final=final)
PAUSA = dict(cocina=0.2, taxi=0.15, platos=0.25, mensaje=0.2, trapo=0.25, atras=0.25, mama=0.45, final=1.2)
