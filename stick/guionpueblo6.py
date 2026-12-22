# EN ESTE PUEBLO… — 6: "No se saluda a los que llegan de noche". Formato: ver pueblo.md (estilo BLOKITOS, sin música, narrador rápido)
# Al oscurecer, alguien baja por el camino del bosque saludando con la mano. Tres reglas que escalan:
#   1) al oscurecer, alguien baja por el camino del bosque… y saluda;
#   2) nunca le devuelvas el saludo: te sigue hasta tu casa (los del pozo lo saludaron: por la mañana había uno más en su mesa);
#   3) si te saluda alguien que ya murió, no le contestes.
# Giro: anoche te saludó el abuelo (murió en verano) desde la calle. No contestaste… pero detrás de ti, dentro de tu casa,
# alguien le devolvió el saludo. "Los que contestan… ya estaban dentro."
# Datos (pueblo.md, 16/12/2026): 40-45 s, 3 reglas (la primera antes del segundo 5), fotograma 0 = la persona Y la amenaza a la vez
# (el abuelo en primer plano, saludando, iluminado por el farol; detrás, en el camino, los que llegan de noche saludando con luz roja),
# rótulo = la regla con la consecuencia en amarillo.
TITULO = ""
PARTE = None
MUSICA = "ninguna"          # la música de la Biblioteca de audio la añade la tarea de subida (pueblo.md, "Cambio de Javi")
VEL_NARRADOR = 1.18          # narrador más rápido
# Estilo visual BLOKITOS (juego de bloques inventado): sin filtro PS2, como los episodios 1-5 (pueblo.md, Técnica)
VOCES = {"ABUELO": ("em_santa", 0.92, -3)}
EDGE_VOCES = {"ABUELO": "es-CO-GonzaloNeural"}
ETIQUETAS = {"ABUELO": "ABUELO"}
ESCENAS = [
    ("arranque", "En este pueblo, nadie saluda de noche. Si contestas… se quedan contigo."),
    ("uno",      "Uno. Al oscurecer, alguien baja por el camino del bosque. Y saluda."),
    ("dos",      "Dos. Nunca le devuelvas el saludo. Te sigue hasta tu casa."),
    ("pozo",     "Los del pozo lo saludaron. {lento} Por la mañana… había uno más en su mesa."),
    ("tres",     "Tres. Si te saluda alguien que ya murió… {susurro} no le contestes."),
    ("noche",    "Anoche te saludó el abuelo. Murió en verano. [ABUELO] Mijo… ¿no me saludas?"),
    ("giro",     "No contestaste. Pero detrás de ti… {pausa} alguien le devolvió el saludo."),
    ("razon",    "Aquí nadie saluda de noche. Los que contestan… ya estaban dentro."),
    ("final",    "¿Te quedarías a vivir aquí? Comenta."),
]
