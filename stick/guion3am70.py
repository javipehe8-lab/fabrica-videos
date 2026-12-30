# Si oyes esto a las 3AM — 70: "La uva trece" (historia 91 del banco; para el 31/12-1/1)
# A medianoche la abuela te advirtió: "Doce uvas. La trece es para los muertos" (pista). A las tres bajas: la abuela se
# quedó dormida en la mesa, rezando, con los ojos cerrados. En el vidrio de la ventana, su reflejo tiene los ojos abiertos
# y sigue contando uvas: "…once… doce…". Levanta una más y te la ofrece: "Trece". En tu plato aparece una uva que nadie te
# sirvió. Giro: tú no la tocas… pero en el vidrio, tu reflejo ya se la está comiendo.
# En una frase: el reflejo de la abuela te da la uva de los muertos, y tu reflejo ya se la comió.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "LA ABUELA REZA\n*SU REFLEJO CUENTA*"
VOCES = {"REFLEJO": ("ef_dora", 0.85, -4)}
EDGE_VOCES = {"REFLEJO": "es-CO-SalomeNeural"}
MONSTRUOS = {"REFLEJO"}                   # la voz de la abuela, con eco: sale del vidrio
ETIQUETAS = {"REFLEJO": "SU REFLEJO"}
ESCENAS = [
    ("ventana", "A las tres, la abuela reza dormida… y su reflejo cuenta uvas."),
    ("doce",    "A medianoche te advirtió: doce uvas. La trece es para los muertos."),
    ("bajas",   "Ahora duerme en la mesa, con los ojos cerrados."),
    ("cuenta",  "Pero en el vidrio, su reflejo tiene los ojos abiertos. Y cuenta."),
    ("trece",   "Levanta una uva más… y te la ofrece. [REFLEJO] Trece."),
    ("plato",   "Miras tu plato. {lento} Hay una uva que nadie te sirvió."),
    ("giro",    "{susurro} Tú no la tocas… {pausa} pero en el vidrio, tu reflejo ya se la está comiendo."),
    ("final",   "Si a las tres alguien cuenta la uva trece… no te la comas. ¿Tú la habrías probado?"),
]
