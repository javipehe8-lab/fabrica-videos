# LEYENDAS — 13: LA CALCHONA (sur de Chile). Formato: ver leyendas.md (idea 64)
# Mujer que de noche se unta una crema, se convierte en oveja negra y sale al campo; si alguien esconde la crema, ya no puede
# volver a ser ella. Encuentro propio: en una casa de campo del sur de Chile (1989), Matías (19 años) ve a su mamá untarse la
# crema frente al espejo antes de dormir y esconde el pote. A las tres, una oveja negra llora en la puerta con la voz de su mamá
# ("Hijo, devuélveme la crema"). No le abre. Al amanecer, su mamá no está… y en el corral hay una oveja negra con su chal rojo.
TITULO = "LEYENDAS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "caja"
NOMBRE = "LA CALCHONA"
PAISES = ("CL",)
REGLA0 = "TU MAMÁ EN EL ESPEJO"
VOCES = {"CALCHONA": ("ef_dora", 0.86, -4)}
MONSTRUOS = {"CALCHONA"}
EDGE_VOCES = {"CALCHONA": "es-CL-CatalinaNeural"}
ESCENAS = [
    ("arranque", "Si escondes su crema… tu mamá ya no puede volver."),
    ("crema",    "En Chile la llaman Calchona. Matías vio a su mamá untarse."),
    ("esconde",  "{susurro} Nunca escondas su crema. Matías la escondió."),
    ("tres",     "A las tres, una oveja negra lloró en la puerta… con la voz de mamá."),
    ("ventana",  "Se asomó a la ventana. [CALCHONA] Hijo… devuélveme la crema."),
    ("giro",     "No le abrió. {lento} Al amanecer… una oveja negra llevaba el chal de mamá."),
    ("final",    "¿En tu país cómo la cuentan? Comenta de dónde eres."),
]
SUBS_Y = 1700
