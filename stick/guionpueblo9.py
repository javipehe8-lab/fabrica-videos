# EN ESTE PUEBLO… — 9: "La sombra del mediodía". Formato: ver pueblo.md (estilo BLOKITOS, sin música, narrador rápido)
# En este pueblo, al mediodía todos se miran la sombra; quien no tiene, no entra en ninguna casa. Tres reglas que escalan:
#   1) a las doce, todo el pueblo sale a la plaza y se mira los pies;
#   2) si alguien llega sin sombra, nadie le habla y todos cierran las cortinas (los de la casa verde le abrieron a su hija:
#      hoy su casa no tiene sombra);
#   3) si tu sombra se mueve antes que tú… no la mires.
# Giro: hoy papá volvió del mercado sin sombra y tocó tu puerta ("Hijo, ábreme… hace mucho calor"). No le abriste…
# pero su sombra entró primero, y está detrás de ti.
# Datos (pueblo.md, último aprendizaje 28/12/2026): 40-45 s, fotograma 0 con 2 figuras y la anomalía en una (tú con tu sombra y papá
# sin ella, al sol), colores saturados de día (cielo azul, césped verde, casas de colores), nada de calles oscuras; papá y no mamá
# (mamá es el doble de esta semana en doble.md).
TITULO = ""
PARTE = None
ESTILO = None                # BLOKITOS sin filtro PS2, como los episodios 1-8 (pueblo.md, Técnica)
MUSICA = "ninguna"          # la música de la Biblioteca de audio la añade la tarea de subida (pueblo.md, "Cambio de Javi")
VEL_NARRADOR = 1.18          # narrador más rápido
VOCES = {"PAPA": ("em_alex", 0.95, -2)}
EDGE_VOCES = {"PAPA": "es-US-AlonsoNeural"}
ETIQUETAS = {"PAPA": "PAPÁ"}
ESCENAS = [
    ("arranque", "En este pueblo, al mediodía todos se miran la sombra. Quien no tiene… no entra."),
    ("uno",      "Uno. A las doce, todo el pueblo sale a la plaza y se mira los pies."),
    ("dos",      "Dos. Si alguien llega sin sombra, nadie le habla. {lento} Y todos cierran las cortinas."),
    ("verde",    "Los de la casa verde le abrieron a su hija. Hoy su casa… no tiene sombra."),
    ("tres",     "Tres. Si tu sombra se mueve antes que tú… {susurro} no la mires."),
    ("mercado",  "Hoy papá volvió del mercado a las doce. Bajo el sol… no tenía sombra."),
    ("giro",     "Tocó tu puerta. [PAPA] Hijo, ábreme… hace mucho calor."),
    ("razon",    "No le abriste. {pausa} Pero su sombra entró primero… y está detrás de ti."),
    ("final",    "¿Te quedarías a vivir aquí? Comenta."),
]
