# Si oyes esto a las 3AM — 50: "La piñata de la posada"
# Después de la posada, la piñata de estrella sigue colgada en el patio. Tu tío se fue a su casa a las once.
# A las tres te llama por la ventana, sonriendo, con su pañuelo rojo para vendarte los ojos: "falta romper la piñata".
# Pista: en la posada él te vendó los ojos y contó las vueltas en voz alta ("una… dos…").
# Le escribes: "Llegué a mi casa a las once. ¿Con quién hablas?". Cierras la cortina y el canto se calla.
# Giro: una tela te tapa los ojos… desde atrás, dentro de tu cuarto, y alguien cuenta las vueltas pegado a tu oreja.
# En una frase: algo con la cara de tu tío te distrae en la ventana mientras otro ya está detrás de ti con la venda.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "piano"
ROTULO0 = "TU TÍO SE FUE\n*A LAS ONCE*"
VOCES = {"TIO": ("em_santa", 0.92, -2)}
EDGE_VOCES = {"TIO": "es-CO-GonzaloNeural"}
MONSTRUOS = {"TIO"}                        # su voz con un eco que no es de él
ETIQUETAS = {"TIO": "¿TU TÍO?"}
ESCENAS = [
    ("ventana", "Tu tío te llama por la ventana. Se fue a su casa a las once."),
    ("posada",  "En la posada, te vendó los ojos y contó las vueltas."),
    ("canto",   "En el patio vacío cantan… {pausa} dale, dale, dale."),
    ("celular", "Le escribes. Contesta: estoy en mi casa. ¿Con quién hablas?"),
    ("vuelve",  "Vuelves a mirar. [TIO] Ponte la venda. Yo te doy las vueltas."),
    ("cortina", "Cierras la cortina… El canto se calla."),
    ("venda",   "Una tela te tapa los ojos… desde atrás. {susurro} Una… dos…"),
    ("final",   "Si a las tres te invitan a romper la piñata… no te vendes los ojos. ¿Te la habrías puesto?"),
]
