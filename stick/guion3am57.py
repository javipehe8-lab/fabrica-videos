# Si oyes esto a las 3AM — 57: "El hermano que volvió de sorpresa"
# Tu hermano, que hace el servicio militar lejos, aparece por Navidad sin avisar. Mamá lo abraza: sus manos están heladas.
# En la cena no come, y la nieve de su gorra no se derrite (pistas). A las tres suena el teléfono de casa: es su sargento.
# Se perdió de guardia en una nevada hace tres días… "Lo encontramos hoy. Congelado." Botas mojadas suben la escalera.
# Tocan tu puerta: "Hermanito… ábreme. Tengo frío."
# En una frase: el que volvió por Navidad no es tu hermano; tu hermano murió congelado en la nieve y eso vino en su lugar.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "TU HERMANO VOLVIÓ\n*EL CUARTEL LO BUSCA*"
VOCES = {"SARGENTO": ("em_santa", 0.95, -2), "HERMANO": ("em_santa", 0.9, -3)}
EDGE_VOCES = {"SARGENTO": "es-CO-GonzaloNeural", "HERMANO": "es-AR-TomasNeural"}
RADIOS = {"SARGENTO"}                      # su voz llega por el teléfono
MONSTRUOS = {"HERMANO"}
ETIQUETAS = {"SARGENTO": "SARGENTO", "HERMANO": "¿TU HERMANO?"}
ESCENAS = [
    ("puerta",   "Tu hermano volvió del cuartel por Navidad. Sin avisar."),
    ("manos",    "Mamá lo abraza llorando. Sus manos están heladas."),
    ("cena",     "No come. Y la nieve de su gorra… no se derrite."),
    ("telefono", "A las tres suena el teléfono de la casa. Es su sargento."),
    ("nieve",    "Se perdió de guardia en la nevada. [SARGENTO] Lo encontramos hoy… congelado."),
    ("botas",    "{susurro} Cuelgas. Unas botas mojadas… suben la escalera."),
    ("toca",     "Tocan tu puerta. [HERMANO] Hermanito… ábreme. Tengo frío."),
    ("final",    "Si a las tres vuelve alguien que no avisó… no lo dejes subir a tu cuarto. ¿Tú le abrirías?"),
]
