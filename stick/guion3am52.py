# Si oyes esto a las 3AM — 52: "La clave de Nochebuena"
# Por las estafas con voz falsa, tu familia tiene una clave secreta (pista: la de verdad la sabe).
# A las tres mamá te escribe desde afuera: se le cerró la puerta. Le pides la clave: "villancico". Es la buena.
# Vas a su cuarto por las llaves… y mamá duerme en su cama. La despiertas y le pides la clave: "¿Qué clave?".
# Giro: la clave solo la sabe la de verdad… y está afuera, llorando. La de la cama se sienta, sonriendo.
# En una frase: la mamá que sabe la clave está afuera; la que duerme en casa no la sabe.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "MAMÁ DUERME\n*SABE LA CLAVE*"
VOCES = {"MAMA": ("ef_dora", 0.92, -1)}
EDGE_VOCES = {"MAMA": "es-US-PalomaNeural"}
ETIQUETAS = {"MAMA": "¿MAMÁ?"}
ESCENAS = [
    ("dos",        "Mamá te escribe desde afuera: se me cerró la puerta, ábreme."),
    ("clave",      "Por las voces falsas, tu familia tiene una clave. Se la pides."),
    ("villancico", "Villancico. {pausa} Es la buena."),
    ("cuarto",     "Vas a su cuarto por las llaves… y mamá duerme en su cama."),
    ("despierta",  "La despiertas y le pides la clave. [MAMA] ¿Qué clave?"),
    ("vidrio",     "La clave solo la sabe la de verdad… {lento} Y está afuera, llorando."),
    ("sonrie",     "{susurro} La de la cama… se sienta despacio. Sonriendo."),
    ("final",      "Si a las tres mamá sabe la clave… pídesela a la de adentro. ¿A cuál le crees?"),
]
