# Si oyes esto a las 3AM — 30: "La ubicación compartida"
# A las tres tu novia te escribe: "¿Qué haces en mi portal?". Estás en tu cama. Abres el mapa de ubicación compartida:
# tu punto, con tu foto, está en su calle y avanza hacia su puerta. La llamas para avisarla; no contesta. Solo escribe:
# "Ya te veo por la mirilla. ¿Por qué sonríes así?" (y por la mirilla se ve a alguien con tu cara y una sonrisa enorme).
# Pista: en el primer plano del cuarto, en el espejo del armario la cama sale VACÍA aunque tú estás tumbado en ella.
# Giro: miras el espejo y tu cama, reflejada, está vacía: tu reflejo se fue. Y en el mapa, tu punto entra en su casa.
# En una frase: tu reflejo salió del espejo y fue a casa de tu novia con tu cara, y ella le está abriendo.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
VOCES = {"NOVIA": ("ef_dora", 1.0, 0)}
EDGE_VOCES = {"NOVIA": "es-US-PalomaNeural"}
RADIOS = {"NOVIA"}                       # nota de voz por el teléfono
ETIQUETAS = {"NOVIA": "TU NOVIA"}
ESCENAS = [
    ("portal",  "Son las tres. Tu novia te escribe: ¿qué haces en mi portal?"),
    ("cama",    "Estás en tu cama. Le contestas que no saliste de casa."),
    ("mapa",    "Abres el mapa. Tu punto, con tu foto, está en su calle."),
    ("mueve",   "Y se mueve. Despacio… hacia su puerta."),
    ("llamas",  "La llamas para avisarla. No contesta."),
    ("mirilla", "[NOVIA] Ya te veo por la mirilla. ¿Por qué sonríes así?"),
    ("espejo",  "Tú no sonríes. {susurro} Miras el espejo del armario…"),
    ("vacia",   "En el espejo, tu cama está vacía. Y tu punto… entra en su casa."),
    ("final",   "Si a las tres tu ubicación está donde no estás… avisa a quien viva allí."),
]
