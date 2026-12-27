# Si oyes esto a las 3AM — 66: "La abuela teje" (historia 87 del banco)
# La abuela siempre dice que una aguja nunca se pasa en la mano: se deja en la mesa (pista). Esta tarde se la llevaron al
# hospital; mamá te escribe: "La abuela se queda internada. No le abras a nadie". A las tres cruje la mecedora de la sala
# y alguien tararea su canción: la abuela teje. Se le cae una aguja y rueda hasta tus pies. Estira la mano gris:
# "Pásamela en la mano, mijo". Giro: tu abuela nunca la pediría en la mano… y su cuello se sigue estirando hacia ti.
# En una frase: lo que teje en la mecedora tiene la cara de la abuela, pero pide justo lo que ella nunca pediría.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "LA ABUELA TEJE\n*ESTÁ INTERNADA*"
VOCES = {"ABUELA": ("ef_dora", 0.85, -4)}
EDGE_VOCES = {"ABUELA": "es-CO-SalomeNeural"}
MONSTRUOS = {"ABUELA"}                    # la voz de la abuela… con un eco que no es de ella
ETIQUETAS = {"ABUELA": "¿LA ABUELA?"}
ESCENAS = [
    ("teje",   "A las tres, la abuela teje en la mecedora… pero está internada."),
    ("ensena", "Ella siempre dice: una aguja nunca se pasa en la mano."),
    ("audio",  "Mamá te escribe desde el hospital: la abuela se queda internada."),
    ("mece",   "Pero en la sala cruje la mecedora. Y alguien tararea su canción."),
    ("aguja",  "Se le cae una aguja. Rueda despacio… hasta tus pies."),
    ("pide",   "La abuela estira la mano. [ABUELA] Pásamela en la mano, mijo."),
    ("giro",   "{susurro} Tu abuela nunca la pediría en la mano… {pausa} Y su cuello se sigue estirando."),
    ("final",  "Si a las tres la abuela te pide la aguja… no se la pases. ¿Tú se la habrías pasado?"),
]
