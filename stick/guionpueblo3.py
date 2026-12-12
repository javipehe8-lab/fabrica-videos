# EN ESTE PUEBLO… — 3: "Las campanas de las 3:07". Formato: ver pueblo.md (estilo BLOKITOS, sin música, narrador rápido)
# Las campanas de la iglesia suenan solas a las 3:07. Tres reglas que escalan:
#   1) a esa hora todos apagan la luz y se tapan los oídos (la iglesia lleva años cerrada y la campana no tiene cuerda);
#   2) siempre son tres campanadas: si oyes una cuarta, no la cuentes (la cuarta no suena en la iglesia: suena en la calle, cada vez más cerca);
#   3) quien la cuenta en voz alta amanece desaparecido, y en la torre aparece una campana más (ya van 41).
# Giro: anoche contaste "una, dos, tres"… y junto a tu cama alguien susurró "cuatro". Las campanas no dan la hora: cuentan a los que
# quedan. Por la mañana, en la torre cuelga una campana nueva con tus colores.
# Datos (pueblo.md, 11/12/2026): 55-60 s, 3 reglas (la primera antes del segundo 6), fotograma 0 = un vecino en primer plano
# (cara >= 40 % de la altura) mirando a cámara, rótulo de 2 líneas y SIN chat.
TITULO = ""
PARTE = None
MUSICA = "ninguna"          # la música de la Biblioteca de audio la añade la tarea de subida (pueblo.md, "Cambio de Javi")
VEL_NARRADOR = 1.18          # narrador más rápido
# Estilo visual BLOKITOS (juego de bloques inventado): sin filtro PS2, como los episodios 1 y 2 (pueblo.md, Técnica)
VOCES = {"VOZ": ("em_santa", 0.9, -2)}
EDGE_VOCES = {"VOZ": "es-CO-GonzaloNeural"}
MONSTRUOS = {"VOZ"}
ETIQUETAS = {"VOZ": "???"}
ESCENAS = [
    ("arranque", "En este pueblo, las campanas suenan solas a las tres y siete. Y nadie las cuenta."),
    ("uno",      "Uno. A esa hora, todo el pueblo apaga la luz y se tapa los oídos. Nadie se asoma."),
    ("torre",    "La iglesia lleva años cerrada. {lento} Y la campana… no tiene cuerda."),
    ("dos",      "Dos. Siempre son tres campanadas. Si oyes una cuarta… no la cuentes."),
    ("cuarta",   "La cuarta no suena en la iglesia. Suena en la calle… cada noche más cerca."),
    ("tres",     "Tres. Quien la cuenta en voz alta, amanece desaparecido. Su casa, vacía."),
    ("campanas", "Y en la torre aparece una campana nueva, del color de su ropa. Ya van cuarenta y una."),
    ("noche",    "Anoche no podías dormir. Tres y siete. Una. Dos. Tres."),
    ("giro",     "{susurro} Entonces, junto a tu cama, alguien contó por ti. [VOZ] Cuatro."),
    ("razon",    "Las campanas no dan la hora. {pausa} Cuentan a los que quedan."),
    ("tucampana", "Por la mañana, en la torre colgaba una campana nueva… {lento} con tus colores."),
    ("final",    "¿Te quedarías a vivir aquí? Comenta."),
]
