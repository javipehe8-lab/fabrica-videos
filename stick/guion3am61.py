# Si oyes esto a las 3AM — 61: "El reflejo de la abuela" (historia 80 del banco)
# La abuela se queda por Navidad. En la cena de Nochebuena tapó el espejo del pasillo con una sábana: "Esta noche, no"
# (pista). A las tres oyes un peine: la sábana está en el suelo y la abuela se peina frente al espejo, llorando. Su
# reflejo no llora: sonríe y te mira a ti. Le pides que se voltee. Giro: la que se voltea es la que sonríe… y dentro del
# espejo tu abuela de verdad golpea el vidrio: "¡Ya salió!".
# En una frase: la que llora está atrapada en el espejo; la que se peina en el pasillo es su reflejo, que ya salió.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "LA ABUELA LLORA\n*SU REFLEJO SONRÍE*"
VOCES = {"ABUELA": ("ef_dora", 0.95, -5)}
EDGE_VOCES = {"ABUELA": "es-CO-SalomeNeural"}
RADIOS = {"ABUELA"}                       # grita desde dentro del espejo: voz ahogada tras el vidrio
ETIQUETAS = {"ABUELA": "LA ABUELA"}
ESCENAS = [
    ("espejo", "Tu abuela llora frente al espejo… y su reflejo te sonríe a ti."),
    ("cena",   "En Nochebuena, tapó ese espejo con una sábana. Esta noche, no."),
    ("peine",  "Oyes un peine en el pasillo. La sábana está en el suelo."),
    ("llora",  "La abuela se peina despacio… llorando."),
    ("reflejo", "Pero su reflejo no llora. {lento} Sonríe… y te mira a ti."),
    ("pides",  "{susurro} Le pides: abuela… voltéate."),
    ("voltea", "{pausa} Se voltea sonriendo. Tu abuela golpea el espejo por dentro. [ABUELA] ¡Ya salió!"),
    ("final",  "Si a las tres el reflejo no llora… no le pidas que se voltee. ¿Tú le habrías hablado?"),
]
