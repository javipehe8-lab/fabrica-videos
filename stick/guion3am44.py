# Si oyes esto a las 3AM — 44: "El duende del estante"
# Cada diciembre tu mamá esconde el duende de trapo en un sitio nuevo. Es un títere hueco: mamá le mete la mano para jugar (pista).
# Hoy mamá se pone pálida: "Hace tres días que no lo muevo". Pero cada mañana aparece más cerca de tu cuarto.
# A las tres sientes un peso pequeño en tu almohada: el duende, mirándote con su sonrisa cosida.
# Le preguntas quién lo mueve y su boca de trapo se abre: "Pregúntale a mi mano". Lo levantas: pesa. Ya no está hueco.
# Giro: dentro hay una mano gris… y el brazo sale de debajo de tu cama.
# En una frase: algo que vive debajo de tu cama movía el duende como un títere, metiéndole la mano.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "EL DUENDE\n*SE MUEVE SOLO*"
VOCES = {"MAMA": ("ef_dora", 1.0, 0), "DUENDE": ("ef_dora", 0.9, 4)}
EDGE_VOCES = {"MAMA": "es-US-PalomaNeural", "DUENDE": "es-CO-SalomeNeural"}
MONSTRUOS = {"DUENDE"}                    # una vocecita de trapo… con eco
ETIQUETAS = {"MAMA": "MAMÁ", "DUENDE": "¿EL DUENDE?"}
ESCENAS = [
    ("almohada", "Tu mamá esconde el duende de Navidad cada noche en otro sitio."),
    ("titere",   "Es un títere hueco. Mamá le mete la mano para jugar."),
    ("confiesa", "Hoy se pone pálida. [MAMA] Hace tres días que no lo muevo."),
    ("cerca",    "Pero cada mañana aparece más cerca… de tu cuarto."),
    ("peso",     "A las tres sientes un peso pequeño… en tu almohada."),
    ("pregunta", "Le preguntas quién lo mueve. [DUENDE] Pregúntale a mi mano."),
    ("pesa",     "Lo levantas. Pesa. {pausa} Ya no está hueco."),
    ("brazo",    "Dentro hay una mano gris… {lento} y el brazo sale de debajo de tu cama."),
    ("final",    "Si a las tres el duende se mueve solo… no preguntes quién lo mueve. ¿Tú le habrías preguntado?"),
]
