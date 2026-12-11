# Si oyes esto a las 3AM — 46: "La foto con Santa"
# Tu foto con Papá Noel del centro comercial lleva años en el refri: tenías cinco años y su guante blanco está en tu hombro (pista).
# A las tres bajas por agua, con tu pijama de estrellas. La foto ha cambiado: ya no es el centro comercial, es TU sala…
# y en ella llevas el pijama de esta noche. Miras la sala: el sofá de la foto está vacío… pero hundido.
# Giro: algo frío te toca el hombro. El guante blanco. "Sonríe." Flash: la foto se está tomando ahora.
# En una frase: la foto con Papá Noel cambia para enseñarte esta noche… porque él está a punto de hacerla.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "PAPÁ NOEL\n*EN TU SALA*"
VOCES = {"SANTA": ("em_santa", 0.85, -3)}
EDGE_VOCES = {"SANTA": "es-CO-GonzaloNeural"}
MONSTRUOS = {"SANTA"}                     # grave, con eco
ETIQUETAS = {"SANTA": "¿PAPÁ NOEL?"}
ESCENAS = [
    ("foto",    "Papá Noel te sonríe en la foto del refri. Tenías cinco años."),
    ("guante",  "Su guante blanco… siempre en tu hombro."),
    ("agua",    "A las tres bajas por agua, con tu pijama de estrellas."),
    ("cambio",  "La foto ya no es del centro comercial. {pausa} Es tu sala."),
    ("pijama",  "Y llevas puesto… {lento} el pijama de esta noche."),
    ("sala",    "Miras la sala. {susurro} El sofá está vacío… pero hundido."),
    ("hombro",  "Algo frío te toca el hombro. Un guante blanco. [SANTA] Sonríe."),
    ("final",   "Si a las tres cambia tu foto con Papá Noel… no mires dónde la tomaron. ¿Tú habrías sonreído?"),
]
