# Si oyes esto a las 3AM — 32: "El calendario de adviento"
# Cada mañana, el calendario de adviento que te llegó "de tu abuela" amanece con una ventanita abierta. Dentro no hay
# chocolate: hay cosas tuyas, cada vez más cerca de ti (tu diente de leche del cajón, tu llave, un mechón de tu pelo).
# Pista: la abuela te contesta "¿Qué calendario? Yo no te mandé nada"; y el mechón solo se puede cortar mientras duermes.
# A las tres oyes el cartón rasgarse en tu escritorio: en la ventanita 4 hay una foto tuya dormido… de esta noche.
# Giro: la ventanita 5 empieza a abrirse sola, desde dentro, y por la rendija te mira un ojo.
# En una frase: alguien entra cada noche en tu cuarto a dejarte "regalos", y cada día se acerca más.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
VOCES = {"ABUELA": ("ef_dora", 0.92, -1)}
EDGE_VOCES = {"ABUELA": "es-US-PalomaNeural"}
RADIOS = {"ABUELA"}                      # nota de voz por el teléfono
ETIQUETAS = {"ABUELA": "LA ABUELA"}
ESCENAS = [
    ("calendario", "Cada mañana, tu calendario de adviento amanece con una ventanita abierta."),
    ("cosas",      "Dentro no hay chocolate. Hay cosas tuyas."),
    ("pelo",       "Tu diente de leche. Tu llave. Un mechón de tu pelo."),
    ("abuela",     "Llamas a tu abuela. [ABUELA] ¿Qué calendario? Yo no te mandé nada."),
    ("rasga",      "Son las tres. En tu escritorio… el cartón se rasga."),
    ("foto",       "Ventanita cuatro. Una foto tuya, dormido."),
    ("esta",       "{susurro} Es de esta noche… {pausa} De hace un minuto."),
    ("cinco",      "Y la ventanita cinco… se abre sola. Desde dentro."),
    ("final",      "Si a las tres se abre una ventanita sola… no abras la siguiente."),
]
