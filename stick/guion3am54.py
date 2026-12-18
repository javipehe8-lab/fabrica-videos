# Si oyes esto a las 3AM — 54: "El brindis de las 12"
# Nochevieja: tu familia brinda a las doce y mamá lo graba. Son seis… pero en el video chocan siete copas.
# Pista: entre los gritos del brindis, una voz ronca dice "Nos vemos a las tres" (nadie supo quién fue).
# A las tres no puedes dormir, bajas al comedor y vuelves a ver el video: cuentas siete copas.
# La séptima la sostiene una mano gris… detrás de tu silla. Estás sentado en esa misma silla.
# Giro: detrás de ti, alguien choca su copa con tu vaso. Era la cita: "nos vemos a las tres".
# En una frase: algo brindó con ustedes escondido detrás de tu silla y quedó en verte a las tres.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "SOMOS 6\n*BRINDAN 7*"
VOCES = {"INVITADO": ("em_santa", 0.85, -4)}
EDGE_VOCES = {"INVITADO": "es-AR-TomasNeural"}
MONSTRUOS = {"INVITADO"}                  # voz ronca con eco: no es de nadie de la familia
ETIQUETAS = {"INVITADO": "¿QUIÉN?"}
ESCENAS = [
    ("brindis",  "Tu familia brinda a las doce. Son seis… y chocan siete copas."),
    ("video",    "Mamá grabó el brindis y lo subió al grupo."),
    ("voz",      "Entre los gritos, alguien dice… [INVITADO] Nos vemos a las tres."),
    ("tres",     "A las tres, sin sueño, lo vuelves a ver."),
    ("cuentas",  "Cuentas las copas… {pausa} siete."),
    ("mano",     "La séptima la sostiene una mano gris… {lento} detrás de tu silla."),
    ("silla",    "Estás sentado en esa misma silla."),
    ("clin",     "{susurro} Y detrás de ti… alguien choca su copa con la tuya."),
    ("final",    "Si a las tres tu video tiene una copa de más… no mires detrás de tu silla. ¿Tú mirarías?"),
]
