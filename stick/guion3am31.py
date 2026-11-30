# Si oyes esto a las 3AM — 31: "El filtro de la videollamada"
# A las tres, en videollamada con tu amigo, te pones un filtro de orejas de gato. Detrás de ti, el armario entreabierto.
# Pista: desde el primer fotograma, en la rendija negra del armario parpadean un instante unas orejas de gato del filtro.
# El filtro pone otras orejas (y bigotes) en la oscuridad del armario: ha detectado una segunda cara. Tu amigo deja de reír,
# se acerca a su pantalla y susurra: "No te gires. Está parpadeando". Bajo las orejas, dos ojos se cierran y se abren.
# Giro: la llamada se corta y la pantalla negra hace de espejo: la cara pálida ya está pegada a tu hombro.
# En una frase: el filtro vio una cara que tú no veías, y mientras no te giraste… se acercó.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
VOCES = {"AMIGO": ("em_alex", 1.0, 1)}
EDGE_VOCES = {"AMIGO": "es-AR-TomasNeural"}
RADIOS = {"AMIGO"}                        # su voz llega por la videollamada
ETIQUETAS = {"AMIGO": "TU AMIGO"}
ESCENAS = [
    ("llamada",  "Son las tres. En videollamada con tu amigo, te pones orejas de gato."),
    ("risa",     "El filtro sigue tu cara. Tu amigo se ríe."),
    ("armario",  "Detrás de ti, la puerta del armario está entreabierta. Todo negro."),
    ("otras",    "Entonces el filtro pone otras orejas… dentro del armario."),
    ("calla",    "Tu amigo deja de reír. Se acerca a su pantalla."),
    ("susurra",  "[AMIGO] No te gires. Está parpadeando."),
    ("parpadea", "Bajo las orejas, en lo negro… dos ojos se cierran. Y se abren."),
    ("negro",    "La llamada se corta. Y en la pantalla negra… ya no estás solo."),
    ("final",    "Si a las tres el filtro ve dos caras… no te gires."),
]
