# Si oyes esto a las 3AM — 53: "El primo que se quedó"
# Después de la cena de Navidad, tu primo se fue a las once con su mamá.
# A medianoche toca tu ventana: "Se me olvidó algo". Le abres y se acuesta en el colchón, de cara a la pared (pista).
# A las tres tu tía manda al grupo una foto: tu primo, dormido en el carro… tomada a las once.
# El colchón cruje. Le preguntas cómo volvió: "Vine por lo que se me olvidó". Giro: lo que se le olvidó eres tú.
# En una frase: el primo de verdad se durmió en el carro; el que te tocó la ventana vino por ti.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "TU PRIMO SE FUE\n*DUERME A TU LADO*"
VOCES = {"PRIMO": ("ef_dora", 0.95, 1)}
EDGE_VOCES = {"PRIMO": "es-CO-SalomeNeural"}
MONSTRUOS = {"PRIMO"}                     # voz de niño… con un eco que no es de él
ETIQUETAS = {"PRIMO": "¿TU PRIMO?"}
ESCENAS = [
    ("dos",      "Tu primo se fue a las once con su mamá… pero duerme a tu lado."),
    ("ventana",  "A medianoche tocó tu ventana. [PRIMO] Se me olvidó algo."),
    ("colchon",  "Le abriste. Se acostó en el colchón, de cara a la pared."),
    ("grupo",    "A las tres, tu tía manda una foto al grupo."),
    ("foto",     "Tu primo, dormido en el carro… {lento} desde las once."),
    ("cruje",    "Detrás de ti… el colchón cruje."),
    ("pregunta", "Le preguntas cómo volvió. [PRIMO] Vine por lo que se me olvidó."),
    ("eres",     "{susurro} Y lo que se le olvidó… eres tú."),
    ("final",    "Si a las tres duerme contigo alguien que se fue… no le preguntes cómo volvió. ¿Tú le habrías abierto?"),
]
