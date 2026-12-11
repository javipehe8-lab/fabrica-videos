# Si oyes esto a las 3AM — 45: "Las buenas noches"
# Tu mamá te arropa cada noche y dice "hasta mañana" tres veces. Siempre tres (pista).
# A las tres alguien te arropa en la oscuridad y dice "hasta mañana"… cuatro veces. Cierras los ojos y no te mueves.
# Te vibra el celular: es mamá. "Hoy tengo turno de noche. No pude ir a arroparte."
# Giro: lo que te arropa no se ha ido… y sigue subiendo la manta, hasta tu cara.
# En una frase: algo que se hace pasar por tu mamá te arropa a las tres, pero no sabe que ella siempre lo dice tres veces.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "MAMÁ TE ARROPA\n*MAMÁ NO ESTÁ*"
VOCES = {"MAMA": ("ef_dora", 0.92, -1)}
EDGE_VOCES = {"MAMA": "es-US-PalomaNeural"}
MONSTRUOS = {"MAMA"}                      # suena como mamá… con un eco que no es de ella
ETIQUETAS = {"MAMA": "¿MAMÁ?"}
ESCENAS = [
    ("arropa",  "Tu mamá te arropa cada noche y te dice hasta mañana… tres veces."),
    ("siempre", "Siempre tres. Ni una más."),
    ("noche",   "A las tres, alguien te arropa en la oscuridad."),
    ("cuenta",  "[MAMA] Hasta mañana. Hasta mañana. Hasta mañana… Hasta mañana."),
    ("cuatro",  "Cuatro. {pausa} No abres los ojos."),
    ("movil",   "Te escribe mamá: Hoy tengo turno de noche. No pude arroparte."),
    ("manta",   "Lo que te arropa no se ha ido… {lento} y sigue subiendo la manta… hasta tu cara."),
    ("final",   "Si a las tres te arropan… cuenta las buenas noches. ¿Tú habrías abierto los ojos?"),
]
