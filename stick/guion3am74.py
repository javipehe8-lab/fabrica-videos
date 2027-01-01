# Si oyes esto a las 3AM — 74: "El retrato del abuelo" (historia 95 del banco)
# El abuelo dormita en su sillón bajo su retrato de joven. A las tres bajas por agua: los ojos del retrato te siguen
# (pista 1) y el retrato sonríe, aunque ayer estaba serio (pista 2). El abuelo, dormido, te agarra la muñeca y susurra
# "Esa no es mi cara". Le das la espalda para ir a la cocina y detrás el vidrio cruje. Giro: dentro del retrato ahora
# está el abuelo viejo, llorando y golpeando el vidrio… y en el sillón, con el suéter del abuelo, te sonríe la cara de
# joven. En una frase: lo del retrato se cambió por el abuelo en cuanto le diste la espalda.
TITULO = "SI OYES ESTO A LAS 3AM"
PARTE = None
MUSICA = "tension"
ROTULO0 = "EL ABUELO DUERME\n*SU RETRATO SONRÍE*"
VOCES = {"ABUELO": ("em_santa", 0.86, -3)}
EDGE_VOCES = {"ABUELO": "es-AR-TomasNeural"}
ETIQUETAS = {"ABUELO": "EL ABUELO"}
ESCENAS = [
    ("dos",     "El abuelo duerme en su sillón… y su retrato de joven te sonríe."),
    ("sigue",   "Cruzas la sala por agua… y los ojos del retrato te siguen."),
    ("serio",   "Ayer, en ese retrato, el abuelo estaba serio."),
    ("muneca",  "El abuelo, dormido, te agarra. [ABUELO] Esa no es mi cara."),
    ("espalda", "Te das la vuelta hacia la cocina. {lento} Detrás de ti, el vidrio cruje."),
    ("giro",    "Te giras. En el retrato… el abuelo viejo golpea el vidrio, llorando."),
    ("sillon",  "{susurro} Y en el sillón… {pausa} su cara de joven te sonríe."),
    ("final",   "Si a las tres un retrato te sigue… no le des la espalda. ¿Tú te habrías girado?"),
]
