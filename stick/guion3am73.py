# Si oyes esto a las 3AM — 73: "Tu hermana canta en la ducha" (historia 93 del banco)
# A las tres tu hermana canta en la ducha, sin parar… y sin tomar aire nunca (pista). En el espejo empañado, desde
# adentro, un dedo escribe "NO SOY YO": detrás del vapor está tu hermana de verdad, llorando, y te susurra "No lo
# limpies". Quieres verla bien y pasas la mano por el vidrio. Giro: la ducha sigue cantando, vacía… y en el espejo
# limpio, detrás de ti, está ella, con el pelo seco y la sonrisa de más.
# En una frase: lo que cantaba nunca estuvo en la ducha (no respiraba, tiene el pelo seco); la del espejo te avisaba.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "TU HERMANA CANTA\n*SU REFLEJO LLORA*"
VOCES = {"REFLEJO": ("ef_dora", 0.88, -1)}
EDGE_VOCES = {"REFLEJO": "es-US-PalomaNeural"}
MONSTRUOS = {"REFLEJO"}                   # la voz sale del espejo, con eco
ETIQUETAS = {"REFLEJO": "SU REFLEJO"}
ESCENAS = [
    ("dos",     "Tu hermana canta en la ducha… y en el espejo, llora."),
    ("aire",    "Entras al baño por agua. Canta sin parar… y nunca toma aire."),
    ("letras",  "En el espejo empañado, un dedo escribe… desde adentro."),
    ("nosoy",   "Dice: no soy yo. Detrás del vapor, tu hermana llora."),
    ("susurro", "Pega la mano al vidrio. [REFLEJO] No lo limpies."),
    ("mano",    "Pero quieres verla bien. {lento} Pasas la mano por el vidrio."),
    ("giro",    "La ducha sigue cantando. {susurro} Detrás de ti… {pausa} ella, con el pelo seco."),
    ("final",   "Si a las tres el espejo te escribe… no lo limpies. ¿Tú lo habrías limpiado?"),
]
