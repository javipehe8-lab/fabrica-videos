# HILOS MALDITOS — 3: "En el ático de nuestra casa nueva había fotos de nosotros. De antes de comprarla."
# Formato (ver hilos.md): post de un foro propio del canal (ficción), narrado en primera persona sobre un fondo
# en bucle hecho con el motor 3D (aquí: el hueco de una escalera que no acaba, visto desde arriba). 45-60 s.
TITULO = "HILOS MALDITOS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "piano"
FONDO = "escalera"
SUBS_Y = 1060
SIN_SUBS = ("titulo",)
EDGE_NARRADOR = "es-MX-JorgeNeural"
VOCES = {"VENDEDOR": ("em_alex", 0.9, -2)}
EDGE_VOCES = {"VENDEDOR": "es-AR-TomasNeural"}
ETIQUETAS = {"VENDEDOR": "EL DUEÑO"}

POST = dict(
    usuario="casa_del_atico", hace="hace 3 h", sub="relatos",
    titulo="En el ático de nuestra casa nueva había fotos de nosotros. De antes de comprarla.",
    votos="4,2 mil", comentarios="618",
)
EDIT = "EDIT: anoche cerré la trampilla con candado. Hoy había una foto nueva en la caja. Soy yo, escribiendo este post."

ESCENAS = [
    ("titulo",    "En el ático de nuestra casa nueva había fotos de nosotros. De antes de comprarla."),
    ("barata",    "La compramos a mitad de precio. El dueño solo dijo: [VENDEDOR] Lo del ático es de ustedes."),
    ("trampilla", "La trampilla del ático está sobre nuestra cama. Cada mañana amanecía abierta."),
    ("zapatos",   "Hoy subí por fin. Había una caja de zapatos. Dentro, treinta y dos fotos."),
    ("fechas",    "Mi hija en su primer día de kínder. Mi esposa dormida. Hace cuatro años, a seiscientos kilómetros."),
    ("ultima",    "La última es de esta casa. Somos los tres, dormidos… {pausa} con fecha de anoche."),
    ("angulo",    "Está tomada desde arriba… {susurro} desde la trampilla. Mirando hacia nuestra cama."),
    ("final",     "Edit: anoche cerré la trampilla con candado. Hoy había una foto nueva en la caja. Soy yo, escribiendo este post."),
]
