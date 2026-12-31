# Si oyes esto a las 3AM — 72: "La niñera dormida" (historia 92 del banco)
# Tus papás salieron a la fiesta. A medianoche, antes de dormirse en el sofá, la niñera te dijo: "Aquí nadie grita"
# (pista). A las tres ronca con la boca abierta… pero en el vidrio oscuro de la ventana su reflejo está de pie, despierto,
# con una sonrisa de más, y se lleva un dedo a la boca: "Shhh". Mamá te escribe: "¿Ya se fue la niñera? Nos dijo que se
# iba a las once". Miras el sofá: está vacío. Giro: en el vidrio ves tu reflejo… y detrás, ella, tapándote la boca.
# En una frase: la niñera de verdad se fue a las once; lo que se quedó contigo quiere que no grites.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "NIÑERA DORMIDA\n*SU REFLEJO NO*"
VOCES = {"REFLEJO": ("ef_dora", 0.85, -3)}
EDGE_VOCES = {"REFLEJO": "es-US-PalomaNeural"}
MONSTRUOS = {"REFLEJO"}                   # la voz de la niñera, con eco: sale del vidrio
ETIQUETAS = {"REFLEJO": "SU REFLEJO"}
ESCENAS = [
    ("dos",    "Tu niñera duerme en el sofá… y su reflejo te pide silencio."),
    ("dijo",   "Antes de dormirse, te dijo: aquí nadie grita."),
    ("ronca",  "Ahora ronca, con la boca abierta. Pero en el vidrio… está de pie."),
    ("shhh",   "Sonríe demasiado… y se lleva un dedo a la boca. [REFLEJO] Shhh."),
    ("mensaje","Te escribe tu mamá: ¿Ya se fue la niñera? Dijo que a las once."),
    ("vacio",  "Miras el sofá. {lento} Está vacío."),
    ("giro",   "{susurro} En el vidrio, ella está detrás de ti… {pausa} tapándote la boca."),
    ("final",  "Si a las tres un reflejo te pide silencio… grita. ¿Tú habrías gritado?"),
]
