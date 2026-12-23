# LEYENDAS — 11: LA PATASOLA (Antioquia, Colombia). Formato: ver leyendas.md (idea 57)
# Mujer de una sola pierna que vive en el monte y llama con la voz de la mamá. Regla: si te llaman desde el monte, no contestes
# con tu nombre.
# Encuentro propio: Camilo, recolector de 25 años, vive con su mamá en una finca cafetera de Antioquia (1991). Una noche su mamá
# lo llama desde el cafetal… pero su mamá está a su lado, en la cocina. Aun así contesta con su nombre ("¡Soy Camilo!"): entre
# los cafetos sale brincando la mujer de una sola pierna con la cara de su mamá ("Ya te oí, Camilo"). Al amanecer, su mamá le
# sirve el café… y camina en una sola pierna.
TITULO = "LEYENDAS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "tension"
NOMBRE = "LA PATASOLA"
PAISES = ("CO",)
REGLA0 = "TU MAMÁ EN EL MONTE"
VOCES = {"PATASOLA": ("ef_dora", 0.86, -4)}
MONSTRUOS = {"PATASOLA"}
ESCENAS = [
    ("arranque", "Te llama con la voz de tu mamá… y tiene una sola pierna."),
    ("finca",    "En Colombia la llaman Patasola. Camilo vivía en una finca cafetera."),
    ("voz",      "{susurro} Una noche, su mamá lo llamó desde el cafetal."),
    ("cocina",   "Pero su mamá… estaba a su lado, en la cocina."),
    ("contesta", "Camilo contestó con su nombre. {pausa} [PATASOLA] Ya te oí, Camilo."),
    ("giro",     "Al amanecer, su mamá le sirvió el café. {lento} Y caminaba… en una sola pierna."),
    ("final",    "¿En tu país cómo la cuentan? Comenta de dónde eres."),
]
EDGE_VOCES = {"PATASOLA": "es-CO-SalomeNeural"}
