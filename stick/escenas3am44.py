"""Si oyes esto a las 3AM — 44: "El duende del estante". Tu mamá esconde cada noche el duende de Navidad: un títere de
trapo hueco al que ella le mete la mano para jugar. Hoy confiesa: "Hace tres días que no lo muevo". Cada mañana aparece
más cerca de tu cuarto. A las tres, un peso pequeño en tu almohada: el duende. Le preguntas quién lo mueve: "Pregúntale a
mi mano". Lo levantas: pesa, ya no está hueco. Dentro hay una mano gris… y el brazo sale de debajo de tu cama.
Piezas nuevas reutilizables: duende (duende de trapo sentado o como títere: gorro con cascabel, ojos de botón, sonrisa
cosida que se abre, hueco por debajo, dedos grises asomando por los puños), brazo_gris (brazo largo y gris con codo),
casa_dia (pasillo con estante, guirnalda y la puerta de tu cuarto), tu_sentado (tú en la cama alta sujetando algo)."""
import math
from PIL import ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, MAMA, pelo_mama, reloj_3am, CASA_A, CASA_B
from escenas3am3 import paredes, PISO
from escenas3am5 import tu_tumbado, cama_alta, manta, CAMA_X0, CAMA_X1, COLCHON, HUECO
from escenas3am40 import _pop, _mix
from escenas3am41 import luces

ROJO = (255, 40, 40)
LUNA = (170, 190, 255)
CALIDO = (255, 206, 150)
TRAJE = (196, 30, 40)                     # el traje rojo del duende
TRAJE_O = (130, 18, 28)
TELA = (236, 214, 190)                    # cara de trapo
PELUCHE = (244, 242, 236)
VERDE = (40, 120, 70)
ORO = (236, 196, 70)
GRIS = (150, 152, 158)                    # la mano de lo de debajo de la cama
GRIS_O = (96, 98, 104)
AMAR = (255, 214, 0)
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "d": gradient((96, 92, 104), (60, 56, 66)),
                  "o": gradient((14, 14, 22), (4, 4, 8))}[k]
    return _BG[k]

def _scr(F, x, y):
    px, py = F.P(x, y); return (px / S, py / S)

# ---------- el duende ----------
def brazo_gris(F, pts, w=26, k=1.0):
    """brazo largo y gris (polilínea de mundo), con contorno oscuro y nudillos en el codo"""
    if k <= 0: return
    n = len(pts)
    if k < 1:                                                    # crece desde el primer punto
        tot = [0.0]
        for i in range(n - 1): tot.append(tot[-1] + math.dist(pts[i], pts[i + 1]))
        lim = tot[-1] * k; out = [pts[0]]
        for i in range(n - 1):
            if tot[i + 1] <= lim: out.append(pts[i + 1])
            else:
                q = (lim - tot[i]) / max(1e-6, tot[i + 1] - tot[i])
                out.append((lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q))); break
        pts = out
    F.line(pts, (10, 10, 14), w + 10)
    F.line(pts, GRIS, w)
    for i in range(len(pts) - 1):                                # arrugas a lo largo del brazo
        a, b = pts[i], pts[i + 1]
        for q in (0.3, 0.6):
            x, y = lerp(a[0], b[0], q), lerp(a[1], b[1], q)
            F.circle((x, y), w * 0.12, fill=GRIS_O)

def duende(F, x, y, h, t=0.0, boca=0.0, saluda=0.0, titere=False, hueco=0.0, lleno=0.0, dedos=0.0, ladea=0.0,
           mano_en=None, ojos_brillo=1.0):
    """duende de trapo en (x, y) = el asiento (o la boca del títere), h = altura hasta la punta del gorro.
    boca 0-1: la sonrisa cosida se abre como un títere. titere: piernas colgando flojas. hueco: se ve el agujero negro
    de abajo; lleno: el agujero está lleno de piel gris. dedos: dedos grises largos que asoman por los puños.
    mano_en: color de la muñeca que entra por abajo (la mano de mamá)"""
    u = h / 10.0
    tilt = ladea * 0.35
    def R(px, py):                                               # gira cabeza y gorro alrededor del cuello
        cx, cy = x, y - 3.6 * u
        dx, dy = px - cx, py - cy
        return (cx + dx * math.cos(tilt) - dy * math.sin(tilt), cy + dx * math.sin(tilt) + dy * math.cos(tilt))
    # piernas
    for s_ in (-1, 1):
        if titere:
            k0 = (x + s_ * 0.9 * u, y - 0.4 * u); k1 = (x + s_ * 1.25 * u, y + 2.2 * u + 0.15 * u * math.sin(t * 3 + s_))
        else:
            k0 = (x + s_ * 0.75 * u, y - 0.1 * u); k1 = (x + s_ * 0.95 * u, y + 3.0 * u)
        F.line([k0, k1], (10, 10, 14), 0.75 * u); F.line([k0, k1], TRAJE, 0.55 * u)
        F.line([(k1[0], k1[1] - 0.5 * u), k1], PELUCHE, 0.62 * u)
        F.poly([(k1[0] - 0.4 * u, k1[1]), (k1[0] + 0.45 * u, k1[1]), (k1[0] + s_ * 1.0 * u, k1[1] + 0.6 * u),
                (k1[0] + s_ * 1.2 * u, k1[1] + 0.15 * u), (k1[0] - 0.4 * u, k1[1] + 0.55 * u)], fill=VERDE, outline=(10, 10, 14), w=2)
        F.circle((k1[0] + s_ * 1.2 * u, k1[1] + 0.12 * u), 0.2 * u, fill=ORO)
    if mano_en is not None:                                      # muñeca que entra por abajo
        F.line([(x, y + 4.5 * u), (x, y - 0.2 * u)], (10, 10, 14), 2.0 * u); F.line([(x, y + 4.5 * u), (x, y - 0.2 * u)], mano_en, 1.6 * u)
    # cuerpo
    F.poly([(x - 1.75 * u, y), (x + 1.75 * u, y), (x + 1.1 * u, y - 3.6 * u), (x - 1.1 * u, y - 3.6 * u)], fill=TRAJE, outline=(10, 10, 14), w=3)
    F.poly([(x + 0.5 * u, y), (x + 1.75 * u, y), (x + 1.1 * u, y - 3.6 * u), (x + 0.4 * u, y - 3.6 * u)], fill=TRAJE_O)
    F.rect(x - 1.55 * u, y - 1.55 * u, x + 1.55 * u, y - 1.05 * u, fill=(24, 20, 22))                       # cinturón
    F.rect(x - 0.35 * u, y - 1.62 * u, x + 0.35 * u, y - 0.98 * u, outline=ORO, w=4)
    for i in range(3): F.circle((x, y - (2.0 + 0.5 * i) * u), 0.13 * u, fill=PELUCHE)
    if hueco > 0 or lleno > 0:                                   # la boca de abajo del títere
        col = _mix((6, 4, 8), GRIS, lleno)
        F.ellipse((x, y), 1.75 * u, 0.62 * u, fill=PELUCHE, outline=(10, 10, 14), w=3)
        F.ellipse((x, y), 1.5 * u, 0.48 * u, fill=col)
        if lleno > 0:
            for i in range(-2, 3): F.line([(x + i * 0.45 * u, y - 0.15 * u), (x + i * 0.5 * u, y + 0.25 * u)], _mix(col, GRIS_O, lleno), 0.1 * u)
    # brazos
    for s_ in (-1, 1):
        sh = (x + s_ * 1.05 * u, y - 3.25 * u)
        if s_ > 0 and saluda > 0:
            ang = math.radians(lerp(20, 150, saluda) + 18 * math.sin(t * 9) * saluda)
            el = (sh[0] + math.sin(ang) * 1.3 * u, sh[1] + math.cos(ang) * 1.3 * u)
            hn = (el[0] + math.sin(ang + 0.4) * 1.3 * u, el[1] + math.cos(ang + 0.4) * 1.3 * u)
        else:
            el = (sh[0] + s_ * 0.9 * u, sh[1] + 1.4 * u)
            hn = (x + s_ * 1.3 * u, y - 0.3 * u) if not titere else (sh[0] + s_ * 1.0 * u, sh[1] + 2.7 * u)
        F.line([sh, el, hn], (10, 10, 14), 0.68 * u); F.line([sh, el, hn], TRAJE, 0.5 * u)
        F.circle(hn, 0.36 * u, fill=PELUCHE)
        if dedos > 0:                                            # dedos grises, largos, saliendo del puño
            dx, dy = hn[0] - el[0], hn[1] - el[1]; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n
            for j, sp in enumerate((-0.35, 0.0, 0.35)):
                a = math.atan2(dy, dx) + sp + 0.12 * math.sin(t * 8 + j * 2)
                L_ = (0.9 + 0.25 * (j == 1)) * u * dedos
                p1 = (hn[0] + math.cos(a) * L_ * 0.55, hn[1] + math.sin(a) * L_ * 0.55)
                p2 = (p1[0] + math.cos(a + 0.5 * s_) * L_ * 0.5, p1[1] + math.sin(a + 0.5 * s_) * L_ * 0.5)
                F.line([hn, p1, p2], (10, 10, 14), 0.26 * u); F.line([hn, p1, p2], GRIS, 0.16 * u)
        else:
            F.circle((hn[0] + s_ * 0.12 * u, hn[1] + 0.1 * u), 0.3 * u, fill=TELA)
    # cuello de pétalos
    for i in range(-3, 4):
        bx = x + i * 0.42 * u
        F.poly([R(bx - 0.3 * u, y - 3.75 * u), R(bx + 0.3 * u, y - 3.75 * u), R(bx, y - 3.05 * u)], fill=PELUCHE, outline=(10, 10, 14), w=2)
    # cabeza
    hc = R(x, y - 5.25 * u); r = 1.7 * u
    F.circle(hc, r + 0.12 * u, fill=(10, 10, 14)); F.circle(hc, r, fill=TELA)
    for s_ in (-1, 1): F.circle(R(x + s_ * 1.72 * u, y - 5.25 * u), 0.42 * u, fill=TELA, outline=(10, 10, 14), w=2)   # orejas
    for s_ in (-1, 1): F.circle(R(x + s_ * 1.0 * u, y - 4.75 * u), 0.33 * u, fill=(236, 150, 150))
    for s_ in (-1, 1):                                           # ojos de botón
        e = R(x + s_ * 0.62 * u, y - 5.4 * u)
        F.circle(e, 0.46 * u, fill=(8, 8, 10))
        for hx_, hy_ in ((-0.12, -0.12), (0.12, -0.12), (-0.12, 0.12), (0.12, 0.12)):
            F.circle((e[0] + hx_ * u, e[1] + hy_ * u), 0.05 * u, fill=(60, 60, 66))
        F.circle((e[0] - 0.16 * u, e[1] - 0.2 * u), 0.1 * u, fill=_mix((8, 8, 10), (255, 255, 255), ojos_brillo))
    # boca: sonrisa cosida que se abre
    mpts = [R(x + q * u, y - 4.55 * u + 0.38 * u * (1 - (q / 1.0) ** 2)) for q in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)]
    if boca > 0.05:
        low = [R(x + q * u, y - 4.55 * u + (0.38 + 0.95 * boca) * u * (1 - (q / 1.0) ** 2)) for q in (1.0, 0.6, 0.2, -0.2, -0.6, -1.0)]
        F.poly(mpts + low, fill=(40, 8, 14), outline=(10, 10, 14), w=2)
        for q in (-0.6, -0.2, 0.2, 0.6):                         # hilos de la costura, tensos
            a = R(x + q * u, y - 4.55 * u + 0.38 * u * (1 - q * q)); b = R(x + q * u, y - 4.55 * u + (0.38 + 0.95 * boca) * u * (1 - q * q))
            F.line([a, b], (200, 60, 60), 0.06 * u)
    else:
        F.line(mpts, (160, 30, 40), 0.14 * u)
    for q in (-0.8, -0.4, 0.0, 0.4, 0.8):                        # puntadas en cruz
        c = R(x + q * u, y - 4.55 * u + 0.38 * u * (1 - q * q))
        F.line([(c[0] - 0.12 * u, c[1] - 0.16 * u), (c[0] + 0.12 * u, c[1] + 0.16 * u)], (110, 20, 30), 0.06 * u)
        F.line([(c[0] + 0.12 * u, c[1] - 0.16 * u), (c[0] - 0.12 * u, c[1] + 0.16 * u)], (110, 20, 30), 0.06 * u)
    # gorro con cascabel
    sw = 0.25 * math.sin(t * 2.2)
    tip = R(x + (2.4 + sw) * u, y - 9.6 * u)
    F.poly([R(x - 1.75 * u, y - 6.2 * u), R(x + 1.75 * u, y - 6.2 * u), R(x + 1.5 * u, y - 7.8 * u), tip, R(x + 0.2 * u, y - 8.0 * u)],
           fill=TRAJE, outline=(10, 10, 14), w=3)
    F.ellipse(R(x, y - 6.25 * u), 1.95 * u, 0.5 * u, fill=PELUCHE, outline=(10, 10, 14), w=2)
    F.circle(tip, 0.42 * u, fill=ORO, outline=(10, 10, 14), w=2)
    F.line([(tip[0] - 0.2 * u, tip[1] + 0.1 * u), (tip[0] + 0.2 * u, tip[1] + 0.1 * u)], (120, 90, 20), 0.07 * u)
    return dict(head=hc, r=r, base=(x, y), tip=tip)

# ---------- decorados ----------
ESTX = 150                                    # el estante del pasillo
PUERTA = (760, 1000)                          # la puerta de tu cuarto
def casa_dia(F, t, dia=True):
    """el pasillo de día: estante con libros a la izquierda, guirnalda de luces, una silla y la puerta de tu cuarto"""
    paredes(F, col=(96, 84, 92) if dia else (30, 30, 46))
    F.rect(-900, PISO, 2000, 3000, fill=(66, 46, 40) if dia else (16, 14, 20)); F.line([(-900, PISO), (2000, PISO)], (40, 28, 26), 6)
    F.rect(ESTX - 150, 560, ESTX + 150, PISO, fill=(92, 62, 44), outline=(40, 26, 20), w=6)               # estante
    for yy in (760, 980, 1180):
        F.rect(ESTX - 140, yy, ESTX + 140, yy + 18, fill=(60, 40, 28))
    for i, col in enumerate(((150, 50, 50), (60, 90, 150), (200, 170, 70), (70, 120, 80), (140, 80, 140))):
        F.rect(ESTX - 120 + i * 30, 1060 - (i % 2) * 20, ESTX - 96 + i * 30, 1180, fill=col)
    F.rect(ESTX + 40, 900, ESTX + 120, 980, fill=(210, 200, 180))                                         # foto
    F.rect(PUERTA[0] - 30, PISO - 640, PUERTA[1] + 30, PISO, fill=(70, 52, 40))                          # marco
    F.rect(PUERTA[0], PISO - 610, PUERTA[1], PISO, fill=(120, 90, 66) if dia else (40, 30, 26))
    for yy in (PISO - 560, PISO - 280): F.rect(PUERTA[0] + 30, yy, PUERTA[1] - 30, yy + 220, outline=(90, 66, 48), w=6)
    F.circle((PUERTA[0] + 30, PISO - 300), 12, fill=(210, 186, 110))
    F.rect(PUERTA[0] + 15, PISO - 700, PUERTA[1] - 15, PISO - 650, fill=(240, 236, 220))                    # cartelito
    F.text(((PUERTA[0] + PUERTA[1]) / 2, PISO - 675), tr("TU CUARTO"), 30, (60, 40, 40))
    out = luces(F, [(-100, 470), (300, 520), (700, 480), (1100, 520)], t, r=12)
    F.rect(430, PISO - 230, 570, PISO - 200, fill=(110, 76, 50))                                         # silla
    F.rect(440, PISO - 450, 462, PISO - 200, fill=(110, 76, 50)); F.rect(440, PISO - 200, 458, PISO, fill=(90, 62, 40))
    F.rect(546, PISO - 200, 564, PISO, fill=(90, 62, 40))
    return out

def cuarto_noche(F, t, ojos=0.0):
    paredes(F, col=(26, 28, 44))
    F.rect(380, 520, 620, 800, fill=(10, 14, 30), outline=(70, 66, 80), w=12)                           # ventana
    F.line([(500, 520), (500, 800)], (70, 66, 80), 8)
    out = luces(F, [(360, 500), (500, 470), (640, 500)], t, r=9)
    F.rect(880, PISO - 190, 1040, PISO, fill=(70, 54, 44), outline=(40, 30, 24), w=4)                   # mesita
    reloj_3am(F, 960, PISO - 250, 0.42)
    F.rect(1100, PISO - 560, 1340, PISO, fill=(6, 6, 10))                                               # puerta
    cama_alta(F, ojos=ojos, t=t)
    return out

def tu_sentado(F, t, brazos=1.0, face="scared", jit=0.3):
    """tú sentado en la cama con los brazos delante (brazos 0-1: suben a la altura del pecho)"""
    p = pose(l1u=90, l1l=0, l2u=86, l2l=0, a1u=lerp(40, 75, brazos), a1l=lerp(30, 40, brazos), a2u=lerp(-20, 65, brazos), a2l=lerp(0, 50, brazos),
             body=-4, head=6)
    p = add(p, jitter(t, jit, 5))
    J = TU.draw(F, p, 380, COLCHON - 6, f=1, snap=False, face=face, t=t)
    return J

def _bajo_cama(F, t, k=1.0, hacia=(470, 930)):
    """brazo gris que sale de la oscuridad de debajo de la cama, sube por el borde y va hasta 'hacia'"""
    hx, hy = hacia
    pts = [(400, PISO - 80), (CAMA_X1 + 50, PISO - 110), (CAMA_X1 + 90, COLCHON - 30 + 10 * math.sin(t * 2)),
           (lerp(CAMA_X1 + 60, hx, 0.5), lerp(COLCHON - 90, hy, 0.4)), (hx, hy)]
    brazo_gris(F, pts, w=26, k=k)
    for ex in (430, 470):                                        # ojos pálidos en la oscuridad de debajo
        F.ellipse((ex, PISO - 130), 11, 7, fill=(226, 228, 236)); F.circle((ex + 2, PISO - 129), 3.5, fill=(8, 8, 10))

# ---------- escenas ----------
def almohada(t, D, fi):
    """primer fotograma: tu cama a oscuras; tú, despierto y aterrado; el duende sentado en tu almohada, junto a tu cara,
    mirando a cámara con su sonrisa cosida. El reloj marca las 3:00"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(250, 230, k), y=lerp(880, 900, k), z=lerp(2.15, 2.4, k)))
    out = cuarto_noche(F, t)
    reloj_3am(F, 340, 810, 0.3)
    tu_tumbado(F, t, face="scared", cuelga=0.0, jit=0.2)
    manta(F)
    d = duende(F, 175, COLCHON - 30, 175, t=t, ladea=0.15 * math.sin(t * 0.8))
    img = iluminar(F.finish(), F, [], glows=[(d["head"], 160, 0.85), ((340, 810), 80, 0.5), ((500, 660), 160, 0.35)] + [(p, 50, 0.4) for p, _ in out],
                   amb=0.34, warm=LUNA)
    return img, dict(grain=7, flash=(ROJO, 0.18 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.03))

def titere(t, D, fi):
    """de día, en el pasillo: mamá con el duende metido en la mano, haciéndolo saludar. Se lo quita: es hueco"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("d"), dict(x=lerp(400, 420, k), y=lerp(900, 880, k), z=lerp(1.25, 1.4, k)))
    casa_dia(F, t)
    tq = D * 0.42                                                # primero vacío (hueco); luego mamá mete la mano
    q = 1 - ease(seg(t, tq, tq + 0.4))
    sc = 1.25; old = MAMA.scale; MAMA.scale = sc
    p = add(pose(body=-3, head=-6, a1u=lerp(125, 95, q), a1l=lerp(25, 10, q), a2u=lerp(-20, 80, q), a2l=lerp(20, 40, q),
                 l1u=7, l1l=-3, l2u=-7, l2l=-3), jitter(t, 0.15, 3))
    J = MAMA.draw(F, p, 560, PISO, f=-1, face="happy" if q < 0.5 else "neutral", t=t)
    pelo_mama(F, J, sc)
    MAMA.scale = old
    hx, hy = J["a1h"]
    if q < 0.5:
        d = duende(F, hx, hy - 30, 200, t=t, titere=True, saluda=0.8, mano_en=MAMA.limb, boca=0.35 * max(0, math.sin(t * 7)))
    else:                                                        # vacío, colgando de la otra mano: se ve el agujero
        hx2, hy2 = J["a2h"]
        d = duende(F, hx2 - 10, hy2 - 10, 200, t=t, titere=True, hueco=1.0)
    img = iluminar(F.finish(), F, [], glows=[((300, 560), 600, 0.6), (d["head"], 200, 0.5)], amb=0.62, warm=CALIDO)
    pp = ease_back(seg(t, 0.25, 0.45)) * (1 - seg(t, tq - 0.1, tq + 0.1))
    a = _scr(F, *d["base"])
    def ov(im):
        dd = ImageDraw.Draw(im)
        if pp > 0:
            dd.line([(a[0] - 150, a[1] + 170), (a[0] - 20, a[1] + 30)], fill=AMAR, width=int(9 * pp) + 1)
            _pop(dd, (a[0] - 170, a[1] + 220), tr("HUECO"), pp, col=AMAR, fs=96)
        return im
    return img, dict(grain=6, overlay=ov, tint=((255, 0, 30), 0.0))

def confiesa(t, D, fi):
    """mamá, de cerca, se pone pálida mirando el estante: el duende está arriba, mirándola"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("d"), dict(x=lerp(330, 300, k), y=lerp(820, 790, k), z=lerp(1.6, 1.85, k)))
    casa_dia(F, t)
    d = duende(F, ESTX, 758, 150, t=t)
    pal = seg(t, 0.2, 1.2)
    fig = Fig(shirt=MAMA.shirt, limb=_mix(MAMA.limb, (214, 220, 226), pal), scale=1.25)
    p = add(pose(body=4, head=-12, a1u=lerp(20, 60, pal), a1l=lerp(10, 120, pal), a2u=-12, a2l=20, l1u=7, l1l=-3, l2u=-7, l2l=-3),
            jitter(t, 0.5 * pal, 7))
    J = fig.draw(F, p, 470, PISO, f=-1, face="scared", t=t)
    pelo_mama(F, J, 1.25)
    img = iluminar(F.finish(), F, [], glows=[((300, 560), 600, 0.55), (d["head"], 160, 0.5)], amb=0.55, warm=CALIDO)
    return img, dict(grain=7, tint=((255, 0, 30), 0.02 + 0.05 * seg(t, 1.2, D)))

def cerca(t, D, fi):
    """tres mañanas: el duende aparece en el estante, luego en la silla, luego en la puerta de tu cuarto. Arriba, el día"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("d"), dict(x=lerp(470, 600, k), y=lerp(950, 980, k), z=lerp(0.98, 1.1, k)))
    out = casa_dia(F, t)
    ts = [0.0, D * 0.33, D * 0.66]
    n = 2 if t >= ts[2] else 1 if t >= ts[1] else 0
    pos = [(ESTX, 758, 150), (500, PISO - 232, 150), (PUERTA[0] - 60, PISO, 150)]
    x, y, h = pos[n]
    pp = ease_back(seg(t, ts[n], ts[n] + 0.25))
    d = duende(F, x, y, h * (0.6 + 0.4 * pp), t=t, ladea=0.2 if n == 2 else 0.0)
    img = iluminar(F.finish(), F, [], glows=[((400, 560), 700, 0.5), (d["head"], 180, 0.6)], amb=0.55, warm=CALIDO)
    scr = [_scr(F, px, py - 120) for px, py, _ in pos]
    def ov(im):
        dd = ImageDraw.Draw(im)
        for i in range(n):                                       # el camino que ha hecho
            a, b = scr[i], scr[i + 1]
            for j in range(10):
                u0, u1 = j / 10, (j + 0.5) / 10
                dd.line([(lerp(a[0], b[0], u0), lerp(a[1], b[1], u0)), (lerp(a[0], b[0], u1), lerp(a[1], b[1], u1))], fill=AMAR, width=7)
        dd.text((540, 300), tr(("DÍA 1", "DÍA 2", "DÍA 3")[n]), font=font(int(110 * (0.7 + 0.3 * pp)) + 1), fill=AMAR if n < 2 else ROJO,
                anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        return im
    hit = max(0, 1 - abs(t - ts[1]) / 0.15) + max(0, 1 - abs(t - ts[2]) / 0.15)
    return img, dict(grain=7, overlay=ov, flash=((255, 255, 255), 0.25 * min(1, hit)), tint=((255, 0, 30), 0.02 + 0.03 * n))

def peso(t, D, fi):
    """de noche: tú en la cama, despierto. La almohada se hunde junto a tu cabeza: el duende está ahí, mirándote"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(560, 300, k), y=lerp(1000, 940, k), z=lerp(1.2, 2.0, k)))
    out = cuarto_noche(F, t)
    tu_tumbado(F, t, face="scared", cuelga=0.0, jit=0.35)
    manta(F)
    d = duende(F, 175, COLCHON - 30, 170, t=t, ladea=-0.25)
    img = iluminar(F.finish(), F, [], glows=[(d["head"], 160, 0.7), ((960, PISO - 250), 120, 0.5), ((500, 660), 160, 0.35)] + [(p, 50, 0.4) for p, _ in out],
                   amb=0.32, warm=LUNA)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.04 * k))

def pregunta(t, D, fi):
    """primer plano del duende en tu almohada; a mitad, su boca cosida se abre y habla"""
    th = D * 0.57
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=175, y=lerp(990, 975, k), z=lerp(3.0, 3.5, k), sx=noise(t * 30) * 6 * seg(t, th, th + 0.3)))
    cuarto_noche(F, t)
    tu_tumbado(F, t, face="scared", cuelga=0.0, jit=0.3)
    manta(F)
    habla = seg(t, th, th + 0.15) * (1 - seg(t, D - 0.2, D))
    b = habla * (0.45 + 0.55 * abs(math.sin(t * 9)))
    d = duende(F, 175, COLCHON - 30, 170, t=t, boca=b, ladea=-0.25 * (1 - seg(t, th, th + 0.4)), ojos_brillo=1 - 0.8 * habla)
    img = iluminar(F.finish(), F, [], glows=[(d["head"], 130, 0.8)], amb=0.3, warm=LUNA)
    return img, dict(grain=9, tint=((255, 0, 30), 0.03 + 0.08 * habla))

def pesa(t, D, fi):
    """te sientas y lo levantas con las dos manos. Abajo, el agujero ya no es negro: está lleno de piel gris; por los
    puños asoman dedos grises que se mueven"""
    k = ease(seg(t, 0, D))
    tl = D * 0.64
    F = Frame(fondo("a"), dict(x=lerp(420, 470, k), y=lerp(880, 900, k), z=lerp(1.9, 2.5, k)))
    cuarto_noche(F, t)
    manta(F)
    J = tu_sentado(F, t, brazos=ease(seg(t, 0.1, 0.6)), jit=0.3 + 0.4 * seg(t, tl, D))
    hx = (J["a1h"][0] + J["a2h"][0]) / 2; hy = (J["a1h"][1] + J["a2h"][1]) / 2
    d = duende(F, hx + 10, hy - 6, 150, t=t, titere=True, hueco=1.0, lleno=ease(seg(t, tl, tl + 0.5)), dedos=ease(seg(t, tl + 0.3, D)))
    img = iluminar(F.finish(), F, [], glows=[(J["head"], 140, 0.5), (d["head"], 140, 0.6), (d["base"], 120, 0.6)], amb=0.3, warm=LUNA)
    pp = ease_back(seg(t, tl + 0.2, tl + 0.4))
    a = _scr(F, *d["base"])
    def ov(im):
        dd = ImageDraw.Draw(im)
        if pp > 0:
            rx, ry = 50 * F.z * pp, 22 * F.z * pp
            dd.ellipse((a[0] - rx, a[1] - ry, a[0] + rx, a[1] + ry), outline=AMAR, width=9)
            _pop(dd, (a[0] + 40, a[1] + 150), tr("¿HUECO?"), pp, col=ROJO, fs=100)
        return im
    return img, dict(grain=9, overlay=ov, tint=((255, 0, 30), 0.03 + 0.06 * seg(t, tl, D)))

def brazo(t, D, fi):
    """la cámara se abre: del duende baja un brazo gris, larguísimo, que sale de la oscuridad de debajo de tu cama;
    allí abajo brillan dos ojos"""
    tb = D * 0.45
    k = ease(seg(t, tb, D))
    F = Frame(fondo("a"), dict(x=lerp(470, 600, k), y=lerp(900, 1000, k), z=lerp(2.5, 1.25, k),
                               sx=noise(t * 40) * 12 * max(0, 1 - abs(t - tb) / 0.4)))
    cuarto_noche(F, t)
    manta(F)
    J = tu_sentado(F, t, brazos=1.0, jit=0.6)
    hx = (J["a1h"][0] + J["a2h"][0]) / 2; hy = (J["a1h"][1] + J["a2h"][1]) / 2
    _bajo_cama(F, t, hacia=(hx + 10, hy + 4))
    d = duende(F, hx + 10, hy - 6, 150, t=t, titere=True, lleno=1.0, dedos=1.0, ladea=0.3 * seg(t, tb, D), boca=0.3 * seg(t, D * 0.7, D))
    img = iluminar(F.finish(), F, [], glows=[(J["head"], 140, 0.5), (d["head"], 140, 0.5), ((CAMA_X1 + 60, COLCHON), 200, 0.35), ((560, PISO - 110), 200, 0.45),
                                             ((960, PISO - 250), 110, 0.45)], amb=0.3, warm=LUNA)
    hit = max(0, 1 - abs(t - tb) / 0.2)
    return img, dict(grain=10, flash=((255, 255, 255), 0.45 * hit), glitch=0.3 if abs(t - tb) < 0.12 else 0.0,
                     tint=((255, 0, 30), 0.05 + 0.06 * k))

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 EL DUENDE"), 200, 64, (255, 255, 255)), (tr("SE MUEVE SOLO…"), 280, 64, (255, 255, 255)),
                             (tr("NO PREGUNTES"), 420, 120, (255, 40, 50)), (tr("QUIÉN LO MUEVE"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ LE HABRÍAS PREGUNTADO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def final(t, D, fi):
    """tu cuarto en penumbra: tú, quieto, sujetando el duende; el brazo gris sale de debajo de la cama; el duende te
    saluda. La regla"""
    k = ease(seg(t, 0, D * 0.35))
    F = Frame(fondo("a"), dict(x=lerp(600, 560, k), y=lerp(1000, 900, k), z=lerp(1.25, 1.15, k)))
    cuarto_noche(F, t)
    manta(F)
    J = tu_sentado(F, t, brazos=1.0, jit=0.15)
    hx = (J["a1h"][0] + J["a2h"][0]) / 2; hy = (J["a1h"][1] + J["a2h"][1]) / 2
    _bajo_cama(F, t, hacia=(hx + 10, hy + 4))
    d = duende(F, hx + 10, hy - 6, 150, t=t, titere=True, lleno=1.0, dedos=1.0, ladea=0.3, saluda=0.8)
    img = iluminar(F.finish(), F, [], glows=[(J["head"], 130, 0.45), (d["head"], 130, 0.45), ((960, PISO - 250), 110, 0.4), ((560, PISO - 110), 180, 0.4)], amb=0.24, warm=LUNA)
    pp = ease_back(seg(t, D * 0.36, D * 0.46)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(almohada=almohada, titere=titere, confiesa=confiesa, cerca=cerca, peso=peso, pregunta=pregunta, pesa=pesa,
                 brazo=brazo, final=final)
PAUSA = dict(almohada=0.25, titere=0.25, confiesa=0.25, cerca=0.25, peso=0.3, pregunta=0.3, pesa=0.3, brazo=0.35, final=1.2)
