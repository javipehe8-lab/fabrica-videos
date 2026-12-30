# ¿Cuál es el de verdad? — 1: "Dos mamás" (idea 1 del banco de doble.md). Real: B (sorteado: B).
# A las tres, mamá te llama desde la puerta de tu cuarto (A, en bata) y también desde la cocina (B, en bata y con su taza).
# Pistas (las 3 delatan a A): 1) A te llama por tu nombre completo, mamá siempre te dice "mijo"; 2) bajo la lámpara,
# A no tiene sombra (ya se ve en el fotograma 0); 3) preguntas por el perro: B dice Toby (dormido a sus pies) y A dice
# Canela, la perrita que se murió (su foto con el moño negro está en la pared).
TITULO = "¿CUÁL ES EL DE VERDAD?"
PARTE = None
MUSICA = "piano"                   # la Leyenda 13 (anterior de la franja) usó "caja"
ROTULO0 = "DOS MAMÁS\n*¿CUÁL ES?*"
SUBS_Y = 1690                      # los subtítulos debajo de los pies (las sombras del piso son la pista 2)
VOCES = {"DOS": ("ef_dora", 1.0, 0)}
EDGE_VOCES = {"DOS": "es-MX-DaliaNeural"}
ETIQUETAS = {"DOS": "LAS DOS"}
ELECCION = ("¿CUÁL ES\nLA DE VERDAD?", "A", "B")
ANTERIOR = None                    # desde el episodio 2: la letra del anterior ("EL ANTERIOR ERA: X")
ESCENAS = [
    ("dos",    "Mamá te llama desde tu puerta… y también desde la cocina."),
    ("nombre", "Una te dice mijo, como siempre. La otra… tu nombre completo."),
    ("sombra", "{lento} Las dos están bajo la lámpara… mira el piso."),
    ("perro",  "Preguntas por el perro. Una dice Toby. La otra… Canela, la que se murió."),
    ("ven",    "Las dos estiran la mano a la vez. [DOS] Ven conmigo."),
    ("luz",    "{susurro} Solo una es tu mamá… {pausa} y las dos dan un paso hacia ti."),
    ("final",  "¿Cuál es la de verdad? ¿A o B? Comenta. En el próximo video te digo."),
]
