# Si oyes esto a las 3AM — 39: "El rastreador de la mochila"
# Tu hermanito duerme en la cama de al lado. A las tres, la app del rastreador que le pusiste a su mochila marca: CEMENTERIO.
# Pero su mochila cuelga de tu puerta: el bolsillo del rastreador está abierto, vacío… y lleno de tierra (pista).
# En el mapa, el rastreador sale del cementerio y camina por las calles. Cruza tu calle. Entra en tu casa.
# Tu celular: "Un rastreador desconocido viaja contigo". Le das a "reproducir sonido": pita debajo de tu cama.
# Una manita gris, llena de tierra, empuja el rastreador hacia ti. Giro: con la voz de tu hermanito (que sigue dormido
# delante de ti): "Te toca. Ahora búscame tú".
# En una frase: algo del cementerio se quedó con el rastreador de tu hermanito, lo trajo hasta tu cuarto y quiere jugar.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "TU HERMANITO\n*¿CEMENTERIO?*"
VOCES = {"COSA": ("ef_dora", 0.92, 4)}
EDGE_VOCES = {"COSA": "es-US-PalomaNeural"}
MONSTRUOS = {"COSA"}                      # una vocecita… que no es la de tu hermanito
ETIQUETAS = {"COSA": "¿TU HERMANITO?"}
ESCENAS = [
    ("app",      "Tu hermanito duerme. Pero el rastreador de su mochila… marca el cementerio."),
    ("mochila",  "Su mochila cuelga de tu puerta. Abierta… y llena de tierra."),
    ("camina",   "En el mapa, el rastreador sale del cementerio… y camina."),
    ("casa",     "Cruza tu calle. {pausa} Y entra en tu casa."),
    ("alerta",   "Tu celular vibra: un rastreador desconocido… viaja contigo."),
    ("sonar",    "Le das a reproducir sonido. {susurro} Pita… debajo de tu cama."),
    ("mano",     "Una manita gris, llena de tierra… te lo devuelve."),
    ("voz",      "[COSA] Te toca. Ahora búscame tú."),
    ("final",    "Si a las tres algo viaja contigo… no lo busques debajo de la cama."),
]
