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
    saluda=fase). Devuelve dict con el centro de la cabeza y las 4 esquinas de la cara frontal (para pegar una imagen encima)."""
    p = pose or {}
    s = alto
    base = cadena(mover(x, y, z), rot_y(yaw), escala(s))
    sw = math.sin(p.get("paso", 0.0) * 2 * math.pi) * 0.6 if "paso" in p else 0.0
    # piernas
    for lado in (-1, 1):
        M = cadena(base, mover(lado * 0.21, 0.82, 0), rot_x(sw * lado), mover(0, -0.41, 0))
        esc.add(caja(0.38, 0.82, 0.4, av["piernas"]), M)
        esc.add(caja(0.39, 0.16, 0.42, _osc(av["piernas"], 0.55)), cadena(M, mover(0, -0.33, 0.01)))
    # torso
    esc.add(caja(0.84, 0.84, 0.42, av["torso"]), cadena(base, mover(0, 1.24, 0)))
    # brazos
    for lado in (-1, 1):
        ang = -sw * lado
        if lado == 1 and p.get("brazo"): ang = -2.6 * p["brazo"] + 0.25 * math.sin(p.get("saluda", 0.0) * 6)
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
    P = lambda px, py, pz: tuple((HC @ np.array([px, py, pz, 1.0]))[:3])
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
