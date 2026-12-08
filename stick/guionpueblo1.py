# EN ESTE PUEBLO… — 1: "Las cortinas abiertas". Formato: ver pueblo.md
# Un pueblo donde nadie cierra las cortinas de noche. Cuatro reglas que escalan:
#   1) los vecinos pasan y miran dentro de tu casa; 2) en Nochebuena, una vela en la ventana por cada persona que vive ahí;
#   3) si alguien cierra las cortinas, todo el pueblo sale a la calle y espera (la última familia sigue sentada, once años después);
#   4) nunca mires a un vecino a los ojos a través del vidrio: mira lo que tienes detrás.
# Giro: las cortinas no son para vigilarte a ti, sino a lo que vive en las casas. En tu ventana hay dos velas y vives solo…
# y alguien a tu espalda acaba de cerrar la cortina: el pueblo entero espera frente a tu casa.
# Rehecho el 8/12/2026 en estilo BLOKITOS (pueblo de bloques de noche, vecinos-avatar), sin música y con narrador más rápido.
TITULO = ""
PARTE = None
MUSICA = "ninguna"          # Javi 8/12: le pone él un sonido de Shorts en tendencia desde la app
VEL_NARRADOR = 1.18          # narrador más rápido (pueblo.md, "Cambio de Javi")
# Estilo visual BLOKITOS (juego de bloques inventado): sin filtro PS2, como el piloto bloque1
VOCES = {"VECINA": ("ef_dora", 0.95, -1)}
EDGE_VOCES = {"VECINA": "es-US-PalomaNeural"}
ETIQUETAS = {"VECINA": "VECINA"}
ESCENAS = [
    ("arranque", "En este pueblo, nadie cierra las cortinas de noche. No es por confianza… es para que vean que sigues dentro."),
    ("llegas",   "Llegaste en diciembre. En la puerta, una vecina te detuvo. [VECINA] Nunca las cierres."),
    ("uno",      "Uno. De noche, los vecinos pasan frente a tu ventana… y se quedan mirando adentro. Solo miran."),
    ("dos",      "Dos. En Nochebuena, cada casa pone velas en la ventana. Una por cada persona que vive ahí."),
    ("velas",    "Si cuentas una vela de más… no preguntes quién la puso."),
    ("tres",     "Tres. Si alguien cierra sus cortinas, el pueblo entero sale a la calle. Y espera en silencio."),
    ("familia",  "La última familia que las cerró sigue ahí, sentada a la mesa. {lento} Desde hace once años."),
    ("cuatro",   "Cuatro. Nunca mires a un vecino a los ojos a través del vidrio."),
    ("detras",   "Porque no te está mirando a ti… {susurro} mira lo que tienes detrás."),
    ("giro",     "Las cortinas no son para vigilarte a ti. Son para vigilar lo que vive en las casas."),
    ("tuvela",   "Esta Nochebuena, en tu ventana hay dos velas. {pausa} Y tú vives solo."),
    ("cortina",  "Afuera, todo el pueblo espera frente a tu casa. Porque alguien, a tu espalda… acaba de cerrar la cortina."),
    ("final",    "¿Te quedarías a vivir aquí? Comenta."),
]
