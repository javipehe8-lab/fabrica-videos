# Si oyes esto a las 3AM — 35: "Los walkies de los primos"
# Nochebuena: duermes en el suelo con tus cuatro primos, en cinco colchones. A las tres, el walkie habla con una vocecita:
# "¿Cuántos somos? Yo cuento seis". Los cinco walkies están en la mesa: ninguno de ustedes tiene uno en la mano.
# Cuentas los bultos bajo las cobijas: seis. La voz pide nombres; tus primos, dormidos, contestan uno a uno.
# Pista: el sexto bulto no dice nada… solo escucha. Te toca, dices tu nombre en voz alta.
# Giro: el sexto se sienta y repite tu nombre con tu voz. Walkie: "Listo. Ya somos cinco". Tu colchón está vacío.
# En una frase: algo se coló entre los primos y esperaba a oír tu nombre para quedarse con tu sitio.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "SON 5 PRIMOS\n*CUENTA 6*"
VOCES = {"SEXTO": ("ef_dora", 0.92, 4)}
EDGE_VOCES = {"SEXTO": "es-US-PalomaNeural"}
RADIOS = {"SEXTO"}                        # habla por los walkies
MONSTRUOS = {"SEXTO"}                     # una vocecita… que no es de ningún primo
ETIQUETAS = {"SEXTO": "¿UN PRIMO?"}
ESCENAS = [
    ("colchones", "Duermes en el suelo con tus cuatro primos. A las tres, el walkie habla."),
    ("walkie",    "[SEXTO] ¿Cuántos somos? Yo cuento seis."),
    ("mesa",      "Los cinco walkies están en la mesa. Nadie tiene uno."),
    ("bultos",    "Cuentas los bultos bajo las cobijas… {pausa} Seis."),
    ("nombres",   "La voz pide nombres. Tus primos, dormidos, contestan uno a uno."),
    ("tunombre",  "Te toca. Dices el tuyo… en voz alta."),
    ("sexto",     "El sexto bulto se sienta. {susurro} Y repite tu nombre… con tu voz."),
    ("cinco",     "[SEXTO] Listo. Ya somos cinco. [NARRADOR] Y tu colchón… está vacío."),
    ("final",     "Si a las tres alguien cuenta uno de más… no digas tu nombre."),
]
