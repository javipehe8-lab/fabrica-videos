# Si oyes esto a las 3AM — 75: "Mamá cuenta hasta diez" (historia 89 del banco)
# Mamá duerme abrazada a ti. A las tres, desde el armario, su voz empieza a contar como cuando juegan a las escondidas.
# Pista: cuando juegan, mamá cuenta hasta diez… y tú SIEMPRE te escondes debajo de la cama. La sacudes y no despierta;
# la voz sigue ("siete… ocho…"). Te sueltas de sus brazos y te metes bajo la cama, como siempre. "Nueve… diez". El armario
# se abre y está vacío. Giro: justo a tu lado, bajo la cama, la copia de mamá susurra "te encontré": sabía dónde te
# escondes. En una frase: contó para que te escondieras… y ya te esperaba en tu escondite de siempre.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "MAMÁ DUERME\n*MAMÁ CUENTA*"
VOCES = {"COSA": ("ef_dora", 0.85, -3)}
EDGE_VOCES = {"COSA": "es-US-PalomaNeural"}
MONSTRUOS = {"COSA"}                      # la voz de mamá… con un eco que no es de ella
ETIQUETAS = {"COSA": "¿MAMÁ?"}
ESCENAS = [
    ("dos",    "Mamá duerme abrazada a ti… y en el armario, su voz cuenta."),
    ("cuenta", "Uno, dos, tres… como cuando juegan a las escondidas."),
    ("juego",  "Mamá siempre cuenta hasta diez. Y tú siempre te escondes bajo la cama."),
    ("sacude", "La sacudes. No despierta. [COSA] Siete… ocho…"),
    ("bajo",   "Te sueltas de sus brazos… y te metes bajo la cama, como siempre."),
    ("diez",   "Nueve… diez. {pausa} El armario se abre. Vacío."),
    ("giro",   "Y justo a tu lado, bajo la cama… [COSA] Te encontré."),
    ("final",  "Si a las tres mamá cuenta hasta diez… no te escondas. ¿Tú te habrías escondido?"),
]
