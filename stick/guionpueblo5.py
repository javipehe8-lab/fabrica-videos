# EN ESTE PUEBLO… — 5: "Los perros no ladran". Formato: ver pueblo.md (estilo BLOKITOS, sin música, narrador rápido)
# Ningún perro ladra nunca. Tres reglas que escalan:
#   1) cada casa tiene un perro sentado en la puerta, mirando la calle en silencio;
#   2) si un perro ladra de noche, todo el pueblo apaga la luz (los del pozo no apagaron: abrieron a su abuela… y al amanecer había dos);
#   3) si tu perro le ladra a alguien de tu casa, no le abras.
# Giro: anoche tu perro le ladró a mamá, que llamaba fuera con su farol. No abriste. Entonces el perro se giró… y le ladró
# a la mamá que estaba dentro, contigo. "Los perros no ladran a los extraños. Ladran cuando ya hay dos."
# Datos (pueblo.md, 16/12/2026): 40-45 s, 3 reglas (la primera antes del segundo 5), fotograma 0 = la persona Y la amenaza a la vez
# (mamá en primer plano, iluminada por su farol, y detrás, en la calle, la otra mamá con luz roja; el perro ladrando abajo),
# rótulo = la regla con la consecuencia en amarillo.
TITULO = ""
PARTE = None
MUSICA = "ninguna"          # la música de la Biblioteca de audio la añade la tarea de subida (pueblo.md, "Cambio de Javi")
VEL_NARRADOR = 1.18          # narrador más rápido
# Estilo visual BLOKITOS (juego de bloques inventado): sin filtro PS2, como los episodios 1-4 (pueblo.md, Técnica)
VOCES = {"MAMA": ("ef_dora", 0.95, -1)}
EDGE_VOCES = {"MAMA": "es-MX-DaliaNeural"}
ETIQUETAS = {"MAMA": "MAMÁ"}
ESCENAS = [
    ("arranque", "En este pueblo, los perros nunca ladran. Si uno ladra… alguien no es quien dice ser."),
    ("uno",      "Uno. Cada casa tiene un perro en la puerta. Mira la calle… en silencio."),
    ("dos",      "Dos. Si un perro ladra de noche, todo el pueblo apaga la luz."),
    ("abuela",   "Los del pozo no apagaron. Le abrieron a la abuela. {lento} Al amanecer… había dos."),
    ("tres",     "Tres. Si tu perro le ladra a alguien de tu casa… {susurro} no le abras."),
    ("noche",    "Anoche, tu perro le ladró a mamá. [MAMA] Hijo… ábreme, tengo frío."),
    ("giro",     "No abriste. Y tu perro se giró… {pausa} y le ladró a la mamá que estaba contigo."),
    ("razon",    "Aquí los perros no ladran a los extraños. Ladran… cuando ya hay dos."),
    ("final",    "¿Te quedarías a vivir aquí? Comenta."),
]
