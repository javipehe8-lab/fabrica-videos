"""Motor de animación stickman: cámara, figuras con esqueleto, primitivas y efectos. Lienzo vertical 1080x1920."""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, S, FPS = 1080, 1920, 2, 30
CALIDAD_HD = os.environ.get("CALIDAD", "hd") == "hd"   # contorno, sombras, brillo y bloom
FONT_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
_fonts = {}
def font(size, path=FONT_BLACK):
    k = (path, int(size))
    if k not in _fonts: _fonts[k] = ImageFont.truetype(path, max(int(size), 4))
    return _fonts[k]

# ---------- utilidades de tiempo ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def noise(t, seed=0):
    """ruido suave determinista 1D en [-1,1]"""
    i = math.floor(t); f = t - i
    def h(n): return random.Random(n * 7919 + seed * 104729).uniform(-1, 1)
    return lerp(h(i), h(i + 1), f * f * (3 - 2 * f))

# ---------- cámara y lienzo ----------
LOWPOLY = os.environ.get("ESTILO") == "ps2"   # render.py lo activa también si el guion define ESTILO = "ps2"

class Frame:
    def __init__(self, base, cam):
        self.img = base.copy()
        self.d = ImageDraw.Draw(self.img)
        self.cx, self.cy, self.z = cam.get("x", W / 2), cam.get("y", H / 2), cam.get("z", 1.0)
        self.sx, self.sy = cam.get("sx", 0), cam.get("sy", 0)
    def P(self, x, y):
        return (((x - self.cx) * self.z + W / 2 + self.sx) * S, ((y - self.cy) * self.z + H / 2 + self.sy) * S)
    def k(self, w): return max(1, w * self.z * S)
    # primitivas en coordenadas de mundo
    def line(self, pts, col, w, round_=True):
        P = [self.P(*p) for p in pts]; ww = self.k(w)
        self.d.line(P, fill=col, width=int(ww), joint="curve")
        if round_:
            for p in (P[0], P[-1]):
                r = ww / 2
                if LOWPOLY: self.d.regular_polygon((p[0], p[1], max(1, r)), 5, fill=col)
                else: self.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)
    def circle(self, c, r, fill=None, outline=None, w=0):
        x, y = self.P(*c); rr = r * self.z * S
        if LOWPOLY:     # estilo PS2: círculos como polígonos de pocas caras, con una cara más clara
            n = 7 if rr > 12 else 5
            pts = [(x + rr * math.cos(2 * math.pi * k / n + 0.3), y + rr * math.sin(2 * math.pi * k / n + 0.3)) for k in range(n)]
            self.d.polygon(pts, fill=fill, outline=outline, width=int(self.k(w)) if w else 0)
            if fill is not None and isinstance(fill, tuple) and rr > 20:
                lit = tuple(min(255, int(v * 1.18 + 12)) for v in fill)
                self.d.polygon([(x, y), pts[3], pts[4], pts[5]], fill=lit)
            return
        self.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=fill, outline=outline, width=int(self.k(w)) if w else 0)
    def ellipse(self, c, rx, ry, fill=None, outline=None, w=0):
        x, y = self.P(*c); a, b = rx * self.z * S, ry * self.z * S
        self.d.ellipse([x - a, y - b, x + a, y + b], fill=fill, outline=outline, width=int(self.k(w)) if w else 0)
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=0):
        a, b = self.P(x0, y0); c, d = self.P(x1, y1)
        self.d.rectangle([min(a, c), min(b, d), max(a, c), max(b, d)], fill=fill, outline=outline, width=int(self.k(w)) if w else 0)
    def poly(self, pts, fill=None, outline=None, w=0):
        self.d.polygon([self.P(*p) for p in pts], fill=fill, outline=outline, width=int(self.k(w)) if w else 0)
    def arc(self, c, r, a0, a1, col, w):
        x, y = self.P(*c); rr = r * self.z * S
        self.d.arc([x - rr, y - rr, x + rr, y + rr], a0, a1, fill=col, width=int(self.k(w)))
    def text(self, c, s, size, col, stroke=0, scol=(0, 0, 0)):
        f = font(size * self.z * S); x, y = self.P(*c)
        self.d.text((x, y), s, font=f, fill=col, anchor="mm", stroke_width=int(stroke * self.z * S), stroke_fill=scol)
    def finish(self):
        return self.img.reduce(S)

def gradient(top, bottom, w=W * S, h=H * S, mid=None):
    t = np.linspace(0, 1, h)[:, None, None]
    a, b = np.array(top, np.float32), np.array(bottom, np.float32)
    if mid is not None:
        m = np.array(mid, np.float32)
        g = np.where(t < 0.5, a + (m - a) * (t / 0.5), m + (b - m) * ((t - 0.5) / 0.5))
    else:
        g = a + (b - a) * t
    return Image.fromarray(np.broadcast_to(g, (h, w, 3)).astype(np.uint8))

# ---------- figuras stickman ----------
L = dict(torso=100, neck=10, head=33, ua=56, la=54, ul=66, ll=64)
STAND = dict(body=0, head=0, a1u=14, a1l=12, a2u=-14, a2l=12, l1u=7, l1l=-3, l2u=-7, l2l=-3)

def pose(**kw):
    p = dict(STAND); p.update(kw); return p
def mix(p, q, x):
    return {k: lerp(p.get(k, 0), q.get(k, 0), x) for k in set(p) | set(q)}

def walk(t, amp=1.0, speed=1.0):
    ph = t * 2 * math.pi * 1.6 * speed; s = math.sin(ph)
    return dict(body=3 * amp, head=-2, a1u=-28 * s * amp, a1l=18, a2u=28 * s * amp, a2l=18,
                l1u=30 * s * amp, l1l=-28 * amp * max(0, -math.cos(ph)) - 4, l2u=-30 * s * amp,
                l2l=-28 * amp * max(0, math.cos(ph)) - 4)
def run(t, speed=1.0):
    ph = t * 2 * math.pi * 2.6 * speed; s = math.sin(ph)
    return dict(body=18, head=-12, a1u=-55 * s, a1l=85, a2u=55 * s, a2l=85,
                l1u=48 * s + 8, l1l=-75 * max(0, -math.cos(ph)) - 15, l2u=-48 * s + 8, l2l=-75 * max(0, math.cos(ph)) - 15)
SCARED = pose(body=-8, head=6, a1u=150, a1l=40, a2u=140, a2l=45, l1u=14, l1l=-18, l2u=-12, l2l=-14)
POINT = pose(a1u=88, a1l=0, head=-4)
AIM = pose(body=6, head=-4, a1u=82, a1l=6, a2u=72, a2l=40, l1u=18, l1l=-6, l2u=-14, l2l=-4)
ARMS_UP = pose(a1u=170, a1l=8, a2u=-170, a2l=-8, head=-8)
CHEER = pose(a1u=160, a1l=-20, a2u=-160, a2l=20, head=-10, l1u=20, l1l=-40, l2u=-20, l2l=-40)
HOLD_UP = pose(body=-4, head=-10, a1u=135, a1l=10, a2u=120, a2l=30, l1u=16, l1l=-4, l2u=-14, l2l=-4)
TALK = pose(a1u=50, a1l=50, a2u=-10, a2l=20)
THINK = pose(a1u=30, a1l=140, head=-10)

class Fig:
    def __init__(self, shirt=(240, 240, 240), limb=(240, 240, 240), scale=1.0, kind="human", extra=()):
        self.shirt, self.limb, self.scale, self.kind, self.extra = shirt, limb, scale, kind, set(extra)

    def joints(self, p, x, y, f=1, rot=0.0, snap=True, stretch=1.0):
        sc = self.scale
        def v(a, l): r = math.radians(a); return (f * math.sin(r) * l * sc, math.cos(r) * l * sc)
        b = p.get("body", 0); h = p.get("head", 0)
        hip = (0.0, 0.0)
        rb = math.radians(b)
        neck = (f * math.sin(rb) * L["torso"] * sc * stretch, -math.cos(rb) * L["torso"] * sc * stretch)
        sh = (neck[0] * 0.9, neck[1] * 0.9)
        rh = math.radians(b + h); dd = (L["neck"] + L["head"]) * sc
        head = (neck[0] + f * math.sin(rh) * dd, neck[1] - math.cos(rh) * dd)
        J = dict(hip=hip, neck=neck, sh=sh, head=head)
        for a in ("a1", "a2"):
            e = v(p[a + "u"] + b, L["ua"] * stretch); J[a + "e"] = (sh[0] + e[0], sh[1] + e[1])
            hnd = v(p[a + "u"] + b + p[a + "l"], L["la"] * stretch); J[a + "h"] = (J[a + "e"][0] + hnd[0], J[a + "e"][1] + hnd[1])
        for l in ("l1", "l2"):
            k = v(p[l + "u"], L["ul"] * stretch); J[l + "k"] = k
            ft = v(p[l + "u"] + p[l + "l"], L["ll"] * stretch); J[l + "f"] = (k[0] + ft[0], k[1] + ft[1])
        if rot:
            c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            J = {n: (q[0] * c - q[1] * s_, q[0] * s_ + q[1] * c) for n, q in J.items()}
        if snap:
            low = max(q[1] for n, q in J.items() if n != "head") + 6 * sc
            low = max(low, J["head"][1] + L["head"] * sc)
            dy = y - low
        else:
            dy = y
        return {n: (q[0] + x, q[1] + dy) for n, q in J.items()}

    def draw(self, F, p, x, y, f=1, rot=0.0, snap=True, face="neutral", t=0.0, stretch=1.0):
        J = self.joints(p, x, y, f, rot, snap, stretch)
        sc = self.scale; w = 13 * sc
        enemy = self.kind == "enemy"
        out = (205, 190, 255); dark = (6, 6, 10)
        if CALIDAD_HD:
            feet = max(J["l1f"][1], J["l2f"][1])
            if snap and abs(rot) < 1:   # sombra de contacto en el suelo
                F.ellipse(((J["l1f"][0] + J["l2f"][0]) / 2, feet + 4 * sc), 46 * sc, 9 * sc, fill=(0, 0, 0))
            if not enemy:              # contorno oscuro de toda la silueta (look de dibujo animado)
                ow = w + 9 * sc; ink0 = (8, 8, 12)
                for seg_ in (["sh", "a2e", "a2h"], ["hip", "l2k", "l2f"], ["hip", "neck"], ["hip", "l1k", "l1f"], ["sh", "a1e", "a1h"]):
                    F.line([J[k] for k in seg_], ink0, ow)
                F.circle(J["head"], L["head"] * sc + 4.5 * sc, fill=ink0)
        def limb(pts, col, back=False):
            if enemy:
                F.line(pts, out, w + 9 * sc); F.line(pts, dark, w)
            else:
                c = tuple(int(v * (0.72 if back else 1)) for v in col)
                F.line(pts, c, w)
        limb([J["sh"], J["a2e"], J["a2h"]], self.limb, True)
        limb([J["hip"], J["l2k"], J["l2f"]], self.limb, True)
        if "coat" in self.extra:
            hx, hy = J["hip"]; nx, ny = J["sh"]
            F.poly([(nx - 26 * sc, ny + 6 * sc), (nx + 26 * sc, ny + 6 * sc), (hx + 40 * sc, hy + 36 * sc), (hx - 40 * sc, hy + 36 * sc)],
                   fill=(236, 240, 245), outline=(150, 160, 175), w=3 * sc)
        limb([J["hip"], J["neck"]], self.shirt)
        if "rifle" in self.extra:
            hx, hy = J["a1h"]; ex, ey = J["a2h"]
            dx, dy = hx - J["sh"][0], hy - J["sh"][1]; n = math.hypot(dx, dy) or 1
            F.line([(ex - dx / n * 30 * sc, ey - dy / n * 30 * sc), (hx + dx / n * 55 * sc, hy + dy / n * 55 * sc)], (40, 44, 40), 11 * sc)
        if "clipboard" in self.extra:
            hx, hy = J["a2h"]; F.rect(hx - 22 * sc, hy - 34 * sc, hx + 22 * sc, hy + 20 * sc, fill=(170, 120, 70))
            F.rect(hx - 17 * sc, hy - 27 * sc, hx + 17 * sc, hy + 15 * sc, fill=(250, 250, 250))
        if "mirror" in self.extra:
            mx = (J["a1h"][0] + J["a2h"][0]) / 2; my = (J["a1h"][1] + J["a2h"][1]) / 2 - 30 * sc
            F.ellipse((mx, my), 44 * sc, 60 * sc, fill=(212, 170, 80))
            F.ellipse((mx, my), 34 * sc, 50 * sc, fill=(175, 200, 222))
            F.line([(mx - 14 * sc, my - 30 * sc), (mx + 10 * sc, my - 6 * sc)], (240, 248, 255), 5 * sc)
        limb([J["hip"], J["l1k"], J["l1f"]], self.limb)
        limb([J["sh"], J["a1e"], J["a1h"]], self.limb)
        if "cane" in self.extra:   # bastón (abuela Carmen) en la mano trasera
            hx, hy = J["a2h"]; fy = max(J["l1f"][1], J["l2f"][1])
            F.line([(hx + f * 4 * sc, hy), (hx + f * 10 * sc, fy)], (96, 62, 34), 8 * sc)
            F.arc((hx + f * 18 * sc, hy + 2 * sc), 14 * sc, 180, 360, (96, 62, 34), 7 * sc)
        # cabeza
        hc = J["head"]; r = L["head"] * sc
        if enemy:
            F.circle(hc, r + 5 * sc, fill=out); F.circle(hc, r, fill=dark)
            ex = f * 8 * sc
            for dx in (-12, 12):
                F.circle((hc[0] + ex + dx * sc, hc[1] - 8 * sc), 6.5 * sc, fill=(255, 255, 255))
            F.arc((hc[0] + ex, hc[1] - 6 * sc), 22 * sc, 20, 160, (255, 255, 255), 6 * sc)
            for i in range(-3, 4):
                a = math.radians(90 - i * 17); cx, cy = hc[0] + ex + math.cos(a) * 22 * sc, hc[1] - 6 * sc + math.sin(a) * 22 * sc
                F.line([(cx, cy - 6 * sc), (cx, cy + 1 * sc)], (255, 255, 255), 2.5 * sc, round_=False)
            return J
        F.circle(hc, r, fill=self.limb)
        if CALIDAD_HD:
            F.circle((hc[0] - f * r * 0.35, hc[1] - r * 0.4), r * 0.28, fill=tuple(min(255, int(v * 1.12 + 20)) for v in self.limb))
        if "bun" in self.extra:    # pelo gris recogido en un moño
            gris = (196, 196, 204)
            F.d.chord([*F.P(hc[0] - r - 2 * sc, hc[1] - r - 3 * sc), *F.P(hc[0] + r + 2 * sc, hc[1] + r - 6 * sc)], 180, 360, fill=gris)
            F.circle((hc[0] - f * r * 0.62, hc[1] - r * 0.92), r * 0.46, fill=gris, outline=(150, 150, 160), w=2 * sc)
        if "helmet" in self.extra:
            F.d.chord([*F.P(hc[0] - r - 5 * sc, hc[1] - r - 6 * sc), *F.P(hc[0] + r + 5 * sc, hc[1] + r - 2 * sc)], 180, 360, fill=(84, 100, 58))
        if "ponytail" in self.extra:
            F.line([(hc[0] - f * r * 0.8, hc[1] - r * 0.5), (hc[0] - f * r * 1.5, hc[1] + r * 0.1), (hc[0] - f * r * 1.4, hc[1] + r * 0.9)], (170, 100, 255), 11 * sc)
            F.line([(hc[0] - f * r, hc[1] - r * 0.85), (hc[0] + f * r * 0.4, hc[1] - r * 1.05)], (170, 100, 255), 9 * sc)
        if "cap" in self.extra:
            F.d.chord([*F.P(hc[0] - r - 2 * sc, hc[1] - r - 4 * sc), *F.P(hc[0] + r + 2 * sc, hc[1] + r - 8 * sc)], 180, 360, fill=(230, 60, 60))
            F.line([(hc[0], hc[1] - r * 0.35), (hc[0] + f * r * 1.5, hc[1] - r * 0.35)], (230, 60, 60), 8 * sc)
        # cara
        ex = f * 9 * sc; ink = (20, 22, 30)
        if face == "closed":
            for dx in (-9, 11):
                F.line([(hc[0] + ex + dx * sc - 5 * sc, hc[1] - 4 * sc), (hc[0] + ex + dx * sc + 5 * sc, hc[1] - 4 * sc)], ink, 3.5 * sc)
        elif face == "possessed":
            for dx in (-9, 11):
                F.circle((hc[0] + ex + dx * sc, hc[1] - 5 * sc), 6 * sc, fill=(255, 40, 40))
            F.arc((hc[0] + ex, hc[1] - 2 * sc), 15 * sc, 25, 155, ink, 4 * sc)
        else:
            er = 6.5 * sc if face == "scared" else 4.5 * sc
            for dx in (-9, 11):
                F.circle((hc[0] + ex + dx * sc, hc[1] - 5 * sc), er, fill=ink)
                if face == "scared": F.circle((hc[0] + ex + dx * sc + 1.5 * sc, hc[1] - 6.5 * sc), 2 * sc, fill=(255, 255, 255))
        if face == "scared":
            F.ellipse((hc[0] + ex, hc[1] + 14 * sc), 7 * sc, 9 * sc, fill=ink)
        elif face == "happy":
            F.arc((hc[0] + ex, hc[1] + 2 * sc), 13 * sc, 25, 155, ink, 4 * sc)
        elif face == "angry":
            for dx, s_ in ((-9, 1), (11, -1)):
                F.line([(hc[0] + ex + dx * sc - 7 * sc, hc[1] - 14 * sc - s_ * 3 * sc), (hc[0] + ex + dx * sc + 7 * sc, hc[1] - 14 * sc + s_ * 3 * sc)], ink, 3.5 * sc)
            F.line([(hc[0] + ex - 7 * sc, hc[1] + 13 * sc), (hc[0] + ex + 7 * sc, hc[1] + 13 * sc)], ink, 3.5 * sc)
        elif face == "talk":
            o = abs(math.sin(t * 22)) * 6 * sc + 2 * sc
            F.ellipse((hc[0] + ex, hc[1] + 13 * sc), 7 * sc, o, fill=ink)
        elif face == "neutral":
            F.line([(hc[0] + ex - 6 * sc, hc[1] + 13 * sc), (hc[0] + ex + 6 * sc, hc[1] + 13 * sc)], ink, 3.5 * sc)
        return J

LEO = Fig(shirt=(235, 60, 60), extra=("cap",))
NORA = Fig(shirt=(160, 90, 255), extra=("ponytail",))
SOLDADO = Fig(shirt=(96, 115, 66), limb=(225, 228, 220), scale=0.85, extra=("helmet", "rifle"))
DOCTOR = Fig(shirt=(236, 240, 245), extra=("coat", "clipboard"))
PACIENTE = Fig(shirt=(150, 190, 220), limb=(225, 225, 230), scale=0.8)
SONRIENTE = Fig(scale=1.45, kind="enemy")
CARMEN = Fig(shirt=(96, 112, 104), limb=(230, 224, 216), scale=0.92, extra=("bun", "cane"))

def jitter(t, amt, seed=0):
    keys = ("body", "head", "a1u", "a1l", "a2u", "a2l", "l1u", "l2u")
    return {k: amt * noise(t * 9, seed + i) for i, k in enumerate(keys)}
def add(p, q): return {k: p.get(k, 0) + q.get(k, 0) for k in set(p) | set(q)}

# ---------- efectos (sobre imagen final 1x) ----------
_rng = np.random.default_rng(3)
GRAIN = [(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)) for _ in range(6)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(np.hypot((xx - W / 2) / (W * 0.75), (yy - H / 2) / (H * 0.62)), 0, 1.4) ** 2.2)[..., None].astype(np.float32)
VIG = np.clip(VIG, 0.25, 1)

def post(img, fi, flash=None, glitch=0.0, dark=0.0, grain=7.0, tint=None):
    a = np.asarray(img, np.float32)
    if dark: a *= (1 - dark)
    if tint is not None: a = a * (1 - tint[1]) + np.array(tint[0], np.float32) * tint[1] * (a / 255 * 0.6 + 0.4)
    a *= VIG
    if CALIDAD_HD:
        a = 128 + (a - 128) * 1.08                       # algo más de contraste
        small = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
        s = np.asarray(small, np.float32); s = np.clip(s - 170, 0, 255) * 1.6
        bl = Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
        a += np.asarray(bl, np.float32) * 0.55           # resplandor (bloom) en luces y destellos
    g = np.kron(GRAIN[fi % len(GRAIN)], np.ones((2, 2), np.float32))[:H, :W, None]
    a += g * grain
    if flash is not None and flash[1] > 0:
        a = a * (1 - flash[1]) + np.array(flash[0], np.float32) * flash[1]
    if glitch > 0:
        r = random.Random(fi)
        for _ in range(int(3 + glitch * 10)):
            y0 = r.randint(0, H - 40); hh = r.randint(8, int(30 + 140 * glitch)); sh = int(r.uniform(-1, 1) * 90 * glitch)
            a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], sh, axis=1)
        o = int(14 * glitch) + 1
        a[..., 0] = np.roll(a[..., 0], o, axis=1); a[..., 2] = np.roll(a[..., 2], -o, axis=1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------- subtítulos estilo "dopamina" ----------
ETIQUETAS = {}          # nombre visible de cada hablante (lo rellena render.py con ETIQUETAS del guion)
MONSTRUOS_TXT = set()   # hablantes que se pintan en rojo como el Sonriente

def captions(img, words, t, y=1540):
    """words: lista de (inicio, fin, palabra). Muestra grupos de hasta 3 palabras con la activa resaltada."""
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[2].endswith((".", "?", "!", "…", ",", ":")):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    g = next((g for g in groups if g[0][0] <= t < g[-1][1] + 0.12), None)
    if not g: return img
    d = ImageDraw.Draw(img)
    pop = ease_back(seg(t, g[0][0], g[0][0] + 0.16))
    size = 96 * (0.8 + 0.2 * pop)
    f = font(size)
    clean = [w[2].strip(",.…:;").upper() for w in g]
    widths = [d.textlength(c, font=f) for c in clean]; gap = size * 0.28
    total = sum(widths) + gap * (len(clean) - 1)
    lines = [list(range(len(clean)))]
    if total > W - 120 and len(clean) > 1:
        lines = [list(range(len(clean) - 1)), [len(clean) - 1]]
    quien_g = g[0][3] if len(g[0]) > 3 else "NARRADOR"
    if quien_g != "NARRADOR":   # etiqueta con el nombre de quien habla
        NOMBRES = {"SONRIENTE": tr("EL SONRIENTE") if IDIOMA != "en" else "THE GRINNER"}
        NOMBRES.update(ETIQUETAS)
        nom = NOMBRES.get(quien_g, quien_g)
        colt = {"NORA": (170, 100, 255), "LEO": (230, 50, 50), "SONRIENTE": (200, 20, 30)}.get(quien_g, (40, 140, 230))
        if quien_g in MONSTRUOS_TXT: colt = (200, 20, 30)
        fn = font(48); tw = d.textlength(nom, font=fn)
        ty = y - size * (1.1 if len(lines) > 1 else 0.6) - 70
        d.rounded_rectangle((W / 2 - tw / 2 - 26, ty - 34, W / 2 + tw / 2 + 26, ty + 34), 18, fill=colt, outline=(0, 0, 0), width=5)
        d.text((W / 2, ty), nom, font=fn, fill=(255, 255, 255), anchor="mm")
    for li, idxs in enumerate(lines):
        tw = sum(widths[i] for i in idxs) + gap * (len(idxs) - 1)
        x = (W - tw) / 2; yy_ = y + li * size * 1.08 - (len(lines) - 1) * size * 0.54
        for i in idxs:
            active = g[i][0] <= t < g[i][1] + 0.05
            quien = g[i][3] if len(g[i]) > 3 else "NARRADOR"
            col = (255, 214, 0) if active else (255, 255, 255)
            if quien == "NORA": col = (225, 190, 255) if not active else (200, 130, 255)
            elif quien == "LEO": col = (255, 200, 200) if not active else (255, 90, 90)
            elif quien == "SONRIENTE" or quien in MONSTRUOS_TXT: col = (255, 40, 50)
            elif quien != "NARRADOR": col = (170, 230, 255) if not active else (90, 200, 255)
            d.text((x, yy_), clean[i], font=f, fill=col, anchor="lm", stroke_width=int(size * 0.11), stroke_fill=(0, 0, 0))
            x += widths[i] + gap
    return img


# ---------- estilo PS2 (terror de PlayStation 2: baja resolución, tramado, niebla, color lavado) ----------
_BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 - 0.5
def ps2(img, fi=0, res=6, niveles=16, bruma=1.0):
    """img 1080x1920 -> look PS2: se reduce a 270x480, color lavado y verdoso, niebla, tramado de 4x4,
    temblor de píxel, aberración de color y líneas de barrido; se vuelve a ampliar sin suavizar."""
    from PIL import Image as _I
    w, h = W // res, H // res
    a = np.asarray(img.resize((w, h), _I.BILINEAR), np.float32)
    g = a.mean(-1, keepdims=True)
    a = g + (a - g) * (0.72 if bruma >= 1 else 0.9)                   # menos saturación
    a = a * np.array([0.92, 1.0, 0.94], np.float32) + np.array([6, 10, 8], np.float32)   # tinte verdoso de Silent Hill
    yy = np.linspace(-1, 1, h)[:, None]; xx = np.linspace(-1, 1, w)[None, :]
    niebla = np.clip(0.18 + 0.25 * (yy ** 2 + 0.6 * xx ** 2), 0, 0.5)[..., None] * bruma
    a = a * (1 - niebla) + np.array([70, 74, 72], np.float32) * niebla  # niebla gris
    a = a * (1 - 0.35 * np.clip(xx ** 2 + yy ** 2 - 0.3, 0, 1))[..., None]    # viñeta
    paso = 255 / (niveles - 1)
    dith = np.tile(_BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]
    a = np.round(a / paso + dith) * paso                                # tramado ordenado
    r = np.random.default_rng(fi)
    a += r.normal(0, 4, (h, w, 1))                                      # ruido de vídeo
    a = np.clip(a, 0, 255).astype(np.uint8)
    out = _I.fromarray(a).resize((W, H), _I.NEAREST)
    o = np.asarray(out).copy()
    if fi % 11 < 2: o = np.roll(o, res * (1 if fi % 2 else -1), axis=1)   # temblor de "vértices"
    o[..., 0] = np.roll(o[..., 0], 3, axis=1); o[..., 2] = np.roll(o[..., 2], -3, axis=1)
    o[::4] = (o[::4] * 0.88).astype(np.uint8)                           # líneas de barrido
    return _I.fromarray(o)

# ---------- idioma ----------
IDIOMA = os.environ.get("IDIOMA", "es")
EN = {"LLAMADAS · PLANTA 4": "CALLS · 4TH FLOOR", "FICHA": "FILE", "Visto por última vez:": "Last seen:", "Regla rota:": "Rule broken:",
      "DESAPARECIDO": "MISSING", "MAÑANA, OTRAS REGLAS": "TOMORROW, NEW RULES", "NOCHE SIGUIENTE": "NEXT NIGHT", "FALLECIDO": "DECEASED", "SUSTITUIDO": "REPLACED",
      "NUNCA DEVUELVAS EL SALUDO": "NEVER WAVE BACK", "MAÑANA: REGLA 13": "TOMORROW: RULE 13", "Regla 12: Nunca devuelvas el saludo.": "Rule 12: Never wave back.", "NUNCA CRUCES EL KILÓMETRO 10": "NEVER CROSS MILE 10", "MAÑANA: REGLA 12": "TOMORROW: RULE 12", "KILÓMETRO 10 · 24H": "MILE 10 · 24H", "Regla 12:": "Rule 12:", "SI UNA CÁMARA VA POR DELANTE, SAL POR LA PUERTA DE ATRÁS": "IF A CAMERA RUNS AHEAD, LEAVE BY THE BACK DOOR", "MAÑANA: REGLA 11": "TOMORROW: RULE 11", "Yo esperé los diez segundos. — R.": "I waited the ten seconds. — R.", "KILÓMETRO 10": "MILE 10", "SALIDA": "EXIT", "REGLAS DEL TURNO DE NOCHE": "NIGHT SHIFT RULES", "Yo le dije que sí. — Raúl": "I told him yes. — Raúl", "REGLA": "RULE",
      "NO EXISTE EL SURTIDOR 4": "THERE IS NO PUMP 4", "MAÑANA: REGLA 2": "TOMORROW: RULE 2", "MAÑANA: REGLA 3": "TOMORROW: RULE 3", "NO COJAS LA CABINA A LAS 3:00": "DON'T ANSWER THE PAY PHONE AT 3:00", "LLAMADA ENTRANTE": "INCOMING CALL", "CABINA KM 9": "PAY PHONE MI 9", "KILÓMETRO 9 · 24H": "MILE 9 · 24H", "TURNO DE NOCHE": "NIGHT SHIFT",
      "ASEO": "RESTROOM", "AVERIADO": "OUT OF ORDER", "Está ocupado. — R.": "It's occupied. — R.", "EL BAÑO SIEMPRE ESTÁ ROTO": "THE RESTROOM IS ALWAYS BROKEN", "MAÑANA: REGLA 4": "TOMORROW: RULE 4", "NO ACEPTES MONEDAS ANTIGUAS": "DON'T ACCEPT OLD COINS", "MAÑANA: REGLA 5": "TOMORROW: RULE 5",
      "Yo respiré. — R.": "I breathed. — R.", "TÚ TODAVÍA NO": "NOT YOU. NOT YET", "SI ENTRA LA NIEBLA, NO RESPIRES": "IF THE FOG GETS IN, DON'T BREATHE", "MAÑANA: REGLA 6": "TOMORROW: RULE 6",
      "SI PREGUNTAN POR EL KM 10, DI QUE NO EXISTE": "IF THEY ASK ABOUT MILE 10, SAY IT DOESN'T EXIST", "EL KILÓMETRO 10 NO EXISTE": "MILE 10 DOESN'T EXIST", "MAÑANA: REGLA 7": "TOMORROW: RULE 7",
      "NO LEAS NADA QUE NO HAYAS ESCRITO TÚ": "DON'T READ ANYTHING YOU DIDN'T WRITE", "NO LEAS LO QUE NO HAYAS ESCRITO": "DON'T READ WHAT YOU DIDN'T WRITE", "MAÑANA: REGLA 8": "TOMORROW: RULE 8",
      "SI EL CAMIÓN LLEGA ANTES DE LAS 6, NO FIRMES": "IF THE TRUCK COMES BEFORE 6, DON'T SIGN", "NO FIRMES SI EL CAMIÓN LLEGA ANTES DE LAS 6": "DON'T SIGN IF THE TRUCK COMES BEFORE 6", "MAÑANA: REGLA 9": "TOMORROW: RULE 9",
      "SI VES A RAÚL, NO LE DEJES ENTRAR": "IF YOU SEE RAUL, DON'T LET HIM IN", "MAÑANA: REGLA 10": "TOMORROW: RULE 10", "No soy yo. — R.": "It's not me. — R.", "CERRADO": "CLOSED",
      "ALBARÁN DE ENTREGA": "DELIVERY SLIP", "DESTINO:": "DELIVER TO:", "KILÓMETRO 9": "MILE 9", "BULTOS:": "ITEMS:", "1 CAJA": "1 BOX", "TURNO:": "SHIFT:", "NOCHE": "NIGHT",
      "FECHA:": "DATE:", "RECIBÍ:": "RECEIVED BY:", "20 NOV 2026": "NOV 20 2026", "PARA:": "FOR:", "Yo firmé. — R.": "I signed. — R.",
      "CUADERNO": "NOTEBOOK", "EL SIGUIENTE:": "THE NEXT ONE:", "Le dije que sí.": "I told him yes.", "Respiré.": "I breathed.", "Ya no me acuerdo de mi cara.": "I can't remember my face.", "KM 9": "MI 9", "RAÚL": "RAUL",
      "PRESIÓN": "PRESSURE", "AIRE ATRAPADO": "TRAPPED AIR", "DÍA": "DAY", "NO AGUANTES": "DON'T HOLD IN", "UN ESTORNUDO": "A SNEEZE",
      "Caso real · BMJ Case Reports, 2018": "Real case · BMJ Case Reports, 2018", "MAMÁ": "MOM", "NO BAJES.": "DON'T COME DOWN.", "ESTOY EN MI CUARTO.": "I'M IN MY ROOM.", "YO TAMBIÉN LA HE OÍDO.": "I HEARD IT TOO.",
      "NO BAJES": "DON'T GO DOWN", "SÍGUEME PARA MÁS": "FOLLOW FOR MORE", "PARTE": "PART", "SÍGUEME →": "FOLLOW →", "¡BUM!": "BOOM!", "¡ATASCADA!": "STUCK!", "¡UNO!": "ONE!", "¡DOS!": "TWO!",
      "¡TRES!": "THREE!", "ZONA": "KEEP", "CERRADA": "OUT",
      "REC": "REC", "RAYOS X": "X-RAY", "PARA LEO Y NORA": "FOR LEO & NORA", "SANTA BRÍGIDA": "SAINT BRIGID",
      "COMENTA A O B": "COMMENT A OR B", "TÚ DECIDES": "YOU DECIDE",
      "3ª PLANTA": "3RD FLOOR", "SILENCIO": "QUIET", "URGENTE": "URGENT",
      "ARCHIVO": "RECORDS", "PACIENTE": "PATIENT", "HAB.": "ROOM", "NOMBRE:": "NAME:",
      "TOMÁS": "THOMAS",
      "SI TE DAN LAS LARGAS…": "IF A CAR FLASHES YOU…", "MIRA ATRÁS": "LOOK BEHIND YOU",
      "TÚ": "YOU", "ÉL": "HIM", "COMPI": "ROOMMATE", "ESTOY EN MI CAMA.": "I'M IN BED.", "NO ABRAS.": "DON'T OPEN IT.",
      "LLEVA UNA SEMANA": "IT'S BEEN COPYING", "IMITÁNDOME.": "ME ALL WEEK.", "SI OLVIDÓ SUS LLAVES…": "IF THEY FORGOT THEIR KEYS…", "NO ABRAS": "DON'T OPEN",
      "TU PUERTA": "YOUR DOOR", "SI TU MIRILLA ESTÁ ROJA…": "IF YOUR PEEPHOLE IS RED…", "NO MIRES": "DON'T LOOK",
      "LOS HUMANOS": "HUMANS", "TAMBIÉN": "CAN LICK", "SABEN LAMER": "TOO", "SI ALGO TE LAME LA MANO…": "IF SOMETHING LICKS YOUR HAND…",
      "NO LA BAJES": "KEEP IT UP",
      "SI ALGUIEN CANTA": "IF SOMEONE SINGS", "EN EL VIGILABEBÉS…": "ON THE BABY MONITOR…", "NO CONTESTES": "DON'T ANSWER",
      "PADRES DE LOS NIÑOS": "THE KIDS' PARENTS", "SI VES ALGO QUE": "IF YOU SEE SOMETHING", "NO DEBERÍA ESTAR AHÍ…": "THAT SHOULDN'T BE THERE…",
      "NO LE DES": "DON'T TURN", "LA ESPALDA": "YOUR BACK",
      "LLAMADA ENTRANTE": "INCOMING CALL", "LLAMADA FINALIZADA": "CALL ENDED", "LLAMANDO…": "CALLING…", "(MI NÚMERO)": "(MY NUMBER)",
      "SI A LAS 3": "IF AT 3AM", "TE LLAMAS TÚ…": "YOU CALL YOURSELF…", "HAZ CASO": "LISTEN",
      "CRISTALERÍA": "GLASSWORKS", "CRISTALERO": "GLASSMAKER", "FERIA": "FUNFAIR", "CERRADO": "CLOSED", "CASA DE LA RISA": "FUNHOUSE",
      "SI A LAS 3 HAY HUELLAS": "IF AT 3AM THERE ARE FOOTPRINTS", "QUE SOLO VIENEN…": "THAT ONLY COME IN…", "NO BUSQUES": "DON'T LOOK", "QUIÉN": "FOR WHO",
      "PLANTAS 1-12": "FLOORS 1-12", "PLANTA 13": "FLOOR 13", "HOLA": "WELCOME", "SI A LAS 3 EL ASCENSOR": "IF AT 3AM THE ELEVATOR",
      "PARA EN LA 13…": "STOPS ON 13…", "NO": "DON'T", "SALGAS": "STEP OUT",
      "ABRE.\nTENGO FRÍO.": "OPEN UP.\nI'M COLD.", "YA ME HAS LEÍDO.\nBAJA.": "YOU READ IT.\nCOME DOWN.", "YA BAJO": "COMING DOWN",
      "LEÍDO 3:00": "READ 3:00", "en línea": "online", "escribiendo…": "typing…", "últ. vez: ayer": "last seen yesterday", "Mensaje": "Message",
      "D.E.P.": "R.I.P.", "SI A LAS 3 TE ESCRIBE": "IF AT 3AM YOU GET A TEXT", "QUIEN NO PUEDE…": "FROM SOMEONE WHO CAN'T…", "NO LEAS": "DON'T READ IT",
      "FOTO": "PHOTO", "FOTOS": "PHOTOS", "AHORA": "NOW", "SE VA LA LUZ…": "THE POWER GOES OUT…", "NO HAGAS FOTOS": "DON'T TAKE PHOTOS",
      "LUNES": "MONDAY", "MARTES": "TUESDAY", "MIÉRCOLES": "WEDNESDAY", "HOY": "TONIGHT", "CÁMARA FRONTAL": "FRONT CAMERA",
      "ALGUIEN TE SALUDA…": "SOMEONE WAVES AT YOU…", "NO LE DEVUELVAS": "DON'T WAVE", "EL SALUDO": "BACK",
      "SI A LAS 3 TU REFLEJO": "IF AT 3AM YOUR REFLECTION", "LLEGA TARDE…": "IS RUNNING LATE…", "NO TE": "DON'T GET", "ACERQUES": "CLOSER",
      "C/ DEL OLMO, 7": "7 ELM STREET", "SI A LAS 3 SE ENCIENDE": "IF AT 3AM THE RADIO", "LA RADIO…": "TURNS ON BY ITSELF…",
      "ESCUCHA LA": "LISTEN TO", "DIRECCIÓN": "THE ADDRESS",
      "OCUPADO": "HIRED", "TAXI Nº": "CAB NO.", "SIN PARPADEAR": "WITHOUT BLINKING", "LUCÍA": "LUCY", "VOY EN EL TAXI": "I'M IN CAB",
      "EL TAXISTA": "THE DRIVER", "NO PARPADEA": "DOESN'T BLINK", "¿EL 117?": "CAB 117?", "SE ESTRELLÓ EN EL": "IT CRASHED ON THE",
      "PUENTE VIEJO.": "OLD BRIDGE.", "EN 1998.": "IN 1998.", "PUENTE VIEJO": "OLD BRIDGE", "SI A LAS 3 EL TAXISTA": "IF AT 3AM THE DRIVER",
      "NO PARPADEA…": "NEVER BLINKS…", "NO TE BAJES": "DON'T GET OUT", "DONDE ÉL PARE": "WHERE HE STOPS",
      "SI A LAS 3 HAY UN": "IF AT 3AM THERE'S", "ESCALÓN DE MÁS…": "ONE STEP TOO MANY…", "NO LO": "DON'T STEP", "PISES": "ON IT",
      "EL ESCALÓN 14": "STEP 14",
      "ÑIC": "CREAK", "TOC": "KNOCK", "POLICÍA · 112": "POLICE · 911", "EL NIÑO DEL COLUMPIO": "THE SWING KID",
      "SI A LAS 3 VES A": "IF AT 3AM YOU SEE", "UN NIÑO SOLO…": "A CHILD ALONE…", "NO LLAMES": "DON'T CALL", "A NADIE": "ANYONE",
      "ABUELA": "GRANDMA", "LA ABUELA": "GRANDMA", "¿PAPÁ?": "DAD?", "SI A LAS 3 LLAMA": "IF AT 3AM GRANDMA", "LA ABUELA…": "CALLS YOU…",
      "CRÉETELA": "BELIEVE HER",
      "GIRE A LA DERECHA": "TURN RIGHT", "RUTA COMPLETADA": "ROUTE COMPLETE", "LLEGADA": "ARRIVAL",
      "SI A LAS 3 EL GPS": "IF AT 3AM YOUR GPS", "INSISTE…": "KEEPS INSISTING…", "NO GIRES": "DON'T TURN",
      "¿mañana hay examen?": "is there a test tomorrow?", "no sé, buenas noches": "idk, good night", "¿QUIÉN ESTÁ\nDESPIERTO?": "WHO'S\nAWAKE?",
      "31 participantes": "31 members", "yo": "me", "YA LO SÉ.": "I KNOW.", "TE VEO.": "I SEE YOU.",
      "SI A LAS 3 PREGUNTAN": "IF AT 3AM SOMEONE ASKS", "QUIÉN ESTÁ DESPIERTO…": "WHO'S AWAKE…", "NO CONTESTES": "DON'T ANSWER",
      "SI A LAS 3 SE ARRASTRAN": "IF AT 3AM YOU HEAR", "MUEBLES…": "FURNITURE DRAGGING…", "NO SUBAS A MIRAR": "DON'T GO UP TO LOOK",
      "LA VECINA DE ABAJO": "THE NEIGHBOR DOWNSTAIRS", "EL DESVÁN": "THE ATTIC",
      "TOC TOC TOC": "KNOCK KNOCK KNOCK", "SI A LAS 3 LLAMAN": "IF AT 3AM SOMETHING", "A LA PARED…": "KNOCKS ON THE WALL…",
      "NO DEVUELVAS": "DON'T KNOCK", "LOS GOLPES": "BACK", "TU HERMANO": "YOUR BROTHER", "¿TU HERMANO?": "YOUR BROTHER?",
      "TIMBRE": "DOORBELL", "Hay alguien en tu puerta": "Someone is at your door", "PUERTA PRINCIPAL": "FRONT DOOR", "EN DIRECTO": "LIVE",
      "GRABACIÓN": "RECORDING", "TIMBRE · ENTRADA": "DOORBELL · FRONT", "SI A LAS 3 HAY ALGUIEN": "IF AT 3AM SOMEONE IS", "EN TU TIMBRE…": "AT YOUR DOORBELL…",
      "NO MIRES A QUÉ": "DON'T CHECK WHAT", "HORA SE FUE": "TIME THEY LEFT", "EL DE LA PUERTA": "THE ONE AT THE DOOR",
      "No respires fuerte.\nEstá escuchando.": "Don't breathe loud.\nIt's listening.", "está en mi puerta": "it's at my door",
      "QUITA LA\nVIBRACIÓN": "TURN OFF\nVIBRATE", "SI A LAS 3": "IF AT 3AM", "TODO SE CALLA…": "EVERYTHING GOES QUIET…",
      "CÁLLATE TÚ": "YOU GO QUIET", "TAMBIÉN": "TOO", "LO QUE ESCUCHA": "THE LISTENER",
      "SALÓN · CÁMARA 1": "LIVING ROOM · CAM 1", "Por la cámara\nvemos a alguien\nsentado contigo": "On the camera\nwe see someone\nsitting with you",
      "¿Quién es?": "Who is it?", "estoy solo": "i'm alone", "NO LO MIRES": "DON'T LOOK AT IT", "Ahora te\nestá mirando": "Now it's\nlooking at you",
      "SI A LAS 3 TU CÁMARA": "IF AT 3AM YOUR CAMERA", "VE A ALGUIEN…": "SEES SOMEONE…", "NO MIRES": "DON'T LOOK", "AL SOFÁ": "AT THE COUCH",
      "LO QUE SE SIENTA": "THE ONE WHO SITS",
      "ABIERTO 24 H": "OPEN 24 H", "SURTIDOR 2 · CÁMARA 3": "PUMP 2 · CAM 3", "NO VUELVAS": "DON'T GO BACK", "AL COCHE": "TO THE CAR",
      "SI A LAS 3 EL CAJERO": "IF AT 3AM THE CASHIER", "TE HACE SEÑAS…": "SIGNALS YOU…", "LÉELAS": "READ THEM", "EL DE ATRÁS": "THE ONE IN BACK",
      "¿TU HERMANA?": "YOUR SISTER?", "EN LLAMADA": "ON CALL", "HERMANA": "SISTER", "PALABRA SECRETA": "SECRET WORD",
      "HACE UN MES": "A MONTH AGO", "ESA PALABRA SOLO": "WE ONLY SAID", "LA DIJIMOS UNA VEZ.": "THAT WORD ONCE.",
      "SI A LAS 3 ALGUIEN": "IF AT 3AM SOMEONE", "SABE VUESTRA PALABRA…": "KNOWS YOUR SECRET WORD…",
      "ALARMA DESACTIVADA": "ALARM DISARMED", "GRABACIÓN · 3:00": "RECORDING · 3:00", "EL ALTAVOZ": "THE SPEAKER",
      "SI A LAS 3 TU ALTAVOZ": "IF AT 3AM YOUR SPEAKER", "OBEDECE A ALGUIEN…": "OBEYS SOMEONE…", "NO PREGUNTES": "DON'T ASK", "A QUIÉN": "WHO", "¿TÚ?": "YOU?",
      "UBICACIÓN COMPARTIDA": "SHARED LOCATION", "SU CALLE": "HER STREET", "TU CASA": "YOUR HOUSE", "Tú": "You", "En su casa · ahora": "At her place · now", "En su calle · ahora": "On her street · now", "Llamando…": "Calling…", "SIN RESPUESTA": "NO ANSWER", "nota de voz": "voice note", "estoy en mi cama": "i'm in my bed", "¿qué haces\nen mi portal?": "why are you\nat my door?", "escribiendo…": "typing…", "TU NOVIA": "YOUR GIRLFRIEND", "SI A LAS 3 TU UBICACIÓN": "IF AT 3AM YOUR LOCATION", "ESTÁ DONDE NO ESTÁS…": "IS WHERE YOU ARE NOT…", "AVISA A QUIEN": "WARN WHOEVER", "VIVA ALLÍ": "LIVES THERE",
      "SI A LAS 3 EL FILTRO": "IF AT 3AM THE FILTER", "VE DOS CARAS…": "SEES TWO FACES…", "NO TE": "DON'T", "GIRES": "TURN AROUND", "TU AMIGO": "YOUR FRIEND",
      "ADVIENTO": "ADVENT", "Abuela": "Grandma", "Nota de voz": "Voice note", "HOY · 02:59": "TODAY · 02:59", "LA ABUELA": "GRANDMA", "SI A LAS 3 SE ABRE": "IF AT 3AM A LITTLE DOOR", "UNA VENTANITA SOLA…": "OPENS BY ITSELF…", "LA SIGUIENTE": "THE NEXT ONE",
      "Vecino de enfrente": "Neighbor across", "EL VECINO": "THE NEIGHBOR", "SI A LAS 3 SOLO SE": "IF AT 3AM ONLY YOUR", "APAGA TU CASA…": "HOUSE GOES DARK…", "NO TE ASOMES": "DON'T LOOK", "A LA VENTANA": "OUT THE WINDOW",
      "Mamá": "Mom", "ahora": "now", "CERRADURA": "SMART LOCK", "jueves, 3 de diciembre": "Thursday, December 3", "Puerta principal abierta": "Front door unlocked", "con el código de Mamá": "with Mom's code", "Puerta cerrada": "Door locked", "2 personas dentro": "2 people inside", "ma, ¿ya llegaron?": "mom, are you home?", "yo no fui": "it wasn't me", "ese código no se lo\ndimos a nadie": "we never gave that\ncode to anyone", "SI A LAS 3 TU PUERTA SE ABRE": "IF AT 3AM YOUR DOOR OPENS", "CON UN CÓDIGO DE LA FAMILIA…": "WITH A FAMILY CODE…", "NO BAJES": "DON'T GO DOWN", "A SALUDAR": "TO SAY HI"}
EN.update({"Sofi": "Sofi", "Mateo": "Mateo", "Lucas": "Lucas", "Vale": "Vale", "¿NOMBRES?": "NAMES?", "SI A LAS 3 ALGUIEN": "IF AT 3AM SOMEONE", "CUENTA UNO DE MÁS…": "COUNTS ONE TOO MANY…", "NO DIGAS": "DON'T SAY", "TU NOMBRE": "YOUR NAME"})
EN.update({"¡Buen día!": "Have a good day!", "te quiero,": "love you,", "NO ES": "IT'S NOT", "MAMÁ": "MOM", "NI SU": "NOR HER", "CELULAR": "PHONE",
           "¿estás en la puerta\ndel baño?": "are you at the\nbathroom door?", "sí, soy yo.\nábreme": "yes, it's me.\nopen up", "ya leí el espejo": "i read the mirror",
           "SU LETRA:": "HER HANDWRITING:", "NO": "NO", "SU CELULAR:": "HER PHONE:", "SÍ": "YES", "escribiendo": "typing",
           "SI A LAS 3 EL ESPEJO": "IF AT 3AM THE MIRROR", "TE AVISA…": "WARNS YOU…", "CRÉELE": "BELIEVE", "AL ESPEJO": "THE MIRROR"})
EN.update({"PAPÁ": "DAD", "HERMANO": "BROTHER", "¡RIIIC!": "SQUEAK!", "TU TALLA": "YOUR SIZE", "SI A LAS 3 HAY UNOS": "IF AT 3AM THERE'S AN",
           "ZAPATOS DE MÁS…": "EXTRA PAIR OF SHOES…", "NO TE LOS": "DON'T TRY", "PRUEBES": "THEM ON",
           "¿mi amor? te oigo\nen el pasillo": "sweetie? i hear you\nin the hallway", "pasa, ya te abro": "come in, i'll open"})
def tr(s):
    """traduce textos fijos de pantalla al idioma activo"""
    if IDIOMA != "en": return s
    if s.startswith("PARTE "): return "PART " + s[6:]
    return EN.get(s, s)
EN.update({"BUSCAR · RASTREADORES": "FIND MY · TRACKERS", "CEMENTERIO": "CEMETERY", "TU CASA": "YOUR HOUSE", "Mochila": "Backpack",
           "Cementerio · ahora": "Cemetery · now", "EN TU CASA": "AT YOUR HOUSE", "En movimiento · ahora": "Moving · now",
           "REPRODUCIR SONIDO": "PLAY SOUND", "Rastreador desconocido": "Unknown tracker", "VIAJA CONTIGO": "IS MOVING WITH YOU",
           "SIN RASTREADOR": "NO TRACKER", "¡BIP!": "BEEP!", "MOCHILA DE TU HERMANITO": "YOUR LITTLE BROTHER'S BACKPACK",
           "CEMENTERIO · AHORA": "CEMETERY · NOW", "SI A LAS 3 ALGO": "IF AT 3AM SOMETHING", "VIAJA CONTIGO…": "IS MOVING WITH YOU…",
           "NO LO BUSQUES": "DON'T LOOK FOR IT", "BAJO LA CAMA": "UNDER THE BED"})
EN.update({"TIMBRE": "DOORBELL", "Hay alguien en tu puerta": "Someone is at your door", "PUERTA PRINCIPAL": "FRONT DOOR", "EN DIRECTO": "LIVE",
           "NOCHEBUENA · 22:14": "CHRISTMAS EVE · 10:14 PM", "¿eres tú el Papá Noel\nde la puerta?": "is that you, the Santa\nat the door?",
           "me dormí a las 12": "i went to bed at 12", "mi traje está aquí,\nen mi cuarto": "my suit is right here,\nin my room",
           "Papá": "Dad", "en línea": "online", "¿ENTONCES QUIÉN?": "THEN WHO?", "¿DÓNDE ESTÁ?": "WHERE IS HE?",
           "SI A LAS 3 PAPÁ NOEL": "IF AT 3AM SANTA", "TOCA TU TIMBRE…": "RINGS YOUR DOORBELL…", "NO LE": "DON'T LET", "ABRAS": "HIM IN",
           "¿TÚ LE HABRÍAS ABIERTO?": "WOULD YOU HAVE OPENED?"})
EN.update({"FIGURITAS": "FIGURINES", "TU CUARTO": "YOUR ROOM", "TU PIJAMA": "YOUR PAJAMAS", "SI A LAS 3 TU NACIMIENTO": "IF AT 3AM YOUR NATIVITY",
           "TIENE UNA FIGURITA DE MÁS…": "HAS ONE FIGURINE TOO MANY…", "NO LA": "DON'T", "CUENTES": "COUNT IT",
           "¿TÚ LAS HABRÍAS CONTADO?": "WOULD YOU HAVE COUNTED?"})
EN.update({"HUECO": "HOLLOW", "¿HUECO?": "HOLLOW?", "DÍA 1": "DAY 1", "DÍA 2": "DAY 2", "DÍA 3": "DAY 3",
           "SI A LAS 3 EL DUENDE": "IF AT 3AM THE ELF", "SE MUEVE SOLO…": "MOVES ON ITS OWN…", "NO PREGUNTES": "DON'T ASK",
           "QUIÉN LO MUEVE": "WHO MOVES IT", "¿TÚ LE HABRÍAS PREGUNTADO?": "WOULD YOU HAVE ASKED?"})
EN.update({"HASTA MAÑANA": "SEE YOU TOMORROW", "TE ARROPAN…": "SOMEONE TUCKS YOU IN…", "CUENTA LAS": "COUNT THE",
           "BUENAS NOCHES": "GOODNIGHTS", "¿TÚ HABRÍAS ABIERTO LOS OJOS?": "WOULD YOU HAVE OPENED YOUR EYES?",
           "Hoy tengo turno\nde noche": "I'm on the\nnight shift", "No pude ir\na arroparte": "I couldn't come\ntuck you in",
           "en el hospital": "at the hospital"})
EN.update({"REYES": "KINGS", "QUERIDOS REYES:": "DEAR THREE KINGS:", "SIN REGALO": "NO GIFT", "SI A LAS 3 LLEGAN": "IF AT 3AM",
           "CUATRO REYES…": "FOUR KINGS ARRIVE…", "NO DEJES": "DON'T LEAVE", "TUS ZAPATOS": "YOUR SHOES", "¿TÚ TE HABRÍAS ASOMADO?": "WOULD YOU HAVE LOOKED?"})
EN.update({"Familia · Año Nuevo": "Family · New Year", "cámara en tu puerta": "camera at your door", "TU CAMA": "YOUR BED",
           "DESDE TU PUERTA": "FROM YOUR DOOR", "SI A LAS 3 LA LLAMADA": "IF AT 3AM THE CALL", "TIENE UN CUADRO DE MÁS…": "HAS ONE SQUARE TOO MANY…",
           "NO TE GIRES": "DON'T TURN", "HACIA LA PUERTA": "TOWARD THE DOOR", "¿TÚ TE HABRÍAS GIRADO?": "WOULD YOU HAVE TURNED AROUND?"})
EN.update({"Abuelo": "Grandpa", "NOCHEBUENA": "CHRISTMAS EVE", "LA PUERTA DE ATRÁS": "THE BACK DOOR", "LA DE ATRÁS": "THE BACK ONE",
           "SI A LAS 3 TE CANTA": "IF AT 3AM SOMEONE WHO'S GONE", "ALGUIEN QUE YA NO ESTÁ…": "SINGS TO YOU…", "NO ABRAS LA": "DON'T OPEN THE",
           "PUERTA DE ATRÁS": "BACK DOOR"})
EN.update({"Mamá · 3:00": "Mom · 3:00", "Mamá · 3:01": "Mom · 3:01", "Mamá · 3:02": "Mom · 3:02", "Tú": "You",
           "Se me cerró la puerta. Ábreme": "I'm locked out. Let me in", "¿Cuál es la clave?": "What's the password?",
           "VILLANCICO": "CAROL", "¿Con quién estás hablando?": "Who are you talking to?", "SI A LAS 3 MAMÁ": "IF AT 3AM MOM",
           "SABE LA CLAVE…": "KNOWS THE PASSWORD…", "PÍDESELA A LA": "ASK THE ONE", "DE ADENTRO": "INSIDE", "¿A CUÁL LE CREES?": "WHICH ONE DO YOU BELIEVE?",
           "¡TOC!": "KNOCK!"})

EN.update({"Familia": "Family", "Tía Rosa": "Aunt Rosa", "Ya llegamos.": "We're home.", "Se durmió en el carro": "He fell asleep in the car",
           "Tía Rosa · Familia": "Aunt Rosa · Family", "SI A LAS 3 DUERME CONTIGO": "IF AT 3AM SOMEONE WHO LEFT", "ALGUIEN QUE SE FUE…": "SLEEPS NEXT TO YOU…",
           "NO LE PREGUNTES": "DON'T ASK", "CÓMO VOLVIÓ": "HOW THEY CAME BACK"})
EN.update({"CUARTO BEBÉ": "NURSERY", "SI A LAS 3 EL MONITOR": "IF AT 3AM THE BABY MONITOR", "CANTA CON LA VOZ": "SINGS WITH THE VOICE",
           "DE QUIEN DUERME…": "OF SOMEONE ASLEEP…", "NO ENTRES": "DON'T GO IN", "TÚ SOLO": "ALONE", "¿TÚ ENTRARÍAS?": "WOULD YOU GO IN?"})
EN.update({"GRRR…": "GRRR…", "en casa de la tía": "at your aunt's", "Me quedé a dormir": "I'm staying the night", "con la tía.": "at your aunt's.",
           "Mañana voy.": "Home tomorrow.", "SI A LAS 3 TU PERRO": "IF AT 3AM YOUR DOG", "LE GRUÑE A MAMÁ…": "GROWLS AT MOM…",
           "CRÉELE": "BELIEVE", "AL PERRO": "THE DOG", "¿TÚ LO CALLARÍAS?": "WOULD YOU HUSH HIM?"})
EN.update({"CUARTEL": "BARRACKS", "¡RIIING!": "RIIING!", "Llamada en curso": "Call in progress", "crac…": "creak…",
           "SI A LAS 3 VUELVE ALGUIEN": "IF AT 3AM SOMEONE COMES HOME", "QUE NO AVISÓ…": "WITHOUT WARNING…", "NO LO DEJES": "DON'T LET HIM",
           "SUBIR A TU CUARTO": "UP TO YOUR ROOM", "¿TÚ LE ABRIRÍAS?": "WOULD YOU OPEN?"})
EN.update({"Tía Rosa": "Aunt Rosa", "ahora": "now", "Ya llegué a mi casa, mijo": "I'm home, sweetie", "Ya llegué a mi casa,": "I'm home,",
           "mijo. Gracias": "sweetie. Thanks", "por todo.": "for everything.", "en su casa": "at home", "clinc…": "clink…",
           "SIN AGUA": "NO WATER", "SI A LAS 3 ALGUIEN SIGUE": "IF AT 3AM SOMEONE IS STILL", "LAVANDO LOS PLATOS…": "WASHING THE DISHES…",
           "NO LE AYUDES": "DON'T HELP", "A SECAR": "DRY THEM", "¿TÚ LE AYUDARÍAS?": "WOULD YOU HELP?"})
EN.update({"Mamá": "Mom", "en casa": "at home", "Duérmete, mi amor.": "Go to sleep, sweetie.", "Paso a las diez.": "I'll come at ten.",
           "MAÑANA · 10:00": "TOMORROW · 10:00", "NO ENTRA": "SHE WON'T COME IN", "SI A LAS 3 VIENEN": "IF AT 3AM SOMEONE",
           "POR TI…": "COMES FOR YOU…", "¿TÚ HABRÍAS SALIDO?": "WOULD YOU GO OUT?"})
EN.update({"ESA NOCHE": "THAT NIGHT", "snif…": "sniff…", "SI A LAS 3 HAY": "IF AT 3AM THERE ARE", "DOS HERMANITAS…": "TWO LITTLE SISTERS…",
           "CUÉNTALES": "COUNT", "LOS DIENTES": "THEIR TEETH", "¿TÚ LE HABRÍAS ABIERTO?": "WOULD YOU HAVE OPENED?"})
EN.update({"AÑO NUEVO": "NEW YEAR'S", "12:00": "12:00", "la, la, la…": "la, la, la…", "SI A LAS 3 TE INVITAN": "IF AT 3AM THEY INVITE YOU",
           "A LA RONDA…": "TO THE RING DANCE…", "NO DES": "DON'T GIVE", "LA MANO": "YOUR HAND"})
EN.update({"ANTES DE DORMIR": "BEFORE BED", "…TARDE": "…LATE", "SI A LAS 3 EL REFLEJO": "IF AT 3AM THE REFLECTION",
           "SALUDA PRIMERO…": "WAVES FIRST…", "NO LE CONTESTES": "DON'T WAVE", "EL SALUDO": "BACK", "¿TÚ LE HABRÍAS CONTESTADO?": "WOULD YOU HAVE WAVED BACK?"})
EN.update({"LA ABUELA SIEMPRE DICE": "GRANDMA ALWAYS SAYS", "NUNCA EN LA MANO": "NEVER HAND TO HAND", "Mamá · Hospital": "Mom · Hospital",
           "La abuela se queda internada. No le abras a nadie.": "Grandma is staying in the hospital. Don't open for anyone.",
           "SI A LAS 3 LA ABUELA": "IF AT 3AM GRANDMA", "TE PIDE LA AGUJA…": "ASKS FOR THE NEEDLE…", "NO SE LA": "DON'T HAND",
           "PASES": "IT OVER", "¿TÚ SE LA HABRÍAS PASADO?": "WOULD YOU HAVE HANDED IT?"})
EN.update({"EN TU CAMA": "IN YOUR BED", "NADA TE TOCA": "NOTHING CAN TOUCH YOU", "NO PARPADEA": "HE DOESN'T BLINK",
           "SI A LAS 3 PAPÁ": "IF AT 3AM DAD", "RONCA Y TE MIRA…": "SNORES AND WATCHES YOU…", "NO TE": "DON'T",
           "LEVANTES": "GET UP", "¿TÚ TE HABRÍAS LEVANTADO?": "WOULD YOU HAVE GOTTEN UP?"})
EN.update({"TU SOMBRA": "YOUR SHADOW", "HACE LO QUE TÚ HACES": "DOES WHAT YOU DO", "PRIMERO ELLA…": "FIRST IT…",
           "…DESPUÉS MAMÁ": "…THEN MOM", "SI A LAS 3 LA SOMBRA": "IF AT 3AM MOM'S SHADOW", "DE MAMÁ SE RÍE…": "STARTS LAUGHING…",
           "NO TE RÍAS": "DON'T LAUGH", "CON ELLA": "WITH IT", "¿TÚ HABRÍAS AGUANTADO?": "COULD YOU HOLD IT IN?"})
EN.update({"CUENTA LA UVA 13…": "COUNTS THE 13TH GRAPE…", "NO TE LA": "DON'T", "COMAS": "EAT IT",
           "¿TÚ LA HABRÍAS PROBADO?": "WOULD YOU HAVE TASTED IT?", "MEDIANOCHE": "MIDNIGHT", "12 UVAS": "12 GRAPES",
           "LA 13 ES PARA LOS MUERTOS": "THE 13TH IS FOR THE DEAD"})
EN.update({"SI A LAS 3 UN REFLEJO": "IF AT 3AM A REFLECTION", "TE PIDE SILENCIO…": "TELLS YOU TO BE QUIET…", "GRITA": "SCREAM",
           "¿TÚ HABRÍAS GRITADO?": "WOULD YOU HAVE SCREAMED?", "AQUÍ NADIE GRITA": "NOBODY SCREAMS HERE",
           "en la fiesta": "at the party", "¿Ya se fue la niñera?": "Did the babysitter leave?",
           "Nos dijo que se iba": "She told us she'd leave", "a las 11.": "at 11."})
EN.update({"NO SOY YO": "IT'S NOT ME", "SIN TOMAR AIRE": "WITHOUT A BREATH", "SI A LAS 3 EL ESPEJO": "IF AT 3AM THE MIRROR",
           "TE ESCRIBE…": "WRITES TO YOU…", "NO LO": "DON'T", "LIMPIES": "WIPE IT", "¿TÚ LO HABRÍAS LIMPIADO?": "WOULD YOU HAVE WIPED IT?"})
EN.update({"UNO…": "ONE…", "DOS…": "TWO…", "TRES…": "THREE…", "SIETE…": "SEVEN…", "OCHO…": "EIGHT…", "NUEVE…": "NINE…", "DIEZ": "TEN",
           "HASTA DIEZ": "UP TO TEN", "TÚ, BAJO LA CAMA": "YOU: UNDER THE BED", "SI A LAS 3 MAMÁ": "IF AT 3AM MOM",
           "CUENTA HASTA DIEZ…": "COUNTS TO TEN…", "NO TE": "DON'T", "ESCONDAS": "HIDE", "¿TÚ TE HABRÍAS ESCONDIDO?": "WOULD YOU HAVE HIDDEN?"})
