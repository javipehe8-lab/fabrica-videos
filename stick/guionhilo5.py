# HILOS MALDITOS — 5: "Grabé a mi hermana sonámbula mirando mi cama. En el video, mi cama estaba vacía."
# Formato (ver hilos.md): post de un foro propio del canal (ficción), narrado en primera persona sobre un fondo
# en bucle hecho con el motor 3D (aquí, nuevo: un dormitorio que no acaba, visto con la visión nocturna del celular).
# 40-50 s. Fotograma 0: la hermana en camisón, plano medio, a cámara, con los ojos brillando.
TITULO = "HILOS MALDITOS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "caja"
FONDO = "dormitorio"
SUBS_Y = 1060
SIN_SUBS = ("titulo",)
EDGE_NARRADOR = "es-MX-JorgeNeural"
VOCES = {"LUCIA": ("ef_dora", 1.0, 2)}
EDGE_VOCES = {"LUCIA": "es-US-PalomaNeural"}
ETIQUETAS = {"LUCIA": "LUCÍA"}

POST = dict(
    usuario="hermano_de_lucia", hace="hace 3 h", sub="relatos",
    titulo="Grabé a mi hermana sonámbula mirando mi cama. En el video, mi cama estaba vacía.",
    votos="6,3 mil", comentarios="918",
)
EDIT = "EDIT: seguí viendo. A las 5:41 entro yo por la ventana, lleno de tierra. Vivimos en un quinto piso."

ESCENAS = [
    ("titulo",   "Grabé a mi hermana sonámbula mirando mi cama. En el video, mi cama estaba vacía."),
    ("lucia",    "Mi hermana Lucía camina dormida desde octubre. Siempre a las 3:12."),
    ("tierra",   "Se para en mi puerta. Y cada mañana hay tierra en el pasillo."),
    ("graba",    "El martes dejé el celular grabando, apuntando a mi cama."),
    ("mira",     "A las 3:12 entra. Se queda de pie, mirando mi cama… {pausa} dos horas."),
    ("vacia",    "Lo raro no es eso… {susurro} En el video, mi cama está vacía. Desde las 3:11."),
    ("voltea",   "A las 5:40 voltea hacia el celular. [LUCIA] Ya volvió. Hazte el dormido."),
    ("final",    "Edit: seguí viendo. A las 5:41 entro yo por la ventana, lleno de tierra. Vivimos en un quinto piso."),
]
