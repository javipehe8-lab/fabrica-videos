# Si oyes esto a las 3AM — 41: "El Santa del timbre"
# Nochebuena. A las tres la cámara del timbre te avisa: un Papá Noel en tu puerta, quieto, saludando al objetivo.
# Sonríes: papá se disfrazó en la cena para tu hermanito (pista: la foto de la cena, con tu hermanito en sus rodillas).
# Le escribes; contesta: "Me dormí a las 12. Mi traje está aquí". Te asomas: papá duerme y el traje sigue en la silla.
# Vuelves a la cámara: el porche está vacío. Abajo, la puerta se abre: tu hermanito, que lo esperaba, le abre.
# Giro: Papá Noel ya está dentro, mira hacia arriba de la escalera: "¿Quién más… está despierto?".
# En una frase: algo vestido de Papá Noel toca a las tres; no es papá, y tu hermanito, que sí cree, le abre.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "ESE PAPÁ NOEL\n*NO ES PAPÁ*"
VOCES = {"SANTA": ("em_santa", 0.85, -3), "HERMANITO": ("ef_dora", 1.0, 4)}
EDGE_VOCES = {"SANTA": "es-CO-GonzaloNeural", "HERMANITO": "es-US-PalomaNeural"}
MONSTRUOS = {"SANTA"}                     # la voz de "Papá Noel": grave, con eco
ETIQUETAS = {"SANTA": "¿PAPÁ NOEL?", "HERMANITO": "TU HERMANITO"}
ESCENAS = [
    ("timbre",   "Papá Noel toca tu timbre en Nochebuena… a las tres."),
    ("saluda",   "No se mueve. Solo saluda… a la cámara."),
    ("foto",     "Papá se disfrazó en la cena… para tu hermanito."),
    ("mensaje",  "Le escribes. Papá: me dormí a las doce. Mi traje está aquí."),
    ("traje",    "Te asomas. Papá duerme… {lento} y el traje sigue en la silla."),
    ("vacio",    "Vuelves a la cámara. {susurro} El porche… está vacío."),
    ("abre",     "Abajo, la puerta se abre. [HERMANITO] ¡Pasa, Papá Noel!"),
    ("mira",     "Y Papá Noel mira hacia arriba. [SANTA] ¿Quién más… está despierto?"),
    ("final",    "Si a las tres Papá Noel toca tu timbre… no le abras. ¿Tú le habrías abierto?"),
]
