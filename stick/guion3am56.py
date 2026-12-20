# Si oyes esto a las 3AM — 56: "El perro sabe"
# Desde que mamá volvió de la misa de gallo, tu perro le gruñe (pista: la adora y nunca le había gruñido).
# A las tres, mamá está en la puerta de tu cuarto, sonriendo… sin entrar. Tu perro tiembla debajo de tu cama.
# Te escribe mamá: "Me quedé a dormir con la tía. Mañana voy". La de la puerta susurra: "Calla al perro, mi amor".
# Giro: lo callas… y ella, por fin, entra. No entraba porque el perro le gruñía.
# En una frase: la que volvió de la misa no es mamá, el perro lo sabía y lo único que la frenaba era su gruñido.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "ES MAMÁ\n*TU PERRO GRUÑE*"
VOCES = {"MAMA": ("ef_dora", 0.92, -2)}
EDGE_VOCES = {"MAMA": "es-US-PalomaNeural"}
MONSTRUOS = {"MAMA"}
ETIQUETAS = {"MAMA": "¿MAMÁ?"}
ESCENAS = [
    ("puerta",  "Mamá volvió de la misa de gallo… y tu perro no deja de gruñirle."),
    ("nunca",   "Tu perro la adora. Nunca le había gruñido."),
    ("tres",    "A las tres, mamá está en tu puerta. Sonriendo… sin entrar."),
    ("cama",    "Tu perro tiembla debajo de tu cama."),
    ("mensaje", "Te escribe mamá: me quedé a dormir con la tía. Mañana voy."),
    ("calla",   "La de la puerta susurra… [MAMA] Calla al perro, mi amor."),
    ("entra",   "{susurro} Lo callas. {pausa} Y ella… por fin entra."),
    ("final",   "Si a las tres tu perro le gruñe a mamá… créele al perro. ¿Tú lo callarías?"),
]
