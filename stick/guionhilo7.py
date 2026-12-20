# HILOS MALDITOS — 7: "En las fotos de Navidad, mi mamá sale dos veces."
# Formato (ver hilos.md): post de un foro propio del canal (ficción), narrado en primera persona sobre un fondo
# en bucle hecho con el motor 3D (nuevo: una calle de casas iguales con luces de Navidad, de noche).
# 40-50 s. Fotograma 0: la foto del fotógrafo con la mamá sonriendo en el sofá Y su doble pálida detrás de la ventana.
TITULO = "HILOS MALDITOS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "caja"
FONDO = "calle"
SUBS_Y = 1060
SIN_SUBS = ("titulo",)
EDGE_NARRADOR = "es-MX-DaliaNeural"
VOCES = {"FOTOGRAFO": ("em_alex", 0.95, -2)}
EDGE_VOCES = {"FOTOGRAFO": "es-CO-GonzaloNeural"}
RADIOS = {"FOTOGRAFO"}                   # habla por teléfono
ETIQUETAS = {"FOTOGRAFO": "EL FOTÓGRAFO"}

POST = dict(
    usuario="hija_de_marta", hace="hace 4 h", sub="relatos",
    titulo="En las fotos de Navidad, mi mamá sale dos veces.",
    votos="8,4 mil", comentarios="1,6 mil",
)
EDIT = "EDIT: Mi mamá no ha vuelto a sonreír. Hoy el perro le ladraba a la ventana. Afuera estaba ella, sonriendo, pidiéndome que le abra."

ESCENAS = [
    ("titulo",    "En las fotos de Navidad, mi mamá sale dos veces."),
    ("fotografo", "Mi mamá contrató a un fotógrafo para la foto familiar."),
    ("cortina",   "Pidió dejar la cortina abierta. El perro le ladró a la ventana toda la sesión."),
    ("fotos",     "Ayer llegaron las fotos. Mi mamá sonríe en el sofá… {pausa} y también está afuera, en la ventana."),
    ("llamada",   "Llamé al fotógrafo. [FOTOGRAFO] Señorita, yo solo vi a una señora."),
    ("cerca",     "Son cuarenta fotos. En cada una, la de afuera está más cerca del vidrio."),
    ("ultima",    "En la última, la ventana está vacía. {lento} Y la del sofá… {susurro} ya no sonríe."),
    ("final",     "Edit: Mi mamá no ha vuelto a sonreír. Hoy el perro le ladraba a la ventana. Afuera estaba ella… sonriendo, pidiéndome que le abra."),
]
