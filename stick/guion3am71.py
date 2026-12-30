# Si oyes esto a las 3AM — 71: "La sombra de mamá en tu cama" (historia 94 del banco)
# Mamá te da las buenas noches desde la puerta, con la luz del pasillo detrás. Nunca entra: siempre dice "cierra los
# ojos y apago la luz" (pista). A las tres, su sombra tiene los brazos demasiado largos y ya está sobre tu cama,
# subiéndote la cobija. Mamá no se ha movido de la puerta. Unos dedos largos bajan a tu cara: "Cierra los ojitos, mijo".
# Mamá apaga la luz del pasillo… Giro: sin luz no hay sombra, pero la de mamá sigue en tu cama, sonriendo.
# En una frase: mamá apaga la luz y su sombra se queda en tu cama: no era su sombra.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "MAMÁ ESPERA\n*SU SOMBRA ENTRA*"
VOCES = {"SOMBRA": ("ef_dora", 0.85, -3)}
EDGE_VOCES = {"SOMBRA": "es-US-PalomaNeural"}
MONSTRUOS = {"SOMBRA"}                    # la voz de mamá… con un eco que no es de ella
ETIQUETAS = {"SOMBRA": "SU SOMBRA"}
ESCENAS = [
    ("dos",    "Mamá dice buenas noches desde la puerta… y su sombra ya está en tu cama."),
    ("nunca",  "Mamá nunca entra. Dice: cierra los ojos y apago la luz."),
    ("brazos", "Pero a las tres, su sombra tiene los brazos demasiado largos."),
    ("arropa", "Te sube la cobija hasta el cuello. Mamá no se ha movido."),
    ("ojos",   "Sus dedos bajan a tu cara. [SOMBRA] Cierra los ojitos, mijo."),
    ("apaga",  "{lento} Mamá estira la mano… y apaga la luz del pasillo."),
    ("giro",   "{susurro} Sin luz no hay sombra… {pausa} pero la de mamá sigue en tu cama."),
    ("final",  "Si a las tres la sombra entra antes que mamá… no cierres los ojos. ¿Tú habrías dormido?"),
]
