"""Piezas reutilizables para el formato "juego de bloques" (BLOKITOS, juego INVENTADO, diseño 100 % propio).
Ver bloques.md (LÍMITES: nada de nombres, logos, interfaces, sonidos ni avatares de juegos reales).

    esc = escena_bloques()
    L = mundo_bloques(esc, t)                                   # plataformas flotantes de colores, torres, luna cuadrada
    av = avatar_bloque(esc, AV_TU, x=0, z=0, yaw=math.pi, pose=dict(paso=t))
    img = render_bloques(esc, cam, L)                           # cielo degradado, colores vivos
    img = chat_juego(img, [("TÚ", "quien eres??", NARANJA), ("0000000", "...", GRIS)])
    img = logo_blokitos(img, 540, 300, 1.0)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motor import W, H, font, ease, ease_back, seg, lerp, clamp, tr
import motor3d
from motor3d import Escena, Camara, Luz, caja, plano, pared, subdividir, mover, rot_y, rot_x, rot_z, cadena, escala

motor3d.RW, motor3d.RH = 540, 960            # más resolución que el look PS2: el juego tiene que verse limpio y vivo

FUENTE_JUEGO = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
def fj(size): return font(size, FUENTE_JUEGO)

# ---------- paleta (colores vivos y saturados) ----------
ROSA = (255, 70, 170); CIAN = (40, 220, 255); LIMA = (150, 240, 30); MORADO = (140, 60, 235)
NARANJA = (255, 140, 30); AMARILLO = (255, 220, 40); AZUL = (50, 110, 255); ROJO = (240, 40, 60)
BLANCO = (245, 245, 250); NEGRO = (22, 22, 28); GRIS = (150, 150, 160)
CIELO_NOCHE = ((22, 10, 60), (110, 40, 150))         # degradado arriba -> horizonte
CLAVE = (1, 2, 3)                                    # color "llave" del cielo (se sustituye por el degradado)

# avatares: (cabeza, torso, brazos, piernas, cara)
AV_TU = dict(cabeza=(255, 176, 110), torso=LIMA, brazos=(255, 176, 110), piernas=MORADO, cara="normal", gorra=NARANJA)
AV_INTRUSO = dict(cabeza=(236, 236, 240), torso=NEGRO, brazos=NEGRO, piernas=NEGRO, cara="ninguna", gorra=None)

def escena_bloques(amb=0.5, niebla=None):
    n = niebla or ((70, 30, 120), 18.0, 70.0)
    esc = Escena(niebla=n, amb=amb, cielo=CLAVE); esc.etiquetas = []
    return esc

def _osc(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)

def _cubo(esc, x, y, z, s, col, emite=False, fondo=True, sx=None, sy=None, sz=None):
    esc.add(caja(sx or s, sy or s, sz or s, col), mover(x, y, z), emite, fondo)

# ---------- plataforma flotante de baldosas de colores ----------
def plataforma(esc, x, y, z, w, d, cols=(ROSA, BLANCO), grosor=1.2, lado=None, baldosa=1.0, fondo=True):
    """plataforma con la cara de arriba en y; tablero de baldosas de 2 colores y laterales más oscuros"""
    nx, nz = max(1, round(w / baldosa)), max(1, round(d / baldosa))
    bw, bd = w / nx, d / nz
    for i in range(nx):
        for j in range(nz):
            c = cols[(i + j) % 2]
            esc.add(plano(bw, bd, c), mover(x - w / 2 + bw * (i + 0.5), y, z - d / 2 + bd * (j + 0.5)), False, fondo)
    lc = lado or _osc(cols[0], 0.62)
    for M, ww in ((cadena(mover(x, y - grosor, z + d / 2)), w), (cadena(mover(x, y - grosor, z - d / 2), rot_y(math.pi)), w),
                  (cadena(mover(x + w / 2, y - grosor, z), rot_y(math.pi / 2)), d), (cadena(mover(x - w / 2, y - grosor, z), rot_y(-math.pi / 2)), d)):
        esc.add(subdividir(pared(ww, grosor, lc), max(1, int(ww))), M, False, fondo)
    esc.add(plano(w, d, _osc(lc, 0.6)), cadena(mover(x, y - grosor, z), rot_x(math.pi)), False, fondo)   # por debajo

def torre(esc, x, y, z, n, cols, s=1.0):
    for k in range(n): _cubo(esc, x, y + s * (k + 0.5), z, s, cols[k % len(cols)])

def escalera_bloques(esc, x, y, z, n, col, dx=1.0):
    for k in range(n):
        for h in range(k + 1): _cubo(esc, x + k * dx, y + h + 0.5, z, 1.0, col if (k + h) % 2 else _osc(col, 0.8))

def mundo_bloques(esc, t=0.0, luna=True, estrellas=True, variante=0, semilla=3):
    """mundo de bloques de noche: plataforma principal (8x8) en el origen y otras flotando alrededor. Devuelve las luces."""
    r = np.random.default_rng(semilla)
    plataforma(esc, 0, 0, 0, 8, 8, (ROSA, BLANCO), grosor=1.4)
    plataforma(esc, -9.5, 2.5, -9, 6, 6, (CIAN, AZUL), grosor=1.2)
    plataforma(esc, 9, -1.5, -12, 7, 7, (AMARILLO, NARANJA), grosor=1.6)
    plataforma(esc, 2, 5.5, -24, 9, 6, (LIMA, (60, 170, 40)), grosor=1.6)
    plataforma(esc, -14, -3.5, 3, 5, 5, (MORADO, (90, 30, 170)), grosor=1.2)
    plataforma(esc, 13, 3.5, 2, 4, 4, (CIAN, BLANCO), grosor=1.0)
    torre(esc, -11, 2.5, -10.5, 4, (AZUL, CIAN, AZUL, CIAN)); torre(esc, -8, 2.5, -10.5, 2, (CIAN, BLANCO))
    escalera_bloques(esc, 6.5, -1.5, -14, 4, NARANJA)
    torre(esc, 4.5, 5.5, -25, 5, (LIMA, AMARILLO)); torre(esc, -1, 5.5, -25, 3, (ROSA, LIMA))
    torre(esc, 3.2, 0, -3.2, 1, (CIAN,)); torre(esc, -3.2, 0, -3.2, 2, (AMARILLO, NARANJA))      # bloques sobre la plataforma principal
    _cubo(esc, -3.2, 0.5, 3.0, 1.0, MORADO)
    # gemas flotando (giran)
    for k, (gx, gy, gz, gc) in enumerate(((-9.5, 4.2, -9, ROSA), (9, 0.4, -12, CIAN), (2, 7.2, -24, AMARILLO))):
        esc.add(caja(0.5, 0.5, 0.5, gc), cadena(mover(gx, gy + 0.2 * math.sin(t * 2 + k), gz), rot_y(t * 1.5 + k), rot_x(0.6)), True, False)
    if luna:
        esc.add(caja(6, 6, 0.5, (250, 246, 220)), cadena(mover(-18, 30, -70), rot_y(0.3)), "cielo", True)
        _cubo(esc, -19.5, 31.0, -69.5, 1.2, (225, 220, 190), emite="cielo", sz=0.6)
        _cubo(esc, -16.5, 28.6, -69.4, 0.9, (225, 220, 190), emite="cielo", sz=0.6)
    if estrellas:
        for _ in range(34):
            a = r.uniform(-1.4, 1.4); el = r.uniform(0.25, 0.9); R_ = 80
            sx, sy, sz = R_ * math.sin(a) * math.cos(el), R_ * math.sin(el), -R_ * math.cos(a) * math.cos(el)
            s = r.uniform(0.4, 0.9)
            esc.add(caja(s, s, s, (255, 255, 240)), mover(sx, sy, sz), "cielo", True)
    return [Luz((25, 40, 30), (200, 210, 255), 140, fuerza=0.55), Luz((-15, 20, -40), (190, 150, 255), 90, fuerza=0.35)]

def render_bloques(esc, cam, luces, cielo=CIELO_NOCHE):
    img = esc.render(cam, luces, temblor=False)
    a = np.asarray(img).copy()
    m = (a[..., 0] == CLAVE[0]) & (a[..., 1] == CLAVE[1]) & (a[..., 2] == CLAVE[2])
    y = np.linspace(0, 1, a.shape[0])[:, None, None]
    g = (np.array(cielo[0], float) * (1 - y) + np.array(cielo[1], float) * y)
    g = np.broadcast_to(g, a.shape)
    a[m] = g[m].astype(np.uint8)
    return Image.fromarray(a)

# ---------- avatar de bloques ----------
def avatar_bloque(esc, av, x=0.0, z=0.0, y=0.0, yaw=0.0, pose=None, alto=1.0, cabeza_yaw=0.0, cabeza_inc=0.0):
    """avatar cuadrado propio (~2 m): piernas, torso, brazos y cabeza cúbica con cara de puntos.
    av: dict(cabeza, torso, brazos, piernas, cara: normal|ninguna|sonrisa|miedo, gorra). pose: dict(paso=fase al andar, brazo=0-1 levanta el brazo derecho,
    saluda=fase, mesa=0-1 brazos al frente, sentado=1, orejas=0-1 manos a los oídos). Devuelve dict con el centro de la cabeza y las 4 esquinas de la cara frontal (para pegar una imagen encima)."""
    p = pose or {}
    s = alto
    base = cadena(mover(x, y, z), rot_y(yaw), escala(s))
    sw = math.sin(p.get("paso", 0.0) * 2 * math.pi) * 0.6 if "paso" in p else 0.0
    # piernas
    if p.get("sentado"):                  # sentado (silla_b): muslos hacia delante y espinillas al suelo. Usa y = SENT_Y * alto
        for lado in (-1, 1):
            esc.add(caja(0.38, 0.38, 0.72, av["piernas"]), cadena(base, mover(lado * 0.21, 0.82, 0.3)))
            esc.add(caja(0.38, 0.7, 0.4, av["piernas"]), cadena(base, mover(lado * 0.21, 0.48, 0.5)))
            esc.add(caja(0.39, 0.16, 0.44, _osc(av["piernas"], 0.55)), cadena(base, mover(lado * 0.21, 0.21, 0.52)))
    for lado in (-1, 1):
        if p.get("sentado"): break
        M = cadena(base, mover(lado * 0.21, 0.82, 0), rot_x(sw * lado), mover(0, -0.41, 0))
        esc.add(caja(0.38, 0.82, 0.4, av["piernas"]), M)
        esc.add(caja(0.39, 0.16, 0.42, _osc(av["piernas"], 0.55)), cadena(M, mover(0, -0.33, 0.01)))
    # torso
    esc.add(caja(0.84, 0.84, 0.42, av["torso"]), cadena(base, mover(0, 1.24, 0)))
    # brazos
    for lado in (-1, 1):
        ang = -sw * lado
        if lado == 1 and p.get("brazo"): ang = -2.6 * p["brazo"] + 0.25 * math.sin(p.get("saluda", 0.0) * 6)
        if p.get("mesa"): ang = -1.15 * p["mesa"]          # brazos hacia delante (sobre la mesa, o cargando algo)
        if p.get("orejas"):                                 # manos a los oídos (tapándose los oídos), 0-1
            o = p["orejas"]
            M = cadena(base, mover(lado * 0.61, 1.56, 0.04 * o), rot_z(-lado * (math.pi - 0.62) * o), rot_x(-0.25 * o), mover(0, -0.38, 0))
            esc.add(caja(0.34, 0.8, 0.36, av["torso"] if av.get("mangas") else av["brazos"]), M)
            continue
        M = cadena(base, mover(lado * 0.61, 1.56, 0), rot_x(ang), rot_z(lado * 0.04), mover(0, -0.38, 0))
        esc.add(caja(0.36, 0.8, 0.38, av["torso"] if av.get("mangas") else av["brazos"]), M)
    # cabeza
    HC = cadena(base, mover(0, 1.98, 0), rot_y(cabeza_yaw), rot_x(cabeza_inc))
    esc.add(caja(0.66, 0.66, 0.66, av["cabeza"]), HC)
    if av.get("gorra"):
        esc.add(caja(0.7, 0.18, 0.7, av["gorra"]), cadena(HC, mover(0, 0.36, 0)))
        esc.add(caja(0.66, 0.06, 0.26, av["gorra"]), cadena(HC, mover(0, 0.3, 0.44)))
    c = av.get("cara", "normal"); oscuro = (20, 16, 24)
    if c in ("normal", "miedo", "sonrisa"):
        oy = 0.16 if c == "miedo" else 0.12
        for dx in (-0.15, 0.15): esc.add(caja(0.1, oy, 0.03, oscuro), cadena(HC, mover(dx, 0.06, 0.34)))
        if c == "normal": esc.add(caja(0.24, 0.05, 0.03, oscuro), cadena(HC, mover(0, -0.14, 0.34)))
        if c == "miedo": esc.add(caja(0.12, 0.14, 0.03, oscuro), cadena(HC, mover(0, -0.15, 0.34)))
        if c == "sonrisa":
            esc.add(caja(0.5, 0.05, 0.03, oscuro), cadena(HC, mover(0, -0.15, 0.34)))
            for dx in (-0.25, 0.25): esc.add(caja(0.05, 0.12, 0.03, oscuro), cadena(HC, mover(dx, -0.1, 0.34)))
    if c == "dormida":                    # dormido: ojos cerrados (rayitas) y boca pequeña entreabierta
        for dx in (-0.15, 0.15): esc.add(caja(0.16, 0.035, 0.03, oscuro), cadena(HC, mover(dx, 0.03, 0.34)))
        esc.add(caja(0.1, 0.07, 0.03, oscuro), cadena(HC, mover(0, -0.15, 0.34)))
    if c in ("mirada", "censo"):          # vecino que te mira: ojos blancos que brillan en la oscuridad, sin boca
        for dx in (-0.15, 0.15):
            esc.add(caja(0.18, 0.16, 0.03, (255, 255, 240)), cadena(HC, mover(dx, 0.05, 0.34)), True, sesgo=0.02)
            esc.add(caja(0.05, 0.05, 0.03, oscuro), cadena(HC, mover(dx, 0.05, 0.36)), True, sesgo=0.04)
    if c == "censo":                      # el del censo: ojos que brillan + sonrisa fina demasiado ancha
        esc.add(caja(0.52, 0.04, 0.03, oscuro), cadena(HC, mover(0, -0.17, 0.34)), True, sesgo=0.03)
        for dx in (-0.27, 0.27): esc.add(caja(0.05, 0.1, 0.03, oscuro), cadena(HC, mover(dx, -0.12, 0.34)), True, sesgo=0.03)
    if c == "hueca":                      # lo que vive en las casas: cuencas negras enormes con un punto blanco
        for dx in (-0.15, 0.15):
            esc.add(caja(0.2, 0.26, 0.03, (4, 2, 6)), cadena(HC, mover(dx, 0.02, 0.34)), True, sesgo=0.02)
            esc.add(caja(0.05, 0.05, 0.03, (255, 255, 255)), cadena(HC, mover(dx, 0.0, 0.36)), True, sesgo=0.04)
        esc.add(caja(0.36, 0.04, 0.03, (4, 2, 6)), cadena(HC, mover(0, -0.2, 0.34)), True, sesgo=0.02)
    P =lambda px, py, pz: tuple((HC @ np.array([px, py, pz, 1.0]))[:3])
    return dict(cabeza=P(0, 0, 0), cara=[P(-0.33, 0.33, 0.335), P(0.33, 0.33, 0.335), P(0.33, -0.33, 0.335), P(-0.33, -0.33, 0.335)])

def proyectar(cam, p):
    Vm = cam.vista(); x, y, z = (Vm @ np.array([*p, 1.0]))[:3]
    if z > -0.1: return None
    f = 1 / math.tan(math.radians(cam.fov) / 2); asp = W / H
    return ((x * f / asp / -z * 0.5 + 0.5) * W, (-y * f / -z * 0.5 + 0.5) * H, -z)

def pegar_en_cara(img, cam, esquinas, foto):
    """pega 'foto' en la cara frontal de la cabeza (transformación de perspectiva)"""
    q = [proyectar(cam, p) for p in esquinas]
    if any(v is None for v in q): return img
    dst = [(v[0], v[1]) for v in q]
    w, h = foto.size; src = [(0, 0), (w, 0), (w, h), (0, h)]
    A = []; B = []
    for (X, Y), (u, v) in zip(dst, src):
        A.append([X, Y, 1, 0, 0, 0, -u * X, -u * Y]); B.append(u)
        A.append([0, 0, 0, X, Y, 1, -v * X, -v * Y]); B.append(v)
    coef = np.linalg.solve(np.array(A, float), np.array(B, float))
    warped = foto.convert("RGBA").transform(img.size, Image.PERSPECTIVE, tuple(coef), Image.NEAREST)
    mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).polygon(dst, fill=255)
    out = img.copy(); out.paste(warped.convert("RGB"), (0, 0), mask)
    return out

# ---------- interfaz del juego (propia) ----------
def _panel(img, box, r=22, fill=(10, 6, 24, 180), outline=None, width=0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
    return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")

def chat_juego(img, mensajes, x=40, y=1020, w=1000, p=1.0, escribiendo=None, t=0.0, size=46, max_lineas=5):
    """chat del juego: panel oscuro translúcido con mensajes "[usuario]: texto" (usuario en su color).
    mensajes: [(usuario, texto, color, aparicion 0-1)] (aparicion opcional). escribiendo: texto en la caja de escribir (con cursor).
    Un texto que empiece por '#' se dibuja como 'nombre real' censurado (borroso, rojo)."""
    if p <= 0: return img
    vis = [m for m in mensajes if (m[3] if len(m) > 3 else 1.0) > 0][-max_lineas:]
    lh = int(size * 1.45)
    hgt = 70 + lh * max(1, len(vis)) + (lh + 20 if escribiendo is not None else 0)
    y0 = y - (1 - ease_back(p)) * 40
    img = _panel(img, (x, y0, x + w, y0 + hgt), fill=(10, 6, 30, int(190 * min(1, p * 2))), outline=(255, 255, 255, 60), width=3)
    d = ImageDraw.Draw(img)
    d.text((x + 28, y0 + 34), tr("CHAT"), font=fj(30), fill=(200, 190, 255), anchor="lm")
    d.ellipse((x + w - 50, y0 + 22, x + w - 26, y0 + 46), fill=(80, 255, 120))
    yy = y0 + 70 + lh / 2
    for m in vis:
        u, txt, col = m[0], m[1], m[2]
        a = m[3] if len(m) > 3 else 1.0
        dx = (1 - ease_back(a)) * -60
        tag = f"[{u}]:"
        d.text((x + 28 + dx, yy), tag, font=fj(size), fill=col, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
        tx = x + 28 + dx + d.textlength(tag, font=fj(size)) + 16
        if txt.startswith("#"):
            img = nombre_censurado(img, tx, yy, txt[1:], size, t)
            d = ImageDraw.Draw(img)
        else:
            d.text((tx, yy), txt, font=fj(size), fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
        yy += lh
    if escribiendo is not None:
        bx0, by0 = x + 20, y0 + hgt - lh - 14
        d.rounded_rectangle((bx0, by0, x + w - 20, by0 + lh), 14, fill=(255, 255, 255))
        cur = "|" if int(t * 3) % 2 == 0 else ""
        d.text((bx0 + 20, by0 + lh / 2), (escribiendo or "") + cur, font=fj(size - 4), fill=(30, 30, 40), anchor="lm")
        if not escribiendo:
            d.text((bx0 + 20, by0 + lh / 2), "  " + tr("Escribe un mensaje…"), font=fj(size - 8), fill=(150, 150, 160), anchor="lm")
    return img

def nombre_censurado(img, x, y, nombre, size, t=0.0):
    """tu nombre real, borroso y en rojo (cada espectador lee el suyo)"""
    fn = fj(int(size * 1.1)); tw = int(ImageDraw.Draw(img).textlength(nombre, font=fn)) + 20; th = int(size * 1.4)
    capa = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(capa).text((10, th / 2), nombre, font=fn, fill=(255, 50, 70, 255), anchor="lm", stroke_width=2, stroke_fill=(120, 0, 20))
    px = 13                                                    # pixelado: censura (cada espectador "lee" el suyo)
    capa = capa.resize((max(1, tw // px), max(1, th // px)), Image.BILINEAR).resize((tw, th), Image.NEAREST)
    img = img.convert("RGBA"); img.alpha_composite(capa, (int(x), int(y - th / 2)))
    return img.convert("RGB")

def toast(img, texto, p=1.0, y=300, col=(80, 255, 140), icono="+"):
    """aviso del juego que baja desde arriba ("se unió al servidor")"""
    if p <= 0: return img
    q = ease_back(min(1, p)); d0 = ImageDraw.Draw(img)
    tw = d0.textlength(texto, font=fj(46))
    x0 = 540 - tw / 2 - 90; x1 = 540 + tw / 2 + 40; yy = y - (1 - q) * 160
    img = _panel(img, (x0, yy - 52, x1, yy + 52), 52, fill=(14, 10, 34, 230), outline=col + (255,), width=5)
    d = ImageDraw.Draw(img)
    d.ellipse((x0 + 18, yy - 34, x0 + 86, yy + 34), fill=col)
    d.text((x0 + 52, yy - 2), icono, font=fj(52), fill=(14, 10, 34), anchor="mm")
    d.text((x0 + 104, yy), texto, font=fj(46), fill=(255, 255, 255), anchor="lm")
    return img

def hud(img, jugadores="1/1", nombre_srv="SERVIDOR PRIVADO", y=280, candado=True, alerta=False, t=0.0):
    """barra superior del juego: nombre del servidor, candado y número de jugadores"""
    img = _panel(img, (150, y - 44, 930, y + 44), 44, fill=(14, 10, 34, 200))
    d = ImageDraw.Draw(img)
    if candado:
        d.rounded_rectangle((190, y - 8, 230, y + 24), 6, fill=AMARILLO)
        d.arc((196, y - 32, 224, y + 4), 180, 360, fill=AMARILLO, width=6)
    d.text((250, y), tr(nombre_srv), font=fj(38), fill=(255, 255, 255), anchor="lm")
    col = ROJO if alerta and int(t * 4) % 2 == 0 else (80, 255, 140)
    d.ellipse((740, y - 26, 772, y + 6), fill=col); d.rounded_rectangle((730, y + 4, 782, y + 30), 10, fill=col)
    d.text((800, y + 2), jugadores, font=fj(44), fill=col if alerta else (255, 255, 255), anchor="lm")
    return img

LOGO_COLS = [ROSA, NARANJA, AMARILLO, LIMA, CIAN, AZUL, MORADO, ROSA]
def logo_blokitos(img, cx, cy, s=1.0, t=0.0, p=1.0):
    """logo propio: cada letra de BLOKITOS en un bloque de color con canto oscuro, un poco torcidos y saltando"""
    if p <= 0: return img
    d = ImageDraw.Draw(img)
    letras = "BLOKITOS"; lado = 112 * s; sep = 8 * s
    x0 = cx - (len(letras) * (lado + sep) - sep) / 2
    for i, ch in enumerate(letras):
        q = ease_back(clamp(p * 1.6 - i * 0.08))
        if q <= 0: continue
        bx = x0 + i * (lado + sep) + lado / 2; by = cy + math.sin(t * 5 + i * 0.8) * 8 * s
        l = lado * q / 2; col = LOGO_COLS[i]; prof = 16 * s * q
        d.rounded_rectangle((bx - l, by - l + prof, bx + l, by + l + prof), int(14 * s), fill=_osc(col, 0.5))
        d.rounded_rectangle((bx - l, by - l, bx + l, by + l), int(14 * s), fill=col, outline=(255, 255, 255), width=max(1, int(4 * s)))
        d.text((bx, by + 2 * s), ch, font=font(int(86 * s * q) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=int(7 * s), stroke_fill=(20, 10, 40))
    return img

def cara_webcam(w=240, h=240, t=0.0, ojos=1.0):
    """imagen de webcam pixelada: tú, a oscuras, iluminado por la pantalla"""
    im = Image.new("RGB", (w, h), (12, 16, 30)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h * 0.5), fill=(20, 26, 44))                                         # pared del cuarto
    d.rectangle((w * 0.68, h * 0.06, w * 0.92, h * 0.42), fill=(34, 40, 62))                    # ventana detrás
    luz = (120, 150, 230)
    d.ellipse((w * 0.18, h * 0.72, w * 0.82, h * 1.25), fill=(46, 56, 96))                      # hombros
    d.rectangle((w * 0.42, h * 0.6, w * 0.58, h * 0.78), fill=(90, 104, 160))                   # cuello
    d.ellipse((w * 0.3, h * 0.16, w * 0.7, h * 0.7), fill=luz)                                  # cara
    d.chord((w * 0.28, h * 0.1, w * 0.72, h * 0.46), 180, 360, fill=(24, 20, 30))               # pelo
    if ojos > 0:
        for ex in (0.41, 0.59):
            d.ellipse((w * (ex - 0.045), h * 0.38, w * (ex + 0.045), h * 0.46), fill=(250, 250, 255))
            d.ellipse((w * (ex - 0.018), h * 0.4, w * (ex + 0.018), h * 0.44), fill=(10, 10, 20))
    d.ellipse((w * 0.45, h * 0.55, w * 0.55, h * 0.62), fill=(40, 30, 50))                     # boca abierta
    sm = im.resize((24, 24), Image.BILINEAR).resize((w, h), Image.NEAREST)                      # pixelada (cámara del juego)
    a = np.asarray(sm).astype(np.float32)
    a += np.random.default_rng(int(t * 12)).normal(0, 6, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def en_vivo(img, x, y, t=0.0, s=1.0):
    d = ImageDraw.Draw(img)
    if int(t * 2.5) % 2 == 0: d.ellipse((x, y - 16 * s, x + 32 * s, y + 16 * s), fill=ROJO)
    d.text((x + 46 * s, y), tr("EN VIVO"), font=fj(int(44 * s)), fill=(255, 255, 255), anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0))
    return img

# =====================================================================================================
# PUEBLO DE BLOQUES ("EN ESTE PUEBLO…" en estilo BLOKITOS, desde el 8/12/2026). Ver pueblo.md.
#   esc = escena_pueblo_b()
#   L, info = calle_b(esc, casas={11: dict(cortinas=(1, 1))}, t=t)    # calle a lo largo de z; casas a x=±CALLE_X; iglesia al fondo
#   vecino_b(esc, x, z, yaw, k)                                       # vecino-avatar quieto, mirando (ojos que brillan)
#   habitante_b(esc, x, z, yaw)                                        # lo que vive en las casas (alto, negro, cuencas vacías)
#   L = sala_b(esc, cortina=0, velas=2, fuera=[...])                   # tu salón: ventana en z=0, la calle fuera (z > 0)
#   L = plaza_b(esc, t)                                                # plaza con pozo, casas alrededor e iglesia
#   img = render_bloques(esc, cam, L, CIELO_PUEBLO)
#   img = placa(img, cam, pos, "vecino_07")  · numero_juego(img, n, t) · rotulo_pueblo_b(img, lineas, t) · tarjeta_pueblo_b(img, t)
# =====================================================================================================
CIELO_PUEBLO = ((6, 4, 30), (52, 22, 92))
NIEBLA_PUEBLO = ((30, 18, 64), 20.0, 70.0)
CESPED = ((30, 104, 58), (24, 86, 50))
PIEDRA = ((84, 82, 118), (70, 68, 102))
COLS_CASA = [(236, 80, 120), (50, 160, 230), (250, 150, 40), (110, 200, 60), (160, 90, 230), (50, 200, 180), (250, 100, 60), (230, 196, 50)]
TEJADOS = [(140, 36, 70), (40, 60, 160), (180, 60, 30), (40, 110, 50), (84, 40, 140), (26, 110, 110)]
CORTINAS = [(255, 120, 170), (120, 220, 255), (255, 200, 90), (190, 255, 120)]
CORT_CERRADA = (210, 24, 56)
LUZ_VEN = (255, 214, 110)
SIL = (14, 8, 24)
CALLE_X = 4.6
CASAS_Zb = [6.0, -0.4, -6.8, -13.2, -19.6, -26.0, -32.4]
VECINOS = [dict(cabeza=(232, 170, 120), torso=(150, 40, 60), brazos=(232, 170, 120), piernas=(40, 40, 70), cara="mirada", gorra=None),
           dict(cabeza=(190, 130, 90), torso=(40, 90, 160), brazos=(40, 90, 160), piernas=(30, 30, 40), cara="mirada", gorra=(60, 40, 30), mangas=True),
           dict(cabeza=(240, 200, 150), torso=(90, 140, 50), brazos=(240, 200, 150), piernas=(70, 40, 30), cara="mirada", gorra=None),
           dict(cabeza=(150, 100, 70), torso=(110, 50, 140), brazos=(110, 50, 140), piernas=(40, 30, 50), cara="mirada", gorra=(30, 30, 36), mangas=True),
           dict(cabeza=(220, 160, 110), torso=(200, 120, 30), brazos=(220, 160, 110), piernas=(50, 50, 60), cara="mirada", gorra=None),
           dict(cabeza=(200, 150, 110), torso=(40, 130, 120), brazos=(40, 130, 120), piernas=(40, 36, 30), cara="mirada", gorra=(120, 30, 40), mangas=True)]
AV_VECINA = dict(cabeza=(226, 176, 136), torso=(110, 40, 120), brazos=(110, 40, 120), piernas=(50, 30, 60), cara="mirada", gorra=(200, 200, 210), mangas=True)
AV_HABITANTE = dict(cabeza=(236, 234, 240), torso=(10, 8, 14), brazos=(10, 8, 14), piernas=(10, 8, 14), cara="hueca", gorra=None)
AV_FAMILIA = [dict(cabeza=(160, 158, 166), torso=(110, 108, 118), brazos=(110, 108, 118), piernas=(80, 80, 88), cara="normal", gorra=None, mangas=True),
              dict(cabeza=(160, 158, 166), torso=(124, 120, 130), brazos=(160, 158, 166), piernas=(80, 80, 88), cara="normal", gorra=(130, 130, 136)),
              dict(cabeza=(160, 158, 166), torso=(100, 100, 110), brazos=(100, 100, 110), piernas=(80, 80, 88), cara="normal", gorra=None, mangas=True)]

def escena_pueblo_b(amb=0.42, niebla=None):
    esc = Escena(niebla=niebla or NIEBLA_PUEBLO, amb=amb, cielo=CLAVE); esc.etiquetas = []
    return esc

def _bx(esc, M, x0, y0, z0, x1, y1, z1, col, emite=False, sesgo=0.0, fondo=False):
    esc.add(caja(x1 - x0, y1 - y0, z1 - z0, col), cadena(M, mover((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), emite, fondo, sesgo)

def _pt(M, x, y, z): return tuple((M @ np.array([x, y, z, 1.0]))[:3])

def ventana_b(esc, M, wx, wy0, wy1, ww=1.1, cortina=0.0, col_cort=None, sil=(), velas=0, luz=1.0, t=0.0):
    """ventana de bloques en la fachada local z=0 (mira a +z). cortina 0 abierta - 1 cerrada.
    sil: [(x_rel, "v"|"alto")] siluetas mirando (v = vecino cuadrado; alto = lo que vive en las casas, con ojos). velas: en el alféizar."""
    x0, x1 = wx - ww / 2, wx + ww / 2; marco = (36, 22, 40)
    for (a0, b0, a1, b1) in ((x0 - 0.14, wy0 - 0.14, x0, wy1 + 0.14), (x1, wy0 - 0.14, x1 + 0.14, wy1 + 0.14),
                             (x0, wy1, x1, wy1 + 0.14), (x0, wy0 - 0.14, x1, wy0), (wx - 0.05, wy0, wx + 0.05, wy1)):
        _bx(esc, M, a0, b0, -0.02, a1, b1, 0.12, marco, sesgo=0.35)
    _bx(esc, M, x0, wy0, 0.0, x1, wy1, 0.03, tuple(int(v * (0.12 + 0.88 * luz)) for v in LUZ_VEN), emite=True, sesgo=0.1)
    cc = CORT_CERRADA if cortina > 0.5 else (col_cort or CORTINAS[0])
    cw = ww * (0.14 + 0.36 * cortina)
    for s in (-1, 1):
        a = wx + s * ww / 2; b = a - s * cw
        _bx(esc, M, min(a, b), wy0, 0.04, max(a, b), wy1, 0.06, _osc(cc, 0.45 + 0.5 * luz), emite=True, sesgo=0.2)
    if cortina < 0.7:
        for (sx, tipo) in sil:
            px = wx + sx * ww
            if tipo == "alto":
                _bx(esc, M, px - 0.11, wy0, 0.07, px + 0.11, wy1 - 0.02, 0.08, SIL, emite=True, sesgo=0.3)
                _bx(esc, M, px - 0.15, wy1 - 0.42, 0.07, px + 0.15, wy1 - 0.02, 0.085, SIL, emite=True, sesgo=0.31)
                for dx in (-0.065, 0.065): _bx(esc, M, px + dx - 0.035, wy1 - 0.3, 0.09, px + dx + 0.035, wy1 - 0.23, 0.1, (255, 255, 255), emite=True, sesgo=0.33)
            else:
                hy = wy0 + 0.5 * (wy1 - wy0)
                _bx(esc, M, px - 0.22, wy0, 0.08, px + 0.22, hy - 0.05, 0.09, SIL, emite=True, sesgo=0.32)
                _bx(esc, M, px - 0.14, hy - 0.05, 0.08, px + 0.14, hy + 0.23, 0.095, SIL, emite=True, sesgo=0.34)
    _bx(esc, M, x0 - 0.2, wy0 - 0.22, -0.02, x1 + 0.2, wy0 - 0.08, 0.3, (110, 100, 130), sesgo=0.4)       # alféizar
    for i in range(velas):
        vx = x0 + ww * (i + 0.5) / velas; fl = 1 + 0.25 * math.sin(t * 11 + i * 2.1)
        _bx(esc, M, vx - 0.05, wy0 - 0.08, 0.14, vx + 0.05, wy0 + 0.14, 0.24, (250, 246, 230), emite=True, sesgo=0.5)
        _bx(esc, M, vx - 0.035, wy0 + 0.14, 0.16, vx + 0.035, wy0 + 0.14 + 0.1 * fl, 0.22, (255, 170, 40), emite=True, sesgo=0.55)
    return _pt(M, wx, (wy0 + wy1) / 2, 0.1)

def casa_b(esc, x, z, yaw, col=COLS_CASA[0], tejado=TEJADOS[0], ancho=5.0, alto=3.4, fondo=4.0, cortinas=(0.0, 0.0), col_cort=None,
           sil=((), ()), velas=(0, 0), luz=1.0, t=0.0, farol=True, puerta_x=0.0):
    """casa de bloques con tejado escalonado, dos ventanas iluminadas, puerta y farol. (x, z) = centro de la fachada; yaw: hacia dónde mira."""
    M = cadena(mover(x, 0, z), rot_y(yaw))
    _bx(esc, M, -ancho / 2, 0, -fondo, ancho / 2, alto, 0, col)
    osc = _osc(col, 0.6)
    for sx in (-1, 1): _bx(esc, M, sx * ancho / 2 - 0.25, 0, -0.25, sx * ancho / 2 + 0.25, alto + 0.05, 0.12, osc, sesgo=0.05)    # esquinas de bloque
    _bx(esc, M, -ancho / 2, 0, -0.02, ancho / 2, 0.5, 0.08, _osc(col, 0.45), sesgo=0.02)                                          # zócalo
    for k in range(4):                                                                                                             # tejado escalonado
        dd = fondo + 0.8 - k * 1.25
        if dd <= 0.2: break
        _bx(esc, M, -ancho / 2 - 0.3, alto + k * 0.55, -fondo / 2 - dd / 2, ancho / 2 + 0.3, alto + (k + 1) * 0.55, -fondo / 2 + dd / 2,
            tejado if k % 2 == 0 else _osc(tejado, 0.8))
    _bx(esc, M, puerta_x - 0.6, 0, 0.0, puerta_x + 0.6, 2.3, 0.1, (70, 40, 30), sesgo=0.1)
    _bx(esc, M, puerta_x + 0.3, 1.1, 0.1, puerta_x + 0.42, 1.22, 0.16, AMARILLO, sesgo=0.2)
    V = [ventana_b(esc, M, sx * ancho * 0.3, 1.1, 2.6, cortina=cortinas[i], col_cort=col_cort, sil=sil[i], velas=velas[i], luz=luz, t=t)
         for i, sx in enumerate((-1, 1))]
    fp = None
    if farol:
        _bx(esc, M, puerta_x + 0.85, 2.3, 0.05, puerta_x + 1.25, 2.75, 0.45, (255, 200, 90), emite=True, sesgo=0.2)
        _bx(esc, M, puerta_x + 0.8, 2.75, 0.0, puerta_x + 1.3, 2.85, 0.5, (40, 30, 40), sesgo=0.25)
        fp = _pt(M, puerta_x + 1.05, 2.5, 0.9)
    return dict(ventanas=V, puerta=_pt(M, puerta_x, 1.2, 0.3), farol=fp, M=M)

def suelo_b(esc, x0=-26, x1=26, z0=14, z1=-58, calle=(-CALLE_X + 0.4, CALLE_X - 0.4), paso=4.0):
    """césped en baldosas grandes y calle de piedra en baldosas de 2 m (tablero de dos tonos)"""
    nz = int((z0 - z1) / paso)
    tramos = [(x0, calle[0]), (calle[1], x1)] if calle else [(x0, x1)]     # el césped no pisa la calle (orden de dibujo limpio)
    for j in range(nz):
        zz = z0 - (j + 0.5) * paso
        for (a, b) in tramos:
            xx = b if a == x0 and calle else a; i = 0
            while (xx > a + 0.01) if (a == x0 and calle) else (xx < b - 0.01):
                if a == x0 and calle:
                    w_ = min(paso, xx - a); cx = xx - w_ / 2; xx -= w_
                else:
                    w_ = min(paso, b - xx); cx = xx + w_ / 2; xx += w_
                esc.add(plano(w_, paso, CESPED[(i + j) % 2]), mover(cx, -0.02, zz), False, True)
                i += 1
    if calle:
        cw = calle[1] - calle[0]; n = int(cw / 2)
        for j in range(int((z0 - z1) / 2)):
            for i in range(n):
                esc.add(plano(cw / n, 2.0, PIEDRA[(i + j) % 2]), mover(calle[0] + cw / n * (i + 0.5), 0.0, z0 - j * 2 - 1), False, True, 1.0)

DIA = dict(on=False, sol=(26, 34, -70), cerros=(24, 40, 46))     # modo_dia(True): cielo_b pone sol y nubes en vez de luna y estrellas

def modo_dia(on=True, sol=(26, 34, -70), cerros=(46, 130, 70)):
    """cambia cielo_b (y todo lo que lo usa: calle_b, plaza_b, sala_b…) a cielo de día/atardecer: sol de bloques, nubes y cerros verdes"""
    DIA.update(on=on, sol=sol, cerros=cerros if on else (24, 40, 46))

def cielo_b(esc, semilla=5, luna_pos=(-16, 26, -72)):
    r = np.random.default_rng(semilla)
    if DIA["on"]:
        sx, sy, sz = DIA["sol"]
        esc.add(caja(8, 8, 0.5, (255, 236, 120)), cadena(mover(sx, sy, sz), rot_y(-0.2)), "cielo", True)
        esc.add(caja(5.6, 5.6, 0.5, (255, 250, 200)), cadena(mover(sx, sy, sz + 0.4), rot_y(-0.2)), "cielo", True)
        for k in range(7):                                                                     # nubes de bloques
            nx, ny, nz = r.uniform(-60, 60), r.uniform(22, 38), r.uniform(-80, -66)
            for j in range(3): esc.add(caja(5 - j, 1.6, 2.0, (250, 250, 255) if j % 2 == 0 else (230, 236, 255)),
                                       mover(nx + j * 2.6 - 2.6, ny + (j == 1) * 0.9, nz), "cielo", True)
        for k in range(6):
            esc.add(caja(14, 6 + 3 * (k % 3), 8, _osc(DIA["cerros"], 0.85 + 0.1 * (k % 2))), mover(-45 + k * 18, 2 + 1.5 * (k % 3), -78), False, True)
        return
    lx, ly, lz = luna_pos
    esc.add(caja(7, 7, 0.5, (250, 246, 220)), cadena(mover(lx, ly, lz), rot_y(0.2)), "cielo", True)
    _cubo(esc, lx - 1.5, ly + 1.0, lz + 0.5, 1.3, (220, 214, 186), emite="cielo", sz=0.6)
    _cubo(esc, lx + 1.6, ly - 1.4, lz + 0.5, 1.0, (220, 214, 186), emite="cielo", sz=0.6)
    for _ in range(40):
        a = r.uniform(-1.5, 1.5); el = r.uniform(0.2, 0.9); R_ = 85
        sx, sy, sz = R_ * math.sin(a) * math.cos(el), R_ * math.sin(el), -R_ * math.cos(a) * math.cos(el)
        s = r.uniform(0.4, 0.9)
        esc.add(caja(s, s, s, (255, 255, 235)), mover(sx, sy, sz), "cielo", True)
    for k in range(6):                                                                       # cerros de bloques al fondo
        esc.add(caja(14, 6 + 3 * (k % 3), 8, (24, 40, 46)), mover(-45 + k * 18, 2 + 1.5 * (k % 3), -78), False, True)

def iglesia_b(esc, x=0.0, z=-42.0, yaw=0.0, campana=0.0, luz=1.0):
    """iglesia de bloques: nave, tejado escalonado, campanario con campana amarilla que se balancea, ventana redonda (cuadrada) que brilla"""
    M = cadena(mover(x, 0, z), rot_y(yaw))
    PAL = (200, 196, 230); OSC = (150, 140, 190)
    _bx(esc, M, -4.5, 0, -9, 4.5, 7.0, 0, PAL)
    for k in range(5):
        w = 10.0 - k * 2.0
        _bx(esc, M, -w / 2, 7.0 + k * 0.7, -9.2, w / 2, 7.7 + k * 0.7, 0.3, (120, 40, 90) if k % 2 == 0 else (150, 50, 110))
    _bx(esc, M, -1.3, 0, 0, 1.3, 3.8, 0.12, (70, 40, 30), sesgo=0.1)
    _bx(esc, M, -0.9, 4.6, 0, 0.9, 6.4, 0.08, _osc(LUZ_VEN, 0.2 + 0.8 * luz), emite=True, sesgo=0.1)
    _bx(esc, M, -0.08, 4.6, 0.08, 0.08, 6.4, 0.12, (30, 20, 40), sesgo=0.2); _bx(esc, M, -0.9, 5.42, 0.08, 0.9, 5.58, 0.12, (30, 20, 40), sesgo=0.2)
    _bx(esc, M, 4.5, 0, -3.5, 8.0, 13.0, 0, OSC)                                              # campanario
    _bx(esc, M, 5.2, 10.0, 0.0, 7.3, 12.2, 0.05, (10, 6, 20), sesgo=0.05)
    cm = cadena(M, mover(6.25, 12.0, 0.15), rot_z(campana))
    esc.add(caja(0.9, 1.0, 0.9, AMARILLO), cadena(cm, mover(0, -0.6, 0)), False, False, 0.2)
    _bx(esc, M, 4.2, 13.0, -3.8, 8.3, 13.6, 0.3, (120, 40, 90))
    _bx(esc, M, 5.0, 13.6, -3.0, 7.5, 14.6, -0.5, (150, 50, 110))
    _bx(esc, M, 6.1, 14.6, -1.9, 6.4, 16.4, -1.6, (40, 30, 50)); _bx(esc, M, 5.6, 15.6, -1.9, 6.9, 15.9, -1.6, (40, 30, 50))
    return M

def pozo_b(esc, x, z, s=1.0):
    """pozo de bloques: anillo de piedra, agua negra, dos postes, travesaño y cubo"""
    M = cadena(mover(x, 0, z), escala(s))
    for i in range(-1, 2):
        for j in range(-1, 2):
            if i == 0 and j == 0: continue
            _bx(esc, M, i * 0.8 - 0.4, 0, j * 0.8 - 0.4, i * 0.8 + 0.4, 0.9, j * 0.8 + 0.4, PIEDRA[(i + j) % 2] if (i + j) % 2 else (100, 98, 130))
    _bx(esc, M, -0.4, 0.6, -0.4, 0.4, 0.82, 0.4, (4, 4, 12), emite=True)
    for sx in (-1, 1): _bx(esc, M, sx * 1.1 - 0.15, 0.9, -0.15, sx * 1.1 + 0.15, 2.6, 0.15, (90, 56, 34))
    _bx(esc, M, -1.4, 2.6, -0.2, 1.4, 2.85, 0.2, (110, 66, 40))
    _bx(esc, M, -1.5, 2.85, -1.0, 1.5, 3.1, 1.0, (140, 36, 70))
    _bx(esc, M, -0.2, 1.4, -0.2, 0.2, 1.8, 0.2, (150, 150, 170))
    _bx(esc, M, -0.02, 1.8, -0.02, 0.02, 2.6, 0.02, (60, 50, 40))

def vecino_b(esc, x, z, yaw=0.0, k=0, av=None, alto=1.0, y=0.0, vela=False, t=0.0, cabeza_yaw=0.0, cabeza_inc=0.0, pose=None):
    """vecino-avatar de bloques quieto, mirando (ojos blancos que brillan). vela=True: con una vela en la mano. Devuelve (info, luz)."""
    a = dict(av or VECINOS[k % len(VECINOS)])
    po = dict(pose or {})
    if vela: po["brazo"] = po.get("brazo", 0.42)
    inf = avatar_bloque(esc, a, x, z, y, yaw=yaw, pose=po, alto=alto, cabeza_yaw=cabeza_yaw, cabeza_inc=cabeza_inc)
    lz = None
    if vela:
        fl = 1 + 0.2 * math.sin(t * 13 + x)
        Mv = cadena(mover(x, y, z), rot_y(yaw), escala(alto), mover(0.61, 1.28, 0.5))
        esc.add(caja(0.12, 0.3, 0.12, (250, 246, 230)), Mv, True, False, 0.3)
        esc.add(caja(0.08, 0.12 * fl, 0.08, (255, 170, 40)), cadena(Mv, mover(0, 0.22, 0)), True, False, 0.35)
        lz = Luz(_pt(Mv, 0, 0.3, 0.2), (255, 170, 90), 2.6, fuerza=0.8)
    return inf, lz

def habitante_b(esc, x, z, yaw=0.0, alto=1.35, inclina=0.0):
    return avatar_bloque(esc, AV_HABITANTE, x, z, 0.0, yaw=yaw, alto=alto, cabeza_inc=inclina)

def calle_b(esc, casas=None, t=0.0, n=6, velas_todas=0, luz=1.0, iglesia=True, campana=0.0, faroles=(0, 1, 2), siluetas=True):
    """calle del pueblo de bloques de noche. casas: {índice: kwargs de casa_b}. Índices 0..n-1 lado izquierdo (x=-CALLE_X, mira a +x),
    10..10+n-1 lado derecho (x=+CALLE_X, mira a -x). Devuelve (luces, info)."""
    casas = casas or {}
    suelo_b(esc); cielo_b(esc)
    info = {}
    for lado, base, yaw in ((-1, 0, math.pi / 2), (1, 10, -math.pi / 2)):
        for i in range(n):
            k = base + i; sem = i * 3 + (1 if lado > 0 else 0)
            sil = (((0.0, "v"),) if sem % 3 != 1 else (), ((0.05, "v"),) if sem % 4 != 2 else ()) if siluetas else ((), ())
            kw = dict(col=COLS_CASA[(i * 3 + (0 if lado < 0 else 5)) % len(COLS_CASA)], tejado=TEJADOS[(i * 2 + (lado > 0)) % len(TEJADOS)],
                      col_cort=CORTINAS[(i + (lado > 0)) % len(CORTINAS)], alto=3.4 + 0.5 * (sem % 3 == 0), sil=sil,
                      velas=(velas_todas, velas_todas), t=t, luz=luz)
            kw.update(casas.get(k, {}))
            info[k] = casa_b(esc, lado * CALLE_X, CASAS_Zb[i], yaw, **kw)
    if iglesia: iglesia_b(esc, 0.0, -42.0, campana=campana, luz=luz)
    L_ = [Luz((-10, 30, 10), (150, 150, 255), 120, fuerza=0.5)]
    for j in faroles:
        for base in (0, 10):
            f = info.get(base + j, {}).get("farol")
            if f: L_.append(Luz(f, (255, 190, 110), 7.0, fuerza=0.9 * luz))
    return L_, info

def plaza_b(esc, t=0.0, sil_alto=True, luz=1.0):
    """plaza del pueblo: pozo en el centro (0, 0), cuatro casas alrededor mirando al pozo, iglesia al fondo. Devuelve las luces."""
    suelo_b(esc, calle=None); cielo_b(esc)
    for i in range(-4, 4):
        for j in range(-4, 4):
            esc.add(plano(2.0, 2.0, PIEDRA[(i + j) % 2]), mover(i * 2 + 1, 0.0, j * 2 + 1), False, True, 1.0)
    pozo_b(esc, 0, 0)
    L_ = [Luz((-10, 30, 10), (150, 150, 255), 120, fuerza=0.5)]
    sil = (((-0.2, "v"), (0.22, "alto")), ((0.2, "v"), (-0.22, "alto"))) if sil_alto else (((0.0, "v"),), ((0.0, "v"),))
    for k, (x, z, yaw) in enumerate(((-9.5, -2.5, math.pi / 2), (9.5, -2.5, -math.pi / 2), (-9.5, 4.5, math.pi / 2), (9.5, 4.5, -math.pi / 2),
                                       (-5.0, -10.5, 0.0), (5.0, -10.5, 0.0))):
        r = casa_b(esc, x, z, yaw, col=COLS_CASA[(k * 3 + 1) % 8], tejado=TEJADOS[k % 6], col_cort=CORTINAS[k % 4], sil=sil, t=t, luz=luz)
        if r["farol"] and k < 4: L_.append(Luz(r["farol"], (255, 190, 110), 7.0, fuerza=0.9))
    iglesia_b(esc, 0.0, -24.0, luz=luz)
    for (fx, fz) in ((-4.5, 4.5), (4.5, -4.5)):                                              # farolas de bloques
        _cubo(esc, fx, 1.5, fz, 0.3, (40, 30, 50), sy=3.0)
        _cubo(esc, fx, 3.25, fz, 0.6, (255, 200, 90), emite=True)
        L_.append(Luz((fx, 3.2, fz), (255, 190, 110), 8.0, fuerza=0.9))
    return L_

SALA_X0, SALA_X1, SALA_Z0 = -3.4, 3.4, -5.0
VEN_B = (-1.0, 1.0, 1.0, 2.5)             # ventana del salón (x0, x1, y0, y1) en la pared z=0

def sala_b(esc, cortina=0.0, velas=0, luz=1.0, fuera=(), t=0.0, enfrente=True, muebles=True, col_fachada=(50, 160, 230), col_dentro=(240, 210, 150), ven=None):
    """tu salón de bloques: pared delantera (z=-0.4..0) con la ventana VEN_B; fuera la calle (z>0) y casas de enfrente en z=+10.
    cortina: 0 abierta - 1 cerrada (por dentro). velas en el alféizar de dentro. fuera: [(x, z, yaw, kw de vecino_b)]. Devuelve las luces."""
    x0, x1, y0, y1 = ven or VEN_B; I = np.eye(4); H_ = 3.2          # ven: otra ventana (x0, x1, y0, y1), p. ej. más grande
    for zz0, zz1, c in ((-0.1, 0.0, col_fachada), (-0.4, -0.1, col_dentro)):
        _bx(esc, I, SALA_X0, 0, zz0, x0, H_, zz1, c); _bx(esc, I, x1, 0, zz0, SALA_X1, H_, zz1, c)
        _bx(esc, I, x0, 0, zz0, x1, y0, zz1, c); _bx(esc, I, x0, y1, zz0, x1, H_, zz1, c)
    for (a0, b0, a1, b1) in ((x0 - 0.12, y0 - 0.12, x0, y1 + 0.12), (x1, y0 - 0.12, x1 + 0.12, y1 + 0.12), (x0, y1, x1, y1 + 0.12)):
        _bx(esc, I, a0, b0, -0.45, a1, b1, 0.05, (36, 22, 40), sesgo=0.15)
    _bx(esc, I, x0 - 0.2, y0 - 0.1, -0.6, x1 + 0.2, y0, 0.3, (110, 100, 130), sesgo=0.12)
    _bx(esc, I, SALA_X0, 0, SALA_Z0, SALA_X1, H_, SALA_Z0 + 0.2, col_dentro)
    _bx(esc, I, SALA_X0 - 0.2, 0, SALA_Z0, SALA_X0, H_, -0.4, _osc(col_dentro, 0.9))
    _bx(esc, I, SALA_X1, 0, SALA_Z0, SALA_X1 + 0.2, H_, -0.4, _osc(col_dentro, 0.9))
    for i in range(7):                                                                         # suelo de tablones (dos tonos)
        for j in range(5):
            esc.add(plano(1.0, 0.92, (150, 90, 50) if (i + j) % 2 else (128, 74, 42)), mover(SALA_X0 + 0.5 + i * 0.97, 0.0, SALA_Z0 + 0.6 + j * 0.92), False, True)
    _bx(esc, I, SALA_X0 - 0.2, H_, SALA_Z0, SALA_X1 + 0.2, H_ + 0.2, 0.3, (90, 56, 40), fondo=False)
    _bx(esc, I, 1.7, 0, SALA_Z0 + 0.2, 2.7, 2.3, SALA_Z0 + 0.24, (6, 4, 10), emite=True, sesgo=0.05)    # pasillo oscuro
    if muebles:
        _bx(esc, I, -1.4, 0, -3.8, 1.4, 0.55, -2.9, (200, 50, 90)); _bx(esc, I, -1.4, 0.55, -3.8, 1.4, 1.2, -3.45, (170, 40, 76))   # sofá
        for s in (-1, 1): _bx(esc, I, s * 1.4 - 0.15 * (1 + s) + 0.0, 0, -3.8, s * 1.4 + 0.15 * (1 - s), 0.8, -2.9, (170, 40, 76))
        _bx(esc, I, -3.0, 0, -4.6, -2.4, 0.7, -4.0, (110, 70, 40))
        _bx(esc, I, -2.85, 0.7, -4.45, -2.55, 1.4, -4.15, _osc((255, 220, 150), 0.2 + 0.8 * luz), emite=luz > 0.05)
    cw = lerp(0.6, (x1 - x0) / 2 + 0.05, cortina)                                              # cortinas por dentro (cortina > 1: del todo)
    _bx(esc, I, x0 - 0.8, y1 + 0.2, -0.62, x1 + 0.8, y1 + 0.28, -0.55, (40, 30, 24), sesgo=0.2)
    for s in (-1, 1):
        a = (x0 + x1) / 2 + s * ((x1 - x0) / 2 + 0.7); b = a - s * cw
        _bx(esc, I, min(a, b), 0.6, -0.6, max(a, b), y1 + 0.2, -0.5, CORT_CERRADA, sesgo=0.25)
        for kk in range(3):
            fx = a - s * cw * (0.2 + 0.3 * kk)
            _bx(esc, I, fx - 0.04, 0.6, -0.64, fx + 0.04, y1 + 0.2, -0.6, _osc(CORT_CERRADA, 0.7), sesgo=0.27)
    for i in range(velas):
        vx = (x0 + x1) / 2 + (i - (velas - 1) / 2) * 0.6; fl = 1 + 0.25 * math.sin(t * 11 + i * 2.1)
        _bx(esc, I, vx - 0.06, y0, -0.35, vx + 0.06, y0 + 0.26, -0.23, (250, 246, 230), emite=True, sesgo=0.3)
        _bx(esc, I, vx - 0.04, y0 + 0.26, -0.33, vx + 0.04, y0 + 0.26 + 0.12 * fl, -0.25, (255, 170, 40), emite=True, sesgo=0.35)
    suelo_b(esc, x0=-28, x1=28, z0=30, z1=-2, calle=(1.5, 8.5), paso=4.0)
    cielo_b(esc, luna_pos=(-14, 24, 70))
    Lf = []
    if enfrente:
        for k, cx in enumerate((-6.5, 0.0, 6.5)):
            r = casa_b(esc, cx, 10.5, math.pi, col=COLS_CASA[(k * 3 + 2) % 8], tejado=TEJADOS[(k + 2) % 6], col_cort=CORTINAS[k % 4],
                       sil=(((0.0, "v"),), ()) if k != 1 else ((), ((0.1, "v"),)), t=t, luz=luz)
            if r["farol"]: Lf.append(Luz(r["farol"], (255, 190, 110), 7.0, fuerza=0.8))
    L_ = [Luz((-8.0, 20.0, 30.0), (150, 150, 255), 90.0, fuerza=0.5)] + Lf
    for (vx, vz, vy, kw) in fuera:
        _, lv = vecino_b(esc, vx, vz, vy, t=t, **kw)
        if lv: L_.append(lv)
    if luz > 0.02: L_.append(Luz((-2.4, 2.0, -3.6), (255, 200, 140), 7.5, fuerza=0.9 * luz))
    if velas: L_.append(Luz((0.0, 1.4, -0.8), (255, 170, 90), 3.5, fuerza=0.7))
    return L_

def placa(img, cam, pos, texto, col=(255, 255, 255), size=40, minimo=26):
    """nombre de usuario flotando sobre la cabeza (como en los juegos online)"""
    q = proyectar(cam, pos)
    if not q or not (-100 < q[0] < W + 100): return img
    s = int(clamp(size * 3.2 / q[2], minimo, 70))
    d = ImageDraw.Draw(img); tw = d.textlength(texto, font=fj(s))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((q[0] - tw / 2 - 14, q[1] - s * 0.72, q[0] + tw / 2 + 14, q[1] + s * 0.72), 12, fill=(0, 0, 0, 150))
    img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    ImageDraw.Draw(img).text((q[0], q[1]), texto, font=fj(s), fill=col, anchor="mm")
    return img

def numero_juego(img, n, t, y=330, col=ROJO):
    """número grande del bloque (1, 2, 3…) dentro de un bloque de color con canto, que entra con rebote"""
    p = ease_back(seg(t, 0.0, 0.35))
    if p <= 0: return img
    d = ImageDraw.Draw(img); l = 110 * p; prof = 22 * p; cx = W / 2
    d.rounded_rectangle((cx - l, y - l + prof, cx + l, y + l + prof), 26, fill=_osc(col, 0.45))
    d.rounded_rectangle((cx - l, y - l, cx + l, y + l), 26, fill=col, outline=(255, 255, 255), width=8)
    d.text((cx, y + 4), str(n), font=font(int(170 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(20, 10, 40))
    return img

def rotulo_pueblo_b(img, amenaza, t, p=1.0, y=330):
    """fotograma 0: "EN ESTE PUEBLO…" + la amenaza (la última línea en amarillo)"""
    if p <= 0: return img
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); a = int(255 * p); s = 1 + 0.015 * math.sin(t * 10)
    def fit(txt, fs):
        while fs > 40 and dl.textlength(txt, font=font(fs)) > 980: fs -= 4
        return fs
    tit = tr("EN ESTE PUEBLO…")
    dl.text((W / 2, y), tit, font=font(int(fit(tit, 100) * s)), fill=(255, 255, 255, a), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, a))
    for i, ln in enumerate(amenaza):
        ln = tr(ln); col = (255, 214, 0, a) if i == len(amenaza) - 1 else (255, 255, 255, a)
        dl.text((W / 2, y + 160 + i * 138), ln, font=font(int(fit(ln, 124) * s)), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, a))
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")

def tarjeta_pueblo_b(img, t, pregunta=("¿TE QUEDARÍAS", "A VIVIR AQUÍ?")):
    """cierre: logo BLOKITOS + pregunta + COMENTA + SÍGUEME PARA MÁS"""
    img = _panel(img, (40, 330, 1040, 1180), 34, fill=(8, 4, 20, 200), outline=(255, 255, 255, 80), width=4)
    d = ImageDraw.Draw(img); p = ease_back(seg(t, 0.0, 0.35))
    d.text((W / 2, 430), tr("EN ESTE PUEBLO…"), font=font(int(70 * p) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    for i, ln in enumerate(pregunta):
        ln = tr(ln); fs = 112
        while fs > 40 and d.textlength(ln, font=font(fs)) > 930: fs -= 4
        d.text((W / 2, 590 + i * 135), ln, font=font(int(fs * p) + 1), fill=(255, 214, 0) if i else (255, 255, 255), anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0))
    c = ease_back(seg(t, 0.5, 0.85)) * (1 + 0.04 * math.sin(t * 9))
    if c > 0:
        d.text((W / 2, 900), tr("COMENTA") + " ↓", font=font(int(80 * c) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        hw, hh = 330 * c, 62 * c
        d.rounded_rectangle((W / 2 - hw, 1070 - hh, W / 2 + hw, 1070 + hh), 30, fill=(230, 30, 60), outline=(255, 255, 255), width=5)
        d.text((W / 2, 1070), tr("SÍGUEME PARA MÁS"), font=font(int(58 * c) + 1), fill=(255, 255, 255), anchor="mm")
    return logo_blokitos(img, 540, 210, 0.8, t=t, p=seg(t, 0.3, 1.0))

# =====================================================================================================
# COMEDOR DE BLOQUES (En este pueblo… 2, "El plato de más", 10/12/2026). Reutilizable:
#   silla_b(esc, x, z, yaw, col)                     # silla de bloques (mira a +z local); sentar a alguien: avatar_bloque(..., y=SENT_Y, pose=dict(sentado=1))
#   plato_b(esc, x, z, lleno=True, t=t)              # plato con comida y vapor (t=None: sin vapor)
#   L, info = comedor_b(esc, familia=[...], t=t)     # comedor con mesa larga, familia sentada detrás, silla de más en la cabecera, árbol y ventana
#   pila_sillas_b(esc, cx, cz, n)                    # montón de sillas viejas tiradas (junto al pozo)
#   arbol_b(esc, x, z, t)                            # arbolito de Navidad de bloques con luces que parpadean
# =====================================================================================================
SENT_Y = -0.13                              # altura del avatar sentado en silla_b
COL_MANTEL = (180, 30, 50)

def silla_b(esc, x, z, yaw=0.0, col=(120, 74, 44), y=0.0, inclina=0.0, ladea=0.0):
    M = cadena(mover(x, y, z), rot_y(yaw), rot_z(ladea), rot_x(inclina))
    osc = _osc(col, 0.7)
    _bx(esc, M, -0.4, 0.45, -0.4, 0.4, 0.55, 0.4, col)
    for sx in (-1, 1):
        for sz in (-1, 1): _bx(esc, M, sx * 0.34 - 0.05, 0.0, sz * 0.34 - 0.05, sx * 0.34 + 0.05, 0.45, sz * 0.34 + 0.05, osc)
    for sx in (-1, 1): _bx(esc, M, sx * 0.34 - 0.06, 0.55, -0.44, sx * 0.34 + 0.06, 1.55, -0.34, osc)
    for yy in (0.95, 1.4): _bx(esc, M, -0.4, yy, -0.43, 0.4, yy + 0.14, -0.35, col, sesgo=0.02)
    return M

def plato_b(esc, x, z, y=0.95, lleno=True, t=None, comida=(170, 90, 40)):
    _bx(esc, np.eye(4), x - 0.3, y, z - 0.3, x + 0.3, y + 0.04, z + 0.3, (236, 232, 226), sesgo=0.05)
    if lleno:
        _bx(esc, np.eye(4), x - 0.16, y + 0.04, z - 0.13, x + 0.16, y + 0.19, z + 0.13, comida, sesgo=0.08)
        _bx(esc, np.eye(4), x + 0.05, y + 0.04, z + 0.12, x + 0.2, y + 0.1, z + 0.24, (90, 180, 60), sesgo=0.09)
    if t is not None and lleno:
        for i in range(3):
            ph = (t * 0.45 + i / 3.0) % 1.0; s = 0.1 * (1 - ph) + 0.02
            xx = x + 0.08 * math.sin(t * 2 + i * 2.1)
            _bx(esc, np.eye(4), xx - s, y + 0.3 + ph * 0.8, z - s, xx + s, y + 0.3 + ph * 0.8 + 2 * s, z + s, (210, 214, 236), emite=True, sesgo=0.2)

def arbol_b(esc, x, z, t=0.0, s=1.0):
    I = np.eye(4)
    _bx(esc, I, x - 0.12 * s, 0, z - 0.12 * s, x + 0.12 * s, 0.4 * s, z + 0.12 * s, (90, 56, 34))
    cols = [(255, 60, 80), (255, 214, 0), (40, 220, 255), (255, 120, 220)]
    for k, w in enumerate((1.3, 1.0, 0.7, 0.4)):
        y0 = (0.4 + k * 0.42) * s
        _bx(esc, I, x - w / 2 * s, y0, z - w / 2 * s, x + w / 2 * s, y0 + 0.42 * s, z + w / 2 * s, (30, 120, 60) if k % 2 == 0 else (24, 100, 50))
        for j in range(3):
            on = (int(t * 3) + j + k) % 3 != 0
            c = cols[(j + k) % 4] if on else _osc(cols[(j + k) % 4], 0.3)
            ax = x + (j - 1) * w / 3 * s
            _bx(esc, I, ax - 0.05, y0 + 0.08 * s, z + w / 2 * s, ax + 0.05, y0 + 0.18 * s, z + w / 2 * s + 0.04, c, emite=True, sesgo=0.1)
    _bx(esc, I, x - 0.12, 2.08 * s, z - 0.06, x + 0.12, 2.32 * s, z + 0.06, AMARILLO, emite=True)

COMEDOR_MESA = (-2.1, 2.1, -2.6, -1.6, 0.95)        # x0, x1, z0, z1, alto de la mesa

def comedor_b(esc, familia=(), t=0.0, extra=dict(), ancho=4.2, col_pared=(236, 196, 140), col_mantel=COL_MANTEL, luz=1.0,
              arbol=True, ventana_vecino=False, platos_familia=True, col_silla=(120, 74, 44), lampara=1.0, ventana_cabecera=0, colgante=True):
    """comedor de bloques de noche (Nochebuena). familia: [(x, av, kw)] sentados detrás de la mesa mirando a +z (hacia la cámara).
    extra: dict(dx=desplazamiento de la silla de más en la cabecera, x+; ocupa=av|None, lleno=True, col, ladea, gira) .
    Devuelve (luces, info) con info['silla'], info['plato'] (posiciones de la silla y el plato de más)."""
    I = np.eye(4); H_ = 3.4; X0, X1, ZB, ZF = -4.4, 4.4, -4.8, 3.0
    x0m, x1m = -ancho / 2, ancho / 2; z0m, z1m, hm = COMEDOR_MESA[2], COMEDOR_MESA[3], COMEDOR_MESA[4]
    for i in range(9):                                                                             # suelo de tablones (dos tonos)
        for j in range(8):
            esc.add(plano(0.98, 0.98, (120, 70, 40) if (i + j) % 2 else (100, 58, 34)), mover(X0 + 0.49 + i * 0.98, 0.0, ZB + 0.49 + j * 0.98), False, True)
    wx0, wx1, wy0, wy1 = -1.0, 1.0, 1.3, 2.7                                                       # ventana del fondo
    pw = _osc(col_pared, 0.55 + 0.45 * luz)
    _bx(esc, I, X0, 0, ZB - 0.2, wx0, H_, ZB, pw); _bx(esc, I, wx1, 0, ZB - 0.2, X1, H_, ZB, pw)
    _bx(esc, I, wx0, 0, ZB - 0.2, wx1, wy0, ZB, pw); _bx(esc, I, wx0, wy1, ZB - 0.2, wx1, H_, ZB, pw)
    for (a0, b0, a1, b1) in ((wx0 - 0.12, wy0 - 0.12, wx0, wy1 + 0.12), (wx1, wy0 - 0.12, wx1 + 0.12, wy1 + 0.12), (wx0, wy1, wx1, wy1 + 0.12),
                             (wx0, wy0 - 0.12, wx1, wy0), (-0.05, wy0, 0.05, wy1)):
        _bx(esc, I, a0, b0, ZB - 0.05, a1, b1, ZB + 0.06, (40, 26, 40), sesgo=0.1)
    _bx(esc, I, X0 - 0.2, 0, ZB, X0, H_, ZF, _osc(pw, 0.85))
    if ventana_cabecera:                       # ventana detrás de la cabecera (x+), con ventana_cabecera vecinos mirando desde fuera
        vz0, vz1, vy0, vy1 = -3.0, -1.2, 1.15, 2.95; pl = _osc(pw, 0.85)
        _bx(esc, I, X1, 0, ZB, X1 + 0.2, H_, vz0, pl); _bx(esc, I, X1, 0, vz1, X1 + 0.2, H_, ZF, pl)
        _bx(esc, I, X1, 0, vz0, X1 + 0.2, vy0, vz1, pl); _bx(esc, I, X1, vy1, vz0, X1 + 0.2, H_, vz1, pl)
        for (a0, b0, a1, b1) in ((vz0 - 0.12, vy0 - 0.12, vz0, vy1 + 0.12), (vz1, vy0 - 0.12, vz1 + 0.12, vy1 + 0.12), (vz0, vy1, vz1, vy1 + 0.12),
                                 (vz0, vy0 - 0.12, vz1, vy0), ((vz0 + vz1) / 2 - 0.05, vy0, (vz0 + vz1) / 2 + 0.05, vy1)):
            _bx(esc, I, X1 - 0.06, b0, a0, X1 + 0.05, b1, a1, (40, 26, 40), sesgo=0.1)
        for j in range(int(ventana_cabecera)):
            vecino_b(esc, X1 + 1.1 + 0.5 * (j // 2), lerp(vz0 + 0.45, vz1 - 0.45, (j % 2)), -math.pi / 2, k=j + 2, alto=0.95 + 0.05 * (j % 2))
        _bx(esc, I, X1 + 6.0, 0, -9.0, X1 + 6.4, 4.5, 5.0, (30, 40, 90))
    else:
        _bx(esc, I, X1, 0, ZB, X1 + 0.2, H_, ZF, _osc(pw, 0.85))
    _bx(esc, I, X0 - 0.2, H_, ZB - 0.2, X1 + 0.2, H_ + 0.2, ZF, _osc(pw, 0.5), fondo=True)
    _bx(esc, I, X0, 0, ZB, X1, 0.25, ZB + 0.08, _osc(pw, 0.6), sesgo=0.02)                             # zócalo
    # fuera de la ventana: noche, una casa de enfrente y (opcional) un vecino mirando
    _bx(esc, I, -6.0, 0, ZB - 9.0, 6.0, 4.5, ZB - 8.6, (30, 40, 90))
    for k in (-1, 1): _bx(esc, I, k * 2.2 - 0.6, 1.6, ZB - 8.55, k * 2.2 + 0.6, 2.8, ZB - 8.5, LUZ_VEN, emite=True)
    Lv = []
    if ventana_vecino:
        vecino_b(esc, 0.15, ZB - 1.1, 0.0, k=3)
    # mesa con mantel
    for sx in (x0m + 0.2, x1m - 0.2):
        for sz in (z0m + 0.2, z1m - 0.2): _bx(esc, I, sx - 0.08, 0, sz - 0.08, sx + 0.08, hm - 0.1, sz + 0.08, (90, 54, 30))
    _bx(esc, I, x0m, hm - 0.12, z0m, x1m, hm, z1m, col_mantel)
    _bx(esc, I, x0m - 0.02, hm - 0.42, z1m, x1m + 0.02, hm, z1m + 0.04, _osc(col_mantel, 0.8), sesgo=0.02)      # caída del mantel
    for vx in (-0.5, 0.5):                                                                         # velas de la mesa
        fl = 1 + 0.25 * math.sin(t * 11 + vx * 5)
        _bx(esc, I, vx - 0.05, hm, -2.15, vx + 0.05, hm + 0.3, -2.05, (250, 246, 230), emite=True, sesgo=0.1)
        _bx(esc, I, vx - 0.035, hm + 0.3, -2.13, vx + 0.035, hm + 0.3 + 0.12 * fl, -2.07, (255, 170, 40), emite=True, sesgo=0.15)
    # familia sentada detrás de la mesa
    for (fx, av, kw) in familia:
        fr_ = kw.get("frente", False); yw = math.pi if fr_ else 0.0          # frente=True: sentado del lado de delante, de espaldas a +z
        silla_b(esc, fx, -1.0 if fr_ else -3.2, yw, col_silla)
        avatar_bloque(esc, av, fx, -1.05 if fr_ else -3.15, SENT_Y * kw.get("alto", 1.0), yaw=yw, pose=dict(sentado=1, mesa=kw.get("mesa", 0.0)), **{k: v for k, v in kw.items() if k in ("alto", "cabeza_yaw", "cabeza_inc")})
        if platos_familia: plato_b(esc, fx, -1.9 if fr_ else -2.3, hm, lleno=kw.get("lleno", True))
    # la silla de más, en la cabecera (x+), y su plato
    e = dict(dx=0.0, ocupa=None, lleno=True, col=col_silla, ladea=0.0, gira=0.0, vapor=True); e.update(extra or {})
    sx_, sz_ = x1m + 0.75 + e["dx"], -2.1
    silla_b(esc, sx_, sz_, -math.pi / 2 + e["gira"], e["col"], ladea=e["ladea"])
    if e["ocupa"]:
        avatar_bloque(esc, e["ocupa"], sx_ + 0.05, sz_, SENT_Y * e.get("alto", 1.0), yaw=-math.pi / 2 + e["gira"], pose=dict(sentado=1),
                      alto=e.get("alto", 1.0), cabeza_yaw=e.get("cabeza_yaw", 0.0), cabeza_inc=e.get("cabeza_inc", 0.0))
    px_ = x1m - 0.4
    plato_b(esc, px_, sz_, hm, lleno=e["lleno"], t=t if e["vapor"] else None)
    _bx(esc, I, px_ - 0.04, hm, sz_ + 0.36, px_ + 0.04, hm + 0.02, sz_ + 0.62, (200, 200, 210), sesgo=0.06)     # cubiertos
    if arbol: arbol_b(esc, -3.5, -3.9, t)
    # lámpara colgante sobre la mesa
    if colgante: _bx(esc, I, -0.03, 2.75, -2.13, 0.03, H_, -2.07, (30, 24, 30), sesgo=0.1)
    if colgante: _bx(esc, I, -0.35, 2.5, -2.45, 0.35, 2.75, -1.75, _osc((255, 214, 140), 0.25 + 0.75 * lampara), emite=True, sesgo=0.1)
    L_ = [Luz((0.0, 2.3, -2.1), (255, 200, 140), 6.5, fuerza=1.0 * lampara * luz), Luz((0.0, 1.6, -1.0), (255, 170, 90), 3.5, fuerza=0.5),
          Luz((-6.0, 12.0, 8.0), (140, 140, 255), 40.0, fuerza=0.35)]
    if arbol: L_.append(Luz((-3.2, 1.4, -3.4), (255, 120, 160), 3.0, fuerza=0.5))
    return L_, dict(silla=(sx_, 1.0, sz_), plato=(px_, hm, sz_), cabeza_extra=(sx_ + 0.05, 1.85, sz_))

def pila_sillas_b(esc, cx, cz, n=28, semilla=7, r0=1.7, r1=3.6, cols=None):
    """montón de sillas viejas alrededor de (cx, cz): unas de pie, otras tumbadas o encima de otras. Devuelve las posiciones."""
    r = np.random.default_rng(semilla); pos = []
    cols = cols or [_osc(c, 0.65) for c in COLS_CASA] + [(120, 74, 44), (100, 60, 36)]
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(r0, r1)
        x, z = cx + d * math.cos(a), cz + d * math.sin(a)
        capa = 1 if (i % 3 == 2 and pos) else 0
        if capa: x, z = pos[r.integers(len(pos))][:2]; x += r.uniform(-0.2, 0.2)
        silla_b(esc, x, z, r.uniform(0, 2 * math.pi), cols[i % len(cols)], y=0.55 * capa, ladea=r.uniform(-0.5, 0.5) if capa else 0.0,
                inclina=r.choice([0.0, 0.0, 1.45]) if not capa else r.uniform(-0.3, 0.3))
        pos.append((x, z, capa))
    return pos


# =====================================================================================================
# CAMPANARIO DE BLOQUES (En este pueblo… 3, "Las campanas de las 3:07", 12/12/2026). Reutilizable:
#   campana_b(esc, x, y, z, s, col, giro)              # campana de bloques colgada de (x, y, z) que se balancea (giro en radianes)
#   L, pos = muro_campanas_b(esc, filas, cols, t=t)    # interior del campanario: muro de piedra con vigas y campanas de colores colgadas
#                                                      #   (destaca=índice -> esa campana con otros colores y su luz); ventana al pueblo
#   cama_b(esc, x, z, yaw, col)                        # cama de bloques (cabecero en -z local)
#   campanita_mano(esc, x, z, yaw, alto, t)            # campanita en la mano derecha de un avatar con pose brazo=0.42
#   avatar_bloque(..., pose=dict(orejas=1))            # se tapa los oídos
# =====================================================================================================
COLS_CAMPANA = [(150, 40, 60), (40, 90, 160), (90, 140, 50), (110, 50, 140), (200, 120, 30), (40, 130, 120), (236, 80, 120), (230, 196, 50)]

def campana_b(esc, x, y, z, s=1.0, col=AMARILLO, giro=0.0, yaw=0.0, badajo=True):
    """campana de bloques colgada de (x, y, z): asa, hombro, cuerpo que se ensancha, borde y badajo. giro = balanceo (rot_z)."""
    M = cadena(mover(x, y, z), rot_y(yaw), rot_z(giro), escala(s))
    osc = _osc(col, 0.7)
    _bx(esc, M, -0.08, -0.12, -0.08, 0.08, 0.0, 0.08, (60, 50, 40))
    _bx(esc, M, -0.25, -0.3, -0.25, 0.25, -0.12, 0.25, col)
    _bx(esc, M, -0.34, -0.62, -0.34, 0.34, -0.3, 0.34, col)
    _bx(esc, M, -0.42, -0.86, -0.42, 0.42, -0.62, 0.42, osc)
    _bx(esc, M, -0.47, -0.95, -0.47, 0.47, -0.86, 0.47, _osc(col, 0.85))
    if badajo:
        B = cadena(M, mover(0, -0.5, 0), rot_z(-giro * 0.6))
        _bx(esc, B, -0.03, -0.55, -0.03, 0.03, 0.0, 0.03, (40, 36, 40))
        _bx(esc, B, -0.08, -0.62, -0.08, 0.08, -0.5, 0.08, (60, 56, 60))
    return _pt(M, 0, -0.5, 0)

def muro_campanas_b(esc, filas=6, cols=7, t=0.0, destaca=None, col_destaca=None, vacios=(), balanceo=0.08, luz=1.0, ventana=True, colores=None):
    """interior del campanario visto desde dentro: muro de piedra en z=0 (x de -cols/2*1.5 a +), vigas de madera por fila y una campana
    colgada en cada hueco (fila 0 = la de abajo, y = 1.6 + fila*1.7). Ventana con la luna a la derecha. Devuelve (luces, posiciones)."""
    I = np.eye(4); dx, dy = 1.5, 1.7; X0 = -cols * dx / 2 - 0.6; X1 = cols * dx / 2 + 0.6; Y1 = 1.0 + filas * dy + 1.0
    for i in range(int((X1 - X0) / 1.0) + 1):                                                     # muro de piedra de dos tonos
        for j in range(int(Y1 / 1.0) + 1):
            _bx(esc, I, X0 + i, j, -0.6, X0 + i + 1, j + 1, -0.4, _osc(PIEDRA[(i + j) % 2], 0.75 + 0.1 * ((i * 7 + j * 3) % 3)), fondo=True)
    for sx, xx in ((-1, X0), (1, X1)):                                                             # muros laterales
        _bx(esc, I, xx - 0.2 * (sx < 0), 0, -0.6, xx + 0.2 * (sx > 0), Y1, 6.0, _osc(PIEDRA[1], 0.6))
    if ventana:                                                                                    # ventana con la luna (muro derecho)
        _bx(esc, I, X1 - 0.05, 3.0, 2.0, X1 + 0.1, 6.0, 4.4, (30, 26, 80), emite=True, sesgo=0.05)
        _bx(esc, I, X1 - 0.1, 4.6, 2.6, X1 + 0.05, 5.5, 3.5, (250, 246, 220), emite=True, sesgo=0.1)
    for i in range(int((X1 - X0) / 1.0) + 1):                                                     # suelo de tablones
        for j in range(6):
            esc.add(plano(1.0, 1.0, (100, 60, 36) if (i + j) % 2 else (84, 50, 30)), mover(X0 + 0.5 + i, 0.0, -0.4 + 0.5 + j), False, True)
    pos = []; k = 0; cols_ = colores or COLS_CAMPANA
    for f in range(filas):
        yv = 1.6 + f * dy + 0.9
        _bx(esc, I, X0, yv, -0.4, X1, yv + 0.22, 0.1, (110, 66, 40), sesgo=0.05)                  # viga
        for c in range(cols):
            idx = f * cols + c
            if idx in vacios: k += 1; continue
            x = -cols * dx / 2 + dx / 2 + c * dx
            g = balanceo * math.sin(t * 2.2 + idx * 1.7)
            col = (col_destaca or LIMA) if idx == destaca else cols_[(idx * 3) % len(cols_)]
            pos.append(campana_b(esc, x, yv, -0.15 + 0.12, 0.85, col, g))
    L_ = [Luz((X1 - 0.5, 5.0, 3.0), (150, 150, 255), 14.0, fuerza=0.7 * luz), Luz((0.0, Y1 * 0.5, 6.0), (160, 120, 255), 18.0, fuerza=0.45 * luz)]
    if destaca is not None and destaca < filas * cols:
        f, c = divmod(destaca, cols)
        L_.append(Luz((-cols * dx / 2 + dx / 2 + c * dx, 1.6 + f * dy + 0.4, 1.2), (255, 230, 150), 2.6, fuerza=0.9))
    return L_, pos

def cama_b(esc, x, z, yaw=0.0, col=(60, 110, 200), largo=2.4, ancho=1.4):
    """cama de bloques: patas, colchón, manta de color, almohada y cabecero (cabecero en -z local, pies en +z)"""
    M = cadena(mover(x, 0, z), rot_y(yaw)); mad = (110, 66, 40)
    _bx(esc, M, -ancho / 2, 0, -largo / 2, ancho / 2, 0.35, largo / 2, mad)
    _bx(esc, M, -ancho / 2 + 0.05, 0.35, -largo / 2 + 0.05, ancho / 2 - 0.05, 0.6, largo / 2 - 0.05, (236, 232, 226))
    _bx(esc, M, -ancho / 2 - 0.02, 0.45, -largo / 2 + 0.7, ancho / 2 + 0.02, 0.66, largo / 2 + 0.02, col)
    _bx(esc, M, -ancho / 2 + 0.2, 0.6, -largo / 2 + 0.12, ancho / 2 - 0.2, 0.78, -largo / 2 + 0.6, (250, 250, 255))
    _bx(esc, M, -ancho / 2 - 0.05, 0, -largo / 2 - 0.15, ancho / 2 + 0.05, 1.3, -largo / 2, _osc(mad, 0.85))
    return M

def campanita_mano(esc, x, z, yaw=0.0, alto=1.0, t=0.0, y=0.0, col=AMARILLO):
    """campanita en la mano derecha de un avatar con pose dict(brazo=0.42) (la misma mano que la vela de vecino_b)"""
    Mv = cadena(mover(x, y, z), rot_y(yaw), escala(alto), mover(0.61, 1.28, 0.5))
    p = _pt(Mv, 0, 0.05, 0)
    campana_b(esc, p[0], p[1], p[2], 0.32 * alto, col, 0.35 * math.sin(t * 9), yaw=yaw)
    return p


# =====================================================================================================
# CENSO DE BLOQUES (En este pueblo… 4, "El censo", 17/12/2026). Reutilizable:
#   AV_CENSISTA, AV_MAMA, AV_PAPA, AV_HERMANA        # el del censo (cara "censo": ojos que brillan + sonrisa ancha) y una familia viva
#   info, luz = censista_b(esc, x, z, yaw, t)        # el del censo: gorra, chaleco, vela en la mano derecha y carpeta en la izquierda
#   puerta_abierta_b(esc, M, px, a)                  # hueco negro de la puerta de casa_b (M = info["M"]) y la hoja abierta a (0-1)
#   hoja_censo(img, p, ...)                          # ventana del juego con la hoja del censo (casa, nombres, PERSONAS: N, tachado, firma)
#   puerta_cierra(img, k)                            # la puerta (de madera, en 2D) se cierra delante de la cámara, 0-1
# =====================================================================================================
AV_CENSISTA = dict(cabeza=(214, 160, 116), torso=(60, 64, 90), brazos=(230, 226, 214), piernas=(36, 34, 46), cara="censo", gorra=(40, 36, 60))
AV_MAMA = dict(cabeza=(236, 182, 140), torso=(230, 70, 130), brazos=(230, 70, 130), piernas=(70, 40, 90), cara="normal", gorra=None, mangas=True)
AV_PAPA = dict(cabeza=(200, 144, 104), torso=(40, 110, 200), brazos=(200, 144, 104), piernas=(40, 44, 60), cara="normal", gorra=None)
AV_HERMANA = dict(cabeza=(240, 190, 150), torso=(255, 190, 40), brazos=(240, 190, 150), piernas=(60, 150, 200), cara="normal", gorra=(255, 90, 160))
CARPETA = (150, 100, 56)

def censista_b(esc, x, z, yaw=0.0, t=0.0, alto=1.0, cara="censo", cabeza_yaw=0.0, cabeza_inc=0.0, vela=True, carpeta=True, paso=None):
    """el del censo: vecino de bloques con gorra, vela (mano derecha) y carpeta con hojas (mano izquierda, contra el pecho)"""
    av = dict(AV_CENSISTA, cara=cara)
    pose = dict(paso=paso) if paso is not None else {}
    inf, lz = vecino_b(esc, x, z, yaw, av=av, alto=alto, vela=vela, t=t, cabeza_yaw=cabeza_yaw, cabeza_inc=cabeza_inc, pose=pose)
    if carpeta:
        Mc = cadena(mover(x, 0, z), rot_y(yaw), escala(alto), mover(-0.36, 1.22, 0.3), rot_x(-0.35), rot_z(0.15))
        esc.add(caja(0.5, 0.64, 0.05, CARPETA), Mc, False, False, 0.25)
        esc.add(caja(0.42, 0.54, 0.02, (245, 242, 230)), cadena(Mc, mover(0, -0.02, 0.035)), True, False, 0.3)
        for j in range(4): esc.add(caja(0.3, 0.025, 0.01, (60, 60, 90)), cadena(Mc, mover(0, 0.14 - j * 0.1, 0.05)), True, False, 0.32)
        esc.add(caja(0.2, 0.06, 0.04, (190, 190, 200)), cadena(Mc, mover(0, 0.31, 0.03)), False, False, 0.3)
    return inf, lz

def puerta_abierta_b(esc, M, px=0.0, a=1.0):
    """puerta de casa_b abierta: hueco negro y la hoja girada hacia fuera (a=1: del todo)"""
    _bx(esc, M, px - 0.6, 0.0, 0.11, px + 0.6, 2.3, 0.14, (4, 2, 8), emite=True, sesgo=0.15)
    esc.add(caja(1.2, 2.3, 0.12, (70, 40, 30)), cadena(M, mover(px - 0.6, 1.15, 0.2), rot_y(-a * math.pi / 2), mover(0.6, 0, 0)), False, False, 0.2)
    esc.add(caja(0.12, 0.12, 0.1, AMARILLO), cadena(M, mover(px - 0.6, 1.15, 0.2), rot_y(-a * math.pi / 2), mover(1.05, -0.05, 0.08)), False, False, 0.25)

def hoja_censo(img, p, casa="CASA 7", nombres=(), total=None, total_mal=False, tachar=(), firma=0.0, y=1060, sello=None, t=0.0):
    """ventana del juego con la hoja del censo: cabecera, lista de nombres (los de 'tachar' con una raya roja), PERSONAS: N y firma"""
    if p <= 0: return img
    n = len(nombres); hh = 130 + 74 * n + (100 if total is not None else 0) + (70 if firma > 0 else 0)
    w = 380 * p; y0 = y - hh / 2 * p; y1 = y + hh / 2 * p
    img = _panel(img, (540 - w, y0, 540 + w, y1), 28, fill=(245, 238, 214, 235), outline=(40, 26, 20, 255), width=6)
    if p < 0.95: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((540 - w, y0, 540 + w, y0 + 96), 28, fill=(150, 100, 56))
    d.text((540, y0 + 48), tr("CENSO") + " · " + tr(casa), font=fj(52), fill=(255, 255, 255), anchor="mm")
    yy = y0 + 150
    for i, nm in enumerate(nombres):
        d.text((200, yy), f"{i + 1}.", font=fj(50), fill=(90, 70, 60), anchor="lm")
        d.text((270, yy), tr(nm), font=fj(50), fill=(30, 24, 40), anchor="lm")
        if i in tachar:
            q = clamp((t - tachar[i]) / 0.3) if isinstance(tachar, dict) else 1.0
            if q > 0: d.line((190, yy, 190 + (700 - 190) * q, yy + 4), fill=(230, 30, 50), width=12)
        yy += 74
    if total is not None:
        yy += 20
        d.text((200, yy), tr("PERSONAS:"), font=fj(56), fill=(30, 24, 40), anchor="lm")
        s = 1 + (0.08 * math.sin(t * 14) if total_mal else 0)
        d.text((800, yy), str(total), font=font(int(92 * s)), fill=(230, 30, 50) if total_mal else (30, 24, 40), anchor="mm", stroke_width=5, stroke_fill=(255, 255, 255))
        yy += 70
    if firma > 0:
        pts = [(220 + 420 * u, yy + 22 * math.sin(u * 19) - 10 * u) for u in np.linspace(0, firma, 30)]
        if len(pts) > 1: d.line(pts, fill=(30, 40, 160), width=7)
    if sello:
        sl = Image.new("RGBA", (520, 150), (0, 0, 0, 0)); ds = ImageDraw.Draw(sl)
        ds.rounded_rectangle((6, 6, 514, 144), 20, outline=(230, 30, 50, 235), width=10)
        ds.text((260, 75), tr(sello), font=font(78), fill=(230, 30, 50, 235), anchor="mm")
        sl = sl.rotate(12, expand=True, resample=Image.BICUBIC)
        img = img.convert("RGBA"); img.alpha_composite(sl, (int(540 - sl.width / 2 + 150), int(y0 + (y1 - y0) * 0.55 - sl.height / 2))); img = img.convert("RGB")
    return img

def puerta_cierra(img, k):
    """la hoja de la puerta (de bloques, en 2D) entra desde la izquierda y tapa la cámara (k 0-1)"""
    if k <= 0: return img
    k = ease(clamp(k)); x1 = int(W * k)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, x1, H), fill=(70, 40, 30))
    if x1 - 40 > max(0, x1 - W) + 40:
        for j in range(6): d.rectangle((max(0, x1 - W) + 40, 60 + j * 300, x1 - 40, 300 + j * 300), outline=(50, 28, 20), width=14)
    if x1 > 150: d.rectangle((x1 - 150, H * 0.52, x1 - 100, H * 0.56), fill=AMARILLO)
    return img


# =====================================================================================================
# PERROS DE BLOQUES (En este pueblo… 5, "Los perros no ladran", 19/12/2026). Reutilizable:
#   info = perro_b(esc, x, z, yaw, col, ladra=0-1, sentado=True, ojos="normal"|"brillan", cabeza_yaw, t)
#                                                    # perro de bloques (mira a +z local): cuerpo, patas, cabeza con hocico, orejas,
#                                                    #   cola que se mueve; ladra = abre la mandíbula y levanta la cabeza. info['boca'] = punto de la boca
#   img = ladrido(img, cam, pos, t, fase)            # ondas ")))" y "¡GUAU!" del juego saliendo de la boca (2D)
#   AV_ABUELA                                        # abuela de bloques (pelo blanco, chal)
# =====================================================================================================
PERRO_COLS = [(176, 112, 60), (236, 230, 220), (60, 54, 60), (220, 170, 90), (150, 80, 40)]
AV_ABUELA = dict(cabeza=(232, 190, 156), torso=(120, 60, 130), brazos=(120, 60, 130), piernas=(70, 50, 80), cara="normal", gorra=(236, 236, 240), mangas=True)

def perro_b(esc, x, z, yaw=0.0, col=PERRO_COLS[0], ladra=0.0, sentado=True, ojos="normal", cabeza_yaw=0.0, t=0.0, s=1.0, y=0.0, manchas=None):
    """perro de bloques (~0.9 m de alto sentado), mirando a +z local. ladra 0-1 abre la boca (usa ladra = abs(sin) para ladridos)."""
    base = cadena(mover(x, y, z), rot_y(yaw), escala(s))
    osc = _osc(col, 0.7); man = manchas or _osc(col, 0.45); negro = (20, 16, 24)
    if sentado:
        C = cadena(base, mover(0, 0.5, -0.05), rot_x(-0.75))                        # cuerpo inclinado (sentado)
        esc.add(caja(0.48, 0.42, 0.9, col), C)
        esc.add(caja(0.5, 0.2, 0.3, man), cadena(C, mover(0, 0.12, -0.1)), False, False, 0.02)
        for lado in (-1, 1):                                                          # patas delanteras rectas
            esc.add(caja(0.14, 0.62, 0.14, col), cadena(base, mover(lado * 0.15, 0.31, 0.32)))
            esc.add(caja(0.16, 0.08, 0.2, osc), cadena(base, mover(lado * 0.15, 0.04, 0.36)))
            esc.add(caja(0.18, 0.26, 0.46, col), cadena(base, mover(lado * 0.2, 0.13, -0.28)))   # muslos traseros
        cola = cadena(base, mover(0, 0.12, -0.6), rot_y(0.5 * math.sin(t * 7)), rot_x(-0.3))
        esc.add(caja(0.1, 0.1, 0.42, osc), cadena(cola, mover(0, 0, -0.2)))
        cuello = cadena(base, mover(0, 0.88, 0.22))
    else:
        esc.add(caja(0.48, 0.42, 1.0, col), cadena(base, mover(0, 0.62, 0)))
        sw = 0.4 * math.sin(t * 9) if ladra > 0 else 0.0
        for lx, lz_ in ((-0.15, 0.36), (0.15, 0.36), (-0.15, -0.36), (0.15, -0.36)):
            esc.add(caja(0.14, 0.44, 0.14, col), cadena(base, mover(lx, 0.22, lz_)))
        cola = cadena(base, mover(0, 0.78, -0.5), rot_y(0.6 * math.sin(t * 8)), rot_x(-0.8 + sw * 0.2))
        esc.add(caja(0.1, 0.1, 0.42, osc), cadena(cola, mover(0, 0, -0.2)))
        cuello = cadena(base, mover(0, 0.9, 0.5))
    Hd = cadena(cuello, rot_y(cabeza_yaw), rot_x(-0.35 * ladra), mover(0, 0.14, 0.05))
    esc.add(caja(0.42, 0.4, 0.42, col), Hd)                                          # cabeza
    esc.add(caja(0.26, 0.12, 0.26, _osc(col, 0.9)), cadena(Hd, mover(0, -0.02, 0.32)))   # hocico (arriba)
    esc.add(caja(0.12, 0.08, 0.04, negro), cadena(Hd, mover(0, 0.04, 0.46)), False, False, 0.04)   # nariz
    J = cadena(Hd, mover(0, -0.1, 0.2), rot_x(0.75 * ladra), mover(0, -0.04, 0.11))  # mandíbula que se abre
    esc.add(caja(0.24, 0.07, 0.24, _osc(col, 0.85)), J)
    if ladra > 0.05:
        esc.add(caja(0.2, 0.06, 0.2, (120, 20, 40)), cadena(Hd, mover(0, -0.1, 0.3)), True, False, 0.03)   # dentro de la boca
        for dx in (-0.08, 0.08): esc.add(caja(0.03, 0.05, 0.03, (250, 250, 250)), cadena(Hd, mover(dx, -0.1, 0.43)), True, False, 0.05)
    for lado in (-1, 1):                                                              # orejas
        esc.add(caja(0.12, 0.2, 0.08, man), cadena(Hd, mover(lado * 0.17, 0.26, -0.06), rot_z(lado * (0.25 + 0.2 * ladra))))
    if ojos == "brillan":
        for dx in (-0.1, 0.1):
            esc.add(caja(0.1, 0.08, 0.03, (255, 240, 200)), cadena(Hd, mover(dx, 0.08, 0.215)), True, False, 0.04)
            esc.add(caja(0.035, 0.035, 0.03, negro), cadena(Hd, mover(dx, 0.08, 0.23)), True, False, 0.06)
    else:
        for dx in (-0.1, 0.1): esc.add(caja(0.07, 0.08, 0.03, negro), cadena(Hd, mover(dx, 0.08, 0.215)), False, False, 0.04)
    esc.add(caja(0.46, 0.06, 0.46, (230, 40, 60)), cadena(cuello, mover(0, -0.04, 0.0)), False, False, 0.02)   # collar
    return dict(boca=_pt(Hd, 0, -0.06, 0.5), cabeza=_pt(Hd, 0, 0, 0))

def ladrido(img, cam, pos, t, fase=1.0, col=(255, 230, 80), texto=True, s=1.0):
    """ondas de ladrido del juego (arcos que se abren) y '¡GUAU!' saliendo de la boca (pos en 3D)"""
    if fase <= 0: return img
    q = proyectar(cam, pos)
    if not q: return img
    cx, cy = q[0], q[1]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(3):
        ph = (t * 2.2 + k / 3) % 1.0
        r = (40 + 160 * ph) * s; a = int(230 * (1 - ph) * fase)
        for sx in (-1, 1):
            st, en = (-50, 50) if sx > 0 else (130, 230)
            d.arc((cx - r, cy - r, cx + r, cy + r), st, en, fill=col + (a,), width=int(12 * s))
    if texto:
        b = 1 + 0.12 * abs(math.sin(t * 9))
        fs = int(86 * s * b * fase) + 1
        d.text((cx, cy - 150 * s), tr("¡GUAU!"), font=fj(fs), fill=(255, 255, 255, int(255 * fase)), anchor="mm", stroke_width=8, stroke_fill=(200, 20, 40, int(255 * fase)))
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")

# =====================================================================================================
# SALUDO DE BLOQUES (En este pueblo… 6, "No se saluda a los que llegan de noche", 22/12/2026). Reutilizable:
#   AV_ABUELO, AV_LLEGADO                            # abuelo de bloques (pelo blanco, chaleco) y "el que llega de noche" (abrigo largo, sombrero,
#                                                    #   ojos que brillan)
#   saluda(t, vel=1.0)                               # pose de saludo con la mano (brazo derecho arriba, moviéndose) para avatar_bloque/vecino_b
#   pino_b(esc, x, z, s)                             # pino de bloques escalonado
#   L = camino_bosque_b(esc, t, luz)                 # camino de tierra que baja del bosque (eje z) entre pinos; entrada del pueblo en z>8
#   lapida_b(esc, x, z, yaw, col, cruz)              # lápida de bloques
#   L = cementerio_b(esc, t)                         # cementerio de bloques junto al bosque: filas de lápidas, valla, pinos, farol
#   img = hola_juego(img, cam, pos, t, texto)        # bocadillo de emote del juego ("¡HOLA!" + manita de bloques) sobre una cabeza (2D)
# =====================================================================================================
AV_ABUELO = dict(cabeza=(222, 172, 132), torso=(120, 84, 50), brazos=(214, 206, 190), piernas=(60, 56, 70), cara="normal", gorra=(236, 236, 240), mangas=False)
AV_LLEGADO = dict(cabeza=(176, 172, 190), torso=(26, 22, 40), brazos=(26, 22, 40), piernas=(26, 22, 40), cara="mirada", gorra=(16, 12, 24), mangas=True)
TIERRA = ((110, 74, 48), (96, 64, 42))

def saluda(t, vel=1.0, paso=None):
    p = dict(brazo=1.0, saluda=t * vel * 1.6)
    if paso is not None: p["paso"] = paso
    return p

def pino_b(esc, x, z, s=1.0, col=(30, 96, 60)):
    M = cadena(mover(x, 0, z), escala(s))
    _bx(esc, M, -0.25, 0, -0.25, 0.25, 1.4, 0.25, (84, 52, 34))
    for k, w in enumerate((2.6, 2.0, 1.4, 0.8)):
        _bx(esc, M, -w / 2, 1.2 + k * 0.9, -w / 2, w / 2, 2.2 + k * 0.9, w / 2, col if k % 2 == 0 else _osc(col, 0.8))

def camino_bosque_b(esc, t=0.0, luz=1.0, pueblo=True, z0=14.0, z1=-60.0):
    """camino de tierra en baldosas (x -1.6..1.6) que viene del bosque (z negativo) hacia el pueblo (z>8), con pinos a los lados"""
    suelo_b(esc, z0=z0, z1=z1, calle=(-1.6, 1.6), paso=4.0)
    for j in range(int((z0 - z1) / 2)):                                       # tierra encima de la piedra
        for i in range(2):
            esc.add(plano(1.6, 2.0, TIERRA[(i + j) % 2]), mover(-0.8 + 1.6 * i, 0.01, z0 - j * 2 - 1), False, True, 1.2)
    cielo_b(esc, luna_pos=(10, 24, -70))
    r = np.random.default_rng(11)
    for j in range(16):
        zz = 6.0 - j * 4.2
        for sx in (-1, 1):
            for k in range(2):
                pino_b(esc, sx * (3.6 + k * 3.2 + r.uniform(0, 1.2)), zz + r.uniform(-1.4, 1.4), s=r.uniform(1.0, 1.5),
                       col=(30, 96, 60) if (j + k) % 2 else (24, 80, 70))
    L_ = [Luz((-10, 30, 10), (150, 150, 255), 120, fuerza=0.5)]
    if pueblo:
        for k, sx in enumerate((-1, 1)):
            r_ = casa_b(esc, sx * 5.6, 12.0, math.pi + sx * 0.4, col=COLS_CASA[(k * 3 + 1) % 8], tejado=TEJADOS[k], luz=luz, t=t)
            if r_["farol"]: L_.append(Luz(r_["farol"], (255, 190, 110), 7.0, fuerza=0.9 * luz))
        _cubo(esc, 2.2, 1.5, 8.5, 0.3, (40, 30, 50), sy=3.0)                    # farola de la entrada
        _cubo(esc, 2.2, 3.25, 8.5, 0.6, (255, 200, 90), emite=True)
        L_.append(Luz((2.2, 3.2, 8.5), (255, 190, 110), 9.0, fuerza=0.9 * luz))
    return L_

def lapida_b(esc, x, z, yaw=0.0, col=(150, 146, 176), cruz=False, alto=1.0):
    M = cadena(mover(x, 0, z), rot_y(yaw))
    _bx(esc, M, -0.5, 0, -0.18, 0.5, 1.1 * alto, 0.18, col)
    _bx(esc, M, -0.35, 1.1 * alto, -0.18, 0.35, 1.3 * alto, 0.18, _osc(col, 0.9))
    _bx(esc, M, -0.3, 0.6 * alto, 0.18, 0.3, 0.68 * alto, 0.2, _osc(col, 0.55), sesgo=0.05)
    _bx(esc, M, -0.2, 0.42 * alto, 0.18, 0.2, 0.48 * alto, 0.2, _osc(col, 0.55), sesgo=0.05)
    _bx(esc, M, -0.6, 0, -0.1, 0.6, 0.12, 1.2, (40, 70, 46), sesgo=0.02)
    if cruz:
        _bx(esc, M, -0.07, 1.3 * alto, -0.07, 0.07, 1.9 * alto, 0.07, _osc(col, 0.8))
        _bx(esc, M, -0.25, 1.6 * alto, -0.07, 0.25, 1.72 * alto, 0.07, _osc(col, 0.8))

def cementerio_b(esc, t=0.0, luz=1.0):
    """cementerio de bloques: 4 filas de lápidas en torno a un pasillo (x≈0, eje z), valla de bloques, pinos detrás y un farol. Devuelve luces."""
    suelo_b(esc, z0=14, z1=-40, calle=(-1.0, 1.0), paso=4.0)
    cielo_b(esc, luna_pos=(-12, 22, -70))
    cols = [(150, 146, 176), (130, 128, 160), (170, 160, 186), (120, 120, 140)]
    for fila in range(5):
        zz = 2.0 - fila * 3.2
        for sx in (-1, 1):
            for k in range(3):
                lapida_b(esc, sx * (2.2 + k * 2.1), zz, 0.0, cols[(fila + k) % 4], cruz=(fila + k + (sx > 0)) % 3 == 0, alto=0.9 + 0.15 * ((fila * 3 + k) % 3))
    for k in range(-7, 8):                                                     # valla de bloques al fondo
        _bx(esc, np.eye(4), k * 1.2 - 0.12, 0, -14.2, k * 1.2 + 0.12, 1.6, -13.9, (60, 50, 70))
    _bx(esc, np.eye(4), -8.5, 1.1, -14.15, 8.5, 1.3, -13.95, (60, 50, 70))
    for k in range(9): pino_b(esc, -16 + k * 4.0, -18.0 - (k % 2) * 2.5, s=1.4)
    _cubo(esc, -1.6, 1.4, 4.0, 0.26, (40, 30, 50), sy=2.8)
    _cubo(esc, -1.6, 3.0, 4.0, 0.5, (255, 200, 90), emite=True)
    return [Luz((-10, 30, 10), (150, 150, 255), 120, fuerza=0.45), Luz((-1.6, 3.0, 4.0), (255, 190, 110), 8.0, fuerza=0.8 * luz)]

def hola_juego(img, cam, pos, t, texto="¡HOLA!", p=1.0, col=(255, 255, 255), borde=(40, 120, 255), s=1.0):
    """emote del juego: bocadillo redondeado con una manita de bloques y el texto, flotando sobre pos (3D), con rebote"""
    if p <= 0: return img
    q = proyectar(cam, pos)
    if not q: return img
    b = ease_back(clamp(p, 0, 1)) * s
    fs = int(64 * b) + 1; txt = tr(texto)
    d0 = ImageDraw.Draw(img); tw = d0.textlength(txt, font=fj(fs))
    cx, cy = q[0], q[1] - 30 * b + 8 * math.sin(t * 6)
    w = tw + 120 * b; h = 100 * b
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h, cx + w / 2, cy), int(30 * b) + 1, fill=(255, 255, 255, 235), outline=borde + (255,), width=max(1, int(7 * b)))
    d.polygon([(cx - 18 * b, cy - 2), (cx + 18 * b, cy - 2), (cx, cy + 26 * b)], fill=borde + (255,))
    hx, hy = cx - w / 2 + 50 * b, cy - h / 2                                    # manita de bloques que se mueve
    a = 0.35 * math.sin(t * 10)
    for i in range(4):
        dx = (-21 + i * 14) * b
        x0 = hx + dx * math.cos(a); y0 = hy - 30 * b + dx * math.sin(a)
        d.rectangle((x0 - 5 * b, y0 - 14 * b, x0 + 5 * b, y0 + 10 * b), fill=(255, 196, 120, 255), outline=(60, 30, 20, 255))
    d.rectangle((hx - 24 * b, hy - 18 * b, hx + 20 * b, hy + 22 * b), fill=(255, 196, 120, 255), outline=(60, 30, 20, 255))
    d.text((cx + 30 * b, cy - h / 2), txt, font=fj(fs), fill=borde + (255,), anchor="mm")
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")

# =====================================================================================================
# POZO DE BLOQUES (En este pueblo… 7, "El pozo", 24/12/2026). Reutilizable:
#   moneda_b(esc, x, y, z, s, yaw, inclina, cara=AV)  moneda de oro de bloques (octogonal, brilla); cara=avatar -> lleva su cara
#   agua_pozo_b(esc, x, z, s, brillo, col)            agua que brilla dentro de pozo_b (devuelve la luz)
#   interior_pozo_b(esc, t, monedas)                  el pozo por dentro: paredes de piedra y agua llena de monedas (cámara arriba mirando abajo)
#   rastro_agua_b(esc, puntos)                        charquitos de agua en el suelo (alguien que salió del pozo)
#   gotas_b(esc, x, z, t, alto)                       gotas que caen de alguien empapado + charco
#   moneda_icono(img, cx, cy, r, cara=AV, t)          moneda en 2D (primer plano / interfaz), con la cara de bloques de un avatar
#   mas_uno(img, cam, pos, t, p)                      "+1" del juego con su moneda, flotando sobre un punto 3D
# =====================================================================================================
ORO = (255, 196, 40); ORO_OSC = (190, 120, 20)
AV_ABUELO_POZO = dict(cabeza=(128, 168, 186), torso=(30, 52, 74), brazos=(128, 168, 186), piernas=(24, 40, 58), cara="mirada", gorra=(226, 232, 240), mangas=False)
AV_TU_MOJADO = dict(AV_TU, torso=(96, 150, 40), piernas=(84, 40, 150))

def moneda_b(esc, x, y, z, s=0.5, yaw=0.0, inclina=0.0, cara=None, brillo=1.0):
    """moneda de oro de bloques (octógono de dos cajas cruzadas, canto oscuro, relieve). Mira a +z local. inclina=-pi/2: tumbada en el suelo."""
    M = cadena(mover(x, y, z), rot_y(yaw), rot_x(inclina), escala(s))
    c = _osc(ORO, 0.5 + 0.5 * brillo); co = _osc(ORO_OSC, 0.5 + 0.5 * brillo)
    _bx(esc, M, -0.5, -0.34, -0.06, 0.5, 0.34, 0.06, c, emite=True, sesgo=0.05)
    _bx(esc, M, -0.34, -0.5, -0.06, 0.34, 0.5, 0.06, c, emite=True, sesgo=0.05)
    _bx(esc, M, -0.3, -0.3, 0.06, 0.3, 0.3, 0.09, co, emite=True, sesgo=0.08)
    if cara:
        _bx(esc, M, -0.22, -0.2, 0.09, 0.22, 0.2, 0.11, cara["cabeza"], emite=True, sesgo=0.1)
        if cara.get("gorra"): _bx(esc, M, -0.24, 0.14, 0.09, 0.24, 0.26, 0.12, cara["gorra"], emite=True, sesgo=0.11)
        for dx in (-0.09, 0.09): _bx(esc, M, dx - 0.03, -0.02, 0.11, dx + 0.03, 0.06, 0.13, (20, 16, 24), emite=True, sesgo=0.12)
        _bx(esc, M, -0.07, -0.12, 0.11, 0.07, -0.09, 0.13, (20, 16, 24), emite=True, sesgo=0.12)
    else:
        for (a0, b0, a1, b1) in ((-0.17, 0.09, 0.17, 0.17), (-0.17, -0.17, 0.17, -0.09), (-0.17, -0.09, -0.09, 0.09), (0.09, -0.09, 0.17, 0.09)):
            _bx(esc, M, a0, b0, 0.09, a1, b1, 0.11, c, emite=True, sesgo=0.1)          # relieve: cuadrado hueco
    return _pt(M, 0, 0, 0)

def agua_pozo_b(esc, x, z, s=1.0, brillo=1.0, col=(255, 40, 70)):
    """agua que brilla en el pozo de pozo_b (mismo x, z, s). Devuelve la luz que sale del pozo."""
    M = cadena(mover(x, 0, z), escala(s))
    _bx(esc, M, -0.4, 0.83, -0.4, 0.4, 0.87, 0.4, _osc(col, 0.25 + 0.75 * brillo), emite=True, sesgo=0.06)
    return Luz((x, 1.6 * s, z), col, 4.5 * s, fuerza=0.9 * brillo)

def interior_pozo_b(esc, t=0.0, monedas=46, agua=(14, 96, 120), semilla=3, hondo=9.0, cara=None, cara_y=0.05, cara_s=0.5):
    """el pozo por dentro: hueco cuadrado (x, z en -1.2..1.2) de bloques de piedra desde el agua (y=0) hasta hondo; agua llena de monedas
    flotando. cara=avatar: una moneda más grande en el centro con su cara (a altura cara_y). Devuelve las luces."""
    I = np.eye(4); A = 1.2; b = 0.8
    for k in range(int(hondo / b)):
        y0 = k * b; osc = 0.45 + 0.55 * (k / (hondo / b))
        for i in range(3):
            for lado in range(4):
                col = _osc(PIEDRA[(i + k + lado) % 2] if (i + k) % 3 else (100, 98, 130), osc)
                u0 = -A + i * b
                if lado == 0: _bx(esc, I, u0, y0, -A - 0.3, u0 + b, y0 + b, -A, col)
                if lado == 1: _bx(esc, I, u0, y0, A, u0 + b, y0 + b, A + 0.3, col)
                if lado == 2: _bx(esc, I, -A - 0.3, y0, u0, -A, y0 + b, u0 + b, col)
                if lado == 3: _bx(esc, I, A, y0, u0, A + 0.3, y0 + b, u0 + b, col)
    _bx(esc, I, -A, -0.1, -A, A, 0.0, A, agua, emite=True)
    r = np.random.default_rng(semilla)
    for j in range(monedas):
        mx, mz = r.uniform(-1.05, 1.05), r.uniform(-1.05, 1.05)
        moneda_b(esc, mx, 0.03 + 0.015 * math.sin(t * 2 + j), mz, s=0.26, yaw=r.uniform(0, 3), inclina=-math.pi / 2 + r.uniform(-0.3, 0.3), brillo=0.55)
    if cara is not None:
        moneda_b(esc, 0.0, cara_y, 0.0, s=cara_s, yaw=0.0, inclina=-math.pi / 2, cara=cara)
    return [Luz((0.0, hondo + 2.0, 0.0), (150, 160, 255), hondo + 6, fuerza=0.6), Luz((0.0, 1.2, 0.0), (255, 190, 80), 3.0, fuerza=0.6)]

def rastro_agua_b(esc, puntos, col=(20, 70, 110)):
    """charquitos de agua en el suelo, uno por punto (x, z), alternando a los lados como pasos"""
    for j, (x, z) in enumerate(puntos):
        dx = 0.22 * (1 if j % 2 else -1)
        esc.add(plano(0.36, 0.5, col), mover(x + dx, 0.025, z), False, True, 1.5)

def gotas_b(esc, x, z, t, alto=1.0, n=6, col=(110, 190, 240)):
    """gotas que caen de alguien empapado (de las manos y la ropa) + un charco a sus pies"""
    esc.add(plano(1.6, 1.3, (20, 70, 110)), mover(x, 0.025, z), False, True, 1.5)
    for j in range(n):
        f = (t * 1.6 + j / n) % 1.0
        gx = x + (-0.62 if j % 2 else 0.62) * alto + 0.08 * math.sin(j * 3)
        _bx(esc, np.eye(4), gx - 0.04, 0.8 * alto * (1 - f) + 0.02, z - 0.04 + 0.05 * (j % 3), gx + 0.04, 0.8 * alto * (1 - f) + 0.12, z + 0.04 + 0.05 * (j % 3),
            col, emite=True, sesgo=0.1)

def moneda_icono(img, cx, cy, r, cara=None, t=0.0, p=1.0, brillo=True):
    """moneda de oro en 2D (octógono con canto, brillo que pasa) para primeros planos e interfaz; cara=avatar -> su cara de bloques en relieve"""
    if p <= 0: return img
    r = r * ease_back(clamp(p, 0, 1))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def octo(rr, dy=0):
        return [(cx + rr * math.cos(math.pi / 8 + k * math.pi / 4), cy + dy + rr * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.polygon(octo(r, r * 0.12), fill=(120, 70, 10, 255))
    d.polygon(octo(r), fill=ORO + (255,), outline=(90, 50, 10, 255), width=max(2, int(r * 0.06)))
    d.polygon(octo(r * 0.78), fill=(230, 160, 30, 255))
    if cara:
        s = r * 0.5
        d.rectangle((cx - s, cy - s, cx + s, cy + s), fill=tuple(cara["cabeza"]) + (255,), outline=(90, 50, 10, 255), width=max(2, int(r * 0.04)))
        if cara.get("gorra"):
            d.rectangle((cx - s * 1.08, cy - s * 1.05, cx + s * 1.08, cy - s * 0.55), fill=tuple(cara["gorra"]) + (255,), outline=(90, 50, 10, 255), width=max(2, int(r * 0.03)))
            d.rectangle((cx - s * 0.2, cy - s * 0.62, cx + s * 1.25, cy - s * 0.45), fill=tuple(cara["gorra"]) + (255,))
        e = s * 0.18
        for dx in (-0.45, 0.45): d.rectangle((cx + dx * s - e * 0.7, cy - e * 0.4, cx + dx * s + e * 0.7, cy + e * 1.2), fill=(20, 16, 24, 255))
        d.rectangle((cx - s * 0.36, cy + s * 0.48, cx + s * 0.36, cy + s * 0.6), fill=(20, 16, 24, 255))
    else:
        d.rectangle((cx - r * 0.12, cy - r * 0.42, cx + r * 0.12, cy + r * 0.42), fill=(255, 220, 90, 255))
    if brillo:                                                                  # destello que cruza la moneda (recortado a la moneda)
        u = (t * 0.8) % 1.6 - 0.3
        bx = cx - r + 2 * r * u
        hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).polygon([(bx - r * 0.18, cy - r), (bx + r * 0.02, cy - r), (bx - r * 0.18, cy + r), (bx - r * 0.38, cy + r)], fill=(255, 255, 230, 110))
        m = Image.new("L", img.size, 0); ImageDraw.Draw(m).polygon(octo(r), fill=255)
        hl.putalpha(Image.fromarray(np.minimum(np.asarray(hl.getchannel("A")), np.asarray(m))))
        lay.alpha_composite(hl)
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")

def mas_uno(img, cam, pos, t, p=1.0, texto="+1", col=(255, 220, 40)):
    """"+1" del juego con su moneda, que sube y se desvanece sobre pos (3D). p: 0-1 a lo largo de su vida (~1 s)"""
    if p <= 0 or p >= 1: return img
    q = proyectar(cam, pos)
    if not q: return img
    a = 1.0 - seg(p, 0.65, 1.0); y = q[1] - 140 * ease(p)
    img = moneda_icono(img, q[0] - 55, y, 38, t=t, p=min(1, p * 4), brillo=False)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((q[0] + 30, y), tr(texto), font=fj(78), fill=col + (int(255 * a),), anchor="mm", stroke_width=8, stroke_fill=(30, 16, 6, int(255 * a)))
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")

# =====================================================================================================
# FOTOS DE BLOQUES (En este pueblo… 8, "Las fotos de grupo", 26/12/2026). Reutilizable:
#   camara_b(esc, x, y, z, yaw, s, flash=0-1)          # cámara de fotos de bloques (diseño propio) con flash que se enciende
#   con_camara(esc, av, x, z, yaw, alta=False, flash)    # avatar sujetando la cámara (alta=True: a la cara, haciendo la foto)
#   banderines_b(esc, x0, x1, z, y, t)                   # guirnalda de banderines de colores (fiesta del pueblo)
#   cocina_b(esc, t, luz)                                # cocina de bloques (sala_b sin muebles + encimera, fogones, nevera, alacena)
#   foto_polaroid(img, foto, cx, cy, w, ang, p, pie)     # foto instantánea 2D con marco blanco, sombra y pie escrito
#   AV_MAMA_OTRA (el doble de mamá: ojos que brillan y sonrisa ancha) · AV_FORASTEROS (los dos de la foto)
# =====================================================================================================
AV_MAMA_OTRA = dict(AV_MAMA, cabeza=(226, 196, 176), cara="censo")
AV_FORASTEROS = [dict(cabeza=(206, 212, 226), torso=(236, 230, 214), brazos=(236, 230, 214), piernas=(60, 58, 80), cara="censo", gorra=(40, 36, 60), mangas=True),
                 dict(cabeza=(210, 206, 222), torso=(214, 70, 90), brazos=(214, 70, 90), piernas=(236, 230, 214), cara="censo", gorra=None, mangas=True)]
BANDERINES = [ROSA, AMARILLO, CIAN, LIMA, NARANJA, MORADO]

def camara_b(esc, x, y, z, yaw=0.0, s=1.0, flash=0.0, col=(36, 30, 44), franja=(230, 40, 70)):
    """cámara de fotos de bloques (mira a +z local): cuerpo, franja de color, objetivo con cristal, visor y flash que se enciende (0-1).
    Devuelve la posición del flash (para poner una luz)."""
    M = cadena(mover(x, y, z), rot_y(yaw), escala(s))
    _bx(esc, M, -0.32, -0.2, -0.12, 0.32, 0.2, 0.12, col, sesgo=0.05)
    _bx(esc, M, -0.33, -0.05, -0.13, 0.33, 0.05, 0.13, franja, sesgo=0.06)
    _bx(esc, M, -0.13, -0.13, 0.12, 0.13, 0.13, 0.26, (70, 66, 80), sesgo=0.08)
    _bx(esc, M, -0.08, -0.08, 0.26, 0.08, 0.08, 0.28, (90, 150, 230), emite=True, sesgo=0.1)
    _bx(esc, M, 0.14, 0.2, -0.06, 0.26, 0.26, 0.06, (60, 56, 70), sesgo=0.07)                     # disparador
    fc = _osc((255, 255, 240), 0.35 + 0.65 * flash)
    _bx(esc, M, -0.3, 0.1, 0.12, -0.16, 0.18, 0.15, fc, emite=True, sesgo=0.1)
    return _pt(M, -0.23, 0.14, 0.4)

def con_camara(esc, av, x, z, yaw=0.0, alta=False, flash=0.0, alto=1.0, cabeza_yaw=0.0, cabeza_inc=0.0):
    """avatar sujetando la cámara con las dos manos: al pecho (alta=False) o delante de la cara, haciendo la foto (alta=True).
    Devuelve (info del avatar, posición del flash)."""
    inf = avatar_bloque(esc, av, x, z, yaw=yaw, pose=dict(mesa=1.75 if alta else 1.05), alto=alto, cabeza_yaw=cabeza_yaw, cabeza_inc=cabeza_inc)
    M = cadena(mover(x, 0, z), rot_y(yaw), escala(alto))
    cp = _pt(M, 0.0, 1.9 if alta else 1.3, 0.78 if alta else 0.78)
    fp = camara_b(esc, *cp, yaw=yaw, s=alto, flash=flash)
    return inf, fp

def banderines_b(esc, x0, x1, z, y=3.6, t=0.0, n=None, comba=0.6, cols=BANDERINES):
    """guirnalda de banderines triangulares (de bloques escalonados) colgada entre (x0, y, z) y (x1, y, z), que se mece con el viento"""
    n = n or max(4, int(abs(x1 - x0) / 0.7))
    I = np.eye(4)
    for i in range(n + 1):
        u = i / n; bx = lerp(x0, x1, u); by = y - comba * 4 * u * (1 - u)
        _bx(esc, I, bx - 0.36, by - 0.02, z - 0.02, bx + 0.36, by + 0.02, z + 0.02, (40, 30, 40), sesgo=0.1)
        if i == n: break
        c = cols[i % len(cols)]; sw = 0.05 * math.sin(t * 3 + i)
        for k, w in enumerate((0.26, 0.17, 0.08)):
            _bx(esc, I, bx + 0.35 - w + sw * k, by - 0.04 - k * 0.14 - 0.14, z - 0.03, bx + 0.35 + w + sw * k, by - 0.04 - k * 0.14, z + 0.03, c, sesgo=0.12)

def cocina_b(esc, t=0.0, luz=1.0, cortina=0.0):
    """cocina de bloques de noche: el salón de sala_b sin muebles (ventana en z=0, la calle detrás) + al fondo (z≈-5) encimera de azulejos,
    fogones, nevera, alacena y una bombilla colgando. Devuelve las luces."""
    L_ = sala_b(esc, cortina=cortina, luz=luz, t=t, muebles=False, col_dentro=(150, 210, 190))
    I = np.eye(4); zb = SALA_Z0 + 0.2
    for i in range(6):                                                                         # muebles bajos y encimera
        x0 = -3.2 + i * 0.85
        _bx(esc, I, x0, 0, zb, x0 + 0.82, 0.9, zb + 0.7, (240, 236, 226) if i % 2 else (226, 220, 210))
        _bx(esc, I, x0 + 0.62, 0.55, zb + 0.7, x0 + 0.7, 0.75, zb + 0.74, (60, 56, 70), sesgo=0.08)
    _bx(esc, I, -3.25, 0.9, zb, 1.95, 1.0, zb + 0.78, (60, 70, 96), sesgo=0.04)
    for i in range(10):                                                                        # azulejos de dos tonos
        for j in range(2):
            _bx(esc, I, -3.2 + i * 0.52, 1.0 + j * 0.45, zb, -3.2 + i * 0.52 + 0.5, 1.43 + j * 0.45, zb + 0.04,
                (250, 120, 90) if (i + j) % 2 else (255, 214, 120), sesgo=0.02)
    for k, fx in enumerate((-0.9, -0.4)):                                                      # fogones
        _bx(esc, I, fx - 0.17, 1.0, zb + 0.25, fx + 0.17, 1.04, zb + 0.55, (30, 26, 34), sesgo=0.06)
    _bx(esc, I, -1.0, 1.0, zb + 0.33, -0.7, 1.25, zb + 0.6, (200, 60, 50), sesgo=0.06)          # olla
    _bx(esc, I, 2.0, 0, zb, 3.2, 2.5, zb + 0.9, (236, 240, 250))                               # nevera
    _bx(esc, I, 2.1, 1.5, zb + 0.9, 2.18, 2.2, zb + 0.94, (120, 126, 140), sesgo=0.06)
    _bx(esc, I, 2.0, 1.36, zb + 0.9, 3.2, 1.4, zb + 0.93, (180, 186, 200), sesgo=0.06)
    for i in range(3):                                                                         # alacena
        _bx(esc, I, -3.2 + i * 1.0, 2.0, zb, -2.24 + i * 1.0, 2.9, zb + 0.45, (110, 190, 170))
        _bx(esc, I, -2.42 + i * 1.0, 2.3, zb + 0.45, -2.36 + i * 1.0, 2.5, zb + 0.48, (60, 56, 70), sesgo=0.08)
    _bx(esc, I, -0.03, 2.6, -2.53, 0.03, 3.2, -2.47, (30, 24, 30), sesgo=0.1)                   # bombilla
    _bx(esc, I, -0.14, 2.4, -2.64, 0.14, 2.6, -2.36, _osc((255, 230, 160), 0.25 + 0.75 * luz), emite=True, sesgo=0.1)
    if luz > 0.02: L_.append(Luz((0.0, 2.3, -2.5), (255, 220, 160), 6.5, fuerza=0.9 * luz))
    return L_

def foto_polaroid(img, foto, cx, cy, w, ang=0.0, p=1.0, pie=None, marco=(246, 242, 230), tinte=0.18):
    """foto instantánea 2D: 'foto' (imagen cuadrada) dentro de un marco blanco con el borde de abajo más ancho, sombra y un pie escrito.
    ang en grados. Entra con rebote (p 0-1). tinte: viraje cálido de foto vieja."""
    if p <= 0: return img
    w = int(w * ease_back(clamp(p, 0, 1)))
    if w < 8: return img
    m = int(w * 0.06); fw = w - 2 * m; h = int(w * 1.2)
    card = Image.new("RGBA", (w, h), marco + (255,))
    ph = foto.convert("RGB").resize((fw, fw), Image.LANCZOS)
    if tinte:
        a = np.asarray(ph).astype(float); g = a.mean(axis=2, keepdims=True)
        a = a * (1 - tinte) + (g * np.array([1.12, 0.98, 0.8])) * tinte
        yy, xx = np.mgrid[0:fw, 0:fw] / fw - 0.5
        a *= (1 - 0.55 * (xx ** 2 + yy ** 2))[..., None]
        ph = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    card.paste(ph, (m, m))
    d = ImageDraw.Draw(card)
    d.rectangle((m, m, m + fw - 1, m + fw - 1), outline=(200, 194, 180), width=max(1, w // 300))
    if pie:
        fs = int(w * 0.075)
        d.text((w / 2, m + fw + (h - m - fw) / 2), tr(pie), font=fj(fs), fill=(50, 44, 80), anchor="mm")
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((30, 40, 30 + w, 40 + h), fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(card, (30, 30))
    sh = sh.rotate(ang, Image.BICUBIC, expand=True)
    out = img.convert("RGB"); out.paste(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)), sh)
    return out

# =====================================================================================================
# SOMBRAS DE BLOQUES (En este pueblo… 9, "La sombra del mediodía", 29/12/2026). Reutilizable:
#   modo_dia(True)                                        # cielo de día (sol, nubes, cerros verdes) en calle_b / plaza_b / sala_b
#   L = luces_dia(L, sol)                                 # añade el sol (luz fuerte y lejana) a las luces de una escena
#   sombra_b(esc, x, z, ang, largo, brazo=0, cabeza=0)    # sombra plana de un avatar en el suelo (ang: hacia dónde cae), puede levantar el brazo
#   sombra_caja_b(esc, x0, z0, x1, z1)                    # sombra rectangular (de una casa) en el suelo
#   marca_b(esc, x, z, r, t)                              # anillo cuadrado rojo del juego en el suelo (señala algo), late
#   bolsa_b(esc, x, y, z, yaw)                            # bolsa del mercado de bloques con verduras
#   AV_SOMBRA (una sombra de pie: negra, ojos que brillan) · flecha_juego(img, x, y, texto)   # flecha 2D del juego con texto
# =====================================================================================================
CIELO_DIA = ((36, 104, 250), (130, 206, 255))
CIELO_TARDE = ((60, 54, 190), (255, 140, 90))
NIEBLA_DIA = ((150, 200, 255), 32.0, 95.0)
NIEBLA_TARDE = ((240, 150, 130), 30.0, 90.0)
COL_SOMBRA = (26, 30, 62)
AV_SOMBRA = dict(cabeza=(14, 12, 24), torso=(14, 12, 24), brazos=(14, 12, 24), piernas=(14, 12, 24), cara="mirada", gorra=None)

def luces_dia(L, sol=(40, 60, 40), col=(255, 246, 225), fuerza=0.95):
    return list(L) + [Luz(sol, col, 260.0, fuerza=fuerza)]

def sombra_b(esc, x, z, ang, largo=1.0, alto=1.0, brazo=0.0, brazo_izq=0.0, cabeza=0.0, col=COL_SOMBRA, sesgo=6.0, y=0.015):
    """sombra plana de un avatar de bloques: sale de sus pies (x, z) y cae hacia 'ang' (rot_y: 0 = hacia +z). largo estira la sombra.
    brazo / brazo_izq: 0-1 levanta el brazo de la sombra (por su cuenta). cabeza: desplaza la cabeza de lado (la sombra mira)."""
    M = cadena(mover(x, y, z), rot_y(ang), escala(alto, 1.0, alto * largo))
    def r(x0, z0, x1, z1, MM=M): esc.add(plano(x1 - x0, z1 - z0, col), cadena(MM, mover((x0 + x1) / 2, 0, (z0 + z1) / 2)), False, True, sesgo)
    for lado in (-1, 1): r(lado * 0.21 - 0.19, 0.0, lado * 0.21 + 0.19, 0.84)
    r(-0.42, 0.82, 0.42, 1.66)
    r(-0.33 + cabeza, 1.64, 0.33 + cabeza, 2.32)
    for lado, b in ((1, brazo), (-1, brazo_izq)):
        Ma = cadena(M, mover(lado * 0.61, 0, 1.56), rot_y(-lado * 2.6 * b), mover(0, 0, -0.4))
        r(-0.18, -0.4, 0.18, 0.4, Ma)

def sombra_caja_b(esc, x0, z0, x1, z1, col=COL_SOMBRA, sesgo=5.0):
    esc.add(plano(abs(x1 - x0), abs(z1 - z0), col), mover((x0 + x1) / 2, 0.012, (z0 + z1) / 2), False, True, sesgo)

def marca_b(esc, x, z, r=0.8, t=0.0, col=(255, 40, 70)):
    """anillo cuadrado del juego en el suelo, que late (señala a alguien)"""
    k = r * (1 + 0.08 * math.sin(t * 8)); g = 0.12; I = np.eye(4)
    for (a0, b0, a1, b1) in ((-k, -k, k, -k + g), (-k, k - g, k, k), (-k, -k, -k + g, k), (k - g, -k, k, k)):
        _bx(esc, I, x + a0, 0.02, z + b0, x + a1, 0.06, z + b1, col, emite=True, sesgo=0.2)

def bolsa_b(esc, x, y, z, yaw=0.0, s=1.0):
    """bolsa del mercado de bloques (tela a rayas) con verduras asomando"""
    M = cadena(mover(x, y, z), rot_y(yaw), escala(s))
    _bx(esc, M, -0.28, -0.3, -0.18, 0.28, 0.25, 0.18, (230, 200, 120), sesgo=0.05)
    _bx(esc, M, -0.285, -0.1, -0.185, 0.285, 0.0, 0.185, (220, 60, 60), sesgo=0.06)
    _bx(esc, M, -0.2, 0.25, -0.08, -0.04, 0.45, 0.08, (120, 200, 60), sesgo=0.07)
    _bx(esc, M, 0.02, 0.25, -0.06, 0.18, 0.38, 0.1, (250, 130, 30), sesgo=0.07)
    _bx(esc, M, -0.04, 0.25, -0.02, 0.04, 0.6, 0.02, (60, 40, 30), sesgo=0.07)

def flecha_juego(img, x, y, texto, t=0.0, p=1.0, col=(255, 40, 70), arriba=True):
    """flecha 2D del juego que apunta hacia abajo (a x, y) con un texto encima, y que bota"""
    if p <= 0: return img
    d = ImageDraw.Draw(img); b = 14 * math.sin(t * 7); s = ease_back(clamp(p, 0, 1))
    yy = y - 30 - b
    pts = [(x, yy), (x - 46 * s, yy - 56 * s), (x - 18 * s, yy - 56 * s), (x - 18 * s, yy - 120 * s), (x + 18 * s, yy - 120 * s), (x + 18 * s, yy - 56 * s), (x + 46 * s, yy - 56 * s)]
    d.polygon(pts, fill=col, outline=(255, 255, 255), width=6)
    if texto:
        fs = int(62 * s) + 1; tw = d.textlength(tr(texto), font=font(fs))
        d.text((clamp(x, tw / 2 + 30, W - tw / 2 - 30), yy - 160 * s), tr(texto), font=font(fs), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    return img

# =====================================================================================================
# SIESTA DE BLOQUES (En este pueblo… 10, "La mamá de la ventana", 31/12/2026). Reutilizable:
#   sofa_b(esc, x, z, yaw, col)                      # sofá de bloques (asiento a +z local, respaldo en -z); sentar: avatar_bloque(..., y=SENT_Y, pose=dict(sentado=1))
#   cara "dormida" de avatar_bloque                  # ojos cerrados y boquita abierta
#   zzz_juego(img, x, y, t, p=1.0, s=1.0)            # "Z z z" del juego (2D) que sube flotando sobre alguien dormido
#   reloj_juego(img, texto, t, p=1.0, y=300)         # reloj digital del juego (2D), p. ej. "3:00 PM"
#   AV_MAMA_DORMIDA, AV_MAMA_OJOS                    # mamá dormida / mamá con los ojos que brillan y la sonrisa ancha
#   sala_b(..., ven=(x0, x1, y0, y1))                # el salón con otra ventana (más grande)
# =====================================================================================================
AV_MAMA_DORMIDA = dict(AV_MAMA, cara="dormida")
AV_MAMA_OJOS = dict(AV_MAMA, cara="censo")

def sofa_b(esc, x, z, yaw=0.0, col=(230, 90, 60), ancho=2.6, fondo=0.95, cojines=((255, 200, 80), (90, 200, 220))):
    """sofá de bloques: asiento a +z local (alto 0.55, como silla_b), respaldo en -z, brazos a los lados y dos cojines"""
    M = cadena(mover(x, 0, z), rot_y(yaw)); osc = _osc(col, 0.75); w = ancho / 2
    _bx(esc, M, -w, 0.0, -fondo / 2, w, 0.42, fondo / 2, osc)                                  # base
    _bx(esc, M, -w + 0.25, 0.42, -fondo / 2 + 0.3, w - 0.25, 0.55, fondo / 2, col, sesgo=0.02)  # asiento
    _bx(esc, M, -w, 0.42, -fondo / 2, w, 1.1, -fondo / 2 + 0.3, col, sesgo=0.01)                # respaldo
    for sx in (-1, 1): _bx(esc, M, sx * w - 0.25 * (sx > 0), 0.42, -fondo / 2, sx * w + 0.25 * (sx < 0), 0.78, fondo / 2, osc, sesgo=0.03)
    for i, cc in enumerate(cojines):
        cx = (-1 if i == 0 else 1) * (w - 0.6)
        esc.add(caja(0.5, 0.45, 0.16, cc), cadena(M, mover(cx, 0.82, -fondo / 2 + 0.38), rot_x(-0.25), rot_z(0.12 * (1 if i else -1))), False, False, 0.05)
    return M

def zzz_juego(img, x, y, t, p=1.0, s=1.0, col=(150, 220, 255)):
    """tres zetas del juego que suben flotando y se desvanecen (sobre la cabeza de alguien dormido)"""
    if p <= 0: return img
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for i in range(3):
        ph = (t * 0.55 + i / 3.0) % 1.0
        a = int(255 * p * math.sin(math.pi * ph)); fs = int(s * (46 + 40 * ph))
        xx = x + s * (30 * i + 40 * ph + 12 * math.sin(t * 3 + i)); yy = y - s * (150 * ph + 30 * i)
        dl.text((xx, yy), "Z", font=font(max(10, fs)), fill=col + (a,), anchor="mm", stroke_width=max(2, fs // 9), stroke_fill=(20, 20, 60, a))
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")

def reloj_juego(img, texto, t, p=1.0, y=300, col=(80, 255, 140)):
    """reloj digital del juego dentro de un panel oscuro (entra con rebote)"""
    k = ease_back(clamp(p, 0, 1))
    if k <= 0: return img
    d = ImageDraw.Draw(img); fs = int(92 * k) + 1; tw = d.textlength(texto, font=fj(fs))
    img = _panel(img, (W / 2 - tw / 2 - 40, y - 70 * k, W / 2 + tw / 2 + 40, y + 70 * k), 26, fill=(8, 4, 20, 200), outline=col + (255,), width=5)
    ImageDraw.Draw(img).text((W / 2, y), texto, font=fj(fs), fill=col, anchor="mm")
    return img

# =====================================================================================================
# ESPEJOS DE BLOQUES (En este pueblo… 11, "Los espejos tapados", 02/01/2027). Reutilizable:
#   cuarto_espejo_b(esc, esp=ESP_B, tela=1.0, gente=(), ...)  # cuarto con un espejo de cuerpo entero en la pared z=0. Truco: el espejo es un
#                                                             # hueco y detrás se construye el cuarto reflejado (z>0) con el reflejo de cada
#                                                             # persona (x, -z, yaw -> pi - yaw). gente = [dict(av, x, z, yaw, pose, cabeza_yaw,
#                                                             # cabeza_inc, y, refl=dict(...)|None|False)]: refl cambia el reflejo (otra cara,
#                                                             # otra pose, otra posición = la anomalía); refl=False: sin reflejo; solo=True:
#                                                             # solo existe dentro del espejo. Devuelve (luces, info) con info[i] = (cabeza, cabeza_reflejo)
#   sabana_b(esc, x0, x1, y0, y1, z, tela, t)                # sábana blanca que tapa el espejo (tela 1) y se desliza al suelo (tela 0)
#   sabana_mano_b(esc, av_M..)                                # ver con_sabana(): avatar con una sábana doblada en los brazos
#   brillo_espejo(img, cam, esp)                              # 2D: reflejos diagonales del vidrio sobre el espejo (para que se lea "espejo")
#   AV_HERMANA_OTRA, AV_HERMANA_MIEDO                          # la hermana con los ojos que brillan y sonrisa ancha / con cara de miedo
# =====================================================================================================
ESP_B = (-0.8, 0.8, 0.25, 2.75)                  # espejo (x0, x1, y0, y1) en la pared z=0
COL_MARCO = (226, 168, 40)
AV_HERMANA_OTRA = dict(AV_HERMANA, cara="censo")
AV_HERMANA_MIEDO = dict(AV_HERMANA, cara="miedo")
AV_HERMANA_NORMAL = dict(AV_HERMANA)

def _bxs(esc, x0, y0, z0, x1, y1, z1, col, emite=False, sesgo=0.0):
    _bx(esc, np.eye(4), min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), col, emite, sesgo)

def sabana_b(esc, x0, x1, y0, y1, z, tela=1.0, t=0.0, col=(246, 244, 236)):
    """sábana que cuelga delante del espejo (en z) desde arriba; tela 0-1: 1 lo tapa entero, al bajar se desliza y se amontona en el suelo"""
    tela = clamp(tela, 0.0, 1.0)
    arriba = lerp(0.12, y1 + 0.25, tela)
    if arriba > 0.2:
        _bxs(esc, x0 - 0.2, 0.08, z - 0.03, x1 + 0.2, arriba, z + 0.03, col, sesgo=0.1)
        for i in range(5):                                                               # pliegues
            fx = lerp(x0 - 0.1, x1 + 0.1, (i + 0.5) / 5) + 0.03 * math.sin(t * 2 + i)
            _bxs(esc, fx - 0.05, 0.08, z - 0.06, fx + 0.05, arriba - 0.05, z - 0.02, _osc(col, 0.82), sesgo=0.12)
    m = 1.0 - tela
    if m > 0.02:                                                                         # montón en el suelo
        _bxs(esc, x0 - 0.35, 0.0, z - 0.2 - 0.6 * m, x1 + 0.35, 0.06 + 0.18 * m, z + 0.02, col, sesgo=0.1)
        _bxs(esc, x0 + 0.1, 0.0, z - 0.3 - 0.8 * m, x0 + 0.6, 0.04 + 0.12 * m, z - 0.1, _osc(col, 0.9), sesgo=0.11)

def _cuarto(esc, sz, col_pared, col_suelo, muebles, luz):
    """paredes, suelo y muebles del cuarto; sz=-1 el de verdad (z<0), sz=+1 el reflejado (z>0)"""
    H_ = 3.2; X0, X1, Z = -3.4, 3.4, 5.0
    _bxs(esc, X0, 0, sz * Z, X1, H_, sz * (Z - 0.2), col_pared)                             # pared del fondo
    for xx in (X0, X1): _bxs(esc, xx - 0.2 * (xx < 0) + 0.0, 0, sz * 0.2, xx + 0.2 * (xx > 0), H_, sz * Z, _osc(col_pared, 0.88))
    _bxs(esc, X0 - 0.2, H_, 0.0, X1 + 0.2, H_ + 0.2, sz * Z, _osc(col_pared, 0.7))           # techo
    _bxs(esc, X0, 0, sz * Z, X1, 0.25, sz * (Z - 0.25), _osc(col_pared, 0.6))                 # zócalo
    for i in range(7):                                                                      # suelo de tablones
        for j in range(5):
            zc = sz * (0.5 + j * 0.92)
            esc.add(plano(1.0, 0.92, col_suelo if (i + j) % 2 else _osc(col_suelo, 0.86)), mover(X0 + 0.5 + i * 0.97, 0.0, zc), False, True)
    for (k, m) in enumerate(muebles):
        tipo = m[0]
        if tipo == "cama":
            _, x, z, c = m; zz = sz * abs(z)
            _bxs(esc, x - 0.8, 0, zz - 1.2, x + 0.8, 0.5, zz + 1.2, (120, 74, 44))
            _bxs(esc, x - 0.75, 0.5, zz - 1.15, x + 0.75, 0.7, zz + 1.15, c, sesgo=0.02)
            zc = sz * (abs(z) + 1.0)
            _bxs(esc, x - 0.6, 0.7, zc - 0.2, x + 0.6, 0.85, zc + 0.2, (250, 250, 245), sesgo=0.03)
            _bxs(esc, x - 0.8, 0, sz * (abs(z) + 1.2), x + 0.8, 1.2, sz * (abs(z) + 1.35), (100, 60, 36))
        if tipo == "lampara":
            _, x, z = m; zz = sz * abs(z)
            _bxs(esc, x - 0.3, 0, zz - 0.3, x + 0.3, 0.7, zz + 0.3, (110, 70, 40))
            _bxs(esc, x - 0.15, 0.7, zz - 0.15, x + 0.15, 1.35, zz + 0.15, _osc((255, 220, 150), 0.3 + 0.7 * luz), emite=luz > 0.05)
        if tipo == "cuadro":
            _, x, y, c = m; zz = sz * (Z - 0.22)
            _bxs(esc, x - 0.5, y - 0.4, zz, x + 0.5, y + 0.4, zz - sz * 0.05, (60, 40, 30))
            _bxs(esc, x - 0.4, y - 0.3, zz - sz * 0.05, x + 0.4, y + 0.3, zz - sz * 0.07, c)
        if tipo == "silla":
            _, x, z, yaw = m
            silla_b(esc, x, sz * abs(z), yaw if sz < 0 else math.pi - yaw)
        if tipo == "alfombra":
            _, x, z, c = m; zz = sz * abs(z)
            _bxs(esc, x - 1.4, 0, zz - 0.9, x + 1.4, 0.04, zz + 0.9, c)

def cuarto_espejo_b(esc, esp=ESP_B, tela=1.0, gente=(), t=0.0, luz=1.0, col_pared=(60, 190, 200), col_suelo=(150, 90, 50),
                    muebles=(("cama", 2.2, -3.2, (255, 110, 170)), ("lampara", -2.7, -4.3)), ven_tarde=True):
    """cuarto de bloques con un espejo de cuerpo entero en la pared z=0 (ver la cabecera de la sección). Devuelve (luces, info)."""
    x0, x1, y0, y1 = esp; H_ = 3.2
    # pared del espejo (z -0.15..0) con el hueco
    for (a0, b0, a1, b1) in ((-3.6, 0, x0, H_), (x1, 0, 3.6, H_), (x0, 0, x1, y0), (x0, y1, x1, H_)):
        _bxs(esc, a0, b0, -0.15, a1, b1, 0.0, col_pared)
    # marco dorado (por delante) con copete arriba
    for (a0, b0, a1, b1) in ((x0 - 0.16, y0 - 0.16, x0, y1 + 0.16), (x1, y0 - 0.16, x1 + 0.16, y1 + 0.16),
                             (x0 - 0.16, y1, x1 + 0.16, y1 + 0.16), (x0 - 0.16, y0 - 0.16, x1 + 0.16, y0)):
        _bxs(esc, a0, b0, -0.26, a1, b1, -0.1, COL_MARCO, sesgo=0.15)
    cx = (x0 + x1) / 2
    _bxs(esc, cx - 0.35, y1 + 0.16, -0.24, cx + 0.35, y1 + 0.34, -0.12, COL_MARCO, sesgo=0.15)
    _bxs(esc, cx - 0.12, y1 + 0.34, -0.22, cx + 0.12, y1 + 0.46, -0.14, (255, 60, 90), emite=True, sesgo=0.16)
    # ventana del atardecer en la pared, a un lado del espejo (cristal que emite: se ve el cielo naranja)
    if ven_tarde:
        vx0, vx1 = 1.6, 2.9
        _bxs(esc, vx0, 1.2, -0.2, vx1, 2.6, -0.16, (255, 150, 90), emite=True, sesgo=0.1)
        _bxs(esc, vx0, 1.2 + 0.7, -0.22, vx1, 2.6, -0.2, (255, 110, 120), emite=True, sesgo=0.11)
        _bxs(esc, (vx0 + vx1) / 2 - 0.04, 1.2, -0.24, (vx0 + vx1) / 2 + 0.04, 2.6, -0.2, (60, 36, 30), sesgo=0.12)
        for (a0, b0, a1, b1) in ((vx0 - 0.1, 1.1, vx0, 2.7), (vx1, 1.1, vx1 + 0.1, 2.7), (vx0 - 0.1, 2.6, vx1 + 0.1, 2.7), (vx0 - 0.1, 1.1, vx1 + 0.1, 1.2)):
            _bxs(esc, a0, b0, -0.26, a1, b1, -0.15, (60, 36, 30), sesgo=0.12)
    _cuarto(esc, -1, col_pared, col_suelo, muebles, luz)
    _cuarto(esc, +1, _osc(col_pared, 0.92), _osc(col_suelo, 0.92), [m for m in muebles], luz)
    sabana_b(esc, x0, x1, y0, y1, -0.34, tela, t)
    info = []
    for g in gente:
        g = dict(g); refl = g.pop("refl", None); solo = g.pop("solo", False)
        av = g["av"]; x = g.get("x", 0.0); z = g.get("z", -1.0); yaw = g.get("yaw", math.pi)
        kw = dict(pose=g.get("pose"), cabeza_yaw=g.get("cabeza_yaw", 0.0), cabeza_inc=g.get("cabeza_inc", 0.0), alto=g.get("alto", 1.0))
        h = None
        if not solo:
            h = avatar_bloque(esc, av, x, z, g.get("y", 0.0), yaw=yaw, **kw)["cabeza"]
        hr = None
        if refl is not False:
            r = dict(av=av, x=x, z=-z, yaw=math.pi - yaw, y=g.get("y", 0.0), pose=kw["pose"], cabeza_yaw=-kw["cabeza_yaw"], cabeza_inc=kw["cabeza_inc"], alto=kw["alto"])
            if solo: r.update(z=abs(z), yaw=yaw, cabeza_yaw=kw["cabeza_yaw"])
            r.update(refl or {})
            hr = avatar_bloque(esc, r["av"], r["x"], r["z"], r["y"], yaw=r["yaw"], pose=r["pose"], cabeza_yaw=r["cabeza_yaw"], cabeza_inc=r["cabeza_inc"], alto=r["alto"])["cabeza"]
        info.append((h, hr))
    L = [Luz((-2.7, 2.2, -4.0), (255, 200, 140), 7.0, fuerza=0.55 * luz), Luz((-2.7, 2.2, 4.0), (255, 200, 140), 7.0, fuerza=0.45 * luz),
         Luz((2.2, 2.0, -1.2), (255, 150, 110), 4.0, fuerza=0.35), Luz((2.2, 2.0, 1.2), (255, 150, 110), 4.0, fuerza=0.3)]
    return L, info

def brillo_espejo(img, cam, esp=ESP_B, a=0.18, t=0.0, tinte=(150, 200, 255)):
    """2D: tinte frío y dos reflejos diagonales del vidrio sobre el hueco del espejo"""
    x0, x1, y0, y1 = esp
    qs = [proyectar(cam, p) for p in ((x0, y1, 0.0), (x1, y1, 0.0), (x1, y0, 0.0), (x0, y0, 0.0))]
    if any(q is None for q in qs): return img
    poly = [(q[0], q[1]) for q in qs]
    mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
    lay = Image.new("RGBA", img.size, tinte + (int(255 * a * 0.5),)); dl = ImageDraw.Draw(lay)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; w = max(xs) - min(xs); h = max(ys) - min(ys)
    for k, (f, g) in enumerate(((0.15, 0.10), (0.42, 0.05))):
        bx = min(xs) + w * (f + 0.05 * math.sin(t * 0.7 + k))
        dl.polygon([(bx, min(ys)), (bx + w * g * 2.2, min(ys)), (bx + w * g * 2.2 - h * 0.45, max(ys)), (bx - h * 0.45, max(ys))], fill=(255, 255, 255, int(255 * a)))
    al = Image.new("L", img.size, 0); al.paste(lay.getchannel("A"), mask=mask)
    lay.putalpha(al)
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")

def con_sabana(esc, av, x, z, yaw=0.0, alto=1.0, cabeza_yaw=0.0, cabeza_inc=0.0, col=(246, 244, 236)):
    """avatar con una sábana blanca doblada en los brazos"""
    inf = avatar_bloque(esc, av, x, z, yaw=yaw, pose=dict(mesa=0.9), alto=alto, cabeza_yaw=cabeza_yaw, cabeza_inc=cabeza_inc)
    M = cadena(mover(x, 0, z), rot_y(yaw), escala(alto))
    _bx(esc, M, -0.5, 1.05, 0.45, 0.5, 1.4, 0.95, col, sesgo=0.05)
    _bx(esc, M, -0.5, 1.2, 0.44, 0.5, 1.26, 0.96, _osc(col, 0.85), sesgo=0.06)
    return inf
