"""Si oyes esto a las 3AM — 34: "La cerradura inteligente". Tus papás están de viaje. A las tres, el celular avisa: la puerta
principal se abrió con el código de Mamá. Ella contesta: "yo no fui, ese código no se lo dimos a nadie". Otra alerta:
"Puerta cerrada · 2 personas dentro". Abajo se enciende la cocina y, con la voz de tu mamá: "Hijo, ya llegamos. Baja a
saludar". Entraron dos y abajo solo habla una: el pomo de tu cuarto empieza a girar.
Piezas nuevas reutilizables: bloqueo (pantalla de bloqueo con la hora grande y notificaciones de la cerradura), candado
(icono de candado abierto/cerrado), aviso_banner (notificación de la cerradura arriba de la pantalla), recibidor (la puerta
de la calle por dentro, con la cerradura de teclado y su LED, la foto familiar y huellas mojadas que se separan),
huellas (pisadas mojadas), cuarto_pomo (tu cuarto de la historia 24 con la rendija de luz bajo la puerta, pies que la tapan,
el pomo de palanca que gira y la cara que asoma)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from motor import *
from escenas5 import iluminar
from escenas3am1 import escalera_casa, puerta_cocina, imitadora, CASA_A, CASA_B, COCINA
from escenas3am2 import cara_palida, dedos, PIEL
from escenas3am3 import paredes, PISO
from escenas3am5 import _osc, cama_alta
from escenas3am21 import chat_grupo, tu_en_cama
from escenas3am24 import _movil, reloj_hora, ojos_ir, PX, PY, PUERTA_X0, PUERTA_X1

ROJO = (255, 40, 40)
AZUL = (150, 200, 255)
VERDE = (60, 200, 130)
PIELC = (240, 232, 222)
_BG = {}
def fondo(k="a"):
    if k not in _BG:
        _BG[k] = {"a": gradient(CASA_A, CASA_B), "m": gradient((12, 12, 16), (4, 4, 6))}[k]
    return _BG[k]

# ---------- piezas ----------
def candado(F, x, y, s=1.0, col=(255, 255, 255), abierto=True):
    """icono de candado; abierto = el arco levantado a un lado"""
    F.rect(x - 22 * s, y - 4 * s, x + 22 * s, y + 30 * s, fill=col)
    dx = 14 * s if abierto else 0
    F.d.arc([*F.P(x - 15 * s + dx, y - 30 * s - (6 * s if abierto else 0)), *F.P(x + 15 * s + dx, y + 2 * s - (6 * s if abierto else 0))],
            180, 360, fill=col, width=max(1, int(7 * s * F.z * S)))
    F.line([(x - 15 * s + dx, y - 14 * s - (6 * s if abierto else 0)), (x - 15 * s + dx, y - 4 * s)], col, 7 * s)
    if not abierto: F.line([(x + 15 * s, y - 14 * s), (x + 15 * s, y - 4 * s)], col, 7 * s)
    F.circle((x, y + 12 * s), 5 * s, fill=(20, 20, 26))

def _tarjeta(F, cx, y0, h, titulo, l1, l2, col2=(250, 250, 255), rojo=False, p=1.0, abierto=True):
    if p <= 0: return
    hh = h * ease_back(min(1, p))
    F.rect(cx - 210, y0, cx + 210, y0 + hh, fill=(70, 18, 24) if rojo else (36, 38, 48), outline=(120, 40, 46) if rojo else (70, 72, 86), w=3)
    if p < 0.9: return
    F.rect(cx - 194, y0 + 16, cx - 142, y0 + 68, fill=(230, 60, 60) if rojo else (40, 140, 220))
    candado(F, cx - 168, y0 + 40, 0.75, abierto=abierto)
    F.text((cx - 40, y0 + 42), tr("CERRADURA"), 30, (220, 220, 230))
    F.text((cx + 160, y0 + 42), tr("ahora"), 26, (170, 170, 180))
    F.text((cx, y0 + 104), l1, 34, (250, 250, 255))
    F.text((cx, y0 + 150), l2, 34, col2)

def bloqueo(F, t, vib=0.0, n2=0.0):
    """pantalla de bloqueo: la hora (3:00 en rojo, grande) y la notificación de la cerradura; n2 = la segunda alerta"""
    cx, cy = _movil(F, t, vib)
    F.rect(cx - 226, cy - 414, cx + 226, cy + 414, fill=(14, 16, 30))
    F.text((cx, cy - 300), tr("jueves, 3 de diciembre"), 26, (170, 176, 196))
    F.text((cx, cy - 190), "3:00", 170, ROJO, stroke=4, scol=(90, 0, 0))
    _tarjeta(F, cx, cy - 60, 190, "", tr("Puerta principal abierta"), tr("con el código de Mamá"), col2=(255, 210, 90))
    _tarjeta(F, cx, cy + 150, 190, "", tr("Puerta cerrada"), tr("2 personas dentro"), col2=ROJO, rojo=True, p=n2, abierto=False)
    return (cx, cy)

def aviso_banner(img, t, k=1.0, y=420, l1="", l2="", rojo=True):
    """la notificación de la cerradura arriba de la pantalla (encima de todo)"""
    if k <= 0: return img
    d = ImageDraw.Draw(img)
    yy = y - 300 * (1 - ease_out(min(1, k)))
    d.rounded_rectangle((60, yy - 120, 1020, yy + 120), 36, fill=(70, 16, 22) if rojo else (26, 28, 36), outline=(200, 60, 70), width=4)
    d.rounded_rectangle((90, yy - 90, 190, yy + 10), 22, fill=(230, 60, 60))
    # candado cerrado
    d.rectangle((118, yy - 44, 162, yy - 8), fill=(255, 255, 255))
    d.arc((124, yy - 74, 156, yy - 30), 180, 360, fill=(255, 255, 255), width=7)
    d.line((127, yy - 58, 127, yy - 44), fill=(255, 255, 255), width=7); d.line((153, yy - 58, 153, yy - 44), fill=(255, 255, 255), width=7)
    d.text((220, yy - 62), tr("CERRADURA") + " · 3:02", font=font(36), fill=(230, 230, 236), anchor="lm")
    d.text((220, yy - 4), l1, font=font(50), fill=(255, 255, 255), anchor="lm")
    d.text((220, yy + 62), l2, font=font(58), fill=(255, 70, 70), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    return img

def huellas(F, pasos, k=1.0, col=(74, 86, 110)):
    """pisadas mojadas: pasos = [(x, y, ángulo)] — aparecen en orden según k"""
    n = int(len(pasos) * clamp(k) + 0.999)
    for i, (x, y, a) in enumerate(pasos[:n]):
        F.ellipse((x, y), 20, 8, fill=col)
        F.ellipse((x + 22 * math.cos(math.radians(a)), y + 3), 10, 6, fill=col)

def _pasos(x0, x1, y, n, dy=0.0):
    return [(lerp(x0, x1, i / max(1, n - 1)), y + (14 if i % 2 else -6) + dy * i / max(1, n - 1), 0 if x1 > x0 else 180) for i in range(n)]

def recibidor(F, t, abre=0.0, led=0.0, pasos=0.0):
    """la puerta de la calle por dentro: cerradura de teclado con LED (led 0 = verde/abierta, 1 = roja/cerrada),
    foto familiar en la pared, perchero y, en el suelo, dos rastros de pisadas mojadas que se separan"""
    F.rect(-900, -400, 2000, PISO, fill=(30, 30, 44))
    F.rect(-900, PISO, 2000, 3000, fill=(40, 32, 28)); F.line([(-900, PISO), (2000, PISO)], (60, 50, 42), 6)
    F.rect(-900, PISO - 36, 2000, PISO, fill=(24, 24, 34))
    X0, X1, Y0 = 380, 720, PISO - 760
    F.rect(X0 - 28, Y0 - 28, X1 + 28, PISO, fill=(50, 40, 34))                                     # marco
    F.rect(X0, Y0, X1, PISO, fill=(2, 2, 4))                                                       # la noche de fuera
    gap = 200 * ease(abre)
    ex = X0 + gap
    F.poly([(ex, Y0), (X1, Y0), (X1, PISO), (ex, PISO)], fill=(70, 50, 40), outline=(36, 26, 20), w=4)
    if X1 - ex > 120:
        F.rect(ex + 40, Y0 + 60, X1 - 40, Y0 + 200, fill=(20, 26, 48), outline=(36, 26, 20), w=6)  # ventanita
        F.rect(ex + 40, Y0 + 280, X1 - 40, Y0 + 520, outline=(56, 40, 32), w=5)                   # cuarterón
    # la cerradura inteligente
    lx, ly = ex + 54, PISO - 420
    F.rect(lx - 34, ly - 70, lx + 34, ly + 70, fill=(26, 26, 30), outline=(90, 90, 100), w=3)
    for i in range(3):
        for j in range(4):
            F.circle((lx - 18 + i * 18, ly - 34 + j * 20), 5, fill=(110, 170, 230))
    ledc = VERDE if led < 0.5 else ROJO
    F.circle((lx, ly + 54), 9, fill=ledc)
    # foto familiar (papá, mamá y tú) y perchero
    F.rect(860, 600, 1080, 760, fill=(120, 100, 70), outline=(60, 46, 30), w=8)
    F.rect(876, 616, 1064, 744, fill=(170, 190, 210))
    for k, (fx, c) in enumerate(((920, (80, 110, 170)), (970, (225, 120, 160)), (1020, (60, 160, 130)))):
        F.circle((fx, 664 + 10 * (k == 2)), 16 - 4 * (k == 2), fill=PIELC); F.rect(fx - 16, 682 + 6 * (k == 2), fx + 16, 744, fill=c)
    F.line([(140, PISO), (140, PISO - 620)], (60, 44, 34), 12)
    for s_ in (-1, 1): F.line([(140, PISO - 600), (140 + s_ * 50, PISO - 640)], (60, 44, 34), 8)
    F.ellipse((120, PISO - 520), 40, 90, fill=(90, 70, 110))                                          # el abrigo de mamá
    if pasos > 0:                                                                                  # dos rastros: cocina / escalera
        huellas(F, _pasos(560, 1100, PISO + 70, 7, dy=60), pasos)
        huellas(F, _pasos(500, -80, PISO + 110, 7, dy=90), pasos)
    return (lx, ly + 54), ledc

def cuarto_pomo(F, t, rendija=0.0, pies=0.0, gira=0.0, abre=0.0, cara=0.0, tu_face="scared", sienta=0.6, jit=0.6):
    """tu cuarto (cama alta, mesilla con 3:04, puerta a la derecha). rendija: luz de abajo bajo la puerta; pies: dos pies que la
    tapan; gira: el pomo de palanca baja; abre/cara: la puerta se abre y asoma una cara pálida muy arriba.
    Devuelve (ojos, cabeza tuya, móvil, pomo)"""
    paredes(F, col=(26, 28, 44))
    F.rect(470, 560, 690, 800, fill=(10, 14, 30), outline=(70, 66, 80), w=12)
    F.line([(580, 560), (580, 800)], (70, 66, 80), 8); F.circle((640, 610), 20, fill=(200, 210, 240))
    F.rect(760, PISO - 190, 890, PISO, fill=(70, 54, 44), outline=(40, 30, 24), w=4)
    reloj_hora(F, 825, PISO - 222, 0.3, txt="3:04")
    F.rect(PUERTA_X0 - 24, PISO - 590, PUERTA_X1 + 24, PISO, fill=(46, 38, 32))
    F.rect(PUERTA_X0, PISO - 566, PUERTA_X1, PISO, fill=(3, 3, 5))
    gap = 150 * ease(abre)
    ojos = []
    if cara > 0 and gap > 20:
        hx, hy = PUERTA_X0 + gap * 0.5, PISO - 500 + 30 * (1 - ease(cara))
        F.rect(hx - 50, hy + 60, hx + 50, PISO, fill=_osc(PIEL, 0.35))
        cara_palida(F, (hx, hy), 44, abre=0.3 + 0.2 * cara)
        ojos = [(hx - 13, hy), (hx + 13, hy)]
        for yy in (hy + 120, hy + 170):
            dedos(F, (PUERTA_X0 + gap + 2, yy), 0, n=4, L_=lerp(10, 46, ease(cara)), w=8)
    ex = PUERTA_X0 + gap
    F.poly([(ex, PISO - 566), (PUERTA_X1, PISO - 566), (PUERTA_X1, PISO), (ex, PISO)], fill=(84, 66, 52), outline=(40, 30, 24), w=4)
    if rendija > 0 and gap < 5:
        F.rect(PUERTA_X0, PISO - 10, PUERTA_X1, PISO, fill=_osc(COCINA, 0.75 * rendija))
        if pies > 0:
            w_ = PUERTA_X1 - PUERTA_X0
            for c in (0.35, 0.62):
                F.rect(PUERTA_X0 + w_ * c - 24, PISO - 11, PUERTA_X0 + w_ * c + 24 * pies, PISO + 1, fill=(2, 2, 3))
    kx, ky = ex + 30, PISO - 290
    F.rect(kx - 10, ky - 34, kx + 10, ky + 34, fill=(150, 130, 80))                                   # roseta
    a = math.radians(4 + 42 * ease(gira))
    F.line([(kx, ky), (kx + 62 * math.cos(a), ky + 62 * math.sin(a))], (210, 184, 110), 12)
    F.circle((kx, ky), 11, fill=(220, 196, 120))
    cama_alta(F, t=t)
    J = tu_en_cama(F, t, face=tu_face, sienta=sienta, jit=jit)
    return ojos, J["head"], J["a1h"], (kx, ky)

def _gl_cuarto(cab, mov, rendija=0.0, cara=0.0):
    return [(mov, 260, 1.0), (cab, 160, 0.4), ((825, PISO - 222), 180, 0.6), ((640, 610), 200, 0.4),
            (((PUERTA_X0 + PUERTA_X1) / 2, PISO), 260, 0.55 * rendija), ((PUERTA_X0 + 60, PISO - 480), 200, 0.3 * cara)]

def regla_card(img, pp):
    if pp <= 0: return img
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 130, 1040, 640), 30, fill=(0, 0, 0))
    for txt, y, fs0, col in ((tr("SI A LAS 3 TU PUERTA SE ABRE"), 200, 60, (255, 255, 255)), (tr("CON UN CÓDIGO DE LA FAMILIA…"), 280, 60, (255, 255, 255)),
                             (tr("NO BAJES"), 420, 120, (255, 40, 50)), (tr("A SALUDAR"), 545, 120, (255, 40, 50))):
        fs = fs0
        while fs > 24 and d.textlength(txt, font=font(fs * pp + 1)) > 930: fs -= 2
        d.text((540, y), txt, font=font(fs * pp + 1), fill=col, anchor="mm", stroke_width=int(10 * pp), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((230, 680, 850, 770), 26, fill=(230, 30, 50))
    d.text((540, 725), tr("SÍGUEME PARA MÁS"), font=font(50), fill=(255, 255, 255), anchor="mm")
    return img

def _msgs(p1=1.0, p2=1.0, p3=0.0):
    return [dict(txt=tr("ma, ¿ya llegaron?"), de=None, p=p1, tk=2),
            dict(txt=tr("yo no fui"), de="Mamá", p=p2),
            dict(txt=tr("ese código no se lo\ndimos a nadie"), de="Mamá", p=p3, rojo=True)]

# ---------- escenas ----------
def alerta(t, D, fi):
    """primer fotograma: el celular vibrando con la hora 3:00 en rojo y la alerta de la cerradura; luego zoom a la alerta"""
    k = ease(seg(t, 2.0, min(D, 3.6)))
    F = Frame(fondo("m"), dict(x=PX, y=lerp(PY - 140, PY + 20, k), z=lerp(0.9, 1.75, k)))
    c = bloqueo(F, t, vib=1.0 - seg(t, 1.2, 1.6))
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    return img, dict(grain=8, flash=(ROJO, 0.35 * (1 - seg(t, 0, 0.3))), tint=((255, 0, 30), 0.05))

def escribes(t, D, fi):
    """el chat con Mamá: le escribes y contesta al instante"""
    k = ease(seg(t, 0, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(860, 820, k), z=lerp(1.08, 1.18, k)))
    F.line([(150, 1800), (370, 1320)], (60, 160, 130), 84); F.circle((430, 1250), 64, fill=PIELC)
    c = chat_grupo(F, t, _msgs(seg(t, 0.2, 0.5), seg(t, D * 0.55, D * 0.65), 0.0), tr("Mamá"), sub=tr("en línea"), privado=True,
                   vib=1.0 if D * 0.55 < t < D * 0.62 else 0.0)
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    return img, dict(grain=8)

def codigo(t, D, fi):
    """llega el segundo mensaje, en rojo; la cámara se acerca a él"""
    k = ease(seg(t, 0.3, D))
    F = Frame(fondo("m"), dict(x=540, y=lerp(820, 720, k), z=lerp(1.18, 1.6, k)))
    F.line([(150, 1800), (370, 1320)], (60, 160, 130), 84); F.circle((430, 1250), 64, fill=PIELC)
    c = chat_grupo(F, t, _msgs(1, 1, seg(t, 0.1, 0.4)), tr("Mamá"), sub=tr("escribiendo…") if t < 0.1 else tr("en línea"), privado=True,
                   vib=1.0 if t < 0.25 else 0.0)
    img = iluminar(F.finish(), F, [], glows=[(c, 600, 1.0)], amb=0.3, warm=AZUL)
    return img, dict(grain=9, tint=((255, 0, 30), 0.12 * seg(t, 0.4, D)))

def dos(t, D, fi):
    """la puerta de la calle por dentro, entreabierta a la noche; se cierra sola (clac), el LED pasa a rojo y llega
    la alerta: 2 personas dentro. En el suelo, dos rastros de pisadas mojadas que se separan"""
    cierra = ease(seg(t, 0.1, 0.55))
    k = ease(seg(t, 0.6, D))
    F = Frame(fondo("a"), dict(x=lerp(560, 540, k), y=lerp(960, 1080, k), z=lerp(1.15, 0.95, k),
                               sx=noise(t * 40) * 10 * max(0, 1 - abs(t - 0.56) / 0.2)))
    led, ledc = recibidor(F, t, abre=1 - cierra, led=1.0 if t > 0.55 else 0.0, pasos=seg(t, 0.9, D * 0.8))
    img = iluminar(F.finish(), F, [], glows=[(led, 120, 0.9), ((970, 680), 260, 0.25), ((540, 900), 500, 0.25)], amb=0.3, warm=AZUL)
    img = aviso_banner(img, t, seg(t, 0.65, 0.95), l1=tr("Puerta cerrada"), l2=tr("2 personas dentro"))
    return img, dict(grain=10, tint=((255, 0, 30), 0.06 + 0.12 * seg(t, 0.6, 1.0)), flash=((255, 255, 255), 0.25 * max(0, 1 - abs(t - 0.56) / 0.12)))

def cocina(t, D, fi):
    """la escalera de lado: arriba, tu puerta con la luz azul del celular; abajo, la cocina se enciende. En los escalones,
    pisadas mojadas que suben"""
    on = 1.0 if t > D * 0.42 else 0.0
    luz = on * (0.6 + 0.4 * (noise(t * 9, 7) > -0.4))
    k = ease(seg(t, 0, D))
    F = Frame(fondo("a"), dict(x=lerp(480, 600, k), y=lerp(940, 1000, k), z=0.82))
    path = escalera_casa(F)
    puerta_cocina(F, 1150, luz=luz, w=220)
    F.rect(-200, 700 - 560, 60, 700, fill=(70, 56, 46), outline=(30, 24, 20), w=6)                # tu puerta, arriba
    F.rect(-200, 690, 60, 700, fill=_osc(AZUL, 0.8))
    pas = []
    for i in range(10):                                                                              # pisadas que suben
        x, y = path(0.92 - i * 0.09)
        pas.append((x + 8, y - 4, 180))
    huellas(F, pas, 1.0)
    img = iluminar(F.finish(), F, [], glows=[((1150, 1000), 560, luz), ((-70, 700), 200, 0.6)], amb=0.18, warm=COCINA)
    return img, dict(grain=10, flash=(COCINA, 0.2 * max(0, 1 - abs(t - D * 0.43) / 0.15)))

def voz(t, D, fi):
    """en la puerta de la cocina, de espaldas, con el abrigo y el pelo de tu mamá… demasiado alta. Al final gira la cabeza"""
    gira = seg(t, D * 0.72, D * 0.84)
    k = ease(seg(t, 0, D))
    sh = 10 * gira
    F = Frame(fondo("a"), dict(x=lerp(700, 760, k) + noise(t * 30) * sh, y=lerp(960, 860, k), z=lerp(1.1, 1.6, k)))
    F.rect(-600, 0, 1700, 2800, fill=(20, 20, 30))
    puerta_cocina(F, 760, luz=0.75 + 0.2 * (noise(t * 9, 2) > 0), w=420, h=760)
    imitadora(F, add(pose(a1u=6, a1l=2, a2u=-6, a2l=2), jitter(t, 1.5, 4)), 760, 1300, sc=1.75, espalda=gira < 0.5, cara=gira, t=t)
    img = iluminar(F.finish(), F, [], glows=[((760, 900), 560, 0.95)], amb=0.12, warm=COCINA)
    hit = gira >= 1
    return img, dict(grain=11, tint=((255, 0, 30), 0.25 if hit else 0.03), glitch=0.35 if hit and fi % 3 == 0 else 0.0,
                     flash=((255, 255, 255), max(0, 1 - (t - D * 0.84) / 0.25)) if hit else None)

def llegamos(t, D, fi):
    """tu cuarto: sentado en la cama con el celular; bajo la puerta, la rendija de luz… y dos pies que la tapan"""
    k = ease(seg(t, 0, D))
    pies = seg(t, D * 0.72, D * 0.8)
    F = Frame(fondo("a"), dict(x=lerp(560, 660, k), y=lerp(1000, 980, k), z=lerp(1.0, 1.15, k)))
    ojos, cab, mov, pomo = cuarto_pomo(F, t, rendija=1.0, pies=pies, sienta=0.6, jit=0.6 + 1.2 * pies)
    img = iluminar(F.finish(), F, [], glows=_gl_cuarto(cab, mov, rendija=1.0), amb=0.22, warm=AZUL)
    return img, dict(grain=10, tint=((255, 0, 30), 0.04 + 0.12 * pies))

def pomo(t, D, fi):
    """zoom al pomo: baja despacio; la puerta se abre y, muy arriba, asoma una cara pálida"""
    gira = seg(t, D * 0.25, D * 0.62)
    abre = seg(t, D * 0.66, D * 0.88)
    cara = seg(t, D * 0.78, D * 0.92)
    hit = seg(t, D * 0.86, D * 0.9)
    k = ease(seg(t, 0, D * 0.6)); k2 = ease(seg(t, D * 0.64, D * 0.9))
    F = Frame(fondo("a"), dict(x=lerp(lerp(900, 1010, k), 1000, k2), y=lerp(lerp(1000, PISO - 290, k), PISO - 380, k2),
                               z=lerp(lerp(1.2, 2.6, k), 1.7, k2), sx=noise(t * 40) * 8 * hit * (1 - seg(t, D * 0.92, D))))
    ojos, cab, mov, pk = cuarto_pomo(F, t, rendija=1.0, pies=1.0, gira=gira, abre=abre, cara=cara, sienta=0.6, jit=1.6)
    img = iluminar(F.finish(), F, [], glows=_gl_cuarto(cab, mov, rendija=1.0, cara=cara) + [(pk, 120, 0.35)], amb=0.24, warm=AZUL)
    img = ojos_ir(img, F, ojos, k=cara, r=4.5)
    return img, dict(grain=10, tint=((255, 0, 30), 0.08 + 0.14 * hit), flash=(ROJO, 0.35 * max(0, 1 - abs(t - D * 0.88) / 0.15)),
                     glitch=0.3 if 0 < t - D * 0.87 < 0.25 and fi % 2 else 0.0)

def final(t, D, fi):
    """plano general: la puerta abierta, la cara arriba y tú en la cama. La regla"""
    k = ease(seg(t, 0, D * 0.4))
    F = Frame(fondo("a"), dict(x=lerp(940, 700, k), y=lerp(860, 1000, k), z=lerp(1.7, 1.0, k)))
    ojos, cab, mov, pk = cuarto_pomo(F, t, rendija=0.0, gira=1.0, abre=1.0, cara=1.0, sienta=0.6)
    img = iluminar(F.finish(), F, [], glows=_gl_cuarto(cab, mov, cara=1.0), amb=0.24, warm=AZUL)
    img = ojos_ir(img, F, ojos, k=0.8 + 0.2 * math.sin(t * 6), r=4.5)
    pp = ease_back(seg(t, D * 0.42, D * 0.52)) * (1 + 0.03 * math.sin(t * 25))
    return img, dict(grain=10, tint=((255, 0, 30), 0.22 * pp if pp > 0 else 0.08), glitch=0.3 if pp > 0 and fi % 5 == 0 else 0.0,
                     overlay=lambda im: regla_card(im, pp))

ESCENA_FN = dict(alerta=alerta, escribes=escribes, codigo=codigo, dos=dos, cocina=cocina, voz=voz, llegamos=llegamos,
                 pomo=pomo, final=final)
PAUSA = dict(alerta=0.2, escribes=0.2, codigo=0.3, dos=0.3, cocina=0.3, voz=0.4, llegamos=0.3, pomo=0.6, final=1.7)
