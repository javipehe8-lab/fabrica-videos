# HILOS MALDITOS — 6: "El video de mi abuela muerta le habló a mi hija."
# Formato (ver hilos.md): post de un foro propio del canal (ficción), narrado en primera persona sobre un fondo
# en bucle hecho con el motor 3D (nuevo: la mesa de Nochebuena que no acaba, con una silla roja cada cinco).
# 40-50 s. Fotograma 0: la abuela en la tele, cara grande a cámara, iluminada por la pantalla, sonrisa quieta.
TITULO = "HILOS MALDITOS"
PARTE = None
ESTILO = "ps2_3d"
MUSICA = "piano"
FONDO = "mesa"
SUBS_Y = 1060
SIN_SUBS = ("titulo",)
EDGE_NARRADOR = "es-MX-DaliaNeural"
VOCES = {"ABUELA": ("ef_dora", 0.92, -2)}
EDGE_VOCES = {"ABUELA": "es-CO-SalomeNeural"}
RADIOS = {"ABUELA"}                      # habla desde la tele
ETIQUETAS = {"ABUELA": "ABUELA ROSA"}

POST = dict(
    usuario="mama_de_sofi", hace="hace 5 h", sub="relatos",
    titulo="El video de mi abuela muerta le habló a mi hija.",
    votos="7,1 mil", comentarios="1,2 mil",
)
EDIT = "EDIT: Sofi le dijo su nombre. Volví a ponerlo. Ahora termina así: «Gracias, Sofi. Ya falta poco»."

ESCENAS = [
    ("titulo",   "El video de mi abuela muerta le habló a mi hija."),
    ("usb",      "Mi abuela Rosa murió en 2021. Este año apareció un USB suyo."),
    ("etiqueta", "Decía, con su letra: «Para la cena de Navidad»."),
    ("saluda",   "En la tele, nos saludó por nombre… mirando justo a cada silla."),
    ("mantel",   "Hasta dijo: «Qué bonito el mantel rojo». Lo estrenamos esa noche."),
    ("silla",    "Al final se quedó callada. Volteó hacia la silla roja… {pausa} [ABUELA] Y tú, niña… ¿quién eres?"),
    ("hija",     "En la silla roja se sienta mi hija. {susurro} Nació cuatro meses después del entierro."),
    ("final",    "Edit: Sofi le dijo su nombre. Volví a ponerlo. Ahora termina así: «Gracias, Sofi. Ya falta poco»."),
]
