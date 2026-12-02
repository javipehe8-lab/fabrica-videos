# HILOS MALDITOS — 4: "En el velorio de mi abuelo olvidaron tapar un espejo. En el reflejo, él estaba de pie."
# Formato (ver hilos.md): post de un foro propio del canal (ficción), narrado en primera persona sobre un fondo
# en bucle hecho con el motor 3D (aquí: el túnel de la autopista de vuelta del pueblo). 40-50 s, 7 escenas.
TITULO = "HILOS MALDITOS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "tension"
FONDO = "tunel"
SUBS_Y = 1060
SIN_SUBS = ("titulo",)
EDGE_NARRADOR = "es-MX-JorgeNeural"
VOCES = {"ABUELA": ("ef_dora", 0.84, -3)}
EDGE_VOCES = {"ABUELA": "es-CO-SalomeNeural"}
ETIQUETAS = {"ABUELA": "LA ABUELA"}

POST = dict(
    usuario="nieto_de_don_aurelio", hace="hace 5 h", sub="relatos",
    titulo="En el velorio de mi abuelo olvidaron tapar un espejo. En el reflejo, él estaba de pie.",
    votos="5,1 mil", comentarios="742",
)
EDIT = "EDIT: tapamos todos los espejos de la casa. Hoy mi hija me preguntó quién es el señor que la saluda desde la tele apagada."

ESCENAS = [
    ("titulo",   "En el velorio de mi abuelo olvidaron tapar un espejo. En el reflejo, él estaba de pie."),
    ("pueblo",   "En su pueblo tapan los espejos en los velorios. Para que el muerto no se quede."),
    ("olvido",   "A las tres se paró el reloj. Nadie había tapado el espejo del ropero."),
    ("reflejo",  "Me vi en él. Detrás, el ataúd… {pausa} y mi abuelo, de pie, a su lado."),
    ("abuela",   "Me miraba a mí. Mi abuela lo tapó de un jalón. [ABUELA] Se va con quien lo mira."),
    ("tunel",    "De regreso, en el túnel, miré el retrovisor… {susurro} Atrás iba alguien. De traje."),
    ("final",    "Edit: tapamos todos los espejos de la casa. Hoy mi hija me preguntó quién es el señor que la saluda desde la tele apagada."),
]
