"""Piezas reutilizables de la serie "EN ESTE PUEBLO…" (pueblo inventado, sin país concreto). Ver pueblo.md.
Motor 3D estilo PS2 (motor3d.py). Todo en metros.

    esc = escena_pueblo()                                     # noche azulada con niebla
    L = calle_pueblo(esc, casas={3: dict(cortinas="cerrada")})    # calle empedrada a lo largo de z, casas a los dos lados e iglesia al fondo
    vecino(esc, x, z, yaw)                                    # figura quieta mirando
    habitante(esc, x, z, yaw, t=t)                            # "lo que vive en las casas"
    L = sala(esc, cortina=0.0, velas=2, fuera=[(x, z, yaw)])  # salón de tu casa: ventana en z=0 que da a la calle (z > 0)
    img = fin(esc.render(cam, L), esc, cam)
    img = rotulo_pueblo(img, ("TODAS ABIERTAS.", "MENOS UNA."), t)    # fotograma 0
    img = numero_bloque(img, 2, t)                            # número grande de cada bloque
    img = tarjeta_pueblo(img, t)                              # cierre: ¿te quedarías a vivir aquí? + SÍGUEME PARA MÁS

Calle: eje x = 0, ancho 7 m (fachadas en x = ±3.5). Lado izquierdo mira a +x, derecho a -x. Casas en z = CASAS_Z.
Iglesia al fondo en z = -46 mirando a +z.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from motor3d import *
from turno3d import etiquetas, aclarar
from escenarios3d import escena, luna, estrellas, sentado, negro, segmento

# ---------- paleta ----------
CIELO = (18, 22, 44)
EMPEDRADO = (70, 68, 66)
ACERA = (92, 88, 82)
TEJA = (120, 56, 40)
MARCO = (58, 40, 30)
LUZ_VENTANA = (255, 196, 120)
CORTINA = (128, 30, 36)
SILUETA = (16, 12, 12)
COLORES_CASA = [(176, 150, 112), (92, 126, 150), (168, 110, 96), (196, 184, 156), (120, 140, 104), (150, 112, 140),
                (200, 160, 90), (130, 150, 160)]
ANCHO_CALLE = 7.0
CASAS_Z = [5.0, -1.2, -7.4, -13.6, -19.8, -26.0, -32.2]          # centro de cada casa a lo largo de la calle
ANCHO_CASA = 6.0

def escena_pueblo(niebla=((24, 28, 48), 12.0, 72.0), amb=0.16):
    return escena(niebla=niebla, amb=amb)

def fin(img, esc, cam, k=1.35, g=0.82):
    return aclarar(etiquetas(img, esc, cam), k, g)

def _b(esc, M, x0, y0, z0, x1, y1, z1, col, emite=False, sesgo=0.0):
    esc.add(caja(x1 - x0, y1 - y0, z1 - z0, col), cadena(M, mover((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), emite, sesgo=sesgo)

def _pt(M, x, y, z):
    return tuple((M @ np.array([x, y, z, 1.0]))[:3])

def _dim(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)

# ---------- ventana con cortinas, siluetas y velas (en la fachada local z=0, mirando a +z) ----------
def ventana(esc, M, wx, wy0, wy1, ww=1.0, cortinas="abierta", silueta=None, velas=0, luz=1.0, reja=True, t=0.0,
            col_cortina=None, silueta_alta=False):
    """cortinas: "abierta" | "cerrada" | float 0-1 (cuánto está cerrada). silueta: None o x relativa (-0.3..0.3) de alguien mirando.
    velas: número de velas en el alféizar (Nochebuena). Devuelve el centro de la ventana (mundo)."""
    c = {"abierta": 0.0, "cerrada": 1.0}.get(cortinas, cortinas) if isinstance(cortinas, str) else float(cortinas)
    x0, x1 = wx - ww / 2, wx + ww / 2
    for (a0, b0, a1, b1) in ((x0 - 0.1, wy0 - 0.1, x0, wy1 + 0.1), (x1, wy0 - 0.1, x1 + 0.1, wy1 + 0.1),
                             (x0, wy1, x1, wy1 + 0.1), (x0, wy0 - 0.1, x1, wy0)):
        _b(esc, M, a0, b0, -0.02, a1, b1, 0.1, MARCO, sesgo=0.3)
    if c < 0.98: _b(esc, M, x0, wy0, 0.02, x1, wy1, 0.04, _dim(LUZ_VENTANA, 0.15 + 0.85 * luz), emite=True, sesgo=0.1)
    # cortinas por dentro (vistas a contraluz): dos paños que se cierran hacia el centro
    if col_cortina is None: col_cortina = CORTINA if c > 0.5 else (214, 196, 160)     # abiertas: visillo claro; cerradas: rojo
    cw = ww * (0.12 + 0.38 * c)
    for s in (-1, 1):
        a = wx + s * ww / 2; b = a - s * cw
        _b(esc, M, min(a, b), wy0, 0.081, max(a, b), wy1, 0.09, _dim(col_cortina, 0.55 + 0.45 * luz), emite=True, sesgo=0.8)
        for k in range(2):                                          # pliegues
            fx = a - s * cw * (0.3 + 0.4 * k)
            _b(esc, M, fx - 0.015, wy0, 0.09, fx + 0.015, wy1, 0.095, _dim(col_cortina, 0.35 + 0.3 * luz), emite=True, sesgo=0.85)
    if silueta is not None and c < 0.7:
        sil = silueta if isinstance(silueta, (list, tuple)) else [silueta]
        for j, sv in enumerate(sil):
            if sv is None: continue
            sxr, alta = (sv if isinstance(sv, tuple) else (sv, silueta_alta))
            sx = wx + sxr * ww
            hy = wy0 + (0.8 if alta else 0.45) * (wy1 - wy0)
            cs = (6, 5, 6) if alta else SILUETA
            hw = 0.17 if alta else 0.22
            _b(esc, M, sx - hw, wy0, 0.092 - 0.004 * j, sx + hw, hy - 0.08, 0.1 - 0.004 * j, cs, emite=True, sesgo=0.9 - 0.03 * alta)
            esc.add(esfera(0.12 if alta else 0.13, cs, 1), cadena(M, mover(sx, hy + 0.06, 0.1 - 0.004 * j), escala(0.85, 1.3 if alta else 1.15, 0.5)),
                    emite=True, sesgo=0.92 - 0.03 * alta)
    if reja:
        for k in range(1, 4):
            rx = x0 + ww * k / 4
            _b(esc, M, rx - 0.015, wy0, 0.12, rx + 0.015, wy1, 0.15, (24, 22, 22), sesgo=1.0)
        _b(esc, M, x0, (wy0 + wy1) / 2 - 0.015, 0.12, x1, (wy0 + wy1) / 2 + 0.015, 0.15, (24, 22, 22), sesgo=1.0)
    _b(esc, M, x0 - 0.14, wy0 - 0.14, -0.02, x1 + 0.14, wy0 - 0.06, 0.26, (150, 140, 128), sesgo=0.5)     # alféizar
    for i in range(velas):
        vx = x0 + ww * (i + 0.5) / velas
        fl = 1 + 0.25 * math.sin(t * 11 + i * 2.1) + 0.15 * math.sin(t * 23 + i)
        _b(esc, M, vx - 0.03, wy0 - 0.06, 0.17, vx + 0.03, wy0 + 0.12, 0.23, (236, 230, 214), emite=True, sesgo=1.1)
        _b(esc, M, vx - 0.022, wy0 + 0.12, 0.18, vx + 0.022, wy0 + 0.12 + 0.07 * fl, 0.22, (255, 200, 90), emite=True, sesgo=1.15)
    return _pt(M, wx, (wy0 + wy1) / 2, 0.1)

# ---------- casa del pueblo ----------
def casa_pueblo(esc, x, z, yaw, ancho=ANCHO_CASA, alto=3.6, fondo=3.0, col=(176, 150, 112), cortinas=("abierta", "abierta"),
                siluetas=(0.0, 0.1), velas=(0, 0), luz=1.0, farol=True, t=0.0, semilla=0, puerta_x=None):
    """casa de una planta con tejado de teja, dos ventanas con reja y puerta. (x, z) = centro de la fachada; yaw: hacia dónde mira.
    Devuelve dict(ventanas=[centros], puerta=centro, farol=pos)."""
    M = cadena(mover(x, 0, z), rot_y(yaw))
    _b(esc, M, -ancho / 2, 0, -fondo, ancho / 2, alto, 0.0, col)
    _b(esc, M, -ancho / 2, 0, -0.02, ancho / 2, 0.45, 0.04, _dim(col, 0.62), sesgo=0.04)                       # zócalo
    rt = cadena(M, mover(0, alto + 0.12, -fondo / 2 + 0.1), rot_x(0.2))
    esc.add(caja(ancho + 0.3, 0.14, fondo + 0.9, TEJA), rt)
    for k in range(int(ancho / 0.5)):                                                                        # canales de teja
        esc.add(caja(0.06, 0.06, fondo + 0.9, _dim(TEJA, 0.7)), cadena(rt, mover(-ancho / 2 + 0.25 + k * 0.5, 0.09, 0)))
    px = (-ancho * 0.05 if semilla % 2 else ancho * 0.05) if puerta_x is None else puerta_x
    _b(esc, M, px - 0.6, 0, -0.02, px + 0.6, 2.4, 0.08, MARCO, sesgo=0.05)
    _b(esc, M, px - 0.5, 0, 0.08, px + 0.5, 2.3, 0.12, (74, 48, 34), sesgo=0.3)
    _b(esc, M, px + 0.3, 1.05, 0.12, px + 0.38, 1.15, 0.16, (190, 170, 90), sesgo=0.35)
    W_ = []
    for i, wx in enumerate((-ancho * 0.3, ancho * 0.3)):
        wx = wx + (0.25 if (wx > 0) == (px > 0) else 0) * (1 if wx > 0 else -1)
        W_.append(ventana(esc, M, wx, 1.0, 2.3, ww=1.0, cortinas=cortinas[i], silueta=siluetas[i] if i < len(siluetas) else None,
                          velas=velas[i] if i < len(velas) else 0, luz=luz, t=t))
    fp = None
    if farol:
        _b(esc, M, px + 0.8, 2.45, 0.0, px + 0.84, 2.5, 0.3, (30, 30, 30), sesgo=0.1)
        _b(esc, M, px + 0.72, 2.2, 0.24, px + 0.92, 2.5, 0.44, (255, 190, 110), emite=True, sesgo=0.2)
        fp = _pt(M, px + 0.82, 2.35, 0.6)
    return dict(ventanas=W_, puerta=_pt(M, px, 1.2, 0.2), farol=fp, M=M)

# ---------- iglesia ----------
def iglesia(esc, x=0.0, z=-46.0, yaw=0.0, campana=0.0, luz=1.0):
    """fachada de iglesia de pueblo con campanario a la derecha; campana: ángulo de balanceo (rad)."""
    M = cadena(mover(x, 0, z), rot_y(yaw))
    CAL_ = (184, 176, 160)
    _b(esc, M, -4.5, 0, -8, 4.5, 8.0, 0, CAL_)
    rt = cadena(M, mover(0, 8.0, -0.3))
    esc.add(caja(9.2, 0.3, 0.6, (150, 140, 126)), rt)
    for s in (-1, 1):                                                                                       # frontón
        esc.add(caja(5.2, 0.5, 0.5, CAL_), cadena(M, mover(s * 2.2, 9.1, -0.2), rot_z(-s * 0.45)))
    _b(esc, M, -1.2, 0, -0.02, 1.2, 3.6, 0.1, MARCO, sesgo=0.05)
    _b(esc, M, -1.0, 0, 0.1, 1.0, 3.4, 0.16, (60, 40, 30), sesgo=0.08)
    esc.add(esfera(0.75, MARCO, 1), cadena(M, mover(0, 6.0, 0.05), escala(1, 1, 0.1)), sesgo=0.05)
    esc.add(esfera(0.6, _dim(LUZ_VENTANA, 0.2 + 0.6 * luz), 1), cadena(M, mover(0, 6.0, 0.12), escala(1, 1, 0.1)), emite=True, sesgo=0.1)
    _b(esc, M, 4.5, 0, -3.0, 7.5, 13.0, 0, (176, 168, 152))                                                 # campanario
    _b(esc, M, 4.3, 13.0, -3.2, 7.7, 13.4, 0.2, (150, 140, 126))
    _b(esc, M, 5.2, 13.4, -2.3, 6.8, 15.4, -0.7, (176, 168, 152))
    esc.add(prisma(0.0001, 1.3, 1.6, (150, 140, 126), n=4), cadena(M, mover(6.0, 17.0, -1.5), rot_y(math.pi / 4)))
    _b(esc, M, 5.3, 10.0, -0.02, 6.7, 12.2, 0.05, (14, 14, 18), sesgo=0.05)                                 # hueco de la campana
    cm = cadena(M, mover(6.0, 12.0, 0.1), rot_z(campana))
    esc.add(prisma(0.18, 0.42, 0.75, (150, 120, 60), n=8), cadena(cm, mover(0, -0.05, 0)), sesgo=0.2)
    _b(esc, M, 5.85, 13.4, -0.6, 6.15, 14.8, -0.5, (40, 40, 40))                                           # cruz
    _b(esc, M, 5.6, 14.3, -0.6, 6.4, 14.45, -0.5, (40, 40, 40))
    return M

# ---------- calle completa ----------
def calle_pueblo(esc, casas=None, t=0.0, luz=1.0, iglesia_=True, n=7, luna_pos=(-14.0, 20.0, -70.0), velas_todas=0, campana=0.0,
                 siluetas=True, faroles_luz=(0, 1, 2)):
    """calle empedrada del pueblo de noche. casas: {índice: kwargs de casa_pueblo} para cambiar una casa concreta.
    Índices: 0..n-1 lado izquierdo (x=-3.5, mira a +x), 10..10+n-1 lado derecho (x=+3.5, mira a -x).
    Devuelve (luces, info) con info[índice] = dict(ventanas, puerta, farol)."""
    casas = casas or {}
    esc.add(subdividir(plano(120, 140, (40, 44, 40)), 24), mover(0, -0.01, -30), fondo=True)
    for i in range(36):                                                                                    # empedrado en tramos
        zz = 10 - i * 2.0
        esc.add(plano(ANCHO_CALLE - 1.6, 2.02, EMPEDRADO if i % 2 else _dim(EMPEDRADO, 0.92)), mover(0, 0.0, zz - 1.0), fondo=True, sesgo=6.0)
        for s in (-1, 1):
            esc.add(plano(0.8, 2.02, ACERA), mover(s * (ANCHO_CALLE / 2 - 0.4), 0.06, zz - 1.0), fondo=True, sesgo=7.0)
    info = {}
    for lado, base, yaw in ((-1, 0, math.pi / 2), (1, 10, -math.pi / 2)):
        for i in range(n):
            k = base + i
            sem = i * 3 + (1 if lado > 0 else 0)
            kw = dict(col=COLORES_CASA[(i * 3 + (0 if lado < 0 else 5)) % len(COLORES_CASA)], alto=3.4 + 0.5 * ((sem * 7) % 3) / 2,
                      siluetas=((0.05 * ((sem % 3) - 1), None if sem % 4 == 1 else 0.15) if siluetas else (None, None)),
                      velas=(velas_todas, velas_todas), t=t, semilla=sem, luz=luz)
            kw.update(casas.get(k, {}))
            info[k] = casa_pueblo(esc, lado * ANCHO_CALLE / 2, CASAS_Z[i] if i < len(CASAS_Z) else -32.2 - 6.2 * (i - 6), yaw, **kw)
    if iglesia_: iglesia(esc, 0.0, -46.0, campana=campana, luz=luz)
    for k in range(5):                                                                                     # cerros y luna
        esc.add(esfera(1.0, (26, 30, 46), 1), cadena(mover(-50 + k * 25, 0, -85), escala(16 + 3 * (k % 2), 9 + 4 * (k % 3), 6)), sesgo=-5)
    L_ = [Luz((luna_pos[0] * 0.4, 18.0, luna_pos[2] * 0.3), (140, 160, 220), 90.0, fuerza=0.65)]
    if luna_pos:
        luna(esc, *luna_pos, r=2.6); estrellas(esc, luna_pos, semilla=3)
    for j in faroles_luz:                                                                                  # unos faroles iluminan la calle
        for base in (0, 10):
            f = info.get(base + j, {}).get("farol")
            if f: L_.append(Luz(f, (255, 180, 100), 6.0, fuerza=0.8 * luz))
    return L_, info

# ---------- personas ----------
def vecino(esc, x, z, yaw=0.0, alto=1.0, ropa=(70, 62, 56), piel=(190, 150, 120), cara="neutral", pelo=(30, 26, 24), vela=False,
           head=0.0, rebozo=None, t=0.0):
    """vecino quieto mirando (brazos caídos). vela=True: sostiene una vela encendida a la altura del pecho. rebozo: color del chal."""
    p = dict(STAND, a1u=6, a1l=4, a2u=-6, a2l=4, head=head)
    if vela: p.update(a1u=40, a1l=80, a2u=40, a2l=80)
    ex = None
    if rebozo:
        def ex(e, cab, u):
            e.add(esfera(u(30), rebozo, 1), cadena(cab, mover(0, u(4), -u(4)), escala(1.0, 1.1, 1.0)))
    cab = humano(esc, p, x=x, z=z, yaw=yaw, ropa=rebozo or ropa, piel=piel, pantalon=_dim(ropa, 0.6), alto=alto, cara=cara,
                 pelo=None if rebozo else pelo, extra_cabeza=ex)
    if vela:
        s = alto
        vx, vz = x + math.sin(yaw) * 0.32 * s, z + math.cos(yaw) * 0.32 * s
        fl = 1 + 0.2 * math.sin(t * 13 + x)
        esc.add(caja(0.05, 0.16, 0.05, (236, 230, 214)), mover(vx, 1.12 * s, vz), emite=True, sesgo=0.3)
        esc.add(caja(0.035, 0.07 * fl, 0.035, (255, 200, 90)), mover(vx, 1.24 * s, vz), emite=True, sesgo=0.35)
        return cab, Luz((vx, 1.3 * s, vz), (255, 180, 100), 2.2, fuerza=0.7)
    return cab, None

def tu(esc, p, x, z, yaw=0.0, cara="neutral", maleta=False):
    """el protagonista (tú): chamarra verde oscuro, pelo castaño."""
    cab = humano(esc, p, x=x, z=z, yaw=yaw, ropa=(52, 76, 64), piel=(200, 160, 128), pantalon=(44, 48, 62), cara=cara, pelo=(52, 36, 26))
    if maleta:
        _b(esc, cadena(mover(x, 0, z), rot_y(yaw)), 0.3, 0.05, -0.2, 0.5, 0.62, 0.25, (90, 40, 36), sesgo=0.1)
    return cab

def habitante(esc, x, z, yaw=0.0, t=0.0, alto=1.2, inclina=0.0, brillo=1.0):
    """lo que vive en las casas: altísimo y flaco, traje negro, cara pálida y lisa con dos ojos hundidos (sin gore)."""
    piel = _dim((214, 212, 204), brillo)
    def ojos(e, cab, u):
        for dx in (-1, 1):
            e.add(caja(u(11), u(13), u(3), (6, 6, 8)), cadena(cab, mover(dx * u(11), u(3), u(23))), sesgo=0.05)
        e.add(caja(u(16), u(3), u(3), (40, 30, 30)), cadena(cab, mover(0, -u(15), u(22))), sesgo=0.05)
    p = dict(STAND, a1u=4, a1l=2, a2u=-4, a2l=2, head=10 * math.sin(t * 0.7) * 0 + inclina * 30, body=inclina * 4)
    n0 = len(esc.objs)
    cab = humano(esc, p, x=x, z=z, yaw=yaw, ropa=(14, 14, 16), piel=piel, pantalon=(10, 10, 12), alto=alto, cara="ninguna", extra_cabeza=ojos)
    for i in range(n0, len(esc.objs)):                                       # la cara y las manos brillan un poco: se ven a oscuras
        m, M, e, f, s = esc.objs[i]
        if m[2] == piel: esc.objs[i] = (m, M, True, f, s)
    return cab

# ---------- tu casa por dentro (salón con la ventana que da a la calle) ----------
SALA_X0, SALA_X1, SALA_Z0 = -3.0, 3.0, -4.6
VEN = (-0.85, 0.85, 0.95, 2.2)                 # ventana del salón: x0, x1, y0, y1 (en la pared z=0)

def sala(esc, cortina=0.0, velas=0, luz=1.0, fuera=(), t=0.0, enfrente=True, dentro_extra=True, muebles=True, col_fachada=(92, 126, 150)):
    """salón de tu casa: pared delantera en z=-0.3..0 con la ventana VEN, la calle fuera (z>0) y casas de enfrente en z=+9.
    cortina: 0 abierta - 1 cerrada (por dentro). velas: velas en el alféizar de dentro. fuera: [(x, z, yaw, kw)] vecinos en la calle.
    Devuelve las luces."""
    x0, x1, y0, y1 = VEN
    I = np.eye(4)
    CREMA = (178, 160, 130)
    # pared delantera con hueco (fuera azul, dentro crema)
    for zz0, zz1, c in ((-0.06, 0.0, col_fachada), (-0.3, -0.06, CREMA)):
        _b(esc, I, SALA_X0, 0, zz0, x0, 2.8, zz1, c); _b(esc, I, x1, 0, zz0, SALA_X1, 2.8, zz1, c)
        _b(esc, I, x0, 0, zz0, x1, y0, zz1, c); _b(esc, I, x0, y1, zz0, x1, 2.8, zz1, c)
    _b(esc, I, SALA_X0 - 0.1, 0, -0.1, SALA_X1 + 0.1, 0.4, 0.04, _dim(col_fachada, 0.6), sesgo=0.02)
    for rx in (x0 + 0.42, 0.0, x1 - 0.42):                                                     # reja por fuera
        _b(esc, I, rx - 0.015, y0, 0.02, rx + 0.015, y1, 0.05, (24, 22, 22), sesgo=0.2)
    _b(esc, I, x0 - 0.14, y0 - 0.08, -0.34, x1 + 0.14, y0, 0.22, (150, 140, 128), sesgo=0.1)    # alféizar (dentro y fuera)
    _b(esc, I, x0 - 0.1, y0, -0.02, x0, y1, 0.04, MARCO); _b(esc, I, x1, y0, -0.02, x1 + 0.1, y1, 0.04, MARCO)
    _b(esc, I, x0 - 0.1, y1, -0.02, x1 + 0.1, y1 + 0.1, 0.04, MARCO)
    # resto del salón
    _b(esc, I, SALA_X0, 0, SALA_Z0, SALA_X1, 2.8, SALA_Z0 + 0.2, CREMA)
    _b(esc, I, SALA_X0 - 0.2, 0, SALA_Z0, SALA_X0, 2.8, -0.3, CREMA)
    _b(esc, I, SALA_X1, 0, SALA_Z0, SALA_X1 + 0.2, 2.8, -0.3, CREMA)
    _b(esc, I, SALA_X0, -0.02, SALA_Z0, SALA_X1, 0.0, -0.3, (104, 64, 48))                       # baldosa de barro
    _b(esc, I, SALA_X0 - 0.2, 2.8, SALA_Z0, SALA_X1 + 0.2, 2.95, 0.2, (90, 64, 48))              # techo
    for k in range(6): _b(esc, I, SALA_X0 + 0.5 + k, 2.62, SALA_Z0, SALA_X0 + 0.62 + k, 2.8, -0.3, (70, 48, 34))
    esc.add(caja(ANCHO_CASA + 1.5, 0.14, 2.0, TEJA), cadena(mover(0, 3.05, -0.5), rot_x(0.2)))   # tejado sobre la fachada
    _b(esc, I, 1.6, 0, SALA_Z0 + 0.19, 2.6, 2.2, SALA_Z0 + 0.22, (8, 8, 10), emite=True, sesgo=0.05)   # puerta del pasillo (oscura)
    _b(esc, I, 1.5, 0, SALA_Z0 + 0.18, 1.6, 2.3, SALA_Z0 + 0.25, MARCO, sesgo=0.06)
    _b(esc, I, 2.6, 0, SALA_Z0 + 0.18, 2.7, 2.3, SALA_Z0 + 0.25, MARCO, sesgo=0.06)
    _b(esc, I, 1.5, 2.2, SALA_Z0 + 0.18, 2.7, 2.3, SALA_Z0 + 0.25, MARCO, sesgo=0.06)
    if muebles:
        _b(esc, I, -1.2, 0, -3.3, 1.2, 0.42, -2.5, (96, 44, 40)); _b(esc, I, -1.2, 0.42, -3.3, 1.2, 0.95, -3.05, (96, 44, 40))   # sofá
        for s in (-1, 1): _b(esc, I, s * 1.2 - 0.12, 0, -3.3, s * 1.2 + 0.12, 0.62, -2.5, (86, 38, 34))
        _b(esc, I, -2.7, 0, -4.2, -2.2, 0.7, -3.7, (90, 62, 42))                                    # mesita y lámpara
        _b(esc, I, -2.52, 0.7, -4.0, -2.38, 1.05, -3.86, (60, 60, 60), sesgo=0.05)
        _b(esc, I, -2.65, 1.05, -4.13, -2.25, 1.35, -3.73, _dim((255, 210, 150), 0.2 + 0.8 * luz), emite=luz > 0.05, sesgo=0.1)
        _b(esc, I, -0.7, 1.3, SALA_Z0 + 0.2, 0.7, 2.1, SALA_Z0 + 0.23, (70, 60, 50), sesgo=0.04)   # cuadro
        _b(esc, I, -0.6, 1.4, SALA_Z0 + 0.23, 0.6, 2.0, SALA_Z0 + 0.25, (120, 110, 90), sesgo=0.05)
    # cortinas por dentro (barra en y1+0.15)
    _b(esc, I, x0 - 0.7, y1 + 0.12, -0.42, x1 + 0.7, y1 + 0.16, -0.38, (40, 30, 24), sesgo=0.1)
    cw = lerp(0.55, (x1 - x0) / 2 + 0.05, cortina)
    for s in (-1, 1):
        a = s * (x1 + 0.55); b = a - s * cw
        _b(esc, I, min(a, b), 0.55, -0.44, max(a, b), y1 + 0.12, -0.38, CORTINA, sesgo=0.15)
        for k in range(3):
            fx = a - s * cw * (0.2 + 0.3 * k)
            _b(esc, I, fx - 0.02, 0.55, -0.46, fx + 0.02, y1 + 0.12, -0.44, _dim(CORTINA, 0.7), sesgo=0.17)
    for i in range(velas):                                                                          # velas en el alféizar de dentro
        vx = (x0 + x1) / 2 + (i - (velas - 1) / 2) * 0.44
        fl = 1 + 0.25 * math.sin(t * 11 + i * 2.1) + 0.15 * math.sin(t * 23 + i)
        _b(esc, I, vx - 0.03, y0, -0.2, vx + 0.03, y0 + 0.18, -0.14, (236, 230, 214), emite=True, sesgo=0.3)
        _b(esc, I, vx - 0.022, y0 + 0.18, -0.19, vx + 0.022, y0 + 0.18 + 0.07 * fl, -0.15, (255, 200, 90), emite=True, sesgo=0.35)
    # fuera: calle y casas de enfrente
    esc.add(subdividir(plano(80, 60, (40, 44, 40)), 12), mover(0, -0.03, 10), fondo=True)
    esc.add(subdividir(plano(40, 7.0, EMPEDRADO), 8), mover(0, -0.02, 4.6), fondo=True, sesgo=6.0)
    esc.add(subdividir(plano(40, 1.0, ACERA), 8), mover(0, 0.04, 0.6), fondo=True, sesgo=7.0)
    Lf = []
    if enfrente:
        for k, cx in enumerate((-6.5, 0.0, 6.5)):
            r = casa_pueblo(esc, cx, 9.0, math.pi, col=COLORES_CASA[(k * 3 + 2) % 8], siluetas=((0.05, None), (None, 0.1), (0.0, -0.1))[k],
                            velas=(velas and 1, velas and 1) if False else (0, 0), t=t, semilla=k + 4, luz=luz)
            if k == 1 and r["farol"]: Lf.append(Luz(r["farol"], (255, 180, 100), 7.0, fuerza=0.7))
    L_ = [Luz((-6.0, 18.0, 30.0), (140, 160, 220), 80.0, fuerza=0.55)] + Lf
    for (vx, vz, vy, kw) in fuera:
        _, lv = vecino(esc, vx, vz, vy, t=t, **kw)
        if lv: L_.append(lv)
    if luz > 0.02:
        L_.append(Luz((-2.0, 1.9, -3.3), (255, 196, 130), 6.5, fuerza=0.9 * luz))
    if velas: L_.append(Luz((0.0, 1.3, -0.6), (255, 180, 100), 3.0, fuerza=0.6))
    return L_

# ---------- 2D ----------
def _ajusta(d, txt, fs, ancho=960):
    while fs > 40 and d.textlength(txt, font=font(fs)) > ancho: fs -= 4
    return fs

def rotulo_pueblo(img, amenaza, t, p=1.0, y=300):
    """fotograma 0: "EN ESTE PUEBLO…" + la amenaza en 2 líneas (la 2.ª en amarillo). p: 1 visible, 0 oculto."""
    if p <= 0: return img
    d = ImageDraw.Draw(img); s = (1 + 0.015 * math.sin(t * 10))
    a = int(255 * p)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    tit = tr("EN ESTE PUEBLO…")
    fs = _ajusta(dl, tit, 104)
    dl.text((W / 2, y), tit, font=font(int(fs * s)), fill=(255, 255, 255, a), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, a))
    for i, ln in enumerate(amenaza):
        ln = tr(ln); fs = _ajusta(dl, ln, 124)
        col = (255, 214, 0, a) if i == len(amenaza) - 1 else (255, 255, 255, a)
        dl.text((W / 2, y + 160 + i * 138), ln, font=font(int(fs * s)), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, a))
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")

def numero_bloque(img, n, t, y=330):
    """número grande del bloque (1, 2, 3…) que entra con rebote arriba, en un círculo rojo"""
    p = ease_back(seg(t, 0.0, 0.35))
    if p <= 0: return img
    d = ImageDraw.Draw(img)
    r = 115 * p
    d.ellipse((W / 2 - r, y - r, W / 2 + r, y + r), fill=(200, 26, 40), outline=(0, 0, 0), width=10)
    d.text((W / 2, y + 6 * p), str(n), font=font(int(190 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    return img

def tarjeta_pueblo(img, t, pregunta=("¿TE QUEDARÍAS", "A VIVIR AQUÍ?")):
    """cierre: pregunta + COMENTA + SÍGUEME PARA MÁS"""
    img = negro(img, 0.55)
    d = ImageDraw.Draw(img)
    p = ease_back(seg(t, 0.0, 0.35))
    d.text((W / 2, 400), tr("EN ESTE PUEBLO…"), font=font(int(70 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    for i, ln in enumerate(pregunta):
        ln = tr(ln); fs = _ajusta(d, ln, 112)
        d.text((W / 2, 580 + i * 135), ln, font=font(int(fs * p) + 1), fill=(255, 214, 0) if i else (255, 255, 255), anchor="mm",
               stroke_width=11, stroke_fill=(0, 0, 0))
    c = ease_back(seg(t, 0.5, 0.85)) * (1 + 0.04 * math.sin(t * 9))
    if c > 0:
        d.text((W / 2, 900), tr("COMENTA") + " ↓", font=font(int(80 * c) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        hw, hh = 330 * c, 62 * c
        d.rounded_rectangle((W / 2 - hw, 1060 - hh, W / 2 + hw, 1060 + hh), 30, fill=(230, 30, 50), outline=(0, 0, 0), width=5)
        d.text((W / 2, 1060), tr("SÍGUEME PARA MÁS"), font=font(int(58 * c) + 1), fill=(255, 255, 255), anchor="mm")
    return img
