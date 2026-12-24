# EN ESTE PUEBLO… — 7: "El pozo". Formato: ver pueblo.md (estilo BLOKITOS, sin música, narrador rápido)
# Cuando alguien muere, cada vecino echa una moneda al pozo. Y el pozo las devuelve. Tres reglas que escalan:
#   1) cuando alguien muere, cada vecino echa una moneda al pozo;
#   2) si el pozo te devuelve una, no la toques (los de la casa azul la tocaron: esa noche el abuelo volvió a cenar);
#   3) si la moneda trae tu cara… no preguntes por qué.
# Giro: esta mañana mamá trajo del pozo una moneda con tu cara. "Hijo… ¿cuándo te moriste?"
# "El pozo no devuelve monedas. Devuelve a los muertos… y tú volviste anoche."
# Datos (pueblo.md, 16/12 y 22/12/2026): 40-45 s, 3 reglas (la primera antes del segundo 5), fotograma 0 = la persona Y la amenaza
# a la vez (mamá en primer plano enseñándote la moneda, iluminada por ella; detrás, el pozo brilla en rojo y algo empapado se asoma),
# cielo azul saturado y ventanas encendidas, máximo 2 personajes, el familiar que "no es él" (aquí, tú).
TITULO = ""
PARTE = None
ESTILO = None                # BLOKITOS sin filtro PS2, como los episodios 1-6 (pueblo.md, Técnica)
MUSICA = "ninguna"          # la música de la Biblioteca de audio la añade la tarea de subida (pueblo.md, "Cambio de Javi")
VEL_NARRADOR = 1.18          # narrador más rápido
VOCES = {"MAMA": ("ef_dora", 0.95, -1)}
EDGE_VOCES = {"MAMA": "es-MX-DaliaNeural"}
ETIQUETAS = {"MAMA": "MAMÁ"}
ESCENAS = [
    ("arranque", "En este pueblo, cada muerto vale una moneda. Y el pozo… las devuelve."),
    ("uno",      "Uno. Cuando alguien muere, cada vecino echa una moneda al pozo."),
    ("dos",      "Dos. Si el pozo te devuelve una… no la toques."),
    ("casa",     "Los de la casa azul la tocaron. {lento} Esa noche… el abuelo volvió a cenar."),
    ("tres",     "Tres. Si la moneda trae tu cara… {susurro} no preguntes por qué."),
    ("manana",   "Esta mañana, mamá trajo una moneda del pozo. Traía tu cara."),
    ("giro",     "Te la enseñó temblando. [MAMA] Hijo… ¿cuándo te moriste?"),
    ("razon",    "El pozo no devuelve monedas. {pausa} Devuelve a los muertos… y tú volviste anoche."),
    ("final",    "¿Te quedarías a vivir aquí? Comenta."),
]
