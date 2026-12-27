# HILOS MALDITOS — 8: "Mi mamá roncaba en el sofá. Su reflejo me miraba."
# Formato (ver hilos.md): post de un foro propio del canal (ficción), narrado en primera persona sobre un fondo
# en bucle hecho con el motor 3D (nuevo: un pasillo infinito de repisas con teles viejas apagadas).
# 40-50 s. Fotograma 0: la tele apagada con el reflejo de la mamá derecha, ojos abiertos de más y sonrisa demasiado
# ancha; debajo, la mamá de verdad dormida en el sofá (la persona real y su copia en el mismo plano).
TITULO = "HILOS MALDITOS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "piano"
FONDO = "teles"
SUBS_Y = 1060
SIN_SUBS = ("titulo",)
EDGE_NARRADOR = "es-MX-DaliaNeural"
VOCES = {"MAMA": ("ef_dora", 0.95, -2)}
EDGE_VOCES = {"MAMA": "es-US-PalomaNeural"}
ETIQUETAS = {"MAMA": "MI MAMÁ (DORMIDA)"}

POST = dict(
    usuario="no_apagues_nada", hace="hace 5 h", sub="relatos",
    titulo="Mi mamá roncaba en el sofá. Su reflejo me miraba.",
    votos="11,2 mil", comentarios="2,3 mil",
)
EDIT = "EDIT: Anoche se fue la luz. En mi celular apagado, detrás de mí, estaba ella. Sonriendo."

ESCENAS = [
    ("titulo",    "Mi mamá roncaba en el sofá. Su reflejo me miraba."),
    ("costumbre", "Mi mamá se duerme cada noche en el sofá, con la tele prendida."),
    ("apagar",    "Anoche, a las 2:40, la apagué. En la pantalla negra se veía la sala."),
    ("reflejo",   "Roncaba con la cabeza caída. En el reflejo… {pausa} estaba derecha, mirándome."),
    ("mano",      "Levanté la mano. Mi reflejo también. El de ella… sonrió."),
    ("habla",     "Mi mamá habló dormida. [MAMA] {susurro} Préndela, mija… que no te vea."),
    ("abuela",    "La prendí. Mi abuela murió igual: dormida, con la tele apagada."),
    ("final",     "Edit: Anoche se fue la luz. En mi celular apagado, detrás de mí… estaba ella. Sonriendo."),
]
