# LEYENDAS — 10: LA SANTA COMPAÑA (Galicia, España). Formato: ver leyendas.md (idea 53)
# Procesión de ánimas encapuchadas con velas que recorre los caminos de noche; entre las caras puede ir la de alguien que
# aún vive: le toca morir ese año. Regla: si en la procesión ves a alguien vivo, no lo llames.
# Encuentro propio: Diego, mexicano, pasa la Nochebuena de 2003 en la aldea de su abuela, en Galicia. Sale a tomar aire y
# ve una fila de velas en la corredoira; entre las capuchas va su tío Manuel… que está cenando dentro de la casa. Diego lo
# llama por su nombre: la fila se detiene y su tío le ofrece la vela ("Toma mi vela, Diego"). Su tío vivió muchos años más;
# en la procesión del año siguiente, el que llevaba la vela era Diego.
TITULO = "LEYENDAS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "piano"
NOMBRE = "LA SANTA COMPAÑA"
PAISES = ("ES",)
REGLA0 = "TU TÍO VA EN LA FILA"
VOCES = {"TÍO": ("em_santa", 0.85, -3)}
MONSTRUOS = {"TÍO"}
ETIQUETAS = {"TÍO": "TÍO MANUEL"}
ESCENAS = [
    ("arranque", "Si en la procesión de ánimas ves a alguien vivo… va a morir."),
    ("aldea",    "En Galicia la llaman Santa Compaña. Diego pasó allí la Navidad."),
    ("velas",    "Salió a tomar aire… y vio velas en el camino."),
    ("tio",      "{susurro} Entre las capuchas iba su tío. Pero su tío… cenaba adentro."),
    ("llama",    "Diego lo llamó por su nombre. {pausa} [TÍO] Toma mi vela, Diego."),
    ("giro",     "Su tío no murió. {lento} Al año siguiente… en la fila iba Diego."),
    ("final",    "¿En tu país cómo la cuentan? Comenta de dónde eres."),
]
