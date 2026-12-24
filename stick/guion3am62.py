# Si oyes esto a las 3AM — 62: "Tu hermanita en la escalera" (historia 81 del banco, con giro nuevo)
# Esa noche a tu hermanita se le cayó un diente y te lo enseñó, orgullosa (pista). A las tres te llama desde la escalera:
# "Ven… tengo miedo". Pero ella duerme abrazada a tu brazo. Abre los ojos y susurra: "No vayas. Esa no soy yo". Le crees y
# cierras con llave; afuera alguien llora. Giro: la de tu cama sonríe… y no le falta ningún diente.
# En una frase: dejaste afuera a tu hermana de verdad (la del diente caído) y te encerraste con la copia.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "caja"
ROTULO0 = "TU HERMANITA DUERME\n*TE LLAMA DESDE ABAJO*"
VOCES = {"ABAJO": ("ef_dora", 0.95, 3), "CAMA": ("ef_dora", 0.85, 2)}
EDGE_VOCES = {"ABAJO": "es-US-PalomaNeural", "CAMA": "es-US-PalomaNeural"}
ETIQUETAS = {"ABAJO": "LA DE ABAJO", "CAMA": "LA DE TU CAMA"}
ESCENAS = [
    ("dos",    "Tu hermanita duerme abrazada a ti… y te llama desde la escalera."),
    ("diente", "Esa noche se le cayó un diente. Te lo enseñó, orgullosa."),
    ("llama",  "A las tres, oyes su voz abajo. [ABAJO] Ven… tengo miedo."),
    ("brazo",  "Pero ella está aquí. Dormida, agarrada a tu brazo."),
    ("abre",   "Y abre los ojos. [CAMA] No vayas. Esa no soy yo."),
    ("llave",  "Le crees. Cierras con llave. Afuera, alguien llora."),
    ("sonrie", "{pausa} La de tu cama sonríe… {lento} No le falta ningún diente."),
    ("final",  "Si a las tres hay dos hermanitas… cuéntales los dientes. ¿Tú le habrías abierto?"),
]
