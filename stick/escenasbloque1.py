"""SERVIDOR VACÍO (juego de bloques) — 1: "Servidor vacío". Juego INVENTADO: BLOKITOS. Formato y LÍMITES: ver bloques.md"""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from bloques3d import *
from bloques3d import _panel

G = __import__("guionbloque1")
INTRUSO = "0000000"
TU = "TÚ"
COL_TU = NARANJA
COL_INT = (190, 190, 205)
ROJIZA = lambda pos, f=1.0, alc=6.0: Luz(pos, (255, 50, 70), alc, fuerza=f)

def mundo(t, amb=0.45):
    esc = escena_bloques(amb=amb)
    L = mundo_bloques(esc, t)
    return esc, L

def placa(img, cam, pos, texto, col=(255, 255, 255), size=40):
    """nombre de usuario flotando sobre la cabeza (como en los juegos online)"""
    q = proyectar(cam, pos)
    if not q: return img
    s = int(clamp(size * 3.2 / q[2], 28, 70))
    d = ImageDraw.Draw(img); tw = d.textlength(texto, font=fj(s))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((q[0] - tw / 2 - 16, q[1] - s * 0.75, q[0] + tw / 2 + 16, q[1] + s * 0.75), 12, fill=(0, 0, 0, 150))
    img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    ImageDraw.Draw(img).text((q[0], q[1]), texto, font=fj(s), fill=col, anchor="mm")
    return img

def pantalla_carga(t, texto="CARGANDO…", p=1.0, fi=0):
    img = gradient((60, 20, 140), (20, 6, 50), w=W, h=H)
    img = logo_blokitos(img, 540, 760, 1.05, t=t, p=1.0)
    d = ImageDraw.Draw(img)
    d.text((540, 960), tr(texto), font=fj(52), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((240, 1030, 840, 1066), 18, fill=(30, 14, 70))
    d.rounded_rectangle((240, 1030, 240 + 600 * clamp(p), 1066), 18, fill=LIMA)
    return img

# ---------- escenas ----------
def servidor(t, D, fi):
    """fotograma 0: el jugador sin cara, de pie, mirándote, de noche en el mundo de bloques; el chat ya da miedo"""
    k = ease(min(1, t / D))
    esc, L = mundo(t, amb=0.34)
    av = avatar_bloque(esc, AV_INTRUSO, 0.0, -1.2, 0.0, yaw=0.0)
    cam = Camara(ojo=(lerp(0.7, 0.4, k), 1.35, lerp(4.6, 3.6, k)), mira=(0.0, 1.75, -1.2), fov=56)
    img = render_bloques(esc, cam, L + [ROJIZA((0.3, 0.6, 0.4), 0.8, 3.2)])
    img = placa(img, cam, (0, 2.7, -1.2), INTRUSO, COL_INT)
    a = ease(seg(t, 0.0, 0.35)) if fi > 0 else 1.0
    img = chat_juego(img, [(INTRUSO, tr("ya sé cómo te llamas"), COL_INT, 1.0)], y=1110, p=1.0, t=t)
    return img, dict(grain=3, tint=((255, 0, 40), 0.1))

def entra(t, D, fi):
    """pantalla de carga de BLOKITOS -> tu avatar en tu servidor privado -> aviso: se unió alguien"""
    if t < 0.9:
        return pantalla_carga(t, "ENTRANDO A TU SERVIDOR…", p=t / 0.8, fi=fi), dict(grain=2)
    tt = t - 0.9; k = ease(min(1, tt / (D - 0.9)))
    esc, L = mundo(t)
    z = lerp(1.5, -0.5, k)
    avatar_bloque(esc, AV_TU, -0.8, z, 0.0, yaw=math.pi + 0.3, pose=dict(paso=tt * 1.6))
    llega = seg(t, D * 0.45, D * 0.52)
    if llega > 0:
        avatar_bloque(esc, AV_INTRUSO, 2.4, -3.2, 0.0, yaw=0.5)
    cam = Camara(ojo=(lerp(3.5, 3.0, k), lerp(4.6, 4.0, k), z + 6.5), mira=(0.0, 1.2, z - 2.0), fov=60)
    img = render_bloques(esc, cam, L)
    img = placa(img, cam, (-0.8, 2.75, z), TU, COL_TU)
    if llega > 0: img = placa(img, cam, (2.4, 2.75, -3.2), INTRUSO, COL_INT)
    img = hud(img, "2/2" if llega > 0 else "1/1", alerta=llega > 0, t=t)
    img = toast(img, f"{INTRUSO} " + tr("se unió al servidor"), p=seg(t, D * 0.45, D * 0.55) * (1 - seg(t, D * 0.92, D)), y=420)
    msgs = [("SERVIDOR", tr("Bienvenido de nuevo, ") + TU, (80, 255, 140), 1.0)]
    if llega > 0: msgs.append(("SERVIDOR", f"{INTRUSO} " + tr("entró"), (80, 255, 140), seg(t, D * 0.5, D * 0.6)))
    img = chat_juego(img, msgs, y=1110, t=t)
    return img, dict(grain=2, flash=((255, 255, 255), 0.25) if 0.9 <= t < 0.98 else None)

def _tu_e_intruso(t, D, acerca=0.0, intruso_z=-4.0, amb=0.4, roja=1.0):
    esc, L = mundo(t, amb=amb)
    avatar_bloque(esc, AV_TU, -1.0, 1.8, 0.0, yaw=math.pi - 0.15)
    avatar_bloque(esc, AV_INTRUSO, 0.0, intruso_z, 0.0, yaw=0.0)
    return esc, L + [ROJIZA((0.0, 0.5, intruso_z + 1.0), roja * 0.7, 3.0)]

def sincara(t, D, fi):
    """por encima de tu hombro: está quieto, sin cara, mirándote"""
    k = ease(min(1, t / D))
    esc, L = _tu_e_intruso(t, D)
    cam = Camara(ojo=(lerp(1.4, 0.9, k), 2.5, lerp(5.2, 4.0, k)), mira=(lerp(-0.3, 0.0, k), 1.7, -4.0), fov=lerp(52, 36, k))
    img = render_bloques(esc, cam, L)
    img = placa(img, cam, (0.0, 2.75, -4.0), INTRUSO, COL_INT)
    img = hud(img, "2/2", alerta=True, t=t)
    return img, dict(grain=3, tint=((255, 0, 40), 0.06 * k))

def escribes(t, D, fi):
    """escribes '¿quién eres?'… y te contesta con tu nombre real (borroso: el tuyo)"""
    esc, L = _tu_e_intruso(t, D, roja=1.2)
    cam = Camara(ojo=(0.9, 2.5, 4.0), mira=(0.0, 1.5, -4.0), fov=36)
    img = render_bloques(esc, cam, L)
    img = placa(img, cam, (0.0, 2.75, -4.0), INTRUSO, COL_INT)
    img = hud(img, "2/2", alerta=True, t=t)
    frase = tr("quien eres??")
    escrito = frase[:int(len(frase) * seg(t, 0.1, D * 0.28))]
    enviado = t > D * 0.32
    resp = seg(t, D * 0.55, D * 0.62)
    msgs = []
    if enviado: msgs.append((TU, frase, COL_TU, seg(t, D * 0.32, D * 0.4)))
    if resp > 0: msgs.append((INTRUSO, "#ALEJANDRO", COL_INT, resp))
    img = chat_juego(img, msgs, y=1030, escribiendo="" if enviado else escrito, t=t)
    if resp >= 1:
        q = ease_back(seg(t, D * 0.64, D * 0.74))
        if q > 0:
            d = ImageDraw.Draw(img)
            y = 1030 + 70 + 67 * 1.5 + 50
            d.rounded_rectangle((560, y - 6, 560 + 420 * q, y + 66), 20, fill=AMARILLO, outline=(0, 0, 0), width=4)
            d.text((560 + 210 * q, y + 30), tr("TU NOMBRE REAL"), font=font(int(44 * q) + 1), fill=(20, 10, 30), anchor="mm")
            d.polygon([(600, y - 6), (640, y - 6), (590, y - 40)], fill=AMARILLO)
    return img, dict(grain=3, tint=((255, 0, 40), 0.12 * resp))

def cerca(t, D, fi):
    """sales del servidor, vuelves a entrar… y aparece pegado a la cámara"""
    f1, f2 = D * 0.38, D * 0.6
    if t < f1:                                                     # tu perfil: tu nombre real no está en ningún lado
        k = ease(t / f1)
        esc, L = _tu_e_intruso(t, D, intruso_z=-4.0)
        cam = Camara(ojo=(0.9, 2.5, 4.0), mira=(0.0, 1.5, -4.0), fov=36)
        img = render_bloques(esc, cam, L)
        img = hud(img, "2/2", alerta=True, t=t)
        img = _panel(img, (140, 820, 940, 1240), 30, fill=(14, 10, 34, 225), outline=(255, 255, 255, 90), width=4)
        d = ImageDraw.Draw(img)
        d.text((540, 880), tr("TU PERFIL"), font=fj(52), fill=(200, 190, 255), anchor="mm")
        for i, (a_, b_) in enumerate(((tr("Usuario:"), "xX_bloky_Xx"), (tr("Nombre real:"), tr("— (oculto)")), (tr("País:"), tr("— (oculto)")))):
            d.text((200, 980 + i * 80), a_, font=fj(44), fill=(180, 180, 200), anchor="lm")
            d.text((560, 980 + i * 80), b_, font=fj(44), fill=(255, 255, 255), anchor="lm")
        return img, dict(grain=3)
    if t < f2:
        return pantalla_carga(t, "VOLVIENDO A ENTRAR…", p=(t - f1) / (f2 - f1 - 0.1), fi=fi), dict(grain=2)
    tt = t - f2; k = ease(min(1, tt / (D - f2)))
    esc, L = mundo(t, amb=0.32)
    avatar_bloque(esc, AV_INTRUSO, 0.0, 0.0, 0.0, yaw=0.0)
    cam = Camara(ojo=(0.15, 1.95, lerp(2.4, 1.7, k)), mira=(0.0, 1.95, -1.0), fov=62, roll=0.02 * math.sin(t * 30))
    img = render_bloques(esc, cam, L + [ROJIZA((0.3, 0.5, 1.2), 0.6, 3.0)])
    img = placa(img, cam, (0.0, 2.6, 0.0), INTRUSO, COL_INT)
    img = hud(img, "2/2", alerta=True, t=t)
    return img, dict(grain=5, tint=((255, 0, 40), 0.18), flash=((255, 255, 255), 0.5) if tt < 0.08 else None,
                     glitch=0.35 if tt < 0.3 and fi % 2 == 0 else 0.0)

def _monitor(t, cara=False):
    """el juego visto en tu monitor (render 3D recortado)"""
    esc, L = mundo(t, amb=0.34)
    av = avatar_bloque(esc, AV_INTRUSO, 0.0, 0.0, 0.0, yaw=0.0)
    cam = Camara(ojo=(0.0, 1.9, 3.0), mira=(0.0, 1.7, 0.0), fov=60)
    img = render_bloques(esc, cam, L + [ROJIZA((0.3, 0.5, 1.2), 0.6, 3.0)])
    if cara: img = pegar_en_cara(img, cam, av["cara"], cara_webcam(t=t))
    img = img.crop((0, 560, 1080, 1168))
    return img

def camara(t, D, fi):
    """GIRO a la vida real: tu cuarto a oscuras, tu monitor… y la luz de tu cámara se enciende"""
    k = ease(min(1, t / D))
    img = gradient((30, 26, 54), (12, 10, 24), w=W, h=H); d = ImageDraw.Draw(img)
    d.rectangle((0, 1250, W, H), fill=(52, 36, 30))                                  # escritorio
    mw, mh = 960, 540; mx, my = 60, 560
    d.rounded_rectangle((mx - 26, my - 26, mx + mw + 26, my + mh + 26), 24, fill=(46, 46, 58), outline=(90, 90, 110), width=4)
    d.rectangle((490, my + mh + 26, 590, 1250), fill=(18, 18, 22)); d.rounded_rectangle((380, 1230, 700, 1262), 10, fill=(22, 22, 26))
    scr = _monitor(t).resize((mw, int(mw * 608 / 1080)))
    scr = chat_juego(scr, [(INTRUSO, tr("bonito cuarto"), COL_INT, seg(t, 0.05, 0.4))], x=20, y=300, w=560, size=34, t=t)
    img.paste(scr, (mx, my))
    # resplandor del monitor sobre el escritorio
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.ellipse((60, 1180, 1020, 1500), fill=(110, 80, 200, 50))
    img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"); d = ImageDraw.Draw(img)
    # teclado y manos (siluetas)
    d.rounded_rectangle((200, 1330, 880, 1440), 16, fill=(30, 30, 36))
    for i in range(12):
        for j in range(3): d.rectangle((225 + i * 54, 1345 + j * 32, 265 + i * 54, 1370 + j * 32), fill=(44, 44, 52))
    # webcam encima del monitor
    on = seg(t, D * 0.5, D * 0.56)
    d.rounded_rectangle((470, my - 90, 610, my - 28), 18, fill=(24, 24, 28))
    d.ellipse((520, my - 82, 560, my - 42), fill=(10, 10, 14), outline=(60, 60, 70), width=4)
    if on > 0:
        r = 9 + 26 * on
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((585 - r * 2, my - 59 - r * 2, 585 + r * 2, my - 59 + r * 2), fill=(80, 255, 120, int(70 * on)))
        img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"); d = ImageDraw.Draw(img)
        d.ellipse((577, my - 67, 593, my - 51), fill=(120, 255, 150))
        q = ease_back(seg(t, D * 0.56, D * 0.66))
        if q > 0:
            d.rounded_rectangle((440 - 340 * q, my - 250, 440, my - 160), 22, fill=ROJO, outline=(0, 0, 0), width=4)
            d.text((440 - 170 * q, my - 205), tr("CÁMARA ON"), font=font(int(50 * q) + 1), fill=(255, 255, 255), anchor="mm")
            d.line((420, my - 160, 560, my - 80), fill=ROJO, width=8)
    # zoom lento hacia la cámara
    z = 1 + 0.25 * k
    cw, ch = int(W / z), int(H / z); cx, cy = 540, int(lerp(960, 700, k))
    img = img.crop((cx - cw // 2, cy - ch // 2, cx - cw // 2 + cw, cy - ch // 2 + ch)).resize((W, H))
    return img, dict(grain=7, tint=((255, 0, 40), 0.1 * on))

def cara(t, D, fi):
    """su cara cuadrada ya no está vacía: es tu cara, desde tu cámara, en vivo"""
    k = ease(min(1, t / D))
    esc, L = mundo(t, amb=0.3)
    av = avatar_bloque(esc, AV_INTRUSO, 0.0, 0.0, 0.0, yaw=0.0)
    cam = Camara(ojo=(lerp(0.5, 0.0, k), 2.0, lerp(2.6, 1.55, k)), mira=(0.0, 1.95, 0.0), fov=48)
    img = render_bloques(esc, cam, L + [ROJIZA((0.3, 0.5, 1.2), 0.6, 3.0)])
    aparece = seg(t, D * 0.12, D * 0.3)
    if aparece > 0 and (aparece >= 1 or fi % 3 != 0):
        img = pegar_en_cara(img, cam, av["cara"], cara_webcam(t=t))
        q = proyectar(cam, av["cara"][0])
        if q and aparece >= 1: img = en_vivo(img, max(60, q[0]), max(330, q[1] - 70), t=t)
    img = chat_juego(img, [(INTRUSO, tr("ya voy"), COL_INT, seg(t, D * 0.55, D * 0.65))], y=1150, t=t) if t > D * 0.55 else img
    return img, dict(grain=5, tint=((255, 0, 40), 0.15), glitch=0.3 if D * 0.12 < t < D * 0.3 and fi % 2 == 0 else 0.0)

def regla(img, pp):
    if pp <= 0: return img
    img = _panel(img, (40, 300, 1040, 900), 34, fill=(8, 4, 20, 225), outline=(255, 255, 255, 80), width=4)
    d = ImageDraw.Draw(img)
    for txt, y, fs0, col in ((tr("SI ALGUIEN ENTRA A"), 390, 66, (255, 255, 255)), (tr("TU SERVIDOR VACÍO…"), 475, 66, (255, 255, 255)),
                             (tr("NO LE"), 620, 130, (255, 40, 60)), (tr("ESCRIBAS"), 760, 130, (255, 40, 60))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 950, 850, 1050), 28, fill=(230, 30, 60), outline=(255, 255, 255), width=4)
    d.text((540, 1000), tr("SÍGUEME PARA MÁS"), font=font(54), fill=(255, 255, 255), anchor="mm")
    return img

def final(t, D, fi):
    """el mundo vacío; él sigue de pie en la plataforma. La regla"""
    esc, L = mundo(t, amb=0.34)
    avatar_bloque(esc, AV_INTRUSO, 0.0, -1.0, 0.0, yaw=0.0)
    cam = Camara(ojo=(0.4, 1.0, 5.0), mira=(0.0, 2.6, -1.0), fov=58)
    img = render_bloques(esc, cam, L + [ROJIZA((0.3, 1.0, 0.0), 1.2, 4.0)])
    img = placa(img, cam, (0, 2.75, -1.0), INTRUSO, COL_INT)
    pp = ease_back(seg(t, 0.05, 0.35)) * (1 + 0.02 * math.sin(t * 20))
    def ov(im):
        im = regla(im, pp)
        return logo_blokitos(im, 540, 190, 0.8, t=t, p=seg(t, 0.4, 1.0))
    return img, dict(grain=3, tint=((255, 0, 40), 0.1), overlay=ov)

ESCENA_FN = dict(servidor=servidor, entra=entra, sincara=sincara, escribes=escribes, cerca=cerca, camara=camara, cara=cara, final=final)
PAUSA = dict(servidor=0.2, entra=0.2, sincara=0.3, escribes=0.3, cerca=0.3, camara=0.3, cara=0.4, final=1.4)
