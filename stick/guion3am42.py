# Si oyes esto a las 3AM — 42: "El nacimiento"
# Tu mamá puso doce figuritas en el nacimiento. Hoy hay trece: una pálida, de espaldas al niño Dios, mirando hacia tu cuarto.
# Cada noche las cuentas, y cada mañana hay una más. Mamá: "Yo solo compré doce".
# A las tres oyes porcelana arrastrándose hacia tu cama (pista: tu pijama verde con estrellas amarillas).
# Las cuentas a oscuras: trece, catorce, quince… y tú (dieciséis): al contarte, te vuelves porcelana.
# Giro: por la mañana tu cama está vacía y en el nacimiento hay una figurita nueva… con tu pijama. Sus ojos aún se mueven.
# En una frase: algo en el nacimiento convierte en figurita a quien las cuenta, y tú te contaste.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "SON 12\n*HOY HAY 13*"
VOCES = {"MAMA": ("ef_dora", 1.0, 0)}
EDGE_VOCES = {"MAMA": "es-US-PalomaNeural"}
ETIQUETAS = {"MAMA": "MAMÁ"}
ESCENAS = [
    ("nacimiento", "Tu mamá puso doce figuritas en el nacimiento. Hoy hay trece."),
    ("mira",       "La nueva no mira al niño Dios… mira tu cuarto."),
    ("cuentas",    "Cada noche las cuentas. Y cada mañana… hay una más."),
    ("mama",       "Mamá se pone pálida. [MAMA] Yo solo compré doce."),
    ("arrastre",   "A las tres oyes porcelana arrastrándose… {susurro} hacia tu cama."),
    ("cuenta",     "Las cuentas a oscuras. Trece, catorce, quince… {lento} y tú."),
    ("vacia",      "Por la mañana, mamá encuentra tu cama vacía."),
    ("pijama",     "En el nacimiento hay una figurita nueva. {pausa} Lleva tu pijama."),
    ("final",      "Si a las tres hay una figurita de más… no la cuentes. ¿Tú las habrías contado?"),
]
