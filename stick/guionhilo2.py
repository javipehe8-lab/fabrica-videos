# HILOS MALDITOS — 2: "Mi papá llama a casa todas las noches a las 3:07. Y vive con nosotros."
# Formato (ver hilos.md): post de un foro propio del canal (ficción), narrado en primera persona sobre un fondo
# en bucle hecho con el motor 3D (aquí: el pasillo de la casa, que no se acaba). 60-80 s.
TITULO = "HILOS MALDITOS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "caja"
FONDO = "pasillo"
SUBS_Y = 1060
SIN_SUBS = ("titulo",)
EDGE_NARRADOR = "es-MX-JorgeNeural"
VOCES = {"LLAMADA": ("em_santa", 0.92, -2)}
EDGE_VOCES = {"LLAMADA": "es-CO-GonzaloNeural"}
RADIOS = {"LLAMADA"}
ETIQUETAS = {"LLAMADA": "EL FIJO, 3:07"}

POST = dict(
    usuario="hijo_del_307", hace="hace 5 h", sub="relatos",
    titulo="Mi papá llama a casa todas las noches a las 3:07. Y vive con nosotros.",
    votos="3,1 mil", comentarios="402",
)
EDIT = "EDIT: mi mamá no salió de ese cuarto. Mi papá bajó a desayunar sonriendo. Acaba de sonar el fijo. Es la voz de ella."

ESCENAS = [
    ("titulo",   "Mi papá llama a casa todas las noches a las tres y siete. Y vive con nosotros."),
    ("fijo",     "Tenemos teléfono fijo solo por eso. Mi mamá nunca lo quiso dar de baja."),
    ("regla",    "Suena a las tres y siete en punto. Mi mamá contesta, escucha diez segundos y cuelga. Nunca dice nada."),
    ("ronca",    "Mientras tanto, mi papá duerme en su cuarto. Lo he oído roncar con el teléfono sonando."),
    ("numero",   "En la pantalla sale el número de la casa de mis abuelos. La demolieron en 2006."),
    ("contesto", "A los quince años contesté yo. Era su voz. Cansada. Muy bajito. [LLAMADA] No lo dejes salir del cuarto."),
    ("llave",    "Mi mamá me arrancó el teléfono. Desde esa noche, cierra el cuarto de mi papá con llave… {lento} por fuera."),
    ("anoche",   "Anoche dieron las tres y siete. Las tres y ocho. Las tres y diez… {pausa} Por primera vez, no sonó."),
    ("puerta",   "Mi mamá corrió por el pasillo. La puerta de mi papá estaba abierta… {susurro} La cama, vacía."),
    ("final",    "Edit: mi mamá no salió de ese cuarto. Mi papá bajó a desayunar sonriendo. Acaba de sonar el fijo. Es la voz de ella."),
]
