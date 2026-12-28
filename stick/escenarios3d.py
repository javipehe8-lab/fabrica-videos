"""Kit de escenarios 3D genéricos (look PS2) para la serie "REGLAS": cada noche un sitio distinto.
Todo en metros. Las piezas se combinan para montar hospitales, hoteles, metros, piscinas, oficinas, colegios…

    esc = Escena(niebla=((20, 22, 24), 4, 22), amb=0.12); esc.etiquetas = []
    L = pasillo(esc, largo=18, puertas=[(0, "411"), (3, "412"), …], luces_on=[1,1,0,1,…])
    cama(esc, x, z); interfono(esc, …); ascensor(esc, …)
    img = esc.render(cam, L + [Luz(...)])
    img = etiquetas(img, esc, cam)       # números de puertas, carteles (de turno3d)
Ver escenasreglas1.py como modelo completo.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from motor3d import *
from turno3d import _caja_en, etiquetas, proyectar, cctv, aclarar, rotulo_regla, _envolver, caja_carton

FLUOR = (236, 246, 236)
VERDE_HOSP = (118, 140, 128)

def escena(niebla=((18, 20, 22), 4.0, 24.0), amb=0.12):
    esc = Escena(niebla=niebla, amb=amb); esc.etiquetas = []
    return esc

def habitacion(esc, x0, x1, z0, z1, alto=2.8, col_pared=(150, 150, 140), suelo=(110, 112, 108), techo=(90, 92, 90),
               sin=(), div=4):
    """caja de habitación vista desde dentro. sin: paredes que no se ponen ('n' fondo z0, 's' frente z1, 'o' x0, 'e' x1)"""
    w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    esc.add(subdividir(plano(w, d, suelo), div), mover(cx, 0.0, cz), fondo=True)
    esc.add(subdividir(plano(w, d, techo), div), cadena(mover(cx, alto, cz), rot_x(math.pi)))
    if 'n' not in sin: esc.add(subdividir(pared(w, alto, col_pared), div), mover(cx, 0, z0))
    if 's' not in sin: esc.add(subdividir(pared(w, alto, col_pared), div), cadena(mover(cx, 0, z1), rot_y(math.pi)))
    if 'o' not in sin: esc.add(subdividir(pared(d, alto, col_pared), div), cadena(mover(x0, 0, cz), rot_y(math.pi / 2)))
    if 'e' not in sin: esc.add(subdividir(pared(d, alto, col_pared), div), cadena(mover(x1, 0, cz), rot_y(-math.pi / 2)))

def puerta(esc, x, z, lado, num=None, abierta=0.0, col=(170, 160, 140), marco=(70, 70, 70), luz_dentro=0.0, ancho=1.0, alto=2.1):
    """puerta en una pared lateral del pasillo. lado=-1 pared izquierda (x=x, mira a +x), +1 pared derecha (mira a -x).
    abierta 0-1 (hoja girada hacia dentro). luz_dentro: el hueco brilla (habitación con luz)."""
    s = -lado
    _caja_en(esc, x - 0.03, 0, z - ancho / 2 - 0.08, x + 0.03, alto + 0.08, z - ancho / 2, marco)
    _caja_en(esc, x - 0.03, 0, z + ancho / 2, x + 0.03, alto + 0.08, z + ancho / 2 + 0.08, marco)
    _caja_en(esc, x - 0.03, alto, z - ancho / 2, x + 0.03, alto + 0.08, z + ancho / 2, marco)
    hueco = tuple(int(v * luz_dentro) for v in (230, 210, 170)) if luz_dentro > 0 else (8, 8, 10)
    _caja_en(esc, x - s * 0.02, 0, z - ancho / 2, x - s * 0.01, alto, z + ancho / 2, hueco, emite=True)
    a = abierta * 1.4
    hoja = cadena(mover(x + s * 0.02, 0, z - ancho / 2), rot_y(-s * a), mover(0, alto / 2, ancho / 2))
    esc.add(caja(0.05, alto, ancho, col), hoja, sesgo=0.05)
    esc.add(caja(0.06, 0.04, 0.14, (200, 200, 190)), cadena(hoja, mover(s * 0.04, 0.0, ancho * 0.35)))
    if num: esc.etiquetas.append(((x + s * 0.06, alto + 0.3, z), str(num), 0.18, (30, 30, 30)))
    if num: _caja_en(esc, x + s * 0.0, alto + 0.15, z - 0.25, x + s * 0.05, alto + 0.45, z + 0.25, (226, 226, 218))

def fluorescente(esc, x, z, y=2.78, on=1.0, largo=1.2):
    _caja_en(esc, x - 0.15, y - 0.04, z - largo / 2, x + 0.15, y, z + largo / 2, tuple(int(30 + v * on * 0.85) for v in FLUOR), emite=on > 0.05)

def pasillo(esc, largo=18.0, ancho=2.4, alto=2.8, puertas=(), luces_on=None, col_pared=VERDE_HOSP, suelo=(150, 150, 144),
            techo=(120, 122, 120), zocalo=(80, 96, 90), fondo_puerta=None):
    """pasillo que va de z=0 (detrás de la cámara) a z=-largo. puertas: [(z_pos, num, lado, abierta, luz_dentro)].
    luces_on: lista de 0-1 por fluorescente (uno cada 3 m). Devuelve las luces (Luz) para render()."""
    hw = ancho / 2
    habitacion(esc, -hw, hw, -largo, 1.0, alto, col_pared, suelo, techo, sin=('s',), div=10)
    for sx in (-hw + 0.01, hw - 0.01):
        _caja_en(esc, sx - 0.01, 0, -largo, sx + 0.01, 0.9, 1.0, zocalo)
    for p in puertas:
        zp, num = p[0], p[1]; lado = p[2] if len(p) > 2 else (-1 if int(zp * 7) % 2 == 0 else 1)
        puerta(esc, lado * hw * 0.995, zp, lado, num, p[3] if len(p) > 3 else 0.0, luz_dentro=p[4] if len(p) > 4 else 0.0)
    if fondo_puerta: puerta(esc, 0, -largo + 0.03, 0, None)   # reservado
    luces = []; n = int(largo // 3)
    for k in range(n):
        on = 1.0 if luces_on is None else (luces_on[k] if k < len(luces_on) else 1.0)
        z = -1.5 - 3 * k
        fluorescente(esc, 0, z, alto - 0.02, on)
        if on > 0.05: luces.append(Luz((0, alto - 0.3, z), FLUOR, 5.5, fuerza=0.75 * on))
    return luces

def cama(esc, x, z, yaw=0.0, sabana=(210, 214, 210), bulto=True, cabeza=None):
    """cama de hospital (cabecero hacia -z si yaw=0). bulto: alguien tapado. cabeza: color de una cara que asoma (o None)."""
    M = cadena(mover(x, 0, z), rot_y(yaw))
    for sx in (-0.42, 0.42):
        for sz in (-0.95, 0.95): esc.add(caja(0.05, 0.55, 0.05, (150, 150, 150), base=True), cadena(M, mover(sx, 0, sz)))
    esc.add(caja(0.95, 0.18, 2.0, (190, 192, 190), base=True), cadena(M, mover(0, 0.55, 0)))
    esc.add(caja(0.95, 0.6, 0.06, (160, 162, 160), base=True), cadena(M, mover(0, 0.55, -1.0)))
    esc.add(caja(0.5, 0.12, 0.35, (232, 232, 226), base=True), cadena(M, mover(0, 0.73, -0.75)))
    if bulto:
        esc.add(caja(0.7, 0.28, 1.55, sabana, base=True), cadena(M, mover(0, 0.73, 0.15)))
        esc.add(esfera(0.2, sabana if cabeza is None else cabeza, 1), cadena(M, mover(0, 0.98, -0.72)))
    return M

def monitor_constantes(esc, x, z, yaw=0.0, col=(60, 230, 120), on=1.0):
    M = cadena(mover(x, 0, z), rot_y(yaw))
    esc.add(caja(0.06, 1.3, 0.06, (120, 120, 120), base=True), M)
    esc.add(caja(0.45, 0.35, 0.12, (30, 32, 34)), cadena(M, mover(0, 1.45, 0)))
    esc.add(caja(0.38, 0.27, 0.01, tuple(int(v * on) for v in col)), cadena(M, mover(0, 1.45, 0.065)), emite=True)
    return M

def interfono(esc, x, y, z, lado=-1, luz=0.0, col=(240, 60, 50), escala_=1.0):
    """caja de interfono/timbre en una pared lateral, con rejilla y piloto que se enciende"""
    s = -lado; e = escala_
    _caja_en(esc, x, y - 0.14 * e, z - 0.11 * e, x + s * 0.06, y + 0.14 * e, z + 0.11 * e, (210, 210, 200))
    for k in range(4):
        yy = y - 0.08 * e + k * 0.035 * e
        _caja_en(esc, x + s * 0.061, yy, z - 0.07 * e, x + s * 0.066, yy + 0.015 * e, z + 0.07 * e, (60, 60, 60))
    _caja_en(esc, x + s * 0.061, y + 0.07 * e, z - 0.03 * e, x + s * 0.07, y + 0.11 * e, z + 0.03 * e, tuple(int(40 + v * luz * 0.8) for v in col), emite=True)

def panel_llamadas(img, numeros, activo=None, parpadeo=True, t=0.0, y=360):
    """panel de control de enfermería en primer plano (2D): rejilla de habitaciones con la activa en rojo"""
    d = ImageDraw.Draw(img); cols = 4; w, h = 200, 110; x0 = W / 2 - cols * w / 2
    d.rectangle((x0 - 30, y - 70, x0 + cols * w + 30, y + ((len(numeros) + cols - 1) // cols) * h + 30), fill=(24, 26, 28), outline=(90, 90, 90), width=5)
    d.text((W / 2, y - 38), tr("LLAMADAS · PLANTA 4"), font=font(40), fill=(200, 200, 190), anchor="mm")
    for i, n in enumerate(numeros):
        cx, cy = x0 + (i % cols) * w + w / 2, y + (i // cols) * h + 50
        on = (n == activo) and (not parpadeo or int(t * 4) % 2 == 0)
        d.rounded_rectangle((cx - 80, cy - 40, cx + 80, cy + 40), 10, fill=(220, 40, 40) if on else (50, 54, 56))
        d.text((cx, cy), n, font=font(46), fill=(255, 255, 255) if on else (150, 150, 150), anchor="mm")
    return img

def ascensor(esc, x, z, lado=1, abierto=0.0, luz=1.0):
    """puertas de ascensor en una pared lateral (lado +1 derecha)"""
    s = -lado
    _caja_en(esc, x - 0.03, 0, z - 0.75, x + 0.03, 2.3, z + 0.75, (110, 112, 116))
    for k in (-1, 1):
        off = k * (0.37 + 0.36 * abierto)
        _caja_en(esc, x + s * 0.02, 0, z + off - 0.36, x + s * 0.05, 2.15, z + off + 0.36, (170, 172, 176), sesgo=0.05)
    if abierto > 0: _caja_en(esc, x - s * 0.02, 0, z - 0.7 * abierto, x - s * 0.01, 2.15, z + 0.7 * abierto, tuple(int(v * luz) for v in (240, 230, 200)), emite=True)

# ---------- cierres de la serie "Reglas" ----------
def negro(img, k):
    """funde a negro (k 0-1)"""
    if k <= 0: return img
    return Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), min(1.0, k))

def ficha_final(img, nombre, oficio, fecha, regla_rota, p=1.0, t=0.0, sello="DESAPARECIDO"):
    """tarjeta del final drástico: ficha de la víctima con un sello rojo (DESAPARECIDO, FALLECIDA, SUSTITUIDA…). Distinta de la de 3AM."""
    img = negro(img, 0.82)
    d = ImageDraw.Draw(img)
    if p <= 0: return img
    s = min(1.0, p)
    d.rectangle((110, 520, W - 110, 1180), fill=(226, 222, 206), outline=(80, 76, 66), width=6)
    d.text((150, 580), tr("FICHA"), font=font(44), fill=(90, 80, 70), anchor="lm")
    d.text((150, 680), nombre, font=font(74), fill=(20, 20, 24), anchor="lm")
    d.text((150, 770), tr(oficio), font=font(46), fill=(60, 60, 60), anchor="lm")
    d.text((150, 850), tr("Visto por última vez:") + " " + fecha, font=font(40), fill=(60, 60, 60), anchor="lm")
    fr = font(38); ls = _envolver(d, tr("Regla rota:") + " " + tr(regla_rota), fr, W - 300)
    for i, l_ in enumerate(ls[:3]): d.text((150, 920 + i * 48), l_, font=fr, fill=(150, 30, 30), anchor="lm")
    # sello rojo torcido
    txt = tr(sello); fs = 96
    while ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(txt, font=font(fs)) > 600 and fs > 40: fs -= 4
    sello = Image.new("RGBA", (700, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(sello)
    sd.rounded_rectangle((10, 10, 690, 190), 20, outline=(210, 30, 30, 235), width=14)
    sd.text((350, 100), txt, font=font(fs), fill=(210, 30, 30, 235), anchor="mm")
    sello = sello.rotate(-12, expand=True, resample=Image.BICUBIC)
    esc_s = 0.6 + 0.4 * s if s < 1 else 1.0 + 0.02 * math.sin(t * 20)
    sello = sello.resize((int(sello.width * esc_s), int(sello.height * esc_s)))
    img.paste(sello, (int(W / 2 - sello.width / 2), int(1185 - sello.height / 2)), sello)
    d.text((W / 2, 1380), tr("MAÑANA, OTRAS REGLAS"), font=font(52), fill=(230, 230, 230), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    return img

def interfono_2d(img, num, habla=0.0, piloto=1.0, t=0.0, cy=700):
    """interfono en primer plano (2D, se lee bien en el móvil): rejilla, piloto rojo, número y onda de voz si habla (0-1)"""
    d = ImageDraw.Draw(img); cx = W / 2
    d.rounded_rectangle((cx - 300, cy - 380, cx + 300, cy + 380), 40, fill=(206, 206, 196), outline=(70, 70, 66), width=8)
    d.rounded_rectangle((cx - 220, cy - 300, cx + 220, cy - 40), 24, fill=(40, 42, 44))
    for k in range(9):
        y = cy - 280 + k * 28; d.line((cx - 190, y, cx + 190, y), fill=(14, 14, 16), width=12)
    r = 34; col = (int(60 + 195 * piloto), 30, 30)
    d.ellipse((cx - r, cy + 40 - r, cx + r, cy + 40 + r), fill=col, outline=(30, 30, 30), width=4)
    d.text((cx, cy + 170), str(num), font=font(110), fill=(30, 30, 34), anchor="mm")
    if habla > 0:
        for i in range(13):
            hgt = (20 + 120 * abs(math.sin(t * 9 + i * 0.8)) * habla)
            x = cx - 180 + i * 30
            d.rectangle((x - 9, cy - 170 - hgt / 2, x + 9, cy - 170 + hgt / 2), fill=(235, 50, 50))
    return img

# ---------- piezas de hotel (Reglas 2): vestíbulo con recepción, claveros y libro de reservas ----------
MADERA = (96, 62, 44)
MOQUETA = (112, 34, 38)
PAPEL_PINTADO = (88, 96, 78)

def mostrador(esc, x0, x1, z, fondo=0.6, alto=1.1, col=MADERA, tapa=(150, 120, 90)):
    """mostrador de recepción (frente hacia +z, en z). Encima: timbre y lámpara de mesa."""
    _caja_en(esc, x0, 0, z - fondo, x1, alto, z, col)
    _caja_en(esc, x0 - 0.05, alto, z - fondo - 0.05, x1 + 0.05, alto + 0.06, z + 0.06, tapa, sesgo=0.4)
    for k in range(int((x1 - x0) / 0.8)):                       # paneles del frente
        xx = x0 + 0.15 + k * 0.8
        _caja_en(esc, xx, 0.15, z + 0.001, xx + 0.6, alto - 0.15, z + 0.02, tuple(int(v * 0.8) for v in col))

def timbre(esc, x, y, z):
    _caja_en(esc, x - 0.07, y, z - 0.07, x + 0.07, y + 0.02, z + 0.07, (40, 40, 40), sesgo=0.6)
    esc.add(esfera(0.06, (220, 190, 90), 1), cadena(mover(x, y + 0.03, z), escala(1, 0.6, 1)), sesgo=0.6)

def lampara_mesa(esc, x, y, z, on=1.0):
    """lámpara de banquero (pantalla verde que brilla)"""
    _caja_en(esc, x - 0.02, y, z - 0.02, x + 0.02, y + 0.3, z + 0.02, (180, 150, 80), sesgo=0.6)
    _caja_en(esc, x - 0.18, y + 0.28, z - 0.07, x + 0.18, y + 0.38, z + 0.07, tuple(int(v * (0.4 + 0.6 * on)) for v in (60, 200, 110)), emite=True, sesgo=0.6)

def claveros(esc, x, y, z, n=(4, 3), nums=None, vacio=None, falta=(), brillo0=0.0):
    """casillero de llaves en la pared del fondo (z): n=(columnas, filas). nums: textos; la casilla 'vacio' no tiene llave.
    brillo0: la llave de la casilla '0' brilla (0-1)."""
    cols, filas = n; w, h = 0.32, 0.3
    _caja_en(esc, x - cols * w / 2 - 0.08, y - 0.08, z, x + cols * w / 2 + 0.08, y + filas * h + 0.08, z + 0.08, MADERA)
    nums = nums or [str(i) for i in range(cols * filas)]
    for i, num in enumerate(nums):
        cx = x - cols * w / 2 + (i % cols) * w + w / 2; cy = y + (filas - 1 - i // cols) * h + h / 2
        _caja_en(esc, cx - 0.13, cy - 0.12, z + 0.08, cx + 0.13, cy + 0.12, z + 0.1, (40, 26, 20))
        if num != vacio and num not in falta:
            cero = num == "0"
            c = (220, 190, 90) if not cero else tuple(int(lerp(a, b, brillo0)) for a, b in zip((190, 30, 26), (255, 30, 20)))
            _caja_en(esc, cx - 0.02, cy - 0.1, z + 0.1, cx + 0.02, cy + 0.04, z + 0.13, c, emite=cero, sesgo=0.2)
            _caja_en(esc, cx - 0.07 if cero else cx - 0.05, cy - 0.19 if cero else cy - 0.16, z + 0.1, cx + 0.07 if cero else cx + 0.05,
                     cy - 0.08, z + 0.14, c if cero else (200, 200, 190), emite=cero, sesgo=0.2)
        esc.etiquetas.append(((cx, cy + 0.08, z + 0.12), num, 0.07, (230, 210, 160)))

def vestibulo(esc, luz=1.0, brillo0=0.0, falta=(), puerta_calle=0.0):
    """vestíbulo de hotel pequeño: moqueta roja, papel pintado, mostrador en z=-3 (x -2..2), claveros detrás (pared z=-5),
    puerta de cristal a la calle en la pared derecha (x=4) y entrada al pasillo de habitaciones a la izquierda."""
    habitacion(esc, -4, 4, -5, 3, 3.0, PAPEL_PINTADO, MOQUETA, (70, 60, 52), sin=('s',), div=6)
    for sx in (-3.99, 3.99): _caja_en(esc, sx - 0.01, 0, -5, sx + 0.01, 1.0, 3, MADERA)          # zócalo de madera
    _caja_en(esc, -4, 0, -4.99, 4, 1.0, -4.97, MADERA)
    mostrador(esc, -2.0, 2.0, -3.0)
    timbre(esc, 0.9, 1.16, -3.25); lampara_mesa(esc, -1.4, 1.16, -3.3, luz)
    claveros(esc, 0.0, 1.35, -4.97, n=(4, 3), nums=["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "0"], falta=falta, brillo0=brillo0)
    esc.etiquetas.append(((0.0, 2.55, -4.9), "RECEPCIÓN", 0.22, (220, 190, 110)))
    # puerta de cristal a la calle (pared derecha): hueco azul noche con lluvia
    _caja_en(esc, 3.97, 0, -0.9, 3.99, 2.3, 0.9, (50, 40, 34))
    _caja_en(esc, 3.95, 0.05, -0.8 + 1.5 * puerta_calle, 3.96, 2.25, 0.8, (18, 26, 44), emite=True)
    # pasillo de habitaciones a la izquierda (hueco oscuro) y planta
    _caja_en(esc, -3.99, 0, -3.8, -3.96, 2.4, -2.6, (10, 8, 8), emite=True)
    esc.add(prisma(0.25, 0.2, 0.5, (120, 80, 60), n=6), mover(3.3, 0.5, -4.4))
    esc.add(esfera(0.45, (40, 80, 50), 1), cadena(mover(3.3, 0.95, -4.4), escala(1, 1.3, 1)))
    luces = [Luz((-1.4, 1.6, -3.0), (120, 255, 160), 3.5, fuerza=0.9 * luz),
             Luz((0, 2.8, -1.0), (255, 200, 140), 9, fuerza=0.85 * luz),
             Luz((0, 2.6, -4.3), (255, 210, 150), 4, fuerza=0.7 * luz)]
    for fx in (-2.0, 2.0): esc.add(esfera(0.18, tuple(int(v * luz) for v in (255, 220, 160)), 1), mover(fx, 2.75, -1.0), emite=True)
    return luces

def pasillo_hotel(esc, puertas=(), luces_on=None, largo=15.0):
    """pasillo de hotel: moqueta roja, papel pintado, apliques cálidos (mismo formato de puertas que pasillo())."""
    return pasillo(esc, largo, puertas=puertas, luces_on=luces_on, col_pared=(110, 70, 64), suelo=MOQUETA, techo=(80, 70, 64), zocalo=MADERA)

def libro_reservas(img, filas, resalta=None, p_resalta=1.0, fecha="25 NOV 2026", cy=860, t=0.0):
    """libro de reservas abierto en primer plano (2D): filas (hab, nombre, noche); la fila 'resalta' se subraya en rojo."""
    d = ImageDraw.Draw(img); cx = W / 2; w, h = 960, 900
    x0, y0 = cx - w / 2, cy - h / 2
    d.rectangle((x0 + 20, y0 + 24, x0 + w + 20, y0 + h + 24), fill=(8, 6, 6))
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=(236, 226, 196), outline=(90, 60, 40), width=10)
    d.line((cx, y0, cx, y0 + h), fill=(170, 150, 120), width=4)
    d.text((cx, y0 + 70), tr("RESERVAS") + " · " + fecha, font=font(48), fill=(120, 30, 30), anchor="mm")
    d.text((x0 + 50, y0 + 150), tr("HAB."), font=font(36), fill=(90, 80, 70), anchor="lm")
    d.text((x0 + 230, y0 + 150), tr("NOMBRE"), font=font(36), fill=(90, 80, 70), anchor="lm")
    for i, (hab, nom) in enumerate(filas):
        y = y0 + 240 + i * 110
        d.line((x0 + 40, y + 45, x0 + w - 40, y + 45), fill=(180, 170, 150), width=3)
        roja = (i == resalta)
        col = (40, 50, 140) if not roja else (170, 20, 20)
        d.text((x0 + 70, y), hab, font=font(64), fill=col, anchor="lm")
        d.text((x0 + 230, y), nom, font=font(58), fill=col, anchor="lm")
        if roja and p_resalta > 0:
            x1 = x0 + 220 + (w - 280) * min(1, p_resalta)
            d.line((x0 + 220, y + 38, x1, y + 38), fill=(220, 30, 30), width=9)
            d.ellipse((x0 + 30, y - 55, x0 + 120, y + 55), outline=(220, 30, 30), width=7)
    return img

# ---------- piezas de metro (Reglas 3): andén, vías, vagón con puertas y pasajeros sentados, cartel de desaparecidos ----------
AZULEJO = (196, 188, 160)
ANDEN = (120, 116, 108)

def anden_metro(esc, largo=30.0, z0=6.0, luces_on=None, reloj="02:40", nombre="CEMENTERIO", alto=3.6, reloj_z=None, nombre_z=None):
    """estación de metro a lo largo de z (de z0 a z0-largo): andén en x -3..0 (suelo y=0, borde amarillo),
    foso de vías en x 0..3.4 (y=-1.1), pared de azulejos en x=-3 con carteles, reloj digital colgado y fluorescentes.
    Devuelve las luces."""
    zc = z0 - largo / 2
    esc.add(subdividir(plano(3.0, largo, ANDEN), 8), mover(-1.5, 0.0, zc), fondo=True)
    esc.add(subdividir(plano(3.4, largo, (46, 42, 38)), 8), mover(1.7, -1.1, zc), fondo=True)
    esc.add(subdividir(plano(6.4, largo, (64, 64, 60)), 8), cadena(mover(0.2, alto, zc), rot_x(math.pi)), fondo=True)
    esc.add(subdividir(pared(largo, alto + 1.1, AZULEJO), 8), cadena(mover(-3.0, -1.1, zc), rot_y(math.pi / 2)), fondo=True)
    esc.add(subdividir(pared(largo, alto + 1.1, (70, 72, 70)), 8), cadena(mover(3.4, -1.1, zc), rot_y(-math.pi / 2)), fondo=True)
    _caja_en(esc, -0.02, -1.1, z0 - largo, 0.0, 0.0, z0, (90, 88, 84))                       # frente del andén
    _caja_en(esc, -0.45, 0.0, z0 - largo, -0.15, 0.012, z0, (230, 196, 40), sesgo=0.05)       # línea amarilla
    for rx in (1.0, 2.4):                                                                     # raíles
        _caja_en(esc, rx - 0.05, -1.1, z0 - largo, rx + 0.05, -0.95, z0, (130, 130, 136))
    _caja_en(esc, -2.99, 0.0, z0 - largo, -2.97, 1.0, z0, (40, 90, 120))                      # franja de azulejo azul
    for k in range(int(largo // 6)):                                                          # carteles y bancos
        z = z0 - 3 - 6 * k
        _caja_en(esc, -2.97, 1.3, z - 0.6, -2.95, 2.3, z + 0.6, (180, 60, 50) if k % 2 else (60, 80, 120))
        _caja_en(esc, -2.8, 0.42, z - 3.6, -2.4, 0.5, z - 2.4, (150, 110, 70))
        for bz in (-3.5, -2.5): _caja_en(esc, -2.75, 0.0, z + bz - 0.04, -2.45, 0.42, z + bz + 0.04, (60, 60, 64))
    nz = z0 - 9 if nombre_z is None else nombre_z
    esc.etiquetas.append(((-2.9, 2.75, nz), nombre, 0.3, (240, 240, 240)))
    _caja_en(esc, -2.97, 2.5, nz - 1.6, -2.94, 3.0, nz + 1.6, (30, 60, 140))                 # placa azul del nombre
    if reloj:                                                                                 # reloj digital colgado
        rz = z0 - 6 if reloj_z is None else reloj_z
        _caja_en(esc, -1.0, 2.6, rz - 0.04, -0.98, alto, rz + 0.04, (60, 60, 60))
        _caja_en(esc, -1.55, 2.25, rz - 0.12, -0.45, 2.65, rz + 0.12, (20, 20, 22))
        esc.etiquetas.append(((-1.0, 2.45, rz + 0.14), reloj, 0.26, (255, 60, 40)))
    luces = []; n = int(largo // 4)
    for k in range(n):
        on = 1.0 if luces_on is None else (luces_on[k] if k < len(luces_on) else 1.0)
        z = z0 - 2 - 4 * k
        _caja_en(esc, -1.7, alto - 0.06, z - 0.7, -1.4, alto - 0.01, z + 0.7, tuple(int(30 + v * on * 0.85) for v in FLUOR), emite=on > 0.05)
        if on > 0.05: luces.append(Luz((-1.5, alto - 0.4, z), FLUOR, 6.0, fuerza=0.7 * on))
    return luces

VAGON = (176, 178, 182)

def vagon_metro(esc, z0, largo=14.0, puertas=(-2.5, -7.0, -11.5), abierto=0.0, luz=1.0, x=0.25, morro=True, faros=0.0,
                dentro=(190, 226, 200)):
    """vagón parado junto al andén (lado de puertas en x, hacia -x), desde z0 hasta z0-largo (puertas: z relativos a z0).
    Hueco: por las ventanas y las puertas se ve el interior (bancos a lo largo de la pared del fondo).
    abierto 0-1: las hojas se deslizan. morro: cabina con faros (faros 0-1) en el extremo z0. Devuelve las luces interiores."""
    x1 = x + 2.7; ya, yb = -0.8, 2.75
    zs = sorted([z0 + p for p in puertas], reverse=True)
    lado = lambda za, zb, y0, y1, col=VAGON: _caja_en(esc, x - 0.06, y0, zb, x, y1, za, col)
    # tiras corridas: faldón y techo exterior
    lado(z0, z0 - largo, ya, 0.05, (120, 122, 128))
    lado(z0, z0 - largo, 2.05, yb)
    _caja_en(esc, x - 0.07, 2.2, z0 - largo, x - 0.06, 2.32, z0, (200, 40, 40))                # franja roja
    # entre puertas: montantes y ventanas
    bordes = [z0] + sum([[zp + 0.65, zp - 0.65] for zp in zs], []) + [z0 - largo]
    for i in range(0, len(bordes), 2):
        za, zb = bordes[i], bordes[i + 1]
        lado(za, za - 0.25, 0.05, 2.05); lado(zb + 0.25, zb, 0.05, 2.05)
        lado(za - 0.25, zb + 0.25, 0.05, 0.95); lado(za - 0.25, zb + 0.25, 1.8, 2.05)
        n = max(1, int((za - zb - 0.5) / 1.6))
        for k in range(1, n):
            zz = za - 0.25 - k * (za - zb - 0.5) / n
            lado(zz + 0.1, zz - 0.1, 0.95, 1.8)
    for zp in zs:                                                                             # hojas de las puertas
        off = 0.33 + 0.62 * abierto
        for s in (-1, 1):
            zc = zp + s * off
            _caja_en(esc, x - 0.11, 0.05, zc - 0.32, x - 0.07, 2.02, zc + 0.32, (150, 152, 158), sesgo=0.05)
            _caja_en(esc, x - 0.12, 1.05, zc - 0.22, x - 0.115, 1.75, zc + 0.22, tuple(int(v * 0.35 * luz) for v in dentro), emite=True, sesgo=0.06)
    # interior
    _caja_en(esc, x, -0.02, z0 - largo, x1, 0.05, z0, (90, 92, 96))
    _caja_en(esc, x, 2.55, z0 - largo, x1, yb, z0, (200, 202, 200))
    _caja_en(esc, x1, ya, z0 - largo, x1 + 0.06, yb, z0, (110, 116, 118))
    for k in range(int(largo // 2)):
        _caja_en(esc, x1 - 0.01, 0.95, z0 - 0.6 - 2 * k - 1.3, x1, 1.8, z0 - 0.6 - 2 * k, (10, 12, 14), emite=True)   # ventanas del túnel
    _caja_en(esc, x + 1.2, 2.5, z0 - largo + 0.3, x + 1.5, 2.55, z0 - 0.3, tuple(int(v * luz) for v in (240, 250, 240)), emite=True)
    _caja_en(esc, x1 - 0.55, 0.38, z0 - largo + 0.2, x1 - 0.02, 0.48, z0 - 0.2, (60, 90, 140))   # banco corrido
    _caja_en(esc, x1 - 0.12, 0.48, z0 - largo + 0.2, x1 - 0.02, 0.95, z0 - 0.2, (60, 90, 140))
    for zp in zs:
        _caja_en(esc, x + 0.3, 0.05, zp - 0.02, x + 0.34, 2.55, zp + 0.02, (200, 200, 60))      # barra amarilla
    if morro:                                                                                  # frente con cabina y faros
        _caja_en(esc, x - 0.06, ya, z0, x1 + 0.06, yb, z0 + 0.08, (150, 152, 158))
        _caja_en(esc, x + 0.3, 1.2, z0 + 0.08, x1 - 0.3, 2.2, z0 + 0.1, (14, 16, 18), emite=True, sesgo=0.1)
        for fx in (x + 0.5, x1 - 0.5):
            _caja_en(esc, fx - 0.18, 0.25, z0 + 0.08, fx + 0.18, 0.5, z0 + 0.11,
                     tuple(int(lerp(a, b, faros)) for a, b in zip((60, 60, 50), (255, 250, 220))), emite=True, sesgo=0.1)
        esc.etiquetas.append(((x + 1.35, 2.42, z0 + 0.12), "6", 0.22, (255, 160, 40)))
    return [Luz((x + 1.35, 2.2, z0 - largo * f), tuple(int(v) for v in dentro), 5.0, fuerza=0.65 * luz) for f in (0.15, 0.5, 0.85)]

def sentado(esc, x, z, yaw=0.0, asiento=0.48, ropa=(70, 60, 80), piel=(200, 186, 172), pantalon=None, cara="neutral",
            pelo=None, head=0.0, brazos=(40, 60, 40, 60), extra_cabeza=None, alto=1.0):
    """humano sentado en un banco de altura 'asiento' (muslos hacia delante, piernas colgando). Devuelve la matriz de la cabeza."""
    s = alto * 1.75 / 3.06; u = lambda v: v / 100 * s
    cad = u(L["ul"] + L["ll"] + 6)
    p = pose(head=head, a1u=brazos[0], a1l=brazos[1], a2u=brazos[2], a2l=brazos[3], l1u=88, l1l=-86, l2u=88, l2l=-86)
    return humano(esc, p, x=x, z=z, y=asiento + 0.04 - cad, yaw=yaw, ropa=ropa, piel=piel, pantalon=pantalon or (40, 42, 48),
                  cara=cara, pelo=pelo, extra_cabeza=extra_cabeza, alto=alto)

def retrato(dibuja, ancho=220, alto=280, cam=None, fondo=(150, 150, 146)):
    """foto de carnet de un personaje 3D: dibuja(esc) coloca a alguien de pie en el origen mirando a +z. Devuelve una imagen PIL."""
    esc = Escena(niebla=(fondo, 8.0, 20.0), amb=0.45); esc.etiquetas = []
    esc.add(pared(4, 4, fondo), mover(0, 0, -0.6))
    dibuja(esc)
    cam = cam or Camara(ojo=(0.0, 1.55, 1.25), mira=(0.0, 1.5, 0.0), fov=50)
    img = esc.render(cam, [Luz((0.6, 2.2, 1.5), (255, 245, 230), 6, fuerza=1.0)])
    w = W * 0.5; h = w * alto / ancho
    return img.crop((int(W / 2 - w / 2), int(H * 0.42 - h / 2), int(W / 2 + w / 2), int(H * 0.42 + h / 2))).resize((ancho, alto))

def cartel_desaparecidos(img, fotos, titulo="DESAPARECIDOS · LÍNEA 6", resalta=None, p_resalta=1.0, cy=820, t=0.0, nueva=None, p_nueva=1.0):
    """cartel de 'SE BUSCA' en primer plano (2D): fotos = [(imagen, nombre, año)] en rejilla de 3 columnas.
    resalta: índice de la foto rodeada en rojo. nueva: índice de una foto recién pegada (entra con p_nueva)."""
    d = ImageDraw.Draw(img); cx = W / 2; cols = 3; fw, fh = 250, 318
    filas = -(-len(fotos) // cols); w = cols * (fw + 40) + 60; h = 200 + filas * (fh + 110) + 20
    x0, y0 = cx - w / 2, cy - h / 2
    d.rectangle((x0 + 18, y0 + 22, x0 + w + 18, y0 + h + 22), fill=(6, 6, 6))
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=(232, 228, 214), outline=(60, 56, 50), width=8)
    d.text((cx, y0 + 70), tr("SE BUSCA"), font=font(78), fill=(190, 20, 20), anchor="mm")
    d.text((cx, y0 + 145), tr(titulo), font=font(40), fill=(40, 40, 40), anchor="mm")
    for i, (foto, nom, anio) in enumerate(fotos):
        fx = x0 + 50 + (i % cols) * (fw + 40); fy = y0 + 200 + (i // cols) * (fh + 110)
        if nueva == i:
            if p_nueva <= 0: continue
            k = ease_out(p_nueva); fy -= (1 - k) * 160
        ft = foto.resize((fw - 20, fh - 20))
        d.rectangle((fx, fy, fx + fw, fy + fh), fill=(250, 250, 246), outline=(120, 120, 110), width=3)
        img.paste(ft, (int(fx + 10), int(fy + 10)))
        d.text((fx + fw / 2, fy + fh + 34), nom, font=font(38), fill=(20, 20, 24), anchor="mm")
        d.text((fx + fw / 2, fy + fh + 76), str(anio), font=font(32), fill=(110, 30, 30), anchor="mm")
        if resalta == i and p_resalta > 0:
            r = 1.0 + 0.04 * math.sin(t * 8)
            ax, ay = fx + fw / 2, fy + fh / 2 + 30
            d.ellipse((ax - fw * 0.66 * r, ay - fh * 0.66 * r, ax + fw * 0.66 * r, ay + fh * 0.66 * r), outline=(230, 30, 30), width=int(10 * min(1, p_resalta * 2)))
    return img

# ---------- piezas de piscina (Reglas 4): nave cubierta, vaso con agua "transparente", gente tumbada en el fondo ----------
BALDOSA = (178, 184, 182)          # playa de la piscina
AZUL_VASO = (110, 170, 196)        # azulejo del vaso
AGUA = (34, 140, 180)

def transformado(esc, M, dibuja):
    """dibuja(esc_temporal) y mete todas sus piezas en esc transformadas por M (para tumbar, girar o volcar a alguien).
    Si dibuja devuelve una matriz (la cabeza de humano()), devuelve M @ esa matriz."""
    tmp = escena(); r = dibuja(tmp)
    for malla, M2, emite, fondo, sesgo in tmp.objs: esc.add(malla, M @ M2, emite, fondo, sesgo)
    esc.etiquetas += tmp.etiquetas
    return None if r is None else M @ r

def tumbado(esc, x, y, z, yaw=0.0, boca_abajo=False, **kw):
    """humano tumbado boca arriba (o boca abajo) con los pies en (x, y, z) y la cabeza hacia -z girada yaw. kw: los de humano()."""
    a = math.pi / 2 if boca_abajo else -math.pi / 2
    M = cadena(mover(x, y + 0.11, z), rot_y(yaw), rot_x(a))
    p = kw.pop("p", STAND)
    return transformado(esc, M, lambda e: humano(e, p, **kw))

def piscina(esc, x0=-3.5, x1=3.5, z0=-14.0, z1=-2.0, hondo=2.0, luces_on=None, focos=1.0, agua=True, desde_abajo=False,
            nave=(-7.0, 7.0, -18.0, 4.0, 6.0), col_pared=(132, 158, 170), reloj="00:00"):
    """nave de piscina cubierta: vaso x0..x1, z0..z1 (fondo en y=-hondo) con calles pintadas, playa de baldosa alrededor,
    focos subacuáticos (focos 0-1), corcheras, escalerilla, silla de socorrista, ventanales y reloj.
    agua: lámina de agua opaca (render_piscina la vuelve transparente). desde_abajo: la lámina vista desde dentro.
    luces_on: 0-1 por fila de focos del techo (6). Devuelve las luces."""
    X0, X1, Z0, Z1, AL = nave or (-7.0, 7.0, -18.0, 4.0, 6.0)
    def suelo(xa, xb, za, zb):
        esc.add(subdividir(plano(xb - xa, zb - za, BALDOSA), 4), mover((xa + xb) / 2, 0, (za + zb) / 2), fondo=True)
    suelo(X0, x0, Z0, Z1); suelo(x1, X1, Z0, Z1); suelo(x0, x1, z1, Z1); suelo(x0, x1, Z0, z0)
    # vaso
    w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    esc.add(subdividir(plano(w, d, AZUL_VASO), 6), mover(cx, -hondo, cz), fondo=True)
    esc.add(subdividir(pared(w, hondo, AZUL_VASO), 4), mover(cx, -hondo, z0), fondo=True)
    esc.add(subdividir(pared(w, hondo, AZUL_VASO), 4), cadena(mover(cx, -hondo, z1), rot_y(math.pi)), fondo=True)
    esc.add(subdividir(pared(d, hondo, AZUL_VASO), 6), cadena(mover(x0, -hondo, cz), rot_y(math.pi / 2)), fondo=True)
    esc.add(subdividir(pared(d, hondo, AZUL_VASO), 6), cadena(mover(x1, -hondo, cz), rot_y(-math.pi / 2)), fondo=True)
    n_calles = 4; cw = w / n_calles
    for i in range(n_calles):                                                 # líneas oscuras del fondo
        xx = x0 + cw * (i + 0.5)
        _caja_en(esc, xx - 0.12, -hondo, z0 + 1.2, xx + 0.12, -hondo + 0.01, z1 - 1.2, (30, 60, 110))
        for zz in (z0 + 1.2, z1 - 1.2): _caja_en(esc, xx - 0.5, -hondo, zz - 0.12, xx + 0.5, -hondo + 0.01, zz + 0.12, (30, 60, 110))
    for (ax, az, bx, bz) in ((x0 - 0.3, z0 - 0.3, x1 + 0.3, z0), (x0 - 0.3, z1, x1 + 0.3, z1 + 0.3),
                             (x0 - 0.3, z0, x0, z1), (x1, z0, x1 + 0.3, z1)):          # borde blanco del vaso
        _caja_en(esc, ax, 0.0, az, bx, 0.06, bz, (226, 228, 224))
    luces = []
    for k in range(4):                                                        # focos subacuáticos en las paredes largas
        zz = z0 + d * (k + 0.5) / 4
        for xx, s in ((x0, 1), (x1, -1)):
            _caja_en(esc, xx + s * 0.0, -1.0, zz - 0.18, xx + s * 0.03, -0.7, zz + 0.18,
                     tuple(int(lerp(a, b, focos)) for a, b in zip((40, 60, 70), (230, 250, 255))), emite=True)
        if focos > 0.05: luces.append(Luz((cx, -1.1, zz), (120, 220, 255), 6.0, fuerza=0.9 * focos))
    if focos > 0.05: luces.append(Luz((cx, 1.2, cz), (90, 200, 240), 9.0, fuerza=0.45 * focos))   # resplandor del agua
    for i in range(1, n_calles):                                              # corcheras rojas y blancas
        xx = x0 + cw * i
        for k in range(int(d / 0.5)):
            zz = z1 - 0.25 - k * 0.5
            esc.add(caja(0.12, 0.1, 0.4, (220, 40, 40) if (k // 3) % 2 else (236, 236, 230)), mover(xx, -0.1, zz))
    for s in (-0.3, 0.3):                                                     # escalerilla
        _caja_en(esc, x1 - 0.08, -1.3, z1 - 1.0 + s - 0.03, x1 - 0.02, 0.9, z1 - 1.0 + s + 0.03, (200, 204, 210), sesgo=0.1)
        _caja_en(esc, x1 - 0.08, 0.84, z1 - 1.0 + s - 0.03, x1 + 0.35, 0.9, z1 - 1.0 + s + 0.03, (200, 204, 210), sesgo=0.1)
        _caja_en(esc, x1 + 0.3, 0.0, z1 - 1.0 + s - 0.03, x1 + 0.36, 0.9, z1 - 1.0 + s + 0.03, (200, 204, 210), sesgo=0.1)
    for k in range(3): _caja_en(esc, x1 - 0.12, -1.1 + k * 0.35, z1 - 1.3, x1 - 0.04, -1.06 + k * 0.35, z1 - 0.7, (200, 204, 210))
    sx, sz = x1 + 1.6, (z0 + z1) / 2                                          # silla alta de socorrista
    for dx in (-0.3, 0.3):
        for dz in (-0.3, 0.3): _caja_en(esc, sx + dx - 0.03, 0, sz + dz - 0.03, sx + dx + 0.03, 1.6, sz + dz + 0.03, (236, 236, 230))
    _caja_en(esc, sx - 0.36, 1.6, sz - 0.36, sx + 0.36, 1.68, sz + 0.36, (230, 50, 40))
    _caja_en(esc, sx + 0.3, 1.68, sz - 0.36, sx + 0.36, 2.2, sz + 0.36, (230, 50, 40))
    if agua:
        if desde_abajo:
            esc.add(subdividir(plano(w, d, (150, 225, 245)), 8), cadena(mover(cx, -0.12, cz), rot_x(math.pi)), emite=True, fondo=True)
        else:
            col = tuple(int(v * (0.45 + 0.55 * focos)) for v in AGUA)
            esc.add(subdividir(plano(w, d, col), 8), mover(cx, -0.12, cz), emite=True, fondo=True)
    if nave:
        cxn, czn = (X0 + X1) / 2, (Z0 + Z1) / 2
        esc.add(subdividir(pared(X1 - X0, AL, col_pared), 6), mover(cxn, 0, Z0), fondo=True)
        esc.add(subdividir(pared(Z1 - Z0, AL, col_pared), 6), cadena(mover(X0, 0, czn), rot_y(math.pi / 2)), fondo=True)
        esc.add(subdividir(pared(Z1 - Z0, AL, col_pared), 6), cadena(mover(X1, 0, czn), rot_y(-math.pi / 2)), fondo=True)
        esc.add(subdividir(pared(X1 - X0, AL, col_pared), 4), cadena(mover(cxn, 0, Z1), rot_y(math.pi)), fondo=True)
        esc.add(subdividir(plano(X1 - X0, Z1 - Z0, (70, 78, 84)), 6), cadena(mover(cxn, AL, czn), rot_x(math.pi)), fondo=True)
        for xx in (X0 + 0.02, X1 - 0.02):                                     # azulejo bajo y ventanales negros
            _caja_en(esc, xx - 0.01, 0, Z0, xx + 0.01, 1.2, Z1, (70, 120, 150))
            for k in range(5):
                zz = Z0 + 2.0 + k * (Z1 - Z0 - 4) / 4
                _caja_en(esc, xx - 0.015, 2.6, zz - 1.2, xx + 0.015, 5.2, zz + 1.2, (10, 14, 26), emite=True)
        _caja_en(esc, X0, 0, Z0 + 0.01, X1, 1.2, Z0 + 0.03, (70, 120, 150))
        _caja_en(esc, -1.2, 3.6, Z0 + 0.02, 1.2, 4.4, Z0 + 0.06, (20, 20, 22))
        esc.etiquetas.append(((0.0, 4.0, Z0 + 0.08), reloj, 0.5, (255, 60, 40)))
        esc.etiquetas.append(((0.0, 5.1, Z0 + 0.08), "PISCINA MUNICIPAL", 0.42, (230, 230, 220)))
        n = 6
        for k in range(n):
            on = 1.0 if luces_on is None else (luces_on[k] if k < len(luces_on) else 1.0)
            zz = Z1 - 2 - k * (Z1 - Z0 - 4) / (n - 1)
            for xx in (-3.0, 3.0):
                _caja_en(esc, xx - 0.5, AL - 0.08, zz - 0.5, xx + 0.5, AL - 0.02, zz + 0.5, tuple(int(30 + v * on * 0.85) for v in FLUOR), emite=on > 0.05)
            if on > 0.05: luces.append(Luz((0, AL - 0.6, zz), FLUOR, 9.0, fuerza=0.6 * on))
    return luces

def render_piscina(hacer, cam, t=0.0, transp=0.6, ondas=1.0):
    """pinta el agua 'transparente': hacer(agua) -> (esc, luces). Se renderiza con y sin lámina de agua; donde la lámina
    se ve, se mezcla el fondo (ondulado) con la superficie. Devuelve (img, esc_con_agua) para etiquetas()."""
    eA, LA = hacer(False); A = np.asarray(eA.render(cam, LA)).astype(np.float32)
    eB, LB = hacer(True); B = np.asarray(eB.render(cam, LB)).astype(np.float32)
    m = (np.abs(A - B).sum(2) > 6).astype(np.float32)
    from PIL import ImageFilter
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., None] / 255
    filas = np.arange(A.shape[0])
    sh = (np.sin(filas * 0.022 + t * 2.4) * 9 * ondas).astype(int)
    idx = np.clip(np.arange(A.shape[1])[None, :] - sh[:, None], 0, A.shape[1] - 1)
    A2 = A[filas[:, None], idx]
    mezcla = A2 * transp + B * (1 - transp)
    out = A * (1 - m) + mezcla * m
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), eB

def bajo_agua(img, t=0.0, k=1.0, col=(16, 90, 130)):
    """plano visto desde dentro del agua: ondula la imagen, la tiñe de azul y oscurece los bordes"""
    a = np.asarray(img).astype(np.float32)
    filas = np.arange(a.shape[0])
    sh = (np.sin(filas * 0.018 + t * 2.0) * 12 * k).astype(int)
    a = a[filas[:, None], np.clip(np.arange(a.shape[1])[None, :] - sh[:, None], 0, a.shape[1] - 1)]
    a = a * (1 - 0.45 * k) + np.array(col, np.float32) * 0.45 * k * 1.6
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    v = 1 - 0.55 * k * (((xx - a.shape[1] / 2) / a.shape[1]) ** 2 + ((yy - a.shape[0] / 2) / a.shape[0]) ** 2) * 2.2
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))

def ondas_2d(img, cam, centro, t, n=3, f=1.0, col=(230, 250, 255), r_max=1.6):
    """anillos que se abren en la superficie del agua alrededor de centro (x, y, z)"""
    d = ImageDraw.Draw(img)
    q = proyectar(cam, centro)
    if not q or f <= 0: return img
    esc_ = 1 / math.tan(math.radians(cam.fov) / 2) * H / 2 / q[2]
    inclin = max(0.18, abs(cam.ojo[1] - centro[1]) / max(0.1, np.linalg.norm(np.array(cam.ojo) - np.array(centro))))
    for i in range(n):
        ph = ((t * 0.9 + i / n) % 1.0)
        r = r_max * ph * esc_
        a = int(255 * (1 - ph) * f)
        if a < 10: continue
        c = tuple(int(v * a / 255) for v in col)
        d.ellipse((q[0] - r, q[1] - r * inclin, q[0] + r, q[1] + r * inclin), outline=c, width=max(2, int(6 * (1 - ph))))
    return img

def burbujas(img, cam, origen, t, n=14, f=1.0, semilla=3):
    """burbujas que suben desde origen (x, y, z) hasta la superficie (2D)"""
    rng = np.random.default_rng(semilla); d = ImageDraw.Draw(img)
    for i in range(n):
        ph = (t * (0.5 + rng.random() * 0.5) + rng.random()) % 1.0
        p = (origen[0] + rng.normal(0, 0.18) + math.sin(t * 3 + i) * 0.05, origen[1] + ph * 1.6, origen[2] + rng.normal(0, 0.18))
        q = proyectar(cam, p)
        if not q: continue
        r = (0.02 + rng.random() * 0.04) / q[2] * 1500 * f
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), outline=(220, 245, 255), width=max(2, int(r / 4)))
    return img

# ---------- piezas de almacén (Reglas 5): nave logística, estanterías de palés, cinta transportadora, etiqueta de envío ----------
CARTON = (170, 128, 82)
NARANJA_RACK = (214, 110, 30)
AZUL_RACK = (40, 80, 150)
HORMIGON = (112, 112, 108)

def estanteria(esc, x, z0, z1, alto=4.2, niveles=4, fondo=1.0, semilla=1, cajas=True):
    """estantería de palés a lo largo de z (de z0 a z1 < z0), centrada en x: pilares naranjas cada 2,7 m,
    largueros azules por nivel y cajas de cartón de tamaños distintos en cada balda."""
    import random as _r
    r_ = _r.Random(semilla)
    n = max(1, int(round((z0 - z1) / 2.7)))
    paso = (z0 - z1) / n
    for i in range(n + 1):
        zz = z0 - i * paso
        for sx in (-1, 1):
            _caja_en(esc, x + sx * fondo / 2 - 0.05, 0, zz - 0.05, x + sx * fondo / 2 + 0.05, alto, zz + 0.05, NARANJA_RACK)
    for k in range(niveles):
        y = 0.15 + k * (alto - 0.3) / niveles
        for sx in (-1, 1):
            _caja_en(esc, x + sx * fondo / 2 - 0.04, y, z1, x + sx * fondo / 2 + 0.04, y + 0.12, z0, AZUL_RACK)
        if not cajas: continue
        for i in range(n):
            zz = z0 - i * paso - 0.15
            while zz > z0 - (i + 1) * paso + 0.5:
                w = r_.uniform(0.45, 0.9); h = r_.uniform(0.35, (alto - 0.3) / niveles - 0.25)
                if r_.random() < 0.85:
                    c = tuple(int(v * r_.uniform(0.75, 1.05)) for v in CARTON)
                    _caja_en(esc, x - fondo * 0.42, y + 0.12, zz - w, x + fondo * 0.42, y + 0.12 + h, zz, c)
                zz -= w + r_.uniform(0.05, 0.2)

def cinta(esc, x, z0, z1, y=0.8, ancho=0.9, t=0.0, vel=0.6):
    """cinta transportadora a lo largo de z (de z0 a z1 < z0), banda en y. Las marcas de la banda avanzan hacia +z con t*vel."""
    _caja_en(esc, x - ancho / 2 - 0.06, y - 0.22, z1, x - ancho / 2, y + 0.06, z0, (150, 150, 146))
    _caja_en(esc, x + ancho / 2, y - 0.22, z1, x + ancho / 2 + 0.06, y + 0.06, z0, (150, 150, 146))
    _caja_en(esc, x - ancho / 2 - 0.065, y + 0.02, z1, x - ancho / 2 - 0.055, y + 0.06, z0, (226, 190, 40), sesgo=0.1)
    _caja_en(esc, x + ancho / 2 + 0.055, y + 0.02, z1, x + ancho / 2 + 0.065, y + 0.06, z0, (226, 190, 40), sesgo=0.1)
    _caja_en(esc, x - ancho / 2, y - 0.05, z1, x + ancho / 2, y, z0, (40, 42, 44))
    off = (t * vel) % 0.6
    zz = z1 + off
    while zz < z0 - 0.05:
        _caja_en(esc, x - ancho / 2 + 0.02, y, zz, x + ancho / 2 - 0.02, y + 0.004, zz + 0.04, (66, 68, 70), sesgo=0.05)
        zz += 0.6
    k = 0
    while z0 - k * 2.0 > z1:
        zz = z0 - 0.3 - k * 2.0
        for sx in (-1, 1): _caja_en(esc, x + sx * (ancho / 2 - 0.02) - 0.04, 0, zz - 0.04, x + sx * (ancho / 2 - 0.02) + 0.04, y - 0.22, zz + 0.04, (90, 90, 92))
        k += 1

def caja_envio(esc, x, y, z, s=1.0, abierta=0.0, yaw=0.0, vibra=0.0, t=0.0, etiqueta=None, vacio=False):
    """caja de reparto grande (caja_carton escalada s). vibra (0-1): tiembla como si algo se moviera dentro.
    etiqueta: texto 3D sobre la tapa. vacio: al abrirla, dentro solo hay negro (no tiene fondo)."""
    dx = 0.012 * vibra * math.sin(t * 47); dz = 0.01 * vibra * math.sin(t * 31 + 1)
    M = cadena(mover(x + dx, y, z + dz), rot_y(yaw), rot_z(0.02 * vibra * math.sin(t * 23)), escala(s))
    transformado(esc, M, lambda e: caja_carton(e, 0, 0, 0, abierta=abierta, dentro=None))
    if vacio and abierta > 0.1:
        esc.add(caja(0.53 * s, 0.01, 0.4 * s, (0, 0, 0)), cadena(mover(x + dx, y + 0.36 * s, z + dz), rot_y(yaw)), emite=True, sesgo=0.45)
    if abierta < 0.2:
        esc.add(caja(0.56 * s, 0.006, 0.07 * s, (196, 170, 120)), cadena(mover(x + dx, y + 0.385 * s, z + dz), rot_y(yaw)), sesgo=0.95)   # cinta adhesiva
        if etiqueta: esc.etiquetas.append(((x + dx - 0.12 * s, y + 0.42 * s, z + dz + 0.05 * s), etiqueta, 0.05 * s, (20, 20, 20)))

def nave_almacen(esc, luces_on=None, largo=26.0, rotulo="BLACK FRIDAY", reloj="03:10"):
    """nave logística de noche: suelo de hormigón con líneas amarillas, techo alto con campanas de luz, estanterías
    de palés a x=±3,2 y ±7, cinta transportadora por el centro (x=0, añádela con cinta()), pancarta y reloj al fondo.
    Va de z=4 a z=-largo. Devuelve las luces."""
    habitacion(esc, -9, 9, -largo, 4, 7.0, (88, 92, 96), HORMIGON, (46, 48, 52), sin=('s',), div=8)
    for lx in (-1.7, 1.7): _caja_en(esc, lx - 0.06, 0, -largo, lx + 0.06, 0.012, 4, (210, 180, 40), sesgo=0.05)
    for sx, sem in ((-3.2, 2), (3.2, 3), (-7.0, 4), (7.0, 5)):
        estanteria(esc, sx, 2.0, -largo + 2.0, alto=4.6 if abs(sx) < 5 else 5.4, semilla=sem)
    esc.etiquetas.append(((0, 5.2, -largo + 0.1), rotulo, 0.9, (255, 220, 60)))
    _caja_en(esc, -4.2, 4.6, -largo + 0.02, 4.2, 5.8, -largo + 0.06, (170, 24, 30))
    if reloj:
        _caja_en(esc, 5.2, 4.7, -largo + 0.02, 7.2, 5.5, -largo + 0.08, (20, 20, 22))
        esc.etiquetas.append(((6.2, 5.1, -largo + 0.1), reloj, 0.5, (255, 60, 40)))
    luces = []; n = int(largo // 5)
    for k in range(n):
        on = 1.0 if luces_on is None else (luces_on[k] if k < len(luces_on) else 1.0)
        z = 1.0 - 5 * k
        for lx in (-2.0, 2.0):
            esc.add(prisma(0.1, 0.4, 0.35, (60, 62, 66), n=6), mover(lx, 5.9, z))
            esc.add(caja(0.5, 0.02, 0.5, tuple(int(40 + v * on * 0.8) for v in (255, 226, 170))), mover(lx, 5.88, z), emite=on > 0.05)
        if on > 0.05: luces.append(Luz((0, 5.4, z), (255, 226, 170), 9.0, fuerza=0.75 * on))
    return luces

def etiqueta_envio(img, nombre, lineas, cy=820, p_resalta=0.0, t=0.0, remite="REMITE: —", escala=1.0, rot=-3):
    """etiqueta de envío en primer plano (2D): logo, código de barras, destinatario en grande y dirección.
    p_resalta (0-1): rodea el nombre con un círculo rojo."""
    s = lambda v: int(v * escala)
    w, h = s(900), s(1000)
    hoja = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(hoja)
    d.rectangle((26, 30, w + 26, h + 30), fill=(10, 8, 6, 200))
    d.rectangle((0, 0, w, h), fill=(240, 238, 230), outline=(60, 60, 60), width=6)
    d.rectangle((0, 0, w, s(130)), fill=(30, 30, 34))
    d.text((s(40), s(65)), tr("ENVÍO URGENTE"), font=font(s(60)), fill=(255, 220, 60), anchor="lm")
    d.text((w - s(40), s(65)), "24H", font=font(s(60)), fill=(255, 255, 255), anchor="rm")
    import random as _r
    r_ = _r.Random(11); xx = s(50)
    while xx < w - s(50):                                    # código de barras
        bw = r_.choice((4, 6, 10, 14)) * escala
        d.rectangle((xx, s(170), xx + bw, s(330)), fill=(10, 10, 10)); xx += bw + r_.choice((4, 6, 10)) * escala
    d.text((s(50), s(380)), remite, font=font(s(36)), fill=(110, 110, 110), anchor="lm")
    d.line((s(40), s(420), w - s(40), s(420)), fill=(60, 60, 60), width=4)
    d.text((s(50), s(475)), tr("DESTINATARIO:"), font=font(s(40)), fill=(80, 80, 80), anchor="lm")
    d.text((s(50), s(570)), nombre, font=font(s(84)), fill=(10, 10, 10), anchor="lm")
    for i, ln in enumerate(lineas):
        d.text((s(50), s(680) + i * s(80)), ln, font=font(s(58)), fill=(20, 20, 20), anchor="lm")
    if p_resalta > 0:
        tw = d.textlength(nombre, font=font(s(84)))
        d.ellipse((s(20), s(500), s(80) + tw, s(640)), outline=(220, 30, 30), width=max(2, int(12 * min(1, p_resalta))))
    hoja = hoja.rotate(rot + 0.6 * math.sin(t * 1.3), expand=True, resample=Image.BICUBIC)
    img.paste(hoja, (int(W / 2 - hoja.width / 2), int(cy - hoja.height / 2)), hoja)
    return img


# =====================================================================================================
# ---------- LEYENDAS (desde el 3/12/2026): exteriores de noche, criaturas del folclore y banderas ----------
# Coordenadas: camino de tierra a lo largo de z en x=0 (de z=+12 a z=-110); el llano alrededor.
#     esc = noche_llano(); L = llano(esc, luna_pos=(7, 17, -56))
#     criatura_silbon(esc, x, z, yaw, t=t); llanero(esc, pose, x, z, yaw)
#     img = esc.render(cam, L + [linterna_luz(...)]); img = rotulo_leyenda(aclarar(img), "EL SILBÓN", ("VE", "CO"))
# =====================================================================================================
CIELO_NOCHE = (26, 32, 54)
PASTO = (46, 58, 38)
TIERRA = (88, 74, 54)
SILUETA = (16, 20, 18)

def noche_llano(niebla=(CIELO_NOCHE, 9.0, 55.0), amb=0.16):
    return escena(niebla=niebla, amb=amb)

def luna(esc, x, y, z, r=3.0, col=(240, 236, 210), halo=True):
    """luna llena sin niebla (emite="cielo"), con halo y unas estrellas alrededor"""
    esc.add(esfera(r, col, 2), mover(x, y, z), emite="cielo")
    if halo:
        for k, (f, c) in enumerate(((1.9, (40, 48, 76)), (1.4, (66, 72, 98)))):
            esc.add(esfera(r * f, c, 1), mover(x, y, z), emite="cielo", sesgo=-(30 - 10 * k))

def estrellas(esc, centro, n=40, radio=60.0, semilla=4):
    import random as _r
    rr = _r.Random(semilla); cx, cy, cz = centro
    for _ in range(n):
        a = rr.uniform(-1.3, 1.3); h = rr.uniform(0.12, 0.9)
        p = (cx + math.sin(a) * radio, cy + h * radio * 0.6, cz - math.cos(a) * radio * 0.3)
        s = rr.uniform(0.12, 0.28)
        esc.add(caja(s, s, s, (200, 204, 220)), mover(*p), emite="cielo")

def palma(esc, x, z, alto=7.0, semilla=0, col=SILUETA):
    """palma de moriche en silueta: tronco y penacho de hojas caídas"""
    inc = 0.06 * math.sin(semilla * 2.1)
    M = cadena(mover(x, 0, z), rot_z(inc))
    esc.add(prisma(0.16, 0.22, alto, col, n=5), cadena(M, mover(0, alto, 0)))
    for k in range(9):
        a = 2 * math.pi * k / 9 + semilla
        cae = 0.45 + 0.35 * ((k * 7 + semilla) % 3) / 2
        esc.add(caja(0.32, 0.04, 2.2, col), cadena(M, mover(0, alto + 0.1, 0), rot_y(a), rot_x(cae), mover(0, 0, 1.05)), sesgo=0.2)

def mata(esc, x, z, r=0.6, col=(28, 36, 26)):
    esc.add(esfera(r, col, 1), cadena(mover(x, r * 0.45, z), escala(1.3, 0.7, 1.1)))

def cerca(esc, x, z0, z1, paso=2.5, col=(60, 50, 38)):
    """postes de madera con dos alambres a lo largo de z"""
    z = z0
    while z >= z1:
        _caja_en(esc, x - 0.06, 0, z - 0.06, x + 0.06, 1.2, z + 0.06, col); z -= paso
    for y in (0.6, 1.0):
        n = max(1, int((z0 - z1) / 6))
        for i in range(n):
            za, zb = z0 - (z0 - z1) * i / n, z0 - (z0 - z1) * (i + 1) / n
            _caja_en(esc, x - 0.012, y - 0.012, zb, x + 0.012, y + 0.012, za, (90, 90, 86))

def llano(esc, luna_pos=(7.0, 17.0, -56.0), luna_r=3.0, camino=True, palmas=True, con_cerca=True, semilla=1):
    """los llanos de noche: pasto, camino de tierra, palmas en el horizonte, cerca y luna. Devuelve las luces (luz de luna)."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(160, 160, PASTO), 32), mover(0, 0, -40), fondo=True)
    if camino:
        for i in range(60):                       # el camino en tramos (se ordena bien con el pasto)
            z = 12 - i * 2.0
            esc.add(plano(2.6 + 0.25 * math.sin(i * 1.3), 2.02, TIERRA), mover(0.15 * math.sin(i * 0.4), 0.01, z - 1.0), fondo=True, sesgo=6.0)
    if palmas:
        for k in range(14):
            lado = -1 if k % 2 else 1
            palma(esc, lado * rr.uniform(9, 30), rr.uniform(-80, -14), alto=rr.uniform(6, 9), semilla=k)
    for k in range(18):
        lado = -1 if k % 2 else 1
        mata(esc, lado * rr.uniform(2.5, 14), rr.uniform(-40, 8), r=rr.uniform(0.3, 0.8))
    if con_cerca: cerca(esc, -2.3, 10.0, -40.0)
    if luna_pos:
        luna(esc, *luna_pos, r=luna_r); estrellas(esc, luna_pos, semilla=semilla)
        lp_ = np.array(luna_pos, float)
        return [Luz(tuple(lp_ * 0.5), (150, 170, 230), 90.0, fuerza=0.75)]
    return [Luz((0, 40, -20), (150, 170, 230), 90.0, fuerza=0.6)]

def criatura_silbon(esc, x, z, yaw=0.0, alto=3.3, t=0.0, saco=True, ojos=1.0, inclina=0.0, brazo=0.0, paso=0.0, emite_sil=False):
    """El Silbón: altísimo y flaco, sombrero de ala ancha, harapos y el saco de huesos al hombro.
    inclina: se encorva hacia delante (0-1). brazo: el brazo libre se alarga hacia delante (0-1). paso: fase de caminar."""
    u = alto / 3.3
    ROPA, PIEL, SOMB = (20, 19, 18), (62, 62, 58), (24, 21, 18)
    base = cadena(mover(x, 0, z), rot_y(yaw))
    cad = 1.75 * u
    sw = math.sin(paso * 2 * math.pi) * 0.35
    for lado, fase in ((-1, 1), (1, -1)):                                     # piernas largas
        P = cadena(base, mover(lado * 0.13 * u, cad, 0), rot_x(-fase * sw))
        esc.add(prisma(0.075 * u, 0.05 * u, cad, ROPA, n=5), P, emite=emite_sil)
        esc.add(caja(0.12 * u, 0.06 * u, 0.3 * u, (20, 18, 16)), cadena(P, mover(0, -cad + 0.03, 0.08 * u)), emite=emite_sil)
    T_ = cadena(base, mover(0, cad, 0), rot_x(0.25 + 0.6 * inclina))       # torso encorvado
    esc.add(caja(0.42 * u, 0.95 * u, 0.22 * u, ROPA, base=True), T_, emite=emite_sil)
    for k in range(5):                                                       # harapos que cuelgan del torso
        h = (0.25 + 0.12 * (k % 2)) * u
        esc.add(caja(0.07 * u, h, 0.02 * u, (24, 22, 20)), cadena(T_, mover((-0.18 + 0.09 * k) * u, -h / 2 + 0.02, 0.115 * u), rot_x(0.15 * math.sin(t * 3 + k))), emite=emite_sil)
    C = cadena(T_, mover(0, 0.95 * u, 0), rot_x(-0.3 - 0.3 * inclina))     # cuello y cabeza (mira al frente)
    esc.add(prisma(0.05 * u, 0.05 * u, 0.14 * u, PIEL, n=4), cadena(C, mover(0, 0.14 * u, 0)), emite=emite_sil)
    H_ = cadena(C, mover(0, 0.27 * u, 0))
    esc.add(esfera(0.15 * u, PIEL, 1), cadena(H_, escala(0.85, 1.15, 0.9)), emite=emite_sil)
    if ojos > 0:                                                             # dos puntos pálidos bajo el ala
        for dx in (-1, 1):
            esc.add(caja(0.055 * u, 0.03 * u, 0.02 * u, tuple(int(v * ojos) for v in (250, 246, 215))), cadena(H_, mover(dx * 0.058 * u, 0.0, 0.135 * u)), emite=True, sesgo=0.3)
    esc.add(prisma(0.55 * u, 0.55 * u, 0.04 * u, SOMB, n=12), cadena(H_, mover(0, 0.11 * u, 0)), emite=emite_sil, sesgo=0.15)   # ala
    esc.add(prisma(0.17 * u, 0.2 * u, 0.24 * u, SOMB, n=8), cadena(H_, mover(0, 0.34 * u, 0)), emite=emite_sil, sesgo=0.2)      # copa
    S_ = cadena(T_, mover(0, 0.88 * u, 0))
    for lado in (-1, 1):                                                     # brazos larguísimos hasta las rodillas
        sube = lado == -1 and saco
        if sube: ang = (2.75, 0.0)                                           # brazo izquierdo: agarra el saco por encima del hombro
        elif lado == 1: ang = (0.1 - 1.25 * brazo + 0.08 * math.sin(t * 2), 0.0 - 0.4 * brazo)
        else: ang = (0.1 + 0.06 * math.sin(t * 2 + 1), 0.0)
        A = cadena(S_, mover(lado * 0.25 * u, 0, 0), rot_x(-ang[0]), rot_z(lado * 0.08))
        la = 0.75 * u
        esc.add(prisma(0.05 * u, 0.04 * u, la, ROPA, n=5), A, emite=emite_sil)
        B = cadena(A, mover(0, -la, 0), rot_x(-ang[1] - (-2.3 if sube else 0.15)))
        esc.add(prisma(0.04 * u, 0.03 * u, la * (1.0 + 0.3 * brazo * (lado == 1)), PIEL, n=4), B, emite=emite_sil)
        mano = cadena(B, mover(0, -la * (1.0 + 0.3 * brazo * (lado == 1)), 0))
        for f in range(3):                                                   # dedos largos
            esc.add(prisma(0.012 * u, 0.008 * u, 0.2 * u, PIEL, n=3), cadena(mano, rot_z((f - 1) * 0.25)), emite=emite_sil)
    if saco:                                                                 # saco de huesos a la espalda, sobre el hombro izquierdo
        esc.add(esfera(0.5 * u, (92, 76, 54), 1), cadena(T_, mover(-0.42 * u, 0.85 * u, -0.42 * u), rot_z(0.5), escala(0.85, 1.2, 0.8)), emite=emite_sil, sesgo=-0.1)
        esc.add(prisma(0.07 * u, 0.11 * u, 0.24 * u, (84, 70, 50), n=5), cadena(T_, mover(-0.62 * u, 1.45 * u, -0.35 * u), rot_z(0.7)), emite=emite_sil)
    return H_

def saco_huesos(esc, x, z, t=0.0, abierto=0.0, temblor=0.0):
    """el saco en el suelo; abierto: asoman huesos (cajitas blanquecinas)"""
    j = 0.03 * temblor * math.sin(t * 40)
    esc.add(esfera(0.42, (112, 92, 64), 1), cadena(mover(x + j, 0.36, z), escala(1.0, 0.85, 0.9)))
    esc.add(prisma(0.08, 0.14, 0.22, (100, 82, 56), n=5), mover(x + j, 0.92, z))
    for k in range(int(5 * abierto)):
        a = k * 1.3
        esc.add(caja(0.05, 0.05, 0.42, (214, 206, 182)), cadena(mover(x + 0.12 * math.cos(a), 0.78, z + 0.1 * math.sin(a)), rot_y(a), rot_x(0.7)), sesgo=0.3)

def sombrero_llanero(col=(150, 120, 80)):
    """extra_cabeza para humano(): sombrero de ala ancha"""
    def f(e, cab, u):
        e.add(prisma(u(42), u(42), u(3), col, n=10), cadena(cab, mover(0, u(14), 0)), sesgo=0.1)
        e.add(prisma(u(17), u(19), u(16), col, n=8), cadena(cab, mover(0, u(30), 0)), sesgo=0.15)
    return f

def llanero(esc, p, x, z, yaw=0.0, cara="neutral", camisa=(196, 186, 160), pantalon=(74, 64, 52), sombrero=True, farol=1.0):
    """arriero de los llanos con sombrero y un farol en la mano derecha. Devuelve (cabeza, luz del farol o None)"""
    cab = humano(esc, p, x=x, z=z, yaw=yaw, ropa=camisa, piel=(176, 128, 92), pantalon=pantalon, cara=cara, pelo=(30, 24, 20),
                 extra_cabeza=sombrero_llanero() if sombrero else None)
    if farol is None: return cab, None
    s = 1.75 / 3.06; u = lambda v: v / 100 * s
    # mano derecha aproximada (brazo "a2"): lado +x del cuerpo, a la altura de la cadera
    a = math.radians(p.get("a2u", 0))
    hx, hy, hz = u(26), 0.98 - 0.5 * (1 - math.cos(a)) * 0.6, 0.55 * math.sin(a) * 0.6
    px = x + hx * math.cos(yaw) + hz * math.sin(yaw); pz = z - hx * math.sin(yaw) + hz * math.cos(yaw)
    esc.add(caja(0.1, 0.16, 0.1, (40, 36, 30)), mover(px, hy - 0.12, pz))
    esc.add(caja(0.075, 0.1, 0.075, tuple(int(v * max(0.15, farol)) for v in (255, 214, 130))), mover(px, hy - 0.12, pz), emite=True, sesgo=0.05)
    luz = Luz((px, hy, pz), (255, 196, 120), 7.0, fuerza=0.95 * farol) if farol > 0.05 else None
    return cab, luz

# ---------- banderas (2D) ----------
BANDERAS = {   # franjas: ("h"|"v", [colores], [pesos]); escudo: color de un círculo central opcional
    "VE": ("h", [(255, 204, 0), (0, 36, 125), (207, 20, 43)], [1, 1, 1]),
    "CO": ("h", [(252, 209, 22), (0, 56, 147), (206, 17, 38)], [2, 1, 1]),
    "MX": ("v", [(0, 104, 71), (255, 255, 255), (206, 17, 38)], [1, 1, 1]),
    "AR": ("h", [(116, 172, 223), (255, 255, 255), (116, 172, 223)], [1, 1, 1]),
    "PE": ("v", [(217, 16, 35), (255, 255, 255), (217, 16, 35)], [1, 1, 1]),
    "ES": ("h", [(170, 21, 27), (241, 191, 0), (170, 21, 27)], [1, 2, 1]),
    "CL": ("h", [(255, 255, 255), (213, 43, 30)], [1, 1]),
    "EC": ("h", [(255, 209, 0), (3, 78, 162), (237, 28, 36)], [2, 1, 1]),
    "PY": ("h", [(213, 43, 30), (255, 255, 255), (0, 56, 168)], [1, 1, 1]),
    "GT": ("v", [(73, 151, 208), (255, 255, 255), (73, 151, 208)], [1, 1, 1]),
    "SV": ("h", [(0, 71, 171), (255, 255, 255), (0, 71, 171)], [1, 1, 1]),
    "HN": ("h", [(0, 115, 207), (255, 255, 255), (0, 115, 207)], [1, 1, 1]),
    "NI": ("h", [(0, 103, 198), (255, 255, 255), (0, 103, 198)], [1, 1, 1]),
}
ESCUDO = {"MX": (140, 100, 50), "AR": (246, 180, 14), "PE": (190, 150, 90), "GT": (120, 160, 90), "SV": (200, 170, 60),
          "NI": (60, 150, 200)}

def bandera(img, pais, x, y, w, ondea=0.0, t=0.0):
    """bandera de franjas sencillas con el borde negro; (x, y) = esquina superior izquierda. Devuelve el alto."""
    h = int(w * 2 / 3)
    from PIL import Image as _I
    fl = _I.new("RGB", (w, h)); d = ImageDraw.Draw(fl)
    ori, cols, pesos = BANDERAS[pais]
    tot = sum(pesos); acc = 0
    for c, p_ in zip(cols, pesos):
        if ori == "h": d.rectangle((0, int(acc / tot * h), w, int((acc + p_) / tot * h)), fill=c)
        else: d.rectangle((int(acc / tot * w), 0, int((acc + p_) / tot * w), h), fill=c)
        acc += p_
    if pais == "VE":                                    # arco de 8 estrellas blancas
        for k in range(8):
            a = math.pi * (0.18 + 0.64 * k / 7)
            sx, sy, r = w / 2 - math.cos(a) * w * 0.17, h * 0.62 - math.sin(a) * h * 0.2, max(2, w // 45)
            d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 255, 255))
    if pais == "CL":
        d.rectangle((0, 0, h // 2, h // 2), fill=(0, 57, 166)); r = h // 9
        d.ellipse((h // 4 - r, h // 4 - r, h // 4 + r, h // 4 + r), fill=(255, 255, 255))
    if pais in ESCUDO:
        r = h // 7; d.ellipse((w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r), fill=ESCUDO[pais])
    if ondea:                                           # ondulación vertical suave
        import numpy as _np
        a = _np.asarray(fl).copy(); out = _np.zeros_like(a)
        for i in range(w):
            dy = int(ondea * h * 0.06 * math.sin(i / w * 2 * math.pi + t * 4))
            out[:, i] = _np.roll(a[:, i], dy, axis=0)
        fl = _I.fromarray(out)
    img.paste(fl, (int(x), int(y)))
    ImageDraw.Draw(img).rectangle((x - 3, y - 3, x + w + 3, y + h + 3), outline=(0, 0, 0), width=6)
    return h

def banderas(img, paises, cx, y, w=150, sep=26, t=0.0):
    """varias banderas en fila centradas en cx"""
    tot = len(paises) * w + (len(paises) - 1) * sep
    for i, p in enumerate(paises): bandera(img, p, cx - tot / 2 + i * (w + sep), y, w, ondea=1.0, t=t + i)
    return int(w * 2 / 3)

def rotulo_leyenda(img, nombre, paises, p=1.0, y=330, t=0.0, sub="LA LEYENDA DE", regla=None):
    """'LA LEYENDA DE' + NOMBRE en grande + banderas debajo (zona alta: lejos de los subtítulos).
    regla: la regla en 2-5 palabras, en amarillo debajo de las banderas (aprendizaje del 1/12/2026)"""
    if p <= 0: return img
    d = ImageDraw.Draw(img)
    s = 0.6 + 0.4 * min(1.0, p)
    d.text((W / 2, y - 105 * s), tr(sub), font=font(int(58 * s)), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    fs = 150
    while fs > 70 and d.textlength(tr(nombre), font=font(int(fs * s))) > W - 90: fs -= 4
    d.text((W / 2, y + 10 * s), tr(nombre), font=font(int(fs * s)), fill=(235, 36, 36), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    hb = banderas(img, paises, W / 2, y + 100 * s, w=int(150 * s), t=t)
    if regla:
        fs = 76
        while fs > 44 and d.textlength(tr(regla), font=font(int(fs * s))) > W - 80: fs -= 2
        d.text((W / 2, y + 100 * s + hb + 62 * s), tr(regla), font=font(int(fs * s)), fill=(255, 214, 0), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    return img

def tarjeta_leyenda(img, nombre, paises, t, pregunta=("¿EN TU PAÍS", "CÓMO LA CUENTAN?"), cta="COMENTA DE DÓNDE ERES"):
    """escena final: nombre + banderas + pregunta para comentar + SÍGUEME PARA MÁS"""
    import numpy as _np
    a = _np.asarray(img).astype(_np.float32) * 0.55
    img = Image.fromarray(a.astype(_np.uint8)); d = ImageDraw.Draw(img)
    p = ease_back(seg(t, 0.0, 0.35))
    img = rotulo_leyenda(img, nombre, paises, p=p, y=360, t=t); d = ImageDraw.Draw(img)
    q = ease_back(seg(t, 0.4, 0.75))
    if q > 0:
        for i, ln in enumerate(pregunta):
            d.text((W / 2, 820 + i * 112), tr(ln), font=font(int(96 * q) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    c = ease_back(seg(t, 0.9, 1.2)) * (1 + 0.04 * math.sin(t * 9))
    if c > 0:
        fs = 74
        while d.textlength(tr(cta) + " ↓", font=font(int(fs * c) + 1)) > W - 100 and fs > 40: fs -= 2
        d.text((W / 2, 1100), tr(cta) + " ↓", font=font(int(fs * c) + 1), fill=(255, 214, 0), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    b = ease_back(seg(t, 1.3, 1.6))
    if b > 0:
        hw, hh = 330 * b, 66 * b
        d.rounded_rectangle((W / 2 - hw, 1330 - hh, W / 2 + hw, 1330 + hh), 34, fill=(230, 30, 50), outline=(255, 255, 255), width=5)
        d.text((W / 2, 1330), tr("SÍGUEME PARA MÁS"), font=font(int(58 * b) + 1), fill=(255, 255, 255), anchor="mm")
    return img

def notas(img, pts, t, p=1.0, col=(230, 236, 255), tam=1.0):
    """notas musicales 2D (el silbido): pts = [(x, y), …] en píxeles; flotan y tiemblan"""
    if p <= 0: return img
    d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(pts):
        k = seg(p, i * 0.15, i * 0.15 + 0.4)
        if k <= 0: continue
        s = 46 * tam * ease_back(k); yy = y - 30 * math.sin(t * 2 + i) * tam; xx = x + 8 * math.sin(t * 5 + i * 2) * tam
        c = tuple(int(v * min(1, k * 1.5)) for v in col)
        d.ellipse((xx - s * 0.6, yy - s * 0.42, xx + s * 0.6, yy + s * 0.42), fill=c, outline=(0, 0, 0), width=max(2, int(5 * tam)))
        d.line((xx + s * 0.52, yy, xx + s * 0.52, yy - s * 2.1), fill=(0, 0, 0), width=max(3, int(12 * tam)))
        d.line((xx + s * 0.52, yy, xx + s * 0.52, yy - s * 2.1), fill=c, width=max(2, int(6 * tam)))
        d.line((xx + s * 0.52, yy - s * 2.1, xx + s * 1.2, yy - s * 1.6), fill=c, width=max(2, int(7 * tam)))
    return img


# =====================================================================================================
# ---------- LEYENDAS 2 (La Pascualita): calle colonial de noche, tienda de vestidos de novia, maniquí, velador ----------
# Coordenadas: fachada de la tienda en z=0 (mira a +z); escaparate x=-3.2..0.2, y=0.7..3.1, fondo en z=-1.8;
# puerta x=1.0..2.4; banqueta (acera) z=0..3, calle z>3. Maniquí en el escaparate: (ESCAPARATE_X, 0.7, -0.8).
#     esc = escena(niebla=((22, 20, 30), 8, 40), amb=0.14); L = tienda_novias(esc, luz=1.0)
#     criatura_pascualita(esc, *POS_PASCUALITA, mira=0.5, t=t); velador(esc, pose, x, z, yaw)
# =====================================================================================================
CANTERA = (150, 118, 100)
ESCAPARATE_X = -1.5
POS_PASCUALITA = (ESCAPARATE_X, 0.7, -0.8)          # (x, y del suelo del escaparate, z)

def segmento(esc, p0, p1, r0, r1, col, n=5, emite=False, sesgo=0.0):
    """tronco de cono de p0 a p1 (para brazos y piernas colocados por puntos)"""
    p0 = np.array(p0, float); p1 = np.array(p1, float); dv = p1 - p0; h = float(np.linalg.norm(dv))
    if h < 1e-6: return
    ey = -dv / h
    aux = np.array([0, 0, 1.0]) if abs(ey[2]) < 0.9 else np.array([1.0, 0, 0])
    ex = np.cross(ey, aux); ex /= np.linalg.norm(ex); ez = np.cross(ex, ey)
    M = np.eye(4); M[:3, 0] = ex; M[:3, 1] = ey; M[:3, 2] = ez; M[:3, 3] = p0
    esc.add(prisma(r0, r1, h, col, n=n), M, emite=emite, sesgo=sesgo)

def tienda_novias(esc, luz=1.0, rotulo="VESTIDOS DE NOVIA", farola_on=1.0, dia=0.0, parpadeo=1.0):
    """calle colonial de noche con la tienda de vestidos de novia y su escaparate iluminado.
    luz: luz del escaparate (0-1). dia: 0 noche, 1 amanecer. Devuelve las luces."""
    # calle y banqueta
    esc.add(subdividir(plano(60, 30, (44, 44, 50)), 12), mover(0, 0, 16), fondo=True)
    _caja_en(esc, -30, 0, 0, 30, 0.15, 3.0, (96, 92, 90))
    _caja_en(esc, -30, 0.0, 2.95, 30, 0.16, 3.1, (120, 116, 110), sesgo=0.1)
    # fachada de cantera con el hueco del escaparate y la puerta
    _caja_en(esc, -6, 0, -0.3, -3.2, 5.2, 0, CANTERA)
    _caja_en(esc, 0.2, 0, -0.3, 6, 5.2, 0, CANTERA)
    _caja_en(esc, -3.2, 0, -0.3, 0.2, 0.7, 0, CANTERA)
    _caja_en(esc, -3.2, 3.1, -0.3, 0.2, 5.2, 0, CANTERA)
    for x0, x1 in ((-3.45, -3.2), (0.2, 0.45)): _caja_en(esc, x0, 0.6, -0.3, x1, 3.25, 0.12, (120, 92, 78), sesgo=0.2)   # jambas
    _caja_en(esc, -3.45, 3.1, -0.3, 0.45, 3.3, 0.14, (120, 92, 78), sesgo=0.2)
    _caja_en(esc, -3.45, 0.55, -0.3, 0.45, 0.72, 0.16, (120, 92, 78), sesgo=0.2)
    # vecinos: otras fachadas de colores apagados
    for x0, x1, c, h in ((-16, -6, (120, 104, 70), 4.4), (6, 16, (78, 96, 104), 4.8)):
        _caja_en(esc, x0, 0, -0.35, x1, h, -0.05, c)
        for wx in np.arange(x0 + 1.5, x1 - 1, 3.0):
            _caja_en(esc, wx, 1.2, -0.04, wx + 1.0, 2.8, 0.0, (20, 20, 26))
    # puerta de madera con reja
    _caja_en(esc, 1.0, 0, -0.12, 2.4, 2.7, 0.02, (58, 38, 26), sesgo=0.3)
    for k in range(5): _caja_en(esc, 1.1 + k * 0.3, 1.5, 0.02, 1.14 + k * 0.3, 2.5, 0.05, (30, 30, 30), sesgo=0.5)
    _caja_en(esc, 2.15, 1.1, 0.02, 2.3, 1.3, 0.08, (160, 140, 60), sesgo=0.6)                                   # candado
    # rótulo sobre el escaparate
    _caja_en(esc, -4.2, 3.6, 0.0, 3.4, 4.4, 0.16, (28, 54, 46), sesgo=0.2)
    esc.etiquetas.append(((-0.4, 4.0, 0.2), rotulo, 0.42, (214, 180, 90)))
    # el escaparate por dentro: tarima, cortina roja, techo y foco
    li = luz * (0.85 + 0.15 * parpadeo)
    lcol = lambda c: tuple(int(v * (0.25 + 0.75 * li)) for v in c)
    _caja_en(esc, -3.2, 0, -1.8, 0.2, 0.7, -0.3, lcol((120, 100, 96)))
    _caja_en(esc, -3.2, 0.69, -1.8, 0.2, 0.71, -0.3, lcol((176, 150, 140)), sesgo=0.1)
    for k in range(9):                                                                     # cortina con pliegues
        _caja_en(esc, -3.2 + k * 0.38, 0.7, -1.82 + 0.06 * (k % 2), -2.82 + k * 0.38, 3.1, -1.74 + 0.06 * (k % 2), lcol((104 + 14 * (k % 2), 22, 34)))
    _caja_en(esc, -3.2, 0.7, -1.8, -3.15, 3.1, -0.3, lcol((110, 30, 40)))
    _caja_en(esc, 0.15, 0.7, -1.8, 0.2, 3.1, -0.3, lcol((110, 30, 40)))
    _caja_en(esc, -3.2, 3.05, -1.8, 0.2, 3.1, -0.3, lcol((60, 40, 40)))
    _caja_en(esc, -2.6, 3.0, -0.6, -0.4, 3.05, -0.45, tuple(int(v * li) for v in (255, 236, 190)), emite=li > 0.05)
    # farola de hierro (luz de sodio) a la derecha
    _caja_en(esc, 4.4, 0.15, 2.5, 4.55, 4.2, 2.65, (30, 30, 30))
    _caja_en(esc, 4.25, 4.2, 2.35, 4.7, 4.7, 2.8, tuple(int(v * (0.3 + 0.7 * farola_on)) for v in (255, 186, 100)), emite=True)
    L_ = []
    if li > 0.02: L_.append(Luz((-1.5, 2.8, -0.2), (235, 226, 180), 4.5, fuerza=0.65 * li))
    if farola_on > 0: L_.append(Luz((4.5, 4.4, 2.6), (255, 170, 90), 9.0, fuerza=0.55 * farola_on))
    if dia > 0: L_.append(Luz((-6.0, 12.0, 14.0), (170, 186, 220), 40.0, fuerza=0.6 * dia))
    return L_

def criatura_pascualita(esc, x=ESCAPARATE_X, y=0.7, z=-0.8, yaw=0.0, t=0.0, mira=0.0, parpado=0.0, cabeza=0.0, brazo=0.0,
                        brillo=1.0, ramo=True, ladea=0.12):
    """La Pascualita: maniquí de novia de porcelana, vestido blanco, velo y ramo.
    mira: -1..1 (las pupilas se van a un lado). parpado: 0 abiertos, 1 cerrados. cabeza: giro de la cabeza (rad).
    brazo: 0 sujeta el ramo, 1 alarga las manos hacia delante. Devuelve (matriz de la cabeza, [posiciones de las manos])."""
    PIEL, VEST, PELO = (214, 204, 192), (218, 214, 204), (40, 26, 22)
    base = cadena(mover(x, y, z), rot_y(yaw))
    def P(px, py, pz): return tuple((base @ np.array([px, py, pz, 1.0]))[:3])
    esc.add(prisma(0.15, 0.6, 1.0, VEST, n=12), cadena(base, mover(0, 1.0, 0), escala(1, 1, 1.1)))            # falda
    esc.add(prisma(0.62, 0.62, 0.04, (220, 214, 204), n=12), cadena(base, mover(0, 0.04, 0), escala(1, 1, 1.1)))
    esc.add(caja(0.3, 0.42, 0.18, VEST, base=True), cadena(base, mover(0, 0.98, 0)))                        # corpiño
    esc.add(caja(0.34, 0.06, 0.2, (222, 216, 204)), cadena(base, mover(0, 1.0, 0)), sesgo=0.05)
    esc.add(prisma(0.045, 0.05, 0.12, PIEL, n=5), cadena(base, mover(0, 1.52, 0)))                          # cuello
    H_ = cadena(base, mover(0, 1.62, 0), rot_y(cabeza), rot_z(ladea))                                   # cabeza algo ladeada
    esc.add(esfera(0.105, PIEL, 1), cadena(H_, escala(0.86, 1.12, 0.92)))
    esc.add(esfera(0.112, PELO, 1), cadena(H_, mover(0, 0.025, -0.022), escala(0.9, 1.05, 0.9)))          # pelo y chongo
    esc.add(esfera(0.06, PELO, 1), cadena(H_, mover(0, 0.07, -0.1)))
    esc.add(caja(0.16, 0.014, 0.03, (190, 186, 170)), cadena(H_, mover(0, 0.12, -0.01)), sesgo=0.1)                   # tiara
    esc.add(caja(0.34, 1.1, 0.02, (214, 214, 208)), cadena(H_, mover(0, 0.1, -0.13), rot_x(0.12), mover(0, -0.55, 0)))  # velo
    # ojos de vidrio: blanco, pupila (se mueve con "mira") y párpado
    for dx in (-1, 1):
        O = cadena(H_, mover(dx * 0.038, 0.012, 0.092))
        esc.add(caja(0.05, 0.034, 0.006, (120, 96, 104)), cadena(O, mover(0, -0.004, -0.003)), sesgo=0.03)          # ojera oscura
        esc.add(caja(0.04, 0.022, 0.01, tuple(int(v * brillo) for v in (236, 232, 218))), O, emite=brillo > 0.3, sesgo=0.05)
        esc.add(caja(0.011, 0.013, 0.012, (24, 12, 10)), cadena(O, mover(0.012 * mira, 0, 0.002)), emite=True, sesgo=0.08)   # pupila pequeña
        esc.add(caja(0.036, 0.004, 0.012, (30, 20, 18)), cadena(O, mover(0, 0.019, 0.001)), sesgo=0.09)       # ceja/pestaña
        if parpado > 0:
            esc.add(caja(0.038, 0.02 * parpado, 0.014, (214, 196, 182)), cadena(O, mover(0, 0.01 - 0.01 * parpado, 0.004)), sesgo=0.12)
    esc.add(caja(0.032, 0.01, 0.01, (140, 26, 36)), cadena(H_, mover(0, -0.052, 0.088)), sesgo=0.06)          # labios
    esc.add(caja(0.004, 0.06, 0.004, (70, 56, 52)), cadena(H_, mover(0.05, -0.03, 0.09), rot_z(0.4)), sesgo=0.07)   # grieta en la porcelana
    # brazos colocados por puntos: hombro -> codo -> mano
    manos = []
    for lado in (-1, 1):
        hom = P(lado * 0.17, 1.36, 0)
        codo = P(lado * 0.19, 1.1, lerp(0.06, 0.2, brazo))
        mano = P(lado * lerp(0.05, 0.14, brazo), lerp(1.02, 1.32, brazo), lerp(0.2, 0.62, brazo))
        segmento(esc, hom, codo, 0.034, 0.03, PIEL); segmento(esc, codo, mano, 0.03, 0.022, PIEL)
        esc.add(caja(0.05, 0.07, 0.03, PIEL), mover(*mano), sesgo=0.05)
        manos.append(mano)
    if ramo and brazo < 0.3:
        c = P(0, 1.02, 0.24)
        for k in range(6):
            a = k * 1.05
            esc.add(esfera(0.045, (230, 226, 214), 1), mover(c[0] + 0.06 * math.cos(a), c[1] + 0.05, c[2] + 0.04 * math.sin(a)), sesgo=0.1)
        esc.add(prisma(0.02, 0.03, 0.22, (60, 90, 50), n=4), mover(*c))
    return H_, manos

def venas(img, cam, pts, p=1.0, t=0.0, col=(96, 70, 150), semilla=2):
    """venas 2D sobre las manos proyectadas (pts = posiciones 3D de las manos): líneas finas que se ramifican"""
    if p <= 0: return img
    import random as _r
    d = ImageDraw.Draw(img); rr = _r.Random(semilla)
    for q3 in pts:
        q = proyectar(cam, q3)
        if not q: continue
        esc_ = min(3.0, 2.2 / max(q[2], 0.3))
        for k in range(4):
            x, y = q[0] + rr.uniform(-20, 20) * esc_, q[1] - 30 * esc_
            a = math.pi / 2 + rr.uniform(-0.5, 0.5)
            for j in range(int(6 * p)):
                nx, ny = x + math.cos(a) * 14 * esc_, y + math.sin(a) * 14 * esc_
                d.line((x, y, nx, ny), fill=col, width=max(2, int(3 * esc_)))
                x, y = nx, ny; a += rr.uniform(-0.6, 0.6)
    return img

def gorra(col=(30, 36, 56)):
    """extra_cabeza para humano(): gorra de vigilante"""
    def f(e, cab, u):
        e.add(prisma(u(18), u(18), u(9), col, n=8), cadena(cab, mover(0, u(20), 0)), sesgo=0.1)
        e.add(caja(u(30), u(2), u(16), col), cadena(cab, mover(0, u(11), u(14))), sesgo=0.15)
        e.add(caja(u(8), u(5), u(2), (200, 170, 60)), cadena(cab, mover(0, u(16), u(18))), sesgo=0.2)
    return f

def velador(esc, p, x, z, yaw=0.0, cara="neutral", linterna=1.0, y=0.15, apunta=None, piel=(176, 128, 92), maniqui=False):
    """velador (vigilante nocturno) de uniforme azul con gorra y linterna.
    apunta: dirección (dx, dy, dz) del haz (por defecto, al frente y algo abajo). maniqui=True: piel de porcelana, sin linterna.
    Devuelve (cabeza, luz de la linterna o None)."""
    if maniqui: piel = (226, 214, 200); linterna = 0
    cab = humano(esc, p, x=x, z=z, yaw=yaw, ropa=(44, 56, 86), piel=piel, pantalon=(32, 36, 50), cara=cara, pelo=(24, 20, 18),
                 y=y, extra_cabeza=gorra())
    esc.add(caja(0.08, 0.06, 0.02, (200, 170, 60)), cadena(mover(x, y, z), rot_y(yaw), mover(-0.09, 1.38, 0.11)), sesgo=0.2)   # placa
    if not linterna: return cab, None
    fw = np.array([math.sin(yaw), 0, math.cos(yaw)])
    dvec = np.array(apunta, float) if apunta is not None else fw + np.array([0, -0.25, 0])
    dvec = dvec / np.linalg.norm(dvec)
    side = np.array([math.cos(yaw), 0, -math.sin(yaw)])
    pos = np.array([x, y + 1.05, z]) + fw * 0.3 + side * 0.18
    esc.add(caja(0.06, 0.06, 0.2, (40, 40, 44)), mover(*pos))
    esc.add(caja(0.065, 0.065, 0.02, tuple(int(v * linterna) for v in (255, 246, 210))), mover(*(pos + fw * 0.1)), emite=True, sesgo=0.1)
    return cab, Luz(tuple(pos + dvec * 0.2), (255, 240, 200), 9.0, dir=tuple(dvec), cono=24, fuerza=1.1 * linterna)


# =====================================================================================================
# ---------- LEYENDAS 3 (El Hombre del Saco): escalera de un cerro de Valparaíso de noche, el saco que llama, el hombre ----------
# Coordenadas: la escalera sube hacia -z desde z=ESC_Z0 (y=0); alt_escalera(z) da la altura del suelo en cada z.
# Ancho del pasaje x=-1.5..1.5; casas a los lados; faroles de pared en ESC_FAROLES.
#     esc = escena(niebla=((24, 28, 48), 7, 40), amb=0.13); L = escalera_cerro(esc)
#     criatura_hombre_saco(esc, x, z, y=alt_escalera(z)); saco_vivo(esc, x, alt_escalera(z), z, t=t); caminante(esc, pose, x, z, y=...)
# =====================================================================================================
ESC_Z0, ESC_PASO, ESC_ALTO = 3.0, 0.4, 0.18
ESC_FAROLES = ((1.5, 0.6), (-1.5, -5.4), (1.5, -11.4))         # (x de la pared, z)
BURLAP = (128, 102, 66)

def alt_escalera(z):
    """altura del escalón en la posición z (0 abajo, sube hacia -z)"""
    if z >= ESC_Z0: return 0.0
    return (int((ESC_Z0 - z) / ESC_PASO) + 1) * ESC_ALTO

def escalera_cerro(esc, faroles=(1.0, 1.0, 1.0), dia=0.0, semilla=3, n=58):
    """pasaje de escaleras entre casas de colores de un cerro (Valparaíso) de noche, con cables, baranda y faroles.
    Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(20, 10, (70, 66, 62)), 4), mover(0, 0, ESC_Z0 + 5), fondo=True)        # calle de abajo
    for i in range(n):                                                                               # escalones
        zf = ESC_Z0 - i * ESC_PASO; top = (i + 1) * ESC_ALTO
        c = (104, 100, 96) if i % 2 else (96, 92, 90)
        _caja_en(esc, -1.5, top - 0.5, zf - ESC_PASO, 1.5, top, zf, c)
        _caja_en(esc, -1.5, top - 0.02, zf - 0.05, 1.5, top + 0.005, zf + 0.01, (132, 128, 120), sesgo=0.05)   # canto gastado
    zfin = ESC_Z0 - n * ESC_PASO
    pal = [(150, 66, 58), (58, 88, 132), (176, 142, 58), (66, 120, 98), (150, 98, 128), (190, 170, 150), (90, 140, 160)]
    for lado in (-1, 1):                                                                             # casas a los dos lados
        z1 = ESC_Z0 + 4.0; k = 0
        while z1 > zfin - 3:
            larg = rr.uniform(2.6, 4.0); z0 = z1 - larg
            base = alt_escalera(z1) - 1.0; h = alt_escalera(z0) + rr.uniform(4.5, 7.5)
            col = pal[(k * 3 + (lado > 0) * 2 + semilla) % len(pal)]
            col = tuple(int(v * 0.82) for v in col)
            x0, x1 = (lado * 1.5, lado * 6.0) if lado > 0 else (lado * 6.0, lado * 1.5)
            _caja_en(esc, x0, base, z0, x1, h, z1, col)
            fx = lado * 1.5 - lado * 0.03                                                            # fachada que da al pasaje
            for j in range(int(larg / 0.5)):                                                         # calamina: estrías verticales
                zz = z0 + 0.25 + j * 0.5
                _caja_en(esc, fx - 0.02, base + 0.5, zz - 0.03, fx + 0.02, h - 0.2, zz + 0.03, tuple(int(v * 0.78) for v in col), sesgo=0.02)
            g0 = alt_escalera(z1 - 0.2)
            for piso in range(2):                                                                    # ventanas (algunas encendidas)
                wy = g0 + 1.4 + piso * 2.2
                if wy + 1.1 > h - 0.2: continue
                wz = z0 + larg * rr.uniform(0.3, 0.7)
                on = rr.random() < 0.3 and dia < 0.5
                wc = (236, 186, 110) if on else (22, 22, 30)
                _caja_en(esc, fx - 0.06, wy, wz - 0.45, fx + 0.06, wy + 1.0, wz + 0.45, (40, 34, 30), sesgo=0.05)
                _caja_en(esc, fx - 0.08, wy + 0.08, wz - 0.37, fx + 0.08, wy + 0.92, wz + 0.37, wc, emite=on, sesgo=0.1)
            if rr.random() < 0.5:                                                                    # puerta
                dz = z0 + 0.6; gy = alt_escalera(dz + 0.4)
                _caja_en(esc, fx - 0.05, gy, dz, fx + 0.05, gy + 2.0, dz + 0.9, (52, 36, 28), sesgo=0.06)
            _caja_en(esc, x0 - 0.1 * (lado < 0), h, z0, x1 + 0.1 * (lado > 0), h + 0.12, z1, (56, 54, 54))   # alero
            z1 = z0; k += 1
    for zz in np.arange(ESC_Z0 - 0.2, zfin, -2.4):                                                  # baranda de hierro en el centro-izquierda
        gy = alt_escalera(zz)
        _caja_en(esc, -0.95, gy, zz - 0.03, -0.89, gy + 0.95, zz + 0.03, (36, 40, 40), sesgo=0.1)
    for zz in np.arange(ESC_Z0 - 0.2, zfin + 2.4, -2.4):
        segmento(esc, (-0.92, alt_escalera(zz) + 0.95, zz), (-0.92, alt_escalera(zz - 2.4) + 0.95, zz - 2.4), 0.025, 0.025, (44, 48, 48), n=4, sesgo=0.1)
    for k, zz in enumerate((-2.0, -8.5, -15.0)):                                                     # cables de luz cruzando, combados
        gy = alt_escalera(zz) + 6.2 + 0.4 * k
        for i in range(4):
            xa, xb = -1.5 + i * 0.75, -1.5 + (i + 1) * 0.75
            ya = gy - 0.35 * (1 - ((xa / 1.5) ** 2)); yb = gy - 0.35 * (1 - ((xb / 1.5) ** 2))
            segmento(esc, (xa, ya, zz), (xb, yb, zz + 0.3), 0.012, 0.012, (14, 14, 16), n=3, sesgo=0.2)
    import random as _r2
    r2 = _r2.Random(7)
    for _ in range(70):                                                                              # luces del cerro de enfrente, a lo lejos
        x = r2.uniform(-40, 40); z = r2.uniform(-90, -70); y = 10 + r2.uniform(0, 26) * (1 - abs(x) / 50)
        esc.add(caja(0.35, 0.35, 0.35, (255, 206, 130) if r2.random() < 0.8 else (220, 230, 255)), mover(x, y, z), emite="cielo")
    L_ = []
    for (fx, fz), f in zip(ESC_FAROLES, faroles):                                                    # faroles de pared (sodio)
        gy = alt_escalera(fz) + 2.9; sx = fx - math.copysign(0.25, fx)
        _caja_en(esc, sx - 0.25 if fx > 0 else sx, gy + 0.2, fz - 0.04, sx if fx > 0 else sx + 0.25, gy + 0.26, fz + 0.04, (30, 30, 30), sesgo=0.2)
        _caja_en(esc, sx - 0.12, gy - 0.1, fz - 0.12, sx + 0.12, gy + 0.2, fz + 0.12, tuple(int(v * (0.25 + 0.75 * f)) for v in (255, 184, 96)), emite="cielo", sesgo=0.25)
        if f > 0.03: L_.append(Luz((sx, gy - 0.2, fz), (255, 170, 90), 7.5, fuerza=0.9 * f))
    L_.append(Luz((0, 30, 10), (130, 150, 220), 60.0, fuerza=0.35 + 0.4 * dia))                   # cielo
    return L_

def criatura_hombre_saco(esc, x, z, y=0.0, yaw=0.0, alto=2.2, t=0.0, ojos=1.0, sonrisa=1.0, saco=True, brazo=0.0,
                         inclina=0.0, gira=0.0, saco_mueve=1.0):
    """El Hombre del Saco: viejo altísimo y flaco, gabardina larga, sombrero gastado, cara chupada con ojos que brillan
    y una sonrisa de dientes; el saco al hombro (se mueve: algo hay dentro).
    brazo: 0 colgando, 1 la mano derecha se alarga hacia delante (al hombro de alguien). gira: giro de la cabeza (rad).
    Devuelve (matriz de la cabeza, posición de la mano derecha)."""
    u = alto / 2.2
    PIEL, ROPA, SOMB, PELO = (138, 128, 112), (32, 29, 30), (30, 26, 24), (118, 114, 108)
    base = cadena(mover(x, y, z), rot_y(yaw))
    def P(px, py, pz): return tuple((base @ np.array([px * u, py * u, pz * u, 1.0]))[:3])
    hip, cue = P(0, 1.02, 0), P(0, 1.72, 0.1 + 0.2 * inclina)
    for lado in (-1, 1):                                                                          # piernas flacas y zapatos
        segmento(esc, P(lado * 0.1, 1.0, 0), P(lado * 0.11, 0.08, 0.02), 0.055 * u, 0.045 * u, (26, 24, 26))
        esc.add(caja(0.12 * u, 0.08 * u, 0.3 * u, (16, 14, 14)), cadena(base, mover(lado * 0.11 * u, 0.04 * u, 0.08 * u)))
    segmento(esc, cue, hip, 0.17 * u, 0.2 * u, ROPA, n=6)                                         # gabardina
    segmento(esc, hip, P(0, 0.38, 0.02), 0.2 * u, 0.3 * u, ROPA, n=7)
    segmento(esc, P(-0.05, 1.7, 0.2 + 0.2 * inclina), P(-0.02, 0.45, 0.27), 0.012 * u, 0.012 * u, (18, 16, 16), n=3, sesgo=0.05)   # solapa
    segmento(esc, P(0, 1.74, 0.1 + 0.2 * inclina), P(0, 1.88, 0.2 + 0.3 * inclina), 0.05 * u, 0.045 * u, PIEL, n=5)               # cuello
    hp_ = P(0, 1.98, 0.24 + 0.35 * inclina)
    H_ = cadena(mover(*hp_), rot_y(yaw + gira), rot_x(0.12 * inclina), escala(u))
    def S(xl, yl, rx=0.112, ry=0.17, rz=0.13):                                                     # z de la superficie de la cara
        k = 1 - (xl / rx) ** 2 - (yl / ry) ** 2
        return rz * math.sqrt(max(0.0, k))
    esc.add(esfera(0.14, PIEL, 1), cadena(H_, escala(0.8, 1.22, 0.93)))                           # cabeza alargada
    for dx in (-1, 1):
        esc.add(caja(0.03, 0.06, 0.03, PIEL), cadena(H_, mover(dx * 0.11, 0.0, -0.01)))           # orejas
        esc.add(caja(0.028, 0.07, 0.01, (118, 106, 94)), cadena(H_, mover(dx * 0.07, -0.05, S(0.07, -0.05) - 0.004), rot_y(dx * 0.6)), sesgo=0.02)   # mejillas hundidas
        ox, oy = dx * 0.043, 0.025
        oz = S(ox, oy)
        esc.add(caja(0.064, 0.046, 0.01, (14, 8, 10)), cadena(H_, mover(ox, oy, oz - 0.002), rot_z(dx * 0.12)), emite=True, sesgo=0.04)   # cuencas
        esc.add(caja(0.05, 0.03, 0.01, (40, 26, 26)), cadena(H_, mover(ox, oy - 0.022, oz - 0.004)), sesgo=0.035)                          # ojeras
        esc.add(caja(0.018, 0.012, 0.01, tuple(int(v * ojos) for v in (255, 196, 90))), cadena(H_, mover(ox, oy, oz + 0.004)), emite=True, sesgo=0.07)
        esc.add(caja(0.006, 0.01, 0.01, (30, 6, 4)), cadena(H_, mover(ox, oy, oz + 0.008)), emite=True, sesgo=0.09)          # pupila: te mira
        esc.add(caja(0.06, 0.012, 0.02, (60, 54, 50)), cadena(H_, mover(ox, oy + 0.035, oz + 0.004), rot_z(dx * 0.35)), sesgo=0.1)   # ceja fruncida
    segmento(esc, (0, 0.02, S(0, 0.02)), (0, -0.04, S(0, -0.04) + 0.05), 0.016, 0.01, (150, 136, 118), n=4)   # nariz ganchuda (local)
    # (la nariz se coloca en coordenadas locales: se recoloca con la matriz de la cabeza)
    esc.objs[-1] = (esc.objs[-1][0], H_ @ esc.objs[-1][1], False, False, 0.08)
    ancho = 0.05 + 0.05 * sonrisa
    my = -0.075
    esc.add(caja(ancho * 2, 0.03 + 0.012 * sonrisa, 0.01, (22, 8, 8)), cadena(H_, mover(0, my, S(0, my) - 0.002)), sesgo=0.05)   # boca
    nd = int(5 + 4 * sonrisa)
    for i in range(nd):                                                                            # dientes arriba y abajo, siguiendo la curva
        xl = -ancho + (i + 0.5) * 2 * ancho / nd
        curva = 0.012 * (xl / max(ancho, 1e-3)) ** 2 * sonrisa
        for dy, hgt in ((0.008, 0.013), (-0.01, 0.011)):
            hgt *= 0.75 + 0.5 * ((i * 7 + int(dy * 1000)) % 3) / 2
            esc.add(caja(2 * ancho / nd * 0.7, hgt, 0.008, (196, 182, 132)), cadena(H_, mover(xl, my + dy + curva, S(xl, my) + 0.003)), sesgo=0.08)
    for i in range(9):                                                                             # barba gris rala
        a = -1.0 + i * 0.25
        bx, by = 0.085 * math.sin(a), -0.13 + 0.03 * abs(math.sin(a))
        esc.add(caja(0.022, 0.05, 0.02, PELO), cadena(H_, mover(bx, by - 0.02, S(bx, by, ry=0.2) - 0.01), rot_z(0.2 * math.sin(i * 2.1))), sesgo=0.03)
    for i in range(7):                                                                             # pelo largo y lacio bajo el sombrero
        a = math.pi * (0.25 + 0.5 * i / 6) + math.pi / 2
        esc.add(caja(0.025, 0.2, 0.025, PELO), cadena(H_, mover(0.12 * math.cos(a) * 1.05, 0.0, -0.1 * abs(math.sin(a)) - 0.02 + 0.0 * i)), sesgo=0.01)
    esc.add(prisma(0.25, 0.25, 0.025, SOMB, n=12), cadena(H_, mover(0, 0.135, -0.01), rot_x(-0.08)), sesgo=0.12)      # ala del sombrero
    esc.add(prisma(0.115, 0.13, 0.15, SOMB, n=8), cadena(H_, mover(0, 0.28, -0.015)), sesgo=0.13)                        # copa
    esc.add(prisma(0.132, 0.132, 0.03, (52, 30, 26), n=8), cadena(H_, mover(0, 0.165, -0.015)), sesgo=0.14)              # cinta
    mano_d = None
    for lado in (-1, 1):                                                                           # brazos larguísimos y manos huesudas
        hom = P(lado * 0.22, 1.68, 0.1 + 0.2 * inclina)
        if lado == -1 and saco:
            codo, mano = P(-0.3, 1.95, 0.0), P(-0.22, 2.0, -0.1)                                  # sujeta el saco por encima del hombro
        else:
            codo = P(lado * 0.26, lerp(1.2, 1.55, brazo), lerp(0.12, 0.5, brazo))
            mano = P(lado * lerp(0.27, 0.12, brazo), lerp(0.78, 1.62, brazo) + 0.03 * math.sin(t * 2 + lado), lerp(0.14, 0.95, brazo))
        segmento(esc, hom, codo, 0.05 * u, 0.045 * u, ROPA); segmento(esc, codo, mano, 0.04 * u, 0.03 * u, ROPA)
        esc.add(caja(0.07 * u, 0.09 * u, 0.04 * u, PIEL), mover(*mano), sesgo=0.05)
        dir_ = np.array(mano) - np.array(codo); dir_ /= max(1e-6, np.linalg.norm(dir_))
        for f in range(4):                                                                         # dedos largos
            off = np.array(P(lado * 0.0 + (f - 1.5) * 0.025, 0, 0)) - np.array(P(0, 0, 0))
            segmento(esc, tuple(np.array(mano) + off), tuple(np.array(mano) + off + dir_ * 0.16 * u), 0.009 * u, 0.006 * u, PIEL, n=3, sesgo=0.06)
        if lado == 1: mano_d = mano
    if saco:                                                                                       # el saco a la espalda: se mueve
        m = saco_mueve
        sp = P(-0.32, 1.55, -0.38)
        esc.add(esfera(0.42 * u, BURLAP, 1), cadena(mover(*sp), rot_y(yaw), rot_z(0.35 + 0.05 * m * math.sin(t * 4)), escala(0.85, 1.35, 0.8)), sesgo=-0.1)
        bq = P(-0.32 + 0.12 * m * math.sin(t * 3.1), 1.35 + 0.1 * m * abs(math.sin(t * 2.3)), -0.2 + 0.05 * m * math.cos(t * 2.7))
        esc.add(esfera(0.2 * u, (118, 94, 60), 1), mover(*bq), sesgo=-0.05)                     # bulto que empuja desde dentro
        segmento(esc, P(-0.26, 2.0, -0.12), P(-0.3, 1.95, -0.3), 0.05 * u, 0.09 * u, (112, 90, 58), n=5)   # cuello atado
    return H_, mano_d

def saco_vivo(esc, x, y, z, t=0.0, mueve=1.0, abierto=0.0, lleno=0.0, yaw=0.0):
    """saco de arpillera en el suelo, atado: mueve = algo se revuelve dentro; abierto: la boca abierta, negra por dentro;
    lleno: hinchado con algo grande (una persona) dentro. Devuelve la posición de la boca del saco."""
    s = 1.0 + 0.45 * lleno
    B = cadena(mover(x, y, z), rot_y(yaw))
    def P(px, py, pz): return tuple((B @ np.array([px, py, pz, 1.0]))[:3])
    esc.add(esfera(0.34 * s, BURLAP, 1), cadena(B, mover(0, 0.25 * s, 0), escala(1.0, 0.72, 1.35)))
    for k in range(3):                                                                             # remiendos y costuras
        esc.add(caja(0.12, 0.1, 0.012, (100, 78, 50)), cadena(B, mover(-0.14 + 0.14 * k, 0.28 * s + 0.04 * (k % 2), 0.3 * s * (1 - 0.3 * abs(k - 1)))), sesgo=0.03)
    if mueve > 0:
        b = (0.14 * math.sin(t * 3.3) * mueve, 0.28 * s + 0.07 * abs(math.sin(t * 4.6)) * mueve, 0.12 * math.cos(t * 2.1) * mueve)
        esc.add(esfera(0.2 * s, (120, 96, 62), 1), cadena(B, mover(*b)), sesgo=-0.05)
    boca = P(0, 0.3 * s, -0.52 * s)                                                                # el cuello mira hacia -z local
    if abierto <= 0.02:
        segmento(esc, P(0, 0.28 * s, -0.4 * s), P(0, 0.34 * s, -0.62 * s), 0.11, 0.06, (116, 92, 60), n=6)
        esc.add(caja(0.15, 0.04, 0.04, (190, 176, 130)), cadena(B, mover(0, 0.3 * s, -0.5 * s)), sesgo=0.05)        # cuerda
    else:
        r = 0.08 + 0.16 * abierto
        segmento(esc, P(0, 0.28 * s, -0.4 * s), P(0, 0.33 * s, -0.56 * s), 0.13, r, (116, 92, 60), n=8)
        esc.add(esfera(r * 0.95, (4, 2, 4), 1), cadena(mover(*P(0, 0.33 * s, -0.56 * s)), rot_y(yaw), escala(1, 0.6, 0.25)), emite=True, sesgo=0.06)
        esc.add(caja(0.15, 0.03, 0.03, (190, 176, 130)), cadena(B, mover(0.22, 0.03, -0.55 * s), rot_y(0.7)), sesgo=0.05)  # cuerda suelta
    return boca

def gorro_lana(col=(132, 40, 36)):
    """extra_cabeza para humano(): gorro de lana"""
    def f(e, cab, u):
        e.add(esfera(u(24), col, 1), cadena(cab, mover(0, u(16), -u(3)), escala(1.0, 0.75, 1.0)), sesgo=0.1)
        e.add(prisma(u(24), u(24), u(6), tuple(int(v * 0.8) for v in col), n=10), cadena(cab, mover(0, u(17), -u(3))), sesgo=0.12)
    return f

def caminante(esc, p, x, z, yaw=0.0, cara="neutral", y=0.0, gorro=True, chaqueta=(62, 76, 66)):
    """hombre de barrio con chaqueta y gorro de lana (Tomás, Leyenda 3). Devuelve la cabeza."""
    return humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=chaqueta, piel=(186, 140, 104), pantalon=(40, 44, 60), cara=cara,
                  pelo=(30, 24, 20), extra_cabeza=gorro_lana() if gorro else None)


# =====================================================================================================
# ---------- LEYENDAS 4 (La Lechuza): rancho de adobe en el desierto del norte de México, lechuza con cara de anciana ----------
# Coordenadas: fachada del rancho en z=0 (mira a +z), casa x=-3.5..3.5, z=-4.25..0, techo plano a 2.7 m con pretil.
# Ventana x=VEN_X0..VEN_X1, y=VEN_Y0..VEN_Y1 (repisa en VEN_Y0, la lechuza se posa en POS_VENTANA);
# puerta x=-1.8..-0.8. Dentro: mesa con quinqué en (-1.6, -2.6).
#     esc = escena(niebla=((20, 22, 40), 9, 55), amb=0.14); L = rancho(esc, luz=1.0)
#     F = criatura_lechuza(esc, *POS_VENTANA, yaw=math.pi, t=t)       # mirando hacia dentro
# =====================================================================================================
ADOBE = (132, 98, 72)
CAL = (176, 164, 140)
ARENA = (86, 74, 58)
VEN_X0, VEN_X1, VEN_Y0, VEN_Y1 = 0.35, 1.75, 0.95, 2.3
POS_VENTANA = ((VEN_X0 + VEN_X1) / 2, VEN_Y0 + 0.05, -0.12)
POS_TECHO = (1.0, 3.1, -0.12)                 # sobre el pretil, encima de la ventana

def _frente(esc, z0, z1, col, alto=2.7):
    """muro delantero con los huecos de la puerta y la ventana"""
    _caja_en(esc, -3.5, 0, z0, -1.8, alto, z1, col)
    _caja_en(esc, -1.8, 2.1, z0, -0.8, alto, z1, col)
    _caja_en(esc, -0.8, 0, z0, VEN_X0, alto, z1, col)
    _caja_en(esc, VEN_X0, 0, z0, VEN_X1, VEN_Y0, z1, col)
    _caja_en(esc, VEN_X0, VEN_Y1, z0, VEN_X1, alto, z1, col)
    _caja_en(esc, VEN_X1, 0, z0, 3.5, alto, z1, col)

def mezquite(esc, x, z, alto=3.6, semilla=0, col=(22, 24, 20), copa=(26, 32, 24)):
    """mezquite: tronco torcido, ramas abiertas y copa rala. Devuelve la punta de la rama larga (para posar algo)."""
    r = lambda k: math.sin(semilla * 3.1 + k * 1.7)
    p0, p1 = (x, 0, z), (x + 0.3 * r(1), alto * 0.45, z + 0.1 * r(2))
    segmento(esc, p0, p1, 0.2, 0.14, col, n=6)
    punta = None
    for k in range(5):
        a = semilla + k * 1.3
        q = (p1[0] + math.cos(a) * (1.0 + 0.4 * r(k)), p1[1] + 0.9 + 0.5 * r(k + 3), p1[2] + math.sin(a) * 0.8)
        segmento(esc, p1, q, 0.1, 0.05, col, n=5)
        q2 = (q[0] + math.cos(a) * 0.9, q[1] + 0.6, q[2] + math.sin(a) * 0.5)
        segmento(esc, q, q2, 0.05, 0.025, col, n=4)
        esc.add(esfera(0.75, copa, 1), cadena(mover(*q2), escala(1.4, 0.55, 1.2)), sesgo=-0.2)
        if k == 0: punta = q
    return punta

def nopal(esc, x, z, s=1.0, semilla=0, col=(52, 82, 50)):
    """nopal: pencas ovaladas planas apiladas"""
    def penca(px, py, pz, ang, sc):
        esc.add(esfera(0.28 * s * sc, col, 1), cadena(mover(px, py, pz), rot_y(semilla + ang), rot_z(ang * 0.6), escala(0.75, 1.05, 0.22)))
    penca(x, 0.28 * s, z, 0.0, 1.0)
    for k in range(3):
        a = (k - 1) * 0.8
        penca(x + math.sin(a) * 0.25 * s, 0.68 * s, z + 0.03 * k, a, 0.85)
    penca(x + 0.1 * s, 1.0 * s, z, 0.3, 0.7)

def rancho(esc, luz=1.0, dia=0.0, puerta=0.0, luna_pos=(9.0, 15.0, -52.0), semilla=2):
    """rancho de adobe con techo plano en el desierto, de noche. luz: quinqué de dentro (0-1); puerta: 0 cerrada, 1 abierta;
    dia: 0 noche, 1 amanecer. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(160, 160, ARENA), 32), mover(0, 0, -40), fondo=True)
    for i in range(14):                                                                             # camino de tierra hasta la puerta
        esc.add(plano(1.8, 1.02, (104, 90, 70)), mover(-1.3 + 0.12 * math.sin(i * 0.9), 0.01, 0.6 + i * 1.0), fondo=True, sesgo=6.0)
    # muros
    _frente(esc, -0.25, 0.0, ADOBE)
    _frente(esc, -0.3, -0.25, CAL)
    _caja_en(esc, -3.5, 0, -4.25, 3.5, 2.7, -4.0, ADOBE)
    _caja_en(esc, -3.5, 0, -4.25, -3.25, 2.7, 0.0, ADOBE)
    _caja_en(esc, 3.25, 0, -4.25, 3.5, 2.7, 0.0, ADOBE)
    _caja_en(esc, -3.25, 0.01, -4.0, 3.25, 2.7, -3.95, CAL)
    _caja_en(esc, -3.25, 0.01, -4.0, -3.2, 2.7, -0.3, CAL)
    _caja_en(esc, 3.2, 0.01, -4.0, 3.25, 2.7, -0.3, CAL)
    _caja_en(esc, -3.25, 0.0, -4.0, 3.25, 0.02, -0.3, (96, 70, 56))                                 # piso de barro
    _caja_en(esc, -3.6, 2.7, -4.35, 3.6, 2.85, 0.1, (110, 84, 64))                                  # techo plano
    for x0, x1, z0, z1 in ((-3.6, 3.6, -0.05, 0.1), (-3.6, 3.6, -4.35, -4.2), (-3.6, -3.45, -4.35, 0.1), (3.45, 3.6, -4.35, 0.1)):
        _caja_en(esc, x0, 2.85, z0, x1, 3.1, z1, ADOBE)                                              # pretil
    for k in range(7):                                                                              # puntas de las vigas
        vx = -3.0 + k * 1.0
        _caja_en(esc, vx - 0.08, 2.5, -0.1, vx + 0.08, 2.64, 0.35, (70, 50, 36), sesgo=0.1)
        _caja_en(esc, vx - 0.08, 2.64, -4.0, vx + 0.08, 2.7, -0.3, (82, 60, 42))                     # vigas por dentro
    # marco y repisa de la ventana, puerta de madera
    _caja_en(esc, VEN_X0 - 0.1, VEN_Y0 - 0.08, -0.32, VEN_X1 + 0.1, VEN_Y0, 0.2, (92, 66, 46), sesgo=0.1)
    _caja_en(esc, VEN_X0 - 0.12, VEN_Y1, -0.05, VEN_X1 + 0.12, VEN_Y1 + 0.1, 0.06, (92, 66, 46), sesgo=0.1)
    for vx in (VEN_X0 - 0.12, VEN_X1):
        _caja_en(esc, vx, VEN_Y0, -0.05, vx + 0.12, VEN_Y1, 0.06, (92, 66, 46), sesgo=0.1)
    D_ = cadena(mover(-1.8, 0, -0.12), rot_y(-1.5 * puerta))
    esc.add(caja(1.0, 2.1, 0.08, (74, 50, 34), base=True), cadena(D_, mover(0.5, 0, 0)), sesgo=0.15)
    for k in range(4): esc.add(caja(0.04, 2.0, 0.1, (58, 40, 28), base=True), cadena(D_, mover(0.15 + k * 0.24, 0.05, 0)), sesgo=0.2)
    # dentro: mesa, silla, quinqué, catre con sarape, repisa con santo, calendario
    li = luz
    _caja_en(esc, -2.3, 0.0, -3.0, -0.9, 0.76, -2.2, (90, 62, 42))
    _caja_en(esc, -2.35, 0.72, -3.05, -0.85, 0.78, -2.15, (110, 78, 52), sesgo=0.05)
    _caja_en(esc, -0.75, 0.0, -2.85, -0.35, 0.48, -2.45, (80, 56, 38)); _caja_en(esc, -0.4, 0.48, -2.85, -0.35, 1.0, -2.45, (80, 56, 38))
    _caja_en(esc, -1.68, 0.78, -2.68, -1.52, 0.86, -2.52, (60, 60, 60), sesgo=0.1)
    _caja_en(esc, -1.65, 0.86, -2.65, -1.55, 1.06, -2.55, tuple(int(v * max(0.15, li)) for v in (255, 200, 110)), emite=li > 0.05, sesgo=0.15)
    _caja_en(esc, 1.4, 0.0, -3.9, 3.15, 0.45, -2.9, (96, 70, 50))
    for k in range(5): _caja_en(esc, 1.4, 0.45, -3.9 + k * 0.2, 3.15, 0.52, -3.7 + k * 0.2, [(150, 40, 40), (200, 150, 50), (40, 90, 120), (190, 180, 160), (60, 110, 60)][k], sesgo=0.05)
    _caja_en(esc, -2.9, 1.7, -3.95, -2.1, 1.75, -3.7, (90, 62, 42))
    _caja_en(esc, -2.6, 1.75, -3.9, -2.4, 2.05, -3.8, (190, 170, 120), sesgo=0.1)                    # santito
    _caja_en(esc, 0.2, 1.3, -3.95, 0.8, 2.0, -3.92, (200, 190, 170), sesgo=0.05)                     # calendario
    _caja_en(esc, 0.25, 1.75, -3.92, 0.75, 1.95, -3.91, (170, 40, 40), sesgo=0.06)
    # fuera: mezquites, nopales, cerca, cerros y luna
    for k, (mx, mz) in enumerate(((-6.5, -1.5), (7.0, -6.0), (-12.0, -14.0), (14.0, -20.0))):
        mezquite(esc, mx, mz, semilla=k + semilla)
    for k in range(16):
        lado = -1 if k % 2 else 1
        nopal(esc, lado * rr.uniform(4.5, 20), rr.uniform(-30, 9), s=rr.uniform(0.7, 1.3), semilla=k)
    for k in range(10):
        mata(esc, (-1 if k % 2 else 1) * rr.uniform(2.5, 18), rr.uniform(-30, 10), r=rr.uniform(0.25, 0.5), col=(44, 46, 34))
    cerca(esc, 4.5, 12.0, -10.0)
    for k in range(6):
        cx = -60 + k * 24 + rr.uniform(-5, 5)
        esc.add(esfera(1.0, (34, 34, 46), 1), cadena(mover(cx, 0, -75), escala(rr.uniform(14, 22), rr.uniform(7, 14), 6)), sesgo=-5)
    luz_cielo = 1.0 - dia
    if luz_cielo > 0.3 and luna_pos:
        luna(esc, *luna_pos, r=3.0); estrellas(esc, luna_pos, semilla=semilla)
    L_ = [Luz(tuple(np.array(luna_pos, float) * 0.5), (150, 170, 230), 90.0, fuerza=0.7 * luz_cielo + 0.1)]
    if li > 0.02:
        L_.append(Luz((-1.6, 1.4, -2.5), (255, 186, 110), 6.5, fuerza=1.0 * li))
        L_.append(Luz(((VEN_X0 + VEN_X1) / 2, 1.2, 0.9), (255, 176, 100), 2.6, fuerza=0.45 * li))   # lo que sale por la ventana
    if dia > 0: L_.append(Luz((-20.0, 14.0, 30.0), (240, 170, 140), 80.0, fuerza=0.75 * dia))
    return L_

def criatura_lechuza(esc, x, y, z, yaw=0.0, alto=1.0, t=0.0, ojos=1.0, sonrisa=0.6, boca=0.0, alas=0.0, gira=0.0,
                     inclina=0.0, parpado=0.0, cara="anciana"):
    """La Lechuza: lechuza enorme (alto ~1 m posada) con cara de anciana: piel arrugada, ojos amarillos que brillan,
    nariz ganchuda, sonrisa de dientes y pelo blanco y largo. alas: 0 plegadas, 1 abiertas. gira: giro de la cabeza (rad);
    boca: 0 cerrada, 1 abierta (risa). cara="ramon": cara de hombre moreno con bigote (el final).
    Devuelve el centro de la cara (mundo) y la matriz de la cara."""
    u = alto
    PL, PECHO, ALA = (72, 60, 48), (150, 132, 104), (58, 48, 38)
    if cara == "ramon": PIEL, PELO, ARRUGA = (170, 124, 90), (30, 24, 20), (120, 84, 60)
    else: PIEL, PELO, ARRUGA = (196, 182, 156), (214, 212, 204), (120, 104, 84)
    base = cadena(mover(x, y, z), rot_y(yaw), escala(u))
    B = cadena(base, rot_x(0.3 * inclina))
    esc.add(esfera(0.3, PL, 1), cadena(B, mover(0, 0.42, 0), escala(1.0, 1.35, 0.9)))                 # cuerpo
    esc.add(esfera(0.25, PECHO, 1), cadena(B, mover(0, 0.4, 0.12), escala(0.85, 1.25, 0.55)), sesgo=0.02)   # pecho
    for k in range(12):                                                                            # motas del pecho
        mx, my = ((k * 37) % 7 - 3) * 0.045, 0.2 + (k % 4) * 0.1 + ((k * 13) % 3) * 0.02
        esc.add(caja(0.025, 0.035, 0.01, (90, 70, 52)), cadena(B, mover(mx, my, 0.12 + 0.135 * math.sqrt(max(0, 1 - (mx / 0.21) ** 2 - ((my - 0.4) / 0.31) ** 2)))), sesgo=0.05)
    esc.add(caja(0.26, 0.04, 0.3, ALA), cadena(B, mover(0, 0.08, -0.3), rot_x(0.5)))                  # cola
    for lado in (-1, 1):                                                                           # alas
        ang = lado * (0.12 + 1.9 * alas + 0.25 * alas * math.sin(t * 14))
        A = cadena(B, mover(lado * 0.24, 0.66, -0.02), rot_z(ang))
        L_ = 0.62 + 0.5 * alas
        esc.add(esfera(0.3, ALA, 1), cadena(A, mover(0, -L_ * 0.5, 0), escala(0.38, L_ / 0.6, 0.9 - 0.6 * alas)))
        for f in range(5):                                                                         # plumas largas de la punta
            esc.add(caja(0.06, 0.24 + 0.2 * alas, 0.02, (46, 38, 30)), cadena(A, mover(0, -L_ * 0.9, -0.12 + f * 0.06), rot_x(0.1 * (f - 2))))
        for g in range(3):                                                                         # garras sobre la repisa
            gx = lado * 0.1 + (g - 1) * 0.035
            segmento(esc, tuple((B @ np.array([gx, 0.05, 0.1, 1]))[:3]), tuple((B @ np.array([gx * 1.1, 0.0, 0.2, 1]))[:3]),
                     0.018 * u, 0.008 * u, (40, 36, 32), n=4)
        segmento(esc, tuple((B @ np.array([lado * 0.1, 0.18, 0.05, 1]))[:3]), tuple((B @ np.array([lado * 0.1, 0.03, 0.1, 1]))[:3]), 0.035 * u, 0.025 * u, (120, 108, 88), n=4)
    H_ = cadena(B, mover(0, 0.98, 0.02), rot_y(gira), rot_z(0.18 * math.sin(gira * 3)))                # cabeza
    esc.add(esfera(0.2, PL, 1), cadena(H_, escala(1.08, 0.98, 0.92)))
    F_ = cadena(H_, mover(0, -0.01, 0.07))
    rx, ry, rz = 0.135, 0.17, 0.11
    esc.add(esfera(1.0, PIEL, 1), cadena(F_, escala(rx, ry, rz)), sesgo=0.02)                          # cara
    def S(xl, yl):
        return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def Q(xl, yl, dz=0.0): return tuple((F_ @ np.array([xl, yl, S(xl, yl) + dz, 1.0]))[:3])
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(F_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    for dx in (-1, 1):
        ox, oy = dx * 0.05, 0.035
        add(caja(0.066, 0.06, 0.01, (16, 8, 8)), ox, oy, -0.004, emite=True, sesgo=0.04)            # cuencas hundidas
        add(caja(0.07, 0.025, 0.01, (60, 44, 36)), ox, oy - 0.04, -0.002, sesgo=0.035)                # bolsas
        add(caja(0.04, 0.04, 0.01, tuple(int(v * ojos) for v in (255, 212, 60))), ox, oy, 0.004, emite=True, sesgo=0.07)
        add(caja(0.014, 0.022, 0.01, (10, 4, 2)), ox, oy, 0.009, emite=True, sesgo=0.09)            # pupila
        if parpado > 0:
            add(caja(0.07, 0.062 * parpado, 0.012, ARRUGA), ox, oy + 0.031 - 0.031 * parpado, 0.012, sesgo=0.1)
        add(caja(0.07, 0.012, 0.012, PELO if cara == "anciana" else (40, 30, 24)), ox, oy + 0.05, 0.004, rz_=dx * 0.3, sesgo=0.1)   # cejas
        for j in range(3):                                                                         # patas de gallo
            add(caja(0.03, 0.004, 0.006, ARRUGA), dx * 0.095, oy - 0.01 + (j - 1) * 0.014, 0.002, rz_=dx * (j - 1) * 0.4, sesgo=0.05)
        add(caja(0.006, 0.05, 0.006, ARRUGA), dx * 0.06, -0.06, 0.002, rz_=dx * 0.35, sesgo=0.05)       # surco de la boca
    for j in range(3):                                                                             # arrugas de la frente
        add(caja(0.1 - 0.015 * j, 0.005, 0.006, ARRUGA), 0, 0.1 + j * 0.018, 0.001, sesgo=0.05)
    segmento(esc, Q(0, 0.02, 0.0), Q(0, -0.035, 0.05), 0.018 * u, 0.008 * u, tuple(int(v * 0.9) for v in PIEL), n=4, sesgo=0.08)   # nariz ganchuda
    segmento(esc, Q(0, -0.035, 0.05), Q(0, -0.05, 0.03), 0.008 * u, 0.004 * u, tuple(int(v * 0.85) for v in PIEL), n=3, sesgo=0.09)
    ancho = 0.035 + 0.035 * sonrisa
    my = -0.085
    hb = 0.02 + 0.01 * sonrisa + 0.035 * boca
    add(caja(ancho * 2, hb, 0.01, (24, 8, 8)), 0, my, -0.002, sesgo=0.05)
    nd = int(4 + 4 * sonrisa)
    for i in range(nd):                                                                            # dientes amarillos, desiguales
        xl = -ancho + (i + 0.5) * 2 * ancho / nd
        curva = 0.01 * (xl / max(ancho, 1e-3)) ** 2 * sonrisa
        for dy, hg in ((hb / 2 - 0.006, 0.011), (-hb / 2 + 0.005, 0.009)):
            if (i * 5 + int(dy > 0)) % 4 == 3: continue                                          # le faltan dientes
            add(caja(2 * ancho / nd * 0.7, hg, 0.008, (200, 180, 110)), xl, my + dy + curva, 0.003, sesgo=0.08)
    if cara == "ramon":
        add(caja(0.1, 0.022, 0.014, PELO), 0, -0.06, 0.006, sesgo=0.1)                               # bigote
        esc.add(esfera(0.17, PELO, 1), cadena(H_, mover(0, 0.07, 0.0), escala(1.0, 0.6, 0.95)), sesgo=0.01)
    else:
        for i in range(18):                                                                       # pelo blanco, largo y ralo (a los lados y detrás)
            a = (-1 if i % 2 else 1) * (0.95 + (i // 2) * 0.2)
            hx_, hz_ = 0.17 * math.sin(a), 0.15 * math.cos(a)
            largo = 0.32 + 0.12 * ((i * 7) % 3) / 2 + (0.18 if abs(a) > 1.2 else 0.0)
            sw = 0.03 * math.sin(t * 2 + i)
            esc.add(caja(0.018, largo, 0.018, PELO if i % 3 else tuple(v - 40 for v in PELO)), cadena(H_, mover(hx_, 0.12, hz_ - 0.02), rot_y(a), rot_x(0.15 + sw), rot_z(0.12 * math.sin(a)),
                                                           mover(0, -largo / 2, 0)), sesgo=0.0)
        esc.add(esfera(0.205, PELO, 1), cadena(H_, mover(0, 0.04, -0.03), escala(1.06, 0.85, 0.95)), sesgo=-0.01)   # pelo de la coronilla
    c = tuple((F_ @ np.array([0, 0.0, 0.0, 1.0]))[:3])
    return c, F_

def polvo(img, t, p=1.0, n=40, semilla=5, col=(196, 180, 150)):
    """polvo y tierra que caen del techo (2D)"""
    if p <= 0: return img
    import random as _r
    rr = _r.Random(semilla); d = ImageDraw.Draw(img)
    for i in range(n):
        x0 = rr.uniform(80, W - 80); v = rr.uniform(500, 1100); f = rr.uniform(0, 3)
        y = ((t + f) * v) % (H + 200) - 100
        s = rr.uniform(3, 9)
        d.rectangle((x0 + 10 * math.sin(t * 3 + i), y, x0 + 10 * math.sin(t * 3 + i) + s, y + s * 1.6), fill=tuple(int(c * (0.5 + 0.5 * p)) for c in col))
    return img


# =====================================================================================================
# ---------- LEYENDAS 5 (La Misa de las Ánimas): capilla colonial de pueblo andino en Nochebuena, bancas llenas de difuntos ----------
# Coordenadas: fachada en z=0 (por fuera mira a +z, grosor hasta z=-0.4); nave x=-IG_X..IG_X, z=-0.4..-IG_Z, techo a 7 m.
# Puerta doble x=-1.1..1.1 (alto 3.2). Pasillo central x=-0.8..0.8; bancas cada IG_PASO desde z=-2.6 hasta -12.5 (filas 0..9),
# mirando al altar (-z). Presbiterio elevado z<-14.2 con altar en z=-15.6 y retablo dorado al fondo.
#     esc = escena(niebla=((14, 12, 18), 6, 30), amb=0.1); L = iglesia(esc, velas=1.0)
#     cab = anima(esc, x, z_banca, t=t, gira=0.0)        # difunto sentado en una banca (gira=pi: mira hacia la puerta)
#     lucia(esc, pose, x, z, yaw)                         # la protagonista (ruana roja, pelo largo)
# =====================================================================================================
IG_X, IG_Z, IG_ALTO, IG_PASO = 4.6, 17.0, 7.0, 1.1
PIEDRA = (92, 86, 80)
CAL_IG = (168, 160, 146)
ORO = (176, 136, 58)
PIEL_ANIMA = (150, 160, 162)
LUTO = (30, 28, 34)
RUANA = (150, 34, 40)

def banca_z(fila):
    return -2.6 - fila * IG_PASO

def vela(esc, x, y, z, alto=0.3, r=0.035, llama=1.0, t=0.0, semilla=0):
    """vela blanca con llama (emite). Devuelve la posición de la llama."""
    _caja_en(esc, x - r, y, z - r, x + r, y + alto, z + r, (226, 220, 200))
    f = 0.75 + 0.25 * math.sin(t * 13 + semilla * 1.7) * math.sin(t * 7.3 + semilla)
    if llama > 0:
        h = 0.07 * (0.8 + 0.2 * f)
        esc.add(caja(r * 1.2, h, r * 1.2, tuple(int(v * llama) for v in (255, 200, 90))), mover(x, y + alto + h / 2 + 0.01, z), emite=True, sesgo=0.06)
        esc.add(caja(r * 0.6, h * 0.5, r * 0.6, tuple(int(v * llama) for v in (255, 250, 210))), mover(x, y + alto + h * 0.35, z), emite=True, sesgo=0.09)
    return (x, y + alto + 0.06, z)

def poinsettia(esc, x, y, z, s=1.0):
    """flor de Nochebuena en maceta (hojas rojas en estrella)"""
    _caja_en(esc, x - 0.14 * s, y, z - 0.14 * s, x + 0.14 * s, y + 0.25 * s, z + 0.14 * s, (120, 70, 40))
    for k in range(7):
        a = k * 2 * math.pi / 7
        esc.add(caja(0.09 * s, 0.03 * s, 0.26 * s, (190, 26, 34)), cadena(mover(x, y + 0.32 * s, z), rot_y(a), rot_x(-0.35), mover(0, 0, 0.12 * s)), sesgo=0.05)
    esc.add(esfera(0.07 * s, (60, 100, 50), 1), mover(x, y + 0.3 * s, z))

def iglesia(esc, velas=1.0, puerta=0.0, dia=0.0, t=0.0, exterior=True, filas=10, semilla=3):
    """capilla colonial de pueblo andino por dentro y por fuera (plaza empedrada, torre con campana, cerros).
    velas: luz de las velas del altar (0-1); puerta: 0 cerrada, 1 abierta. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    X, Z, A = IG_X, IG_Z, IG_ALTO
    # suelo de la nave en losas y paredes (fondo)
    esc.add(subdividir(plano(2 * X, Z, PIEDRA), 10), mover(0, 0, -0.4 - Z / 2 + 0.2), fondo=True)
    for i in range(int(Z / 1.0)):                                                              # alfombra roja del pasillo
        esc.add(plano(1.1, 1.0, (96, 24, 28)), mover(0, 0.012, -0.9 - i * 1.0), fondo=True, sesgo=5.0)
    esc.add(subdividir(pared(Z, A, CAL_IG), 8), cadena(mover(-X, 0, -0.4 - Z / 2), rot_y(math.pi / 2)), fondo=True)
    esc.add(subdividir(pared(Z, A, CAL_IG), 8), cadena(mover(X, 0, -0.4 - Z / 2), rot_y(-math.pi / 2)), fondo=True)
    esc.add(subdividir(pared(2 * X, A, CAL_IG), 6), mover(0, 0, -0.4 - Z), fondo=True)
    esc.add(subdividir(pared(2 * X, A, (70, 50, 40)), 6), cadena(mover(0, A, -0.4 - Z / 2), rot_x(math.pi / 2), escala(1, Z / A, 1), mover(0, -A / 2, 0)), fondo=True)
    for k in range(9):                                                                         # vigas del techo
        _caja_en(esc, -X, A - 0.35, -1.2 - k * 1.9, X, A - 0.05, -0.9 - k * 1.9, (56, 38, 28))
    # pilastras y ventanas altas (vidrio azul de noche)
    for k in range(5):
        zc = -2.2 - k * 3.2
        for s in (-1, 1):
            _caja_en(esc, s * X - 0.25 * s - 0.0, 0, zc - 0.35, s * X, A, zc + 0.35, (150, 142, 128))
            vz = zc - 1.6
            if vz > -Z + 0.5:
                vcol = tuple(int(lerp(a, b, dia)) for a, b in zip((40, 56, 100), (200, 190, 170)))
                _caja_en(esc, s * X - 0.06 * s, 3.6, vz - 0.45, s * X - 0.02 * s, 5.4, vz + 0.45, vcol, emite=True, sesgo=0.1)
                _caja_en(esc, s * X - 0.08 * s, 5.4, vz - 0.3, s * X - 0.03 * s, 5.7, vz + 0.3, vcol, emite=True, sesgo=0.1)
    # muro de la entrada (por dentro y por fuera) con la puerta doble
    _caja_en(esc, -X - 0.4, 0, -0.4, -1.1, A, 0.0, CAL_IG)
    _caja_en(esc, 1.1, 0, -0.4, X + 0.4, A, 0.0, CAL_IG)
    _caja_en(esc, -1.1, 3.2, -0.4, 1.1, A, 0.0, CAL_IG)
    for s in (-1, 1):                                                                          # hojas de la puerta
        Dm = cadena(mover(s * 1.1, 0, -0.05), rot_y(s * 1.45 * puerta))
        esc.add(caja(1.1, 3.2, 0.1, (84, 54, 34), base=True), cadena(Dm, mover(-s * 0.55, 0, 0)), sesgo=0.1)
        for j in range(3): esc.add(caja(0.9, 0.06, 0.12, (60, 38, 24)), cadena(Dm, mover(-s * 0.55, 0.6 + j * 1.0, 0)), sesgo=0.15)
    # presbiterio, altar, retablo dorado, cristo, velas y flores de Nochebuena
    zp = -14.2
    _caja_en(esc, -X, 0, -0.4 - Z, X, 0.45, zp, (112, 96, 84))
    _caja_en(esc, -X, 0, zp, X, 0.22, zp + 0.4, (112, 96, 84))
    _caja_en(esc, -1.3, 0.45, -16.0, 1.3, 1.45, -15.2, (210, 204, 190))                             # mantel del altar
    _caja_en(esc, -1.35, 1.0, -15.21, 1.35, 1.12, -15.17, ORO, sesgo=0.05)
    zr = -0.4 - Z + 0.12
    _caja_en(esc, -3.2, 0.45, zr - 0.05, 3.2, 6.6, zr + 0.1, (120, 88, 40))                          # retablo
    for i in range(4):
        for j in range(3):
            cx_, cy_ = -2.4 + i * 1.6, 1.6 + j * 1.7
            _caja_en(esc, cx_ - 0.6, cy_ - 0.7, zr + 0.1, cx_ + 0.6, cy_ + 0.7, zr + 0.18, ORO, sesgo=0.05)
            if not (i in (1, 2) and j >= 1):
                _caja_en(esc, cx_ - 0.35, cy_ - 0.55, zr + 0.18, cx_ + 0.35, cy_ + 0.45, zr + 0.22, (60, 40, 30), sesgo=0.06)   # nicho con santo
                _caja_en(esc, cx_ - 0.1, cy_ - 0.5, zr + 0.22, cx_ + 0.1, cy_ + 0.15, zr + 0.28, (150, 120, 100), sesgo=0.08)
                esc.add(esfera(0.09, (190, 160, 130), 1), mover(cx_, cy_ + 0.25, zr + 0.25), sesgo=0.08)
    _caja_en(esc, -0.08, 2.6, zr + 0.22, 0.08, 5.4, zr + 0.3, (50, 34, 24), sesgo=0.1)                   # cruz
    _caja_en(esc, -0.75, 4.5, zr + 0.22, 0.75, 4.66, zr + 0.3, (50, 34, 24), sesgo=0.1)
    _caja_en(esc, -0.1, 3.4, zr + 0.3, 0.1, 4.5, zr + 0.38, (190, 170, 150), sesgo=0.12)                 # el cristo
    esc.add(esfera(0.12, (190, 170, 150), 1), mover(0, 4.6, zr + 0.36), sesgo=0.12)
    for s in (-1, 1): segmento(esc, (s * 0.08, 4.45, zr + 0.34), (s * 0.68, 4.6, zr + 0.34), 0.04, 0.03, (190, 170, 150), n=4, sesgo=0.12)
    llamas = []
    for k in range(6):
        vx = -1.1 + k * 0.44
        llamas.append(vela(esc, vx, 1.45, -15.5, alto=0.35 + 0.12 * (k in (2, 3)), llama=velas, t=t, semilla=k))
    for s in (-1, 1):                                                                          # candelabros altos
        _caja_en(esc, s * 2.2 - 0.05, 0.45, -15.0 - 0.05, s * 2.2 + 0.05, 1.9, -15.0 + 0.05, ORO)
        llamas.append(vela(esc, s * 2.2, 1.9, -15.0, alto=0.4, r=0.05, llama=velas, t=t, semilla=7 + s))
        poinsettia(esc, s * 1.7, 0.45, -14.5); poinsettia(esc, s * 3.0, 0.45, -15.4, s=1.2)
    # bancas de madera a los dos lados del pasillo
    for f in range(filas):
        zb = banca_z(f)
        for s in (-1, 1):
            x0, x1 = (0.8, X - 0.4) if s > 0 else (-X + 0.4, -0.8)
            _caja_en(esc, x0, 0.42, zb - 0.22, x1, 0.48, zb + 0.22, (92, 60, 40))                   # asiento
            _caja_en(esc, x0, 0.48, zb + 0.2, x1, 1.0, zb + 0.26, (78, 50, 32))                       # respaldo (detrás, hacia +z)
            for xp in (x0 + 0.05, x1 - 0.05): _caja_en(esc, xp - 0.04, 0.0, zb - 0.22, xp + 0.04, 1.02, zb + 0.26, (66, 42, 28))
    # por fuera: plaza empedrada, fachada encalada con frontón y rosetón, torre con campana, cerros andinos
    if exterior:
        esc.add(subdividir(plano(120, 120, (70, 68, 66)), 24), mover(0, -0.01, 60.0), fondo=True)
        for i in range(10):
            for j in range(-4, 5):
                if (i + j) % 2: esc.add(plano(1.9, 1.9, (80, 76, 72)), mover(j * 2.0, 0.0, 1.2 + i * 2.0), fondo=True, sesgo=4.0)
        _caja_en(esc, -X - 0.4, 0, 0.0, -1.1, A, 0.25, (196, 190, 176))
        _caja_en(esc, 1.1, 0, 0.0, X + 0.4, A, 0.25, (196, 190, 176))
        _caja_en(esc, -1.1, 3.2, 0.0, 1.1, A, 0.25, (196, 190, 176))
        for k in range(5):                                                                     # frontón escalonado
            w_ = X + 0.4 - k * 1.0
            _caja_en(esc, -w_, A + k * 0.45, -0.3, w_, A + (k + 1) * 0.45, 0.25, (196, 190, 176))
        _caja_en(esc, -0.05, A + 2.25, 0.0, 0.05, A + 3.2, 0.12, (60, 50, 40)); _caja_en(esc, -0.35, A + 2.8, 0.0, 0.35, A + 2.9, 0.12, (60, 50, 40))
        luzr = 0.25 + 0.75 * velas
        esc.add(esfera(0.75, tuple(int(v * luzr) for v in (230, 170, 80)), 1), cadena(mover(0, 5.1, 0.24), escala(1, 1, 0.08)), emite=True, sesgo=0.1)
        _caja_en(esc, -1.35, 3.2, 0.25, 1.35, 3.45, 0.4, (150, 140, 126), sesgo=0.1)                  # arco de la puerta
        for s in (-1, 1): _caja_en(esc, s * 1.35 - 0.12, 0, 0.25, s * 1.35 + 0.12, 3.45, 0.4, (150, 140, 126), sesgo=0.1)
        tx = X + 0.4                                                                           # torre a la derecha
        _caja_en(esc, tx, 0, -2.4, tx + 2.6, 11.0, 0.25, (186, 180, 166))
        _caja_en(esc, tx + 0.5, 8.4, 0.25, tx + 2.1, 10.2, 0.27, (20, 18, 22), emite=True, sesgo=0.05)   # hueco del campanario
        esc.add(prisma(0.18, 0.42, 0.7, (120, 96, 50), n=8), mover(tx + 1.3, 9.8, 0.0), sesgo=0.1)        # campana
        _caja_en(esc, tx - 0.1, 11.0, -2.5, tx + 2.7, 11.3, 0.35, (150, 144, 130))
        esc.add(prisma(0.05, 1.5, 2.2, (120, 60, 46), n=4), cadena(mover(tx + 1.3, 13.4, -1.1), rot_y(math.pi / 4)), sesgo=0.1)
        for k in range(7):                                                                     # cerros de Boyacá
            cx = -70 + k * 24 + rr.uniform(-6, 6)
            esc.add(esfera(1.0, (30, 34, 44), 1), cadena(mover(cx, 0, -60), escala(rr.uniform(16, 26), rr.uniform(14, 24), 8)), sesgo=-5)
        for s in (-1, 1):                                                                      # casas bajas de la plaza
            for k in range(3):
                hx = s * (8.5 + k * 0.2); hz = 3.0 + k * 5.5
                _caja_en(esc, hx - 1.4 * (s < 0) - 0.0, 0, hz - 2.4, hx + 1.4 * (s > 0), 3.0, hz + 2.4, (176, 168, 150))
                _caja_en(esc, hx - 1.6 * (s < 0) - 0.2 * (s > 0), 3.0, hz - 2.6, hx + 1.6 * (s > 0) + 0.2 * (s < 0), 3.25, hz + 2.6, (128, 54, 40))
        if dia < 0.3: luna(esc, -14.0, 22.0, -50.0, r=2.6)
    L_ = []
    if velas > 0.02:
        L_.append(Luz((0, 2.4, -14.6), (255, 180, 100), 15.0, fuerza=1.1 * velas))
        L_.append(Luz((0, 3.0, -8.0), (255, 170, 100), 11.0, fuerza=0.55 * velas))
        L_.append(Luz((0, 2.5, -2.5), (240, 160, 100), 7.0, fuerza=0.3 * velas))
    L_.append(Luz((-6.0, 8.0, -6.0), (110, 130, 200), 20.0, fuerza=0.35 + 0.5 * dia))                  # luna por las ventanas
    if exterior: L_.append(Luz((-14.0, 20.0, 30.0), (130, 150, 210), 80.0, fuerza=0.6 + 0.4 * dia))
    if puerta > 0.05 and velas > 0.02: L_.append(Luz((0, 2.0, 1.5), (255, 176, 100), 7.0, fuerza=0.8 * puerta * velas))
    return L_

def cabeza_anima(esc, cab, u, gira=0.0, ojos=1.0, boca=0.0, mantilla=True, piel=PIEL_ANIMA, pelo=(26, 24, 26), t=0.0, mira=(0.0, 0.0)):
    """extra de la cabeza de un difunto: cara gris pálida, cuencas negras hundidas con una pupila blanca que brilla,
    labios grises, venas oscuras y mantilla negra (o pelo). gira: giro de la cabeza (rad, pi = mira hacia atrás);
    boca: 0 cerrada, 1 abierta. mira: (dx, dy) desplaza las pupilas. Devuelve la matriz de la cara."""
    HR = u(L["head"] * 0.75)
    H_ = cadena(cab, rot_y(gira))
    esc.add(esfera(HR * 1.04, piel, 1), cadena(H_, escala(0.9, 1.1, 0.95)))
    rx, ry, rz = HR * 0.9 * 1.04, HR * 1.1 * 1.04, HR * 0.95 * 1.04
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    k = HR / 0.1                                                                               # escala de los detalles
    for dx in (-1, 1):
        ox, oy = dx * 0.036 * k, 0.012 * k
        add(caja(0.05 * k, 0.04 * k, 0.008 * k, (4, 2, 6)), ox, oy, -0.003 * k, emite=True, sesgo=0.04)          # cuenca negra (óvalo)
        add(caja(0.034 * k, 0.058 * k, 0.008 * k, (4, 2, 6)), ox, oy - 0.004 * k, -0.002 * k, emite=True, sesgo=0.045)
        add(caja(0.062 * k, 0.016 * k, 0.008 * k, (92, 96, 108)), ox, oy - 0.036 * k, -0.003 * k, sesgo=0.035)   # ojera
        add(caja(0.007 * k, 0.05 * k, 0.006 * k, (20, 16, 22)), ox + dx * 0.004 * k, oy - 0.06 * k, 0.0, sesgo=0.05)  # lágrima negra
        if ojos > 0:
            g = tuple(int(v * ojos) for v in (230, 240, 255))
            add(caja(0.011 * k, 0.011 * k, 0.008 * k, g), ox + mira[0] * 0.01 * k, oy + mira[1] * 0.01 * k, 0.003 * k, emite=True, sesgo=0.08)
        add(caja(0.052 * k, 0.008 * k, 0.008 * k, (54, 52, 58)), ox, oy + 0.036 * k, 0.001 * k, rz_=-dx * 0.25, sesgo=0.07)   # ceja
        add(caja(0.005 * k, 0.045 * k, 0.005 * k, (86, 90, 104)), dx * 0.06 * k, -0.025 * k, 0.0, rz_=dx * 0.3, sesgo=0.05)  # pómulo hundido
    for j, (vx, vy, a) in enumerate(((-0.04, 0.07, 0.5), (0.05, -0.045, -0.7), (-0.055, -0.05, 0.9))):          # venas
        add(caja(0.003 * k, 0.03 * k, 0.004 * k, (76, 84, 112)), vx * k, vy * k, 0.0, rz_=a, sesgo=0.05)
    add(caja(0.014 * k, 0.04 * k, 0.012 * k, tuple(int(v * 0.88) for v in piel)), 0, -0.008 * k, 0.006 * k, sesgo=0.06)   # nariz
    hb = (0.01 + 0.045 * boca) * k
    add(caja(0.04 * k, hb + 0.01 * k, 0.008 * k, (96, 96, 104)), 0, -0.06 * k - hb / 2, -0.002 * k, sesgo=0.05)     # labios grises
    add(caja(0.03 * k, hb, 0.008 * k, (6, 2, 6)), 0, -0.06 * k - hb / 2, 0.001 * k, emite=True, sesgo=0.07)
    if mantilla:                                                                               # velo negro de encaje
        esc.add(esfera(HR * 1.14, (22, 20, 26), 1), cadena(H_, mover(0, HR * 0.12, -HR * 0.16), escala(0.98, 1.06, 0.98)), sesgo=-0.01)
        for s in (-1, 1):
            esc.add(caja(HR * 0.45, HR * 2.2, HR * 0.5, (22, 20, 26)), cadena(H_, mover(s * HR * 0.86, -HR * 0.7, -HR * 0.15), rot_z(s * 0.12)), sesgo=0.0)
        esc.add(caja(HR * 2.1, HR * 1.6, HR * 0.4, (22, 20, 26)), cadena(H_, mover(0, -HR * 0.9, -HR * 0.7)), sesgo=-0.02)
    else:
        esc.add(esfera(HR * 1.08, pelo, 1), cadena(H_, mover(0, HR * 0.3, -HR * 0.22), escala(1.0, 0.86, 0.95)), sesgo=-0.01)
    return H_

def anima(esc, x, z, yaw=math.pi, t=0.0, gira=0.0, ojos=1.0, boca=0.0, mujer=None, semilla=0, vela_=False, de_pie=False,
          p=None, mira=(0.0, 0.0), alto=1.0, ropa=None):
    """difunto de la Misa de las Ánimas, sentado en la banca de z (de cara al altar con yaw=pi) o de pie (de_pie=True, pose p).
    mujer: mantilla negra (por defecto alterna con la semilla). vela_: sostiene una vela encendida. Devuelve la matriz de la cara."""
    mujer = (semilla % 2 == 0) if mujer is None else mujer
    tonos = [LUTO, (40, 38, 46), (52, 44, 40), (36, 40, 48)]
    ropa = ropa or tonos[semilla % 4]
    caras = {}
    def extra(e, cab, u): caras["c"] = cabeza_anima(e, cab, u, gira=gira, ojos=ojos, boca=boca, mantilla=mujer, t=t, mira=mira)
    piel = tuple(int(v * (0.94 + 0.06 * ((semilla * 7) % 3) / 2)) for v in PIEL_ANIMA)
    if de_pie:
        humano(esc, p or dict(STAND, a1u=4, a2u=-4), x=x, z=z, yaw=yaw, ropa=ropa, piel=piel, pantalon=(26, 24, 28), cara="ninguna",
               extra_cabeza=extra, alto=alto)
    else:
        sentado(esc, x, z + 0.02 * math.cos(yaw), yaw=yaw, asiento=0.48, ropa=ropa, piel=piel, pantalon=(26, 24, 28), cara="ninguna",
                extra_cabeza=extra, brazos=(28, 70, 28, 70) if vela_ else (20, 40, 20, 40), alto=alto)
    if vela_:
        fx, fz = x + 0.28 * math.sin(yaw), z + 0.28 * math.cos(yaw)
        vela(esc, fx, 0.95 if not de_pie else 1.05, fz, alto=0.22, r=0.025, t=t, semilla=semilla)
    return caras.get("c")

def pelo_largo(col=(24, 18, 16)):
    """extra_cabeza para humano(): melena larga y oscura (Lucía)"""
    def f(e, cab, u):
        e.add(esfera(u(26), col, 1), cadena(cab, mover(0, u(6), -u(6)), escala(1.0, 0.95, 0.95)), sesgo=-0.01)
        e.add(caja(u(46), u(62), u(14), col), cadena(cab, mover(0, -u(26), -u(14))), sesgo=-0.01)
    return f

def lucia(esc, p, x, z, yaw=0.0, cara="neutral", y=0.0, sentada=False, muerta=False, t=0.0, gira=0.0):
    """Lucía (Leyenda 5): ruana roja de lana y melena oscura. muerta=True: piel de difunta y cuencas negras.
    Devuelve la matriz de la cabeza (o de la cara si muerta)."""
    caras = {}
    if muerta:
        def extra(e, cab, u):
            caras["c"] = cabeza_anima(e, cab, u, gira=gira, mantilla=False, pelo=(24, 18, 16), t=t)
            pelo_largo()(e, cab, u)
        piel, cara_ = PIEL_ANIMA, "ninguna"
    else:
        extra, piel, cara_ = pelo_largo(), (196, 150, 118), cara
    if sentada:
        cab = sentado(esc, x, z, yaw=yaw, ropa=RUANA, piel=piel, pantalon=(40, 36, 44), cara=cara_, extra_cabeza=extra, brazos=(20, 40, 20, 40))
    else:
        cab = humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=RUANA, piel=piel, pantalon=(40, 36, 44), cara=cara_, extra_cabeza=extra)
    return caras.get("c", cab)


# =====================================================================================================
# ---------- LEYENDAS 6 (La Xtabay): el monte de Yucatán de noche, camino blanco, albarradas y la ceiba ----------
# Coordenadas: camino blanco (sascab) a lo largo de z en x≈0 (ancho 3), albarradas de piedra en x=±ALB_X (hueco junto a la ceiba).
# Ceiba en CEIBA (tronco con espinas y copa plana en sombrilla); la Xtabay de pie delante del tronco en POS_XTABAY.
#     esc = escena(niebla=((16, 20, 30), 9, 55), amb=0.14); L = monte_yucatan(esc)
#     c, F = criatura_xtabay(esc, *POS_XTABAY, yaw=0.25, t=t, peina=1.0)   # c = centro de la cara (mundo)
#     cab, luz = campesino(esc, pose, x, z, yaw, farol=1.0)                    # Mateo (camisa blanca, sombrero de palma)
# =====================================================================================================
SASCAB = (176, 168, 146)
MONTE_SUELO = (40, 48, 32)
ALB_X = 2.3
CEIBA = (-4.6, -11.6)
POS_XTABAY = (-3.1, -9.9)
PIEL_XT = (238, 222, 208)
HUIPIL = (236, 232, 220)
BORDADOS = [(210, 40, 70), (40, 150, 80), (245, 190, 40), (60, 100, 200), (230, 90, 30)]

def ceiba(esc, x, z, alto=10.0, semilla=0, col=(112, 118, 100), copa=(30, 44, 30), espinas=True):
    """ceiba (yaxché): tronco recto y grueso con contrafuertes y espinas cónicas, ramas horizontales y copa plana en sombrilla"""
    h = alto * 0.62
    esc.add(prisma(0.78, 0.5, h, col, n=9), mover(x, h, z))
    for k in range(6):                                                                   # contrafuertes (raíces tabla)
        a = k * math.pi / 3 + semilla
        ry = math.pi / 2 - a
        for (hh, dd, rr) in ((1.0, 1.7, 0.95), (1.9, 0.9, 0.7)):
            esc.add(caja(0.11, hh, dd, tuple(v - 30 for v in col), base=True), cadena(mover(x + math.cos(a) * rr, 0, z + math.sin(a) * rr), rot_y(ry)))
    if espinas:
        for k in range(46):                                                              # espinas cónicas del tronco
            a = k * 2.399 + semilla; yy = 0.6 + (k * 0.37) % (h - 1.0)
            r = 0.78 - (0.28) * yy / h
            p0 = (x + math.cos(a) * r, yy, z + math.sin(a) * r)
            p1 = (x + math.cos(a) * (r + 0.16), yy + 0.03, z + math.sin(a) * (r + 0.16))
            segmento(esc, p0, p1, 0.045, 0.004, (88, 92, 76), n=4, sesgo=0.05)
    top = (x, h, z)
    for k in range(7):                                                                   # ramas casi horizontales y copa plana
        a = semilla + k * 2 * math.pi / 7 + 0.3 * math.sin(k * 1.7)
        Lr = 4.2 + 1.4 * math.sin(k * 2.3 + semilla)
        q = (x + math.cos(a) * Lr, h + 1.4 + 0.5 * math.sin(k * 1.1), z + math.sin(a) * Lr)
        segmento(esc, top, q, 0.34, 0.14, col, n=6)
        q2 = (q[0] + math.cos(a + 0.4) * 2.2, q[1] + 0.5, q[2] + math.sin(a + 0.4) * 2.2)
        segmento(esc, q, q2, 0.14, 0.06, col, n=5)
        for c_ in (q, q2):
            esc.add(esfera(1.7, copa, 1), cadena(mover(c_[0], c_[1] + 0.55, c_[2]), escala(1.5, 0.38, 1.3)), sesgo=-0.3)
    esc.add(esfera(3.0, copa, 1), cadena(mover(x, h + 2.2, z), escala(1.6, 0.35, 1.6)), sesgo=-0.3)

def albarrada(esc, x, z0, z1, hueco=None, semilla=0):
    """muro bajo de piedras apiladas en seco (Yucatán) a lo largo de z; hueco=(za, zb) sin piedras"""
    import random as _r
    rr = _r.Random(semilla); z = z0
    while z > z1:
        if not (hueco and hueco[1] <= z <= hueco[0]):
            g = rr.randint(104, 146); c = (g, g - 4, g - 14)
            esc.add(caja(0.5, rr.uniform(0.36, 0.5), 0.62, c, base=True), cadena(mover(x + rr.uniform(-0.05, 0.05), 0, z), rot_y(rr.uniform(-0.2, 0.2))))
            g = rr.randint(110, 156)
            esc.add(caja(0.42, 0.34, 0.5, (g, g - 6, g - 16), base=True), cadena(mover(x + rr.uniform(-0.06, 0.06), 0.42, z - 0.3), rot_y(rr.uniform(-0.3, 0.3))), sesgo=0.02)
        z -= 0.62

def espino(esc, x, z, s=1.0, semilla=0, col=(36, 30, 24), espina=(150, 140, 110)):
    """matorral de espinos del monte: ramas finas y retorcidas que salen del suelo, llenas de espinas"""
    for k in range(7):
        a = semilla + k * 0.9
        p0 = (x, 0.0, z)
        p1 = (x + math.cos(a) * 0.7 * s, (0.6 + 0.3 * math.sin(k * 2.1)) * s, z + math.sin(a) * 0.7 * s)
        p2 = (p1[0] + math.cos(a + 0.7) * 0.6 * s, p1[1] + 0.35 * s, p1[2] + math.sin(a + 0.7) * 0.6 * s)
        segmento(esc, p0, p1, 0.045 * s, 0.03 * s, col, n=4)
        segmento(esc, p1, p2, 0.03 * s, 0.012 * s, col, n=4)
        for j in range(4):
            f = (j + 1) / 5; P = tuple(p1[i] + (p2[i] - p1[i]) * f if j % 2 else p0[i] + (p1[i] - p0[i]) * f for i in range(3))
            Q = (P[0] + 0.12 * s * math.cos(a + 1.6 + j), P[1] + 0.06 * s, P[2] + 0.12 * s * math.sin(a + 1.6 + j))
            segmento(esc, P, Q, 0.014 * s, 0.002, espina, n=3, sesgo=0.03)

def monte_yucatan(esc, dia=0.0, luna_pos=(9.0, 16.0, -52.0), semilla=1, con_ceiba=True, camino=True):
    """el monte de Yucatán de noche: camino blanco, albarradas, matorral, palmas de huano y la ceiba. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(160, 160, MONTE_SUELO), 32), mover(0, 0, -40), fondo=True)
    if camino:
        for i in range(44):
            z = 14 - i * 2.0
            esc.add(plano(3.0 + 0.3 * math.sin(i * 1.3), 2.02, SASCAB), mover(0.2 * math.sin(i * 0.35), 0.01, z - 1.0), fondo=True, sesgo=6.0)
        albarrada(esc, -ALB_X, 12.0, -42.0, hueco=(-8.0, -13.0), semilla=semilla)
        albarrada(esc, ALB_X, 12.0, -42.0, semilla=semilla + 1)
    if con_ceiba: ceiba(esc, *CEIBA, semilla=0.4)
    for k in range(30):
        lado = -1 if k % 2 else 1
        mx, mz = lado * rr.uniform(3.2, 22), rr.uniform(-55, 10)
        if math.hypot(mx - CEIBA[0], mz - CEIBA[1]) < 3.2: continue
        mata(esc, mx, mz, r=rr.uniform(0.6, 1.4), col=(26 + rr.randint(0, 10), 38 + rr.randint(0, 10), 26))
    for k in range(9):
        lado = -1 if k % 2 else 1
        palma(esc, lado * rr.uniform(7, 26), rr.uniform(-60, -6), alto=rr.uniform(4.5, 7), semilla=k + 3, col=(18, 24, 20))
    for k in range(6):
        lado = 1 if k % 2 else -1
        mezquite(esc, lado * rr.uniform(5, 16), rr.uniform(-40, 4), alto=3.2, semilla=k, copa=(28, 40, 26))
    luz_cielo = 1.0 - dia
    if luz_cielo > 0.3 and luna_pos:
        luna(esc, *luna_pos, r=3.2); estrellas(esc, luna_pos, semilla=semilla)
    L_ = [Luz(tuple(np.array(luna_pos, float) * 0.5), (160, 180, 235), 90.0, fuerza=0.8 * luz_cielo + 0.1)]
    if dia > 0: L_.append(Luz((-20.0, 12.0, 30.0), (250, 180, 150), 80.0, fuerza=0.85 * dia))
    return L_

def criatura_xtabay(esc, x, z, yaw=0.0, y=0.0, t=0.0, peina=0.0, sonrisa=0.3, ojos=1.0, pelo_vivo=0.0, gira=0.0, alto=1.0,
                    mira=(0.0, 0.0), paso=None, flor=True, ropa=HUIPIL, cara_fn=None):
    """La Xtabay: mujer hermosa con huipil blanco bordado de flores y un pelo negro larguísimo (hasta las rodillas).
    peina: 0 brazos quietos, 1 se peina con la mano derecha. sonrisa: 0-1 (desde 0.7 enseña los dientes, demasiado ancha).
    ojos: brillo de los iris dorados. pelo_vivo: 0 pelo quieto, 1 el pelo se levanta y se mueve solo como tentáculos.
    gira: giro de la cabeza (rad). paso: fase de caminar (None = quieta).
    ropa: color del vestido (por defecto el huipil). cara_fn(esc, H_, t): dibuja otra cabeza en lugar de la cara humana
    (p. ej. la cara de caballo de la Siguanaba; el pelo largo se mantiene). Devuelve (centro de la cara, matriz de la cara)."""
    base = cadena(mover(x, y, z), rot_y(yaw), escala(alto))
    def P(lx, ly, lz): return tuple((base @ np.array([lx, ly, lz, 1.0]))[:3])
    sw = 0.0 if paso is None else math.sin(paso * 2 * math.pi)
    # vestido: huipil sobre el fustán, hasta los tobillos
    esc.add(prisma(0.2, 0.34, 1.42, ropa, n=9), cadena(base, mover(0, 1.42, 0), rot_z(0.03 * sw)))
    esc.add(caja(0.36, 0.42, 0.21, ropa, base=True), cadena(base, mover(0, 1.04, 0)), sesgo=0.01)
    for k in range(5):                                                                   # bordado del cuello (cuadrado de flores)
        bx = -0.12 + k * 0.06
        esc.add(caja(0.045, 0.045, 0.01, BORDADOS[k % 5]), cadena(base, mover(bx, 1.36, 0.108)), sesgo=0.05)
        esc.add(caja(0.03, 0.03, 0.01, BORDADOS[(k + 2) % 5]), cadena(base, mover(bx, 1.30, 0.108)), sesgo=0.05)
    for yb, rb, n in ((0.74, 0.268, 14), (0.1, 0.33, 16)):                              # bordados del huipil y del fustán
        for k in range(n):
            a = 2 * math.pi * k / n
            esc.add(caja(0.08, 0.07, 0.012, BORDADOS[k % 5]), cadena(base, mover(math.sin(a) * rb, yb, math.cos(a) * rb), rot_y(a)), sesgo=0.04)
    for lado in (-1, 1):                                                                 # pies descalzos asomando
        esc.add(caja(0.08, 0.05, 0.16, PIEL_XT), cadena(base, mover(lado * 0.09, 0.025, 0.2 + 0.08 * lado * sw)), sesgo=0.02)
    # brazos
    hom_i, hom_d = P(-0.2, 1.42, 0.0), P(0.2, 1.42, 0.0)
    if paso is None:
        ci, mi = P(-0.25, 1.13, 0.05), P(-0.2, 0.86, 0.13)
    else:
        ci, mi = P(-0.25, 1.13, 0.05 - 0.08 * sw), P(-0.22, 0.86, 0.06 - 0.16 * sw)
    ph = 0.5 + 0.5 * math.sin(t * 3.2)
    if peina > 0:
        cd = P(0.36, lerp(1.13, 1.42, peina), lerp(0.05, 0.02, peina))
        md = P(lerp(0.2, 0.2, peina), lerp(0.86, 1.62 - 0.42 * ph, peina), lerp(0.13, -0.02, peina))
    else:
        cd, md = P(0.25, 1.13, 0.05 + 0.08 * sw), P(0.2, 0.86, 0.13 + 0.16 * sw)
    for h_, c_, m_ in ((hom_i, ci, mi), (hom_d, cd, md)):
        segmento(esc, h_, c_, 0.045 * alto, 0.038 * alto, ropa, n=5)
        segmento(esc, c_, m_, 0.034 * alto, 0.026 * alto, PIEL_XT, n=5)
        esc.add(esfera(0.04 * alto, PIEL_XT, 1), mover(*m_))
    if peina > 0:                                                                        # peineta de carey en la mano
        esc.add(caja(0.12 * alto, 0.05 * alto, 0.02 * alto, (120, 70, 36)), cadena(mover(*md), rot_y(yaw)), sesgo=0.05)
    segmento(esc, P(0, 1.44, 0), P(0, 1.56, 0.01), 0.045 * alto, 0.04 * alto, PIEL_XT, n=5)
    # cabeza y cara
    H_ = cadena(base, mover(0, 1.67, 0.01), rot_y(gira), rot_z(0.06 * math.sin(t * 0.7)))
    if cara_fn is not None:
        cara_fn(esc, H_, t)
    else:
        esc.add(esfera(0.11, PIEL_XT, 1), cadena(H_, escala(0.9, 1.12, 0.95)))
        rx, ry, rz = 0.099, 0.123, 0.104
        def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
        def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
            esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
        for dx in (-1, 1):
            ox, oy = dx * 0.036, 0.014
            add(caja(0.05, 0.026, 0.008, (12, 6, 8)), ox, oy, -0.002, emite=True, sesgo=0.035)                  # ojo almendrado oscuro
            add(caja(0.024, 0.024, 0.008, tuple(int(v * (0.35 + 0.65 * ojos)) for v in (255, 214, 96))), ox + mira[0] * 0.008, oy + mira[1] * 0.004, 0.002, emite=True, sesgo=0.07)
            add(caja(0.008, 0.018, 0.008, (8, 4, 4)), ox + mira[0] * 0.008, oy + mira[1] * 0.004, 0.005, emite=True, sesgo=0.09)       # pupila de gato
            add(caja(0.05, 0.008, 0.008, (14, 10, 12)), ox, oy + 0.012, 0.002, rz_=-dx * 0.12, sesgo=0.08)   # delineado / pestañas
            add(caja(0.012, 0.006, 0.008, (14, 10, 12)), ox + dx * 0.027, oy + 0.016, 0.002, rz_=-dx * 0.6, sesgo=0.08)
            add(caja(0.044, 0.006, 0.006, (30, 20, 20)), ox, oy + 0.032, 0.001, rz_=-dx * 0.22, sesgo=0.07)  # cejas finas y arqueadas
            add(caja(0.03, 0.012, 0.004, (236, 190, 180)), dx * 0.05, -0.03, -0.001, sesgo=0.03)             # mejillas
        add(caja(0.014, 0.036, 0.01, tuple(int(v * 0.93) for v in PIEL_XT)), 0, -0.012, 0.004, sesgo=0.06)    # nariz
        ancho = 0.022 + 0.026 * sonrisa
        hb = 0.008 + 0.018 * max(0.0, sonrisa - 0.6)
        my = -0.052
        add(caja(ancho * 2, 0.012 + hb, 0.008, (170, 26, 46)), 0, my, 0.0, sesgo=0.06)                         # labios rojos
        for dx in (-1, 1): add(caja(0.016, 0.008, 0.008, (170, 26, 46)), dx * (ancho + 0.004), my + 0.004 + 0.006 * sonrisa, 0.0, rz_=dx * 0.5, sesgo=0.06)
        if sonrisa > 0.6:
            add(caja(ancho * 1.8, hb + 0.004, 0.008, (20, 6, 8)), 0, my, 0.002, emite=True, sesgo=0.08)
            add(caja(ancho * 1.7, hb * 0.55, 0.008, (246, 244, 236)), 0, my + hb * 0.25, 0.004, sesgo=0.1)  # dientes
    # pelo: casquete negro y mechones larguísimos que enmarcan la cara (vivos con pelo_vivo)
    PELO = (16, 12, 14)
    esc.add(esfera(0.118, PELO, 1), cadena(H_, mover(0, 0.03, -0.022), escala(0.96, 1.02, 1.0)), sesgo=-0.01)
    for dx in (-1, 1):                                                                   # raya en medio: dos bandas de pelo sobre la frente
        esc.add(caja(0.09, 0.03, 0.02, PELO), cadena(H_, mover(dx * 0.045, 0.098, 0.068), rot_x(-0.75), rot_z(dx * 0.35)), sesgo=0.02)
    N = 26
    for i in range(N):
        a = math.pi + (i / (N - 1) - 0.5) * 2 * 2.25                                         # alrededor de la nuca, hasta las sienes
        frente = math.cos(a) > 0.2
        hx_, hz_ = 0.108 * math.sin(a), 0.1 * math.cos(a) - 0.01
        largo = (0.9 if frente else 1.15) * (1.0 + 0.35 * pelo_vivo)
        out = 0.12 + (0.05 if frente else 0.0) + pelo_vivo * (1.0 + 0.5 * math.sin(t * 2.6 + i * 1.7))
        M = cadena(H_, mover(hx_, 0.05, hz_), rot_y(a), rot_x(-out))
        Ls = largo / 3
        for j in range(3):
            c_ = PELO if (i + j) % 3 else (34, 26, 30)
            esc.add(caja(0.038, Ls * 1.04, 0.014, c_), cadena(M, mover(0, -Ls / 2, 0)), sesgo=0.0 if not frente else 0.03)
            bend = 0.04 * math.sin(t * 1.5 + i) + pelo_vivo * 0.7 * math.sin(t * 4.2 + i * 0.9 + j * 1.3)
            M = cadena(M, mover(0, -Ls, 0), rot_x(-bend), rot_z(pelo_vivo * 0.4 * math.sin(t * 3 + i + j)))
    if flor and cara_fn is None:                                                                             # flor roja de tulipán (hibisco) en el pelo
        for k in range(5):
            a = k * 2 * math.pi / 5
            esc.add(esfera(0.026, (220, 30, 60), 1), cadena(H_, mover(-0.1 + 0.02 * math.cos(a), 0.07 + 0.02 * math.sin(a), 0.04), escala(1, 1, 0.5)), sesgo=0.05)
        esc.add(esfera(0.012, (250, 210, 60), 0), cadena(H_, mover(-0.1, 0.07, 0.055)), sesgo=0.07)
    c = tuple((H_ @ np.array([0, 0.0, 0.1, 1.0]))[:3])
    return c, H_

def campesino(esc, p, x, z, yaw=0.0, cara="neutral", sonrisa=0.0, farol=None, sombrero=True, y=0.0,
              camisa=(222, 218, 204), pantalon=(64, 62, 70), piel=(170, 122, 88)):
    """campesino de Yucatán (Mateo): camisa blanca, sombrero de palma y farol opcional. sonrisa > 0: sonrisa boba (hechizado).
    Devuelve (cabeza, luz del farol o None)."""
    def extra(e, cab, u):
        if sombrero: sombrero_llanero((206, 184, 128))(e, cab, u)
        if sonrisa > 0:
            HR = u(L["head"] * 0.75)
            e.add(caja(u(13) * (0.6 + 0.4 * sonrisa), u(2) + u(2.5) * sonrisa, u(3), (40, 14, 14)), cadena(cab, mover(0, -u(15), HR * 0.86)), sesgo=0.08)
            e.add(caja(u(11) * (0.6 + 0.4 * sonrisa), u(1.4) * sonrisa, u(3), (236, 230, 216)), cadena(cab, mover(0, -u(14) + u(0.8) * sonrisa, HR * 0.88)), sesgo=0.09)
            for dx in (-1, 1): e.add(caja(u(4), u(2), u(3), (40, 14, 14)), cadena(cab, mover(dx * u(7.5) * (0.6 + 0.4 * sonrisa), -u(13.5), HR * 0.85), rot_z(dx * 0.6)), sesgo=0.08)
    cab = humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=camisa, piel=piel, pantalon=pantalon, cara=cara, pelo=(28, 22, 18), extra_cabeza=extra)
    if farol is None: return cab, None
    s = 1.75 / 3.06; u = lambda v: v / 100 * s
    a = math.radians(p.get("a2u", 0))
    hx, hy, hz = u(26), 0.98 - 0.5 * (1 - math.cos(a)) * 0.6, 0.55 * math.sin(a) * 0.6
    px = x + hx * math.cos(yaw) + hz * math.sin(yaw); pz = z - hx * math.sin(yaw) + hz * math.cos(yaw)
    esc.add(caja(0.1, 0.16, 0.1, (40, 36, 30)), mover(px, y + hy - 0.12, pz))
    esc.add(caja(0.075, 0.1, 0.075, tuple(int(v * max(0.15, farol)) for v in (255, 214, 130))), mover(px, y + hy - 0.12, pz), emite=True, sesgo=0.05)
    luz = Luz((px, y + hy, pz), (255, 196, 120), 7.0, fuerza=0.95 * farol) if farol > 0.05 else None
    return cab, luz

def rotulo_corto(img, nombre, pais, regla=None, p=1.0, y=230, t=0.0, col_regla=(255, 214, 0)):
    """rótulo del fotograma 0 en 2 líneas (aprendizaje del 10/12/2026): NOMBRE en rojo con UNA bandera pequeña al lado
    y la regla corta en amarillo debajo. Sin 'LA LEYENDA DE'."""
    if p <= 0: return img
    d = ImageDraw.Draw(img)
    s = 0.6 + 0.4 * min(1.0, p)
    bw = int(112 * s); gap = int(26 * s)
    fs = 156
    while fs > 70 and d.textlength(tr(nombre), font=font(int(fs * s))) + bw + gap > W - 80: fs -= 4
    tw = d.textlength(tr(nombre), font=font(int(fs * s)))
    x0 = W / 2 - (tw + gap + bw) / 2
    d.text((x0, y), tr(nombre), font=font(int(fs * s)), fill=(235, 36, 36), anchor="lm", stroke_width=12, stroke_fill=(0, 0, 0))
    bandera(img, pais, x0 + tw + gap, y - int(bw / 3), bw, ondea=1.0, t=t)
    if regla:
        fs = 84
        while fs > 44 and d.textlength(tr(regla), font=font(int(fs * s))) > W - 80: fs -= 2
        d.text((W / 2, y + 118 * s), tr(regla), font=font(int(fs * s)), fill=col_regla, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    return img


# =====================================================================================================
# ---------- LEYENDAS 7 (Grýla): granja de Islandia en Nochebuena, nieve, aurora, la giganta y los trece muchachos de Yule ----------
# Coordenadas: como rancho(): fachada en z=0 (mira a +z), casa x=-3.5..3.5, z=-4.25..0, muros de 2,7 m y tejado a dos aguas
# (cumbrera a lo largo de z, a 4,4 m) cubierto de turba y nieve. Ventana x=VEN_X0..VEN_X1, y=VEN_Y0..VEN_Y1 con una vela en
# la repisa de dentro (POS_VELA_IS); puerta x=-1.8..-0.8. Dentro: mesa, estufa de leña, catre y un arbolito de Navidad.
#     esc = escena(niebla=((18, 24, 44), 10, 60), amb=0.15); L = granja_islandia(esc, vela_on=1.0, t=t)
#     cabeza_gryla(esc, H, t=t)                  # cara de la giganta (H = matriz de la cabeza, mira a +z local)
#     criatura_gryla(esc, x, z, yaw, alto=4.2)   # cuerpo entero con saco
#     cabeza_duende(esc, x, y, z, yaw, semilla)  # uno de los trece muchachos de Yule (cara asomada a la ventana)
# =====================================================================================================
NIEVE_IS = (170, 180, 206)
ROJO_IS = (150, 40, 36)
PINO_IS = (168, 128, 88)
TURBA = (58, 62, 40)
PIEL_GRY = (178, 160, 128)
POS_VELA_IS = (VEN_X0 + 0.22, VEN_Y0, -0.2)

BANDERAS["IS"] = ("h", [(2, 82, 156)], [1])

def _cruz_nordica(img, x, y, w, h):
    """cruz nórdica de Islandia (roja con borde blanco) sobre el fondo azul ya pintado"""
    d = ImageDraw.Draw(img)
    cx = int(w * 0.36); cy = h // 2
    for half, col in ((int(h * 0.2), (255, 255, 255)), (int(h * 0.11), (220, 30, 50))):
        d.rectangle((x + cx - half, y, x + cx + half, y + h), fill=col)
        d.rectangle((x, y + cy - half, x + w, y + cy + half), fill=col)

_bandera_base = bandera
def bandera(img, pais, x, y, w, ondea=0.0, t=0.0):
    """como antes, con la cruz nórdica para Islandia"""
    if pais != "IS": return _bandera_base(img, pais, x, y, w, ondea, t)
    h = int(w * 2 / 3)
    from PIL import Image as _I
    fl = _I.new("RGB", (w, h), (2, 82, 156)); _cruz_nordica(fl, 0, 0, w, h)
    if ondea:
        a = np.asarray(fl).copy(); out = np.zeros_like(a)
        for i in range(w):
            dy = int(ondea * h * 0.06 * math.sin(i / w * 2 * math.pi + t * 4))
            out[:, i] = np.roll(a[:, i], dy, axis=0)
        fl = _I.fromarray(out)
    img.paste(fl, (int(x), int(y)))
    ImageDraw.Draw(img).rectangle((x - 3, y - 3, x + w + 3, y + h + 3), outline=(0, 0, 0), width=6)
    return h

def arbolito(esc, x, y, z, s=1.0, t=0.0, luces=1.0):
    """arbolito de Navidad: tres conos verdes con lucecitas de colores (emiten)"""
    for k, (r1, hh, yy) in enumerate(((0.42, 0.6, 0.75), (0.32, 0.5, 1.1), (0.2, 0.42, 1.42))):
        esc.add(prisma(0.02 * s, r1 * s, hh * s, (34, 84, 46), n=8), mover(x, y + yy * s, z))
    _caja_en(esc, x - 0.05 * s, y, z - 0.05 * s, x + 0.05 * s, y + 0.17 * s, z + 0.05 * s, (90, 60, 40))
    cols = [(255, 60, 60), (255, 210, 60), (80, 200, 255), (120, 255, 120)]
    for i in range(16):
        a = i * 2.4; hy = 0.25 + (i % 8) * 0.13
        r = 0.4 * (1 - (hy - 0.15) / 1.4) * s
        on = 0.5 + 0.5 * math.sin(t * 4 + i * 1.3)
        c = tuple(int(v * (0.35 + 0.65 * on) * luces) for v in cols[i % 4])
        esc.add(caja(0.045 * s, 0.045 * s, 0.045 * s, c), mover(x + math.cos(a) * r, y + hy * s + 0.15 * s, z + math.sin(a) * r), emite=True, sesgo=0.06)
    esc.add(caja(0.08 * s, 0.08 * s, 0.03 * s, (255, 220, 80)), mover(x, y + 1.66 * s, z), emite=True, sesgo=0.08)

def aurora(esc, t=0.0, z=-50.0, y=22.0, ancho=90.0, fuerza=1.0):
    """aurora boreal: cortinas verdes que ondulan en el cielo (emite="cielo": no les afecta la niebla)"""
    for i in range(46):
        x = -ancho / 2 + i * ancho / 45
        o = math.sin(i * 0.35 + t * 0.6) * 4.0
        h = 7 + 4 * math.sin(i * 0.5 + t * 0.9) ** 2
        g = 0.45 + 0.55 * math.sin(i * 0.27 + t * 1.3) ** 2
        c = tuple(int(v * g * fuerza) for v in (60, 220, 140))
        esc.add(caja(ancho / 44, h, 0.5, c), mover(x, y + o, z + 6 * math.sin(i * 0.2)), emite="cielo", sesgo=-40)
        c2 = tuple(int(v * g * fuerza) for v in (120, 60, 160))
        esc.add(caja(ancho / 44, h * 0.35, 0.5, c2), mover(x, y + o + h * 0.65, z - 0.5 + 6 * math.sin(i * 0.2)), emite="cielo", sesgo=-41)

def granja_islandia(esc, vela_on=1.0, puerta=0.0, dia=0.0, t=0.0, semilla=2, con_aurora=True, arbol=True, luna_pos=(-12.0, 15.0, -52.0)):
    """granja islandesa de madera pintada de rojo con tejado de turba nevado, en un valle con montañas nevadas.
    vela_on: vela de la ventana y quinqué (0-1); puerta: 0 cerrada, 1 abierta. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(160, 160, NIEVE_IS), 32), mover(0, 0, -40), fondo=True)
    for i in range(14):                                                                              # sendero pisado hasta la puerta
        esc.add(plano(1.4, 1.02, (140, 146, 170)), mover(-1.3 + 0.15 * math.sin(i * 0.8), 0.01, 0.6 + i * 1.0), fondo=True, sesgo=6.0)
    _frente(esc, -0.25, 0.0, ROJO_IS)
    _frente(esc, -0.3, -0.25, PINO_IS)
    _caja_en(esc, -3.5, 0, -4.25, 3.5, 2.7, -4.0, ROJO_IS)
    _caja_en(esc, -3.5, 0, -4.25, -3.25, 2.7, 0.0, ROJO_IS)
    _caja_en(esc, 3.25, 0, -4.25, 3.5, 2.7, 0.0, ROJO_IS)
    _caja_en(esc, -3.25, 0.01, -4.0, 3.25, 2.7, -3.95, PINO_IS)
    _caja_en(esc, -3.25, 0.01, -4.0, -3.2, 2.7, -0.3, PINO_IS)
    _caja_en(esc, 3.2, 0.01, -4.0, 3.25, 2.7, -0.3, PINO_IS)
    _caja_en(esc, -3.25, 0.0, -4.0, 3.25, 0.02, -0.3, (110, 80, 56))                                  # suelo de tablas
    for k in range(12):                                                                              # tablas de la fachada (listones)
        lx = -3.4 + k * 0.62
        if -1.85 < lx < -0.75 or VEN_X0 - 0.1 < lx < VEN_X1 + 0.1: continue
        _caja_en(esc, lx, 0.0, 0.0, lx + 0.04, 2.7, 0.03, (118, 30, 28), sesgo=0.05)
    # hastial (triángulo) delante y detrás, escalonado, y tejado a dos aguas de turba con nieve encima
    for zz, col in ((0.0, ROJO_IS), (-4.25, ROJO_IS)):
        for i in range(7):
            w = 7.0 * (1 - (i + 0.5) / 7)
            _caja_en(esc, -w / 2, 2.7 + i * 0.24, zz - 0.25, w / 2, 2.7 + (i + 1) * 0.24, zz, col)
    _caja_en(esc, -3.25, 2.69, -4.0, 3.25, 2.72, -0.25, (92, 66, 46))                                 # techo por dentro
    ang = math.atan2(1.7, 3.6)
    for lado in (-1, 1):
        R = cadena(mover(lado * 1.8, 3.55, -2.1), rot_z(-lado * ang))
        esc.add(caja(4.2, 0.3, 4.9, TURBA), R)
        esc.add(caja(4.25, 0.14, 4.95, (226, 232, 244)), cadena(R, mover(0, 0.2, 0)), sesgo=0.02)
        for k in range(9):                                                                           # carámbanos en el alero
            esc.add(caja(0.04, 0.22 + 0.1 * (k % 3), 0.04, (210, 226, 250)), cadena(R, mover(lado * 2.05, -0.25, -2.3 + k * 0.55)), sesgo=0.05)
    # marco y repisa de la ventana (blancos), puerta de madera
    for (x0, y0, z0, x1, y1, z1) in ((VEN_X0 - 0.1, VEN_Y0 - 0.08, -0.36, VEN_X1 + 0.1, VEN_Y0, 0.12),
                                     (VEN_X0 - 0.12, VEN_Y1, -0.05, VEN_X1 + 0.12, VEN_Y1 + 0.1, 0.06)):
        _caja_en(esc, x0, y0, z0, x1, y1, z1, (226, 222, 214), sesgo=0.1)
    for vx in (VEN_X0 - 0.12, VEN_X1):
        _caja_en(esc, vx, VEN_Y0, -0.05, vx + 0.12, VEN_Y1, 0.06, (226, 222, 214), sesgo=0.1)
    D_ = cadena(mover(-1.8, 0, -0.12), rot_y(-1.5 * puerta))
    esc.add(caja(1.0, 2.1, 0.08, (60, 70, 84), base=True), cadena(D_, mover(0.5, 0, 0)), sesgo=0.15)
    for k in range(4): esc.add(caja(0.04, 2.0, 0.1, (46, 54, 66), base=True), cadena(D_, mover(0.15 + k * 0.24, 0.05, 0)), sesgo=0.2)
    esc.add(esfera(0.12, (40, 90, 50), 1), cadena(D_, mover(0.5, 1.5, 0.1), escala(1, 1, 0.3)), sesgo=0.2)   # corona de Navidad
    esc.add(caja(0.08, 0.06, 0.04, (220, 40, 40)), cadena(D_, mover(0.5, 1.38, 0.14)), sesgo=0.25)
    # dentro: mesa con quinqué, estufa, catre con manta de lana, arbolito, vela en la ventana
    li = vela_on
    _caja_en(esc, -2.3, 0.0, -3.0, -0.9, 0.76, -2.2, (110, 76, 50))
    _caja_en(esc, -2.35, 0.72, -3.05, -0.85, 0.78, -2.15, (130, 92, 60), sesgo=0.05)
    _caja_en(esc, -0.75, 0.0, -2.85, -0.35, 0.48, -2.45, (96, 66, 44)); _caja_en(esc, -0.4, 0.48, -2.85, -0.35, 1.0, -2.45, (96, 66, 44))
    vela(esc, -1.6, 0.78, -2.6, alto=0.2, r=0.04, llama=li, t=t, semilla=3)
    _caja_en(esc, -3.15, 0.0, -1.6, -2.55, 0.9, -1.0, (34, 32, 32)); _caja_en(esc, -3.0, 0.9, -1.4, -2.9, 2.7, -1.3, (30, 28, 28))
    _caja_en(esc, -2.56, 0.2, -1.45, -2.54, 0.45, -1.15, tuple(int(v * max(0.2, li)) for v in (255, 120, 40)), emite=True, sesgo=0.1)
    _caja_en(esc, 1.4, 0.0, -3.9, 3.15, 0.45, -2.9, (110, 80, 56))
    for k in range(5): _caja_en(esc, 1.4, 0.45, -3.9 + k * 0.2, 3.15, 0.52, -3.7 + k * 0.2, [(200, 200, 196), (150, 40, 40), (200, 200, 196), (40, 60, 110), (200, 200, 196)][k], sesgo=0.05)
    if arbol: arbolito(esc, 2.5, 0.0, -1.3, s=1.0, t=t, luces=max(0.3, li))
    vela(esc, POS_VELA_IS[0], POS_VELA_IS[1], POS_VELA_IS[2], alto=0.24, r=0.045, llama=li, t=t, semilla=1)
    # fuera: montañas nevadas, rocas, una cerca de piedra, nieve en el suelo
    for k in range(7):
        cx = -70 + k * 24 + rr.uniform(-6, 6); hh = rr.uniform(14, 24)
        esc.add(esfera(1.0, (46, 52, 74), 1), cadena(mover(cx, 0, -72), escala(rr.uniform(14, 20), hh, 8)), sesgo=-5)
        esc.add(esfera(1.0, (176, 186, 210), 1), cadena(mover(cx, hh * 0.62, -71), escala(rr.uniform(6, 9), hh * 0.42, 6)), sesgo=-6)
    for k in range(14):
        lado = -1 if k % 2 else 1
        g = rr.randint(40, 60)
        esc.add(esfera(rr.uniform(0.3, 0.8), (g, g + 2, g + 10), 1), cadena(mover(lado * rr.uniform(4.5, 22), 0.1, rr.uniform(-32, 10)), escala(1.3, 0.6, 1.0)))
    for k in range(18):
        x = 4.5 + 0.0 * k; z = 10.0 - k * 1.1
        g = rr.randint(70, 96)
        esc.add(caja(0.5, rr.uniform(0.4, 0.6), 1.0, (g, g, g + 8), base=True), mover(x + rr.uniform(-0.1, 0.1), 0, z), sesgo=0.02)
        esc.add(caja(0.52, 0.06, 1.02, (220, 228, 242), base=True), mover(x, 0.5, z), sesgo=0.05)
    luz_cielo = 1.0 - dia
    if luz_cielo > 0.3:
        if luna_pos: luna(esc, *luna_pos, r=2.4); estrellas(esc, luna_pos, semilla=semilla)
        if con_aurora: aurora(esc, t=t, fuerza=luz_cielo)
    L_ = [Luz((-6.0, 8.0, -26.0), (150, 175, 235), 90.0, fuerza=0.75 * luz_cielo + 0.1),
          Luz((0.0, 12.0, 20.0), (120, 200, 170), 60.0, fuerza=0.25 * luz_cielo)]                        # reflejo verde de la aurora
    if li > 0.02:
        L_.append(Luz((-1.6, 1.4, -2.5), (255, 186, 110), 6.5, fuerza=1.0 * li))
        L_.append(Luz((POS_VELA_IS[0], 1.35, -0.45), (255, 190, 110), 2.6, fuerza=0.8 * li))
        L_.append(Luz(((VEN_X0 + VEN_X1) / 2, 1.2, 0.9), (255, 176, 100), 2.6, fuerza=0.5 * li))
    if dia > 0: L_.append(Luz((-20.0, 14.0, 30.0), (240, 190, 200), 80.0, fuerza=0.75 * dia))
    return L_

def nieve(img, t, n=90, semilla=7, p=1.0, viento=60.0):
    """copos de nieve que caen (2D, delante de todo)"""
    if p <= 0: return img
    import random as _r
    rr = _r.Random(semilla); d = ImageDraw.Draw(img)
    for i in range(n):
        x0 = rr.uniform(-100, W + 100); v = rr.uniform(90, 260); f = rr.uniform(0, 20); s = rr.uniform(3, 9)
        y = ((t + f) * v) % (H + 100) - 50
        x = (x0 + (t + f) * viento + 25 * math.sin(t * 1.5 + i)) % (W + 200) - 100
        g = int(200 + 55 * (s / 9))
        d.ellipse((x - s, y - s, x + s, y + s), fill=(g, g, min(255, g + 10)))
    return img

def cabeza_gryla(esc, H_, t=0.0, ojos=1.0, sonrisa=0.6, boca=0.0, mira=(0.0, 0.0)):
    """cara de Grýla (giganta de los montes): cabeza de ~0,9 m, nariz larga y ganchuda con verrugas, cejas enormes,
    ojos pequeños que brillan amarillo-verdes, boca ancha de dientes torcidos con dos colmillos, orejas puntiagudas,
    cuernos cortos y una melena gris enmarañada con nieve. H_ = matriz de la cabeza (la cara mira a +z local).
    Devuelve el centro de la cara (mundo)."""
    PIEL, ARR, PELO = PIEL_GRY, (130, 100, 76), (86, 84, 88)
    esc.add(esfera(0.4, PIEL, 1), cadena(H_, escala(0.95, 1.12, 0.92)))
    rx, ry, rz = 0.37, 0.43, 0.36
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def Q(xl, yl, dz=0.0): return tuple((H_ @ np.array([xl, yl, S(xl, yl) + dz, 1.0]))[:3])
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    esc.add(esfera(0.2, PIEL, 1), cadena(H_, mover(0, -0.3, 0.17), escala(1.1, 0.75, 0.9)), sesgo=0.01)     # mandíbula y barbilla salidas
    for dx in (-1, 1):
        ox, oy = dx * 0.13, 0.07
        add(caja(0.15, 0.1, 0.02, (14, 6, 6)), ox, oy, -0.01, emite=True, sesgo=0.04)                      # cuencas hundidas
        add(caja(0.08, 0.08, 0.02, tuple(int(v * ojos) for v in (240, 236, 80))), ox + mira[0] * 0.02, oy + mira[1] * 0.01, 0.0, emite=True, sesgo=0.07)
        add(caja(0.022, 0.06, 0.02, (8, 4, 2)), ox + mira[0] * 0.02, oy + mira[1] * 0.01, 0.008, emite=True, sesgo=0.09)   # pupila de cabra
        add(caja(0.19, 0.05, 0.05, (96, 74, 60)), ox, oy + 0.085, 0.015, rz_=-dx * 0.32, sesgo=0.08)        # cejas pobladas, fruncidas
        add(caja(0.12, 0.02, 0.02, ARR), ox, oy - 0.075, 0.0, rz_=dx * 0.1, sesgo=0.05)                    # bolsas
        add(caja(0.016, 0.13, 0.015, ARR), dx * 0.14, -0.15, 0.0, rz_=dx * 0.35, sesgo=0.05)               # surcos de la boca
        # orejas puntiagudas
        esc.add(caja(0.05, 0.3, 0.14, PIEL), cadena(H_, mover(dx * 0.37, 0.06, -0.02), rot_z(-dx * 0.7), mover(0, 0.1, 0)), sesgo=0.0)
        # cuernos cortos y retorcidos
        p0 = tuple((H_ @ np.array([dx * 0.17, 0.4, 0.05, 1.0]))[:3]); p1 = tuple((H_ @ np.array([dx * 0.3, 0.6, -0.02, 1.0]))[:3])
        p2 = tuple((H_ @ np.array([dx * 0.42, 0.66, 0.1, 1.0]))[:3])
        segmento(esc, p0, p1, 0.07, 0.045, (120, 104, 84), n=5, sesgo=0.02); segmento(esc, p1, p2, 0.045, 0.01, (150, 134, 110), n=4, sesgo=0.03)
    for j in range(3):                                                                               # arrugas de la frente
        add(caja(0.26 - 0.04 * j, 0.012, 0.012, ARR), 0, 0.24 + j * 0.04, 0.0, sesgo=0.05)
    # nariz larga y ganchuda, con verrugas
    n0, n1, n2 = Q(0, 0.08, 0.0), Q(0, -0.07, 0.17), Q(0, -0.14, 0.13)
    segmento(esc, n0, n1, 0.06, 0.05, tuple(int(v * 0.95) for v in PIEL), n=5, sesgo=0.08)
    segmento(esc, n1, n2, 0.05, 0.02, tuple(int(v * 0.9) for v in PIEL), n=4, sesgo=0.09)
    for (vx, vy, vz) in ((0.04, -0.02, 0.12), (-0.03, -0.08, 0.17), (0.15, -0.06, 0.0), (-0.17, 0.2, 0.0)):
        esc.add(esfera(0.022, (150, 120, 92), 0), cadena(H_, mover(vx, vy, S(vx, vy) + vz)), sesgo=0.1)
    # boca ancha: labios oscuros, dientes torcidos amarillos y dos colmillos de abajo
    ancho = 0.13 + 0.07 * sonrisa
    my = -0.24
    hb = 0.03 + 0.03 * sonrisa + 0.12 * boca
    add(caja(ancho * 2, hb, 0.02, (30, 10, 10)), 0, my, -0.005, emite=True, sesgo=0.05)
    add(caja(ancho * 2.1, 0.022, 0.02, (120, 70, 66)), 0, my + hb / 2 + 0.01, 0.0, sesgo=0.06)
    nd = 9
    for i in range(nd):
        xl = -ancho + (i + 0.5) * 2 * ancho / nd
        curva = 0.03 * (xl / ancho) ** 2 * sonrisa
        if i % 3 != 1: add(caja(2 * ancho / nd * 0.75, 0.035, 0.016, (214, 196, 120)), xl, my + hb / 2 - 0.016 + curva, 0.006, rz_=0.15 * math.sin(i * 2.1), sesgo=0.08)
        if i % 4 != 2: add(caja(2 * ancho / nd * 0.7, 0.03, 0.016, (200, 180, 110)), xl, my - hb / 2 + 0.014 + curva, 0.006, rz_=0.2 * math.sin(i * 1.3), sesgo=0.08)
    for dx in (-1, 1):
        b0 = Q(dx * ancho * 0.72, my - hb / 2, 0.02); b1 = Q(dx * ancho * 0.8, my + hb / 2 + 0.07, 0.04)
        segmento(esc, b0, b1, 0.024, 0.006, (232, 220, 170), n=4, sesgo=0.1)
    # melena gris enmarañada, larga, con nieve
    esc.add(esfera(0.42, PELO, 1), cadena(H_, mover(0, 0.1, -0.08), escala(1.02, 1.0, 0.95)), sesgo=-0.01)
    N = 30
    for i in range(N):
        a = math.pi + (i / (N - 1) - 0.5) * 2 * 2.3
        hx_, hz_ = 0.38 * math.sin(a), 0.34 * math.cos(a) - 0.05
        largo = 0.9 + 0.35 * ((i * 7) % 4) / 3
        M = cadena(H_, mover(hx_, 0.2, hz_), rot_y(a), rot_x(-0.25 - 0.1 * math.sin(i)))
        Ls = largo / 3
        for j in range(3):
            c_ = PELO if (i + j) % 3 else (60, 58, 62)
            esc.add(caja(0.09, Ls * 1.05, 0.04, c_), cadena(M, mover(0, -Ls / 2, 0)), sesgo=0.0)
            M = cadena(M, mover(0, -Ls, 0), rot_x(-0.1 * math.sin(t * 1.2 + i + j)), rot_z(0.25 * math.sin(i * 1.7 + j)))
    for k in range(10):                                                                              # copos pegados al pelo
        a = k * 2.1
        esc.add(caja(0.03, 0.03, 0.03, (236, 240, 250)), cadena(H_, mover(0.36 * math.sin(a), 0.32 + 0.1 * math.cos(a * 1.3), 0.3 * math.cos(a) - 0.05)), sesgo=0.1)
    return tuple((H_ @ np.array([0, 0.0, 0.3, 1.0]))[:3])

def criatura_gryla(esc, x, z, yaw=0.0, y=0.0, alto=4.2, t=0.0, ojos=1.0, sonrisa=0.6, boca=0.0, inclina=0.0, mano=0.0,
                   saco=True, paso=None, gira=0.0):
    """Grýla de cuerpo entero: giganta encorvada con harapos de piel, brazos largos de dedos huesudos y un saco a la espalda.
    inclina: 0 erguida, 1 agachada hacia delante. mano: 0 brazo colgando, 1 brazo derecho estirado hacia delante.
    Devuelve (centro de la cara, matriz de la cabeza)."""
    s = alto / 4.2
    base = cadena(mover(x, y, z), rot_y(yaw), escala(s))
    sw = 0.0 if paso is None else math.sin(paso * 2 * math.pi)
    HARAPO, PIEL_C = (64, 52, 44), (78, 64, 52)
    esc.add(prisma(0.55, 0.95, 2.2, HARAPO, n=8), cadena(base, mover(0, 2.2, 0), rot_z(0.03 * sw)))
    for k in range(10):                                                                              # flecos de la falda
        a = k * 2 * math.pi / 10
        esc.add(caja(0.26, 0.4, 0.05, (54, 44, 38)), cadena(base, mover(0.93 * math.sin(a), 0.15, 0.93 * math.cos(a)), rot_y(a), rot_x(0.15)), sesgo=0.01)
    for lado in (-1, 1):                                                                             # pezuñas
        esc.add(caja(0.24, 0.14, 0.32, (40, 34, 30)), cadena(base, mover(lado * 0.3, 0.07, 0.4 + 0.15 * lado * sw)))
    T_ = cadena(base, mover(0, 2.1, 0), rot_x(0.35 + 0.7 * inclina))
    esc.add(caja(1.15, 1.15, 0.75, PIEL_C, base=True), T_)
    esc.add(prisma(0.5, 0.75, 0.6, (90, 76, 62), n=8), cadena(T_, mover(0, 1.25, 0)), sesgo=0.01)       # capa de piel en los hombros
    if saco:
        esc.add(esfera(0.7, (120, 96, 64), 1), cadena(T_, mover(0, 0.55, -0.75), escala(1.0, 1.2, 0.8)))
        segmento(esc, tuple((T_ @ np.array([-0.4, 1.1, 0.1, 1]))[:3]), tuple((T_ @ np.array([0.0, 1.3, -0.9, 1]))[:3]), 0.06 * s, 0.06 * s, (80, 62, 40), n=4)
    for lado in (-1, 1):
        hom = tuple((T_ @ np.array([lado * 0.62, 1.05, 0.0, 1]))[:3])
        st = mano if lado == 1 else 0.0
        cod = tuple((T_ @ np.array([lado * 0.78, 0.4 + 0.5 * st, 0.25 + 0.6 * st, 1]))[:3])
        mun = tuple((T_ @ np.array([lado * 0.7, -0.35 + 1.15 * st, 0.4 + 1.3 * st, 1]))[:3])
        segmento(esc, hom, cod, 0.17 * s, 0.13 * s, PIEL_C, n=5)
        segmento(esc, cod, mun, 0.12 * s, 0.09 * s, PIEL_GRY, n=5)
        dirm = np.array(mun) - np.array(cod); dirm /= np.linalg.norm(dirm) + 1e-9
        for f in range(4):                                                                           # dedos largos y huesudos
            off = np.array([math.cos(yaw), 0, -math.sin(yaw)]) * (f - 1.5) * 0.07 * s
            d0 = np.array(mun) + off
            d1 = d0 + dirm * 0.32 * s + np.array([0, -0.08 * s, 0])
            d2 = d1 + dirm * 0.2 * s + np.array([0, -0.12 * s, 0])
            segmento(esc, tuple(d0), tuple(d1), 0.035 * s, 0.026 * s, PIEL_GRY, n=4)
            segmento(esc, tuple(d1), tuple(d2), 0.026 * s, 0.008 * s, (60, 50, 40), n=4)
    H_ = cadena(T_, mover(0, 1.6, 0.25), rot_x(-0.35 - 0.6 * inclina), rot_y(gira), rot_z(0.05 * math.sin(t * 0.7)))
    c = cabeza_gryla(esc, H_, t=t, ojos=ojos, sonrisa=sonrisa, boca=boca)
    return c, H_

def cabeza_duende(esc, x, y, z, yaw=math.pi, s=1.0, t=0.0, semilla=0, ojos=1.0, andres=False, sonrisa=1.0):
    """una cara de los trece muchachos de Yule (jólasveinar) asomada: gorro de lana puntiagudo, nariz larga, barba,
    ojos que brillan y una sonrisa de dientes. andres=True: la cara de Andrés (gorro de lana redondo, sin barba)."""
    import random as _r
    rr = _r.Random(semilla)
    H_ = cadena(mover(x, y, z), rot_y(yaw), rot_z(0.18 * math.sin(semilla * 1.9) + 0.04 * math.sin(t * 2 + semilla)), escala(s))
    piel = (186, 140, 104) if andres else (rr.randint(196, 226), rr.randint(160, 184), rr.randint(140, 160))
    if andres: piel = (176, 168, 166)
    esc.add(esfera(0.14, piel, 1), cadena(H_, escala(0.95, 1.08, 0.95)))
    rz = 0.13
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        zz = rz * math.sqrt(max(0.0, 1 - (xl / 0.13) ** 2 - (yl / 0.15) ** 2))
        esc.add(m, cadena(H_, mover(xl, yl, zz + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    for dx in (-1, 1):
        add(caja(0.05, 0.04, 0.01, (12, 6, 6)), dx * 0.045, 0.03, -0.002, emite=True, sesgo=0.04)
        add(caja(0.03, 0.03, 0.01, tuple(int(v * ojos) for v in ((255, 250, 220) if andres else (255, 220, 90)))), dx * 0.045, 0.03, 0.004, emite=True, sesgo=0.07)
        add(caja(0.01, 0.016, 0.01, (6, 2, 2)), dx * 0.045, 0.03, 0.008, emite=True, sesgo=0.09)
        add(caja(0.05, 0.012, 0.01, (60, 40, 30)), dx * 0.045, 0.065, 0.004, rz_=-dx * 0.35, sesgo=0.08)
    nl = 0.05 if andres else rr.uniform(0.07, 0.12)
    add(caja(0.03, 0.03, nl, tuple(int(v * 0.9) for v in piel)), 0, -0.01, nl / 2 - 0.01, sesgo=0.08)
    an = 0.04 + 0.03 * sonrisa
    add(caja(an * 2, 0.025 + 0.015 * sonrisa, 0.01, (26, 8, 8)), 0, -0.075, 0.0, emite=True, sesgo=0.06)
    add(caja(an * 1.8, 0.012, 0.01, (236, 228, 200)), 0, -0.07, 0.004, sesgo=0.09)
    if andres:
        gorro_lana((120, 40, 36))(esc, H_, lambda v: v / 100 * 0.48)
    else:
        col = [(90, 90, 100), (60, 84, 60), (120, 92, 54), (70, 80, 110)][semilla % 4]
        esc.add(prisma(0.01, 0.15, 0.32, col, n=8), cadena(H_, mover(0, 0.36, -0.02), rot_z(0.3 * math.sin(semilla))), sesgo=0.02)
        esc.add(prisma(0.15, 0.15, 0.04, (210, 206, 196), n=10), cadena(H_, mover(0, 0.08, -0.02)), sesgo=0.03)
        barba = (rr.randint(200, 236),) * 3 if semilla % 3 else (130, 110, 90)
        esc.add(esfera(0.12, barba, 1), cadena(H_, mover(0, -0.12, 0.06), escala(1.0, 1.2, 0.6)), sesgo=-0.01)
        add(caja(an * 2, 0.025 + 0.015 * sonrisa, 0.01, (26, 8, 8)), 0, -0.075, 0.03, emite=True, sesgo=0.1)    # boca por delante de la barba
        add(caja(an * 1.8, 0.012, 0.01, (236, 228, 200)), 0, -0.07, 0.034, sesgo=0.12)
    return H_

def andres(esc, p, x, z, yaw=0.0, cara="neutral", y=0.0):
    """Andrés, pastor chileno: chaqueta de lana marrón y gorro de lana rojo. Devuelve la cabeza."""
    return humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=(110, 74, 50), piel=(186, 140, 104), pantalon=(40, 44, 60), cara=cara,
                  pelo=(30, 24, 20), extra_cabeza=gorro_lana((120, 40, 36)))


# =====================================================================================================
# ---------- LEYENDAS 8 (La Tunda): manglar del Pacífico colombiano (Tumaco) de noche, potrillo, la Tunda con pata de molinillo ----------
# Coordenadas: agua en y=0; canal libre a lo largo de z entre x=-ancho..ancho; mangles a los lados y al fondo.
# Orilla de lodo de la Tunda en POS_TUNDA (a la izquierda del canal, mirando hacia +x).
#     esc = escena(niebla=((10, 22, 28), 8, 46), amb=0.14); L = manglar(esc)
#     canoa(esc, x, z, yaw, farol=1.0)            # potrillo (canoa de un tronco) con farol en la proa; devuelve (M, luz)
#     criatura_tunda(esc, x, z, yaw, t=t, sonrisa, ojos, llama, verdad)   # la Tunda con la cara de la esposa
#     pescador(esc, pose, x, z, yaw, y=0.12, sonrisa=0)                   # Wilson, pescador de Tumaco
#     celular_sms(img, "Mi amor", ["¿Ya vienes?", …], p, t)               # celular 2D con el mensaje
# =====================================================================================================
AGUA_MG = (12, 30, 36)
LODO_MG = (40, 34, 26)
TRONCO_MG = (78, 64, 50)
HOJA_MG = (22, 42, 28)
PIEL_TUNDA = (156, 108, 80)
VESTIDO_T = (236, 196, 64)
PANO_T = (204, 40, 66)
POS_TUNDA = (-3.3, -9.0)

def mangle(esc, x, z, alto=4.2, semilla=0, col=TRONCO_MG, copa=HOJA_MG, raices=8):
    """mangle rojo: tronco que nace a ~1,2 m sobre el agua de una maraña de raíces zancudas en arco y copa densa"""
    import random as _r
    rr = _r.Random(semilla * 7 + 1)
    yb = 1.25 * alto / 4.2
    top = (x + rr.uniform(-0.3, 0.3), alto * 0.82, z + rr.uniform(-0.3, 0.3))
    segmento(esc, (x, yb, z), top, 0.13, 0.08, col, n=6)
    for k in range(raices):                                                              # raíces zancudas en arco
        a = semilla + k * 2 * math.pi / raices + rr.uniform(-0.25, 0.25)
        R = rr.uniform(0.9, 1.6)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(x, yb, z), (x + ca * R * 0.4, yb + 0.22, z + sa * R * 0.4), (x + ca * R * 0.8, yb * 0.6, z + sa * R * 0.8), (x + ca * R, -0.05, z + sa * R)]
        for i in range(3):
            segmento(esc, pts[i], pts[i + 1], 0.06 - i * 0.008, 0.052 - i * 0.008, tuple(v - 8 * i for v in col), n=4)
    for k in range(3):                                                                   # ramas y copa
        a = semilla + k * 2.1
        q = (top[0] + math.cos(a) * 1.3, top[1] + 0.5, top[2] + math.sin(a) * 1.3)
        segmento(esc, top, q, 0.07, 0.04, col, n=4)
        esc.add(esfera(1.2, copa, 1), cadena(mover(q[0], q[1] + 0.3, q[2]), escala(1.3, 0.7, 1.3)), sesgo=-0.3)
        if k < 2:                                                                        # raíz aérea que cuelga
            segmento(esc, q, (q[0] + 0.1, 0.0, q[2] + 0.1), 0.025, 0.02, col, n=3)
    esc.add(esfera(1.5, tuple(v + 4 for v in copa), 1), cadena(mover(top[0], top[1] + 0.9, top[2]), escala(1.4, 0.65, 1.4)), sesgo=-0.3)

def manglar(esc, dia=0.0, luna_pos=(-9.0, 14.0, -50.0), semilla=1, ancho=3.0, orilla=True):
    """el manglar de Tumaco de noche: canal de agua quieta, mangles a los dos lados, luna reflejada. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    agua = tuple(int(lerp(a, b, dia)) for a, b in zip(AGUA_MG, (70, 84, 86)))
    esc.add(subdividir(plano(160, 160, agua), 32), mover(0, 0, -40), fondo=True)
    luz_cielo = 1.0 - dia
    if luz_cielo > 0.3 and luna_pos:                                                     # reflejo de la luna: rayitas brillantes
        for i in range(26):
            zz = -6 - i * 1.6; xx = luna_pos[0] * (6 + i * 1.6) / 50 + rr.uniform(-0.4, 0.4)
            g = int(150 - 3 * i)
            esc.add(plano(rr.uniform(0.3, 1.0), 0.08, (g, g + 6, g + 20)), mover(xx, 0.01, zz), emite=True, fondo=True, sesgo=3.0)
    if orilla:
        x0, z0 = POS_TUNDA
        esc.add(subdividir(plano(2.6, 2.4, LODO_MG), 2), mover(x0 - 0.5, 0.06, z0), fondo=True, sesgo=4.0)
    for lado in (-1, 1):
        z = 12.0
        while z > -52:
            mx = lado * (ancho + rr.uniform(0.6, 2.4))
            if not (lado < 0 and abs(z - POS_TUNDA[1]) < 1.4):
                mangle(esc, mx, z, alto=rr.uniform(3.6, 5.2), semilla=rr.randint(0, 99))
            if rr.random() < 0.6: mangle(esc, lado * (ancho + rr.uniform(3.5, 7.0)), z - 1.2, alto=rr.uniform(4.0, 6.0), semilla=rr.randint(0, 99))
            z -= rr.uniform(2.2, 3.2)
    for k in range(8):                                                                   # el fondo del canal se cierra
        mangle(esc, rr.uniform(-6, 6), rr.uniform(-58, -52), alto=rr.uniform(5, 7), semilla=k + 50)
    if luz_cielo > 0.3 and luna_pos:
        luna(esc, *luna_pos, r=3.0); estrellas(esc, luna_pos, semilla=semilla)
    L_ = [Luz(tuple(np.array(luna_pos, float) * 0.5), (150, 180, 230), 90.0, fuerza=0.8 * luz_cielo + 0.1)]
    if dia > 0: L_.append(Luz((15.0, 12.0, 25.0), (240, 190, 160), 80.0, fuerza=0.85 * dia))
    return L_

def canoa(esc, x, z, yaw=0.0, y=0.0, farol=None, largo=3.4, col=(92, 60, 38)):
    """potrillo: canoa de un solo tronco, con un farol en la proa (hacia +z local). Devuelve (matriz, luz del farol o None)"""
    M = cadena(mover(x, y, z), rot_y(yaw))
    oscuro = tuple(int(v * 0.6) for v in col)
    esc.add(caja(0.5, 0.1, largo, oscuro, base=True), cadena(M, mover(0, -0.04, 0)))
    for s in (-1, 1):
        esc.add(caja(0.07, 0.3, largo, col, base=True), cadena(M, mover(s * 0.27, -0.06, 0)), sesgo=0.02)
    for s in (-1, 1):                                                                    # puntas de proa y popa
        p0 = (0, 0.06, s * largo / 2); p1 = (0, 0.16, s * (largo / 2 + 0.55))
        P0 = tuple((M @ np.array([*p0, 1.0]))[:3]); P1 = tuple((M @ np.array([*p1, 1.0]))[:3])
        segmento(esc, P0, P1, 0.26, 0.05, col, n=6)
        esc.add(caja(0.5, 0.3, 0.06, col, base=True), cadena(M, mover(0, -0.06, s * largo / 2)), sesgo=0.02)
    esc.add(caja(0.5, 0.05, 0.25, col), cadena(M, mover(0, 0.12, -largo * 0.3)), sesgo=0.03)   # banco
    if farol is None: return M, None
    P = tuple((M @ np.array([0, 0.36, largo / 2 - 0.15, 1.0]))[:3])
    esc.add(caja(0.14, 0.2, 0.14, (40, 36, 30)), mover(*P))
    esc.add(caja(0.1, 0.13, 0.1, tuple(int(v * max(0.12, farol)) for v in (255, 214, 130))), mover(*P), emite=True, sesgo=0.05)
    return M, (Luz((P[0], P[1] + 0.1, P[2]), (255, 196, 120), 7.0, fuerza=0.95 * farol) if farol > 0.05 else None)

def pescador(esc, p, x, z, yaw=0.0, y=0.12, cara="neutral", sonrisa=0.0, camisa=(64, 120, 170), pantalon=(54, 52, 48),
             piel=(104, 70, 50), gorra_=True, ojos_luz=0.0):
    """Wilson, pescador de Tumaco: camiseta azul gastada, gorra. sonrisa > 0: sonrisa demasiado ancha (ya no es él).
    ojos_luz > 0: los ojos brillan (dorados). Devuelve la cabeza."""
    def extra(e, cab, u):
        if gorra_:
            e.add(prisma(u(19), u(19), u(9), (200, 196, 186), n=8), cadena(cab, mover(0, u(19), 0)), sesgo=0.1)
            e.add(caja(u(30), u(2), u(16), (200, 196, 186)), cadena(cab, mover(0, u(11), u(14))), sesgo=0.15)
        HR = u(L["head"] * 0.75)
        if ojos_luz > 0:
            for dx in (-1, 1):
                e.add(caja(u(6), u(4), u(3), tuple(int(v * ojos_luz) for v in (255, 214, 96))), cadena(cab, mover(dx * u(12), u(4), HR * 0.97)), emite=True, sesgo=0.1)
        if sonrisa > 0:
            e.add(caja(u(15) * (0.6 + 0.4 * sonrisa), u(2) + u(3) * sonrisa, u(3), (30, 10, 10)), cadena(cab, mover(0, -u(15), HR * 0.86)), sesgo=0.08)
            e.add(caja(u(13) * (0.6 + 0.4 * sonrisa), u(1.6) * sonrisa, u(3), (240, 236, 222)), cadena(cab, mover(0, -u(14) + u(0.8) * sonrisa, HR * 0.88)), sesgo=0.09)
            for dx in (-1, 1): e.add(caja(u(4), u(2), u(3), (30, 10, 10)), cadena(cab, mover(dx * u(8.5) * (0.6 + 0.4 * sonrisa), -u(13.5), HR * 0.85), rot_z(dx * 0.6)), sesgo=0.08)
    return humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=camisa, piel=piel, pantalon=pantalon, cara=cara, pelo=(20, 16, 14), extra_cabeza=extra)

def criatura_tunda(esc, x, z, yaw=0.0, y=0.06, t=0.0, sonrisa=0.3, ojos=1.0, gira=0.0, llama=0.0, verdad=0.0, paso=None, alto=1.0):
    """La Tunda con la forma de la esposa: mujer de pañoleta roja y vestido amarillo. La pierna derecha es una PATA DE MOLINILLO
    (palo de madera con anillos y una bola tallada) que asoma bajo el vestido. llama 0-1: la mano derecha arriba, llamando.
    verdad 0-1: la cara se tuerce (el ojo derecho, que nunca parpadea, crece y brilla; la sonrisa se abre demasiado; la piel se apaga).
    Devuelve (centro de la cara, matriz de la cara)."""
    base = cadena(mover(x, y, z), rot_y(yaw), escala(alto))
    def P(lx, ly, lz): return tuple((base @ np.array([lx, ly, lz, 1.0]))[:3])
    sw = 0.0 if paso is None else math.sin(paso * 2 * math.pi)
    piel = tuple(int(lerp(a, b, verdad)) for a, b in zip(PIEL_TUNDA, (120, 112, 100)))
    # vestido hasta media pantorrilla, con flores
    esc.add(prisma(0.19, 0.33, 1.08, VESTIDO_T, n=9), cadena(base, mover(0, 1.42, 0), rot_z(0.03 * sw)))
    esc.add(caja(0.36, 0.42, 0.21, VESTIDO_T, base=True), cadena(base, mover(0, 1.04, 0)), sesgo=0.01)
    for k in range(12):
        a = 2 * math.pi * k / 12
        esc.add(caja(0.07, 0.07, 0.012, (220, 60, 40) if k % 2 else (40, 120, 70)), cadena(base, mover(math.sin(a) * 0.29, 0.55, math.cos(a) * 0.29), rot_y(a)), sesgo=0.04)
    # piernas: la izquierda humana, la derecha de molinillo
    esc.add(prisma(0.045, 0.04, 0.34, piel), cadena(base, mover(-0.09, 0.36, 0.06 * sw)))
    esc.add(caja(0.08, 0.05, 0.17, piel), cadena(base, mover(-0.09, 0.025, 0.04 + 0.06 * sw)), sesgo=0.02)
    MAD = (120, 84, 52)
    mx, mz = 0.1, -0.06 * sw
    segmento(esc, P(mx, 0.36, mz), P(mx, 0.1, mz), 0.022, 0.02, MAD, n=5)
    for yy in (0.3, 0.24, 0.18):                                                         # anillos tallados
        esc.add(prisma(0.04, 0.04, 0.025, (150, 108, 66), n=8), cadena(base, mover(mx, yy, mz)), sesgo=0.02)
    esc.add(esfera(0.06, MAD, 1), cadena(base, mover(mx, 0.07, mz), escala(1, 0.9, 1)), sesgo=0.02)   # bola del molinillo
    for k in range(4):                                                                   # aspas de la bola
        a = k * math.pi / 2
        esc.add(caja(0.02, 0.09, 0.02, (90, 62, 38)), cadena(base, mover(mx + 0.055 * math.cos(a), 0.07, mz + 0.055 * math.sin(a))), sesgo=0.03)
    # brazos
    hom_i, hom_d = P(-0.2, 1.42, 0.0), P(0.2, 1.42, 0.0)
    ci, mi = P(-0.25, 1.13, 0.05 - 0.08 * sw), P(-0.2, 0.86, 0.13 - 0.12 * sw)
    if llama > 0:
        ph = math.sin(t * 7.0)
        cd = P(lerp(0.25, 0.34, llama), lerp(1.13, 1.5, llama), lerp(0.05, 0.16, llama))
        md = P(lerp(0.2, 0.3, llama), lerp(0.86, 1.78 + 0.05 * ph, llama), lerp(0.13, 0.26 + 0.07 * ph, llama))
    else:
        cd, md = P(0.25, 1.13, 0.05 + 0.08 * sw), P(0.2, 0.86, 0.13 + 0.12 * sw)
    for h_, c_, m_ in ((hom_i, ci, mi), (hom_d, cd, md)):
        segmento(esc, h_, c_, 0.045, 0.038, VESTIDO_T, n=5)
        segmento(esc, c_, m_, 0.034, 0.026, piel, n=5)
        esc.add(esfera(0.042, piel, 1), mover(*m_))
    segmento(esc, P(0, 1.44, 0), P(0, 1.56, 0.01), 0.045, 0.04, piel, n=5)
    # cabeza
    H_ = cadena(base, mover(0, 1.67, 0.01), rot_y(gira), rot_z(0.05 * math.sin(t * 0.7) + 0.12 * verdad))
    esc.add(esfera(0.11, piel, 1), cadena(H_, escala(0.92, 1.1, 0.95)))
    rx, ry, rz = 0.101, 0.121, 0.104
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    parp = 1.0 if ((t + 0.9) % 1.7) < 0.12 else 0.0                                               # el ojo izquierdo parpadea; el derecho, nunca
    for dx in (-1, 1):
        ox, oy = dx * 0.037, 0.014
        if dx < 0:
            g = 1.0
            if parp:
                add(caja(0.05, 0.01, 0.008, tuple(int(v * 0.8) for v in piel)), ox, oy, 0.0, sesgo=0.08); continue
            iris = tuple(int(v * (0.3 + 0.4 * ojos)) for v in (255, 214, 96))
        else:
            g = 1.0 + 0.6 * verdad
            iris = tuple(int(v * (0.45 + 0.55 * ojos)) for v in (255, 200, 70))
        add(caja(0.05 * g, 0.03 * g, 0.008, (246, 240, 226)), ox, oy, -0.002, sesgo=0.035)                     # blanco del ojo
        add(caja(0.025 * g, 0.025 * g, 0.008, iris), ox, oy, 0.002, emite=dx > 0, sesgo=0.07)
        add(caja(0.01 * g, 0.012 * g, 0.008, (8, 4, 4)), ox, oy, 0.005, emite=True, sesgo=0.09)
        add(caja(0.05, 0.008, 0.008, (16, 10, 10)), ox, oy + 0.018 * g, 0.002, rz_=-dx * 0.1, sesgo=0.08)       # párpado
        add(caja(0.044, 0.007, 0.006, (24, 16, 14)), ox, oy + 0.034 + 0.01 * (g - 1), 0.001, rz_=-dx * 0.22, sesgo=0.07)  # ceja
    add(caja(0.026, 0.03, 0.014, tuple(int(v * 0.88) for v in piel)), 0, -0.014, 0.006, sesgo=0.06)                # nariz
    ancho = 0.024 + 0.03 * sonrisa + 0.02 * verdad
    hb = 0.008 + 0.02 * max(0.0, sonrisa - 0.6) + 0.01 * verdad
    my = -0.054
    add(caja(ancho * 2, 0.014 + hb, 0.008, (120, 50, 50)), 0, my, 0.0, sesgo=0.06)                               # labios
    for dx in (-1, 1): add(caja(0.016, 0.008, 0.008, (120, 50, 50)), dx * (ancho + 0.004), my + 0.004 + 0.007 * sonrisa, 0.0, rz_=dx * 0.5, sesgo=0.06)
    if sonrisa > 0.55:
        add(caja(ancho * 1.8, hb + 0.004, 0.008, (20, 6, 8)), 0, my, 0.002, emite=True, sesgo=0.08)
        add(caja(ancho * 1.7, hb * 0.55, 0.008, (246, 244, 236)), 0, my + hb * 0.25, 0.004, sesgo=0.1)            # dientes
    for dx in (-1, 1):                                                                    # aretes de argolla dorada
        esc.add(prisma(0.018, 0.018, 0.012, (230, 186, 60), n=6), cadena(H_, mover(dx * 0.1, -0.045, -0.005), rot_z(math.pi / 2)), sesgo=0.05)
    # pañoleta (turbante) roja anudada
    esc.add(esfera(0.12, PANO_T, 1), cadena(H_, mover(0, 0.05, -0.02), escala(0.98, 0.9, 1.0)), sesgo=-0.01)
    esc.add(esfera(0.1, (232, 186, 40), 1), cadena(H_, mover(0, 0.12, -0.02), escala(1.0, 0.6, 1.05)), sesgo=0.0)
    esc.add(caja(0.21, 0.035, 0.02, (232, 186, 40)), cadena(H_, mover(0, 0.075, 0.085), rot_x(-0.5)), sesgo=0.03)
    esc.add(esfera(0.045, PANO_T, 1), cadena(H_, mover(0.03, 0.17, 0.03)), sesgo=0.02)           # nudo
    c = tuple((H_ @ np.array([0, 0.0, 0.1, 1.0]))[:3])
    return c, H_

def celular_sms(img, quien, lineas, p=1.0, t=0.0, cx=650, cy=760, hora="11:48 p. m.", vib=0.0):
    """celular 2D (se lee en el móvil) con un mensaje de texto entrando. p 0-1: el mensaje aparece."""
    d = ImageDraw.Draw(img)
    cx += vib * 10 * math.sin(t * 90)
    w, h = 250, 420
    d.rounded_rectangle((cx - w - 40, cy + h - 120, cx - w + 120, cy + h + 260), 60, fill=(92, 62, 46))            # la mano
    d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), 46, fill=(18, 18, 22), outline=(120, 120, 130), width=6)
    d.rounded_rectangle((cx - w + 22, cy - h + 60, cx + w - 22, cy + h - 60), 18, fill=(232, 236, 242))
    d.rectangle((cx - w + 22, cy - h + 60, cx + w - 22, cy - h + 190), fill=(40, 80, 140))
    d.text((cx, cy - h + 100), tr(quien), font=font(50), fill=(255, 255, 255), anchor="mm")
    d.text((cx, cy - h + 155), hora, font=font(32), fill=(200, 215, 240), anchor="mm")
    y = cy - h + 250
    for k, ln in enumerate(lineas):
        q = ease_back(seg(p, k * 0.35, k * 0.35 + 0.45))
        if q <= 0: continue
        fs = 50
        while fs > 28 and d.textlength(tr(ln), font=font(fs)) > 2 * w - 110: fs -= 2
        tw = d.textlength(tr(ln), font=font(fs))
        x0 = cx - w + 44
        d.rounded_rectangle((x0, y - 40 * q, x0 + (tw + 44) * q, y + 40 * q), 26, fill=(255, 255, 255), outline=(170, 180, 196), width=3)
        if q > 0.6: d.text((x0 + 22, y), tr(ln), font=font(fs), fill=(20, 24, 32), anchor="lm")
        y += 112
    return img

def grito_nombre(img, txt, p=1.0, t=0.0, x=None, y=520, col=(255, 236, 200)):
    """el nombre que llega desde el manglar, en grande, con eco"""
    if p <= 0: return img
    d = ImageDraw.Draw(img); x = W / 2 if x is None else x
    for k in (2, 1):
        a = max(0.0, p - 0.25 * k)
        if a <= 0: continue
        d.text((x + 18 * k, y + 70 * k), tr(txt), font=font(int(80 - 14 * k)), fill=tuple(int(v * 0.45) for v in col), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    s = ease_back(min(1.0, p * 1.6)) * (1 + 0.03 * math.sin(t * 11))
    d.text((x, y), tr(txt), font=font(int(118 * s) + 1), fill=col, anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0))
    return img


# =====================================================================================================
# ---------- LEYENDAS 8 (La Siguanaba): río de las afueras de San Salvador de noche, taxi, la mujer de espaldas con cara de caballo ----------
# Coordenadas: el río ocupa x < RIO_X (agua en y=0) y corre a lo largo de z; la orilla (tierra, y=0,1) va de RIO_X hacia +x,
# con un camino de tierra en x≈3..6 donde para el taxi. La Siguanaba lava en las piedras de la orilla, en POS_SIGUANABA,
# de espaldas al camino (mirando a -x).
#     esc = escena(niebla=((14, 20, 30), 8, 50), amb=0.14); L = rio_noche(esc)
#     criatura_siguanaba(esc, x, z, yaw, t=t, gira=…, caballo=1.0)   # cuerpo de la esposa; con caballo, cabeza de yegua
#     cabeza_caballo(esc, H_, t=t, ojos=1.0, boca=0.0)               # solo la cabeza (H_ = matriz de la cabeza, mira a +z)
#     casa_salvador(esc, luz=1.0)                                     # sala de la casa de Nelson (interior)
# =====================================================================================================
RIO_X = -1.0
POS_SIGUANABA = (-0.55, -7.0)
HUESO_CAB = (196, 184, 160)
VESTIDO_SIG = (64, 96, 168)
TIERRA_RIO = (52, 48, 38)
CAMINO_RIO = (96, 86, 70)

def cabeza_caballo(esc, H_, t=0.0, ojos=1.0, boca=0.0, col=HUESO_CAB):
    """cara larga de yegua, pálida y huesuda (para la Siguanaba): hocico largo, dientes enormes y ojos que brillan rojos"""
    esc.add(esfera(0.105, col, 1), cadena(H_, mover(0, 0.04, -0.01), escala(0.9, 1.0, 1.0)))                   # cráneo
    S_ = cadena(H_, mover(0, 0.02, 0.04), rot_x(0.5))                                                         # eje del hocico (hacia abajo y adelante)
    esc.add(caja(0.12, 0.12, 0.3, col), cadena(S_, mover(0, 0, 0.15)), sesgo=0.02)
    esc.add(caja(0.09, 0.04, 0.26, tuple(int(v * 0.9) for v in col)), cadena(S_, mover(0, 0.07, 0.15)), sesgo=0.03)   # caña nasal
    esc.add(esfera(0.085, col, 1), cadena(S_, mover(0, -0.01, 0.31), escala(1.0, 0.9, 1.0)), sesgo=0.03)        # morro
    for dx in (-1, 1):
        esc.add(caja(0.03, 0.035, 0.02, (30, 16, 16)), cadena(S_, mover(dx * 0.035, 0.03, 0.39)), emite=True, sesgo=0.06)   # ollares
    ab = 0.03 + 0.07 * boca
    esc.add(caja(0.12, ab, 0.06, (24, 6, 8)), cadena(S_, mover(0, -0.06, 0.34)), emite=True, sesgo=0.05)       # boca
    for k in range(6):                                                                                         # dientes enormes
        xx = -0.05 + k * 0.02
        esc.add(caja(0.017, 0.035, 0.02, (240, 234, 210)), cadena(S_, mover(xx, -0.045, 0.375)), sesgo=0.08)
        esc.add(caja(0.017, 0.03, 0.02, (230, 222, 196)), cadena(S_, mover(xx, -0.075 - 0.07 * boca, 0.37)), sesgo=0.08)
    for dx in (-1, 1):
        g = tuple(int(v * (0.35 + 0.65 * ojos)) for v in (255, 60, 40))
        esc.add(caja(0.05, 0.034, 0.03, (14, 6, 6)), cadena(H_, mover(dx * 0.07, 0.04, 0.06), rot_y(dx * 0.5)), emite=True, sesgo=0.05)   # cuenca
        esc.add(caja(0.028, 0.024, 0.03, g), cadena(H_, mover(dx * 0.074, 0.04, 0.075), rot_y(dx * 0.5)), emite=True, sesgo=0.08)        # ojo
        segmento(esc, tuple((H_ @ np.array([dx * 0.06, 0.1, -0.02, 1.0]))[:3]), tuple((H_ @ np.array([dx * 0.08, 0.22, -0.04, 1.0]))[:3]),
                 0.03, 0.006, col, n=4, sesgo=0.02)                                                            # orejas

def criatura_siguanaba(esc, x, z, yaw=0.0, y=0.1, t=0.0, gira=0.0, caballo=1.0, ojos=1.0, boca=0.0, paso=None, alto=1.0):
    """La Siguanaba: de espaldas, una mujer con el vestido azul y el pelo negro larguísimo de la esposa; al voltearse (gira),
    la cara es de yegua (caballo=1) o la de una mujer normal (caballo=0). Devuelve (centro de la cara, matriz de la cara)."""
    fn = (lambda e, H, tt: cabeza_caballo(e, H, t=tt, ojos=ojos, boca=boca)) if caballo > 0.5 else None
    return criatura_xtabay(esc, x, z, yaw=yaw, y=y, t=t, sonrisa=0.2, ojos=0.0, gira=gira, alto=alto, paso=paso, flor=False,
                           ropa=VESTIDO_SIG, cara_fn=fn)

def rio_noche(esc, dia=0.0, luna_pos=(-30.0, 14.0, -40.0), semilla=3):
    """un río ancho de noche en las afueras de San Salvador: agua quieta con la luna reflejada, orilla de tierra con piedras
    de lavar, camino de tierra, palmeras, matorral y árboles en la otra orilla. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(120, 160, (14, 30, 40)), 24), mover(RIO_X - 60, 0, -40), fondo=True)
    esc.add(subdividir(plano(80, 160, TIERRA_RIO), 24), mover(RIO_X + 40, 0.1, -40), fondo=True, sesgo=4.0)
    for i in range(40):                                                                                       # camino de tierra
        zz = 14 - i * 2.0
        esc.add(plano(2.8, 2.02, CAMINO_RIO), mover(4.4 + 0.3 * math.sin(i * 0.4), 0.11, zz - 1.0), fondo=True, sesgo=6.0)
    if dia < 0.7 and luna_pos:
        for i in range(30):                                                                                   # reflejo de la luna
            xx = RIO_X - 2.0 - i * 1.0; zz = POS_SIGUANABA[1] + (luna_pos[2] - POS_SIGUANABA[1]) * i / 30 * 0.6 + rr.uniform(-0.4, 0.4)
            g = int(160 - 3 * i)
            esc.add(plano(0.08, rr.uniform(0.4, 1.2), (g, g + 6, g + 20)), mover(xx, 0.01, zz), emite=True, fondo=True, sesgo=3.0)
    sx, sz = POS_SIGUANABA
    for k in range(7):                                                                                        # piedras de lavar
        a = k * 0.9
        g = rr.randint(96, 130)
        esc.add(esfera(rr.uniform(0.22, 0.38), (g, g - 4, g - 10), 1), cadena(mover(sx - 0.55 + 0.5 * math.cos(a), 0.05, sz + 0.9 * math.sin(a)), escala(1.3, 0.55, 1.0)), sesgo=0.02)
    esc.add(caja(0.5, 0.06, 0.4, (226, 226, 220)), mover(sx - 0.75, 0.2, sz + 0.25), sesgo=0.05)               # ropa blanca en la piedra
    for k in range(10):                                                                                       # palmeras y árboles
        palma(esc, rr.uniform(7, 16), rr.uniform(-40, 8), alto=rr.uniform(6, 9), semilla=k, col=(20, 28, 22))
    for k in range(14):
        palma(esc, RIO_X - rr.uniform(14, 22), rr.uniform(-50, 5), alto=rr.uniform(5, 9), semilla=k + 20, col=(16, 22, 20))
    for k in range(18):
        mx, mz = rr.uniform(RIO_X + 0.8, 9.0), rr.uniform(-40, 8)
        if abs(mx - sx) < 1.6 and abs(mz - sz) < 1.6: continue
        if 2.8 < mx < 6.0: continue
        mata(esc, mx, mz, r=rr.uniform(0.4, 1.0), col=(26 + rr.randint(0, 10), 38 + rr.randint(0, 8), 26))
    if dia < 0.7 and luna_pos:
        luna(esc, *luna_pos, r=3.0); estrellas(esc, luna_pos, semilla=semilla)
    L_ = [Luz(tuple(np.array(luna_pos, float) * 0.5), (150, 180, 235), 90.0, fuerza=0.8 * (1 - dia) + 0.1)]
    return L_

def taxi(esc, x, z, yaw=0.0, faros=1.0):
    """taxi amarillo (con el letrero TAXI encendido en el techo)"""
    from turno3d import coche
    coche(esc, x, z, yaw=yaw, col=(214, 170, 36), faros=faros)
    M = cadena(mover(x, 0, z), rot_y(yaw))
    esc.add(caja(0.6, 0.18, 0.25, (255, 236, 150)), cadena(M, mover(0, 1.44, -0.3)), emite=True, sesgo=0.05)
    L_ = []
    if faros > 0:
        P = tuple((M @ np.array([0, 0.75, 2.6, 1.0]))[:3]); D_ = tuple((M @ np.array([0, -0.15, 1.0, 0.0]))[:3])
        L_.append(Luz(P, (255, 246, 214), 14.0, dir=D_, cono=32, fuerza=0.6 * faros))
    return L_

def casa_salvador(esc, luz=1.0):
    """sala de una casa humilde de San Salvador: paredes de color, ventana al fondo (noche), foco que cuelga, mesa y sillas.
    Puerta en z=2 (la cámara entra por ahí). Devuelve las luces."""
    habitacion(esc, -2.6, 2.6, -3.6, 2.4, alto=2.6, col_pared=(176, 150, 112), suelo=(120, 70, 60), techo=(110, 100, 90), div=6)
    _caja_en(esc, -0.9, 1.0, -3.59, 0.9, 2.0, -3.56, (18, 26, 44), emite=True)                                   # ventana a la noche
    _caja_en(esc, -0.95, 0.95, -3.58, 0.95, 1.0, -3.5, (90, 70, 50)); _caja_en(esc, -0.02, 1.0, -3.58, 0.02, 2.0, -3.5, (90, 70, 50))
    _caja_en(esc, 1.2, 0.0, -1.2, 2.2, 0.75, -0.4, (110, 76, 50))                                                # mesa
    _caja_en(esc, -2.55, 1.3, -1.6, -2.5, 1.8, -0.9, (200, 190, 170))                                            # cuadro
    _caja_en(esc, -0.03, 2.1, -1.03, 0.03, 2.6, -0.97, (30, 30, 30))
    _caja_en(esc, -0.07, 2.0, -1.07, 0.07, 2.12, -0.93, tuple(int(v * (0.3 + 0.7 * luz)) for v in (255, 230, 170)), emite=True)   # foco
    return [Luz((0, 2.0, -1.0), (255, 214, 160), 6.5, fuerza=0.9 * luz)]


# =====================================================================================================
# ---------- LEYENDAS 9 (El Sombrerón): cuarto colonial de Antigua Guatemala y calle empedrada con el arco y el volcán ----------
# Cuarto: x=-2.4..2.4, z=-3.2..2.4, techo con vigas a 3 m. Cama de madera con la cabecera contra la pared del fondo (z=CAMA_Z0),
# centrada en CAMA_X; la muchacha acostada boca arriba con la cara en POS_CARA_CAMA (rosa_cama). Mesita con vela a la derecha
# (MESITA); el Sombrerón de pie a la izquierda de la cabecera (POS_SOMBRERON). Ventana con reja en la pared oeste (x=-2.4).
#     esc = escena(niebla=((14, 10, 12), 7, 30), amb=0.16); L, pv = cuarto_antigua(esc, t=t)     # pv = llama de la vela
#     cara = rosa_cama(esc, t=t, ojos=0.0)                                                         # acostada, con trenzas
#     c, H = criatura_sombreron(esc, *POS_SOMBRERON, yaw=math.pi / 2, t=t, manos_a=cara)           # le trenza el pelo
#     esc = escena(niebla=((16, 20, 34), 12, 120), amb=0.16); L = calle_antigua(esc, t=t)          # calle con el arco y el volcán
# =====================================================================================================
PARED_ANT = (190, 122, 88)
PISO_ANT = (132, 74, 54)
MADERA_ANT = (92, 56, 34)
CAMISON = (232, 228, 214)
PELO_ROSA = (26, 18, 16)
PIEL_ROSA = (198, 150, 116)
LISTON = (226, 30, 56)
TEJIDO = [(200, 40, 60), (40, 90, 170), (240, 170, 40), (30, 140, 90), (120, 40, 140)]
CAMA_X, CAMA_Z0, CAMA_Z1 = 0.5, -3.1, -1.0
MESITA = (1.45, -2.75)
POS_SOMBRERON = (-0.35, -2.55)
POS_CARA_CAMA = (CAMA_X, 0.79, -2.76)
PIEL_SOMB = (204, 150, 106)
TRAJE_SOMB = (22, 18, 24)
PLATA = (214, 214, 226)

BANDERAS["GT"] = ("v", [(73, 151, 208), (255, 255, 255), (73, 151, 208)], [1, 1, 1])

def trenza(esc, pts, r=0.028, col=PELO_ROSA, liston=LISTON, lado=(1.0, 0.0, 0.0), densidad=42):
    """trenza de pelo a lo largo de la polilínea pts (mundo): bolitas alternadas a un lado y a otro (los cruces de la trenza),
    cada vez más finas, con un listón de color en la punta"""
    pts = [np.array(p, float) for p in pts]
    lens = [float(np.linalg.norm(pts[i + 1] - pts[i])) for i in range(len(pts) - 1)]
    tot = sum(lens); n = max(4, int(tot * densidad))
    lado = np.array(lado, float); lado /= max(1e-6, np.linalg.norm(lado))
    claro = tuple(min(255, int(v * 1.6) + 10) for v in col)
    for k in range(n):
        s = tot * k / (n - 1); i = 0
        while i < len(lens) - 1 and s > lens[i]: s -= lens[i]; i += 1
        p = pts[i] + (pts[i + 1] - pts[i]) * min(1.0, s / max(lens[i], 1e-6))
        rr = r * (1 - 0.4 * k / n)
        off = lado * rr * 0.5 * (1 if k % 2 else -1)
        esc.add(esfera(rr, claro if k % 3 == 0 else col, 1), cadena(mover(*(p + off)), escala(1.0, 1.0, 1.0)), sesgo=0.02)
    if liston:
        e = pts[-1]; dv = e - pts[-2]; dv /= max(1e-6, np.linalg.norm(dv))
        esc.add(caja(r * 2.4, r * 1.4, r * 2.4, liston), mover(*e), sesgo=0.06)
        for sgn in (-1, 1):
            esc.add(caja(r * 0.9, r * 0.9, r * 0.9, liston), mover(*(e + dv * r * 2.2 + lado * sgn * r * 1.1)), sesgo=0.06)

def trenzas_cabeza(col=PELO_ROSA, adelante=True, largo=1.0, liston=LISTON, canas=False):
    """extra_cabeza para humano(): pelo recogido en dos trenzas largas (por delante de los hombros o a la espalda)"""
    def f(e, cab, u):
        e.add(esfera(u(26), col, 1), cadena(cab, mover(0, u(9), -u(10)), escala(1.0, 0.95, 0.95)), sesgo=-0.01)
        lado = (cab @ np.array([0.0, 0.0, 1.0, 0.0]))[:3]
        for dx in (-1, 1):
            zf = 1 if adelante else -1
            loc = [(dx * u(21), -u(4), -u(10)), (dx * u(25), -u(26), zf * u(10) - (0 if adelante else u(10))),
                   (dx * u(23), -u(60) * largo - u(20), zf * u(20) - (0 if adelante else u(6))),
                   (dx * u(21), -u(100) * largo - u(20), zf * u(22) - (0 if adelante else u(4)))]
            pts = [tuple((cab @ np.array([p[0], p[1], p[2], 1.0]))[:3]) for p in loc]
            trenza(e, pts, r=u(6.5), col=col, liston=liston, lado=lado)
    return f

def cama_colonial(esc, x=CAMA_X, z0=CAMA_Z0, z1=CAMA_Z1, ocupada=True, revuelta=0.0):
    """cama de madera oscura con cabecera alta torneada, colchón blanco, almohada y una manta de tejido guatemalteco a rayas"""
    for sx in (-0.56, 0.56):
        _caja_en(esc, x + sx - 0.05, 0, z0 - 0.02, x + sx + 0.05, 1.45, z0 + 0.08, MADERA_ANT)                  # postes de la cabecera
        esc.add(esfera(0.07, MADERA_ANT, 1), mover(x + sx, 1.5, z0 + 0.03))
        _caja_en(esc, x + sx - 0.05, 0, z1 - 0.1, x + sx + 0.05, 0.85, z1, MADERA_ANT)                          # postes de los pies
    _caja_en(esc, x - 0.56, 0.62, z0, x + 0.56, 1.32, z0 + 0.05, (108, 66, 40))                                  # tablero de la cabecera
    for k in range(5): _caja_en(esc, x - 0.4 + k * 0.2 - 0.025, 0.7, z0 + 0.05, x - 0.4 + k * 0.2 + 0.025, 1.25, z0 + 0.07, MADERA_ANT)
    _caja_en(esc, x - 0.56, 0.45, z1 - 0.1, x + 0.56, 0.78, z1 - 0.05, (108, 66, 40))                             # piecero
    _caja_en(esc, x - 0.55, 0.3, z0 + 0.05, x + 0.55, 0.46, z1 - 0.1, MADERA_ANT)                                 # bastidor
    _caja_en(esc, x - 0.52, 0.46, z0 + 0.07, x + 0.52, 0.6, z1 - 0.12, (222, 216, 202))                           # colchón
    _caja_en(esc, x - 0.36, 0.6, z0 + 0.12, x + 0.36, 0.7, z0 + 0.46, (238, 234, 224), sesgo=0.02)                # almohada
    za = z0 + 0.66 if ocupada else z1 - 0.95 + 0.4 * (1 - revuelta)
    yt = 0.73 if ocupada else 0.7
    _caja_en(esc, x - 0.53, 0.5, za, x + 0.53, yt, z1 - 0.1, (150, 34, 48), sesgo=0.01)                           # manta
    n = int((z1 - 0.1 - za) / 0.16)
    for k in range(n):                                                                                         # rayas del tejido
        zs = za + 0.05 + k * 0.16
        _caja_en(esc, x - 0.535, 0.52, zs, x + 0.535, yt + 0.006, zs + 0.06, TEJIDO[k % 5], sesgo=0.03)

def tijeras(esc, x, y, z, yaw=0.0, s=1.0, abiertas=0.35):
    """tijeras grandes de costura sobre una superficie (hojas plateadas, ojos negros)"""
    for sgn in (-1, 1):
        M = cadena(mover(x, y + 0.008, z), rot_y(yaw + sgn * abiertas * 0.5))
        esc.add(caja(0.022 * s, 0.008 * s, 0.2 * s, (206, 210, 220)), cadena(M, mover(0, 0, -0.1 * s)), sesgo=0.06)       # hoja
        esc.add(caja(0.06 * s, 0.012 * s, 0.07 * s, (24, 22, 26)), cadena(M, mover(sgn * 0.018 * s, 0, 0.06 * s)), sesgo=0.06)   # ojo
    esc.add(caja(0.02 * s, 0.016 * s, 0.02 * s, (120, 120, 130)), mover(x, y + 0.012, z), sesgo=0.08)

def cuarto_antigua(esc, dia=0.0, atardecer=0.0, vela_on=1.0, t=0.0, ocupada=True, revuelta=0.0, con_tijeras=True, pared=PARED_ANT, cielo=None):
    """cuarto de una casa colonial de Antigua: paredes de cal color terracota, vigas de madera, cama colonial, mesita con vela,
    ventana con reja de madera (noche, día o atardecer), crucifijo y espejo. Devuelve (luces, posición de la llama)."""
    habitacion(esc, -2.4, 2.4, -3.2, 2.4, alto=3.0, col_pared=pared, suelo=PISO_ANT, techo=(76, 52, 40), div=6)
    for k in range(5): _caja_en(esc, -2.4, 2.8, -3.0 + k * 1.2, 2.4, 2.95, -2.82 + k * 1.2, MADERA_ANT)        # vigas
    _caja_en(esc, -2.39, 0, -3.19, 2.39, 0.22, -3.15, (120, 60, 44))                                          # zócalo
    noche, dorado, claro = np.array((16, 26, 58)), np.array((250, 150, 70)), np.array((206, 226, 246))
    cielo = np.array(cielo, float) if cielo is not None else noche * (1 - dia) * (1 - atardecer) + claro * dia + dorado * atardecer * (1 - dia)
    _caja_en(esc, -2.4, 1.0, -1.7, -2.37, 2.4, -0.3, tuple(int(v) for v in cielo), emite=True)               # ventana
    for k in range(7):                                                                                       # reja de madera
        zk = -1.7 + 0.1 + k * 0.2
        _caja_en(esc, -2.37, 1.0, zk - 0.025, -2.28, 2.4, zk + 0.025, MADERA_ANT, sesgo=0.02)
    _caja_en(esc, -2.37, 0.92, -1.8, -2.2, 1.0, -0.2, MADERA_ANT); _caja_en(esc, -2.37, 2.4, -1.8, -2.25, 2.5, -0.2, MADERA_ANT)
    cama_colonial(esc, ocupada=ocupada, revuelta=revuelta)
    mx, mz = MESITA
    _caja_en(esc, mx - 0.25, 0, mz - 0.22, mx + 0.25, 0.6, mz + 0.22, MADERA_ANT)                            # mesita
    pv = vela(esc, mx + 0.08, 0.6, mz - 0.06, alto=0.16, r=0.03, llama=vela_on, t=t)
    if con_tijeras: tijeras(esc, mx - 0.08, 0.6, mz + 0.08, yaw=0.5, s=1.4)
    _caja_en(esc, CAMA_X - 0.02, 1.7, -3.15, CAMA_X + 0.02, 2.05, -3.12, (60, 40, 28))                          # crucifijo
    _caja_en(esc, CAMA_X - 0.1, 1.9, -3.15, CAMA_X + 0.1, 1.94, -3.12, (60, 40, 28))
    _caja_en(esc, 2.36, 1.05, -1.4, 2.4, 2.1, -0.5, (100, 62, 36)); _caja_en(esc, 2.34, 1.12, -1.33, 2.37, 2.03, -0.57, (92, 104, 118))   # espejo
    L_ = []
    if vela_on > 0.02: L_.append(Luz((pv[0], pv[1] + 0.12, pv[2] + 0.1), (255, 176, 104), 4.6, fuerza=0.95 * vela_on))
    if dia > 0: L_ += [Luz((-1.9, 2.1, -1.0), (255, 244, 220), 9.0, fuerza=1.0 * dia), Luz((0.5, 2.6, 0.5), (240, 236, 226), 7.0, fuerza=0.5 * dia)]
    if atardecer > 0: L_.append(Luz((-1.9, 1.8, -1.0), (255, 150, 80), 7.0, fuerza=0.95 * atardecer * (1 - dia)))
    L_.append(Luz((-2.0, 2.0, -1.0), (120, 150, 235), 5.0, fuerza=0.45 * (1 - dia) * (1 - atardecer)))
    return L_, pv

def rosa_cama(esc, t=0.0, ojos=0.0, susto=0.0, x=CAMA_X, gira=0.0, tilt=0.35):
    """la muchacha acostada boca arriba en la cama colonial (tapada con la manta), con dos trenzas sobre la almohada y la manta.
    ojos: 0 dormida, 1 abiertos. susto: boca abierta. Devuelve el centro de la cara (mundo)."""
    cx, cy, cz = x, POS_CARA_CAMA[1], POS_CARA_CAMA[2]
    H_ = cadena(mover(cx, cy, cz), rot_z(-gira), rot_x(-math.pi / 2 + tilt))      # cara hacia arriba (girada hacia +x); coronilla hacia la cabecera (-z)
    esc.add(esfera(0.1, PIEL_ROSA, 1), cadena(H_, escala(0.9, 1.1, 0.95)))
    esc.add(esfera(0.106, PELO_ROSA, 1), cadena(H_, mover(0, 0.035, -0.04), escala(0.98, 1.02, 0.85)), sesgo=-0.01)
    _caja_en(esc, cx - 0.2, 0.7, cz - 0.3, cx + 0.2, 0.72, cz - 0.04, PELO_ROSA, sesgo=0.01)                   # pelo sobre la almohada
    esc.add(caja(0.4, 0.1, 0.18, CAMISON), mover(cx, 0.69, cz + 0.22), sesgo=0.0)                                   # hombros (camisón)
    rx, ry, rz = 0.09, 0.11, 0.095
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    for dx in (-1, 1):
        ox, oy = dx * 0.033, 0.012
        if ojos < 0.3:
            add(caja(0.036, 0.009, 0.008, (30, 16, 14)), ox, oy, 0.0)                                            # ojos cerrados (pestañas)
            add(caja(0.012, 0.006, 0.008, (30, 16, 14)), ox + dx * 0.02, oy - 0.006, 0.0, rz_=dx * 0.5)
        else:
            add(caja(0.034, 0.012 + 0.012 * ojos, 0.008, (240, 236, 226)), ox, oy, 0.0, sesgo=0.06)
            add(caja(0.012, 0.012 + 0.006 * ojos, 0.008, (20, 14, 12)), ox, oy, 0.003, sesgo=0.08)
        add(caja(0.036, 0.006, 0.006, (40, 26, 22)), ox, oy + 0.026, 0.0, rz_=-dx * 0.1 * (1 + susto), sesgo=0.07)   # cejas
    add(caja(0.013, 0.03, 0.01, tuple(int(v * 0.94) for v in PIEL_ROSA)), 0, -0.012, 0.004)                     # nariz
    add(caja(0.034, 0.01 + 0.02 * susto, 0.008, (176, 50, 60) if susto < 0.3 else (40, 12, 12)), 0, -0.05, 0.0)    # boca
    for dx in (-1, 1): add(caja(0.026, 0.012, 0.004, (226, 150, 140)), dx * 0.05, -0.03, -0.001, sesgo=0.03)     # mejillas
    for dx in (-1, 1):                                                                                       # dos trenzas
        p0 = tuple((H_ @ np.array([dx * 0.085, -0.02, -0.04, 1.0]))[:3])
        pts = [p0, (cx + dx * 0.16, 0.74, cz + 0.12), (cx + dx * 0.2, 0.76, cz + 0.45), (cx + dx * 0.16, 0.765, cz + 0.85)]
        trenza(esc, pts, r=0.03, lado=(0.0, 0.0, 1.0))
    return tuple((H_ @ np.array([0, 0, 0.1, 1.0]))[:3])

def mama_rosa(esc, p, x, z, yaw=0.0, cara="neutral", trenzas=False, y=0.0):
    """la mamá: huipil rojo, corte azul oscuro, delantal; pelo con canas en moño o (al final) con dos trenzas a la espalda"""
    canoso = (70, 64, 62)
    if trenzas: extra = trenzas_cabeza(col=canoso, adelante=False, largo=1.25)
    else:
        def extra(e, cab, u):
            e.add(esfera(u(26), canoso, 1), cadena(cab, mover(0, u(6), -u(5)), escala(1.0, 0.95, 0.95)), sesgo=-0.01)
            e.add(esfera(u(13), canoso, 1), cadena(cab, mover(0, u(4), -u(26))), sesgo=0.01)             # moño
    cab = humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=(150, 36, 56), piel=(170, 120, 88), pantalon=(36, 44, 86), cara=cara, extra_cabeza=extra)
    M = cadena(mover(x, y, z), rot_y(yaw))
    esc.add(caja(0.36, 0.5, 0.02, (226, 220, 200)), cadena(M, mover(0, 0.62, 0.115)), sesgo=0.03)           # delantal
    return cab

def criatura_sombreron(esc, x, z, yaw=0.0, y=0.0, alto=1.0, t=0.0, ojos=1.0, sonrisa=0.7, boca=0.0, manos_a=None,
                       guitarra=0.0, gira=0.0, inclina=0.0, mira=(0.0, 0.0), ala=0.25):
    """El Sombrerón: hombrecito de ~1,1 m con traje negro de charro (botonadura de plata), botas, moño rojo y un sombrero
    negro ENORME bordado; cara morena con ojos amarillos que brillan, bigote y una sonrisa de dientes demasiado ancha.
    manos_a: punto (mundo) donde trabajan sus manos largas (trenzando un pelo). guitarra: 1 la toca. Devuelve (centro de la cara, matriz)."""
    base = cadena(mover(x, y, z), rot_y(yaw), escala(alto))
    def P(a, b, c): return tuple((base @ np.array([a, b, c, 1.0]))[:3])
    for lado in (-1, 1):                                                                                     # piernas cortas y botas
        segmento(esc, P(lado * 0.07, 0.47, 0), P(lado * 0.075, 0.08, 0.01), 0.05 * alto, 0.042 * alto, TRAJE_SOMB)
        for k in range(5): esc.add(caja(0.016, 0.016, 0.016, PLATA), cadena(base, mover(lado * 0.12, 0.42 - k * 0.075, 0.0)), sesgo=0.06)
        esc.add(caja(0.09, 0.08, 0.19, (46, 26, 16)), cadena(base, mover(lado * 0.075, 0.04, 0.04)))
    segmento(esc, P(0, 0.8, 0.05 * inclina), P(0, 0.45, 0), 0.15 * alto, 0.125 * alto, TRAJE_SOMB, n=7)         # chaqueta corta
    esc.add(caja(0.27, 0.05, 0.22, (96, 58, 28)), cadena(base, mover(0, 0.48, 0)), sesgo=0.02)                    # cinturón
    esc.add(caja(0.06, 0.045, 0.01, (230, 196, 90)), cadena(base, mover(0, 0.48, 0.112)), sesgo=0.06)             # hebilla
    for k in range(3): esc.add(caja(0.02, 0.02, 0.01, PLATA), cadena(base, mover(0, 0.58 + k * 0.07, 0.13 + 0.03 * inclina)), sesgo=0.06)
    for sgn in (-1, 1): esc.add(caja(0.06, 0.04, 0.02, (210, 30, 40)), cadena(base, mover(sgn * 0.035, 0.8, 0.1 + 0.05 * inclina), rot_z(sgn * 0.3)), sesgo=0.07)   # moño rojo
    segmento(esc, P(0, 0.79, 0.05 * inclina), P(0, 0.86, 0.06 * inclina), 0.04 * alto, 0.04 * alto, PIEL_SOMB)
    H_ = cadena(base, mover(0, 0.95, 0.02 + 0.08 * inclina), rot_y(gira), rot_x(0.15 * inclina), rot_z(0.05 * math.sin(t * 1.3)))
    esc.add(esfera(0.1, PIEL_SOMB, 1), cadena(H_, escala(0.95, 1.05, 0.95)))
    rx, ry, rz = 0.095, 0.105, 0.095
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    for dx in (-1, 1):
        ox, oy = dx * 0.035, 0.018
        add(caja(0.05, 0.04, 0.008, (14, 8, 6)), ox, oy, -0.002, emite=True, sesgo=0.035)                     # cuenca
        add(caja(0.038, 0.03, 0.008, tuple(int(v * (0.35 + 0.65 * ojos)) for v in (255, 222, 70))), ox + mira[0] * 0.006, oy + mira[1] * 0.004, 0.002, emite=True, sesgo=0.07)
        add(caja(0.01, 0.02, 0.008, (10, 4, 2)), ox + mira[0] * 0.008, oy + mira[1] * 0.004, 0.005, emite=True, sesgo=0.09)   # pupila
        add(caja(0.05, 0.012, 0.01, (20, 14, 12)), ox, oy + 0.03, 0.003, rz_=dx * 0.35, sesgo=0.08)            # cejas fruncidas
        esc.add(caja(0.025, 0.05, 0.02, PIEL_SOMB), cadena(H_, mover(dx * 0.095, 0.02, -0.01), rot_z(-dx * 0.4)))   # orejas puntiagudas
        add(caja(0.05, 0.014, 0.01, (18, 12, 10)), dx * 0.03, -0.038, 0.008, rz_=dx * 0.35, sesgo=0.09)        # bigote
    add(esfera(0.022, tuple(int(v * 0.92) for v in PIEL_SOMB), 1), 0, -0.012, 0.008)                         # nariz
    ancho = 0.035 + 0.035 * sonrisa
    my = -0.062
    hb = 0.012 + 0.03 * boca
    add(caja(ancho * 2, hb + 0.01 * sonrisa, 0.008, (26, 6, 8)), 0, my, 0.0, emite=True, sesgo=0.06)            # boca
    nd = int(6 + 4 * sonrisa)
    for i in range(nd):                                                                                      # dientes
        xl = -ancho + (i + 0.5) * 2 * ancho / nd
        curva = 0.014 * (xl / max(ancho, 1e-3)) ** 2 * sonrisa
        for dy, hg in ((hb * 0.35, 0.011), (-hb * 0.45, 0.009)):
            add(caja(2 * ancho / nd * 0.72, hg, 0.008, (236, 228, 196)), xl, my + dy + curva, 0.003, sesgo=0.1)
    for i in range(5): add(caja(0.012, 0.02, 0.01, (18, 12, 10)), -0.012 + i * 0.006, -0.1, -0.004, sesgo=0.05)   # perilla
    # el sombrero enorme: ala ancha con el borde levantado, copa alta, bordado dorado y cinta de plata
    SOMB = (26, 22, 26)
    H0 = H_; H_ = cadena(H0, mover(0, 0.05, -0.02), rot_x(-ala), mover(0, -0.05, 0.02))           # sombrero echado hacia atrás (deja ver la cara)
    esc.add(prisma(0.42, 0.42, 0.022, SOMB, n=20), cadena(H_, mover(0, 0.1, -0.01)), sesgo=0.1)
    for k in range(20):
        a = 2 * math.pi * k / 20
        esc.add(caja(0.14, 0.05, 0.02, SOMB), cadena(H_, mover(0.42 * math.cos(a), 0.12, -0.01 + 0.42 * math.sin(a)), rot_y(-a + math.pi / 2), rot_x(-0.7)), sesgo=0.1)
        if k % 2 == 0: esc.add(caja(0.05, 0.008, 0.02, (220, 178, 70)), cadena(H_, mover(0.3 * math.cos(a), 0.102, -0.01 + 0.3 * math.sin(a)), rot_y(-a)), emite=False, sesgo=0.12)
    esc.add(prisma(0.11, 0.17, 0.32, SOMB, n=12), cadena(H_, mover(0, 0.42, -0.01)), sesgo=0.12)
    esc.add(prisma(0.172, 0.172, 0.04, PLATA, n=12), cadena(H_, mover(0, 0.15, -0.01)), sesgo=0.13)
    # brazos largos y manos de dedos finos
    for lado in (-1, 1):
        hom = P(lado * 0.15, 0.77, 0.04 * inclina)
        if manos_a is not None:
            ma = np.array(manos_a, float); fw = np.array(P(0, 0, 1)) - np.array(P(0, 0, 0)); lat = np.array(P(1, 0, 0)) - np.array(P(0, 0, 0))
            mano = tuple(ma + lat * lado * (0.05 + 0.015 * math.sin(t * 9 + lado)) - fw * 0.05 + np.array([0, 0.03 + 0.02 * math.sin(t * 7 + lado * 1.7), 0]))
            codo = tuple((np.array(hom) + np.array(mano)) / 2 + np.array([0, -0.1, 0]) + lat * lado * 0.1)
        elif guitarra > 0:
            mano = P(-0.26, 0.74, 0.2) if lado == -1 else P(0.02, 0.56 + 0.025 * math.sin(t * 11), 0.2)
            codo = P(lado * 0.24, 0.62, 0.1)
        else:
            mano, codo = P(lado * 0.17, 0.42, 0.06), P(lado * 0.19, 0.6, 0.02)
        segmento(esc, hom, codo, 0.035 * alto, 0.03 * alto, TRAJE_SOMB); segmento(esc, codo, mano, 0.03 * alto, 0.025 * alto, TRAJE_SOMB)
        esc.add(esfera(0.032 * alto, PIEL_SOMB, 1), mover(*mano))
        dv = np.array(mano) - np.array(codo); dv /= max(1e-6, np.linalg.norm(dv))
        for f in range(4):
            off = np.array([0, (f - 1.5) * 0.014 * alto, 0]) + 0.01 * math.sin(t * 10 + f + lado) * np.array([0, 1, 0])
            segmento(esc, tuple(np.array(mano) + off), tuple(np.array(mano) + off + dv * 0.07 * alto + np.array([0, -0.02, 0])), 0.007 * alto, 0.004 * alto, PIEL_SOMB, n=3, sesgo=0.06)
    H_ = H0
    if guitarra > 0:                                                                                         # guitarra en diagonal
        Gm = cadena(base, mover(-0.05, 0.6, 0.2), rot_z(0.75))
        esc.add(esfera(0.15, (176, 112, 58), 1), cadena(Gm, mover(0, -0.05, 0), escala(1.0, 1.1, 0.32)), sesgo=0.05)
        esc.add(esfera(0.115, (176, 112, 58), 1), cadena(Gm, mover(0, 0.14, 0), escala(1.0, 1.0, 0.32)), sesgo=0.05)
        esc.add(esfera(0.04, (16, 10, 8), 1), cadena(Gm, mover(0, 0.05, 0.045), escala(1, 1, 0.2)), sesgo=0.08)
        esc.add(caja(0.05, 0.42, 0.03, (70, 40, 22)), cadena(Gm, mover(0, 0.43, 0.02)), sesgo=0.07)
        esc.add(caja(0.07, 0.1, 0.03, (60, 34, 20)), cadena(Gm, mover(0, 0.68, 0.02)), sesgo=0.07)
        for s_ in range(4): esc.add(caja(0.004, 0.62, 0.004, (230, 220, 190)), cadena(Gm, mover(-0.012 + s_ * 0.008, 0.33, 0.05)), sesgo=0.1)
    return tuple((H_ @ np.array([0, 0, 0.1, 1.0]))[:3]), H_

def calle_antigua(esc, dia=0.0, ventana_on=1.0, t=0.0, luna_pos=(9.0, 22.0, -85.0), semilla=2):
    """calle empedrada de Antigua Guatemala de noche: casas coloniales de colores con ventanas de reja, tejados de teja, faroles,
    el arco amarillo con su reloj al fondo y el volcán de Agua detrás. La ventana de Rosa (encendida) en VEN_ROSA. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(7.0, 90, (86, 78, 72)), 24), mover(0, 0, -35), fondo=True)
    for i in range(140):                                                                                     # empedrado
        g = rr.randint(60, 104)
        esc.add(plano(rr.uniform(0.25, 0.45), rr.uniform(0.2, 0.35), (g, g - 6, g - 12)), mover(rr.uniform(-3.2, 3.2), 0.005, rr.uniform(-34, 9)), fondo=True, sesgo=2.0)
    colores = [(222, 172, 60), (74, 112, 176), (184, 72, 52), (214, 204, 182), (120, 160, 110), (200, 110, 140)]
    L_ = []
    for side in (-1, 1):
        _caja_en(esc, side * 3.0 if side > 0 else -3.5, 0, -40, side * 3.5 if side > 0 else -3.0, 0.15, 10, (120, 112, 100))    # acera
        for k in range(9):
            z1 = 10 - k * 5.5; z0 = z1 - 5.5
            col = colores[(k * 2 + (side > 0)) % len(colores)]
            xa, xb = (3.5, 4.6) if side > 0 else (-4.6, -3.5)
            _caja_en(esc, xa, 0, z0, xb, 4.2, z1, col)
            _caja_en(esc, (3.25 if side > 0 else -4.8), 4.2, z0, (4.8 if side > 0 else -3.25), 4.45, z1, (150, 62, 40))    # tejado
            _caja_en(esc, (3.45 if side > 0 else -3.55), 0, z0 + 0.05, (3.55 if side > 0 else -3.45), 0.4, z1 - 0.05, tuple(int(v * 0.7) for v in col))   # zócalo
            zc = (z0 + z1) / 2
            xw = 3.5 if side > 0 else -3.5
            _caja_en(esc, xw - 0.03, 0, zc + 0.6, xw + 0.03, 2.6, zc + 2.0, (70, 40, 24))                    # portón
            es_rosa = side > 0 and k == 2
            lit = (ventana_on if es_rosa else (0.5 if rr.random() < 0.3 else 0.0)) * (1 - dia)
            vc = tuple(int(a * (1 - lit) + b * lit) for a, b in zip((26, 24, 30), (255, 196, 110)))
            _caja_en(esc, xw - 0.04, 1.1, zc - 2.0, xw + 0.04, 2.7, zc - 0.6, vc, emite=lit > 0.05)          # ventana
            for j in range(6):                                                                                  # reja que sobresale
                zj = zc - 2.0 + 0.12 + j * 0.24
                _caja_en(esc, xw - side * 0.25 - 0.02, 1.0, zj - 0.02, xw - side * 0.25 + 0.02, 2.8, zj + 0.02, (30, 24, 22), sesgo=0.02)
            _caja_en(esc, xw - side * 0.3, 0.95, zc - 2.1, xw, 1.05, zc - 0.5, (30, 24, 22)); _caja_en(esc, xw - side * 0.3, 2.75, zc - 2.1, xw, 2.85, zc - 0.5, (30, 24, 22))
            if k % 2 == 1:                                                                                      # farol en la pared
                fx = xw - side * 0.25
                _caja_en(esc, fx - 0.1, 3.0, z1 - 0.15, fx + 0.1, 3.35, z1 + 0.15, (255, 214, 140) if dia < 0.5 else (60, 56, 50), emite=dia < 0.5)
                if dia < 0.5 and k < 7: L_.append(Luz((fx - side * 0.3, 3.1, z1), (255, 196, 120), 7.0, fuerza=0.75))
            if es_rosa and lit > 0.05: L_.append(Luz((xw - 0.8, 2.0, zc - 1.3), (255, 186, 110), 4.0, fuerza=0.7 * lit))
    ARCO = (226, 176, 56)
    za = -36.0
    _caja_en(esc, -3.5, 0, za - 1.4, -2.0, 7.0, za, ARCO); _caja_en(esc, 2.0, 0, za - 1.4, 3.5, 7.0, za, ARCO)       # el arco
    _caja_en(esc, -2.0, 4.6, za - 1.4, 2.0, 7.0, za, ARCO)
    esc.add(esfera(1.6, ARCO, 1), cadena(mover(0, 4.6, za - 0.7), escala(1.25, 0.6, 0.42)), sesgo=-0.1)
    _caja_en(esc, -3.6, 7.0, za - 1.5, 3.6, 7.3, za + 0.1, (200, 150, 44))
    _caja_en(esc, -0.9, 7.3, za - 1.2, 0.9, 8.6, za - 0.2, ARCO); _caja_en(esc, -1.1, 8.6, za - 1.3, 1.1, 8.9, za - 0.1, (150, 62, 40))
    esc.add(esfera(0.5, (240, 236, 220), 1), cadena(mover(0, 7.95, za + 0.0), escala(1, 1, 0.15)), emite=dia < 0.5, sesgo=0.1)   # reloj
    _caja_en(esc, -0.03, 7.95, za + 0.05, 0.03, 8.3, za + 0.09, (30, 30, 30), sesgo=0.2)
    esc.add(prisma(4.0, 46.0, 34.0, (40, 50, 78) if dia < 0.5 else (110, 130, 160), n=18), mover(-4.0, 34.0, -95.0), emite="cielo", sesgo=-200)   # volcán de Agua
    if dia < 0.7:
        luna(esc, *luna_pos, r=3.2); estrellas(esc, luna_pos, semilla=semilla)
    L_.append(Luz((0, 30, -40), (150, 176, 236), 90.0, fuerza=0.7 * (1 - dia) + 0.2))
    return L_

VEN_ROSA = (3.5, 1.9, -5.05)              # centro de la ventana de Rosa en la calle (k=2, lado derecho)
POS_SOMB_CALLE = (2.55, -5.7)              # el Sombrerón bajo su ventana, con la guitarra


# =====================================================================================================
# ---------- LEYENDAS 10 (La Santa Compaña): aldea de Galicia de noche, corredoira entre muros de piedra, hórreo, cruceiro ----------
# Coordenadas: la corredoira (camino de tierra) va a lo largo de z en x≈0 (ancho 2,4), con muros de granito en x=±MURO_X.
# La casa de la abuela a la derecha (x=CASA_X0..CASA_X0+5), fachada mirando a -x (al camino), con la ventana encendida en
# VEN_CASA y la cocina por dentro (mesa en MESA_CASA, el tío sentado de cara a la ventana). Hórreo y cruceiro a la izquierda.
# La procesión camina por el camino hacia +z (hacia la cámara).
#     esc = escena(niebla=((20, 24, 34), 6, 40), amb=0.14); L = aldea_galicia(esc, t=t)
#     c = encapuchado(esc, x, z, yaw=0.0, t=t, cara="anima"|"tio"|"diego", vela_=True)    # c = centro de la cara (mundo)
#     L += procesion(esc, t, z0=-4, n=9)                                                  # la fila entera con sus velas
#     cab = tio_manuel(esc, p, x, z, yaw, sentado_=True)                                   # el tío cenando (vivo)
#     cab = diego(esc, p, x, z, yaw, cara="scared")
# =====================================================================================================
GRANITO = (118, 116, 108)
MUSGO = (58, 74, 46)
LOSA = (44, 46, 52)
TIERRA_GAL = (70, 62, 50)
HABITO = (34, 30, 34)
HABITO_C = (44, 40, 46)
PIEL_TIO = (214, 176, 146)
PIEL_TIO_MUERTO = (196, 186, 176)
MURO_X = 1.55
CASA_X0 = 3.2
VEN_CASA = (CASA_X0, 1.45, -1.0)          # centro de la ventana encendida de la cocina (en la fachada x=CASA_X0)
MESA_CASA = (CASA_X0 + 1.4, -1.0)
POS_TIO_MESA = (CASA_X0 + 2.15, -1.0)

def muro_piedra(esc, x, z0, z1, alto=1.1, grosor=0.45, semilla=0):
    """muro de granito de piedras sueltas con musgo arriba, a lo largo de z (z0 > z1)"""
    import random as _r
    rr = _r.Random(semilla)
    z = z0
    while z > z1:
        l = rr.uniform(0.5, 0.95); h = alto * rr.uniform(0.85, 1.1)
        g = rr.randint(-14, 10)
        _caja_en(esc, x - grosor / 2, 0, z - l, x + grosor / 2, h, z - 0.02, tuple(v + g for v in GRANITO), sesgo=0.0)
        for j in range(2):
            yy = h * (0.33 + 0.33 * j)
            _caja_en(esc, x - grosor / 2 - 0.01, yy - 0.015, z - l, x + grosor / 2 + 0.01, yy + 0.015, z - 0.02, (70, 68, 64), sesgo=0.02)
        if rr.random() < 0.6: _caja_en(esc, x - grosor / 2 - 0.02, h, z - l, x + grosor / 2 + 0.02, h + 0.06, z - 0.02, MUSGO, sesgo=0.01)
        z -= l

def carballo(esc, x, z, alto=6.0, semilla=0, col=(24, 28, 22), copa=(26, 34, 26)):
    """roble gallego (carballo) en penumbra: tronco retorcido y copa de varias bolas"""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(prisma(0.22, 0.32, alto * 0.55, col, n=6), cadena(mover(x, alto * 0.55, z), rot_z(0.05 * math.sin(semilla))))
    for k in range(6):
        a = rr.uniform(0, 2 * math.pi); r = rr.uniform(1.0, 1.9)
        esc.add(esfera(r, tuple(v + rr.randint(-4, 4) for v in copa), 1), mover(x + math.cos(a) * 1.1, alto * rr.uniform(0.62, 0.92), z + math.sin(a) * 1.1))

def horreo(esc, x, z, largo=4.0, yaw=0.0):
    """hórreo gallego: granero de granito sobre pies con 'tornarratos', paredes de lamas y tejado de losa con cruces"""
    M = cadena(mover(x, 0, z), rot_y(yaw))
    def C(x0, y0, z0, x1, y1, z1, col, **kw):
        esc.add(caja(x1 - x0, y1 - y0, z1 - z0, col, base=True), cadena(M, mover((x0 + x1) / 2, y0, (z0 + z1) / 2)), **kw)
    for i in range(3):
        zp = -largo / 2 + 0.3 + i * (largo - 0.6) / 2
        for s in (-1, 1):
            C(s * 0.45 - 0.12, 0, zp - 0.12, s * 0.45 + 0.12, 1.0, zp + 0.12, GRANITO)
            C(s * 0.45 - 0.22, 1.0, zp - 0.22, s * 0.45 + 0.22, 1.1, zp + 0.22, (132, 130, 122))       # tornarratos
    C(-0.75, 1.1, -largo / 2, 0.75, 1.25, largo / 2, (110, 108, 100))
    for k in range(int(largo / 0.16)):                                                                    # lamas
        zz = -largo / 2 + 0.1 + k * 0.16
        C(-0.66, 1.25, zz - 0.05, 0.66, 2.35, zz + 0.05, (98, 70, 48) if k % 2 else (86, 60, 42), sesgo=0.0)
    for s in (-1, 1):
        C(-0.7, 1.25, s * largo / 2 - 0.12, 0.7, 2.35, s * largo / 2 + 0.12, GRANITO)                     # testeros de piedra
        C(-0.05, 2.7, s * largo / 2 - 0.05, 0.05, 3.25, s * largo / 2 + 0.05, (132, 130, 122))            # cruz
        C(-0.2, 2.98, s * largo / 2 - 0.05, 0.2, 3.06, s * largo / 2 + 0.05, (132, 130, 122))
    for s in (-1, 1):                                                                                     # tejado a dos aguas
        esc.add(caja(0.95, 0.07, largo + 0.3, LOSA), cadena(M, mover(s * 0.42, 2.55, 0), rot_z(-s * 0.5)), sesgo=0.02)

def cruceiro(esc, x, z, alto=3.4):
    """cruceiro de granito: escalones, fuste y cruz"""
    for k in range(3):
        w = 1.1 - k * 0.3
        _caja_en(esc, x - w / 2, k * 0.18, z - w / 2, x + w / 2, (k + 1) * 0.18, z + w / 2, (128, 126, 118))
    _caja_en(esc, x - 0.11, 0.54, z - 0.11, x + 0.11, alto, z + 0.11, GRANITO)
    _caja_en(esc, x - 0.2, alto, z - 0.13, x + 0.2, alto + 0.12, z + 0.13, (132, 130, 122))
    _caja_en(esc, x - 0.07, alto + 0.12, z - 0.07, x + 0.07, alto + 0.75, z + 0.07, (132, 130, 122))
    _caja_en(esc, x - 0.32, alto + 0.42, z - 0.07, x + 0.32, alto + 0.54, z + 0.07, (132, 130, 122))

def casa_gallega(esc, luz=1.0, t=0.0, dentro=True):
    """casa de granito de la abuela con tejado de losa, chimenea con humo, ventana de cocina encendida (con corona de Navidad)
    y la cocina por dentro (mesa con mantel, lámpara, la cena). Devuelve las luces."""
    x0, x1, z0, z1, A = CASA_X0, CASA_X0 + 5.0, -4.2, 2.4, 2.8
    vz0, vz1, vy0, vy1 = VEN_CASA[2] - 0.55, VEN_CASA[2] + 0.55, 0.95, 1.95
    g = GRANITO
    _caja_en(esc, x0, 0, z0, x0 + 0.35, A, vz0, g); _caja_en(esc, x0, 0, vz1, x0 + 0.35, A, z1, g)             # fachada con hueco
    _caja_en(esc, x0, 0, vz0, x0 + 0.35, vy0, vz1, g); _caja_en(esc, x0, vy1, vz0, x0 + 0.35, A, vz1, g)
    for k in range(6):                                                                                     # sillares marcados
        _caja_en(esc, x0 - 0.01, 0.45 + k * 0.42, z0, x0 + 0.02, 0.47 + k * 0.42, z1, (84, 82, 78), sesgo=0.03)
    _caja_en(esc, x0 - 0.06, vy0 - 0.1, vz0 - 0.12, x0 + 0.05, vy0, vz1 + 0.12, (150, 146, 136))            # alféizar
    _caja_en(esc, x0 + 0.1, vy0, VEN_CASA[2] - 0.03, x0 + 0.14, vy1, VEN_CASA[2] + 0.03, (60, 40, 28))       # cruz de la ventana
    _caja_en(esc, x0 + 0.1, (vy0 + vy1) / 2 - 0.03, vz0, x0 + 0.14, (vy0 + vy1) / 2 + 0.03, vz1, (60, 40, 28))
    _caja_en(esc, x1 - 0.35, 0, z0, x1, A, z1, g); _caja_en(esc, x0, 0, z0, x1, A, z0 + 0.35, g); _caja_en(esc, x0, 0, z1 - 0.35, x1, A, z1, g)
    _caja_en(esc, x0, 0, vz1 + 0.6, x0 + 0.37, 2.1, vz1 + 1.6, (70, 44, 30))                                 # puerta
    for s in (-1, 1):                                                                                      # tejado de losa a dos aguas
        esc.add(caja(3.2, 0.1, z1 - z0 + 0.6, LOSA), cadena(mover((x0 + x1) / 2 + s * 1.35, A + 0.75, (z0 + z1) / 2), rot_z(-s * 0.5)), sesgo=0.02)
    _caja_en(esc, x0 + 3.4, A, z0 + 0.6, x0 + 4.0, A + 2.2, z0 + 1.2, g)                                        # chimenea
    for k in range(5):                                                                                     # humo
        hh = (t * 0.35 + k * 0.45) % 2.2
        esc.add(esfera(0.25 + 0.15 * hh, (70, 74, 84), 1), mover(x0 + 3.7 + 0.25 * hh, A + 2.4 + hh, z0 + 0.9 - 0.2 * hh), sesgo=-0.05)
    # corona de Navidad bajo la ventana (fuera)
    for k in range(10):
        a = k * 2 * math.pi / 10
        esc.add(esfera(0.07, (30, 70, 36), 1), mover(x0 - 0.06, vy1 + 0.35 + 0.22 * math.sin(a), VEN_CASA[2] + 0.22 * math.cos(a)), sesgo=0.04)
    esc.add(caja(0.04, 0.1, 0.12, (200, 30, 40)), mover(x0 - 0.1, vy1 + 0.1, VEN_CASA[2]), sesgo=0.06)
    L_ = []
    if dentro:                                                                                             # la cocina
        esc.add(plano(x1 - x0 - 0.7, z1 - z0 - 0.7, (92, 66, 50)), mover((x0 + x1) / 2, 0.01, (z0 + z1) / 2), sesgo=2.0)
        _caja_en(esc, x1 - 0.37, 0, z0 + 0.35, x1 - 0.35, A, z1 - 0.35, (176, 150, 112))                       # pared del fondo encalada
        _caja_en(esc, x0 + 0.35, A - 0.05, z0, x1, A, z1, (60, 44, 34))                                        # techo
        mx, mz = MESA_CASA
        _caja_en(esc, mx - 0.45, 0, mz - 0.7, mx + 0.45, 0.78, mz + 0.7, (220, 214, 200))                       # mesa con mantel
        _caja_en(esc, mx - 0.12, 0.78, mz - 0.5, mx + 0.12, 0.8, mz - 0.26, (236, 236, 230)); _caja_en(esc, mx - 0.12, 0.78, mz + 0.26, mx + 0.12, 0.8, mz + 0.5, (236, 236, 230))
        _caja_en(esc, mx - 0.1, 0.78, mz - 0.12, mx + 0.1, 0.92, mz + 0.12, (150, 90, 50))                      # la cazuela
        _caja_en(esc, mx - 0.05, 0.78, mz + 0.62, mx + 0.0, 1.0, mz + 0.67, (70, 20, 30))                       # botella
        _caja_en(esc, x1 - 0.4, 1.3, z0 + 1.5, x1 - 0.37, 1.9, z0 + 2.3, (60, 70, 90))                          # cuadro
        lx = mx + 0.2
        _caja_en(esc, lx - 0.01, 2.2, mz - 0.01, lx + 0.01, A, mz + 0.01, (20, 20, 20))
        esc.add(prisma(0.08, 0.22, 0.18, tuple(int(v * (0.4 + 0.6 * luz)) for v in (255, 214, 150)), n=8), mover(lx, 2.25, mz), emite=True, sesgo=0.05)
        L_.append(Luz((lx, 2.0, mz), (255, 200, 140), 4.5, fuerza=1.0 * luz))
    else:                                                                                                   # vidrio encendido (vista de fuera)
        _caja_en(esc, x0 + 0.16, vy0, vz0, x0 + 0.2, vy1, vz1, tuple(int(v * (0.3 + 0.7 * luz)) for v in (255, 196, 120)), emite=True, sesgo=0.02)
    # resplandor de la ventana hacia fuera
    esc.add(plano(1.4, 1.4, tuple(int(v * 0.45 * luz) for v in (255, 190, 110))), mover(x0 - 0.7, 0.02, VEN_CASA[2]), emite=True, fondo=True, sesgo=3.0)
    L_.append(Luz((x0 - 0.6, 1.5, VEN_CASA[2]), (255, 190, 120), 4.5, fuerza=0.55 * luz))
    return L_

def aldea_galicia(esc, t=0.0, luz_casa=1.0, dentro=False, luna_pos=(-14.0, 18.0, -60.0), semilla=4):
    """aldea gallega de noche: corredoira de tierra entre muros de granito, la casa de la abuela con la ventana encendida,
    hórreo, cruceiro, carballos y montes al fondo, con luna entre nubes. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(120, 140, (30, 38, 28)), 24), mover(0, -0.01, -40), fondo=True)
    for i in range(36):                                                                                    # el camino
        zz = 10 - i * 1.8
        esc.add(plano(2.6, 1.82, TIERRA_GAL), mover(0.12 * math.sin(i * 0.5), 0.0, zz - 0.9), fondo=True, sesgo=6.0)
        if i % 2: esc.add(plano(0.25, 1.6, (52, 62, 40)), mover(0.12 * math.sin(i * 0.5), 0.003, zz - 0.9), fondo=True, sesgo=7.0)   # hierba en medio
    muro_piedra(esc, -MURO_X, 9.0, -40.0, semilla=semilla)
    muro_piedra(esc, MURO_X, 9.0, 3.0, semilla=semilla + 1)            # hueco delante de la casa
    muro_piedra(esc, MURO_X, -5.0, -40.0, semilla=semilla + 2)
    L_ = casa_gallega(esc, luz=luz_casa, t=t, dentro=dentro)
    horreo(esc, -4.6, -9.0, yaw=0.15)
    cruceiro(esc, -2.6, -16.5)
    for k in range(9):
        carballo(esc, rr.choice((-1, 1)) * rr.uniform(6.0, 14.0), rr.uniform(-45, -6), alto=rr.uniform(6, 9), semilla=k)
    carballo(esc, -5.5, -2.0, alto=7.0, semilla=11)
    for k in range(7):                                                                                     # montes
        cx = -70 + k * 24 + rr.uniform(-6, 6)
        esc.add(esfera(1.0, (22, 28, 30), 1), cadena(mover(cx, 0, -70), escala(rr.uniform(18, 26), rr.uniform(10, 18), 8)), sesgo=-5)
    if luna_pos:
        luna(esc, *luna_pos, r=2.6, col=(226, 230, 236))
        for k in range(4):                                                                                 # nubes delante de la luna
            esc.add(esfera(1.0, (40, 46, 62), 1), cadena(mover(luna_pos[0] + 5 * k - 9 + 0.3 * t, luna_pos[1] - 1.5 + rr.uniform(-1, 1.5), luna_pos[2] + 2), escala(4.5, 0.8, 1)), emite="cielo", sesgo=-20)
    L_.append(Luz((-20.0, 25.0, 10.0), (140, 160, 220), 90.0, fuerza=0.55))
    return L_

def capucha_habito(col=HABITO_C):
    """extra_cabeza: capucha de hábito larga y en punta, abierta por delante (deja ver la cara)"""
    def f(e, cab, u):
        e.add(esfera(u(30), col, 1), cadena(cab, mover(0, u(8), -u(9)), escala(1.14, 1.2, 1.1)), sesgo=-0.01)
        e.add(prisma(u(1), u(20), u(26), col, n=6), cadena(cab, mover(0, u(60), -u(16)), rot_x(-0.45)), sesgo=-0.01)   # punta
        for s in (-1, 1):
            e.add(caja(u(9), u(34), u(24), col), cadena(cab, mover(s * u(26), -u(2), u(4)), rot_z(s * 0.1)), sesgo=0.0)    # bordes
        e.add(prisma(u(22), u(40), u(26), col, n=8), cadena(cab, mover(0, -u(16), -u(4))), sesgo=-0.02)                  # esclavina sobre los hombros
    return f

def cara_tio(e, cab, u, piel=PIEL_TIO, ojos=1.0, brillo=0.0, boca=0.0, mira=(0.0, 0.0), sonrisa=0.0):
    """la cara del tío Manuel: bigote canoso, cejas pobladas, entradas y ojos claros; brillo>0: pupilas que brillan (en la procesión)"""
    HR = u(L["head"] * 0.75)
    rx, ry, rz = HR * 0.9, HR * 1.1, HR * 0.95
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        e.add(m, cadena(cab, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    k = HR / 0.1
    for dx in (-1, 1):
        ox, oy = dx * 0.036 * k, 0.012 * k
        add(caja(0.04 * k, 0.026 * k, 0.006 * k, (236, 232, 226) if brillo < 0.5 else (14, 10, 14)), ox, oy, 0.0, sesgo=0.06)             # blanco del ojo
        pc = tuple(int(a * (1 - brillo) + b * brillo) for a, b in zip((40, 60, 70), (230, 244, 255)))
        add(caja(0.016 * k * (1 + 0.3 * brillo), 0.02 * k, 0.006 * k, pc), ox + mira[0] * 0.008 * k, oy + mira[1] * 0.006 * k, 0.003 * k, emite=brillo > 0.3, sesgo=0.08)
        add(caja(0.054 * k, 0.016 * k, 0.008 * k, (92, 88, 84)), ox, oy + 0.03 * k, 0.002 * k, rz_=-dx * 0.18, sesgo=0.07)       # cejas canosas
        add(caja(0.05 * k, 0.008 * k, 0.006 * k, tuple(int(v * 0.8) for v in piel)), ox, oy - 0.022 * k, 0.0, sesgo=0.05)           # ojera
    add(caja(0.018 * k, 0.045 * k, 0.014 * k, tuple(int(v * 0.9) for v in piel)), 0, -0.008 * k, 0.008 * k, sesgo=0.06)           # nariz
    add(caja(0.075 * k, 0.022 * k, 0.012 * k, (96, 90, 86)), 0, -0.042 * k, 0.004 * k, sesgo=0.08)                                # bigote
    for s in (-1, 1): add(caja(0.022 * k, 0.026 * k, 0.01 * k, (96, 90, 86)), s * 0.038 * k, -0.054 * k, 0.002 * k, rz_=s * 0.4, sesgo=0.08)
    hb = (0.008 + 0.035 * boca) * k
    add(caja((0.034 + 0.02 * sonrisa) * k, hb, 0.008 * k, (60, 24, 24)), 0, -0.066 * k - hb / 2, 0.0, sesgo=0.06)
    e.add(esfera(HR * 1.02, (150, 146, 140), 1), cadena(cab, mover(0, HR * 0.25, -HR * 0.3), escala(1.04, 0.8, 0.9)), sesgo=-0.01)   # pelo canoso

def encapuchado(esc, x, z, yaw=0.0, t=0.0, cara="anima", vela_=True, ojos=1.0, gira=0.0, boca=0.0, semilla=0, alto=1.0,
                brazo=0.0, mira=(0.0, 0.0), col=None):
    """ánima de la Santa Compaña: hábito oscuro hasta el suelo, capucha en punta y una vela entre las manos.
    cara: "anima" (difunto pálido de cuencas negras), "tio" (el tío Manuel, vivo, con los ojos que brillan), "diego" o "vacia".
    brazo: 0 vela junto al pecho, 1 la ofrece con el brazo estirado. Devuelve (centro de la cara, posición de la llama)."""
    col = col or (HABITO if semilla % 3 else (40, 36, 34))
    sway = 0.02 * math.sin(t * 1.3 + semilla)
    s = alto * 1.75 / 3.06; u = lambda v: v / 100 * s
    caras = {}
    def extra(e, cab, uu):
        H_ = cadena(cab, rot_y(gira))
        if cara == "anima": caras["c"] = cabeza_anima(e, H_, uu, ojos=ojos, boca=boca, mantilla=False, pelo=(20, 18, 20), t=t, mira=mira)
        elif cara == "tio": cara_tio(e, H_, uu, piel=PIEL_TIO_MUERTO, brillo=ojos, boca=boca, mira=mira); caras["c"] = H_
        elif cara == "diego": cara_diego(e, H_, uu, piel=PIEL_TIO_MUERTO, brillo=ojos); caras["c"] = H_
        else: e.add(esfera(uu(L["head"] * 0.75) * 1.0, (6, 4, 8), 1), cadena(H_, escala(0.9, 1.1, 0.95))); caras["c"] = H_
        capucha_habito(col if col != HABITO else HABITO_C)(e, H_, uu)
    a1u = lerp(40, 80, brazo); a1l = lerp(80, 5, brazo)
    p = dict(STAND, head=-4, a1u=a1u, a1l=a1l, a2u=40, a2l=80, body=sway * 20)
    piel = PIEL_ANIMA if cara == "anima" else PIEL_TIO_MUERTO
    humano(esc, p, x=x, z=z, yaw=yaw, ropa=col, piel=piel, pantalon=col, alto=alto, cara="ninguna", extra_cabeza=extra)
    M = cadena(mover(x, 0, z), rot_y(yaw))
    esc.add(prisma(0.2 * alto, 0.36 * alto, 1.0 * alto, col, n=8), cadena(M, mover(0, 1.0 * alto, 0)))                      # faldón del hábito
    llama = None
    if vela_:
        fx = lerp(0.0, -0.13, brazo) * alto; fz = lerp(0.3, 0.62, brazo) * alto; fy = lerp(0.98, 1.22, brazo) * alto
        P = M @ np.array([fx, 0, fz, 1.0])
        llama = vela(esc, P[0], fy, P[2], alto=0.2 * alto, r=0.025 * alto, t=t, semilla=semilla)
    cc = caras.get("c")
    c = tuple((cc @ np.array([0, 0, 0, 1.0]))[:3]) if cc is not None else (x, 1.6, z)
    return c, llama

def procesion(esc, t, z0=-3.0, n=9, paso=1.5, vel=0.35, x=0.0, salta=(), caras=None, alto=1.0, **kw):
    """la fila de ánimas por la corredoira, caminando hacia +z. caras: {i: "tio"/"diego"/…}. Devuelve las luces de las velas
    y un dict {i: (centro de la cara, llama)}."""
    L_, out = [], {}
    for i in range(n):
        if i in salta: continue
        zi = z0 - i * paso + vel * t
        xi = x + 0.12 * math.sin(i * 1.7)
        cara = (caras or {}).get(i, "anima")
        c, ll = encapuchado(esc, xi, zi, yaw=0.0, t=t, cara=cara, semilla=i, alto=alto * (0.97 + 0.05 * ((i * 5) % 3) / 2), **kw)
        out[i] = (c, ll)
        if ll and i < 6: L_.append(Luz((ll[0], ll[1] + 0.1, ll[2] + 0.15), (255, 180, 100), 2.2, fuerza=0.55))
    return L_, out

def cara_diego(e, cab, u, piel=(196, 150, 118), brillo=0.0, susto=0.0):
    """cara de Diego: pelo negro corto, cejas oscuras, barba de unos días"""
    HR = u(L["head"] * 0.75)
    rx, ry, rz = HR * 0.9, HR * 1.1, HR * 0.95
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        e.add(m, cadena(cab, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    k = HR / 0.1
    for dx in (-1, 1):
        ox, oy = dx * 0.036 * k, 0.012 * k
        add(caja(0.04 * k, (0.026 + 0.012 * susto) * k, 0.006 * k, (236, 232, 226) if brillo < 0.5 else (14, 10, 14)), ox, oy, 0.0)
        pc = tuple(int(a * (1 - brillo) + b * brillo) for a, b in zip((30, 20, 14), (230, 244, 255)))
        add(caja(0.016 * k, 0.02 * k, 0.006 * k, pc), ox, oy, 0.003 * k, emite=brillo > 0.3, sesgo=0.08)
        add(caja(0.05 * k, 0.012 * k, 0.008 * k, (24, 18, 16)), ox, oy + 0.03 * k + 0.008 * k * susto, 0.002 * k, rz_=-dx * (0.15 - 0.3 * susto), sesgo=0.07)
    add(caja(0.018 * k, 0.045 * k, 0.014 * k, tuple(int(v * 0.9) for v in piel)), 0, -0.008 * k, 0.008 * k)
    add(caja(0.07 * k, 0.05 * k, 0.006 * k, tuple(int(v * 0.72) for v in piel)), 0, -0.07 * k, -0.002 * k, sesgo=0.04)            # barba de días
    hb = (0.008 + 0.03 * susto) * k
    add(caja(0.03 * k, hb, 0.008 * k, (50, 20, 20)), 0, -0.06 * k - hb / 2, 0.002 * k, sesgo=0.07)
    e.add(esfera(HR * 1.03, (20, 16, 14), 1), cadena(cab, mover(0, HR * 0.3, -HR * 0.2), escala(1.03, 0.82, 0.95)), sesgo=-0.01)

def diego(esc, p, x, z, yaw=0.0, y=0.0, susto=0.0):
    """Diego (mexicano, 30 años): chamarra verde oscuro, jeans. Devuelve la matriz de la cabeza."""
    return humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=(46, 74, 60), piel=(196, 150, 118), pantalon=(44, 56, 86), cara="ninguna",
                  extra_cabeza=lambda e, cab, u: cara_diego(e, cab, u, susto=susto))

def tio_manuel(esc, x, z, yaw=0.0, t=0.0, come=0.0):
    """el tío Manuel, vivo, sentado a la mesa de la cocina (suéter granate de Navidad). Devuelve la matriz de la cabeza."""
    br = 40 + 25 * come * (0.5 + 0.5 * math.sin(t * 4))
    return sentado(esc, x, z, yaw=yaw, asiento=0.48, ropa=(120, 30, 40), piel=PIEL_TIO, pantalon=(50, 46, 44), cara="ninguna",
                   brazos=(br, 70, 40, 60), extra_cabeza=lambda e, cab, u: cara_tio(e, cab, u, sonrisa=1.0))


# =====================================================================================================
# ---------- LEYENDAS 11 (La Patasola): finca cafetera de Antioquia de noche, casa de bahareque con corredor y el cafetal ----------
# Coordenadas: como rancho(): fachada en z=0 (mira a +z), casa x=-3.5..3.5, z=-4.25..0 (muros de 2,7 m), puerta x=-1.8..-0.8 y
# ventana VEN_X0..VEN_X1. Corredor con alero de teja hasta z=1.6, pilares verdes, chambrana de colores y un bombillo
# (POS_BOMBILLO). Dentro, la cocina: fogón de leña al fondo a la izquierda (POS_FOGON), mesa y un cuadro del Sagrado Corazón.
# El cafetal empieza a la derecha de la casa (x > 3.9) y sube hacia el fondo; plataneras a la izquierda; montañas detrás.
#     esc = escena(niebla=((16, 24, 30), 8, 46), amb=0.14); L = finca_cafetera(esc, t=t)
#     madre_finca(esc, x, z, yaw, t=t)                       # la mamá de Camilo (doña Inés): delantal, moño canoso, dos piernas
#     madre_finca(esc, x, z, yaw, t=t, patasola=1.0)         # la Patasola con su cara: UNA pierna con pezuña, ojos rojos, colmillos
#     cafeto(esc, x, z, s, semilla); platanera(esc, x, z, s, semilla)
# =====================================================================================================
CAL_F = (222, 216, 202)
ZOCALO_F = (156, 40, 42)
VERDE_F = (36, 118, 84)
TEJA_F = (140, 62, 44)
PASTO_F = (36, 54, 32)
HOJA_CAFE = (30, 66, 36)
CEREZA = (196, 30, 34)
PIEL_INES = (200, 150, 114)
VESTIDO_INES = (72, 100, 156)
BLUSA_INES = (214, 206, 190)
DELANTAL = (232, 228, 216)
PELO_INES = (58, 50, 46)
POS_FOGON = (-2.4, -3.55)
POS_BOMBILLO = (-1.3, 2.42, 0.85)
POS_PUERTA_F = (-1.3, -0.1)
CAFETAL_X0 = 3.9

def cafeto(esc, x, z, s=1.0, semilla=0, cerezas=True):
    """mata de café: tallo fino y hojas en pisos (copa en cono) con cerezas rojas"""
    r = lambda k: math.sin(semilla * 2.3 + k * 1.9)
    segmento(esc, (x, 0, z), (x, 1.45 * s, z), 0.03 * s, 0.015 * s, (70, 52, 36), n=4)
    for k in range(4):
        yy = (0.38 + k * 0.32) * s; rr_ = (0.56 - k * 0.11) * s
        c_ = tuple(int(v * (0.85 + 0.15 * r(k))) for v in HOJA_CAFE)
        esc.add(esfera(rr_, c_, 0), cadena(mover(x + 0.05 * r(k + 2), yy, z + 0.05 * r(k + 5)), rot_y(semilla + k), escala(1.0, 0.5, 1.0)))
    if cerezas:
        for k in range(6):
            a = semilla * 1.3 + k * 2.4; yy = (0.42 + 0.14 * k) * s; rr_ = (0.5 - 0.06 * k) * s
            esc.add(caja(0.065 * s, 0.065 * s, 0.065 * s, CEREZA), mover(x + math.cos(a) * rr_ * 0.92, yy, z + math.sin(a) * rr_ * 0.92), sesgo=0.04)

def platanera(esc, x, z, s=1.0, semilla=0):
    """mata de plátano: tronco verde y hojas largas caídas"""
    segmento(esc, (x, 0, z), (x, 2.2 * s, z), 0.13 * s, 0.09 * s, (74, 94, 54), n=6)
    for k in range(6):
        a = semilla + k * 1.05
        M = cadena(mover(x, 2.1 * s, z), rot_y(a), rot_x(-0.95 - 0.3 * math.sin(k * 1.7 + semilla)))
        esc.add(caja(0.42 * s, 1.6 * s, 0.02, (42, 84, 40) if k % 2 else (54, 98, 46)), cadena(M, mover(0, 0.8 * s, 0)))

def finca_cafetera(esc, t=0.0, luz=1.0, bombillo=1.0, dia=0.0, puerta=1.0, luna_pos=(-12.0, 17.0, -58.0), semilla=3, cafetal=True,
                   lejos=True, claros=((4.5, 0.9, 1.3),)):
    """finca cafetera de Antioquia: casa de bahareque encalada con zócalo rojo, puertas y ventanas verdes, alero de teja,
    corredor con chambrana; dentro, la cocina con el fogón de leña. luz: fogón (0-1); bombillo: el del corredor;
    dia: 0 noche, 1 mañana; puerta: 0 cerrada, 1 abierta. Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    esc.add(subdividir(plano(160, 160, PASTO_F), 32), mover(0, 0, -40), fondo=True)
    esc.add(plano(8.0, 5.0, (112, 90, 66)), mover(-0.5, 0.01, 4.0), fondo=True, sesgo=6.0)                    # patio de tierra
    # muros (bahareque encalado) con zócalo rojo
    _frente(esc, -0.25, 0.0, CAL_F)
    _frente(esc, -0.3, -0.25, CAL_F)
    _caja_en(esc, -3.5, 0, -4.25, 3.5, 2.7, -4.0, CAL_F)
    _caja_en(esc, -3.5, 0, -4.25, -3.25, 2.7, 0.0, CAL_F)
    _caja_en(esc, 3.25, 0, -4.25, 3.5, 2.7, 0.0, CAL_F)
    for x0, x1 in ((-3.52, -1.8), (-0.8, 3.52)):
        _caja_en(esc, x0, 0, -0.02, x1, 0.75, 0.03, ZOCALO_F, sesgo=0.05)
    _caja_en(esc, 3.5, 0, -4.27, 3.53, 0.75, 0.03, ZOCALO_F, sesgo=0.05)
    _caja_en(esc, -3.53, 0, -4.27, -3.5, 0.75, 0.03, ZOCALO_F, sesgo=0.05)
    _caja_en(esc, -3.25, 0.0, -4.0, 3.25, 0.02, -0.3, (150, 66, 50))                                   # baldosa roja
    _caja_en(esc, -3.25, 2.7, -4.0, 3.25, 2.75, -0.3, (96, 70, 50))                                    # cielo raso de madera
    _caja_en(esc, -3.6, 0.0, 0.0, 3.6, 0.06, 1.6, (164, 74, 56))                                       # piso del corredor
    # tejado a dos aguas (cumbrera a lo largo de x) con alero sobre el corredor
    for zc, yc, ln, ang in ((-0.25, 3.3, 3.97, 0.373), (-3.35, 3.5, 2.6, -0.4)):
        esc.add(caja(7.7, 0.12, ln, TEJA_F), cadena(mover(0, yc, zc), rot_x(ang)))
        for k in range(12):
            esc.add(caja(0.07, 0.05, ln, (112, 46, 34)), cadena(mover(-3.75 + k * 0.68, yc + 0.08, zc), rot_x(ang)), sesgo=0.05)
    _caja_en(esc, -3.5, 2.7, -4.25, 3.5, 3.35, 0.0, CAL_F)                                             # hastiales
    _caja_en(esc, -3.5, 3.35, -3.4, 3.5, 3.85, -0.9, CAL_F)
    # pilares y chambrana
    for px in (-3.4, -2.3, -0.3, 1.6, 3.4):
        _caja_en(esc, px - 0.07, 0.06, 1.33, px + 0.07, 2.6, 1.47, VERDE_F, sesgo=0.05)
    for x0, x1 in ((-3.4, -2.3), (-0.3, 1.6), (1.6, 3.4)):
        _caja_en(esc, x0, 0.86, 1.36, x1, 0.94, 1.44, ZOCALO_F, sesgo=0.05)
        _caja_en(esc, x0, 0.08, 1.36, x1, 0.14, 1.44, ZOCALO_F, sesgo=0.05)
        n = int((x1 - x0) / 0.16)
        for k in range(1, n):
            bx = x0 + k * (x1 - x0) / n
            _caja_en(esc, bx - 0.025, 0.14, 1.38, bx + 0.025, 0.86, 1.42, VERDE_F if k % 2 else (230, 190, 60), sesgo=0.05)
    # marcos rojos, puerta y postigos verdes
    for x0, x1, y0, y1 in ((-1.92, -1.8, 0, 2.2), (-0.8, -0.68, 0, 2.2), (-1.92, -0.68, 2.1, 2.22)):
        _caja_en(esc, x0, y0, -0.05, x1, y1, 0.06, ZOCALO_F, sesgo=0.1)
    D_ = cadena(mover(-1.8, 0, -0.12), rot_y(-1.5 * puerta))
    esc.add(caja(1.0, 2.1, 0.08, VERDE_F, base=True), cadena(D_, mover(0.5, 0, 0)), sesgo=0.15)
    for k in range(3): esc.add(caja(0.8, 0.04, 0.1, (28, 92, 66)), cadena(D_, mover(0.5, 0.4 + k * 0.65, 0)), sesgo=0.2)
    _caja_en(esc, VEN_X0 - 0.1, VEN_Y0 - 0.08, -0.32, VEN_X1 + 0.1, VEN_Y0, 0.16, ZOCALO_F, sesgo=0.1)
    for vx, lado in ((VEN_X0, -1), (VEN_X1, 1)):
        M = cadena(mover(vx, VEN_Y0, 0.04), rot_y(lado * 1.4))
        esc.add(caja(0.7, VEN_Y1 - VEN_Y0, 0.05, VERDE_F, base=True), cadena(M, mover(lado * 0.35, 0, 0)), sesgo=0.12)
    for k in range(5):                                                                                 # reja de madera
        rx = VEN_X0 + (k + 1) * (VEN_X1 - VEN_X0) / 6
        _caja_en(esc, rx - 0.02, VEN_Y0, -0.14, rx + 0.02, VEN_Y1, -0.1, (70, 50, 36), sesgo=0.1)
    # bombillo del corredor
    bx, by, bz = POS_BOMBILLO
    _caja_en(esc, bx - 0.006, by + 0.08, bz - 0.006, bx + 0.006, 2.62, bz + 0.006, (20, 20, 20))
    _caja_en(esc, bx - 0.05, by - 0.06, bz - 0.05, bx + 0.05, by + 0.06, bz + 0.05,
             tuple(int(v * max(0.2, bombillo)) for v in (255, 236, 170)), emite=bombillo > 0.05, sesgo=0.1)
    # cocina: fogón de leña con brasas y olla, mesa, banca, repisa con ollas, Sagrado Corazón con su bombillito rojo
    li = luz
    fx, fz = POS_FOGON
    _caja_en(esc, fx - 0.75, 0, fz - 0.4, fx + 0.75, 0.85, fz + 0.4, (150, 84, 64))
    _caja_en(esc, fx - 0.77, 0.85, fz - 0.42, fx + 0.77, 0.9, fz + 0.42, (44, 40, 38), sesgo=0.05)
    _caja_en(esc, fx - 0.5, 0.22, fz + 0.4, fx + 0.5, 0.55, fz + 0.42, tuple(int(v * max(0.12, li)) for v in (255, 120, 40)), emite=li > 0.05, sesgo=0.08)
    esc.add(prisma(0.2, 0.18, 0.26, (60, 60, 64), n=8), mover(fx - 0.25, 1.16, fz), sesgo=0.1)                  # olla
    esc.add(prisma(0.14, 0.12, 0.3, (170, 120, 80), n=8), mover(fx + 0.35, 1.2, fz + 0.05), sesgo=0.1)          # olleta del café
    _caja_en(esc, fx - 0.2, 0.9, fz - 0.4, fx + 0.1, 2.7, fz - 0.1, (90, 70, 60))                               # chimenea
    _caja_en(esc, -0.4, 0.0, -2.7, 1.2, 0.76, -1.9, (104, 72, 48))
    _caja_en(esc, -0.45, 0.72, -2.75, 1.25, 0.78, -1.85, (130, 92, 62), sesgo=0.05)
    _caja_en(esc, -0.4, 0.0, -1.6, 1.2, 0.45, -1.35, (96, 66, 44))
    _caja_en(esc, 0.2, 1.75, -3.98, 2.6, 1.8, -3.72, (96, 66, 44))
    for k in range(5): esc.add(prisma(0.09, 0.08, 0.18, [(170, 120, 80), (60, 60, 64), (196, 190, 176)][k % 3], n=6), mover(0.45 + k * 0.48, 1.98, -3.85), sesgo=0.05)
    _caja_en(esc, 2.3, 1.05, -3.98, 2.9, 1.65, -3.95, (150, 30, 36), sesgo=0.05)
    _caja_en(esc, 2.4, 1.15, -3.95, 2.8, 1.55, -3.93, (220, 190, 150), sesgo=0.06)
    _caja_en(esc, 2.56, 0.98, -3.95, 2.64, 1.04, -3.9, (255, 40, 40), emite=True, sesgo=0.08)
    # fuera: cafetal a la derecha, plataneras a la izquierda, montañas y luna
    if cafetal:
        for i in range(7):
            for j in range(15):
                cx = CAFETAL_X0 + 0.5 + i * 1.5 + 0.35 * (j % 2) + rr.uniform(-0.2, 0.2)
                cz = 9.0 - j * 1.6 + rr.uniform(-0.2, 0.2)
                if any((cx - qx) ** 2 + (cz - qz) ** 2 < qr ** 2 for qx, qz, qr in claros): continue     # claros entre los cafetos
                cafeto(esc, cx, cz, s=rr.uniform(0.9, 1.15), semilla=i * 15 + j)
        for k in range(8):
            cafeto(esc, rr.uniform(-2, 3.5), rr.uniform(-12, -6), s=rr.uniform(0.9, 1.1), semilla=200 + k)
    for k, (px, pz) in enumerate(((-5.2, -1.0), (-6.4, 2.5), (-5.6, -5.5), (-8.0, -2.5), (-4.8, 6.0))):
        platanera(esc, px, pz, s=rr.uniform(0.9, 1.2), semilla=k * 1.7)
    if lejos:
        for k in range(7):
            cx = -70 + k * 24 + rr.uniform(-6, 6)
            esc.add(esfera(1.0, (24, 40, 30) if dia < 0.5 else (60, 92, 70), 1), cadena(mover(cx, -2, -70), escala(rr.uniform(16, 26), rr.uniform(14, 26), 8)), sesgo=-5)
    luz_cielo = 1.0 - dia
    if luz_cielo > 0.3 and luna_pos:
        luna(esc, *luna_pos, r=3.0); estrellas(esc, luna_pos, semilla=semilla)
    L_ = [Luz(tuple(np.array(luna_pos, float) * 0.5), (150, 170, 230), 90.0, fuerza=0.7 * luz_cielo + 0.1)]
    if li > 0.02:
        L_.append(Luz((fx + 0.2, 1.0, fz + 0.9), (255, 150, 70), 5.5, fuerza=1.0 * li))
        L_.append(Luz((-1.3, 1.2, 0.8), (255, 170, 90), 2.8, fuerza=0.45 * li))                      # lo que sale por la puerta
    if bombillo > 0.05: L_.append(Luz((bx, by - 0.2, bz), (255, 226, 160), 6.0, fuerza=0.8 * bombillo))
    if dia > 0:
        L_.append(Luz((20.0, 16.0, 30.0), (255, 236, 200), 90.0, fuerza=0.9 * dia))
        L_.append(Luz(((VEN_X0 + VEN_X1) / 2, 1.6, -1.0), (255, 240, 210), 4.5, fuerza=0.8 * dia))   # luz de la mañana por la ventana
    return L_

def madre_finca(esc, x, z, yaw=0.0, y=0.0, t=0.0, patasola=0.0, una=None, salto=0.0, llama=0.0, sonrisa=None, ojos=1.0,
                gira=0.0, paso=None, susto=0.0, taza=0.0, pelo_vivo=None, alto=1.0, colores=None, unta=0.0, pote=0.0):
    """doña Inés, la mamá de Camilo: blusa clara, falda azul, delantal blanco, moño canoso y aretes.
    patasola 0-1: la misma cara se tuerce (ojos rojos que brillan, sonrisa enorme con colmillos, piel gris, el pelo suelto y vivo).
    una: una sola pierna en el centro, terminada en pezuña (por defecto, si patasola > 0.5). salto: altura del brinco.
    llama 0-1: la mano derecha arriba, llamando. taza 0-1: ofrece una taza de café con la mano derecha. susto 0-1: cejas y boca.
    colores: dict opcional (piel, vestido, blusa, delantal, pelo, canas, aretes) para usarla como otra mujer (Leyenda 13).
    unta 0-1: la mano derecha a la mejilla (untándose crema). pote 0-1: la izquierda sostiene un pote de crema a la altura del pecho.
    Devuelve (centro de la cara, matriz de la cara)."""
    cl = colores or {}
    PIEL_INES, VESTIDO_INES, BLUSA_INES = cl.get("piel", globals()["PIEL_INES"]), cl.get("vestido", globals()["VESTIDO_INES"]), cl.get("blusa", globals()["BLUSA_INES"])
    DELANTAL, PELO_INES = cl.get("delantal", globals()["DELANTAL"]), cl.get("pelo", globals()["PELO_INES"])
    CANAS, ARETES = cl.get("canas", (150, 146, 140)), cl.get("aretes", (230, 186, 60))
    if una is None: una = patasola > 0.5
    if sonrisa is None: sonrisa = patasola
    if pelo_vivo is None: pelo_vivo = patasola
    base = cadena(mover(x, y + salto, z), rot_y(yaw), escala(alto))
    def P(lx, ly, lz): return tuple((base @ np.array([lx, ly, lz, 1.0]))[:3])
    sw = 0.0 if paso is None else math.sin(paso * 2 * math.pi)
    piel = tuple(int(lerp(a, b, patasola)) for a, b in zip(PIEL_INES, (182, 160, 140)))
    # falda, blusa y delantal
    esc.add(prisma(0.19, 0.34, 1.06, VESTIDO_INES, n=9), cadena(base, mover(0, 1.42, 0), rot_z(0.03 * sw)))
    esc.add(caja(0.36, 0.42, 0.21, BLUSA_INES, base=True), cadena(base, mover(0, 1.04, 0)), sesgo=0.01)
    esc.add(caja(0.3, 0.5, 0.02, DELANTAL), cadena(base, mover(0, 0.86, 0.275), rot_x(0.13)), sesgo=0.03)
    esc.add(caja(0.2, 0.26, 0.012, DELANTAL), cadena(base, mover(0, 1.22, 0.112)), sesgo=0.03)
    esc.add(caja(0.38, 0.04, 0.23, DELANTAL), cadena(base, mover(0, 1.1, 0)), sesgo=0.02)
    for k in range(10):                                                                  # florecitas de la falda
        a = 2 * math.pi * k / 10 + 0.3
        if abs(math.sin(a)) < 0.45 and math.cos(a) > 0: continue
        esc.add(caja(0.05, 0.05, 0.012, (236, 220, 120) if k % 2 else (230, 120, 140)), cadena(base, mover(math.sin(a) * 0.31, 0.5, math.cos(a) * 0.31), rot_y(a)), sesgo=0.04)
    # piernas
    if una:
        segmento(esc, P(0, 0.4, 0), P(0, 0.08, 0.02), 0.075, 0.05, piel, n=6)
        esc.add(caja(0.13, 0.08, 0.17, (30, 22, 18)), cadena(base, mover(0, 0.04, 0.04)), sesgo=0.02)          # pezuña
        esc.add(caja(0.016, 0.082, 0.1, (6, 4, 4)), cadena(base, mover(0, 0.04, 0.08)), sesgo=0.05)
        esc.add(caja(0.15, 0.03, 0.15, (60, 44, 36)), cadena(base, mover(0, 0.1, 0.02)), sesgo=0.03)           # pelo del tobillo
    else:
        for lado in (-1, 1):
            esc.add(prisma(0.045, 0.04, 0.32, piel), cadena(base, mover(lado * 0.09, 0.38, 0.06 * sw * lado)))
            esc.add(caja(0.09, 0.06, 0.2, (40, 30, 26)), cadena(base, mover(lado * 0.09, 0.03, 0.04 + 0.06 * sw * lado)), sesgo=0.02)
    # brazos
    hom_i, hom_d = P(-0.2, 1.42, 0.0), P(0.2, 1.42, 0.0)
    if patasola > 0.5 and llama == 0 and taza == 0:                                     # brazos abiertos, dedos largos
        ci, mi = P(-0.34, 1.18, 0.12), P(-0.42, 0.98, 0.3)
        cd, md = P(0.34, 1.18, 0.12), P(0.42, 0.98, 0.3)
    else:
        ci, mi = P(-0.25, 1.13, 0.05 - 0.08 * sw), P(-0.2, 0.86, 0.13 - 0.12 * sw)
        if pote > 0:
            ci = P(-0.27, lerp(1.13, 1.12, pote), lerp(0.05, 0.16, pote))
            mi = P(lerp(-0.2, -0.1, pote), lerp(0.86, 1.2, pote), lerp(0.13, 0.36, pote))
        if unta > 0:
            ph = math.sin(t * 5.0) * 0.012
            cd = P(lerp(0.25, 0.27, unta), lerp(1.13, 1.22, unta), lerp(0.05, 0.22, unta))
            md = P(lerp(0.2, 0.1, unta), lerp(0.86, 1.6 + ph, unta), lerp(0.13, 0.12, unta))
        elif llama > 0:
            ph = math.sin(t * 7.0)
            cd = P(lerp(0.25, 0.34, llama), lerp(1.13, 1.5, llama), lerp(0.05, 0.16, llama))
            md = P(lerp(0.2, 0.3, llama), lerp(0.86, 1.78 + 0.05 * ph, llama), lerp(0.13, 0.26 + 0.07 * ph, llama))
        elif taza > 0:
            cd = P(0.26, lerp(1.13, 1.12, taza), lerp(0.05, 0.2, taza))
            md = P(lerp(0.2, 0.12, taza), lerp(0.86, 1.1, taza), lerp(0.13, 0.46, taza))
        else:
            cd, md = P(0.25, 1.13, 0.05 + 0.08 * sw), P(0.2, 0.86, 0.13 + 0.12 * sw)
    for h_, c_, m_ in ((hom_i, ci, mi), (hom_d, cd, md)):
        segmento(esc, h_, c_, 0.045, 0.038, BLUSA_INES, n=5)
        segmento(esc, c_, m_, 0.034, 0.026, piel, n=5)
        esc.add(esfera(0.042, piel, 1), mover(*m_))
        if patasola > 0.5:                                                               # uñas largas
            for k in (-1, 0, 1):
                esc.add(caja(0.012, 0.07, 0.012, (40, 32, 28)), cadena(mover(m_[0] + 0.018 * k, m_[1] - 0.06, m_[2] + 0.02)), sesgo=0.04)
    if pote > 0:                                                                         # pote de vidrio con la crema (tapa de lata)
        esc.add(prisma(0.05, 0.05, 0.08, (196, 214, 200), n=8), mover(mi[0], mi[1] + 0.03, mi[2] + 0.02), sesgo=0.08)
        esc.add(prisma(0.052, 0.052, 0.02, (150, 150, 156), n=8), mover(mi[0], mi[1] + 0.11, mi[2] + 0.02), sesgo=0.09)
    if taza > 0:
        esc.add(prisma(0.045, 0.04, 0.09, (240, 238, 230), n=8), mover(md[0], md[1] + 0.08, md[2] + 0.02), sesgo=0.06)
        esc.add(prisma(0.04, 0.04, 0.01, (70, 40, 24), n=8), mover(md[0], md[1] + 0.081, md[2] + 0.02), sesgo=0.07)
    segmento(esc, P(0, 1.44, 0), P(0, 1.56, 0.01), 0.045, 0.04, piel, n=5)
    # cabeza
    H_ = cadena(base, mover(0, 1.67, 0.01), rot_y(gira), rot_z(0.04 * math.sin(t * 0.7) + 0.1 * patasola))
    esc.add(esfera(0.11, piel, 1), cadena(H_, escala(0.92, 1.1, 0.95)))
    rx, ry, rz = 0.101, 0.121, 0.104
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    g = 1.0 + 0.45 * patasola + 0.25 * susto
    for dx in (-1, 1):
        ox, oy = dx * 0.037, 0.016
        rojo = patasola > 0.3
        iris = tuple(int(v * (0.45 + 0.55 * ojos)) for v in (255, 40, 30)) if rojo else (78, 50, 32)
        add(caja(0.048 * g, 0.03 * g, 0.008, (246, 240, 226) if not rojo else (40, 8, 8)), ox, oy, -0.002, emite=rojo, sesgo=0.035)
        add(caja(0.024 * g, 0.024 * g, 0.008, iris), ox, oy, 0.002, emite=rojo, sesgo=0.07)
        add(caja(0.01 * g, 0.012 * g, 0.008, (8, 4, 4) if not rojo else (255, 230, 120)), ox, oy, 0.005, emite=True, sesgo=0.09)
        cz = -dx * (0.12 - 0.35 * susto + 0.35 * patasola)
        add(caja(0.05, 0.009, 0.008, (40, 36, 34)), ox, oy + 0.03 * g + 0.006 * susto, 0.002, rz_=cz, sesgo=0.08)          # cejas
        add(caja(0.01, 0.034, 0.004, tuple(int(v * 0.78) for v in piel)), dx * 0.032, -0.04, 0.0, rz_=dx * 0.35, sesgo=0.05)  # arrugas
    add(caja(0.026, 0.032, 0.014, tuple(int(v * 0.88) for v in piel)), 0, -0.012, 0.006, sesgo=0.06)                    # nariz
    my = -0.056
    if sonrisa > 0.3:                                                                    # la sonrisa de la Patasola: enorme y con colmillos
        ancho = 0.03 + 0.035 * sonrisa
        hb = 0.012 + 0.03 * sonrisa
        add(caja(ancho * 2, hb, 0.008, (30, 6, 8)), 0, my, 0.0, emite=True, sesgo=0.07)
        add(caja(ancho * 1.9, hb * 0.28, 0.008, (240, 236, 222)), 0, my + hb * 0.36, 0.003, sesgo=0.1)
        for dx in (-1, 1):
            add(caja(0.014, 0.05 * sonrisa, 0.01, (250, 248, 236)), dx * ancho * 0.62, my + hb * 0.2 - 0.022 * sonrisa, 0.004, sesgo=0.11)   # colmillos
            add(caja(0.02, 0.01, 0.008, (30, 6, 8)), dx * (ancho + 0.006), my + 0.012, 0.0, rz_=dx * 0.6, emite=True, sesgo=0.07)
    else:
        hb = 0.008 + 0.022 * susto
        add(caja(0.044, 0.01 + hb, 0.008, (130, 60, 60) if susto < 0.3 else (40, 12, 12)), 0, my, 0.0, sesgo=0.06)
    for dx in (-1, 1):                                                                   # aretes dorados
        esc.add(esfera(0.014, ARETES, 0), cadena(H_, mover(dx * 0.1, -0.05, -0.005)), sesgo=0.05)
    # pelo canoso recogido en moño (con patasola se suelta: mechones largos que se mueven solos)
    esc.add(esfera(0.118, PELO_INES, 1), cadena(H_, mover(0, 0.035, -0.024), escala(0.97, 0.98, 1.0)), sesgo=-0.01)
    for dx in (-1, 1):
        esc.add(caja(0.09, 0.03, 0.02, PELO_INES), cadena(H_, mover(dx * 0.046, 0.098, 0.066), rot_x(-0.75), rot_z(dx * 0.35)), sesgo=0.02)
        esc.add(caja(0.012, 0.05, 0.02, CANAS), cadena(H_, mover(dx * 0.06, 0.08, 0.075), rot_x(-0.6)), sesgo=0.03)          # canas
    if pelo_vivo < 0.2:
        esc.add(esfera(0.07, PELO_INES, 1), cadena(H_, mover(0, 0.06, -0.13)), sesgo=0.0)
    else:
        N = 18
        for i in range(N):
            a = math.pi + (i / (N - 1) - 0.5) * 2 * 2.3
            hx_, hz_ = 0.108 * math.sin(a), 0.1 * math.cos(a) - 0.01
            out = 0.2 + pelo_vivo * (0.9 + 0.5 * math.sin(t * 2.6 + i * 1.7))
            M = cadena(H_, mover(hx_, 0.06, hz_), rot_y(a), rot_x(-out))
            Ls = (0.75 + 0.2 * math.sin(i * 2.1)) * pelo_vivo / 3
            for j in range(3):
                c_ = PELO_INES if (i + j) % 3 else CANAS
                esc.add(caja(0.035, Ls * 1.04, 0.014, c_), cadena(M, mover(0, -Ls / 2, 0)))
                M = cadena(M, mover(0, -Ls, 0), rot_x(-0.5 * math.sin(t * 4.0 + i * 0.9 + j * 1.3)), rot_z(0.3 * math.sin(t * 3 + i + j)))
    c = tuple((H_ @ np.array([0, 0.0, 0.1, 1.0]))[:3])
    return c, H_

def camilo(esc, p, x, z, yaw=0.0, cara="neutral", y=0.0):
    """Camilo (recolector, 25 años): camisa clara, pantalón oscuro, sombrero aguadeño. Devuelve la matriz de la cabeza."""
    cab, _ = campesino(esc, p, x, z, yaw=yaw, cara=cara, y=y, camisa=(206, 198, 180), pantalon=(52, 50, 58), piel=(186, 138, 104))
    return cab


# =====================================================================================================
# ---------- LEYENDAS 12 (La Pisadeira): casa colonial de Minas Gerais en Año Nuevo, la abuela en la cama y la vieja de uñas largas ----------
# Reutiliza cuarto_antigua(pared=PARED_MINAS) (cama colonial en CAMA_X, z CAMA_Z0..CAMA_Z1; mesita en MESITA).
#     abuela_cama(esc, t, ojos=1, susto=1)              # la abuela acostada boca arriba (devuelve el centro de la cara)
#     criatura_pisadeira(esc, x, y, z, yaw, t=t)        # vieja flaca en cuclillas (y = altura del asiento), uñas largas, ojos que brillan
#     nieta_minas(esc, p, x, z, yaw, vela_=True, t=t)    # la nieta (veintitantos) en pijama con una vela
#     abuela_pie(esc, p, x, z, yaw, brillo=0, plato_=True)   # la abuela de pie con un plato enorme
# =====================================================================================================
PARED_MINAS = (212, 204, 186)
PIEL_PISA = (184, 186, 166)
TRAPO_PISA = (44, 40, 38)
PELO_PISA = (170, 168, 160)
UNA_PISA = (150, 128, 70)
PIEL_CIDA = (190, 142, 112)
PELO_CIDA = (176, 172, 168)
CAMISON_CIDA = (214, 206, 226)
POS_PECHO = (CAMA_X, 0.86, -2.38)          # donde se sienta la Pisadeira (sobre el pecho de la abuela)

BANDERAS["BR"] = ("h", [(0, 156, 59)], [1])

_bandera_prev_br = bandera
def bandera(img, pais, x, y, w, ondea=0.0, t=0.0):
    """como antes, con el rombo amarillo y el círculo azul de Brasil"""
    if pais != "BR": return _bandera_prev_br(img, pais, x, y, w, ondea, t)
    h = int(w * 2 / 3)
    from PIL import Image as _I
    fl = _I.new("RGB", (w, h), (0, 156, 59)); d = ImageDraw.Draw(fl)
    m = w * 0.085
    d.polygon([(m, h / 2), (w / 2, m * 0.8), (w - m, h / 2), (w / 2, h - m * 0.8)], fill=(255, 223, 0))
    r = h * 0.25
    d.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), fill=(0, 39, 118))
    d.arc((w / 2 - r * 1.6, h / 2 - r * 0.35, w / 2 + r * 1.6, h / 2 + r * 2.6), 235, 305, fill=(255, 255, 255), width=max(2, int(h * 0.045)))
    if ondea:
        a = np.asarray(fl).copy(); out = np.zeros_like(a)
        for i in range(w):
            dy = int(ondea * h * 0.06 * math.sin(i / w * 2 * math.pi + t * 4))
            out[:, i] = np.roll(a[:, i], dy, axis=0)
        fl = _I.fromarray(out)
    img.paste(fl, (int(x), int(y)))
    ImageDraw.Draw(img).rectangle((x - 3, y - 3, x + w + 3, y + h + 3), outline=(0, 0, 0), width=6)
    return h

def abuela_cama(esc, t=0.0, ojos=1.0, susto=0.0, x=CAMA_X, gira=0.0, tilt=0.35, tiembla=0.0):
    """la abuela Cida acostada boca arriba (tapada con la manta), pelo canoso suelto sobre la almohada, arrugas.
    ojos: 0 dormida, 1 abiertos de par en par (paralizada). susto: boca abierta sin poder gritar. Devuelve el centro de la cara."""
    cx, cy, cz = x, POS_CARA_CAMA[1], POS_CARA_CAMA[2]
    g = gira + tiembla * 0.04 * math.sin(t * 37)
    H_ = cadena(mover(cx, cy, cz), rot_z(-g), rot_x(-math.pi / 2 + tilt))
    esc.add(esfera(0.1, PIEL_CIDA, 1), cadena(H_, escala(0.9, 1.1, 0.95)))
    esc.add(esfera(0.106, PELO_CIDA, 1), cadena(H_, mover(0, 0.04, -0.045), escala(0.99, 1.02, 0.85)), sesgo=-0.01)
    _caja_en(esc, cx - 0.24, 0.7, cz - 0.32, cx + 0.24, 0.72, cz - 0.02, PELO_CIDA, sesgo=0.01)                  # pelo suelto en la almohada
    esc.add(caja(0.42, 0.11, 0.2, CAMISON_CIDA), mover(cx, 0.69, cz + 0.22), sesgo=0.0)                             # hombros (camisón)
    rx, ry, rz = 0.09, 0.11, 0.095
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    for dx in (-1, 1):
        ox, oy = dx * 0.034, 0.014
        if ojos < 0.3:
            add(caja(0.036, 0.008, 0.008, (50, 30, 26)), ox, oy, 0.0)
        else:
            add(caja(0.036, 0.016 + 0.014 * ojos, 0.008, (246, 242, 232)), ox, oy, 0.0, sesgo=0.07)                # ojo muy abierto
            add(caja(0.009, 0.009, 0.008, (14, 10, 8)), ox + 0.004 * math.sin(t * 23), oy, 0.003, sesgo=0.09)       # pupila pequeña que tiembla
        add(caja(0.038, 0.006, 0.006, (120, 114, 110)), ox, oy + 0.03 + 0.008 * susto, 0.0, rz_=-dx * 0.25 * susto, sesgo=0.07)   # cejas canosas
        add(caja(0.03, 0.004, 0.004, (150, 100, 84)), ox, oy - 0.022, 0.0, sesgo=0.05)                            # ojeras / arrugas
        add(caja(0.004, 0.03, 0.004, (150, 100, 84)), dx * 0.045, -0.045, 0.0, rz_=dx * 0.3, sesgo=0.05)             # surcos de la boca
    add(caja(0.016, 0.034, 0.012, tuple(int(v * 0.93) for v in PIEL_CIDA)), 0, -0.012, 0.006)                       # nariz
    add(caja(0.032, 0.008 + 0.03 * susto, 0.008, (120, 60, 60) if susto < 0.3 else (34, 10, 10)), 0, -0.056, 0.0)    # boca
    for k in range(3): add(caja(0.05, 0.003, 0.004, (156, 108, 92)), 0, 0.06 + k * 0.012, 0.0, sesgo=0.05)            # arrugas de la frente
    return tuple((H_ @ np.array([0, 0, 0.1, 1.0]))[:3])

def criatura_pisadeira(esc, x, y, z, yaw=0.0, alto=1.0, t=0.0, ojos=1.0, sonrisa=0.7, boca=0.0, inclina=0.0, gira=0.0,
                       manos=None, mira=(0.0, 0.0), dedos=0.0):
    """La Pisadeira: vieja flaquísima en cuclillas (las rodillas por encima de los hombros), piel gris verdosa, trapo oscuro,
    pelo canoso largo y ralo, nariz ganchuda, ojos amarillos que brillan y una sonrisa de dientes torcidos; dedos larguísimos
    con uñas amarillas. (x, y, z) = punto donde se sienta. manos: (mano_izq, mano_der) en el mundo, o None (sobre las rodillas).
    dedos: 0-1, los dedos se mueven/tamborilean. Devuelve (centro de la cara, matriz de la cabeza)."""
    base = cadena(mover(x, y, z), rot_y(yaw), escala(alto))
    def P(a, b, c): return tuple((base @ np.array([a, b, c, 1.0]))[:3])
    A = alto
    # piernas en cuclillas: pies a los lados, rodillas altas
    for lado in (-1, 1):
        cad, rod, pie = P(lado * 0.09, 0.03, -0.02), P(lado * 0.2, 0.42, 0.2), P(lado * 0.24, -0.12, 0.12)
        segmento(esc, cad, rod, 0.05 * A, 0.035 * A, PIEL_PISA); segmento(esc, rod, pie, 0.035 * A, 0.025 * A, PIEL_PISA)
        esc.add(esfera(0.04 * A, tuple(int(v * 0.9) for v in PIEL_PISA), 1), mover(*rod))
        esc.add(caja(0.07 * A, 0.035 * A, 0.16 * A, tuple(int(v * 0.85) for v in PIEL_PISA)), cadena(base, mover(lado * 0.24, -0.13, 0.17)))
        for f in range(3): segmento(esc, P(lado * 0.24 + (f - 1) * 0.022, -0.13, 0.24), P(lado * 0.24 + (f - 1) * 0.026, -0.15, 0.3), 0.008 * A, 0.004 * A, UNA_PISA, n=3)
    # trapo/falda raída y torso encorvado hacia delante
    esc.add(esfera(0.13 * A, TRAPO_PISA, 1), cadena(base, mover(0, 0.06, -0.02), escala(1.1, 0.6, 1.0)))
    for k in range(7):
        a = -1.2 + k * 0.4
        esc.add(caja(0.06 * A, 0.16 * A, 0.01 * A, TRAPO_PISA), cadena(base, mover(0.13 * math.sin(a), -0.02, -0.02 + 0.12 * math.cos(a)), rot_y(a), rot_x(0.3)))
    cuello = (0, 0.5, 0.12 + 0.06 * inclina)
    segmento(esc, P(0, 0.05, -0.03), P(*cuello), 0.09 * A, 0.07 * A, TRAPO_PISA, n=7)
    for lado in (-1, 1): esc.add(esfera(0.045 * A, TRAPO_PISA, 1), mover(*P(lado * 0.1, 0.45, 0.08)))             # hombros huesudos
    segmento(esc, P(*cuello), P(0, 0.58, 0.17 + 0.08 * inclina), 0.03 * A, 0.03 * A, PIEL_PISA)
    H_ = cadena(base, mover(0, 0.66, 0.2 + 0.1 * inclina), rot_y(gira), rot_x(0.25 * inclina), rot_z(0.06 * math.sin(t * 1.1)))
    esc.add(esfera(0.1, PIEL_PISA, 1), cadena(H_, escala(0.85, 1.12, 0.9)))
    rx, ry, rz = 0.085, 0.112, 0.09
    def S(xl, yl): return rz * math.sqrt(max(0.0, 1 - (xl / rx) ** 2 - (yl / ry) ** 2))
    def add(m, xl, yl, dz=0.0, rz_=0.0, emite=False, sesgo=0.06):
        esc.add(m, cadena(H_, mover(xl, yl, S(xl, yl) + dz), rot_z(rz_)), emite=emite, sesgo=sesgo)
    for dx in (-1, 1):
        ox, oy = dx * 0.033, 0.02
        add(caja(0.052, 0.044, 0.008, (10, 8, 6)), ox, oy, -0.003, emite=True, sesgo=0.035)                     # cuencas hundidas
        add(caja(0.036, 0.028, 0.008, tuple(int(v * (0.35 + 0.65 * ojos)) for v in (255, 226, 90))), ox + mira[0] * 0.006, oy + mira[1] * 0.004, 0.002, emite=True, sesgo=0.07)
        add(caja(0.01, 0.022, 0.008, (12, 4, 2)), ox + mira[0] * 0.008, oy + mira[1] * 0.004, 0.005, emite=True, sesgo=0.09)   # pupila de gato
        add(caja(0.05, 0.01, 0.01, (90, 92, 84)), ox, oy + 0.032, 0.002, rz_=dx * 0.4, sesgo=0.08)                # cejas fruncidas
        add(caja(0.012, 0.045, 0.006, tuple(int(v * 0.72) for v in PIEL_PISA)), dx * 0.058, -0.03, -0.004, sesgo=0.04)   # mejillas hundidas
        esc.add(caja(0.02, 0.06, 0.02, PIEL_PISA), cadena(H_, mover(dx * 0.088, 0.01, -0.01), rot_z(-dx * 0.25)))       # orejas largas
        add(caja(0.006, 0.006, 0.006, (70, 60, 40)), dx * 0.02, 0.07, 0.0, sesgo=0.05)                              # verrugas
    esc.add(caja(0.022, 0.06, 0.03, tuple(int(v * 0.95) for v in PIEL_PISA)), cadena(H_, mover(0, -0.01, rz + 0.012), rot_x(0.35)))   # nariz ganchuda
    esc.add(caja(0.018, 0.022, 0.03, tuple(int(v * 0.9) for v in PIEL_PISA)), cadena(H_, mover(0, -0.04, rz + 0.026), rot_x(-0.6)))
    ancho = 0.03 + 0.032 * sonrisa
    my = -0.066
    hb = 0.012 + 0.03 * boca
    add(caja(ancho * 2, hb + 0.01 * sonrisa, 0.008, (24, 6, 6)), 0, my, 0.0, emite=True, sesgo=0.06)                  # boca
    nd = int(5 + 3 * sonrisa)
    for i in range(nd):                                                                                      # dientes torcidos y amarillos
        if i in (1, nd - 2): continue
        xl = -ancho + (i + 0.5) * 2 * ancho / nd
        curva = 0.014 * (xl / max(ancho, 1e-3)) ** 2 * sonrisa
        for dy, hg in ((hb * 0.35, 0.013), (-hb * 0.45, 0.01)):
            add(caja(2 * ancho / nd * 0.7, hg, 0.008, (220, 206, 150)), xl, my + dy + curva, 0.003, rz_=0.2 * math.sin(i * 2.7), sesgo=0.1)
    add(caja(0.03, 0.02, 0.008, tuple(int(v * 0.85) for v in PIEL_PISA)), 0, -0.1, -0.003, sesgo=0.04)               # barbilla puntiaguda
    # pelo canoso largo y ralo: mechones que caen por la espalda y los lados de la cara
    esc.add(esfera(0.104, PELO_PISA, 1), cadena(H_, mover(0, 0.035, -0.03), escala(0.9, 1.05, 0.9)), sesgo=-0.01)
    N = 16
    for i in range(N):
        a = math.pi + (i / (N - 1) - 0.5) * 2 * 2.0
        p0 = H_ @ np.array([0.092 * math.sin(a), 0.06, 0.085 * math.cos(a) - 0.02, 1.0])
        larg = 0.38 + 0.12 * math.sin(i * 2.3)
        p1 = p0[:3] + np.array([0.06 * math.sin(a) + 0.02 * math.sin(t * 1.5 + i), -larg, 0.05 * math.cos(a) - 0.04])
        c_ = PELO_PISA if i % 3 else (120, 118, 112)
        segmento(esc, tuple(p0[:3]), tuple(p1), 0.011, 0.004, c_, n=3)
    # brazos larguísimos y huesudos, dedos muy largos con uñas amarillas
    for j, lado in enumerate((-1, 1)):
        hom = P(lado * 0.12, 0.46, 0.08)
        if manos is not None:
            mano = tuple(manos[j])
            codo = tuple((np.array(hom) + np.array(mano)) / 2 + np.array([0, 0.12, 0]) + (np.array(P(lado, 0, 0)) - np.array(P(0, 0, 0))) * 0.12)
        else:
            mano, codo = P(lado * 0.17, 0.45, 0.33), P(lado * 0.27, 0.28, 0.16)
        segmento(esc, hom, codo, 0.026 * A, 0.02 * A, PIEL_PISA); segmento(esc, codo, mano, 0.02 * A, 0.018 * A, PIEL_PISA)
        esc.add(esfera(0.025 * A, PIEL_PISA, 1), mover(*codo)); esc.add(esfera(0.03 * A, PIEL_PISA, 1), mover(*mano))
        dv = np.array(mano) - np.array(codo); dv /= max(1e-6, np.linalg.norm(dv))
        lat = np.cross(dv, np.array([0, 1.0, 0])); lat /= max(1e-6, np.linalg.norm(lat))
        for f in range(4):
            mv = dedos * 0.03 * math.sin(t * 9 + f * 1.4 + lado)
            off = lat * (f - 1.5) * 0.017 * A
            p1 = np.array(mano) + off + dv * 0.1 * A + np.array([0, -0.04 + mv, 0])
            p2 = p1 + dv * 0.08 * A + np.array([0, -0.05 + mv, 0])
            segmento(esc, tuple(np.array(mano) + off), tuple(p1), 0.008 * A, 0.006 * A, PIEL_PISA, n=3, sesgo=0.06)
            segmento(esc, tuple(p1), tuple(p2), 0.006 * A, 0.005 * A, PIEL_PISA, n=3, sesgo=0.06)
            segmento(esc, tuple(p2), tuple(p2 + dv * 0.06 * A + np.array([0, -0.035, 0])), 0.006 * A, 0.0015 * A, UNA_PISA, n=3, sesgo=0.08)   # uña
    return tuple((H_ @ np.array([0, 0, 0.1, 1.0]))[:3]), H_

def pelo_nieta(col=(34, 22, 18)):
    """extra_cabeza: melena oscura por los hombros con raya al medio"""
    def f(e, cab, u):
        e.add(esfera(u(26), col, 1), cadena(cab, mover(0, u(7), -u(6)), escala(1.02, 0.95, 0.95)), sesgo=-0.01)
        e.add(caja(u(50), u(40), u(18), col), cadena(cab, mover(0, -u(16), -u(12))), sesgo=-0.01)
    return f

def nieta_minas(esc, p, x, z, yaw=0.0, cara="neutral", y=0.0, vela_=True, t=0.0):
    """la nieta Bia (unos 25 años): pijama azul claro, melena oscura; con vela_ sostiene una vela delante del pecho.
    Devuelve (matriz de la cabeza, luz de la vela o None)."""
    cab = humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=(120, 156, 200), piel=(176, 128, 96), pantalon=(96, 126, 170), cara=cara,
                 extra_cabeza=pelo_nieta())
    if not vela_: return cab, None
    M = cadena(mover(x, y, z), rot_y(yaw))
    pv = tuple((M @ np.array([0.0, 1.05, 0.3, 1.0]))[:3])
    esc.add(prisma(0.06, 0.06, 0.015, (200, 190, 170), n=10), mover(pv[0], pv[1] - 0.01, pv[2]))                   # platito
    vela(esc, pv[0], pv[1], pv[2], alto=0.12, r=0.025, llama=1.0, t=t)
    return cab, Luz((pv[0], pv[1] + 0.18, pv[2]), (255, 180, 110), 3.6, fuerza=0.9)

def plato_comida(esc, x, y, z, s=1.0):
    """plato hondo enorme lleno: arroz, frijoles negros y un trozo de carne (la comida de Año Nuevo)"""
    esc.add(prisma(0.2 * s, 0.14 * s, 0.05 * s, (236, 232, 222), n=14), mover(x, y, z), sesgo=0.02)
    esc.add(esfera(0.15 * s, (240, 236, 220), 1), cadena(mover(x - 0.04 * s, y + 0.05 * s, z), escala(1.0, 0.45, 1.0)), sesgo=0.03)   # arroz
    esc.add(esfera(0.1 * s, (40, 26, 22), 1), cadena(mover(x + 0.07 * s, y + 0.06 * s, z + 0.03 * s), escala(1.0, 0.5, 1.0)), sesgo=0.04)   # frijoles
    esc.add(caja(0.1 * s, 0.05 * s, 0.07 * s, (130, 66, 40)), cadena(mover(x - 0.02 * s, y + 0.11 * s, z - 0.05 * s), rot_y(0.4)), sesgo=0.05)

def abuela_pie(esc, p, x, z, yaw=0.0, cara="neutral", y=0.0, brillo=0.0, plato_=True):
    """la abuela Cida de pie: vestido de flores, delantal, pelo canoso en moño. brillo: los ojos se vuelven amarillos y brillan.
    Con plato_ lleva el plato enorme delante. Devuelve la matriz de la cabeza."""
    def extra(e, cab, u):
        e.add(esfera(u(26), PELO_CIDA, 1), cadena(cab, mover(0, u(6), -u(5)), escala(1.0, 0.95, 0.95)), sesgo=-0.01)
        e.add(esfera(u(12), PELO_CIDA, 1), cadena(cab, mover(0, u(6), -u(26))), sesgo=0.01)
        if brillo > 0:
            for dx in (-1, 1):
                e.add(caja(u(9), u(6), u(3), tuple(int(v * brillo) for v in (255, 220, 80))), cadena(cab, mover(dx * u(12), u(4), u(20))), emite=True, sesgo=0.12)
    cab = humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=(60, 96, 140), piel=PIEL_CIDA, pantalon=(60, 96, 140), cara=cara, extra_cabeza=extra)
    M = cadena(mover(x, y, z), rot_y(yaw))
    esc.add(caja(0.36, 0.5, 0.02, (232, 226, 210)), cadena(M, mover(0, 0.62, 0.115)), sesgo=0.03)               # delantal
    for k in range(9):                                                                                       # flores del vestido
        esc.add(caja(0.035, 0.035, 0.01, (230, 200, 90) if k % 2 else (220, 90, 110)), cadena(M, mover(-0.13 + (k % 3) * 0.13, 0.95 + (k // 3) * 0.12, 0.105)), sesgo=0.05)
    if plato_:
        pp = tuple((M @ np.array([0.0, 0.98, 0.34, 1.0]))[:3])
        plato_comida(esc, *pp, s=1.0)
    return cab


# =====================================================================================================
# ---------- LEYENDAS 13 (La Calchona): casa de campo del sur de Chile, la mamá que se unta la crema y la oveja negra ----------
#     esc = escena(niebla=((12, 10, 10), 7.0, 30.0), amb=0.12); L, pv = cuarto_calchona(esc, t=t)   # dormitorio de tablas
#         cama en CAMA_CL (x, z0, z1); cómoda con espejo en la pared del fondo (ESPEJO_CL = centro del espejo); ventana este.
#     mama_calchona(esc, x, z, yaw, unta=1, pote=1)       # la mamá (madre_finca con otros colores): chaleco burdeos, chal rojo
#     cabeza_oveja(esc, H, ojos=1, boca=0, humanos=0)      # cabeza de oveja negra (H mira a +z): ojos de brasa o los de la mamá
#     oveja_espejo(esc, t)                                 # la cabeza de oveja "dentro" del espejo (el reflejo de la mamá)
#     criatura_calchona(esc, x, z, yaw, t=t, chal=0)       # la oveja negra entera (cuatro patas, lana, chal rojo opcional)
#     casa_campo_cl(esc, luz=1, dia=0, farol=1)            # fuera: casa de adobe encalada con corredor y tejas, álamos, cordillera
#     matias(esc, p, x, z, yaw)                            # Matías (19 años): chaleco de lana gris, jeans
# =====================================================================================================
BANDERAS["CL"] = BANDERAS.get("CL", ("h", [(255, 255, 255), (213, 43, 30)], [1, 1]))
TABLA_CL = (112, 78, 54)
TABLA_CL2 = (96, 66, 46)
PISO_CL = (88, 60, 42)
CAL_CL = (214, 206, 188)
TEJA_CL = (150, 62, 42)
LANA_CL = (30, 27, 28)
LANA_CL2 = (58, 54, 56)
CARA_OV = (84, 78, 80)
CHAL_CL = (176, 30, 40)
CAMA_CL = (-1.45, -3.1, -1.0)
COMODA_CL = (0.85, -2.95)
ESPEJO_CL = (0.85, 1.72, -3.17)
VEN_CL = (2.4, 1.6, -1.1)                      # centro de la ventana (pared este, x = 2.4)
MAMA_CL = dict(piel=(204, 160, 128), vestido=(58, 54, 66), blusa=(120, 34, 48), delantal=(96, 90, 100), pelo=(34, 26, 24),
               canas=(70, 60, 56), aretes=(210, 210, 220))

def cabeza_oveja(esc, H_, t=0.0, ojos=1.0, boca=0.0, humanos=0.0, lagrima=0.0):
    """cabeza de oveja negra (H_ mira a +z): cara gris oscura de hocico largo, orejas caídas, copete de lana negra y
    ojos que brillan como brasas con la pupila horizontal; humanos=1: los ojos castaños de la mamá (con lágrima)."""
    esc.add(esfera(0.11, CARA_OV, 1), cadena(H_, mover(0, 0.03, -0.01), escala(0.86, 0.98, 1.0)))                 # cráneo
    S_ = cadena(H_, mover(0, 0.0, 0.03), rot_x(0.55))                                                          # eje del hocico
    esc.add(caja(0.12, 0.11, 0.2, CARA_OV), cadena(S_, mover(0, 0, 0.1)), sesgo=0.02)
    esc.add(esfera(0.072, tuple(int(v * 0.92) for v in CARA_OV), 1), cadena(S_, mover(0, -0.005, 0.2), escala(1.0, 0.85, 1.0)), sesgo=0.03)   # morro
    esc.add(caja(0.08, 0.035, 0.03, (20, 16, 18)), cadena(S_, mover(0, 0.025, 0.265)), emite=True, sesgo=0.06)    # nariz
    ab = 0.012 + 0.06 * boca
    esc.add(caja(0.085, ab, 0.05, (60, 10, 16)), cadena(S_, mover(0, -0.05 - ab / 2, 0.22)), emite=True, sesgo=0.05)   # boca (bala/llora)
    if boca > 0.3:
        for k in range(4):
            esc.add(caja(0.016, 0.02, 0.012, (226, 220, 196)), cadena(S_, mover(-0.027 + k * 0.018, -0.052, 0.245)), sesgo=0.08)
    # orejas caídas
    for dx in (-1, 1):
        O = cadena(H_, mover(dx * 0.085, 0.07, -0.01), rot_z(dx * (-1.9 + 0.08 * math.sin(t * 2.0 + dx))), rot_y(dx * 0.2))
        esc.add(caja(0.035, 0.15, 0.065, CARA_OV), cadena(O, mover(0, 0.075, 0)), sesgo=0.02)
        esc.add(caja(0.012, 0.11, 0.04, (150, 96, 100)), cadena(O, mover(0, 0.075, 0.02)), sesgo=0.04)
    # copete de lana
    for i, (lx, ly, lz, r) in enumerate(((0, 0.13, -0.02, 0.07), (-0.06, 0.11, -0.05, 0.06), (0.06, 0.11, -0.05, 0.06), (0, 0.1, -0.1, 0.07),
                                         (-0.05, 0.14, 0.03, 0.045), (0.05, 0.14, 0.03, 0.045), (0, 0.05, -0.12, 0.08))):
        esc.add(esfera(r, LANA_CL2 if i % 3 == 0 else LANA_CL, 1), cadena(H_, mover(lx, ly, lz)), sesgo=-0.005)
    # ojos
    for dx in (-1, 1):
        E = cadena(H_, mover(dx * 0.058, 0.045, 0.075), rot_y(dx * 0.42))
        if humanos > 0.5:
            esc.add(caja(0.05, 0.03, 0.012, (236, 228, 214)), E, emite=True, sesgo=0.06)
            esc.add(caja(0.026, 0.026, 0.012, (110, 66, 36)), cadena(E, mover(-dx * 0.004, 0, 0.004)), emite=True, sesgo=0.08)
            esc.add(caja(0.011, 0.011, 0.012, (6, 4, 4)), cadena(E, mover(-dx * 0.004, 0, 0.008)), emite=True, sesgo=0.1)
            esc.add(caja(0.054, 0.008, 0.014, (50, 44, 46)), cadena(E, mover(0, 0.022, 0.004), rot_z(dx * 0.25)), sesgo=0.1)   # párpado triste
            if lagrima > 0:
                ly_ = -0.03 - 0.06 * lagrima
                esc.add(caja(0.012, 0.03, 0.012, (170, 210, 255)), cadena(E, mover(dx * 0.01, ly_, 0.006)), emite=True, sesgo=0.1)
        else:
            g = tuple(int(v * (0.35 + 0.65 * ojos)) for v in (255, 176, 30))
            esc.add(caja(0.056, 0.04, 0.012, (24, 8, 6)), E, emite=True, sesgo=0.05)
            esc.add(caja(0.046, 0.032, 0.012, g), cadena(E, mover(0, 0, 0.004)), emite=True, sesgo=0.07)
            esc.add(caja(0.032, 0.009, 0.012, (6, 2, 2)), cadena(E, mover(0, 0, 0.008)), emite=True, sesgo=0.09)   # pupila de cabra
    return tuple((H_ @ np.array([0, 0.03, 0.12, 1.0]))[:3])

def chal_cuello(esc, M, col=CHAL_CL, r=0.16):
    """chal de lana roja anudado al cuello (M: matriz en la base del cuello, +z adelante) con flecos"""
    for k in range(10):
        a = 2 * math.pi * k / 10
        esc.add(caja(0.09, 0.07, 0.04, col if k % 2 else tuple(int(v * 0.85) for v in col)), cadena(M, rot_y(a), mover(0, 0, r)), sesgo=0.03)
    esc.add(caja(0.16, 0.22, 0.03, col), cadena(M, mover(0, -0.12, r + 0.02), rot_x(0.2)), sesgo=0.04)            # la punta que cuelga
    for k in range(5):
        esc.add(caja(0.012, 0.06, 0.012, (220, 200, 150)), cadena(M, mover(-0.06 + k * 0.03, -0.25, r + 0.05)), sesgo=0.05)

def criatura_calchona(esc, x, z, yaw=0.0, y=0.0, t=0.0, ojos=1.0, boca=0.0, gira=0.0, tilt=0.0, humanos=0.0, lagrima=0.0,
                      chal=0.0, alto=1.15, paso=None):
    """La Calchona: una oveja negra grande de lana apelmazada, patas flacas y la cabeza de cabeza_oveja.
    chal: lleva al cuello el chal rojo de la mamá. Devuelve (centro de la cara, matriz de la cabeza)."""
    import random as _r
    rr = _r.Random(13)
    base = cadena(mover(x, y, z), rot_y(yaw), escala(alto))
    sw = 0.0 if paso is None else math.sin(paso * 2 * math.pi)
    for i in range(26):                                                                       # cuerpo de lana
        a = rr.uniform(0, 2 * math.pi); b = rr.uniform(-1, 1)
        lx, ly, lz = 0.22 * math.cos(a) * math.sqrt(1 - b * b), 0.62 + 0.2 * math.sin(a) * math.sqrt(1 - b * b), 0.4 * b
        esc.add(esfera(rr.uniform(0.11, 0.16), LANA_CL2 if i % 4 == 0 else LANA_CL, 1), cadena(base, mover(lx, ly, lz)))
    esc.add(esfera(0.27, LANA_CL, 1), cadena(base, mover(0, 0.63, 0), escala(1.0, 0.85, 1.7)))
    for sx in (-1, 1):                                                                         # patas
        for sz, fase in ((0.3, 0.0), (-0.3, 0.5)):
            d_ = 0.06 * math.sin((paso or 0) * 2 * math.pi + fase * math.pi * 2 + (sx > 0) * math.pi) if paso is not None else 0.0
            p0 = tuple((base @ np.array([sx * 0.13, 0.5, sz, 1.0]))[:3]); p1 = tuple((base @ np.array([sx * 0.13, 0.04, sz + d_, 1.0]))[:3])
            segmento(esc, p0, p1, 0.035, 0.025, (44, 40, 42), n=5)
            esc.add(caja(0.06, 0.05, 0.07, (14, 12, 12)), cadena(base, mover(sx * 0.13, 0.025, sz + d_ + 0.01)), sesgo=0.02)
    esc.add(esfera(0.06, LANA_CL, 1), cadena(base, mover(0, 0.68, -0.46)))                    # cola
    cu0 = tuple((base @ np.array([0, 0.72, 0.34, 1.0]))[:3]); cu1 = tuple((base @ np.array([0, 0.9, 0.5, 1.0]))[:3])
    segmento(esc, cu0, cu1, 0.12, 0.09, LANA_CL, n=6)
    if chal > 0: chal_cuello(esc, cadena(base, mover(0, 0.86, 0.47), rot_x(-0.5)), r=0.1)
    H_ = cadena(base, mover(0, 0.98, 0.56), rot_y(gira), rot_x(tilt + 0.05 * math.sin(t * 1.3)), rot_z(0.03 * sw))
    c = cabeza_oveja(esc, H_, t=t, ojos=ojos, boca=boca, humanos=humanos, lagrima=lagrima)
    return c, H_

def oveja_espejo(esc, t=0.0, ojos=1.0, boca=0.0, s=1.5, gira=0.0):
    """la cabeza de la oveja negra 'dentro' del espejo de la cómoda (el reflejo de la mamá): pegada al vidrio y aplanada"""
    ex, ey, ez = ESPEJO_CL
    H_ = cadena(mover(ex, ey - 0.08, ez + 0.08), escala(s, s, s * 0.55), rot_y(gira), rot_x(-0.1))
    return cabeza_oveja(esc, H_, t=t, ojos=ojos, boca=boca)

def cuarto_calchona(esc, t=0.0, vela_on=1.0, dia=0.0, ventana_abierta=0.0, ocupada=False, espejo=True, cortina=0.0):
    """dormitorio de una casa de campo del sur de Chile: paredes de tablas, piso de madera, cama de la mamá con frazada,
    cómoda con espejo y vela en la pared del fondo, ventana en la pared este con cortina. Devuelve (luces, posición de la llama)."""
    habitacion(esc, -2.4, 2.4, -3.2, 2.4, alto=2.7, col_pared=TABLA_CL, suelo=PISO_CL, techo=(70, 50, 36), div=6)
    for k in range(13):                                                                       # juntas de las tablas
        xk = -2.35 + k * 0.4
        _caja_en(esc, xk, 0.0, -3.19, xk + 0.02, 2.7, -3.17, TABLA_CL2, sesgo=0.01)
    for k in range(14):
        zk = -3.1 + k * 0.4
        _caja_en(esc, -2.39, 0.0, zk, -2.37, 2.7, zk + 0.02, TABLA_CL2, sesgo=0.01)
        _caja_en(esc, 2.37, 0.0, zk, 2.39, 2.7, zk + 0.02, TABLA_CL2, sesgo=0.01)
    for k in range(4): _caja_en(esc, -2.4, 2.5, -3.0 + k * 1.4, 2.4, 2.65, -2.85 + k * 1.4, (64, 44, 30))        # vigas
    cama_colonial(esc, x=CAMA_CL[0], z0=CAMA_CL[1], z1=CAMA_CL[2], ocupada=ocupada, revuelta=0.5)
    # cómoda con espejo
    cx, cz = COMODA_CL
    _caja_en(esc, cx - 0.55, 0, cz - 0.25, cx + 0.55, 0.85, cz + 0.25, (84, 54, 36))
    for k in range(3):
        _caja_en(esc, cx - 0.5, 0.1 + k * 0.25, cz + 0.25, cx + 0.5, 0.3 + k * 0.25, cz + 0.27, (100, 66, 44), sesgo=0.03)
        _caja_en(esc, cx - 0.04, 0.18 + k * 0.25, cz + 0.27, cx + 0.04, 0.22 + k * 0.25, cz + 0.3, (190, 170, 110), sesgo=0.05)
    _caja_en(esc, cx - 0.58, 0.85, cz - 0.27, cx + 0.58, 0.89, cz + 0.27, (110, 74, 50), sesgo=0.02)
    ex, ey, ez = ESPEJO_CL
    _caja_en(esc, ex - 0.42, ey - 0.55, -3.19, ex + 0.42, ey + 0.55, -3.15, (70, 46, 30), sesgo=0.02)                    # marco
    if espejo:
        _caja_en(esc, ex - 0.35, ey - 0.48, -3.15, ex + 0.35, ey + 0.48, -3.13, (36, 44, 54), emite=True, sesgo=0.03)    # vidrio
        for k in range(3):                                                                                              # reflejos del vidrio
            _caja_en(esc, ex + 0.12 + k * 0.06, ey + 0.2 - k * 0.06, -3.13, ex + 0.14 + k * 0.06, ey + 0.42 - k * 0.06, -3.125,
                     (70, 82, 96), emite=True, sesgo=0.04)
    pv = vela(esc, cx - 0.35, 0.89, cz + 0.08, alto=0.16, r=0.03, llama=vela_on, t=t)
    _caja_en(esc, cx + 0.2, 0.89, cz - 0.05, cx + 0.32, 0.92, cz + 0.07, (190, 180, 170), sesgo=0.05)                     # peineta
    # ventana este con cortina
    vx, vy, vz = VEN_CL
    noche, claro = np.array((14, 22, 46)), np.array((200, 214, 236))
    cielo = noche * (1 - dia) + claro * dia
    _caja_en(esc, 2.37, vy - 0.6, vz - 0.55, 2.4, vy + 0.6, vz + 0.55, tuple(int(v) for v in cielo), emite=True)
    _caja_en(esc, 2.32, vy - 0.66, vz - 0.61, 2.38, vy + 0.66, vz - 0.55, (80, 56, 40)); _caja_en(esc, 2.32, vy - 0.66, vz + 0.55, 2.38, vy + 0.66, vz + 0.61, (80, 56, 40))
    _caja_en(esc, 2.32, vy - 0.66, vz - 0.61, 2.38, vy - 0.6, vz + 0.61, (80, 56, 40)); _caja_en(esc, 2.32, vy + 0.6, vz - 0.61, 2.38, vy + 0.66, vz + 0.61, (80, 56, 40))
    if ventana_abierta < 0.5:
        _caja_en(esc, 2.33, vy - 0.6, vz - 0.02, 2.37, vy + 0.6, vz + 0.02, (80, 56, 40)); _caja_en(esc, 2.33, vy - 0.02, vz - 0.55, 2.37, vy + 0.02, vz + 0.55, (80, 56, 40))
    for k in range(4):                                                                         # cortina (ondea si hay viento)
        dz = 0.05 * math.sin(t * 3.0 + k) * cortina
        _caja_en(esc, 2.25 - 0.05 * cortina * k, vy - 0.7, vz - 0.75 + k * 0.1 + dz, 2.3, vy + 0.7, vz - 0.66 + k * 0.1 + dz,
                 (190, 176, 150) if k % 2 else (176, 160, 136), sesgo=0.04)
    _caja_en(esc, -0.1, 1.7, -3.17, -0.06, 2.0, -3.15, (60, 40, 28)); _caja_en(esc, -0.17, 1.86, -3.17, 0.01, 1.9, -3.15, (60, 40, 28))   # crucecita
    L_ = []
    if vela_on > 0.02: L_.append(Luz((pv[0], pv[1] + 0.12, pv[2] + 0.15), (255, 176, 104), 4.8, fuerza=0.95 * vela_on))
    L_.append(Luz((2.0, 2.0, -1.1), (120, 150, 235), 4.5, fuerza=0.4 * (1 - dia) + 0.9 * dia))
    if dia > 0: L_.append(Luz((0.0, 2.4, 0.5), (240, 236, 226), 7.0, fuerza=0.5 * dia))
    return L_, pv

def mama_calchona(esc, x, z, yaw=0.0, t=0.0, **kw):
    """la mamá de Matías (cuarenta y tantos): falda oscura, chaleco burdeos, pelo negro en moño y el chal rojo al cuello"""
    c, H_ = madre_finca(esc, x, z, yaw=yaw, t=t, colores=MAMA_CL, **kw)
    alto = kw.get("alto", 1.0)
    chal_cuello(esc, cadena(mover(x, kw.get("y", 0.0), z), rot_y(yaw), escala(alto), mover(0, 1.46, 0.0)), r=0.13)
    return c, H_

def matias(esc, p, x, z, yaw=0.0, cara="neutral", y=0.0, pote=False):
    """Matías (19 años): chaleco de lana gris con rombos, jeans, pelo negro corto. pote: lleva el pote de crema en la mano derecha."""
    def extra(e, cab, u):
        e.add(esfera(u(25), (22, 18, 16), 1), cadena(cab, mover(0, u(9), -u(6)), escala(1.0, 0.85, 1.0)), sesgo=-0.01)
    cab = humano(esc, p, x=x, z=z, y=y, yaw=yaw, ropa=(104, 106, 110), piel=(196, 150, 118), pantalon=(48, 62, 96), cara=cara, extra_cabeza=extra)
    M = cadena(mover(x, y, z), rot_y(yaw))
    for k in range(3):
        esc.add(caja(0.06, 0.06, 0.01, (150, 40, 44)), cadena(M, mover(-0.08 + k * 0.08, 1.2, 0.105), rot_z(0.785)), sesgo=0.05)
    if pote:
        s = 1.75 / 3.06; u = lambda v: v / 100 * s
        a = math.radians(p.get("a2u", 0)); al = math.radians(p.get("a2l", 0))
        hx = u(22)
        ly = 0.98 + 0.55 * 0.6 * (1 - math.cos(a)) - 0.05 * (1 - math.cos(a + al))
        hz = 0.32 * math.sin(a) + 0.25 * math.sin(a + al)
        P = cadena(M, mover(hx, min(1.5, 1.42 - 0.3 * math.cos(a) - 0.25 * math.cos(a + al)), hz + 0.05))
        esc.add(prisma(0.05, 0.05, 0.08, (196, 214, 200), n=8), P, sesgo=0.1)
        esc.add(prisma(0.052, 0.052, 0.02, (150, 150, 156), n=8), cadena(P, mover(0, 0.08, 0)), sesgo=0.11)
    return cab

def alamo(esc, x, z, alto=11.0, semilla=0, col=(22, 26, 20)):
    """álamo: tronco recto y copa alta y estrecha (los del campo chileno)"""
    segmento(esc, (x, 0, z), (x, alto * 0.35, z), 0.16, 0.12, (40, 34, 30), n=5)
    for k in range(3):
        esc.add(esfera(1.0, col if k % 2 else tuple(int(v * 1.15) for v in col), 1),
                cadena(mover(x + 0.1 * math.sin(semilla + k), alto * (0.45 + 0.17 * k), z), escala(0.9 - 0.18 * k, alto * 0.2, 0.9 - 0.18 * k)), sesgo=-0.2)

def cordillera(esc, z=-90.0, semilla=5, dia=0.0):
    """la cordillera de los Andes al fondo: cerros azulados con nieve en las cumbres"""
    import random as _r
    rr = _r.Random(semilla)
    col = tuple(int(a * (1 - dia) + b * dia) for a, b in zip((40, 44, 62), (110, 120, 150)))
    for k in range(9):
        cx = -110 + k * 27 + rr.uniform(-6, 6); h = rr.uniform(22, 36); r = rr.uniform(18, 26)
        esc.add(prisma(r, 0.5, h, col, n=6), mover(cx, 0, z + rr.uniform(-8, 8)), sesgo=-5)
        esc.add(prisma(r * 0.3, 0.4, h * 0.3, (196, 202, 220), n=6), mover(cx, h * 0.7, z + rr.uniform(-8, 8) * 0), sesgo=-4.5)

def corral_cl(esc, x0, x1, z0, z1, col=(86, 64, 44)):
    """corral de palos: postes cada metro y dos varas horizontales"""
    for (a, b, c, d) in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)):
        n = max(1, int(round(max(abs(c - a), abs(d - b)))))
        for i in range(n + 1):
            px, pz = a + (c - a) * i / n, b + (d - b) * i / n
            _caja_en(esc, px - 0.05, 0, pz - 0.05, px + 0.05, 1.15, pz + 0.05, col)
        for yy in (0.55, 0.95):
            esc.add(caja(max(abs(c - a), 0.06), 0.06, max(abs(d - b), 0.06), col), mover((a + c) / 2, yy, (b + d) / 2), sesgo=0.02)

def casa_campo_cl(esc, luz=1.0, dia=0.0, farol=1.0, t=0.0, luna_pos=(-10.0, 16.0, -58.0), semilla=3, corral=True):
    """casa de campo del sur de Chile (fachada en z=0, puerta x=-1.8..-0.8, ventana VEN_X0..VEN_X1): adobe encalado,
    tejado de tejas con corredor sobre postes, farol junto a la puerta; pasto, álamos, un corral y la cordillera nevada.
    Devuelve las luces."""
    import random as _r
    rr = _r.Random(semilla)
    pasto = tuple(int(a * (1 - dia) + b * dia) for a, b in zip((34, 44, 30), (70, 92, 52)))
    esc.add(subdividir(plano(160, 160, pasto), 32), mover(0, 0, -40), fondo=True)
    for i in range(12):
        esc.add(plano(1.6, 1.02, (92, 78, 60)), mover(-1.3 + 0.1 * math.sin(i * 0.9), 0.01, 0.6 + i * 1.0), fondo=True, sesgo=6.0)
    _frente(esc, -0.25, 0.0, CAL_CL)
    _caja_en(esc, -3.5, 0, -4.25, 3.5, 2.7, -4.0, CAL_CL)
    _caja_en(esc, -3.5, 0, -4.25, -3.25, 2.7, 0.0, CAL_CL)
    _caja_en(esc, 3.25, 0, -4.25, 3.5, 2.7, 0.0, CAL_CL)
    _caja_en(esc, -3.5, 0, -0.02, 3.5, 0.35, 0.02, (120, 96, 80), sesgo=0.05)                                 # zócalo
    # interior que se ve por la ventana y la puerta
    _caja_en(esc, -3.25, 0, -1.2, 3.25, 2.7, -1.15, tuple(int(v * (0.25 + 0.75 * luz)) for v in (150, 100, 60)), emite=luz > 0.05)
    # tejado a dos aguas (cumbrera a lo largo de x) y alero sobre el corredor
    for sgn, zc in ((1, 0.55), (-1, -2.6)):
        esc.add(caja(7.8, 0.14, 3.6, TEJA_CL), cadena(mover(0, 3.4, zc), rot_x(sgn * 0.45)))
        for k in range(14):
            esc.add(caja(0.12, 0.1, 3.6, tuple(int(v * 0.8) for v in TEJA_CL)), cadena(mover(-3.6 + k * 0.55, 3.48, zc), rot_x(sgn * 0.45)), sesgo=0.05)
    for k in range(5):                                                                                      # postes del corredor
        px = -3.3 + k * 1.65
        _caja_en(esc, px - 0.07, 0, 1.95, px + 0.07, 2.45, 2.09, (92, 66, 46))
    _caja_en(esc, -3.6, 2.4, 1.9, 3.6, 2.55, 2.12, (92, 66, 46))
    # marco de la ventana y puerta de tablas
    _caja_en(esc, VEN_X0 - 0.1, VEN_Y0 - 0.08, -0.32, VEN_X1 + 0.1, VEN_Y0, 0.15, (70, 92, 110), sesgo=0.1)
    for vx in (VEN_X0 - 0.12, VEN_X1):
        _caja_en(esc, vx, VEN_Y0, -0.05, vx + 0.12, VEN_Y1, 0.06, (70, 92, 110), sesgo=0.1)
    _caja_en(esc, (VEN_X0 + VEN_X1) / 2 - 0.03, VEN_Y0, -0.08, (VEN_X0 + VEN_X1) / 2 + 0.03, VEN_Y1, -0.04, (70, 92, 110), sesgo=0.1)
    esc.add(caja(1.0, 2.1, 0.08, (88, 64, 44), base=True), mover(-1.3, 0, -0.12), sesgo=0.15)
    for k in range(4): esc.add(caja(0.04, 2.0, 0.1, (70, 50, 34), base=True), mover(-1.65 + k * 0.24, 0.05, -0.1), sesgo=0.2)
    # farol junto a la puerta
    fl = tuple(int(v * max(0.15, farol)) for v in (255, 210, 130))
    _caja_en(esc, -0.68, 2.0, 0.0, -0.62, 2.06, 0.22, (30, 30, 30), sesgo=0.1)
    _caja_en(esc, -0.73, 1.78, 0.14, -0.57, 2.0, 0.3, (34, 34, 34), sesgo=0.1)
    _caja_en(esc, -0.7, 1.8, 0.17, -0.6, 1.97, 0.27, fl, emite=True, sesgo=0.15)
    # alrededores
    for k, (ax, az) in enumerate(((-7.0, -6.0), (-9.5, -9.0), (-12.0, -12.0), (8.5, -8.0), (11.0, -11.5), (13.5, -15.0), (-15.0, -16.0))):
        alamo(esc, ax, az, alto=rr.uniform(10, 13), semilla=k)
    if corral: corral_cl(esc, 4.2, 8.2, 1.0, 5.0)
    for k in range(8):
        mata(esc, (-1 if k % 2 else 1) * rr.uniform(3.0, 16), rr.uniform(-25, 9), r=rr.uniform(0.25, 0.5), col=(30, 40, 28))
    cordillera(esc, dia=dia)
    luz_cielo = 1.0 - dia
    if luz_cielo > 0.3 and luna_pos:
        luna(esc, *luna_pos, r=3.0); estrellas(esc, luna_pos, semilla=semilla)
    L_ = [Luz(tuple(np.array(luna_pos, float) * 0.5), (150, 170, 230), 90.0, fuerza=0.65 * luz_cielo + 0.1)]
    if farol > 0.05: L_.append(Luz((-0.65, 1.85, 0.6), (255, 196, 120), 5.0, fuerza=0.95 * farol))
    if luz > 0.05: L_.append(Luz(((VEN_X0 + VEN_X1) / 2, 1.3, 0.8), (255, 176, 100), 2.6, fuerza=0.45 * luz))
    if dia > 0: L_.append(Luz((-20.0, 14.0, 30.0), (250, 200, 160), 80.0, fuerza=0.8 * dia))
    return L_
