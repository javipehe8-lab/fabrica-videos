# Si oyes esto a las 3AM — 69: "La sombra de mamá se ríe" (historia 90 del banco)
# Mamá siempre te dice: "Tu sombra solo hace lo que tú haces" (pista). A las tres, mamá duerme en el sofá, seria, con
# la lamparita prendida. Oyes una risa bajita: en la pared, su sombra se ríe con la boca enorme. Mamá no se mueve. La
# sombra ladea la cabeza… y mamá, dormida, la ladea igual: no es la sombra la que copia a mamá. La sombra se levanta
# primero y mamá se levanta detrás, con los ojos cerrados, como una marioneta. "¿Por qué no te ríes, mijo?". Giro: te
# tapas la boca… pero en la pared tu sombra ya se está riendo (y tú harás lo que haga tu sombra).
# En una frase: la sombra de mamá la mueve como a una marioneta, y ahora tu sombra también se ríe.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "MAMÁ DUERME\n*SU SOMBRA RÍE*"
VOCES = {"SOMBRA": ("ef_dora", 0.85, -3)}
EDGE_VOCES = {"SOMBRA": "es-US-PalomaNeural"}
MONSTRUOS = {"SOMBRA"}                    # la voz de mamá… con un eco que no es de ella
ETIQUETAS = {"SOMBRA": "¿MAMÁ?"}
ESCENAS = [
    ("dos",     "Mamá duerme en el sofá, seria… y su sombra en la pared se ríe."),
    ("dice",    "Mamá siempre dice: tu sombra solo hace lo que tú haces."),
    ("risa",    "A las tres oyes una risa bajita. Mamá no mueve la boca."),
    ("ladea",   "La sombra ladea la cabeza… y mamá, dormida, la ladea igual."),
    ("levanta", "La sombra se levanta primero. Mamá se levanta detrás… con los ojos cerrados."),
    ("gira",    "La sombra te mira. [SOMBRA] ¿Por qué no te ríes, mijo?"),
    ("giro",    "{susurro} Te tapas la boca… {pausa} pero en la pared, tu sombra ya se ríe."),
    ("final",   "Si a las tres la sombra de mamá se ríe… no te rías con ella. ¿Tú habrías aguantado?"),
]
