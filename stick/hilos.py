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

def escalera(T, figura=None, faros=1.0, vel=1.1, hueco=0.85, luces=()):
    """mirar hacia abajo por el hueco de una escalera que no acaba mientras gira despacio (espiral hipnótica).
    hueco: radio del hueco central; luces: luces extra (p. ej. para iluminar algo al fondo)."""
    H = 3.0; R = 2.4; r = hueco; caida = (T * vel) % H; giro = T * 0.22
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
    L += list(luces)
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

# ---------------- piezas del hilo 3 (fotos en el ático): fotos 3D, polaroids, cama de matrimonio, anuncio, caja ----------------
def foto_3d(dibuja, ojo, mira, fov=50, luces=None, niebla=((20, 18, 16), 3.0, 14.0), amb=0.35, ancho=480, alto=480, flash=True):
    """foto hecha con el motor 3D: dibuja(esc) coloca la escena; devuelve una imagen PIL ancho x alto (recorte central).
    flash=True: luz dura desde la cámara (foto de noche con flash) y viñeta."""
    esc = Escena(niebla=niebla, amb=amb); esc.etiquetas = []
    dibuja(esc)
    L = list(luces or [])
    if flash: L.append(Luz(ojo, (255, 248, 236), 7.0, fuerza=0.8))
    img = esc.render(Camara(ojo=ojo, mira=mira, fov=fov), L)
    iw, ih = img.size; w = iw * 0.9; h = w * alto / ancho
    img = img.crop((int(iw / 2 - w / 2), int(ih / 2 - h / 2), int(iw / 2 + w / 2), int(ih / 2 + h / 2))).resize((ancho, alto))
    if flash:
        v = Image.new("L", (ancho, alto), 0); dv = ImageDraw.Draw(v)
        for k in range(12):
            a = 12 - k; dv.ellipse((-ancho * 0.25 + k * ancho * 0.03, -alto * 0.25 + k * alto * 0.03,
                                     ancho * 1.25 - k * ancho * 0.03, alto * 1.25 - k * alto * 0.03), fill=int(255 * (1 - a / 14)))
        img = Image.composite(img, Image.new("RGB", img.size, (0, 0, 0)), v)
    return img

def polaroid(img, foto, fecha="", cx=540, cy=700, ang=0.0, p=1.0, ancho=520, resalta=0.0, t=0.0):
    """foto instantánea con marco blanco y fecha escrita a boli abajo; ang en grados; p = 0-1 entrada (escala)."""
    if p <= 0.01: return img
    fw = ancho; fh = int(ancho * foto.size[1] / foto.size[0]); m = int(ancho * 0.06)
    capa = Image.new("RGBA", (fw + 2 * m, fh + m + int(ancho * 0.24)), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.rectangle((0, 0, capa.size[0] - 1, capa.size[1] - 1), fill=(236, 232, 220, 255), outline=(170, 166, 150, 255), width=2)
    capa.paste(foto.resize((fw, fh)).convert("RGB"), (m, m))
    if fecha:
        d.text((capa.size[0] / 2, fh + m + int(ancho * 0.12)), fecha, font=fnt(int(ancho * 0.085), "Bold"), fill=(30, 40, 110), anchor="mm")
    if resalta > 0:
        rr = 1 + 0.03 * math.sin(t * 8)
        d.ellipse((capa.size[0] / 2 - fw * 0.42 * rr, fh + m + int(ancho * 0.12) - ancho * 0.09 * rr,
                   capa.size[0] / 2 + fw * 0.42 * rr, fh + m + int(ancho * 0.12) + ancho * 0.09 * rr), outline=(220, 30, 30, 255), width=int(8 * min(1, resalta * 2)))
    s = 0.6 + 0.4 * ease_out(p)
    capa = capa.resize((max(1, int(capa.size[0] * s)), max(1, int(capa.size[1] * s))))
    sombra = Image.new("RGBA", capa.size, (0, 0, 0, 150))
    capa = capa.rotate(ang, expand=True, resample=Image.BICUBIC); sombra = sombra.rotate(ang, expand=True)
    img = img.convert("RGB")
    img.paste(sombra, (int(cx - capa.size[0] / 2 + 14), int(cy - capa.size[1] / 2 + 18)), sombra)
    img.paste(capa, (int(cx - capa.size[0] / 2), int(cy - capa.size[1] / 2)), capa)
    return img

def cama_doble(esc, x, y, z, yaw=0.0, sabana=(150, 160, 186), ocupantes=(), cara="neutral"):
    """cama de matrimonio (cabecero hacia -z si yaw=0) con gente tumbada boca arriba y tapada hasta el pecho.
    ocupantes = [(dx, ropa, pelo, alto)]."""
    M = cadena(mover(x, y, z), rot_y(yaw))
    esc.add(caja(1.7, 0.42, 2.1, (92, 66, 48), base=True), M)
    esc.add(caja(1.7, 0.9, 0.08, (80, 56, 40), base=True), cadena(M, mover(0, 0, -1.07)))
    esc.add(caja(1.6, 0.14, 2.0, (226, 226, 220), base=True), cadena(M, mover(0, 0.42, 0)))
    for dx, ropa, pelo, alto in ocupantes:
        largo = 1.75 * alto
        esc.add(caja(0.42 * alto + 0.1, 0.1, 0.34, (240, 240, 236), base=True), cadena(M, mover(dx, 0.44, -0.8)))      # almohada
        cab = transformado_tumbado(esc, cadena(M, mover(dx, 0.5, -0.86 + largo)), ropa, pelo, alto, cara)
        esc.add(caja(0.5 * alto + 0.08, 0.16, largo * 0.72, sabana, base=True), cadena(M, mover(dx, 0.52, -0.86 + largo * 0.64)))
    return M

def transformado_tumbado(esc, M, ropa, pelo, alto, cara):
    """humano tumbado boca arriba con los pies en el origen de M y la cabeza hacia -z."""
    from escenarios3d import transformado
    if not hasattr(esc, "etiquetas"): esc.etiquetas = []
    return transformado(esc, cadena(M, rot_x(-math.pi / 2)),
                        lambda e: humano(e, STAND, ropa=ropa, pelo=pelo, alto=alto, piel=(206, 190, 176), pantalon=ropa, cara=cara))

FAMILIA = [(-0.45, (120, 60, 70), (40, 30, 26), 1.0), (0.0, (230, 190, 90), (90, 60, 30), 0.74), (0.45, (70, 90, 120), (30, 28, 26), 1.0)]

def anuncio_venta(img, antes, ahora, t=0.0, p=1.0, cy=1480, linea="3 RECÁMARAS · JARDÍN · ÁTICO"):
    """cartel de SE VENDE colgado; el precio de antes tachado y el nuevo en rojo."""
    if p <= 0.01: return img
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    sw = 2.0 * math.sin(t * 1.6); x0, x1, y0, y1 = 170, 910, cy - 250, cy + 250
    for sx in (260, 820): d.line((sx, y0 - 140, sx, y0), fill=(40, 40, 40), width=6)
    d.rounded_rectangle((x0, y0, x1, y1), 20, fill=(240, 236, 224), outline=(30, 30, 30), width=8)
    d.rectangle((x0 + 8, y0 + 8, x1 - 8, y0 + 130), fill=(196, 22, 40))
    d.text((540, y0 + 70), "SE VENDE", font=fnt(92, "Black"), fill=(255, 255, 255), anchor="mm")
    d.text((540, y0 + 190), linea, font=fnt(34, "Bold"), fill=(40, 40, 46), anchor="mm")
    d.text((540, y0 + 285), antes, font=fnt(64, "Bold"), fill=(110, 110, 116), anchor="mm")
    tw = d.textlength(antes, font=fnt(64, "Bold"))
    k = seg(t, 0.4, 1.0)
    if k > 0: d.line((540 - tw / 2 - 10, y0 + 290, 540 - tw / 2 - 10 + (tw + 20) * k, y0 + 280), fill=(196, 22, 40), width=10)
    k2 = ease_back(seg(t, 0.9, 1.3))
    if k2 > 0: d.text((540, y0 + 400), ahora, font=fnt(int(96 * k2) + 1, "Black"), fill=(196, 22, 40), anchor="mm")
    capa = capa.rotate(sw, center=(540, y0 - 140), resample=Image.BICUBIC)
    return _capa_escalada(img, capa, ease_out(p), cy)

def caja_zapatos(img, n_fotos=32, t=0.0, cy=1450, p=1.0, abierta=1.0):
    """caja de zapatos vista desde arriba, llena de polaroids de canto; la tapa se aparta con 'abierta'."""
    if p <= 0.01: return img
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, x1, y0, y1 = 150, 930, cy - 300, cy + 300
    d.rectangle((x0 + 20, y0 + 24, x1 + 20, y1 + 24), fill=(0, 0, 0, 160))
    d.rectangle((x0, y0, x1, y1), fill=(150, 110, 70), outline=(80, 56, 34), width=8)
    d.rectangle((x0 + 30, y0 + 30, x1 - 30, y1 - 30), fill=(60, 42, 28))
    r = random.Random(7)
    for i in range(min(n_fotos, 26)):
        yy = y0 + 60 + i * 18; xx = x0 + 60 + r.randint(-14, 14)
        d.rectangle((xx, yy, xx + 660, yy + 30), fill=(232 - r.randint(0, 25),) * 3, outline=(150, 146, 136))
    if abierta < 1:
        dx = ease(abierta) * 900
        d.rectangle((x0 - 14 + dx, y0 - 14, x1 + 14 + dx, y1 + 14), fill=(170, 126, 80), outline=(80, 56, 34), width=8)
        d.text((540 + dx, cy), "TALLA 27", font=fnt(54, "Black"), fill=(90, 60, 36), anchor="mm")
    return _capa_escalada(img, capa, ease_out(p), cy)

# ---------------- piezas del hilo 4 (velorio y espejos): ataúd, velas, difunto, espejo tapado, retrovisor, tele apagada ----------------
TRAJE = (34, 34, 42)
PIEL_DIFUNTO = (200, 200, 194)

def vela(esc, x, y, z, alto=0.32):
    """cirio en candelero alto (pie de 1 m) con llama que emite luz; devuelve la Luz para pasarla al render."""
    esc.add(caja(0.08, y, 0.08, (60, 50, 40), base=True), mover(x, 0, z))
    esc.add(caja(0.22, 0.04, 0.22, (70, 58, 44), base=True), mover(x, y, z))
    esc.add(caja(0.08, alto, 0.08, (236, 228, 206), base=True), mover(x, y + 0.04, z))
    esc.add(caja(0.045, 0.09, 0.045, (255, 200, 110)), mover(x, y + alto + 0.1, z), emite=True)
    return Luz((x, y + alto + 0.2, z), (255, 190, 120), 3.5, fuerza=0.8)

def ataud(esc, x, y, z, yaw=0.0, col=(74, 42, 28), difunto=True, velas=True, tapa=True):
    """ataúd de madera abierto sobre dos caballetes; eje largo en x si yaw=0 (cabeza hacia -x).
    Devuelve las luces de las velas (una a cada extremo)."""
    M = cadena(mover(x, y, z), rot_y(yaw))
    for dx in (-0.7, 0.7):
        esc.add(caja(0.1, 0.62, 0.55, (36, 28, 22), base=True), cadena(M, mover(dx, 0, 0)))
    esc.add(caja(2.0, 0.34, 0.66, col, base=True), cadena(M, mover(0, 0.62, 0)))
    esc.add(caja(1.9, 0.03, 0.56, (214, 206, 196), base=True), cadena(M, mover(0, 0.96, 0)))       # satén
    for sz in (-1, 1): esc.add(caja(2.0, 0.1, 0.05, col, base=True), cadena(M, mover(0, 0.96, sz * 0.305)))
    for sx in (-1, 1): esc.add(caja(0.05, 0.1, 0.66, col, base=True), cadena(M, mover(sx * 0.975, 0.96, 0)))
    if tapa: esc.add(caja(0.9, 0.06, 0.7, tuple(int(c * 1.15) for c in col)), cadena(M, mover(0.55, 1.3, -0.5), rot_x(-1.25)))  # media tapa abierta
    if difunto:
        esc.add(esfera(0.11, PIEL_DIFUNTO, 1), cadena(M, mover(-0.7, 1.04, 0)))
        esc.add(caja(0.9, 0.12, 0.36, TRAJE, base=True), cadena(M, mover(-0.15, 0.97, 0)))
        esc.add(caja(0.1, 0.06, 0.16, PIEL_DIFUNTO), cadena(M, mover(-0.2, 1.1, 0)))                 # manos cruzadas
    L = []
    if velas:
        for sx in (-1.25, 1.25):
            p = M @ np.array([sx, 0, 0.0, 1.0]); L.append(vela(esc, p[0], 1.0, p[2]))
    return L

def difunto(esc, x, z, yaw=0.0, p=None, cara="neutral", y=0.0):
    """el abuelo: traje oscuro, camisa blanca, piel pálida y pelo blanco (de pie y quieto)."""
    cab = humano(esc, p or dict(STAND, a1u=4, a1l=2, a2u=-4, a2l=2), x=x, z=z, yaw=yaw, ropa=TRAJE, pantalon=TRAJE,
                 piel=PIEL_DIFUNTO, pelo=(214, 214, 210), cara=cara, y=y)
    base = cadena(mover(x, y, z), rot_y(yaw))
    esc.add(caja(0.12, 0.3, 0.02, (236, 236, 232)), cadena(base, mover(0, 1.18, 0.062)))            # camisa (torso: 0,78-1,35 m)
    esc.add(caja(0.045, 0.26, 0.02, (120, 16, 20)), cadena(base, mover(0, 1.19, 0.07)))             # corbata
    return cab

def sala_velorio(esc, abuelo=True, narrador=True, abuelo_x=0.55, abuelo_z=-1.45, narrador_pos=(-0.45, 0.9)):
    """sala de la casa del pueblo vista desde el espejo del ropero: el nieto delante (mirándose), detrás el ataúd
    con velas y, si abuelo=True, el abuelo de pie junto al ataúd. Devuelve las luces."""
    esc.add(plano(8, 8, (70, 52, 40)), mover(0, 0, -2), fondo=True)
    esc.add(pared(8, 5.0, (120, 104, 84)), mover(0, 0, -3.6), fondo=True)
    esc.add(caja(0.9, 0.9, 0.03, (40, 30, 24)), mover(-1.3, 1.6, -3.55))                            # cuadro
    esc.add(caja(0.05, 0.6, 0.05, (200, 190, 160)), mover(-1.3, 1.65, -3.52))                       # crucifijo
    esc.add(caja(0.3, 0.05, 0.05, (200, 190, 160)), mover(-1.3, 1.8, -3.52))
    esc.add(caja(0.34, 0.34, 0.06, (230, 220, 200)), mover(1.5, 2.1, -3.55))                        # reloj parado
    L = ataud(esc, 0.0, 0, -2.2)
    L += [Luz((abuelo_x, 2.3, abuelo_z + 1.3), (190, 200, 235), 3.2, fuerza=1.1 if abuelo else 0.5)]
    if abuelo: difunto(esc, abuelo_x, abuelo_z, yaw=0.0)
    if narrador: humano(esc, STAND, x=narrador_pos[0], z=narrador_pos[1], yaw=0.0, ropa=(60, 62, 70), pantalon=(40, 40, 46), pelo=(30, 26, 24),
                        piel=(196, 170, 150), cara="scared")
    return L + [Luz((0.0, 2.6, 0.8), (200, 190, 170), 5.0, fuerza=0.5)]

def espejo_2d(img, foto, cx=540, cy=1500, ancho=470, alto=640, tapado=0.0, t=0.0, empaña=0.0):
    """espejo de ropero con marco de madera tallada; foto = lo que se refleja (PIL). tapado 0-1: tela negra que cae
    desde arriba (en el pueblo los tapan en los velorios)."""
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, x1, y0, y1 = cx - ancho / 2, cx + ancho / 2, cy - alto / 2, cy + alto / 2; m = 34
    d.rectangle((x0 + 18, y0 + 22, x1 + 18, y1 + 22), fill=(0, 0, 0, 170))
    d.rounded_rectangle((x0 - 10, y0 - 60, x1 + 10, y1), 40, fill=(86, 52, 30), outline=(40, 24, 14), width=6)
    d.ellipse((cx - 50, y0 - 82, cx + 50, y0 - 28), fill=(96, 60, 34), outline=(40, 24, 14), width=5)
    for k in range(4): d.line((x0 + 6, y0 + 40 + k * (alto - 60) / 3, x0 + 22, y0 + 40 + k * (alto - 60) / 3), fill=(50, 30, 18), width=4)
    if foto is not None:
        f = foto.resize((int(ancho - 2 * m), int(alto - 2 * m))).convert("RGB")
        f = Image.blend(f, Image.new("RGB", f.size, (150, 160, 170)), 0.12 + 0.3 * empaña)
        capa.paste(f, (int(x0 + m), int(y0 + m)))
        d.line((x0 + m + 30, y0 + m + 20, x0 + m + 110, y0 + m + 120), fill=(255, 255, 255, 60), width=10)   # brillo del cristal
    else:
        d.rectangle((x0 + m, y0 + m, x1 - m, y1 - m), fill=(150, 160, 170))
    if tapado > 0:
        hh = (alto + 80) * ease(min(1.0, tapado))
        tela = [(x0 - 24, y0 - 70)]
        for k in range(9):
            xx = x0 - 24 + k * (ancho + 48) / 8; tela.append((xx, y0 - 70 + hh + (10 if k % 2 else -6) * (1 if tapado < 1 else 1)))
        tela.append((x1 + 24, y0 - 70))
        d.polygon(tela, fill=(14, 12, 14, 252))
        for k in range(1, 8):
            xx = x0 - 24 + k * (ancho + 48) / 8; d.line((xx, y0 - 60, xx + 6 * math.sin(t * 2 + k), y0 - 70 + hh - 10), fill=(34, 30, 34, 255), width=5)
    img.paste(capa, (0, 0), capa); return img

def retrovisor_2d(img, foto, cx=540, cy=600, ancho=820, alto=250, t=0.0):
    """espejo retrovisor del carro, colgando del parabrisas, con lo que se ve en el asiento de atrás."""
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    vy = 3 * math.sin(t * 23) * (0.5 + 0.5 * math.sin(t * 0.7))                                    # vibra con el motor
    x0, x1, y0, y1 = cx - ancho / 2, cx + ancho / 2, cy - alto / 2 + vy, cy + alto / 2 + vy
    d.rectangle((cx - 22, y0 - 120, cx + 22, y0 + 10), fill=(20, 20, 22, 255))
    d.rounded_rectangle((x0 + 14, y0 + 18, x1 + 14, y1 + 18), 70, fill=(0, 0, 0, 150))
    d.rounded_rectangle((x0, y0, x1, y1), 70, fill=(18, 18, 20, 255), outline=(60, 60, 64), width=4)
    f = foto.resize((int(ancho - 36), int(alto - 36))).convert("RGB")
    mask = Image.new("L", f.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, f.size[0] - 1, f.size[1] - 1), 56, fill=255)
    capa.paste(f, (int(x0 + 18), int(y0 + 18)), mask)
    img.paste(capa, (0, 0), capa); return img

def tele_apagada(img, foto, cx=540, cy=1130, ancho=460, alto=280, p=1.0, reflejo=0.3):
    """tele apagada sobre un mueble: pantalla negra donde se refleja (tenue) lo que hay en foto."""
    if p <= 0.01: return img
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, x1, y0, y1 = cx - ancho / 2, cx + ancho / 2, cy - alto / 2, cy + alto / 2
    d.rectangle((x0 + 14, y0 + 18, x1 + 14, y1 + 18), fill=(0, 0, 0, 160))
    d.rectangle((x0 - 12, y0 - 12, x1 + 12, y1 + 12), fill=(14, 14, 16, 255), outline=(70, 70, 76), width=3)
    f = Image.blend(Image.new("RGB", (int(ancho), int(alto)), (8, 8, 10)), foto.resize((int(ancho), int(alto))).convert("RGB"), reflejo)
    capa.paste(f, (int(x0), int(y0)))
    d.rectangle((cx - 60, y1 + 12, cx + 60, y1 + 40), fill=(20, 20, 22, 255))
    d.ellipse((x1 - 30, y1 - 4, x1 - 18, y1 + 8), fill=(160, 20, 20, 255))                          # piloto rojo de standby
    return _capa_escalada(img, capa, ease_out(p), cy)

# ---------------- hilo 5 (la hermana sonámbula): visión nocturna, dormitorio infinito, sonámbula, vídeo grabando ----------------
CAMISON = (176, 174, 166)
PELO_NEGRO = (20, 18, 18)

def vision_nocturna(img, k=1.0, grano=0.06, semilla=0):
    """pasa una imagen a 'visión nocturna' de cámara de celular/vigilabebés: verde monocromo, brillo alto y algo de grano."""
    import numpy as _np
    a = _np.asarray(img.convert("RGB")).astype(_np.float32) / 255.0
    lum = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    lum = _np.clip(lum ** 0.75 * 1.25, 0, 1)
    if grano:
        rng = _np.random.default_rng(semilla)
        n = rng.normal(0, grano, (lum.shape[0] // 3 + 1, lum.shape[1] // 3 + 1)).repeat(3, 0).repeat(3, 1)[:lum.shape[0], :lum.shape[1]]
        lum = _np.clip(lum + n, 0, 1)
    out = _np.stack([lum * 0.55 + lum ** 3 * 0.35, lum * 1.0, lum * 0.5 + lum ** 3 * 0.3], -1)
    out = a * (1 - k) + out * k
    return Image.fromarray((_np.clip(out, 0, 1) * 255).astype(_np.uint8))

def cama_simple(esc, x, z, yaw=0.0, ocupada=True, sabana=(170, 160, 150), cabeza=(190, 170, 150), deshecha=False):
    """cama individual de madera (cabecero hacia -z si yaw=0). ocupada: bulto tapado con la cabeza en la almohada;
    deshecha: sábana echada hacia atrás (cama vacía)."""
    M = cadena(mover(x, 0, z), rot_y(yaw))
    esc.add(caja(0.95, 0.42, 2.0, (86, 62, 44), base=True), M)
    esc.add(caja(0.95, 0.95, 0.07, (74, 52, 36), base=True), cadena(M, mover(0, 0, -1.0)))
    esc.add(caja(0.9, 0.12, 1.92, (214, 212, 204), base=True), cadena(M, mover(0, 0.42, 0)))
    esc.add(caja(0.55, 0.12, 0.32, (236, 236, 230), base=True), cadena(M, mover(0, 0.54, -0.76)))
    if ocupada:
        esc.add(caja(0.72, 0.26, 1.45, sabana, base=True), cadena(M, mover(0, 0.54, 0.2)))
        esc.add(esfera(0.15, cabeza, 1), cadena(M, mover(0, 0.8, -0.68)))
        esc.add(esfera(0.155, (40, 32, 28), 1), cadena(M, mover(0, 0.84, -0.76)))                         # pelo
    elif deshecha:
        esc.add(caja(0.86, 0.12, 0.8, sabana, base=True), cadena(M, mover(0, 0.54, 0.55)))
    else:
        esc.add(caja(0.9, 0.04, 1.4, sabana, base=True), cadena(M, mover(0, 0.54, 0.25)))
    return M

def dormitorio(T, figura=None, faros=1.0, vel=0.9, ojo_y=1.5, mira_y=1.32):
    """fondo: un dormitorio que no acaba (camas a los dos lados, todas con alguien tapado) visto con la visión nocturna
    de un celular que avanza solo por el pasillo central. Bucle continuo y simétrico."""
    dist = T * vel; per = 2.2; idx0 = int(dist // per); off = dist % per
    esc = Escena(niebla=((6, 6, 6), 3.0, 17.0), amb=0.10); esc.etiquetas = []; hw = 3.6; alto = 3.0
    for i in range(-1, 20):
        z = -(i * 1.0) + (dist % 1.0) - 0.5
        esc.add(plano(2 * hw, 1.0, (120, 104, 84) if (int(dist) + i) % 2 else (110, 96, 78)), mover(0, 0, z), fondo=True)
        esc.add(caja(2 * hw, 0.05, 1.0, (90, 88, 84)), mover(0, alto, z), fondo=True)
        for s in (-1, 1):
            esc.add(pared(1.0, alto, (150, 146, 136)), cadena(mover(s * hw, 0, z), rot_y(-s * math.pi / 2)), fondo=True)
    for k in range(-1, 9):
        z = -(k * per) + off - 1.0; n = idx0 + k
        for s in (-1, 1):
            r = random.Random(n * 7 + (s > 0))
            cama_simple(esc, s * (hw - 1.05), z, yaw=s * math.pi / 2, ocupada=r.random() > 0.12,
                        sabana=(160 + r.randint(-20, 20),) * 3)
            esc.add(caja(0.45, 0.5, 0.4, (80, 60, 44), base=True), mover(s * (hw - 0.3), 0, z + 0.85))           # mesita
            esc.add(caja(0.05, 0.9, 0.7, (40, 40, 46)), mover(s * (hw - 0.02), 1.9, z + 1.1))                         # ventana
            esc.add(caja(0.03, 0.8, 0.6, (60, 66, 80)), mover(s * (hw - 0.04), 1.9, z + 1.1), emite=True)
        esc.add(caja(0.03, 0.35, 0.03, (40, 40, 40)), mover(0, alto - 0.18, z - 1.1))                             # foco apagado
        esc.add(esfera(0.06, (90, 88, 80), 1), mover(0, alto - 0.38, z - 1.1))
    if figura: figura(esc)
    sway = 0.05 * math.sin(T * 0.45); bob = 0.02 * math.sin(T * 2.3)
    cam = Camara(ojo=(sway, ojo_y + bob, 0.0), mira=(sway * 0.4, mira_y, -10), fov=64, roll=0.008 * math.sin(T * 0.6))
    L = [Luz((0, 1.5, 0.3), (230, 230, 230), 9.0, dir=(0, -0.08, -1), cono=55, fuerza=1.0 * faros),    # infrarrojo de la cámara
         Luz((0, 2.6, -6.0), (200, 200, 200), 7.0, fuerza=0.5), Luz((0, 2.6, -13.0), (200, 200, 200), 7.0, fuerza=0.4)]
    return vision_nocturna(aclarar(esc.render(cam, L), 1.2, 0.85), semilla=int(T * 12))

FONDOS["dormitorio"] = dormitorio

def sonambula(esc, x, z, yaw=0.0, ojos=1.0, p=None, y=0.0, alto=0.88, cabeza=0.0):
    """hermana sonámbula de pie: camisón blanco hasta los tobillos, melena negra suelta, brazos caídos y los ojos abiertos
    que brillan (como brillan los ojos en la visión nocturna). cabeza: grados de inclinación (+ = hacia abajo)."""
    HR = L["head"] * 0.75
    def extra(e, cab, u):
        e.add(caja(u(42), u(78), u(12), PELO_NEGRO), cadena(cab, mover(0, -u(30), -u(14))))                    # melena por detrás
        for sx in (-1, 1):
            e.add(caja(u(10), u(70), u(14), PELO_NEGRO), cadena(cab, mover(sx * u(21), -u(28), u(6))))          # mechones por delante
        for dx in (-1, 1):                                                                                  # cuencas oscuras
            e.add(caja(u(7), u(6), u(2), (6, 4, 4)), cadena(cab, mover(dx * u(11), u(3), u(HR) * 0.95)))
        e.add(caja(u(10), u(5), u(2), (6, 4, 4)), cadena(cab, mover(0, -u(15), u(HR) * 0.9)))               # boca entreabierta
        if ojos > 0:
            for dx in (-1, 1):
                e.add(caja(u(3.5), u(3.5), u(2), tuple(int(255 * ojos) for _ in range(3))), cadena(cab, mover(dx * u(11), u(3), u(HR) * 1.0)), emite=True)
    pose = p or dict(STAND, a1u=3, a1l=2, a2u=-3, a2l=2, l1u=2, l1l=0, l2u=-2, l2l=0, head=cabeza)
    cab = humano(esc, pose, x=x, z=z, yaw=yaw, ropa=CAMISON, pantalon=CAMISON, piel=(118, 110, 108), pelo=PELO_NEGRO,
                 alto=alto, cara="ninguna" if ojos > 0 else "neutral", y=y, extra_cabeza=extra)
    base = cadena(mover(x, y, z), rot_y(yaw)); s = alto * 1.75 / 3.06
    esc.add(prisma(0.17 * alto, 0.26 * alto, 0.62 * alto, CAMISON, n=8), cadena(base, mover(0, (L["ul"] + L["ll"]) / 100 * s + 0.12 * alto, 0)))  # falda del camisón
    return cab

def video_rec(img, foto, hora="03:12", t=0.0, cx=540, cy=1500, ancho=900, alto=620, p=1.0, resalta=None, rotulo="REC"):
    """pantalla de un vídeo grabado con el celular (visión nocturna): marco negro, punto rojo REC que parpadea, hora arriba
    a la derecha. resalta=(fx, fy, r) en fracciones de la foto -> círculo rojo que late."""
    if p <= 0.01: return img
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, x1, y0, y1 = cx - ancho / 2, cx + ancho / 2, cy - alto / 2, cy + alto / 2
    d.rounded_rectangle((x0 + 16, y0 + 20, x1 + 16, y1 + 20), 30, fill=(0, 0, 0, 160))
    d.rounded_rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), 34, fill=(8, 8, 10, 255), outline=(70, 70, 76), width=3)
    f = foto.resize((int(ancho), int(alto))).convert("RGB")
    mask = Image.new("L", f.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, f.size[0] - 1, f.size[1] - 1), 24, fill=255)
    capa.paste(f, (int(x0), int(y0)), mask)
    if (t * 1.6) % 1 < 0.6: d.ellipse((x0 + 30, y0 + 30, x0 + 62, y0 + 62), fill=(235, 30, 30, 255))
    d.text((x0 + 76, y0 + 46), rotulo, font=fnt(38, "Black"), fill=(255, 255, 255, 255), anchor="lm")
    d.text((x1 - 30, y0 + 46), hora, font=fnt(44, "Bold"), fill=(255, 255, 255, 255), anchor="rm")
    if resalta:
        fx, fy, r = resalta; rr = r * ancho * (1 + 0.05 * math.sin(t * 8))
        ccx, ccy = x0 + fx * ancho, y0 + fy * alto
        d.ellipse((ccx - rr, ccy - rr * 0.8, ccx + rr, ccy + rr * 0.8), outline=(235, 30, 30, 255), width=10)
    return _capa_escalada(img, capa, ease_out(p), cy)

# ---------------- hilo 6 (el video navideño de la abuela): mesa de Nochebuena infinita, abuela, tele, USB ----------------
SILLA_ROJA = (176, 26, 32)
MANTEL = (150, 24, 30)

def silla(esc, x, z, yaw=0.0, col=(70, 46, 30)):
    """silla de comedor (respaldo hacia -z si yaw=0: quien se sienta mira hacia +z)."""
    M = cadena(mover(x, 0, z), rot_y(yaw))
    for dx in (-0.2, 0.2):
        for dz in (-0.2, 0.2): esc.add(caja(0.05, 0.46, 0.05, col, base=True), cadena(M, mover(dx, 0, dz)))
    esc.add(caja(0.5, 0.06, 0.5, col, base=True), cadena(M, mover(0, 0.44, 0)))
    esc.add(caja(0.5, 0.62, 0.05, col, base=True), cadena(M, mover(0, 0.5, -0.23)))
    return M

def mesa(T, figura=None, faros=1.0, vel=0.75, ojo_y=1.42, mira_y=1.3, roja_cada=5):
    """fondo: la mesa de la cena de Nochebuena que no acaba. La cámara se desliza despacio por encima del mantel rojo,
    entre platos servidos, velas encendidas y sillas vacías (una silla ROJA cada 'roja_cada'); arriba, una guirnalda de
    luces que parpadea. Bucle continuo y simétrico."""
    dist = T * vel; per = 1.1; idx0 = int(dist // per); off = dist % per
    esc = Escena(niebla=((14, 8, 6), 3.0, 15.0), amb=0.08); esc.etiquetas = []; hw = 2.6; L = []
    for i in range(-1, 18):
        z = -(i * 1.0) + (dist % 1.0) - 0.5
        esc.add(plano(2 * hw, 1.0, (92, 62, 42) if (int(dist) + i) % 2 else (84, 56, 38)), mover(0, 0, z), fondo=True)
        for s in (-1, 1):
            esc.add(pared(1.0, 3.0, (70, 96, 74)), cadena(mover(s * hw, 0, z), rot_y(-s * math.pi / 2)), fondo=True)
            esc.add(caja(0.04, 0.9, 1.0, (70, 46, 30)), mover(s * (hw - 0.02), 0.45, z))                      # zócalo
        esc.add(caja(1.5, 0.05, 1.0, (232, 228, 216)), mover(0, 0.74, z))                                     # mantel blanco
        esc.add(caja(0.62, 0.012, 1.0, MANTEL), mover(0, 0.77, z))                                             # camino de mesa rojo
        for s in (-1, 1): esc.add(caja(0.02, 0.24, 1.0, (226, 222, 210)), mover(s * 0.76, 0.62, z))           # caída del mantel
    for k in range(-1, 13):
        z = -(k * per) + off - 0.55; n = idx0 + k
        for s in (-1, 1):
            col = SILLA_ROJA if (s < 0 and n % roja_cada == 0) else (70, 46, 30)
            silla(esc, s * 1.02, z, yaw=-s * math.pi / 2, col=col)
            esc.add(prisma(0.17, 0.2, 0.02, (240, 240, 236), n=10), mover(s * 0.5, 0.775, z))                # plato
            esc.add(prisma(0.09, 0.1, 0.03, (150, 90, 50), n=8), mover(s * 0.5, 0.795, z))                    # comida
            esc.add(prisma(0.03, 0.035, 0.14, (200, 210, 220), n=6), mover(s * 0.36, 0.78, z - 0.22))         # copa
        if n % 3 == 0:                                                                                          # coronas en las paredes
            for s in (-1, 1):
                esc.add(prisma(0.32, 0.32, 0.06, (30, 96, 46), n=10), cadena(mover(s * (hw - 0.04), 1.75, z), rot_z(math.pi / 2)))
                esc.add(caja(0.06, 0.12, 0.16, (200, 30, 36)), mover(s * (hw - 0.08), 1.5, z))
        if n % 2 == 0:                                                                                          # vela en el centro
            esc.add(prisma(0.03, 0.03, 0.2, (236, 226, 200), n=6), mover(0, 0.78, z + 0.55))
            esc.add(caja(0.035, 0.07, 0.035, (255, 196, 110)), mover(0, 1.02, z + 0.55), emite=True)
            if -9 < z < 1.5: L.append(Luz((0, 1.15, z + 0.55), (255, 180, 110), 2.6, fuerza=0.75))
        for s in (-1, 1):                                                                                       # guirnalda de luces
            for j in range(3):
                q = n * 3 + j; zz = z - j * per / 3
                cols = ((255, 60, 60), (60, 220, 90), (255, 200, 60), (80, 140, 255))
                on = 1.0 if (q + int(T * 2.5)) % 4 else 0.25
                c = tuple(int(v * on) for v in cols[q % 4])
                esc.add(caja(0.05, 0.07, 0.05, c), mover(s * 0.7, 2.25 - 0.08 * math.sin(j / 3 * math.pi), zz), emite=True)
    if figura: figura(esc)
    sway = 0.04 * math.sin(T * 0.4)
    cam = Camara(ojo=(sway, ojo_y + 0.01 * math.sin(T * 1.7), 0.0), mira=(sway * 0.3, mira_y, -10), fov=62, roll=0.006 * math.sin(T * 0.5))
    L += [Luz((0, 2.4, -3.0), (255, 200, 150), 8.0, fuerza=0.55), Luz((0, 2.2, 0.6), (255, 210, 170), 3.0, fuerza=0.25 * faros)]
    return aclarar(esc.render(cam, L), 1.15, 0.9)

FONDOS["mesa"] = mesa

PIEL_ROSA = (232, 212, 196)
CANAS = (236, 234, 228)

def abuela(esc, x, z, yaw=0.0, ojos=1.0, mira=0.0, sonrisa=1.0, p=None, y=0.0, alto=0.86, cabeza=0.0, ropa=(124, 36, 48)):
    """la abuela Rosa: chongo de canas, lentes, chal; ojos MUY abiertos (blancos con la pupila diminuta) y una sonrisa
    quieta de dientes. mira: -1..1 desplaza las pupilas (izq./der.); cabeza: grados (+ = hacia abajo)."""
    HR = L["head"] * 0.75
    def extra(e, cab, u):
        e.add(esfera(u(15), CANAS, 1), cadena(cab, mover(0, u(20), -u(20))))                                  # chongo
        e.add(esfera(u(HR) * 1.03, CANAS, 1), cadena(cab, mover(0, u(9), -u(9)), escala(1.06, 0.9, 0.9)))     # pelo
        for dx in (-1, 1):
            e.add(caja(u(10), u(10), u(2), (250, 250, 248)), cadena(cab, mover(dx * u(12), u(4), u(HR) * 0.93)), emite=ojos > 0.5)
            e.add(caja(u(2.6), u(2.6), u(2), (10, 8, 8)), cadena(cab, mover(dx * u(12) + mira * u(3), u(4), u(HR) * 0.97)))
            for (w, h, ox, oy) in ((14, 1.6, 0, 10), (14, 1.6, 0, -2), (1.6, 12, -7, 4), (1.6, 12, 7, 4)):     # montura de los lentes
                e.add(caja(u(w), u(h), u(2), (60, 40, 30)), cadena(cab, mover(dx * u(12) + u(ox) * 0.95, u(oy), u(HR) * 1.0)))
        e.add(caja(u(4), u(2), u(2), (60, 40, 30)), cadena(cab, mover(0, u(9), u(HR) * 1.0)))
        if sonrisa > 0:
            e.add(caja(u(26), u(8) * sonrisa + u(1), u(2), (40, 10, 12)), cadena(cab, mover(0, -u(15), u(HR) * 0.9)))
            e.add(caja(u(22), u(3.5) * sonrisa, u(2), (246, 242, 230)), cadena(cab, mover(0, -u(13.5), u(HR) * 0.93)))
            for sx in (-1, 1): e.add(caja(u(4), u(4), u(2), (40, 10, 12)), cadena(cab, mover(sx * u(14), -u(12), u(HR) * 0.88)))
        else:
            e.add(caja(u(16), u(2.5), u(2), (90, 40, 40)), cadena(cab, mover(0, -u(15), u(HR) * 0.9)))
    pose = p or dict(STAND, a1u=6, a1l=30, a2u=-6, a2l=30, head=cabeza)
    cab = humano(esc, pose, x=x, z=z, yaw=yaw, ropa=ropa, pantalon=(50, 44, 46), piel=PIEL_ROSA, pelo=None, alto=alto,
                 cara="ninguna", y=y, extra_cabeza=extra)
    base = cadena(mover(x, y, z), rot_y(yaw)); s = alto * 1.75 / 3.06
    yc = (L["ul"] + L["ll"] + 6 + L["torso"]) / 100 * s
    esc.add(caja(0.2 * alto, 0.05 * alto, 0.2 * alto + 0.01, (236, 232, 222)), cadena(base, mover(0, yc - 0.03, 0.0)))      # cuello blanco
    esc.add(caja(0.035, 0.035, 0.02, (220, 180, 60)), cadena(base, mover(0, yc - 0.1, 0.11 * alto + 0.01)), emite=True)     # broche
    return cab

def sala_abuela(esc, figura=True, mira=0.0, sonrisa=1.0, cabeza_yaw=0.0, brazo=0.0):
    """la sala de la abuela, de día, como se grabó el video: sillón, arbolito con luces, cuadro; ella de pie a cámara."""
    esc.add(plano(6, 6, (120, 90, 64)), mover(0, 0, -1.5), fondo=True)
    esc.add(pared(6, 3.0, (196, 176, 140)), mover(0, 0, -2.2), fondo=True)
    esc.add(caja(0.7, 0.5, 0.03, (90, 60, 40)), mover(-0.8, 1.7, -2.18))                                     # cuadro
    esc.add(caja(0.6, 0.4, 0.02, (170, 150, 120)), mover(-0.8, 1.7, -2.16))
    esc.add(caja(1.6, 0.45, 0.8, (110, 40, 40), base=True), mover(0.2, 0, -1.8))                              # sillón
    esc.add(caja(1.6, 0.5, 0.2, (100, 36, 36), base=True), mover(0.2, 0.45, -2.1))
    esc.add(prisma(0.02, 0.45, 1.3, (30, 90, 50), n=7), mover(1.15, 0.1, -1.7))                                # arbolito
    r = random.Random(3)
    for k in range(14):
        a = r.uniform(0, 6.28); hh = r.uniform(0.25, 1.25); rr = 0.45 * (1 - hh / 1.4) + 0.03
        esc.add(caja(0.05, 0.05, 0.05, ((255, 60, 60), (255, 210, 60), (80, 160, 255))[k % 3]),
                mover(1.15 + rr * math.cos(a), 0.1 + hh, -1.7 + rr * math.sin(a)), emite=True)
    if figura:
        pose = dict(STAND, a1u=6, a1l=30, a2u=-6 - 150 * brazo, a2l=30 + 20 * brazo, head=0)
        abuela(esc, 0.0, -0.9, yaw=cabeza_yaw, mira=mira, sonrisa=sonrisa, p=pose)
    return [Luz((0.0, 1.6, 0.6), (255, 246, 232), 4.0, fuerza=1.25), Luz((1.4, 2.4, -0.5), (255, 220, 180), 5.0, fuerza=0.5)]

def foto_abuela(mira=0.0, sonrisa=1.0, cabeza_yaw=0.0, brazo=0.0, cerca=1.0, ancho=960, alto=720):
    """fotograma del video de la abuela (plano medio a cámara, bien iluminada)."""
    kw = dict(mira=mira, sonrisa=sonrisa, cabeza_yaw=cabeza_yaw, brazo=brazo)
    tmp = Escena(); tmp.etiquetas = []; Lz = sala_abuela(tmp, **kw)
    zc = lerp(1.6, 0.9, cerca)
    return foto_3d(lambda e: sala_abuela(e, **kw), ojo=(0.0, lerp(1.25, 1.36, cerca), zc), mira=(0.0, lerp(1.12, 1.3, cerca), -0.9), fov=lerp(46, 34, cerca), luces=Lz,
                   niebla=((40, 30, 24), 3.0, 10.0), amb=0.4, flash=False, ancho=ancho, alto=alto)

def tele_video(img, foto, t=0.0, cx=540, cy=640, ancho=980, alto=735, p=1.0, progreso=0.5, tiempo="12:41", glow=1.0, pausa=False):
    """tele de pantalla plana encendida con un video (foto PIL): marco negro, halo de luz alrededor, líneas de barrido
    suaves y la barra de reproducción abajo. Lo que sale en la tele ilumina la sala."""
    if p <= 0.01: return img
    img = img.convert("RGB")
    if glow > 0:                                                                                               # halo de la pantalla
        h = Image.new("L", img.size, 0); dh = ImageDraw.Draw(h)
        for k in range(10):
            g = 140 * glow * (1 - k / 10)
            dh.rounded_rectangle((cx - ancho / 2 - k * 22, cy - alto / 2 - k * 22, cx + ancho / 2 + k * 22, cy + alto / 2 + k * 22), 40, fill=int(g * 0.25))
        img = Image.composite(Image.new("RGB", img.size, (170, 190, 230)), img, h)
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, x1, y0, y1 = cx - ancho / 2, cx + ancho / 2, cy - alto / 2, cy + alto / 2
    d.rectangle((x0 - 18, y0 - 18, x1 + 18, y1 + 22), fill=(10, 10, 12, 255), outline=(60, 60, 66), width=3)
    f = foto.resize((int(ancho), int(alto))).convert("RGB")
    lin = Image.new("L", f.size, 0); dl = ImageDraw.Draw(lin)
    for yy in range(0, f.size[1], 6): dl.line((0, yy, f.size[0], yy), fill=40)
    f = Image.composite(Image.new("RGB", f.size, (0, 0, 0)), f, lin)
    capa.paste(f, (int(x0), int(y0)))
    by = y1 - 34                                                                                               # barra de reproducción
    d.rectangle((x0 + 30, by - 4, x1 - 30, by + 4), fill=(255, 255, 255, 90))
    d.rectangle((x0 + 30, by - 4, x0 + 30 + (ancho - 60) * progreso, by + 4), fill=(230, 30, 30, 255))
    d.ellipse((x0 + 30 + (ancho - 60) * progreso - 11, by - 11, x0 + 30 + (ancho - 60) * progreso + 11, by + 11), fill=(230, 30, 30, 255))
    d.text((x0 + 30, by - 30), tiempo, font=fnt(30, "Bold"), fill=(255, 255, 255, 255), anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0))
    if pausa:
        for sx in (-1, 1): d.rectangle((cx + sx * 26 - 12, cy - 50, cx + sx * 26 + 12, cy + 50), fill=(255, 255, 255, 200))
    d.rectangle((cx - 90, y1 + 22, cx + 90, y1 + 40), fill=(16, 16, 18, 255))                                 # pie
    return _capa_escalada(img, capa, ease_out(p), cy)

def usb_2d(img, texto, t=0.0, cx=540, cy=1450, p=1.0, ang=-8.0, resalta=0.0):
    """memoria USB vieja con un pedazo de cinta de papel pegado, escrito a mano (texto con \\n)."""
    if p <= 0.01: return img
    img = img.convert("RGB"); W_, H_ = 900, 420
    capa = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.rounded_rectangle((40, 90, 760, 330), 40, fill=(30, 32, 40, 255), outline=(80, 84, 96), width=4)          # cuerpo
    d.rectangle((760, 140, 880, 280), fill=(200, 200, 206, 255), outline=(120, 120, 126), width=4)              # conector
    for yy in (180, 230): d.rectangle((800, yy, 830, yy + 22), fill=(60, 60, 64, 255))
    d.polygon([(90, 120), (720, 110), (730, 310), (84, 318)], fill=(232, 220, 176, 255))                      # cinta de papel
    lineas = texto.split("\n")
    for i, ln in enumerate(lineas):
        d.text((405, 215 + (i - (len(lineas) - 1) / 2) * 70), ln, font=fnt(56, "Bold"), fill=(30, 40, 110, 255), anchor="mm")
    if resalta > 0:
        rr = 1 + 0.03 * math.sin(t * 8)
        d.ellipse((405 - 340 * rr, 215 - 120 * rr, 405 + 340 * rr, 215 + 120 * rr), outline=(220, 30, 30, 255), width=int(10 * min(1, resalta * 2)))
    s = 0.6 + 0.4 * ease_out(p)
    capa = capa.resize((int(W_ * s), int(H_ * s))).rotate(ang, expand=True, resample=Image.BICUBIC)
    sombra = Image.new("RGBA", capa.size, (0, 0, 0, 0)); sombra.putalpha(capa.split()[3].point(lambda v: int(v * 0.6)))
    img.paste(sombra, (int(cx - capa.size[0] / 2 + 16), int(cy - capa.size[1] / 2 + 20)), sombra)
    img.paste(capa, (int(cx - capa.size[0] / 2), int(cy - capa.size[1] / 2)), capa)
    return img

# ---------------- hilo 7 (la foto familiar de Navidad): calle de casas iguales, mamá y su doble, prueba del fotógrafo ----------------
LUCES_NAV = ((255, 60, 60), (60, 220, 90), (255, 200, 60), (80, 140, 255))

def calle(T, figura=None, faros=1.0, vel=1.25, cada=4):
    """fondo: caminar de noche por el centro de una calle de casas idénticas de dos pisos con luces de Navidad. Ventanas
    cálidas a los dos lados; en una ventana de cada 'cada' casas hay alguien de pie mirando a la calle (silueta quieta).
    Farolas de sodio. Bucle continuo y simétrico."""
    dist = T * vel; per = 7.0; idx0 = int(dist // per); off = dist % per
    esc = Escena(niebla=((12, 12, 24), 5.0, 32.0), amb=0.12); esc.etiquetas = []; L = []; FX = 3.9
    for i in range(-1, 34):
        z = -(i * 1.0) + (dist % 1.0) - 0.5
        for xx in range(5): esc.add(plano(1.0, 1.0, (54, 54, 60)), mover(-2.0 + xx, 0, z), fondo=True)          # asfalto
        for s in (-1, 1):
            esc.add(plano(1.4, 1.0, (100, 96, 92)), mover(s * (FX - 0.7), 0.08, z), fondo=True)               # banqueta
            esc.add(caja(0.12, 0.1, 1.0, (140, 136, 130), base=True), mover(s * 2.5, 0, z))                   # bordillo
    for k in range(-1, 6):
        z0 = -(k * per) + off; n = idx0 + k
        for s in (-1, 1):
            zc = z0 - per / 2
            r = random.Random(n * 7 + (s > 0))
            muro = ((176, 160, 136), (160, 150, 140), (186, 170, 150))[(n + (s > 0)) % 3]
            esc.add(caja(5.0, 5.6, per - 0.5, muro, base=True), mover(s * (FX + 2.5), 0, zc), fondo=True)     # casa de dos pisos
            esc.add(caja(5.6, 0.2, per - 0.2, (90, 50, 40)), mover(s * (FX + 2.3), 5.6, zc))                 # alero
            fx = s * (FX - 0.02)
            for yv in (1.5, 3.9):
                for dz in (-1.8, 1.6):                                                                        # ventanas cálidas
                    on = 1.0 if r.random() > 0.2 else 0.3
                    c = tuple(int(v * on) for v in (255, 206, 130))
                    esc.add(caja(0.04, 1.1, 1.3, c), mover(fx, yv, zc + dz), emite=True)
                    esc.add(caja(0.06, 1.2, 0.08, (240, 236, 226)), mover(fx - s * 0.01, yv, zc + dz))
                    esc.add(caja(0.06, 0.08, 1.3, (240, 236, 226)), mover(fx - s * 0.01, yv, zc + dz))
            esc.add(caja(0.05, 2.1, 0.9, (70, 40, 30), base=True), mover(fx, 0, zc))                          # puerta
            if n % cada == 0 and s < 0:                                                                       # alguien en la ventana
                esc.add(esfera(0.13, (14, 12, 14), 1), mover(fx - s * 0.04, 1.72, zc - 1.8))
                esc.add(caja(0.03, 0.55, 0.48, (14, 12, 14)), mover(fx - s * 0.04, 1.28, zc - 1.8))
            for j in range(12):                                                                               # luces en el alero
                q = n * 12 + j; on = 1.0 if (q + int(T * 2.5)) % 4 else 0.2
                esc.add(caja(0.07, 0.09, 0.07, tuple(int(v * on) for v in LUCES_NAV[q % 4])),
                        mover(fx - s * 0.06, 5.4 - 0.14 * math.sin(j / 11 * math.pi), zc - per / 2 + 0.5 + j * (per - 1.0) / 11), emite=True)
            if -14 < zc < 4: L.append(Luz((fx - s * 1.0, 2.0, zc), (255, 200, 130), 4.5, fuerza=0.6))
        zf = z0 - 1.0; sf = -1 if n % 2 else 1                                                                # farola (alterna de lado)
        esc.add(caja(0.1, 4.4, 0.1, (40, 40, 44), base=True), mover(sf * 2.75, 0, zf))
        esc.add(caja(0.5, 0.08, 0.1, (40, 40, 44)), mover(sf * 2.55, 4.4, zf))
        esc.add(caja(0.3, 0.08, 0.2, (255, 180, 90)), mover(sf * 2.4, 4.34, zf), emite=True)
        if -20 < zf < 3: L.append(Luz((sf * 2.4, 4.1, zf), (255, 175, 90), 9.0, fuerza=0.85))
    if figura: figura(esc)
    bob = 0.02 * math.sin(T * 2 * math.pi * 1.25 / 1.3); sway = 0.05 * math.sin(T * 0.35)
    cam = Camara(ojo=(sway, 1.62 + bob, 0.0), mira=(sway * 0.3, 1.75, -10), fov=64, roll=0.006 * math.sin(T * 0.6))
    return aclarar(esc.render(cam, L), 1.25, 0.88)

FONDOS["calle"] = calle

PIEL_MAMA = (230, 198, 172)
PIEL_DOBLE = (196, 196, 194)
PELO_MAMA = (58, 36, 26)
SUETER = (170, 28, 36)

def mama(esc, x, z, yaw=0.0, doble=False, sonrisa=1.0, mira=0.0, p=None, y=0.0, alto=0.95, cabeza=0.0, sentada=False,
         dormida=False, ancha=False):
    """la mamá: melena castaña a los hombros, suéter rojo navideño con franja blanca. sonrisa 0-1.
    doble=True -> la otra: la misma ropa y el mismo peinado, pero piel gris pálida, ojos abiertos de más con la pupila
    diminuta, ojeras y boca recta (no sonríe)."""
    HR = L["head"] * 0.75
    def extra(e, cab, u):
        e.add(caja(u(44), u(46), u(14), PELO_MAMA), cadena(cab, mover(0, -u(12), -u(14))))                      # melena por detrás
        for sx in (-1, 1): e.add(caja(u(9), u(40), u(16), PELO_MAMA), cadena(cab, mover(sx * u(21), -u(10), u(4))))
        e.add(esfera(u(HR) * 1.03, PELO_MAMA, 1), cadena(cab, mover(0, u(9), -u(8)), escala(1.06, 0.88, 0.95)))  # pelo arriba
        if dormida:                                                                                           # (hilo 8) dormida roncando
            for dx in (-1, 1):
                e.add(caja(u(11), u(2.6), u(2), (70, 40, 34)), cadena(cab, mover(dx * u(12), u(3), u(HR) * 0.96)))
                e.add(caja(u(11), u(2), u(2), PELO_MAMA), cadena(cab, mover(dx * u(12), u(10), u(HR) * 0.94)))
            e.add(caja(u(9), u(8), u(2), (70, 24, 30)), cadena(cab, mover(0, -u(15), u(HR) * 0.9)))
            return
        for dx in (-1, 1):
            if doble:
                e.add(caja(u(12), u(11), u(2), (120, 110, 116)), cadena(cab, mover(dx * u(12), u(3), u(HR) * 0.92)))   # ojeras
                e.add(caja(u(10), u(9), u(2), (250, 250, 248)), cadena(cab, mover(dx * u(12), u(5), u(HR) * 0.95)), emite=True)
                e.add(caja(u(2.2), u(2.2), u(2), (8, 6, 6)), cadena(cab, mover(dx * u(12) + mira * u(3), u(5), u(HR) * 0.99)))
            else:
                e.add(caja(u(9), u(6), u(2), (250, 248, 244)), cadena(cab, mover(dx * u(12), u(4), u(HR) * 0.95)))
                e.add(caja(u(4), u(5), u(2), (40, 26, 20)), cadena(cab, mover(dx * u(12) + mira * u(2.5), u(4), u(HR) * 0.98)))
            e.add(caja(u(11), u(2), u(2), PELO_MAMA), cadena(cab, mover(dx * u(12), u(11), u(HR) * 0.94)))      # cejas
        if ancha:                                                                                             # (hilo 8) sonrisa demasiado ancha
            e.add(caja(u(36), u(6), u(2), (40, 10, 14)), cadena(cab, mover(0, -u(15), u(HR) * 0.9)))
            e.add(caja(u(32), u(3), u(2), (236, 234, 226)), cadena(cab, mover(0, -u(13.5), u(HR) * 0.93)))
            for sx in (-1, 1): e.add(caja(u(5), u(6), u(2), (40, 10, 14)), cadena(cab, mover(sx * u(19), -u(11), u(HR) * 0.86)))
        elif sonrisa > 0 and not doble:
            e.add(caja(u(22), u(7) * sonrisa + u(1), u(2), (120, 30, 40)), cadena(cab, mover(0, -u(15), u(HR) * 0.9)))
            e.add(caja(u(18), u(3) * sonrisa, u(2), (246, 242, 234)), cadena(cab, mover(0, -u(13.5), u(HR) * 0.93)))
            for sx in (-1, 1): e.add(caja(u(4), u(4), u(2), (120, 30, 40)), cadena(cab, mover(sx * u(12), -u(12), u(HR) * 0.88)))
        else:
            e.add(caja(u(18), u(2.2), u(2), (90, 50, 54) if doble else (140, 70, 70)), cadena(cab, mover(0, -u(16), u(HR) * 0.9)))
    if p is None:
        p = dict(STAND, a1u=6, a1l=20, a2u=-6, a2l=20, head=cabeza)
        if sentada: p.update(l1u=90, l1l=-90, l2u=90, l2l=-90, a1u=20, a1l=60, a2u=20, a2l=60)
    piel = PIEL_DOBLE if doble else PIEL_MAMA
    cab = humano(esc, p, x=x, z=z, yaw=yaw, ropa=SUETER, pantalon=(40, 40, 52), piel=piel, pelo=None, alto=alto, cara="ninguna",
                 y=y, extra_cabeza=extra)
    base = cadena(mover(x, y, z), rot_y(yaw)); s = alto * 1.75 / 3.06
    yc = (L["ul"] + L["ll"] + 6) / 100 * s
    esc.add(caja(0.36 * alto, 0.05 * alto, 0.21 * alto + 0.01, (240, 238, 232)), cadena(base, mover(0, yc + L["torso"] / 100 * s * 0.62, 0.0)))  # franja blanca
    return cab

def sala_foto(esc, mama_ok=True, sonrisa=1.0, doble_z=-2.35, doble=True, ventana_mama=False, familia=True, manos=False, sofa_doble=False):
    """la sala de la foto familiar de Navidad: sofá, arbolito con luces, pared con una ventana SIN cortina a la noche.
    La mamá sentada en el sofá; su doble, de pie afuera, detrás del vidrio (doble_z: más cerca de -2.06 = pegada).
    ventana_mama=True -> afuera está la mamá de verdad, sonriendo (el EDIT); sofa_doble=True -> la del sofá es la otra.
    Devuelve las luces."""
    esc.add(plano(7, 7, (110, 80, 58)), mover(0, 0, -0.5), fondo=True)
    W0 = (204, 186, 152)
    wx0, wx1, wy0, wy1 = 0.15, 1.45, 0.95, 2.15; zw = -2.0                                                      # hueco de la ventana
    esc.add(pared(3.4 - (3.4 - 1.7 - (-wx0)), 3.0, W0), mover((-1.7 + wx0) / 2, 0, zw), fondo=True)
    esc.add(pared(1.7 - wx1, 3.0, W0), mover((wx1 + 1.7) / 2, 0, zw), fondo=True)
    esc.add(pared(wx1 - wx0, wy0, W0), mover((wx0 + wx1) / 2, 0, zw), fondo=True)
    esc.add(pared(wx1 - wx0, 3.0 - wy1, W0), mover((wx0 + wx1) / 2, wy1, zw), fondo=True)
    for (w, h, cx, cy) in ((wx1 - wx0 + 0.08, 0.06, (wx0 + wx1) / 2, wy0), (wx1 - wx0 + 0.08, 0.06, (wx0 + wx1) / 2, wy1),
                           (0.06, wy1 - wy0, wx0, (wy0 + wy1) / 2), (0.06, wy1 - wy0, wx1, (wy0 + wy1) / 2)):
        esc.add(caja(w, h, 0.08, (246, 244, 238)), mover(cx, cy - h / 2 if h < 0.1 else cy - h / 2, zw + 0.02))    # marco blanco
    esc.add(caja(wx1 - wx0 + 0.2, 0.05, 0.16, (246, 244, 238)), mover((wx0 + wx1) / 2, wy0 - 0.05, zw + 0.06))           # alféizar
    esc.add(caja(0.35, 1.4, 0.06, (120, 40, 44)), mover(wx1 + 0.22, 0.85, zw + 0.06))                      # cortina corrida a un lado
    esc.add(pared(8, 5, (12, 16, 34)), mover(0, -0.5, -5.5), fondo=True)                                     # la noche afuera
    esc.add(plano(8, 3.4, (30, 40, 34)), mover(0, -0.02, -3.8), fondo=True)                                  # pasto
    esc.add(caja(0.7, 0.5, 0.03, (90, 60, 40)), mover(-1.0, 1.7, zw + 0.03))                                  # cuadro
    esc.add(caja(0.6, 0.4, 0.02, (176, 150, 116)), mover(-1.0, 1.7, zw + 0.05))
    esc.add(caja(2.2, 0.45, 0.8, (70, 74, 96), base=True), mover(-0.25, 0, -1.45))                           # sofá
    esc.add(caja(2.2, 0.55, 0.2, (64, 68, 90), base=True), mover(-0.25, 0.45, -1.78))
    esc.add(prisma(0.02, 0.4, 1.3, (30, 90, 50), n=7), mover(-1.35, 0.1, -1.6))                              # arbolito
    r = random.Random(7)
    for k in range(16):
        a = r.uniform(0, 6.28); hh = r.uniform(0.25, 1.25); rr = 0.4 * (1 - hh / 1.4) + 0.03
        esc.add(caja(0.05, 0.05, 0.05, LUCES_NAV[k % 4]), mover(-1.35 + rr * math.cos(a), 0.1 + hh, -1.6 + rr * math.sin(a)), emite=True)
    ys = 0.45 - (L["ul"] + L["ll"] + 6) / 100 * (0.95 * 1.75 / 3.06) + 0.04
    if familia:                                                                                              # papá y la hija, al lado
        humano(esc, dict(STAND, l1u=90, l1l=-90, l2u=90, l2l=-90, a1u=20, a1l=60, a2u=20, a2l=60), x=-1.25, z=-1.35, y=ys + 0.02,
               alto=1.0, ropa=(50, 80, 120), pantalon=(40, 40, 52), pelo=(40, 30, 24), piel=(220, 188, 160))
        humano(esc, dict(STAND, l1u=90, l1l=-90, l2u=90, l2l=-90, a1u=20, a1l=60, a2u=20, a2l=60), x=-0.72, z=-1.3, y=ys + 0.06,
               alto=0.82, ropa=(60, 120, 80), pantalon=(40, 40, 52), pelo=(70, 44, 30), piel=(232, 200, 176))
    if mama_ok: mama(esc, -0.12, -1.32, sonrisa=sonrisa, sentada=True, y=ys, doble=sofa_doble)
    if ventana_mama: mama(esc, 0.8, -2.3, sonrisa=1.0, p=dict(STAND, a1u=6, a1l=20, a2u=-150, a2l=40, head=0))
    elif doble: mama(esc, 0.8, doble_z, doble=True, p=dict(STAND, a1u=-70, a1l=-50, a2u=-70, a2l=-50, head=8) if manos else None)
    return [Luz((-0.4, 1.7, 0.9), (255, 236, 210), 4.5, fuerza=1.2), Luz((-1.3, 1.3, -1.0), (255, 200, 140), 2.5, fuerza=0.6),
            Luz((0.8, 1.7, -1.7), (200, 210, 240), 1.4, fuerza=0.9)]

def foto_familiar(sonrisa=1.0, doble_z=-2.35, doble=True, ventana_mama=False, cerca=1.0, ancho=960, alto=1000, familia=True, cam=None, manos=False, sofa_doble=False, mama_ok=True):
    """una foto de la sesión: cerca=1 -> plano medio de la mamá con la ventana detrás; cerca=0 -> toda la sala.
    manos=True -> la de afuera con las manos pegadas al vidrio."""
    kw = dict(sonrisa=sonrisa, doble_z=doble_z, doble=doble, ventana_mama=ventana_mama, familia=familia, manos=manos, sofa_doble=sofa_doble, mama_ok=mama_ok)
    tmp = Escena(); tmp.etiquetas = []; Lz = sala_foto(tmp, **kw)
    ojo = (lerp(0.0, 0.12, cerca), lerp(1.3, 1.3, cerca), lerp(2.4, 0.45, cerca))
    mira = (lerp(-0.1, 0.2, cerca), lerp(1.15, 1.3, cerca), -2.0)
    fov = lerp(60, 50, cerca)
    if cam: ojo, mira, fov = cam
    return foto_3d(lambda e: sala_foto(e, **kw), ojo=ojo, mira=mira, fov=fov, luces=Lz,
                   niebla=((20, 20, 30), 4.0, 12.0), amb=0.38, flash=True, ancho=ancho, alto=alto)

def prueba_foto(img, foto, num="01/40", t=0.0, cx=540, cy=720, ancho=960, p=1.0, resalta=None, ang=0.0, marca="FOTO ESTUDIO · PRUEBA"):
    """copia de prueba del fotógrafo: papel blanco con borde, marca de agua en diagonal, número de foto y nombre del estudio.
    resalta = (fx, fy, r) círculo rojo (fracciones de la foto)."""
    if p <= 0.01: return img
    fw = ancho; fh = int(ancho * foto.size[1] / foto.size[0]); m = 22; pie = 70
    capa = Image.new("RGBA", (fw + 2 * m, fh + m + pie), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.rectangle((0, 0, capa.size[0] - 1, capa.size[1] - 1), fill=(244, 242, 236, 255), outline=(170, 166, 150, 255), width=2)
    capa.paste(foto.resize((fw, fh)).convert("RGB"), (m, m))
    wm = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); dw = ImageDraw.Draw(wm)
    dw.text((fw / 2, fh * 0.86), "PRUEBA", font=fnt(int(fw * 0.13), "Black"), fill=(255, 255, 255, 40), anchor="mm")
    wm = wm.rotate(8, resample=Image.BICUBIC); capa.paste(wm, (m, m), wm)
    d.text((m + 6, fh + m + pie / 2), marca, font=fnt(int(pie * 0.42), "Bold"), fill=(60, 60, 70, 255), anchor="lm")
    d.text((fw + m - 6, fh + m + pie / 2), num, font=fnt(int(pie * 0.5), "Black"), fill=(200, 30, 30, 255), anchor="rm")
    if resalta:
        fx, fy, r = resalta; rr = r * fw * (1 + 0.05 * math.sin(t * 8)); ccx, ccy = m + fx * fw, m + fy * fh
        d.ellipse((ccx - rr, ccy - rr * 1.15, ccx + rr, ccy + rr * 1.15), outline=(235, 30, 30, 255), width=10)
    s = 0.7 + 0.3 * ease_out(p)
    capa = capa.resize((max(1, int(capa.size[0] * s)), max(1, int(capa.size[1] * s))))
    if ang: capa = capa.rotate(ang, expand=True, resample=Image.BICUBIC)
    sombra = Image.new("RGBA", capa.size, (0, 0, 0, 0)); sombra.putalpha(capa.split()[3].point(lambda v: int(v * 0.55)))
    img = img.convert("RGB")
    img.paste(sombra, (int(cx - capa.size[0] / 2 + 14), int(cy - capa.size[1] / 2 + 18)), sombra)
    img.paste(capa, (int(cx - capa.size[0] / 2), int(cy - capa.size[1] / 2)), capa)
    return img


# ---------------- hilo 8 (el reflejo de mamá en la tele apagada): pasillo de teles, sala de la tele, celular negro ----------------
def teles(T, figura=None, faros=1.0, vel=0.9, cada=7):
    """fondo: un pasillo que no acaba, con repisas de teles viejas a los dos lados (cuatro pisos). Casi todas están
    apagadas, con la pantalla negra y un piloto rojo; una de cada 'cada' está prendida con una luz cálida de sala.
    Lámparas de techo de luz ámbar. La cámara avanza despacio por el centro: bucle continuo y simétrico."""
    dist = T * vel; per = 0.9; idx0 = int(dist // per); off = dist % per
    esc = Escena(niebla=((16, 10, 8), 3.0, 16.0), amb=0.10); esc.etiquetas = []; L = []; hw = 1.45
    for i in range(-1, 20):
        z = -(i * 1.0) + (dist % 1.0) - 0.5
        esc.add(plano(2 * hw, 1.0, (72, 50, 40) if (int(dist) + i) % 2 else (64, 44, 36)), mover(0, 0, z), fondo=True)      # piso de madera
        esc.add(caja(2 * hw, 0.04, 1.0, (40, 30, 26)), mover(0, 2.9, z))                                                     # techo
        for s in (-1, 1): esc.add(pared(1.0, 3.0, (58, 40, 34)), cadena(mover(s * (hw + 0.45), 0, z), rot_y(-s * math.pi / 2)), fondo=True)
    for k in range(-1, 19):
        z = -(k * per) + off - 0.45; n = idx0 + k
        for s in (-1, 1):
            xr = s * (hw + 0.1)
            for f in range(4):                                                                                              # repisas
                yb = 0.12 + f * 0.66
                esc.add(caja(0.62, 0.04, per, (86, 58, 40)), mover(xr, yb, z))
                q = n * 8 + f * 2 + (s > 0)
                esc.add(caja(0.5, 0.46, 0.62, (34, 32, 34)), mover(xr, yb + 0.25, z))                                      # caja de la tele
                prendida = (q % cada == 0)
                if prendida:
                    fl = 0.85 + 0.15 * math.sin(T * 9 + q)
                    c = tuple(int(v * fl) for v in (255, 196, 130))
                    esc.add(caja(0.02, 0.34, 0.48, c), mover(xr - s * 0.26, yb + 0.26, z), emite=True)
                    if -9 < z < 1.5 and f == 1: L.append(Luz((xr - s * 0.6, yb + 0.3, z), (255, 180, 120), 1.8, fuerza=0.55))
                else:
                    esc.add(caja(0.02, 0.34, 0.48, (14, 14, 18)), mover(xr - s * 0.26, yb + 0.26, z))                     # pantalla negra
                    esc.add(caja(0.02, 0.07, 0.42, (40, 44, 56)), mover(xr - s * 0.265, yb + 0.36, z - 0.02))              # brillo del vidrio
                    on = 1.0 if (q + int(T * 1.5)) % 5 else 0.3
                    esc.add(caja(0.02, 0.025, 0.025, (int(220 * on), 20, 20)), mover(xr - s * 0.26, yb + 0.06, z + 0.2), emite=True)
        if n % 3 == 0:                                                                                                      # lámpara de techo
            esc.add(prisma(0.18, 0.08, 0.12, (255, 190, 110), n=8), mover(0, 2.72, z), emite=True)
            if -12 < z < 2: L.append(Luz((0, 2.5, z), (255, 186, 120), 4.0, fuerza=0.8))
    if figura: figura(esc)
    sway = 0.03 * math.sin(T * 0.4)
    cam = Camara(ojo=(sway, 1.45 + 0.01 * math.sin(T * 1.5), 0.0), mira=(sway * 0.3, 1.35, -10), fov=64, roll=0.005 * math.sin(T * 0.5))
    return aclarar(esc.render(cam, L), 1.2, 0.9)

FONDOS["teles"] = teles

def sala_tele(esc, quien="dormida", lampara=1.0):
    """la sala de mamá de noche, vista desde la tele: sofá de frente, lámpara de pie cálida, arbolito con luces y una
    ventana oscura. quien: 'dormida' (la mamá de verdad, cabeza caída, roncando), 'mira' (la del reflejo: derecha, ojos
    abiertos de más, mirando a cámara), 'sonrie' (igual, con la sonrisa demasiado ancha), None (sofá vacío).
    Devuelve las luces."""
    esc.add(plano(7, 7, (96, 66, 48)), mover(0, 0, -0.5), fondo=True)
    esc.add(pared(5, 3.0, (150, 120, 96)), mover(0, 0, -2.2), fondo=True)
    esc.add(caja(1.0, 1.1, 0.04, (16, 20, 40)), mover(0.95, 1.05, -2.18), emite=True)                                    # ventana a la noche
    esc.add(caja(1.08, 0.05, 0.08, (230, 226, 216)), mover(0.95, 1.05, -2.16)); esc.add(caja(1.08, 0.05, 0.08, (230, 226, 216)), mover(0.95, 2.13, -2.16))
    esc.add(caja(0.7, 0.5, 0.03, (90, 60, 40)), mover(-0.9, 1.65, -2.17)); esc.add(caja(0.6, 0.4, 0.02, (170, 140, 110)), mover(-0.9, 1.65, -2.15))
    esc.add(caja(2.2, 0.45, 0.85, (70, 92, 70), base=True), mover(0, 0, -1.45))                                          # sofá verde
    esc.add(caja(2.2, 0.62, 0.22, (60, 80, 60), base=True), mover(0, 0.45, -1.8))
    for sx in (-1, 1): esc.add(caja(0.22, 0.66, 0.9, (56, 76, 56), base=True), mover(sx * 1.1, 0, -1.45))
    esc.add(caja(0.36, 0.3, 0.12, (200, 170, 110)), mover(0.6, 0.6, -1.66))                                            # cojín
    esc.add(caja(0.04, 1.5, 0.04, (40, 34, 30), base=True), mover(-1.45, 0, -1.7))                                       # lámpara de pie
    esc.add(prisma(0.24, 0.16, 0.3, (255, 214, 150), n=8), mover(-1.45, 1.45, -1.7), emite=True)
    esc.add(prisma(0.02, 0.36, 1.2, (30, 90, 50), n=7), mover(1.55, 0.05, -1.7))                                         # arbolito
    r = random.Random(8)
    for k in range(16):
        a = r.uniform(0, 6.28); hh = r.uniform(0.2, 1.15); rr = 0.36 * (1 - hh / 1.3) + 0.03
        esc.add(caja(0.05, 0.05, 0.05, LUCES_NAV[k % 4]), mover(1.55 + rr * math.cos(a), 0.05 + hh, -1.7 + rr * math.sin(a)), emite=True)
    ys = 0.45 - (L["ul"] + L["ll"] + 6) / 100 * (0.95 * 1.75 / 3.06) + 0.04
    if quien == "dormida":
        mama(esc, -0.2, -1.38, sentada=True, y=ys, dormida=True, cabeza=16)
    elif quien in ("mira", "sonrie"):
        mama(esc, -0.2, -1.38, sentada=True, y=ys, doble=True, ancha=(quien == "sonrie"), cabeza=4)
    return [Luz((-1.4, 1.5, -1.4), (255, 196, 130), 3.6, fuerza=1.3 * lampara), Luz((1.5, 0.9, -1.4), (255, 170, 120), 2.0, fuerza=0.5),
            Luz((0, 1.4, 1.2), (190, 200, 240), 4.0, fuerza=0.45)]

def foto_sala_tele(quien="dormida", cerca=0.0, ancho=960, alto=720, lampara=1.0, flash=False):
    """la sala desde la tele. cerca=0 -> toda la sala; cerca=1 -> plano medio de la mamá (la cara grande)."""
    tmp = Escena(); tmp.etiquetas = []; Lz = sala_tele(tmp, quien, lampara)
    ojo = (lerp(0.0, -0.2, cerca), lerp(1.6, 1.2, cerca), lerp(1.9, 0.55, cerca))
    mira = (lerp(0.0, -0.2, cerca), lerp(0.75, 1.08, cerca), -1.6)
    Lz = Lz + [Luz((ojo[0] + 0.3, ojo[1] + 0.2, ojo[2] - 0.2), (255, 220, 180), 3.0, fuerza=0.6)]
    return foto_3d(lambda e: sala_tele(e, quien, lampara), ojo=ojo, mira=mira, fov=lerp(62, 50, cerca), luces=Lz,
                   niebla=((20, 14, 12), 4.0, 12.0), amb=0.34, flash=flash, ancho=ancho, alto=alto)

def reflejo(foto, k=0.75, azul=0.12):
    """lo que se ve en una pantalla negra: la imagen apagada, algo azulada y espejada, con un brillo diagonal del vidrio."""
    f = foto.convert("RGB").transpose(Image.FLIP_LEFT_RIGHT)
    f = Image.blend(Image.new("RGB", f.size, (6, 8, 14)), f, k)
    f = Image.blend(f, Image.new("RGB", f.size, (30, 50, 90)), azul)
    g = Image.new("RGBA", f.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(g); w, h = f.size
    dg.polygon([(w * 0.55, 0), (w * 0.75, 0), (w * 0.35, h), (w * 0.15, h)], fill=(255, 255, 255, 18))
    f.paste(g, (0, 0), g)
    return f

def celular_negro(img, foto, t=0.0, cx=540, cy=1200, ancho=420, p=1.0, k=0.7):
    """celular con la pantalla apagada: en el vidrio negro se refleja lo que hay en foto (PIL)."""
    if p <= 0.01: return img
    img = img.convert("RGB"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    alto = int(ancho * 2.05); x0, y0 = int(cx - ancho / 2), int(cy - alto / 2)
    d.rounded_rectangle((x0 - 16, y0 - 16, x0 + ancho + 16, y0 + alto + 16), 56, fill=(10, 10, 12, 255), outline=(90, 90, 96, 255), width=4)
    f = reflejo(foto.resize((ancho, alto)), k=k)
    m = Image.new("L", (ancho, alto), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ancho - 1, alto - 1), 44, fill=255)
    capa.paste(f, (x0, y0), m)
    d.rounded_rectangle((cx - 50, y0 + 14, cx + 50, y0 + 40), 13, fill=(0, 0, 0, 255))                                  # cámara frontal
    return _capa_escalada(img, capa, ease_out(p), cy)
