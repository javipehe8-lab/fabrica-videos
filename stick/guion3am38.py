# Si oyes esto a las 3AM — 38: "Los zapatos de más"
# A las tres bajas por agua. En la entrada, delante del zapatero, hay unos zapatos de más: mojados, recién llegados, de tu talla.
# En tu hueco del zapatero no están tus tenis… los que rechinan al pisar (pista: así sabe Mamá que eres tú).
# Arriba algo rechina, paso a paso, hacia el cuarto de Mamá. Mamá te escribe: "te oigo, mi amor. pasa".
# Tú estás abajo. La puerta de Mamá se cierra. Los zapatos mojados giran solos hacia tus pies.
# Giro: desde arriba, con tu voz: "Pruébatelos. Ahora el de más eres tú".
# En una frase: algo entró en tu casa, se puso tus tenis para que Mamá lo confunda contigo y te dejó sus zapatos para cambiarte el sitio.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "UNOS ZAPATOS\n*DE MÁS*"
VOCES = {"OTRO": ("em_alex", 0.95, 2)}
EDGE_VOCES = {"OTRO": "es-CO-GonzaloNeural"}
MONSTRUOS = {"OTRO"}                      # tu voz… con eco
ETIQUETAS = {"OTRO": "¿TÚ?"}
ESCENAS = [
    ("entrada",  "A las tres bajas por agua. En la entrada hay unos zapatos de más."),
    ("mojados",  "Están mojados, recién llegados… y son de tu talla."),
    ("tuyos",    "Y tus tenis, los que rechinan al pisar… no están."),
    ("rechinan", "Arriba, algo rechina. Paso a paso… hacia el cuarto de Mamá."),
    ("mama",     "Mamá te escribe: te oigo, mi amor. Pasa."),
    ("cierra",   "Pero tú estás abajo. {pausa} Y la puerta de Mamá… se cierra."),
    ("giran",    "Los zapatos mojados giran solos… {susurro} hacia tus pies."),
    ("tuvoz",    "[OTRO] Pruébatelos. Ahora el de más eres tú."),
    ("final",    "Si a las tres hay unos zapatos de más… no te los pruebes."),
]
