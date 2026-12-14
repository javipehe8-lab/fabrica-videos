# Si oyes esto a las 3AM — 49: "El villancico del abuelo"
# Tu abuelo murió en marzo. Cada Nochebuena entraba por la puerta de atrás, con su gorro de Santa, cantando su villancico (pista).
# A las tres te llega una nota de voz de su número: es su voz, cantándolo. Tu mamá lo oye a tu lado y llora.
# La canción se corta y susurra: "Ya llegué. Ábreme la de atrás". Mamá deja de llorar: mira la puerta de atrás.
# Giro: la puerta se abre sola… y asoma su gorro de Santa: lo que entra tiene que agacharse. Es demasiado alto para ser él.
# En una frase: algo que sabe cómo entraba el abuelo en Nochebuena usa su voz para que le abras la puerta de atrás.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "EL ABUELO\n*MURIÓ EN MARZO*"
VOCES = {"ABUELO": ("em_santa", 0.88, -3)}
EDGE_VOCES = {"ABUELO": "es-AR-TomasNeural"}
RADIOS = {"ABUELO"}                        # su voz llega en la nota de voz
MONSTRUOS = {"ABUELO"}                     # …con un eco que no es de él
ETIQUETAS = {"ABUELO": "¿EL ABUELO?"}
ESCENAS = [
    ("nota",     "Tu abuelo murió en marzo. A las tres, te manda una nota de voz."),
    ("recuerdo", "Cada Nochebuena entraba por la puerta de atrás, cantando su villancico."),
    ("canta",    "Le das play… {pausa} Es su voz. Cantándolo."),
    ("mama",     "Tu mamá lo oye a tu lado. Llora."),
    ("susurro",  "La canción se corta… [ABUELO] Ya llegué. Ábreme la de atrás."),
    ("mira",     "Tu mamá deja de llorar. Está mirando la puerta de atrás."),
    ("puerta",   "Se abre sola… {lento} y asoma su gorro. Tiene que agacharse para entrar."),
    ("final",    "Si a las tres te canta alguien que ya no está… no abras la puerta de atrás. ¿Tú le habrías abierto?"),
]
