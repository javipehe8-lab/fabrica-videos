# Si oyes esto a las 3AM — 40: "El cuento de mamá"
# Mamá trabaja de noche y le lee un cuento a tu hermanita por videollamada (en la tablet, sobre su cama).
# A las tres la sigues oyendo leer a través de la pared. Le escribes: "Colgué a las diez. ¿Con quién está?".
# Pista: el cuento que lee ahora habla de "su hermano", que se despierta a las tres… y se levanta… y cruza el pasillo:
# lo que tú estás haciendo. Te asomas: la tablet dice "Llamada finalizada · 22:00", pero mamá sigue en la pantalla.
# Deja de leerle a tu hermanita y te mira a ti. Giro: "Y entró… a escuchar el final." y la puerta se cierra detrás.
# En una frase: algo con la cara de mamá sigue "leyendo" en la tablet, y el cuento que lee eres tú.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "MAMÁ COLGÓ\n*A LAS 10*"
VOCES = {"COSA": ("ef_dora", 0.9, -1)}
EDGE_VOCES = {"COSA": "es-US-PalomaNeural"}
MONSTRUOS = {"COSA"}                      # la voz de mamá… que no es mamá
ETIQUETAS = {"COSA": "¿MAMÁ?"}
ESCENAS = [
    ("cuento",   "Mamá le lee un cuento a tu hermanita por videollamada… a las tres."),
    ("pared",    "La oyes tras la pared… muy despacio."),
    ("mensaje",  "Le escribes. {pausa} Mamá: colgué a las diez… ¿con quién está?"),
    ("hermano",  "[COSA] Y su hermano… se despertó a las tres."),
    ("pasillo",  "Te levantas. {susurro} Y la voz lee… que te levantas."),
    ("asoma",    "La tablet dice: llamada finalizada… pero mamá sigue ahí."),
    ("mira",     "Deja de leerle a ella… {lento} y te mira a ti."),
    ("voz",      "[COSA] Y entró… a escuchar el final."),
    ("final",    "Si a las tres oyes a mamá leer un cuento… no entres a escuchar el final."),
]
