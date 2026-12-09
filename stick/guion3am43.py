# Si oyes esto a las 3AM — 43: "La videollamada de la abuela"
# Nochebuena: la abuela se queda a dormir en el sofá del salón. A las tres te entra una videollamada suya.
# En la pantalla está afuera, temblando en la nieve, frente a tu casa: "Ábreme, mijo… hace mucho frío".
# Pero la abuela está ahí, en el sofá, tapada hasta la cabeza con la manta roja de cuadros (pista: nunca le ves la cara).
# La de afuera gira la cámara: te está grabando por la ventana. Te ves en la pantalla… y detrás de ti el sofá está vacío.
# Giro: la manta roja está de pie, justo detrás de ti. Y tú no te puedes girar.
# En una frase: la abuela de verdad está afuera; lo que duerme en el sofá con su manta no es ella, y ya está a tu espalda.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "HAY DOS\n*ABUELAS*"
VOCES = {"ABUELA": ("ef_dora", 0.9, -2)}
EDGE_VOCES = {"ABUELA": "es-CO-SalomeNeural"}
RADIOS = {"ABUELA"}                      # por la videollamada
ETIQUETAS = {"ABUELA": "LA ABUELA"}
ESCENAS = [
    ("abuela",  "Tu abuela duerme en tu sofá por Navidad. A las tres… te videollama."),
    ("nieve",   "En la pantalla está afuera… temblando en la nieve."),
    ("abreme",  "[ABUELA] Ábreme, mijo… hace mucho frío."),
    ("sofa",    "Pero la abuela duerme en el sofá… tapada hasta la cabeza."),
    ("ventana", "La de afuera gira la cámara. {pausa} Te está grabando por la ventana."),
    ("vacio",   "Te ves en la pantalla. Y detrás de ti… el sofá está vacío."),
    ("detras",  "{susurro} La manta está de pie… justo detrás de ti."),
    ("final",   "Si a las tres la abuela te llama desde afuera… no te gires. ¿Tú te habrías girado?"),
]
