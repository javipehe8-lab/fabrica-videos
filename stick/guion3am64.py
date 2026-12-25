# Si oyes esto a las 3AM — 64: "Papá llegó seco" (historia 85 del banco)
# Papá fue a la cena del trabajo, sin paraguas, y llueve toda la noche. A las once mamá pone la cadena de la puerta (pista).
# A las tres papá está en la entrada: seco, con los zapatos limpios y una sonrisa que no se le borra. Mamá te escribe desde
# su cuarto: "Papá se queda con el tío, ya no hay taxis". Papá abre los brazos: "¿No me das un abrazo?".
# Giro: detrás de él, la cadena de la puerta sigue puesta. Nunca entró por la puerta: ya estaba adentro.
# En una frase: lo que tiene la cara de papá está seco porque no vino de la lluvia: ya estaba dentro de tu casa.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "PAPÁ NO VIENE\n*PAPÁ YA LLEGÓ*"
VOCES = {"PAPA": ("em_alex", 0.9, -3)}
EDGE_VOCES = {"PAPA": "es-AR-TomasNeural"}
MONSTRUOS = {"PAPA"}                      # la voz de papá… con un eco que no es de él
ETIQUETAS = {"PAPA": "¿PAPÁ?"}
ESCENAS = [
    ("dos",     "Papá no vuelve esta noche por la lluvia… y está en la entrada, seco."),
    ("sale",    "Se fue a la cena sin paraguas. Llueve desde las nueve."),
    ("cadena",  "A las once, mamá puso la cadena de la puerta."),
    ("entra",   "A las tres, papá está ahí. Seco. Los zapatos limpios."),
    ("mensaje", "Mamá te escribe: Papá se queda con el tío. No hay taxis."),
    ("abrazo",  "Papá no deja de sonreír. [PAPA] ¿No me das un abrazo?"),
    ("giro",    "Detrás de él… la cadena sigue puesta. {lento} Nunca entró. {susurro} Ya estaba adentro."),
    ("final",   "Si a las tres papá llega seco… no lo abraces. ¿Tú lo habrías abrazado?"),
]
