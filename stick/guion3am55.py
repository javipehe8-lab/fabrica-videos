# Si oyes esto a las 3AM — 55: "El monitor de la abuela"
# La abuela se queda a cuidar a tu hermanita y se duerme roncando en el sillón, a tu lado. A las tres, por el monitor de
# bebé, la abuela le canta su canción de cuna a tu hermanita (pista: es la nana que solo ella se sabe).
# La sacudes y no despierta. Deja de roncar… y su boca dormida se mueve con la canción del monitor.
# En la pantalla, la otra levanta la cara hacia la cámara. Las dos, a la vez, susurran: "Ven tú solito, mijo".
# Giro: en el monitor ya no hay nadie junto a la cuna… y la canción ya suena en el pasillo, acercándose.
# En una frase: algo canta con la voz de la abuela mientras ella duerme, y quiere que vayas tú solo.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "LA ABUELA DUERME\n*LA ABUELA CANTA*"
VOCES = {"ABUELA": ("ef_dora", 0.95, -5)}
EDGE_VOCES = {"ABUELA": "es-CO-SalomeNeural"}
MONSTRUOS = {"ABUELA"}                    # la misma voz sale de las dos: de la que duerme y de la del monitor
ETIQUETAS = {"ABUELA": "¿ABUELA?"}
ESCENAS = [
    ("dos",     "La abuela ronca a tu lado… y en el monitor, le canta a tu hermanita."),
    ("nana",    "Es su canción de cuna. La que solo ella se sabe."),
    ("sacudes", "La sacudes. {pausa} No despierta."),
    ("boca",    "Deja de roncar… {lento} y su boca se mueve con la canción."),
    ("cara",    "En el monitor, la otra levanta la cara hacia la cámara."),
    ("voz",     "Y las dos susurran a la vez… [ABUELA] Ven tú solito, mijo."),
    ("pasillo", "En el monitor ya no hay nadie. {susurro} Y la canción… suena en el pasillo."),
    ("final",   "Si a las tres el monitor canta con la voz de quien duerme… no entres tú solo. ¿Tú entrarías?"),
]
