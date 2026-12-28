# Si oyes esto a las 3AM — 68: "Papá maneja" (historia 82 del banco)
# Papá te recoge a las tres de la cena de Navidad en casa de la abuela. Vas atrás y no dice nada: solo le ves los ojos
# por el retrovisor (pista). Te vibra el celular: es papá. "Ya llegué por ti, mijo. ¿Dónde estás?". En el espejo, papá
# sonríe demasiado: "No le digas dónde estás". Giro: te asomas al asiento de adelante… nadie maneja; el volante gira
# solo. Y en el espejo, papá sigue sonriendo.
# En una frase: lo que maneja el carro solo existe en el retrovisor, y no quiere que papá sepa dónde estás.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "persecucion"
ROTULO0 = "PAPÁ MANEJA\n*PAPÁ TE LLAMA*"
VOCES = {"PAPA": ("em_alex", 0.95, -2), "ESPEJO": ("em_alex", 0.86, -4)}
EDGE_VOCES = {"PAPA": "es-AR-TomasNeural", "ESPEJO": "es-AR-TomasNeural"}
RADIOS = {"PAPA"}                         # papá de verdad, por el celular
MONSTRUOS = {"ESPEJO"}                    # lo del retrovisor: la voz de papá con un eco que no es suyo
ETIQUETAS = {"PAPA": "PAPÁ (CELULAR)", "ESPEJO": "¿PAPÁ?"}
ESCENAS = [
    ("dos",     "Papá maneja el carro… y papá te está llamando."),
    ("recoge",  "Papá te recogió de la cena de Navidad."),
    ("espejo",  "No dice nada. Solo le ves los ojos… en el espejo."),
    ("vibra",   "Te vibra el celular. Dice: Papá."),
    ("llamada", "[PAPA] Ya llegué por ti, mijo. ¿Dónde estás?"),
    ("sonrie",  "{lento} En el espejo, papá sonríe. [ESPEJO] No le digas dónde estás."),
    ("giro",    "{susurro} Te asomas adelante… {pausa} Nadie maneja. Solo el espejo sonríe."),
    ("final",   "Si a las tres papá te llama… no digas dónde estás. ¿Tú le habrías dicho?"),
]
