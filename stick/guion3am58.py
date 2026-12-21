# Si oyes esto a las 3AM — 58: "Santa llama dos veces"
# A las ocho, mamá te pagó una videollamada con Santa: amable, ojos que brillan, en su taller. Al despedirse te avisa:
# "Santa nunca llama dos veces" (pista). A las tres Santa vuelve a llamar: barba torcida, no parpadea, nieve detrás.
# "Ya estoy en tu techo. ¿Cuál ventana es la tuya?". No le dices nada… pero tu cámara sigue encendida: en el cuadrito
# se ve tu cama y tu ventana, la de la estrella de luces. Él sonríe y cuelga. Algo camina sobre tu techo; al final, su
# cara cabeza abajo en tu ventana.
# En una frase: el que llama a las tres no es Santa, y no te hizo falta decirle tu ventana: se la enseñó tu cámara.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "SANTA YA LLAMÓ\n*LLAMA OTRA VEZ*"
VOCES = {"SANTA": ("em_santa", 0.95, -1), "OTRO": ("em_santa", 0.85, -4)}
EDGE_VOCES = {"SANTA": "es-CO-GonzaloNeural", "OTRO": "es-AR-TomasNeural"}
RADIOS = {"OTRO"}                          # su voz llega por el celular
MONSTRUOS = {"OTRO"}
ETIQUETAS = {"SANTA": "SANTA (8:00 PM)", "OTRO": "¿SANTA?"}
ESCENAS = [
    ("llama",    "Santa te videollama a las tres. Ya te había llamado a las ocho."),
    ("ocho",     "Al colgar, te advirtió: [SANTA] Santa nunca llama dos veces."),
    ("barba",    "Contestas. Su barba está torcida… y no parpadea."),
    ("techo",    "[OTRO] Estoy en tu techo. ¿Cuál es tu ventana?"),
    ("callas",   "{susurro} No dices nada. Pero tu cámara… sigue encendida."),
    ("estrella", "En el cuadrito se ve tu cama. Y tu ventana… la de la estrella."),
    ("pasos",    "Él sonríe y cuelga. {pausa} Algo camina sobre tu techo…"),
    ("final",    "Si a las tres Santa te llama otra vez… no contestes. ¿Tú contestarías?"),
]
