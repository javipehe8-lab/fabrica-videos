# Si oyes esto a las 3AM — 59: "La tía que no se fue" (historia 67 del banco)
# Después de la cena de Nochebuena tu tía se fue en taxi a las once: la despediste en la puerta (pista: la viste irse).
# A las tres oyes platos: está en tu cocina, lavando los platos de la cena, sonriendo… con la llave cerrada, sin agua.
# Te escribe tu tía: "Ya llegué a mi casa, mijo. Gracias por todo". La de la cocina te ofrece el trapo: "Ayúdame a
# secar, mijo". No lo tomas… pero detrás de ti entra mamá, medio dormida, le sonríe y toma el trapo. La mano gris de
# la tía se cierra sobre su muñeca.
# En una frase: la de la cocina no es tu tía, quiere que alguien le ayude a secar… y mamá no sabe que tu tía se fue.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "TU TÍA SE FUE\n*SIGUE EN TU COCINA*"
VOCES = {"TIA": ("ef_dora", 0.9, -2)}
EDGE_VOCES = {"TIA": "es-US-PalomaNeural"}
MONSTRUOS = {"TIA"}
ETIQUETAS = {"TIA": "¿TÍA?"}
ESCENAS = [
    ("cocina",  "Tu tía se fue a las once. A las tres, sigue en tu cocina."),
    ("taxi",    "La despediste en la puerta. La viste subirse al taxi."),
    ("platos",  "Lava los platos, sonriendo… con la llave cerrada."),
    ("mensaje", "Te escribe tu tía: ya llegué a mi casa, mijo."),
    ("trapo",   "Te ofrece el trapo. [TIA] Ayúdame a secar, mijo."),
    ("atras",   "{susurro} No lo tomas. {pausa} Pero detrás de ti… entra mamá."),
    ("mama",    "Medio dormida, le sonríe… y toma el trapo."),
    ("final",   "Si a las tres alguien sigue lavando los platos… no le ayudes a secar. ¿Tú le ayudarías?"),
]
