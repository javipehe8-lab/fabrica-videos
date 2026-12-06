# SERVIDOR VACÍO (formato "juego de bloques", piloto) — 1: "Servidor vacío". Formato y LÍMITES: ver bloques.md
# Juego inventado: BLOKITOS (diseño 100 % propio). A las 3AM entra a tu servidor privado un jugador sin cara.
# No se mueve: solo te mira. Le escribes "¿quién eres?" y te contesta con tu nombre real (que nunca pusiste en el juego).
# Sales y vuelves a entrar: está más cerca. Giro del juego a la vida real: "Bonito cuarto" y la luz de tu cámara se enciende.
# Su cara cuadrada deja de estar vacía: es la tuya, en vivo, desde tu cámara. Regla: si alguien entra a tu servidor vacío… no le escribas.
TITULO = ""          # Javi 6/12: sin rótulo arriba a la izquierda
PARTE = None
MUSICA = "phonk"
ROTULO0 = "ENTRÓ ALGUIEN\n*SIN CARA*"
VOCES = {"INTRUSO": ("em_santa", 0.92, -12)}
EDGE_VOCES = {"INTRUSO": "es-CO-GonzaloNeural"}
MONSTRUOS = {"INTRUSO"}
ETIQUETAS = {"INTRUSO": "0000000"}
ESCENAS = [
    ("servidor", "Entras a tu servidor a las tres… y hay alguien que no invitaste."),
    ("entra",    "Solo tú tienes la clave. Pero el chat dice: se unió alguien."),
    ("sincara",  "No tiene cara. No se mueve. Solo te mira…"),
    ("escribes", "Le escribes: ¿quién eres? {pausa} Te contesta con tu nombre real."),
    ("cerca",    "Nunca lo pusiste en el juego. Sales, entras… y está más cerca."),
    ("camara",   "[INTRUSO] Bonito cuarto. [NARRADOR] Tu cámara… se encendió."),
    ("cara",     "{susurro} Ahora sí tiene cara. Es la tuya… en vivo."),
    ("final",    "Si alguien entra a tu servidor vacío… no le escribas."),
]
