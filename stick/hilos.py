"""Piezas del formato HILOS MALDITOS (ver hilos.md): fondos 3D en bucle + tarjetas de un foro PROPIO del canal.
El foro es ficticio y del canal ("h/relatos", logo HM): no imita a Reddit ni a ninguna web real.

    carretera(T, figura=fn(esc), faros=1.0)   -> fondo: conducir de noche entre pinos (T = tiempo global, bucle continuo)
    tarjeta_post(img, POST, p, t)             -> el post completo (arranque)
    cabecera_post(img, POST)                  -> mini cabecera arriba durante la historia
    tarjeta_edit(img, texto, POST, p, t, dur) -> "EDIT:" final escrito poco a poco
    movil_2d(img, nombre, t, sonando, segundos, hora) -> móvil con llamada entrante / en curso
    telefono_fijo(img, t, hora, numero, sonando, en_llamada) -> teléfono fijo inalámbrico con pantalla verde (identificador)
    sigueme(img, t, D)                        -> botón final "SÍGUEME PARA MÁS HILOS"
"""
import math, random
from PIL import Image, ImageDraw
from motor import *
from motor3d import *
from turno3d import aclarar, etiquetas

FD = "/usr/share/fonts/opentype/inter/"
def fnt(size, peso="Bold"): return font(size, FD + f"Inter-{peso}.otf")
ROJO_HM = (196, 22, 40)

# ---------------- fondo 3D: carretera de noche ----------------
VEL = 14.0          # m/s

def carretera(T, figura=None, faros=1.0, vel=VEL):
    dist = T * vel
    esc = Escena(niebla=((10, 13, 22), 7.0, 42.0), amb=0.10)
    off = dist % 1.0
    for i in range(-1, 46):                                                                  # asfalto en baldosas de 1 m (luz suave, sin bandas)
        z = -(i * 1.0) + off - 0.5
        for xx in range(8): esc.add(plano(1.0, 1.0, (62, 62, 66)), mover(-3.5 + xx, 0, z), fondo=True)
        for s in (-1, 1):
            esc.add(plano(30.0, 1.0, (30, 38, 28)), mover(s * 19.0, -0.02, z), fondo=True)
            esc.add(plano(0.2, 1.0, (225, 225, 215)), mover(s * 3.7, 0.01, z))              # líneas de borde
    sp = 9.0
    for idx in range(int(dist // sp) - 1, int((dist + 80) // sp) + 1):                      # línea discontinua
        z = -(idx * sp - dist)
        esc.add(plano(0.22, 3.0, (235, 235, 222)), mover(0, 0.01, z))
    sp = 6.5
    for idx in range(int(dist // sp) - 1, int((dist + 82) // sp) + 1):                      # pinos
        for s in (-1, 1):
            r = random.Random(idx * 2 + (s > 0))
            if r.random() < 0.15: continue
            z = -(idx * sp - dist) + r.uniform(-2, 2); x = s * r.uniform(5.2, 11.0); h = r.uniform(5.5, 9.5)
            esc.add(caja(0.35, 1.6, 0.35, (50, 38, 30), base=True), mover(x, 0, z))
            esc.add(prisma(0.05, r.uniform(1.3, 2.0), h, (28, 50 + r.randint(-6, 8), 34), n=5), mover(x, 1.2, z))
    sp = 25.0
    for idx in range(int(dist // sp) - 1, int((dist + 80) // sp) + 1):                      # balizas con reflectante
        z = -(idx * sp - dist)
        for s in (-1, 1):
            esc.add(caja(0.12, 1.0, 0.12, (210, 210, 204), base=True), mover(s * 4.4, 0, z))
            esc.add(caja(0.09, 0.14, 0.03, (255, 150, 40) if s > 0 else (235, 235, 235)), mover(s * 4.4, 0.85, z + 0.07), emite=True)
    if figura: figura(esc)
    sway = 0.12 * math.sin(T * 0.37) + 0.04 * math.sin(T * 1.3)
    cam = Camara(ojo=(1.8 + sway, 1.25 + 0.015 * math.sin(T * 9), 0.0), mira=(1.5 + sway * 0.5, 0.95, -30), fov=62,
                 roll=0.012 * math.sin(T * 0.5))
    L = [Luz((1.8 + dx, 0.7, -0.5), (255, 244, 220), 34.0, dir=(0, -0.12, -1), cono=30, fuerza=1.7 * faros) for dx in (-0.65, 0.65)]
    L.append(Luz((1.8, 0.8, -6.0), (255, 240, 220), 12.0, fuerza=0.5 * faros))
    return aclarar(esc.render(cam, L), 1.25, 0.85)

# ---------------- más fondos hipnóticos (cambian vídeo a vídeo: ver FONDOS) ----------------
def tunel(T, figura=None, faros=1.0, vel=17.0):
    """túnel de autovía con luces de sodio que pasan en ritmo constante (muy hipnótico)."""
    dist = T * vel; esc = Escena(niebla=((26, 14, 6), 6.0, 44.0), amb=0.08)
    off = dist % 1.0
    for i in range(-1, 48):
        z = -(i * 1.0) + off - 0.5
        for xx in range(8): esc.add(plano(1.0, 1.0, (58, 56, 54)), mover(-3.5 + xx, 0, z), fondo=True)
        for s in (-1, 1):
            esc.add(pared(1.0, 3.2, (150, 140, 120)), cadena(mover(s * 4.6, 0, z), rot_y(-s * math.pi / 2)), fondo=True)
            esc.add(plano(0.18, 1.0, (225, 215, 190)), mover(s * 3.7, 0.01, z))
        esc.add(caja(9.6, 0.1, 1.0, (70, 64, 58)), mover(0, 5.3, z), fondo=True)              # techo
        for s in (-1, 1):
            esc.add(caja(0.1, 2.4, 1.0, (110, 102, 90)), cadena(mover(s * 3.9, 4.25, z), rot_z(s * 0.75)), fondo=True)
    sp = 6.0; L = []
    for idx in range(int(dist // sp) - 1, int((dist + 46) // sp) + 1):
        z = -(idx * sp - dist)
        for s in (-1, 1):
            esc.add(caja(0.18, 0.12, 1.6, (255, 170, 70)), mover(s * 3.55, 4.55, z), emite=True)
        if -26 < z < 2: L.append(Luz((0, 4.2, z), (255, 165, 80), 9.0, fuerza=0.9))
    sp = 60.0
    for idx in range(int(dist // sp), int((dist + 46) // sp) + 1):                         # salida de emergencia verde
        z = -(idx * sp - dist) - 20
        esc.add(caja(0.05, 0.5, 1.0, (40, 200, 110)), mover(4.55, 2.2, z), emite=True)
    if figura: figura(esc)
    sway = 0.08 * math.sin(T * 0.31)
    cam = Camara(ojo=(1.8 + sway, 1.3, 0.0), mira=(1.5, 1.6, -30), fov=64, roll=0.01 * math.sin(T * 0.4))
    L += [Luz((1.8 + dx, 0.7, -0.5), (255, 244, 220), 30.0, dir=(0, -0.1, -1), cono=30, fuerza=1.1 * faros) for dx in (-0.65, 0.65)]
    return aclarar(esc.render(cam, L), 1.2, 0.88)

def pasillo_infinito(T, figura=None, faros=1.0, vel=1.6, numeros=True, abierta=None):
    """pasillo de hotel que no acaba: puertas con números que suben, apliques que parpadean a veces.
    numeros=False -> pasillo de casa (sin números). abierta=fn(n, z) -> 0-1: abre la puerta n (p. ej. la del cuarto del padre)."""
    from escenarios3d import puerta, fluorescente, MOQUETA, MADERA
    dist = T * vel; per = 3.0; off = dist % per; idx0 = int(dist // per)
    esc = Escena(niebla=((14, 8, 8), 4.0, 22.0), amb=0.10); esc.etiquetas = []; hw = 1.3; alto = 2.7; L = []
    for i in range(-1, 26):
        z = -(i * 1.0) + (dist % 1.0) - 0.5
        esc.add(plano(2.6, 1.0, MOQUETA if (int(dist) + i) % 2 else (100, 28, 34)), mover(0, 0, z), fondo=True)
        esc.add(caja(2.6, 0.05, 1.0, (70, 58, 52)), mover(0, alto, z), fondo=True)
        for s in (-1, 1):
            esc.add(pared(1.0, alto, (112, 72, 64)), cadena(mover(s * hw, 0, z), rot_y(-s * math.pi / 2)), fondo=True)
            esc.add(caja(0.04, 0.9, 1.0, MADERA), mover(s * (hw - 0.02), 0.45, z))
    for k in range(-1, 8):
        z = -(k * per) + off - 1.5; n = idx0 + k
        lado = -1 if n % 2 else 1
        puerta(esc, lado * hw * 0.995, z, lado, (400 + n) if numeros else None, abierta(n, z) if abierta else 0.0)
        r = random.Random(n * 31); on = 1.0 if r.random() > 0.15 else (0.25 if (int(T * 12) + n) % 3 else 1.0)
        esc.add(caja(0.4, 0.1, 0.4, (255, 220, 160) if on > 0.5 else (90, 80, 60)), mover(0, alto - 0.06, z - 1.0), emite=True)
        if on > 0.3 and z > -16: L.append(Luz((0, alto - 0.3, z - 1.0), (255, 205, 150), 5.0, fuerza=0.8 * on))
    if figura: figura(esc)
    bob = 0.025 * math.sin(T * 2 * math.pi * 1.6 / 1.3)
    cam = Camara(ojo=(0.0, 1.62 + bob, 0.0), mira=(0.0, 1.5, -10), fov=66, roll=0.006 * math.sin(T * 1.2))
    return aclarar(etiquetas(esc.render(cam, L), esc, cam), 1.3, 0.85)

def escalera(T, figura=None, faros=1.0, vel=1.1):
    """mirar hacia abajo por el hueco de una escalera que no acaba mientras gira despacio (espiral hipnótica)."""
    H = 3.0; R = 2.4; r = 0.85; caida = (T * vel) % H; giro = T * 0.22
    esc = Escena(niebla=((4, 4, 6), 1.5, 17.0), amb=0.05); G = rot_y(giro); L = []
    for piso in range(0, 7):
        y0 = 1.0 - piso * H + caida
        for lado in range(4):
            M = cadena(G, rot_y(lado * math.pi / 2))
            for j in range(6):                                                        # peldaños
                u = -R + (j + 0.5) * (2 * R / 6)
                y = y0 - (lado * 6 + j) * (H / 24)
                esc.add(caja(2 * R / 6, 0.14, R - r, (112, 108, 100)), cadena(M, mover(u, y, -(r + (R - r) / 2))))
            esc.add(caja(2 * R, 0.06, 0.06, (40, 40, 44)), cadena(M, mover(0, y0 - lado * H / 4 + 0.9, -r)))  # barandilla
            esc.add(pared(2 * R, H, (52, 58, 58)), cadena(M, mover(0, y0 - H, -R)), fondo=True)
        esc.add(caja(0.25, 0.25, 0.08, (255, 230, 170) if piso % 3 else (255, 120, 90)), cadena(G, mover(0, y0 - 0.4, -R + 0.05)), emite=True)
        L.append(Luz((0, y0 - 0.6, -R + 0.4), (255, 215, 160), 4.5, fuerza=1.1))
    if figura: figura(esc)
    cam = Camara(ojo=(0.0, 1.6, 0.0), mira=(0.0, -10.0, -0.9), fov=70)
    return aclarar(esc.render(cam, L), 1.25, 0.85)

FONDOS = dict(carretera=carretera, tunel=tunel, pasillo=pasillo_infinito, escalera=escalera)

# ---------------- tarjetas del foro ----------------
def _envuelve(d, txt, f, ancho):
    out, cur = [], ""
    for w in txt.split():
        prueba = (cur + " " + w).strip()
        if d.textlength(prueba, font=f) <= ancho: cur = prueba
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def _avatar(d, cx, cy, r, letra="N", col=(90, 70, 150)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=(255, 255, 255), width=3)
    d.text((cx, cy + 1), letra, font=fnt(int(r * 1.05), "Black"), fill=(255, 255, 255), anchor="mm")

def _cabecera(d, x, y, POST, grande=True):
    s = 1.0 if grande else 0.82
    _avatar(d, x + 34 * s, y + 34 * s, 32 * s, POST["usuario"][0].upper())
    d.text((x + 82 * s, y + 18 * s), f"h/{POST['sub']}", font=fnt(int(32 * s), "Bold"), fill=(240, 240, 242), anchor="lm")
    d.text((x + 82 * s, y + 52 * s), f"{POST['usuario']} · {POST['hace']}", font=fnt(int(27 * s), "Regular"), fill=(150, 152, 160), anchor="lm")

def _logo_hm(d, x, y):
    d.rounded_rectangle((x - 118, y - 26, x + 118, y + 26), 14, fill=ROJO_HM)
    d.text((x, y + 1), "HILOS MALDITOS", font=fnt(26, "Black"), fill=(255, 255, 255), anchor="mm")

def _capa_escalada(img, capa, p, cy):
    if p >= 0.999: img.paste(capa, (0, 0), capa); return img
    if p <= 0.01: return img
    w, h = capa.size; sw, sh = max(1, int(w * p)), max(1, int(h * p))
    c2 = capa.resize((sw, sh))
    img.paste(c2, ((w - sw) // 2, int(cy - cy * p)), c2); return img

def tarjeta_post(img, POST, p=1.0, t=0.0, cy=820):
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    ft = fnt(60, "Bold"); lineas = _envuelve(d, POST["titulo"], ft, 860)
    h = 120 + len(lineas) * 74 + 130; y0 = cy - h // 2; x0, x1 = 60, 1020
    d.rounded_rectangle((x0, y0, x1, y0 + h), 30, fill=(22, 22, 26, 245), outline=(70, 70, 78), width=3)
    _cabecera(d, x0 + 34, y0 + 30, POST)
    _logo_hm(d, x1 - 150, y0 + 64)
    for i, ln in enumerate(lineas):
        d.text((x0 + 40, y0 + 130 + i * 74), ln, font=ft, fill=(250, 250, 252), anchor="lt")
    fy = y0 + h - 64
    d.rounded_rectangle((x0 + 34, fy - 32, x0 + 300, fy + 32), 32, fill=(44, 44, 52))
    d.polygon([(x0 + 66, fy - 14), (x0 + 82, fy + 10), (x0 + 50, fy + 10)], fill=(255, 90, 60))
    d.text((x0 + 167, fy), POST["votos"], font=fnt(30, "Bold"), fill=(240, 240, 240), anchor="mm")
    d.polygon([(x0 + 252, fy + 12), (x0 + 268, fy - 12), (x0 + 236, fy - 12)], fill=(150, 150, 160))
    d.rounded_rectangle((x0 + 320, fy - 32, x0 + 520, fy + 32), 32, fill=(44, 44, 52))
    d.rounded_rectangle((x0 + 346, fy - 13, x0 + 380, fy + 11), 6, outline=(200, 200, 210), width=4)
    d.text((x0 + 450, fy), POST["comentarios"], font=fnt(30, "Bold"), fill=(240, 240, 240), anchor="mm")
    d.rounded_rectangle((x0 + 540, fy - 32, x0 + 740, fy + 32), 32, fill=(44, 44, 52))
    d.text((x0 + 640, fy), "Compartir", font=fnt(28, "SemiBold"), fill=(220, 220, 228), anchor="mm")
    return _capa_escalada(img, capa, p, cy)

def cabecera_post(img, POST, y0=232):
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.rounded_rectangle((60, y0, 1020, y0 + 160), 26, fill=(18, 18, 22, 215), outline=(70, 70, 78), width=2)
    _cabecera(d, 88, y0 + 18, POST, grande=False)
    ft = fnt(36, "Bold"); tit = POST["titulo"]
    while d.textlength(tit + "…", font=ft) > 880 and " " in tit: tit = tit.rsplit(" ", 1)[0]
    d.text((92, y0 + 118), tit + ("…" if tit != POST["titulo"] else ""), font=ft, fill=(245, 245, 248), anchor="lm")
    img.paste(capa, (0, 0), capa); return img

def tarjeta_edit(img, texto, POST, p=1.0, t=0.0, dur=3.0, cy=760):
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    cuerpo = texto.split(":", 1)[1].strip() if texto.upper().startswith("EDIT") else texto
    fb = fnt(54, "SemiBold"); lineas = _envuelve(d, cuerpo, fb, 860)
    h = 130 + 80 + len(lineas) * 70 + 40; y0 = cy - h // 2; x0, x1 = 60, 1020
    d.rounded_rectangle((x0, y0, x1, y0 + h), 30, fill=(22, 22, 26, 245), outline=(70, 70, 78), width=3)
    _cabecera(d, x0 + 34, y0 + 30, POST); _logo_hm(d, x1 - 150, y0 + 64)
    d.text((x0 + 40, y0 + 130), "EDIT:", font=fnt(58, "Black"), fill=(255, 70, 70), anchor="lt")
    n = int(len(cuerpo) * clamp(t / max(0.1, dur))); quedan = n
    for i, ln in enumerate(lineas):
        if quedan <= 0: break
        d.text((x0 + 40, y0 + 215 + i * 70), ln[:quedan], font=fb, fill=(246, 246, 248), anchor="lt"); quedan -= len(ln) + 1
    return _capa_escalada(img, capa, p, cy)

def sigueme(img, t, D):
    s = ease_back(seg(t, D - 2.2, D - 1.8)) * (1 + 0.04 * math.sin(t * 9))
    if s <= 0: return img
    d = ImageDraw.Draw(img); hw, hh = 400 * s, 72 * s
    d.rounded_rectangle((540 - hw, 1430 - hh, 540 + hw, 1430 + hh), int(40 * s), fill=ROJO_HM, outline=(255, 255, 255), width=5)
    d.text((540, 1430), "SÍGUEME PARA MÁS HILOS", font=fnt(max(8, int(50 * s)), "Black"), fill=(255, 255, 255), anchor="mm")
    return img

def movil_2d(img, nombre, t, sonando=True, segundos=0, cy=1500, hora="03:00"):
    img = img.convert("RGB"); d = ImageDraw.Draw(img)
    vx = 10 * math.sin(t * 55) if sonando and (t % 1.2) < 0.8 else 0
    x0, x1, y0, y1 = 320 + vx, 760 + vx, cy - 330, cy + 520
    d.rounded_rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), 64, fill=(10, 10, 12), outline=(80, 80, 86), width=4)
    d.rounded_rectangle((x0, y0, x1, y1), 52, fill=(26, 30, 40))
    cx = (x0 + x1) / 2
    d.text((cx, y0 + 50), hora, font=fnt(30, "SemiBold"), fill=(230, 230, 236), anchor="mm")
    d.text((cx, y0 + 120), "Llamada entrante" if sonando else f"00:{segundos:02d}", font=fnt(32, "Regular"), fill=(170, 176, 190), anchor="mm")
    d.text((cx, y0 + 185), nombre, font=fnt(68, "Bold"), fill=(255, 255, 255), anchor="mm")
    r = 74 + (8 * math.sin(t * 6) if sonando else 0)
    d.ellipse((cx - r, y0 + 330 - r, cx + r, y0 + 330 + r), fill=(120, 124, 136))
    d.text((cx, y0 + 332), nombre[0], font=fnt(80, "Black"), fill=(255, 255, 255), anchor="mm")
    if sonando:
        for bx, col in ((cx - 110, (220, 40, 50)), (cx + 110, (40, 190, 90))):
            d.ellipse((bx - 52, y0 + 500 - 52, bx + 52, y0 + 500 + 52), fill=col)
    else:
        d.ellipse((cx - 52, y0 + 500 - 52, cx + 52, y0 + 500 + 52), fill=(220, 40, 50))
    return img

def telefono_fijo(img, t, hora="03:07", numero=None, sonando=False, en_llamada=False, segundos=0, cy=1560, rotulo="LLAMADA ENTRANTE"):
    """teléfono fijo inalámbrico de casa en su base: pantalla LCD verde con hora e identificador de llamadas.
    sonando -> vibra y parpadea la luz roja de la base; en_llamada -> contador de la llamada."""
    img = img.convert("RGB"); d = ImageDraw.Draw(img)
    vx = 8 * math.sin(t * 60) if sonando and (t % 1.0) < 0.55 else 0
    # base
    d.rounded_rectangle((300, cy + 240, 780, cy + 345), 40, fill=(22, 22, 24), outline=(70, 70, 74), width=3)
    led = (255, 40, 40) if (sonando and (t * 4) % 1 < 0.5) else ((120, 20, 20) if not en_llamada else (40, 200, 80))
    d.ellipse((710, cy + 275, 746, cy + 311), fill=led)
    # auricular
    x0, x1, y0, y1 = 370 + vx, 710 + vx, cy - 420, cy + 280
    d.rounded_rectangle((x0, y0, x1, y1), 60, fill=(36, 36, 40), outline=(90, 90, 96), width=4)
    for i in range(6): d.ellipse((546 + vx - 70 + i * 26, y0 + 40, 540 + vx - 58 + i * 26, y0 + 52), fill=(12, 12, 14))
    lx0, lx1, ly0, ly1 = x0 + 22, x1 - 22, y0 + 90, y0 + 320
    brillo = 1.0 if not sonando else (1.0 if (t * 3) % 1 < 0.6 else 0.75)
    d.rounded_rectangle((lx0, ly0, lx1, ly1), 14, fill=tuple(int(v * brillo) for v in (150, 196, 120)), outline=(20, 30, 16), width=4)
    tinta = (22, 36, 18); cx = (lx0 + lx1) / 2
    d.text((cx, ly0 + 58), hora, font=fnt(78, "Black"), fill=tinta, anchor="mm")
    if en_llamada: linea2 = f"EN LLAMADA 00:{segundos:02d}"
    elif sonando: linea2 = rotulo
    else: linea2 = "SIN LLAMADAS"
    d.text((cx, ly0 + 130), linea2, font=fnt(26, "Bold"), fill=tinta, anchor="mm")
    if numero: d.text((cx, ly0 + 186), numero, font=fnt(34, "Bold"), fill=tinta, anchor="mm")
    # teclado
    for fila in range(4):
        for col in range(3):
            bx = x0 + 100 + col * 70; by = ly1 + 50 + fila * 58
            d.rounded_rectangle((bx - 26, by - 20, bx + 26, by + 20), 10, fill=(64, 64, 70))
            d.text((bx, by), "123456789*0#"[fila * 3 + col], font=fnt(26, "Bold"), fill=(210, 210, 216), anchor="mm")
    if sonando:                                                    # ondas de timbre
        for k in range(3):
            r = 40 + ((t * 2.2 + k / 3) % 1) * 90; a = int(255 * (1 - ((t * 2.2 + k / 3) % 1)))
            for sx in (-1, 1):
                xc = 540 + sx * 230 + vx
                d.arc((xc - r, y0 + 140 - r, xc + r, y0 + 140 + r), -50 if sx > 0 else 130, 50 if sx > 0 else 230, fill=(a, a, a), width=6)
    return img
