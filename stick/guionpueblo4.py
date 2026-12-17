# EN ESTE PUEBLO… — 4: "El censo". Formato: ver pueblo.md (estilo BLOKITOS, sin música, narrador rápido)
# Cada año pasa el del censo, y siempre cuenta uno de más. Tres reglas que escalan:
#   1) cuando toca, se abre: cuenta a toda la familia con el dedo, en voz alta;
#   2) si cuenta uno de más, no lo corrijas: firma y cierra (los de junto al pozo lo corrigieron… y tachó a uno);
#   3) esa noche no cuentes a los tuyos: el que sobra no sabe que sobra.
# Giro: este año en tu casa contó cuatro (mamá, papá, tu hermana y tú). Buscas al que sobra… y mamá te toma la mano:
# "Hijo… tú eras el de más." Nadie corrige al del censo: todos, alguna vez, fueron el de más.
# Datos (pueblo.md, 16/12/2026): 40-45 s, 3 reglas (la primera antes del segundo 5), fotograma 0 = la persona Y la amenaza a la vez
# (el del censo en primer plano, iluminado por su vela, y detrás, en la calle, el que sobra), rótulo = la regla con la consecuencia en amarillo.
TITULO = ""
PARTE = None
MUSICA = "ninguna"          # la música de la Biblioteca de audio la añade la tarea de subida (pueblo.md, "Cambio de Javi")
VEL_NARRADOR = 1.18          # narrador más rápido
# Estilo visual BLOKITOS (juego de bloques inventado): sin filtro PS2, como los episodios 1-3 (pueblo.md, Técnica)
VOCES = {"MAMA": ("ef_dora", 0.95, -1)}
EDGE_VOCES = {"MAMA": "es-MX-DaliaNeural"}
ETIQUETAS = {"MAMA": "MAMÁ"}
ESCENAS = [
    ("arranque", "En este pueblo, cada año pasa el del censo. Y siempre cuenta uno de más."),
    ("uno",      "Uno. Cuando toque, abre. Cuenta a tu familia con el dedo."),
    ("dos",      "Dos. Si cuenta uno de más… {susurro} no lo corrijas. Firma y cierra."),
    ("pozo",     "Los del pozo lo corrigieron. Él sonrió… {lento} y tachó a uno."),
    ("tres",     "Tres. Esa noche, no cuentes a los tuyos. El que sobra… no sabe que sobra."),
    ("cena",     "Este año, en tu casa contó cuatro. Mamá, papá, tu hermana… y tú."),
    ("giro",     "Buscaste al que sobraba. [MAMA] Hijo… tú eras el de más."),
    ("razon",    "Nadie corrige al del censo. {pausa} Todos aquí… fuimos el de más."),
    ("final",    "¿Te quedarías a vivir aquí? Comenta."),
]
