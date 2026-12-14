"""Genera la narración por escena (Kokoro offline) -> voz/NN.wav (48 kHz) + tiempos.json

Diálogos: dentro del texto de una escena, [LEO], [NORA], [DOCTOR], [CARMEN], [CORONEL], [SOLDADO], [SONRIENTE]
(cualquier otro nombre usa la voz OTRO) cambian de voz hasta el siguiente marcador o [NARRADOR].
Ej.: "Leo la buscó en el bosque. [SONRIENTE] Leo… te puedo ver." Usar de forma PUNTUAL (1-3 frases por episodio).
"""
import json, os, re, sys, importlib.util
import numpy as np, onnxruntime as ort
from scipy.io import wavfile
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
TTS = os.path.join(HERE, "..", "tts")
spec = importlib.util.spec_from_file_location("narrar", os.path.join(TTS, "narrar.py"))
nar = importlib.util.module_from_spec(spec); spec.loader.exec_module(nar)
sys.path.insert(0, HERE)
EN = os.environ.get('IDIOMA') == 'en'
_G = __import__('guion' + os.environ.get('EP', '') + ('_en' if EN else '')); ESCENAS = _G.ESCENAS
if EN: os.environ.setdefault('TTS_LANG', 'en-us')

# (voz kokoro, velocidad, tono en semitonos). Cada personaje con voz DISTINTA del narrador.
# En español Kokoro solo tiene 3 voces (em_alex, em_santa, ef_dora): se diferencian con tono y efectos.
if EN:
    REPARTO = {"NARRADOR": ("am_onyx", 1.08, 0), "LEO": ("am_puck", 1.12, 1), "NORA": ("af_bella", 1.1, 1),
               "DOCTOR": ("bm_george", 1.0, 0), "CARMEN": ("bf_emma", 0.92, -2), "CORONEL": ("am_fenrir", 1.0, -1),
               "SOLDADO": ("am_adam", 1.1, 0), "SONRIENTE": ("am_fenrir", 0.9, 0), "OTRO": ("am_eric", 1.05, 0)}
else:
    REPARTO = {"NARRADOR": ("em_alex", 1.15, 0), "LEO": ("em_santa", 1.18, 4), "NORA": ("ef_dora", 1.12, 1),
               "DOCTOR": ("em_santa", 1.05, 0), "CARMEN": ("ef_dora", 0.95, -3), "CORONEL": ("em_santa", 1.0, -2),
               "SOLDADO": ("em_santa", 1.12, 1), "SONRIENTE": ("em_santa", 0.95, 0), "OTRO": ("em_santa", 1.1, 2)}
# Voz mexicana de Piper (tts/piper_mx, descargada de la release "voces" del repo) para las voces masculinas.
# Se activa con VOZ_ES=mx. Nora y Carmen siguen con ef_dora (Piper es_MX no tiene voz de mujer).
PIPER_MX = os.path.join(TTS, "piper_mx", "es_MX-claude-high.onnx")
if not EN and os.environ.get("VOZ_ES") == "mx" and os.path.exists(PIPER_MX):
    REPARTO.update({"NARRADOR": ("piper", 1.12, 0), "LEO": ("piper", 1.15, 3), "DOCTOR": ("piper", 1.0, -1),
                    "CORONEL": ("piper", 1.0, -2), "SOLDADO": ("piper", 1.1, 1), "SONRIENTE": ("piper", 0.95, 0),
                    "OTRO": ("piper", 1.05, 2)})
# El guion puede añadir personajes propios: VOCES = {"MAMA": ("ef_dora", 1.05, 0)}; MONSTRUOS = {"FALSA"} -> voz con efecto de monstruo
REPARTO.update(getattr(_G, "VOCES", {}))
MONSTRUOS = {"SONRIENTE"} | set(getattr(_G, "MONSTRUOS", ()))
RADIOS = set(getattr(_G, "RADIOS", ()))   # RADIOS = {"LOCUTOR"} -> voz como por el altavoz de una radio vieja
if os.environ.get("VOZ"):
    REPARTO["NARRADOR"] = (os.environ["VOZ"], float(os.environ.get("VELOCIDAD", REPARTO["NARRADOR"][1])), 0)

def tono(w, semis):
    """cambia el tono (y el ritmo) remuestreando: semis < 0 = más grave y lento"""
    if not semis: return w
    f = 2 ** (semis / 12); up, down = 100, int(round(100 * f))
    return resample_poly(w, up, down).astype(np.float32)

def monstruo(w):
    """voz del Sonriente: grave, con eco y un susurro por debajo"""
    w = tono(w, -5)
    out = np.copy(w)
    for d, g in ((int(24000 * 0.09), 0.45), (int(24000 * 0.19), 0.25)):
        out[d:] += w[:-d] * g
    rng = np.random.default_rng(1)
    env = np.convolve(np.abs(w), np.ones(400) / 400, mode="same")
    out += rng.normal(0, 1, len(w)).astype(np.float32) * env * 0.35
    return out / (np.abs(out).max() + 1e-9) * 0.9

def radio(w):
    """altavoz viejo: banda estrecha, algo saturada y con un siseo de fondo"""
    from scipy.signal import butter, sosfilt
    w = sosfilt(butter(4, [380, 3000], "bandpass", fs=24000, output="sos"), w)
    w = np.tanh(w / (np.abs(w).max() + 1e-9) * 2.2)
    w = w + np.random.default_rng(3).normal(0, 1, len(w)) * 0.025
    return (w / (np.abs(w).max() + 1e-9) * 0.85).astype(np.float32)

def piper(texto, vel):
    import subprocess, tempfile
    from scipy.io import wavfile as wf
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        subprocess.run([os.path.join(TTS, "piper", "piper"), "-m", PIPER_MX, "--length_scale", str(round(1 / vel, 3)),
                        "--noise_scale", "0.6", "--noise_w", "0.7", "-f", tmp.name, "-q"],
                       input=texto.encode(), check=True, capture_output=True)
        sr, w = wf.read(tmp.name)
    w = w.astype(np.float32) / 32768
    return resample_poly(w, 160, 147).astype(np.float32) * 0.9   # 22050 -> 24000

# Voces neuronales gratis de Microsoft (paquete edge-tts). Se usan solas si el paquete está instalado y
# speech.platform.bing.com responde (hay que permitir ese dominio en la red del entorno). Si algo falla,
# el episodio ENTERO se hace con Kokoro (nunca mezcladas). VOZ_ES=kokoro las desactiva.
EDGE = {"em_alex": "es-MX-JorgeNeural", "em_santa": "es-CO-GonzaloNeural", "ef_dora": "es-MX-DaliaNeural"}
EDGE_NARRADOR = os.environ.get("EDGE_NARRADOR", "es-MX-JorgeNeural")  # 28/11: ~75 % de la audiencia es de Latinoamérica

LATINA = {"es-ES-AlvaroNeural": "es-MX-JorgeNeural", "es-ES-ElviraNeural": "es-MX-DaliaNeural", "es-ES-XimenaNeural": "es-MX-DaliaNeural"}

def edge(texto, vel, voz, hz=0):
    # 29/11/2026, Javi: TODAS las voces latinas. Una voz de España se cambia sola por su equivalente latina.
    if voz.startswith("es-ES"):
        voz = LATINA.get(voz, "es-MX-JorgeNeural")
    import asyncio, subprocess, tempfile, certifi
    ca = os.path.expanduser("~/.ccr/ca-bundle.crt")      # proxy de la nube: certificado propio
    if os.path.exists(ca): certifi.where = lambda: ca
    import edge_tts
    pct = int(round((vel / 1.15 - 1) * 100)) - 12  # Edge habla más rápido que Kokoro: -12 % deja el ritmo parecido
    with tempfile.NamedTemporaryFile(suffix=".mp3") as mp3:
        asyncio.run(asyncio.wait_for(edge_tts.Communicate(texto, voz, rate=f"{pct:+d}%", pitch=f"{int(hz):+d}Hz").save(mp3.name), 25))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3.name, "-f", "f32le", "-ac", "1", "-ar", "24000", "-"],
                             check=True, capture_output=True).stdout
    w = np.frombuffer(raw, np.float32).copy()
    if len(w) < 2400: raise RuntimeError("audio vacío")
    return w / (np.abs(w).max() + 1e-9) * 0.9

def usar_edge():
    if EN or os.environ.get("VOZ_ES", "edge") not in ("edge", ""): return False
    try:
        edge("Prueba.", 1.15, EDGE_NARRADOR); return True
    except Exception as e:
        print("Voz Edge no disponible, uso Kokoro:", type(e).__name__, str(e)[:120], flush=True); return False

MARCAS = ("lento", "rapido", "grave", "pausa", "susurro")

def trozos(texto):
    """[(hablante, frase limpia, marcas)]. Marcas de ritmo opcionales delante de una frase: {lento} {rapido} {grave} {susurro} {pausa}
    (se quitan del texto y de los subtítulos)."""
    res, quien = [], "NARRADOR"
    for parte in re.split(r"(\[[A-ZÁÉÍÓÚÑÝ]+\])", texto):
        m = re.fullmatch(r"\[(\w+)\]", parte.strip())
        if m: quien = m.group(1); continue
        for s in nar.split_sentences(parte):
            mk = set(re.findall(r"\{(\w+)\}", s)) & set(MARCAS)
            s = re.sub(r"\s*\{\w+\}\s*", " ", s).strip()
            if s: res.append((quien, s, mk))
    return res

def ritmo(st, quien, mk, k, n):
    """Ritmo frase a frase (solo narrador con Edge): suspense lento y grave, frases cortas con pausa, golpes rápidos.
    Devuelve (factor de velocidad, Hz de tono, pausa después en s)."""
    f, hz, pausa = 1.0, -2, 0.16
    pal = len(st.split())
    if st.endswith("…") or st.endswith("..."): f, hz, pausa = 0.86, -5, 0.5
    elif st.endswith("!"): f, hz, pausa = 1.06, 1, 0.22
    elif st.endswith("?"): f, hz, pausa = 0.97, 0, 0.3
    if pal <= 4: f *= 0.9; pausa = max(pausa, 0.38)
    if k == n - 1: pausa = 0.0
    if "lento" in mk: f *= 0.85; hz -= 2
    if "rapido" in mk: f *= 1.1; pausa = min(pausa, 0.12)
    if "grave" in mk: hz -= 6
    if "susurro" in mk: f *= 0.88; hz -= 4
    if "pausa" in mk: pausa += 0.6
    return f, hz, pausa

def main(out):
    os.makedirs(out, exist_ok=True)
    sess = ort.InferenceSession(os.path.join(TTS, "kokoro.onnx"), providers=["CPUExecutionProvider"])
    bank = np.load(os.path.join(TTS, "voices.bin"))
    info = []
    con_edge = usar_edge()
    print("Voz:", "Edge (Microsoft)" if con_edge else "Kokoro", flush=True)
    for i, (_, texto) in enumerate(ESCENAS):
        parts = []
        tz = trozos(texto)
        for quien, s, mk in tz:
            vname, vel, semis = REPARTO.get(quien, REPARTO["OTRO"])
            hz, pausa = 0, None
            # prosodia: exclamaciones más rápidas, suspense más lento, pequeña variación natural
            st = s.strip()
            if st.endswith("!"): vel *= 1.07
            elif st.endswith("…") or st.endswith("..."): vel *= 0.9
            elif st.endswith("?"): vel *= 1.03
            if len(st.split()) <= 3 and quien == "NARRADOR": vel *= 0.94
            vel *= 1 + 0.03 * np.sin(len(parts) * 2.3)
            if con_edge and quien == "NARRADOR" and getattr(_G, "RITMO", True):
                vel = REPARTO[quien][1]          # el ritmo sustituye a la prosodia genérica de arriba
                f, hz, pausa = ritmo(st, quien, mk, len(parts), len(tz)); vel *= f
            if quien == "NARRADOR":
                vel *= getattr(_G, "VEL_NARRADOR", 1.0)            # el guion puede acelerar al narrador (p. ej. 1.15)
                if pausa is not None: pausa *= 1 / getattr(_G, "VEL_NARRADOR", 1.0)
            if con_edge and vname in EDGE:
                ev = getattr(_G, "EDGE_VOCES", {}).get(quien)     # el guion puede elegir voz de Edge por personaje
                w = edge(s, vel, ev or (getattr(_G, "EDGE_NARRADOR", EDGE_NARRADOR) if quien == "NARRADOR" else EDGE[vname]), hz)
            elif vname == "piper":
                w = piper(s, vel)
            else:
                ph = nar.phonemize(s)
                ids = [nar.VOCAB[c] for c in ph if c in nar.VOCAB][:508]
                w = sess.run(None, {"tokens": np.array([[0, *ids, 0]], np.int64), "style": bank[vname][len(ids)],
                                    "speed": np.array([vel], np.float32)})[0].astype(np.float32)
            nz = np.where(np.abs(w) > 0.01)[0]
            if len(nz): w = w[max(0, nz[0] - 600): nz[-1] + 1200]
            w = monstruo(tono(w, semis + 5)) if quien in MONSTRUOS and quien != "SONRIENTE" else (monstruo(w) if quien == "SONRIENTE" else tono(w, semis))
            if quien in RADIOS: w = radio(w)
            parts.append({"text": s, "wav": w, "quien": quien, "pausa": pausa})
        sub, t, chunks = [], 0.0, []
        for k, p in enumerate(parts):
            d = len(p["wav"]) / 24000
            sub.append({"text": p["text"], "start": round(t, 3), "end": round(t + d, 3), "quien": p["quien"]})
            chunks.append(p["wav"]); t += d
            if k < len(parts) - 1:
                gap = 0.28 if parts[k + 1]["quien"] != p["quien"] else 0.14
                if p["pausa"] is not None: gap = max(gap, p["pausa"])
                chunks.append(np.zeros(int(24000 * gap), np.float32)); t += gap
        wav = np.concatenate(chunks)
        wav48 = resample_poly(wav, 2, 1).astype(np.float32)
        wavfile.write(os.path.join(out, f"{i:02d}.wav"), 48000, wav48)
        info.append({"dur": round(len(wav) / 24000, 3), "frases": sub})
        print(i, round(len(wav) / 24000, 2), "s", flush=True)
    json.dump(info, open(os.path.join(out, "tiempos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1])
