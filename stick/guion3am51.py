# Si oyes esto a las 3AM — 51: "Los dos papás"
# Nochebuena, tres de la mañana. Papá te escribe: "Ya llegué de la cena, olvidé las llaves, ábreme". Pero papá ronca en su cuarto.
# Bajas: por el vidrio de la puerta de la calle está papá, con su bufanda, sonriendo.
# La puerta de su cuarto se abre: papá, en pijama, se pone un dedo en la boca: "No abras. Yo no te escribí".
# Pista: los ronquidos que se oían desde su cuarto.
# Giro: con el papá del pasillo delante de ti… los ronquidos siguen. En su cama, detrás de él, papá sigue dormido.
# En una frase: dos cosas con la cara de papá te piden cosas distintas, y el de verdad está dormido en su cama.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "PAPÁ DUERME\n*PAPÁ TOCA*"
VOCES = {"PAPA": ("em_alex", 0.92, -2)}
EDGE_VOCES = {"PAPA": "es-AR-TomasNeural"}
ETIQUETAS = {"PAPA": "¿PAPÁ?"}
ESCENAS = [
    ("dos",      "Papá te escribe: llegué, ábreme… Pero papá ronca en su cuarto."),
    ("puerta",   "Por el vidrio lo ves. Papá, con su bufanda, sonriendo."),
    ("pasillo",  "La puerta de su cuarto se abre… Es papá, en pijama."),
    ("susurro",  "Te hace callar. [PAPA] No abras. Yo no te escribí."),
    ("golpes",   "Afuera, papá golpea el vidrio. Más fuerte."),
    ("ronquido", "Y entonces lo oyes… {lento} Los ronquidos. Siguen en su cuarto."),
    ("sonrie",   "{susurro} El papá del pasillo… también sonríe."),
    ("final",    "Si a las tres hay dos papás… no le abras a ninguno. ¿A cuál le abrirías?"),
]
