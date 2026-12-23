# Si oyes esto a las 3AM — 60: "Vino tu mamá por ti" (historia 78 del banco)
# Te quedas a dormir en casa de tu amigo. Esa tarde mamá te dejó en la puerta: "Paso mañana a las diez" (pista 1).
# A las tres la mamá de tu amigo te despierta: "Vino tu mamá. Te espera". Tu mamá está en la puerta abierta, sonriendo…
# pero no entra (pista 2). Te escribe mamá: "Duérmete, mi amor. Paso a las diez". Le dices a la señora: no voy.
# Giro: la señora te aprieta la mano, con los ojos sin brillo: "Ella no puede entrar, mijo. Sal tú".
# En una frase: la de la puerta no es tu mamá, no puede entrar… y quien debía cuidarte quiere que salgas.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "MAMÁ VIENE A LAS 10\n*YA ESTÁ EN LA PUERTA*"
VOCES = {"SENORA": ("ef_dora", 0.95, -3), "SENORAX": ("ef_dora", 0.88, -4)}
EDGE_VOCES = {"SENORA": "es-CO-SalomeNeural", "SENORAX": "es-CO-SalomeNeural"}
MONSTRUOS = {"SENORAX"}
ETIQUETAS = {"SENORA": "LA SEÑORA", "SENORAX": "¿SEÑORA?"}
ESCENAS = [
    ("puerta",   "Tu mamá vino por ti a casa de tu amigo… a las tres."),
    ("tarde",    "Esa tarde te dejó ahí. Te dijo: paso mañana a las diez."),
    ("despierta", "La mamá de tu amigo te despierta. [SENORA] Vino tu mamá. Te espera."),
    ("umbral",   "Tu mamá está en la puerta abierta. Sonríe… pero no entra."),
    ("mensaje",  "Te vibra el celular. Mamá: duérmete, mi amor. Paso a las diez."),
    ("novoy",    "{susurro} Le dices a la señora: no voy."),
    ("mano",     "{pausa} Te aprieta la mano. [SENORAX] Ella no puede entrar, mijo. Sal tú."),
    ("final",    "Si a las tres vienen por ti… no salgas. ¿Tú habrías salido?"),
]
