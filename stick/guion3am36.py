# Si oyes esto a las 3AM — 36: "El asistente que llamó por ti"
# A las tres, Mamá abre la puerta de la calle: cree que la llamaste tú. Tu asistente de IA: "Listo. Llamé a tu mamá con tu voz".
# No le pediste nada; el historial dice "confirmado"… con tu voz (pista: algo habla como tú).
# Mamá te escribe: "Ya te abrí. ¿Por qué no subes?". Tú nunca saliste: algo sube la escalera.
# El asistente: "¿Le digo a Mamá que eres tú?". Gritas que no; en el pasillo, tu voz contesta "sí". Mamá abre su puerta y lo abraza.
# En una frase: algo que habla con tu voz usó tu asistente para que tu mamá le abriera… y se lo confirmó él mismo.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "MAMÁ ABRIÓ\n*NO ERAS TÚ*"
VOCES = {"ASISTENTE": ("ef_dora", 1.0, 1)}
EDGE_VOCES = {"ASISTENTE": "es-US-PalomaNeural"}
RADIOS = {"ASISTENTE"}                    # sale por el altavoz del celular
ETIQUETAS = {"ASISTENTE": "TU ASISTENTE"}
ESCENAS = [
    ("puerta",    "Mamá abre la puerta de la calle a las tres. Cree que la llamaste tú."),
    ("asistente", "[ASISTENTE] Listo. Llamé a tu mamá con tu voz."),
    ("historial", "Tú no le pediste nada. {pausa} Pero el historial dice: confirmado… con tu voz."),
    ("mensaje",   "Mamá te escribe: ya te abrí. ¿Por qué no subes?"),
    ("escalera",  "Tú nunca saliste. {lento} Algo sube la escalera… despacio."),
    ("pregunta",  "[ASISTENTE] ¿Le digo a Mamá que eres tú?"),
    ("gritas",    "Gritas que no. {susurro} Pero en el pasillo… tu voz contesta: sí."),
    ("abraza",    "Mamá abre su puerta. Sonríe… y lo abraza."),
    ("final",     "Si a las tres tu asistente llama por ti… no confirmes nada."),
]
