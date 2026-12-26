# EN ESTE PUEBLO… — 8: "Las fotos de grupo". Formato: ver pueblo.md (estilo BLOKITOS, sin música, narrador rápido)
# En este pueblo nadie se hace fotos de grupo: la última salió con dos de más… y hoy viven aquí. Tres reglas que escalan:
#   1) si alguien saca una cámara en la plaza, todos se dan la vuelta;
#   2) los dos de la última foto viven en la casa del fondo: saludan a todos por su nombre (y nadie les dijo el suyo);
#   3) si en una foto alguien sale dos veces… no mires atrás.
# Giro: anoche mamá te hizo una foto en la cocina. Detrás de ti salía mamá. "Hijo… no te des la vuelta."
# "Mamá era la que sacaba la foto. Y algo… te respira en la nuca."
# Datos (pueblo.md, último aprendizaje 24/12/2026): 40-45 s, 3 reglas (la primera antes del segundo 5), fotograma 0 = la persona de la
# regla Y la anomalía pegada a ella (mamá con la cámara y, detrás de su hombro, su doble con los ojos encendidos), rótulo de 2 líneas con
# la regla y la consecuencia sin palabras que pidan contexto, cielo azul saturado y ventanas encendidas, máximo 2 personajes.
TITULO = ""
PARTE = None
ESTILO = None                # BLOKITOS sin filtro PS2, como los episodios 1-7 (pueblo.md, Técnica)
MUSICA = "ninguna"          # la música de la Biblioteca de audio la añade la tarea de subida (pueblo.md, "Cambio de Javi")
VEL_NARRADOR = 1.18          # narrador más rápido
VOCES = {"MAMA": ("ef_dora", 0.95, -1)}
EDGE_VOCES = {"MAMA": "es-MX-DaliaNeural"}
ETIQUETAS = {"MAMA": "MAMÁ"}
ESCENAS = [
    ("arranque", "En este pueblo, nadie se hace fotos de grupo. La última salió con dos de más."),
    ("uno",      "Uno. Si alguien saca una cámara en la plaza, todos se dan la vuelta."),
    ("foto",     "La última foto fue en la fiesta del pueblo. Detrás salían dos que nadie conocía."),
    ("dos",      "Dos. Hoy esos dos viven aquí. {lento} Saludan a todos… por su nombre."),
    ("tres",     "Tres. Si en una foto alguien sale dos veces… {susurro} no mires atrás."),
    ("cocina",   "Anoche, mamá te hizo una foto en la cocina. Con flash."),
    ("giro",     "Detrás de ti, en la foto, salía mamá. [MAMA] Hijo… no te des la vuelta."),
    ("razon",    "Mamá era la que sacaba la foto. {pausa} Y algo… te respira en la nuca."),
    ("final",    "¿Te quedarías a vivir aquí? Comenta."),
]
