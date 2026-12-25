# Si oyes esto a las 3AM — 63: "La ronda de Año Nuevo" (historia 84 del banco)
# A medianoche, en Año Nuevo, los primos juegan a la ronda en el patio. En el piso hay seis sombras y ustedes son cinco: la
# sexta, altísima, te daba la mano a ti (pista). A las tres tu prima canta la misma canción sola en el patio, con una sombra
# enorme detrás… pero tu prima duerme a tu lado. La de afuera deja de cantar: "Ven… nos falta tu mano". Giro: miras el piso
# de tu cuarto y, junto a tu sombra, otra sombra altísima ya te da la mano.
# En una frase: a medianoche le diste la mano a algo en la ronda, y ya no te la ha soltado: está en tu cuarto.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "TU PRIMA DUERME\n*TU PRIMA CANTA*"
VOCES = {"AFUERA": ("ef_dora", 0.88, 2)}
EDGE_VOCES = {"AFUERA": "es-US-PalomaNeural"}
MONSTRUOS = {"AFUERA"}                    # la voz de tu prima… con un eco que no es de ella
ETIQUETAS = {"AFUERA": "¿TU PRIMA?"}
ESCENAS = [
    ("dos",     "Tu prima duerme a tu lado… y canta afuera, en el patio."),
    ("ronda",   "A medianoche, en Año Nuevo, jugaron a la ronda en el patio."),
    ("sombras", "Eran cinco primos… y seis sombras. La sexta te daba la mano."),
    ("canta",   "A las tres, la misma canción. Tu prima canta sola afuera."),
    ("duerme",  "Pero tu prima está aquí. Dormida, a tu lado."),
    ("llama",   "Deja de cantar y te mira. [AFUERA] Ven… nos falta tu mano."),
    ("mano",    "{pausa} En el piso, junto a tu sombra… {lento} otra sombra ya te da la mano."),
    ("final",   "Si a las tres te invitan a la ronda… no des la mano. ¿Tú habrías salido?"),
]
