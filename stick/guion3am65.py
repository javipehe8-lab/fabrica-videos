# Si oyes esto a las 3AM — 65: "El reflejo de tu hermanito" (historia 86 del banco)
# Cada noche tu hermanito le hace muecas al espejo y dice que el de adentro las copia… tarde (pista). A las tres el agua
# te despierta: se está cepillando en el baño. Él sigue cepillándose, pero su reflejo ya terminó: se seca la boca, te mira
# a ti y te saluda. Sin pensar, le devuelves el saludo. Giro: tu hermanito se voltea con la boca llena de espuma:
# "¡No le contestes!". Bajas la mano… y tu reflejo sigue saludando.
# En una frase: lo que vivía en el espejo de tu hermanito saludó para que alguien le contestara; ahora está en tu reflejo.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "TU HERMANITO\n*SU REFLEJO NO*"
VOCES = {"HERMANITO": ("ef_dora", 1.05, 4)}
EDGE_VOCES = {"HERMANITO": "es-US-PalomaNeural"}
ETIQUETAS = {"HERMANITO": "TU HERMANITO"}
ESCENAS = [
    ("espejo",    "Tu hermanito se cepilla los dientes… y su reflejo ya terminó."),
    ("muecas",    "Cada noche le hace muecas al espejo. Dice que lo copian… tarde."),
    ("agua",      "A las tres, el agua te despierta. Él está en el baño."),
    ("seca",      "Sigue cepillándose. Pero su reflejo se seca la boca… despacio."),
    ("saluda",    "Luego el reflejo te mira a ti. {lento} Y te saluda."),
    ("contestas", "{susurro} Sin pensar… le devuelves el saludo."),
    ("giro",      "[HERMANITO] ¡No le contestes! [NARRADOR] {pausa} Bajas la mano… y tu reflejo sigue saludando."),
    ("final",     "Si a las tres el reflejo saluda primero… no le contestes. ¿Tú le habrías contestado?"),
]
