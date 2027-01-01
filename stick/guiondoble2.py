# ¿Cuál es el de verdad? — 2: "La abuela llegó dos veces" (idea 2 del banco de doble.md). Real: A (letra del banco).
# Cena de Año Nuevo: la abuela ya está en el comedor (A, junto a su silla) y tocan la puerta: es la abuela otra vez, con
# el mismo chal rojo (B, en la puerta, con nieve encima). Pistas (las 3 delatan a B): 1) B entra del frío y sus lentes
# ni se empañan (la ventana sí está empañada); 2) en las campanadas, A mastica cada uva y B se las traga enteras;
# 3) Toby, el perro, se esconde debajo de la mesa y detrás de A temblando, mirando a B (ya se ve en el fotograma 0).
TITULO = "¿CUÁL ES EL DE VERDAD?"
PARTE = None
MUSICA = "caja"                    # el episodio 1 usó "piano"
ROTULO0 = "LA ABUELA X2\n*SOLO UNA ES*"
SUBS_Y = 1690                      # los subtítulos debajo de los pies (el perro escondido va en el piso)
VOCES = {"DOS": ("ef_dora", 0.92, -2)}
EDGE_VOCES = {"DOS": "es-MX-DaliaNeural"}
ETIQUETAS = {"DOS": "LAS DOS"}
ELECCION = ("¿CUÁL ES\nLA DE VERDAD?", "A", "B")
ANTERIOR = "B"                     # episodio 1: la de verdad era B (A no tenía sombra)
ESCENAS = [
    ("dos",    "La abuela ya está en la cena… y tocan: es la abuela otra vez."),
    ("lentes", "Una entra de la nieve… y sus lentes ni se empañan."),
    ("uvas",   "Campanadas. Una mastica cada uva. {lento} La otra… se las traga enteras."),
    ("perro",  "Y Toby, que ladra a todos, se esconde temblando."),
    ("ven",    "Las dos te señalan la silla de en medio. [DOS] Siéntate conmigo."),
    ("luz",    "{susurro} Solo una es tu abuela… {pausa} y la otra ya sabe que lo sabes."),
    ("final",  "¿Cuál es la de verdad? ¿A o B? Comenta. En el próximo video te digo."),
]
