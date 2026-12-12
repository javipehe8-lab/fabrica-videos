# Si oyes esto a las 3AM — 47: "Los cuatro Reyes"
# Noche de Reyes: dejas tus zapatos junto al árbol con tu carta dentro (pista: la carta lleva tu nombre).
# A las tres oyes pasos y te asomas por la escalera: tres Reyes Magos dejan regalos… y detrás viene un cuarto.
# Melchor se gira hacia él: "Tú no vienes con nosotros." El cuarto no trae regalo y no parpadea.
# Giro: saca la carta de TU zapato, la lee… y levanta la vista hacia la escalera. Hacia ti.
# En una frase: un cuarto Rey que nadie conoce lee tu carta para saber a quién llevarse.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "SON 3 REYES\n*LLEGARON 4*"
VOCES = {"MELCHOR": ("em_santa", 0.95, -2)}
EDGE_VOCES = {"MELCHOR": "es-AR-TomasNeural"}
ETIQUETAS = {"MELCHOR": "MELCHOR"}
ESCENAS = [
    ("reyes",   "Cuatro Reyes Magos llegan a tu casa. {pausa} Los Reyes son tres."),
    ("zapatos", "Noche de Reyes. Dejaste tus zapatos junto al árbol, con tu carta."),
    ("pasos",   "A las tres oyes pasos abajo. Te asomas por la escalera."),
    ("tres",    "Tres Reyes dejan regalos junto a tus zapatos. Detrás… viene otro."),
    ("cuenta",  "Melchor se gira hacia él. [MELCHOR] Tú no vienes con nosotros."),
    ("cuarto",  "El cuarto Rey no trae regalo. {susurro} Y no parpadea."),
    ("carta",   "Saca la carta de tu zapato. La lee… {pausa} y mira hacia la escalera."),
    ("final",   "Si a las tres llegan cuatro Reyes… no dejes tus zapatos. ¿Tú te habrías asomado?"),
]
