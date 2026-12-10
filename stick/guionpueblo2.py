# EN ESTE PUEBLO… — 2: "El plato de más". Formato: ver pueblo.md (estilo BLOKITOS, sin música, narrador rápido)
# Cada familia pone un plato de más en la cena. Cuatro reglas que escalan:
#   1) el plato se sirve cada noche, caliente, y nadie lo toca (por la mañana aparece limpio y la silla tibia);
#   2) a las nueve suena la campana y el pueblo entero se calla: está entrando;
#   3) si una familia olvida el plato, a medianoche tocan a su puerta (al día siguiente sobra una silla: la dejan junto al pozo, con las demás);
#   4) si la silla vacía se mueve, no levantes la vista del plato.
# Giro: en Nochebuena cenas solo y pones su plato. Suena la campana… su silla no se mueve: se mueve la tuya, y levantas la vista.
# El plato no es para darle de comer: es para que no tenga que elegir. Por la mañana, la vecina saca una silla de tu casa y la lleva al pozo.
TITULO = ""
PARTE = None
MUSICA = "ninguna"          # la música de la Biblioteca de audio la añade la tarea de subida (pueblo.md, "Cambio de Javi")
VEL_NARRADOR = 1.18          # narrador más rápido
# Estilo visual BLOKITOS (juego de bloques inventado): sin filtro PS2, como el episodio 1 rehecho y el piloto bloque1 (pueblo.md, Técnica)
VOCES = {"VECINA": ("ef_dora", 0.95, -1)}
EDGE_VOCES = {"VECINA": "es-US-PalomaNeural"}
ETIQUETAS = {"VECINA": "VECINA"}
ESCENAS = [
    ("arranque",   "En este pueblo, cada mesa tiene un plato de más. Y cada noche, alguien se lo come."),
    ("llegas",     "Llegaste en diciembre. Tu vecina te trajo una silla vieja. [VECINA] Es para él. Siempre."),
    ("uno",        "Uno. Cada noche se sirve ese plato, caliente. Y nadie de la familia lo toca."),
    ("manana",     "Por la mañana aparece limpio. {lento} Y la silla… sigue tibia."),
    ("dos",        "Dos. A las nueve suena la campana, y todo el pueblo se calla. Está entrando."),
    ("tres",       "Tres. Si una familia olvida el plato, a medianoche tocan a su puerta."),
    ("sillas",     "Al día siguiente, en esa casa sobra una silla. La dejan junto al pozo… con las demás."),
    ("cuatro",     "Cuatro. Si la silla vacía se mueve, no levantes la vista del plato."),
    ("nochebuena", "Esta Nochebuena cenaste solo. Pusiste tu plato… y el suyo. Como te dijeron."),
    ("giro",       "A las nueve sonó la campana. Su silla no se movió. {susurro} Se movió la tuya… y levantaste la vista."),
    ("razon",      "El plato de más no es para darle de comer. Es para que no tenga que elegir."),
    ("tusilla",    "Por la mañana, la vecina sacó una silla de tu casa… {lento} y la llevó al pozo."),
    ("final",      "¿Te quedarías a vivir aquí? Comenta."),
]
