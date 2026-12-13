# Si oyes esto a las 3AM — 48: "La videollamada de Año Nuevo"
# Tu familia hace una videollamada a medianoche y nadie la cuelga. Eran cuatro cuadros: mamá, papá, la abuela y tú (pista).
# A las tres te despierta la luz del celular: todos duermen… pero ahora hay cinco cuadros.
# El quinto muestra tu cama, desde la puerta de tu cuarto. Mamá abre los ojos en su cuadro y lo ve: "No te gires".
# Giro: en el quinto cuadro, una mano gris baja hacia tu nuca.
# En una frase: algo se unió a la videollamada familiar y te está grabando desde la puerta de tu cuarto.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "SOMOS 4\n*HAY 5 CUADROS*"
VOCES = {"MAMA": ("ef_dora", 0.92, -1)}
EDGE_VOCES = {"MAMA": "es-US-PalomaNeural"}
RADIOS = {"MAMA"}                          # su voz llega por la videollamada
ETIQUETAS = {"MAMA": "MAMÁ"}
ESCENAS = [
    ("llamada", "Tu familia dejó abierta la videollamada de Año Nuevo."),
    ("brindis", "A medianoche eran cuatro cuadros. Mamá, papá, la abuela y tú."),
    ("tres",    "A las tres, te despierta la luz del celular. Siguen conectados."),
    ("cinco",   "Todos duermen… {pausa} pero ahora hay cinco cuadros."),
    ("cama",    "El quinto muestra tu cama. {pausa} Desde la puerta de tu cuarto."),
    ("mama",    "Mamá abre los ojos y lo ve. [MAMA] No te gires."),
    ("mano",    "En el quinto cuadro… {lento} una mano baja hacia tu nuca."),
    ("final",   "Si a las tres la llamada tiene un cuadro de más… no te gires hacia la puerta. ¿Tú te habrías girado?"),
]
