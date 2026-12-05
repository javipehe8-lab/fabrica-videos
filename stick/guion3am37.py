# Si oyes esto a las 3AM — 37: "El espejo empañado"
# A las tres, Mamá toca la puerta del baño. En el espejo empañado, escrito con el dedo y con la letra de tu mamá: "NO ES MAMÁ".
# La voz: "Ábreme, mi amor. Soy yo". Le escribes a Mamá y contesta enseguida: "sí, soy yo. ábreme" (pista: su celular dice que sí).
# El vapor sigue bajando y aparece otra línea con su letra: "NI SU CELULAR". Detrás del vidrio, la sombra escribe en un celular.
# Giro: te llega "ya leí el espejo"… y la manija gira.
# En una frase: algo que se hace pasar por tu mamá te habla por la puerta y por su celular; solo el espejo, con su letra, dice la verdad.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "MAMÁ TOCA\n*NO ES MAMÁ*"
VOCES = {"FALSA": ("ef_dora", 0.95, -1)}
EDGE_VOCES = {"FALSA": "es-CO-SalomeNeural"}
MONSTRUOS = {"FALSA"}                     # la voz de mamá… con eco
ETIQUETAS = {"FALSA": "¿MAMÁ?"}
ESCENAS = [
    ("puerta",  "Mamá toca la puerta del baño. El espejo empañado dice: no es mamá."),
    ("letra",   "Alguien lo escribió con el dedo… y es la letra de tu mamá."),
    ("voz",     "[FALSA] Ábreme, mi amor. Soy yo."),
    ("celular", "Le escribes a Mamá. Contesta enseguida: sí, soy yo. Ábreme."),
    ("dudas",   "Su letra dice que no. Su celular dice que sí."),
    ("vapor",   "El vapor sigue bajando… {pausa} y aparece otra línea: ni su celular."),
    ("sombra",  "Detrás del vidrio, la sombra está escribiendo… en un celular."),
    ("manija",  "Te llega: ya leí el espejo. {susurro} Y la manija… gira."),
    ("final",   "Si a las tres el espejo te avisa… créele al espejo."),
]
