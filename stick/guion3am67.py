# Si oyes esto a las 3AM — 67: "Papá ronca" (historia 88 del banco)
# Papá siempre te dice: "Mientras estés en tu cama, nada puede tocarte" (pista). A las tres te despiertan sus ronquidos,
# al otro lado del pasillo. El colchón se hunde: papá está sentado al pie de tu cama, sin parpadear, con una sonrisa que
# no deja de crecer. Estira la mano, pero no te toca: no puede. "Bájate de la cama, mijo". Giro: sin pensar, bajas un
# pie… su mano helada te agarra el tobillo. Y al otro lado del pasillo, papá sigue roncando.
# En una frase: lo que tiene la cara de papá no puede tocarte en tu cama, así que te pide que te bajes.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "PAPÁ RONCA\n*PAPÁ TE MIRA*"
VOCES = {"PAPA": ("em_alex", 0.88, -4)}
EDGE_VOCES = {"PAPA": "es-AR-TomasNeural"}
MONSTRUOS = {"PAPA"}                      # la voz de papá… con un eco que no es de él
ETIQUETAS = {"PAPA": "¿PAPÁ?"}
ESCENAS = [
    ("dos",     "Papá ronca en su cuarto… y también está sentado en tu cama."),
    ("promesa", "Papá siempre dice: en tu cama, nada puede tocarte."),
    ("ronca",   "A las tres, papá ronca al otro lado del pasillo."),
    ("hunde",   "Entonces el colchón se hunde. Alguien se sienta a tus pies."),
    ("mira",    "Es papá. No parpadea. Y su sonrisa no deja de crecer."),
    ("pide",    "Estira la mano, pero no te toca. [PAPA] Bájate de la cama, mijo."),
    ("giro",    "{susurro} Sin pensar, bajas un pie… {pausa} Su mano helada te agarra. Y papá sigue roncando."),
    ("final",   "Si a las tres papá ronca y te mira… no te levantes. ¿Tú te habrías levantado?"),
]
