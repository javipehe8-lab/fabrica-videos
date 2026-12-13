"""Si oyes esto a las 3AM — 48: "La videollamada de Año Nuevo". La familia hace una videollamada a medianoche y nadie la
cuelga: eran cuatro cuadros (mamá, papá, la abuela y tú). A las tres te despierta la luz del celular: todos duermen…
pero ahora hay cinco cuadros. El quinto muestra tu cama, desde la puerta de tu cuarto. Mamá abre los ojos y lo ve:
"No te gires". En el quinto cuadro, una mano baja hacia tu nuca.
Piezas nuevas reutilizables: cara_vc (cara de familiar para una videollamada: mamá, papá, abuela o tú; dormida en la
almohada, riendo con gorro de fiesta o con miedo), tile_cara (un cuadro de videollamada con esa cara, de día o a las 3),
vista_puerta (tu cuarto visto desde la puerta: tu nuca en la almohada, la luz del celular y una mano gris que entra),
pantalla_vc (la pantalla del celular con la cuadrícula de la videollamada, etiquetas y barra de arriba)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import TU, PELO, reloj_3am
from escenas3am5 import cama_alta, manta, tu_tumbado
from escenas3am40 import _pop, _mix
from escenas3am45 import cuarto_lamparita, LAMPX, LAMPY

ROJO = (255, 40, 40)
AMAR = (255, 214, 0)
AZUL = (150, 200, 255)
NOCHE = (18, 24, 48)
GRISM = (150, 152, 158)                  # la mano de lo que está en la puerta
UIBG = (10, 10, 14)

GENTE = {   # pelo, piel, ropa, fondo de su casa a medianoche
    "mama":   dict(pelo=PELO, piel=(238, 208, 188), ropa=(225, 120, 160), fondo=((120, 70, 60), (70, 40, 40)), nombre="Mamá"),
    "papa":   dict(pelo=(40, 32, 28), piel=(226, 186, 156), ropa=(70, 110, 190), fondo=((60, 90, 80), (30, 50, 44)), nombre="Papá"),
    "abuela": dict(pelo=(205, 205, 212), piel=(236, 218, 204), ropa=(112, 86, 124), fondo=((110, 90, 60), (60, 46, 30)), nombre="Abuela"),
    "tu":     dict(pelo=(60, 42, 30), piel=(240, 224, 206), ropa=TU.shirt, fondo=((60, 66, 110), (30, 32, 60)), nombre="Tú"),
}

def _osc(c, k): return tuple(int(min(255, v * k)) for v in c)

# ---------- piezas ----------
def cara_vc(F, c, r, t, quien, ojos=1.0, miedo=0.0, habla=0.0, sonrisa=0.0, gorro=False, noche=0.0, mira=(0.0, 0.0),
            ladea=0.0, tiembla=0.0):
    """cara de un familiar en su cuadro. ojos 0 = cerrados (duerme), 1 = abiertos; miedo: ojos abiertos de más, pupila
    pequeña, cejas arriba; habla: boca que se mueve; sonrisa: ríe; gorro: gorro de fiesta; noche: colores apagados y
    azulados; ladea: cabeza inclinada sobre la almohada (-1..1)"""
    g = GENTE[quien]
    def N(col, k=0.55): return _mix(col, NOCHE, k * noche)
    hx, hy = c
    hx += tiembla * noise(t * 30, 3) * r * 0.02
    a = math.radians(ladea * 16)
    def R(dx, dy): return (hx + dx * math.cos(a) - dy * math.sin(a), hy + dx * math.sin(a) + dy * math.cos(a))
    piel, pelo, ropa = N(g["piel"], 0.35), N(g["pelo"]), N(g["ropa"])
    F.ellipse((hx, hy + r * 1.95), r * 1.6, r * 0.75, fill=ropa)                                       # hombros
    if quien == "abuela":
        for k in range(-5, 6): F.line([(hx + k * r * 0.28, hy + r * 1.35), (hx + k * r * 0.32, hy + r * 2.7)], _osc(ropa, 0.75), r * 0.03)
    if quien == "tu":                                                                                   # capucha de la sudadera
        F.ellipse((hx, hy + r * 1.3), r * 0.9, r * 0.35, fill=_osc(ropa, 0.8))
    if quien == "mama":                                                                                 # melena por detrás
        F.ellipse(R(0, r * 0.3), r * 1.1, r * 1.3, fill=pelo)
    elif quien == "abuela":
        F.ellipse(R(0, -r * 0.05), r * 0.98, r * 1.1, fill=pelo)
        F.circle(R(r * 0.05, -r * 1.12), r * 0.42, fill=pelo, outline=_osc(pelo, 0.75), w=r * 0.03)      # moño
    F.rect(hx - r * 0.24, hy + r * 0.75, hx + r * 0.24, hy + r * 1.4, fill=_osc(piel, 0.9))              # cuello
    F.ellipse(R(0, 0), r * 0.8, r * 0.97, fill=piel)                                                   # cara
    if quien == "mama":
        F.d.chord([*F.P(*R(-r * 0.86, -r * 1.08)), *F.P(*R(r * 0.86, r * 0.1))], 180, 360, fill=pelo)
    elif quien == "abuela":
        F.d.chord([*F.P(*R(-r * 0.88, -r * 1.02)), *F.P(*R(r * 0.88, r * 0.05))], 180, 360, fill=pelo)
        for k in range(3): F.arc(R(0, -r * 0.05 + k * r * 0.07), r * 0.36, 215, 325, _osc(piel, 0.75), r * 0.02)
    elif quien == "papa":
        F.d.chord([*F.P(*R(-r * 0.84, -r * 1.05)), *F.P(*R(r * 0.84, -r * 0.2))], 180, 360, fill=pelo)
        for s_ in (-1, 1): F.ellipse(R(s_ * r * 0.78, -r * 0.2), r * 0.1, r * 0.25, fill=pelo)          # patillas
    else:                                                                                               # tú: pelo revuelto
        F.d.chord([*F.P(*R(-r * 0.86, -r * 1.08)), *F.P(*R(r * 0.86, -r * 0.05))], 180, 360, fill=pelo)
        for k in range(-3, 4): F.poly([R(k * r * 0.22 - r * 0.12, -r * 0.8), R(k * r * 0.22 + r * 0.05, -r * 1.18), R(k * r * 0.22 + r * 0.12, -r * 0.78)], fill=pelo)
    for s_ in (-1, 1):                                                                                 # mejillas
        F.circle(R(s_ * r * 0.5, r * 0.4), r * 0.12, fill=_mix(piel, (230, 120, 130), 0.4 * (1 - noche)))
    m = clamp(miedo)
    for s_ in (-1, 1):
        ex, ey = R(s_ * r * 0.32 + mira[0] * 0, r * 0.04)
        F.line([R(s_ * r * 0.15, -r * lerp(0.2, 0.36, m)), R(s_ * r * 0.5, -r * lerp(0.17, 0.3, m) + s_ * 0)], _osc(pelo, 0.8), r * 0.07)
        if ojos < 0.3:                                                                                  # dormida: ojos cerrados
            F.arc((ex, ey - r * 0.06), r * 0.14, 20, 160, _osc(piel, 0.45), r * 0.04)
        else:
            wy = lerp(0.1, 0.19, m) * clamp(ojos)
            F.ellipse((ex, ey), r * 0.17, r * wy, fill=_mix((250, 250, 250), (200, 210, 230), noche * 0.5))
            pr = r * lerp(0.08, 0.05, m)
            px, py = ex + mira[0] * r * 0.07, ey + mira[1] * r * 0.05
            F.circle((px, py), pr, fill=(20, 16, 14))
            F.circle((px - pr * 0.35, py - pr * 0.4), pr * 0.3, fill=(255, 255, 255))
        if quien == "abuela":
            F.circle((ex, ey), r * 0.25, outline=N((176, 146, 84)), w=r * 0.035)
    if quien == "abuela": F.line([R(-r * 0.07, r * 0.06), R(r * 0.07, r * 0.06)], N((176, 146, 84)), r * 0.03)
    F.line([R(0, r * 0.12), R(-r * 0.06, r * 0.4), R(r * 0.04, r * 0.44)], _osc(piel, 0.75), r * 0.05)          # nariz
    my = r * 0.66
    if quien == "papa": F.poly([R(-r * 0.3, my - r * 0.08), R(0, my - r * 0.16), R(r * 0.3, my - r * 0.08), R(0, my - r * 0.02)], fill=pelo)   # bigote
    if sonrisa > 0.05:
        w_ = r * lerp(0.2, 0.42, sonrisa)
        F.d.chord([*F.P(*R(-w_, my - r * 0.18)), *F.P(*R(w_, my + r * 0.22 * sonrisa))], 0, 180, fill=(110, 30, 40))
        F.line([R(-w_ * 0.8, my + r * 0.02), R(w_ * 0.8, my + r * 0.02)], (240, 236, 230), r * 0.05)      # dientes
    elif habla > 0.02:
        o = habla * (0.5 + 0.5 * math.sin(t * 16) * (0.6 + 0.4 * math.sin(t * 5.1)))
        F.ellipse(R(0, my), r * 0.13, r * (0.03 + 0.12 * o), fill=(70, 24, 30))
    elif m > 0.3:
        F.ellipse(R(0, my), r * 0.09, r * 0.07 * m, fill=(60, 20, 26))                                 # boca apretada de miedo
    elif ojos < 0.3:
        F.ellipse(R(0, my), r * 0.06, r * 0.04, fill=_osc(piel, 0.55))                                 # boca entreabierta, dormida
    else:
        F.arc(R(0, my - r * 0.2), r * 0.22, 50, 130, _osc(piel, 0.55), r * 0.04)
    if gorro:                                                                                           # gorro de fiesta
        b0, b1, tp = R(-r * 0.45, -r * 0.82), R(r * 0.35, -r * 0.95), R(r * 0.1, -r * 1.95)
        F.poly([b0, b1, tp], fill=(240, 200, 40))
        for q in (0.3, 0.6):
            F.line([(lerp(b0[0], tp[0], q), lerp(b0[1], tp[1], q)), (lerp(b1[0], tp[0], q), lerp(b1[1], tp[1], q))], (220, 50, 80), r * 0.07)
        F.circle(tp, r * 0.12, fill=(240, 80, 120))

_GR = {}
def _grad(top, bot, w, h):
    k = (top, bot, w, h)
    if k not in _GR:
        if len(_GR) > 40: _GR.clear()
        _GR[k] = gradient(top, bot, w * S, h * S)
    return _GR[k]

def _luz(img, cx, cy, rad, amb=0.35, col=AZUL):
    """luz de pantalla sobre la cara: lo demás se queda a oscuras"""
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    k = np.clip(1 - np.hypot(xx - cx, yy - cy) / rad, 0, 1) ** 1.4
    a = np.asarray(img, np.float32)
    out = a * (amb + (1 - amb) * k[..., None]) + np.array(col, np.float32) * k[..., None] * 0.12
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def tile_cara(quien, w, h, t, noche=0.0, rk=0.3, cy=0.55, brillo=0.0, **kw):
    """un cuadro de la videollamada (w x h) con la cara de 'quien'. noche=1: a las 3, a oscuras, en la almohada"""
    w, h = max(8, int(w)), max(8, int(h))
    g = GENTE[quien]
    top, bot = (_mix(g["fondo"][0], (8, 10, 18), 0.85 * noche), _mix(g["fondo"][1], (4, 4, 8), 0.85 * noche))
    F = Frame(_grad(top, bot, w, h), dict(x=W / 2, y=H / 2, z=1.0))
    r = min(w, h) * rk
    c = (w / 2, h * cy)
    if noche > 0.5:
        if kw.get("ojos", 1.0) < 0.3:                                                                   # almohada
            F.ellipse((c[0], c[1] + r * 0.2), r * 1.9, r * 1.25, fill=(44, 50, 74))
        else:
            F.rect(0, h * 0.75, w, h, fill=(22, 24, 40))
    else:                                                                                               # guirnalda de luces de fiesta
        for i in range(9):
            x = w * (i + 0.5) / 9; y = h * 0.1 + math.sin(i * 1.3) * h * 0.03
            F.circle((x, y), max(2, w * 0.012), fill=[(255, 80, 80), (255, 220, 80), (90, 220, 120), (90, 160, 255)][(i + int(t * 3)) % 4])
    cara_vc(F, c, r, t, quien, noche=noche, **kw)
    img = F.finish()
    if noche > 0.5:
        img = _luz(img, c[0], c[1], r * lerp(2.2, 2.8, brillo), amb=lerp(0.32, 0.5, brillo))
    return img

def vista_puerta(t, paso=0.0, mano=0.0, gira=0.0, luz=1.0, bob=True):
    """tu cuarto a oscuras, visto desde la puerta (lo que graba el quinto cuadro): tu cama al fondo, tú de lado con la
    nuca hacia la cámara y la luz azul del celular delante de tu cara. paso: la cámara se acerca a tu cama;
    mano 0-1: una mano gris de dedos largos entra desde abajo hacia tu nuca. Devuelve una imagen 1080x1920"""
    sx = (math.sin(t * 5.5) * 6 * paso) if bob else 0
    hx, hy = 400, 1040                                                                                  # tu cabeza
    F = Frame(_grad((22, 24, 38), (8, 8, 12), W, H), dict(x=lerp(540, hx + 40, paso), y=lerp(1000, hy + 60, paso), z=lerp(1.0, 2.1, ease(paso)), sx=sx, sy=abs(sx) * 0.6))
    F.rect(-400, -400, 1500, 1330, fill=(28, 30, 46))                                                   # pared del fondo
    F.rect(640, 430, 940, 800, fill=(12, 16, 32), outline=(60, 58, 70), w=14)                           # ventana
    F.line([(790, 430), (790, 800)], (60, 58, 70), 10); F.circle((870, 500), 26, fill=(190, 200, 230))
    F.poly([(-400, 1330), (1500, 1330), (2200, 2400), (-1100, 2400)], fill=(36, 28, 28))                 # suelo
    for k in range(-6, 8): F.line([(k * 160, 1330), (k * 330 - 280, 2400)], (26, 20, 20), 5)
    F.rect(110, 760, 790, 1060, fill=(66, 48, 38), outline=(36, 26, 20), w=8)                           # cabecero
    F.poly([(130, 1030), (770, 1030), (930, 1500), (-20, 1500)], fill=(150, 158, 196))                  # colchón
    F.poly([(-20, 1500), (930, 1500), (930, 1640), (-20, 1640)], fill=(78, 56, 42))                     # costado de la cama
    F.ellipse((330, 1060), 170, 60, fill=(210, 216, 236))                                               # almohada
    F.poly([(130, 1120), (770, 1100), (930, 1500), (-20, 1500)], fill=(60, 72, 120))                     # manta
    F.ellipse((520, 1130), 190, 80, fill=(60, 72, 120))                                                 # tu hombro bajo la manta
    F.line([(130, 1120), (340, 1112), (520, 1060), (720, 1100)], (90, 104, 160), 8)
    # el celular, delante de tu cara (hacia el cabecero): su luz azul en la pared
    F.rect(236, 960, 268, 1030, fill=(200, 230, 255))
    # tu cabeza vista desde atrás: pelo, oreja y la nuca
    gx = gira * 40
    F.ellipse((hx + 6, hy + 52), 46, 30, fill=_mix((240, 224, 206), NOCHE, 0.3))                         # nuca / cuello
    F.circle((hx, hy), 78, fill=(52, 38, 28))
    for k in range(-3, 4): F.line([(hx + k * 18, hy - 70), (hx + k * 22 + 6, hy - 92)], (52, 38, 28), 12)
    F.ellipse((hx - 70 + gx, hy + 4), 14, 22, fill=_mix((240, 224, 206), NOCHE, 0.3))                    # oreja
    F.line([(hx - 40, hy + 50), (hx + 48, hy + 54)], (42, 30, 22), 6)                                     # nacimiento del pelo
    # la mano gris que entra desde abajo
    gl = []
    if mano > 0:
        m = ease(mano)
        tip = (lerp(640, hx + 20, m), lerp(2100, hy + 120, m))
        base = (lerp(760, 680, m), 2400)
        F.line([base, tip], (20, 20, 24), 56); F.line([base, tip], GRISM, 44)                          # brazo flaco, larguísimo
        ang = math.atan2(tip[1] - base[1], tip[0] - base[0])
        F.ellipse(tip, 48, 40, fill=GRISM, outline=(20, 20, 24), w=5)
        for j in range(4):                                                                              # dedos largos abiertos
            da = ang + (j - 1.5) * 0.32
            p1 = (tip[0] + math.cos(da) * 70, tip[1] + math.sin(da) * 70)
            p2 = (p1[0] + math.cos(da - 0.25) * 70, p1[1] + math.sin(da - 0.25) * 70)
            F.line([tip, p1, p2], (20, 20, 24), 20); F.line([tip, p1, p2], GRISM, 13)
        F.line([tip, (tip[0] + math.cos(ang + 1.3) * 60, tip[1] + math.sin(ang + 1.3) * 60)], GRISM, 14)  # pulgar
        gl.append((tip, 160, 0.35 * m))
    # el marco de la puerta, desde donde graba
    F.rect(-400, -400, 60, 2400, fill=(46, 34, 26)); F.rect(40, -400, 70, 2400, fill=(70, 52, 40))
    F.rect(1020, -400, 1500, 2400, fill=(46, 34, 26)); F.rect(1010, -400, 1030, 2400, fill=(70, 52, 40))
    F.rect(-400, -400, 1500, 70, fill=(46, 34, 26))
    img = iluminar(F.finish(), F, [], glows=[((240, 990), 300, 0.95 * luz), ((hx, hy), 160, 0.45), ((870, 500), 120, 0.4)] + gl,
                   amb=0.32, warm=AZUL)
    return img

# ---------- la pantalla del celular ----------
def _redondo(img, box, im, radio=26, borde=None, bw=8):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    if w < 4 or h < 4: return
    if im.size != (w, h): im = im.resize((w, h), Image.BILINEAR)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=255)
    img.paste(im, (x0, y0), m)
    if borde: ImageDraw.Draw(img).rounded_rectangle((x0, y0, x1, y1), radio, outline=borde, width=bw)

def _etiqueta(d, box, txt, rojo=False, fs=40):
    x0, y0, x1, y1 = box
    f_ = font(fs); tw = d.textlength(txt, font=f_)
    d.rounded_rectangle((x0 + 18, y1 - 18 - fs * 1.35, x0 + 18 + tw + 34, y1 - 18), 14, fill=(150, 0, 0) if rojo else (0, 0, 0))
    d.text((x0 + 35, y1 - 18 - fs * 0.67), txt, font=f_, fill=(255, 255, 255), anchor="lm")

def barra(d, hora="3:00", rojo=True):
    d.rectangle((0, 0, W, 140), fill=(4, 4, 6))
    d.text((40, 82), tr("Familia · Año Nuevo"), font=font(46), fill=(235, 235, 240), anchor="lm")
    d.text((1040, 82), hora, font=font(52), fill=ROJO if rojo else (235, 235, 240), anchor="rm")

def cuad_ini(k):
    """cajas de la cuadrícula: k=0 cuatro cuadros grandes; k=1 cuatro arriba y el quinto, ancho, abajo"""
    y0, y1 = 160, lerp(1480, 1000, k)
    hh = (y1 - y0 - 16) / 2
    cajas = [(20, y0, 532, y0 + hh), (548, y0, 1060, y0 + hh), (20, y0 + hh + 16, 532, y1), (548, y0 + hh + 16, 1060, y1)]
    quinto = (20, y1 + 16, 1060, 1480)
    return cajas, quinto

def pantalla_grid(t, k5=0.0, noche=1.0, fiesta=False, tu_kw=None, vista=None):
    img = Image.new("RGB", (W, H), UIBG); d = ImageDraw.Draw(img)
    cajas, quinto = cuad_ini(k5)
    for (q, box) in zip(("mama", "papa", "abuela", "tu"), cajas):
        w, h = box[2] - box[0], box[3] - box[1]
        if fiesta:
            kw = dict(ojos=1.0, sonrisa=0.6 + 0.4 * math.sin(t * 6 + len(q)), gorro=True, ladea=0.25 * math.sin(t * 3 + len(q)))
            im = tile_cara(q, w, h, t + len(q), noche=0.0, rk=0.27, cy=0.58, **kw)
        elif q == "tu":
            im = tile_cara(q, w, h, t, noche=1.0, rk=0.27, **(tu_kw or dict(ojos=1.0, miedo=0.3)))
        else:
            im = tile_cara(q, w, h, t + len(q), noche=1.0, rk=0.27, ojos=0.0, ladea=[0.6, -0.5, 0.4][("mama", "papa", "abuela").index(q)])
        _redondo(img, box, im)
        _etiqueta(d, box, tr(GENTE[q]["nombre"]))
    if k5 > 0.02 and vista is not None:
        x0, y0, x1, y1 = quinto
        w, h = int(x1 - x0), int(y1 - y0)
        if h > 8:
            vh = int(W * h / w); vy = int(lerp(800, 1180, 0.5)) - vh // 2
            crop = vista.crop((0, max(0, vy), W, min(H, vy + vh)))
            _redondo(img, quinto, crop, borde=ROJO)
            _etiqueta(d, quinto, "¿?", rojo=True)
    barra(d, "00:00" if fiesta else "3:00", rojo=not fiesta)
    return img

def pantalla_mama(t, mama_kw, vista, pip_borde=1.0):
    """vista de quien habla: mamá en grande, tres cuadros pequeños arriba y el quinto en una ventanita roja"""
    img = Image.new("RGB", (W, H), UIBG); d = ImageDraw.Draw(img)
    peq = [(20, 160, 352, 560), (374, 160, 706, 560), (728, 160, 1060, 560)]
    for q, box in zip(("papa", "abuela", "tu"), peq):
        w, h = box[2] - box[0], box[3] - box[1]
        if q == "tu": im = tile_cara(q, w, h, t, noche=1.0, rk=0.3, ojos=1.0, miedo=0.4)
        else: im = tile_cara(q, w, h, t + len(q), noche=1.0, rk=0.3, ojos=0.0, ladea=-0.5 if q == "papa" else 0.4)
        _redondo(img, box, im); _etiqueta(d, box, tr(GENTE[q]["nombre"]), fs=34)
    big = (20, 580, 1060, 1480)
    im = tile_cara("mama", 1040, 900, t, noche=1.0, rk=0.37, cy=0.5, brillo=1.0, **mama_kw)
    _redondo(img, big, im); _etiqueta(d, big, tr("Mamá"))
    pip = (630, 1110, 1040, 1460)
    w, h = pip[2] - pip[0], pip[3] - pip[1]
    vh = int(W * h / w); crop = vista.crop((0, 1000 - vh // 2, W, 1000 + vh // 2))
    _redondo(img, pip, crop, radio=20, borde=_mix((90, 0, 0), ROJO, pip_borde), bw=10)
    _etiqueta(d, pip, "¿?", rojo=True, fs=34)
    barra(d)
    return img

def ui_cuadro(img, t):
    """encima del quinto cuadro a pantalla completa: barra con '¿?' y la hora, y el borde rojo"""
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 150), fill=(4, 4, 6))
    d.text((40, 85), "¿?", font=font(60), fill=ROJO, anchor="lm")
    d.text((140, 85), tr("cámara en tu puerta"), font=font(44), fill=(235, 235, 240), anchor="lm")
    d.text((1040, 85), "3:00", font=font(52), fill=ROJO, anchor="rm")
    if (t * 2) % 1 < 0.6: d.ellipse((990, 180, 1030, 220), fill=ROJO)
    d.rectangle((6, 150, W - 6, H - 6), outline=ROJO, width=10)
    return img

def confeti(img, t, n=70):
    d = ImageDraw.Draw(img); rnd = np.random.default_rng(3)
    cols = [(255, 80, 80), (255, 220, 80), (90, 220, 120), (90, 160, 255), (240, 120, 220)]
    for i in range(n):
        x = (rnd.uniform(0, W) + math.sin(t * 2 + i) * 30) % W
        y = (rnd.uniform(-200, H) + t * rnd.uniform(200, 380)) % (H + 100) - 50
        a = t * 4 + i; s = rnd.uniform(10, 18)
        d.polygon([(x + math.cos(a) * s, y + math.sin(a) * s * 0.4), (x - math.sin(a) * s * 0.5, y + math.cos(a) * s),
                   (x - math.cos(a) * s, y - math.sin(a) * s * 0.4)], fill=cols[i % 5])
    return img

def _zoom(img, z, cx=540, cy=960):
    if z <= 1.001: return img
    w, h = W / z, H / z
    x0 = clamp(cx - w / 2, 0, W - w); y0 = clamp(cy - h / 2, 0, H - h)
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BILINEAR)

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 LA LLAMADA"), 200, 64, (255, 255, 255)), (tr("TIENE UN CUADRO DE MÁS…"), 280, 64, (255, 255, 255)),
                             (tr("NO TE GIRES"), 420, 120, (255, 40, 50)), (tr("HACIA LA PUERTA"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    q = tr("¿TÚ TE HABRÍAS GIRADO?")
    fs = 66
    while fs > 24 and d.textlength(q, font=font(fs * pp + 1)) > 960: fs -= 2
    d.text((540, 710), q, font=font(fs * pp + 1), fill=AMAR, anchor="mm", stroke_width=int(9 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 790, 850, 880), 26, fill=(230, 30, 50))
    d.text((540, 835), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

# ---------- escenas ----------
def llamada(t, D, fi):
    """primer fotograma: la videollamada a las 3. Mamá, enorme, con los ojos abiertos de miedo mirando la ventanita roja
    del quinto cuadro: tu nuca en la almohada, vista desde tu puerta. La pantalla se acerca a la ventanita"""
    vista = vista_puerta(t, paso=0.15)
    img = pantalla_mama(t, dict(ojos=1.0, miedo=0.9, mira=(0.8, 0.7), tiembla=1.0), vista, pip_borde=0.5 + 0.5 * math.sin(t * 8))
    img = _zoom(img, lerp(1.0, 1.1, ease(seg(t, 0.3, D))), 760, 1100)
    return img, dict(grain=7, tint=((255, 0, 30), 0.03))

def brindis(t, D, fi):
    """medianoche: cuatro cuadros de colores, todos riendo con gorro de fiesta, confeti. Salen los números 1-4"""
    img = pantalla_grid(t, fiesta=True)
    img = confeti(img, t)
    d = ImageDraw.Draw(img)
    cajas, _ = cuad_ini(0)
    for i, box in enumerate(cajas):
        ti = D * (0.42 + 0.13 * i)
        _pop(d, ((box[0] + box[2]) / 2, box[1] + 90), str(i + 1), ease_back(seg(t, ti, ti + 0.25)), col=AMAR, fs=130)
    return img, dict(grain=5)

def tres(t, D, fi):
    """tu cuarto a oscuras, de lado, el reloj a las 3:00: el celular encendido junto a tu almohada te ilumina la cara.
    La puerta, al fondo a la derecha, abierta y negra"""
    k = ease(seg(t, 0, D))
    F = Frame(gradient((30, 30, 48), (12, 12, 20)), dict(x=lerp(250, 230, k), y=lerp(1010, 1000, k), z=lerp(1.75, 1.95, k)))
    cuarto_lamparita(F, t, on=0.12)
    J = tu_tumbado(F, t, face="closed" if t < D * 0.3 else "scared", cuelga=0.0, jit=0.1)
    manta(F)
    hx, hy = J["head"]
    F.rect(hx + 40, hy - 70, hx + 70, hy - 20, fill=(200, 230, 255))                                   # el celular, encendido
    img = iluminar(F.finish(), F, [], glows=[((hx + 55, hy - 45), 260, 0.95), ((-70, 1300 - 120), 80, 0.5)], amb=0.2, warm=AZUL)
    return img, dict(grain=8, flash=(AZUL, 0.25 * max(0, 1 - abs(t - D * 0.12) / 0.15)))

def cinco(t, D, fi):
    """la cuadrícula a las 3: todos duermen en sus cuadros… y aparece un quinto cuadro, ancho, con borde rojo: un '5'"""
    t5 = D * 0.58
    k5 = ease(seg(t, t5, t5 + 0.35))
    vista = vista_puerta(t, paso=0.1) if k5 > 0.02 else None
    img = pantalla_grid(t, k5=k5, vista=vista, tu_kw=dict(ojos=1.0, miedo=0.3 + 0.6 * k5))
    d = ImageDraw.Draw(img)
    _pop(d, (980, 1060), "5", ease_back(seg(t, t5 + 0.2, t5 + 0.45)), col=ROJO, fs=170)
    hit = max(0, 1 - abs(t - t5 - 0.2) / 0.18)
    return img, dict(grain=8, flash=(ROJO, 0.35 * hit), tint=((255, 0, 30), 0.03 + 0.05 * k5))

def cama(t, D, fi):
    """el quinto cuadro a pantalla completa: tu cama, tu nuca en la almohada y la luz de tu celular, desde tu puerta"""
    img = vista_puerta(t, paso=lerp(0.0, 0.18, ease(seg(t, 0, D))))
    img = ui_cuadro(img, t)
    d = ImageDraw.Draw(img)
    _pop(d, (540, 300), tr("TU CAMA"), ease_back(seg(t, 0.1, 0.35)), col=AMAR, fs=100)
    _pop(d, (540, 420), tr("DESDE TU PUERTA"), ease_back(seg(t, D * 0.55, D * 0.55 + 0.25)), col=ROJO, fs=100)
    hit = max(0, 1 - abs(t - D * 0.55) / 0.18)
    return img, dict(grain=10, flash=(ROJO, 0.3 * hit), tint=((255, 0, 30), 0.04))

def mama(t, D, fi):
    """mamá en grande: abre los ojos, mira la ventanita del quinto cuadro y susurra 'no te gires'"""
    ab = seg(t, D * 0.08, D * 0.22)
    td = D * 0.6
    kw = dict(ojos=ab, miedo=ease(seg(t, D * 0.25, D * 0.45)), mira=(0.8 * seg(t, D * 0.25, D * 0.4), 0.7 * seg(t, D * 0.25, D * 0.4)),
              habla=0.7 if td < t < D - 0.2 else 0.0, tiembla=seg(t, D * 0.3, D * 0.5))
    vista = vista_puerta(t, paso=0.22)
    img = pantalla_mama(t, kw, vista, pip_borde=0.5 + 0.5 * math.sin(t * 8))
    img = _zoom(img, lerp(1.0, 1.12, ease(seg(t, 0, D))), 540, 1030)
    return img, dict(grain=8, tint=((255, 0, 30), 0.03 + 0.05 * seg(t, td, D)))

def mano(t, D, fi):
    """el quinto cuadro: la cámara avanza hacia tu cama… y una mano gris de dedos larguísimos baja hacia tu nuca"""
    tc = D * 0.86
    img = vista_puerta(t, paso=lerp(0.25, 0.75, ease(seg(t, 0, tc))), mano=seg(t, D * 0.3, tc))
    img = ui_cuadro(img, t)
    hit = max(0, 1 - abs(t - tc) / 0.2)
    return img, dict(grain=11, flash=((255, 255, 255), 0.45 * hit), glitch=0.35 if abs(t - tc) < 0.12 else 0.0,
                     tint=((255, 0, 30), 0.05 + 0.1 * seg(t, D * 0.3, tc)), dark=0.6 * seg(t, tc + 0.1, D))

def final(t, D, fi):
    """la mano ya está en tu nuca, todo oscuro y rojo. La regla"""
    img = vista_puerta(t, paso=0.75, mano=1.0, bob=False)
    img = ui_cuadro(img, t)
    pp = ease_back(seg(t, D * 0.04, D * 0.14)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.2 * pp if pp > 0 else 0.08), dark=0.35, glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(llamada=llamada, brindis=brindis, tres=tres, cinco=cinco, cama=cama, mama=mama, mano=mano, final=final)
PAUSA = dict(llamada=0.25, brindis=0.25, tres=0.25, cinco=0.3, cama=0.3, mama=0.3, mano=0.35, final=1.2)
