# Si oyes esto a las 3AM — 34: "La cerradura inteligente"
# Tus papás están de viaje y estás solo en casa. A las tres, el celular avisa: la puerta se abrió con el código de Mamá.
# Le escribes: "Yo no fui. Ese código no se lo dimos a nadie". Otra alerta: "Puerta cerrada. 2 personas dentro".
# Pista: la app dice DOS personas… y desde la cocina, con la voz de tu mamá: "Hijo, ya llegamos. Baja a saludar".
# Giro: abajo solo habla una. La otra no está abajo: el pomo de tu cuarto empieza a girar.
# En una frase: entraron dos con el código de tu mamá; una te llama desde la cocina para que bajes, la otra ya subió.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "CÓDIGO DE MAMÁ\n*MAMÁ NO ESTÁ*"
VOCES = {"MAMA": ("ef_dora", 0.9, -2)}
EDGE_VOCES = {"MAMA": "es-MX-DaliaNeural"}
MONSTRUOS = {"MAMA"}                      # la voz de tu mamá… pero no es ella
ETIQUETAS = {"MAMA": "¿MAMÁ?"}
ESCENAS = [
    ("alerta",   "Tus papás están de viaje. A las tres, tu puerta se abre con el código de Mamá."),
    ("escribes", "Le escribes a tu mamá. Contesta: yo no fui."),
    ("codigo",   "Ese código… no se lo dimos a nadie."),
    ("dos",      "Otra alerta: puerta cerrada. Dos personas dentro."),
    ("cocina",   "Abajo, se enciende la luz de la cocina."),
    ("voz",      "[MAMA] Hijo, ya llegamos. Baja a saludar."),
    ("llegamos", "Llegamos. Entraron dos… {pausa} y abajo solo habla una."),
    ("pomo",     "La otra no está abajo. {susurro} El pomo de tu puerta… está girando."),
    ("final",    "Si a las tres tu puerta se abre con un código de la familia… no bajes a saludar."),
]
