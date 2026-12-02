# Si oyes esto a las 3AM — 33: "El apagón"
# A las tres se va la luz. Te asomas a la ventana: toda la calle tiene luz menos tu casa.
# Tu vecino de enfrente te manda un audio: "¿Por qué solo tu casa tiene luz?". Tú estás a oscuras.
# Pista: lo ves en su ventana, con el celular… y no te mira a ti: mira justo detrás de ti.
# Segundo audio: "¿Quién está contigo en la ventana?". No te giras: miras el reflejo del cristal.
# Giro: en el reflejo, sobre tu hombro, una cara pálida te sonríe. Desde fuera se ve lo que tú no ves.
# En una frase: se fue la luz solo en tu casa… para que no vieras lo que tienes detrás.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "SOLO TU CASA\n*SE APAGÓ*"
VOCES = {"VECINO": ("em_alex", 0.95, -2)}
EDGE_VOCES = {"VECINO": "es-CO-GonzaloNeural"}
RADIOS = {"VECINO"}                      # audios del celular
ETIQUETAS = {"VECINO": "EL VECINO"}
ESCENAS = [
    ("apagon",  "Son las tres. Se va la luz. Solo en tu casa."),
    ("calle",   "Te asomas. Toda la calle tiene luz. Menos la tuya."),
    ("audio",   "Tu vecino de enfrente te manda un audio. [VECINO] ¿Por qué solo tu casa tiene luz?"),
    ("oscuras", "¿Luz? Tú estás a oscuras… pegado al cristal."),
    ("senala",  "Lo ves en su ventana. No te mira a ti. Mira detrás."),
    ("audio2",  "Otro audio. [VECINO] ¿Quién está contigo en la ventana?"),
    ("reflejo", "{susurro} No te gires… {pausa} Mira el reflejo del cristal."),
    ("cara",    "Sobre tu hombro… una cara. Sonriéndote en la oscuridad."),
    ("final",   "Si a las tres solo se apaga tu casa… no te asomes a la ventana."),
]
