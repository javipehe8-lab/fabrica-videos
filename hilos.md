# Serie "HILOS MALDITOS" (prueba desde el 25/11/2026)

> **Voz y español neutro (desde el 28/11/2026):** ~75 % de la audiencia es latinoamericana (México 22 %, España 21 %, Argentina, Colombia, Perú). Narrador por defecto: **es-MX-JorgeNeural**; narradora: **es-MX-DaliaNeural**; personajes con otras voces latinas (es-CO-GonzaloNeural, es-AR-TomasNeural, es-US-PalomaNeural…), nunca la misma que el narrador. Escribe en **español neutro**: "ustedes" (nunca "vosotros"/"os"), nada de "vale", "tío", "flipar", "móvil" → "celular" o "teléfono", "coche" → "auto" o "carro" solo si hace falta (mejor evitar la palabra). Usa el ritmo de CLAUDE.md ("Voz y ritmo").

Historias de terror contadas como un post de un **foro propio del canal** (ficción: "h/relatos", logo HM). NO imitamos Reddit ni ninguna web real, NO usamos posts ni usuarios reales y NO usamos gameplay ni vídeos de otros: el fondo en bucle lo hace nuestro motor 3D. Así no hay reclamaciones de copyright ni "contenido reutilizado".

## Aprendizajes de los datos (se actualiza solo; el último manda)
- **29/11/2026**: Hilos 1 (72 s) tiene la MEJOR tasa de me gusta del canal (19 por cada 1.000 visitas) pero solo un 40 % medio visto: la gente ve ~29 s, igual que en un 3AM de 45 s. Por eso la duración baja a **45-60 s** (~8 escenas): misma historia, menos relleno, el EDIT llega antes de que se vayan.
- **30/11/2026**: Hilos 2 (77 s, hecho antes de la regla de 45-60 s) se quedó en 552 visitas: 54 % se quedaron viendo (el gancho funciona), pero solo 40,8 % medio visto y YouTube dejó de enseñarlo. Confirma: **nunca más de 60 s**. Hilos 3 dura 59 s; compararlo con el 2.

## Qué tiene que tener cada historia (OBLIGATORIO)
- Retorcida y **creíble**: algo que podría haber pasado de verdad o que suena a leyenda de pueblo/familia. Nada de monstruos genéricos. Ej.: "Mi abuela desapareció tres días. La que volvió me reconoce."
- Primera persona, tono de alguien que lo cuenta en internet, frases cortas (máx. ~14 palabras).
- **Gancho en el primer segundo**: el fotograma 0 ya enseña la imagen más inquietante (en el 1: la abuela en camisón en medio de la carretera) y la tarjeta del post está encima desde el principio. El título del post es la frase más fuerte.
- Detalles concretos que dan verosimilitud (fechas, kilómetros, objetos) y 2-3 pistas raras antes del giro.
- Termina con un **EDIT:** que lo empeora todo (tarjeta_edit) y "SÍGUEME PARA MÁS HILOS".
- 1-2 frases de diálogo como mucho (VOCES/EDGE_VOCES/MONSTRUOS/RADIOS).

## Formato técnico
- `stick/guionhiloK.py` (TITULO "HILOS MALDITOS", ESTILO "ps2_3d", SUBS_Y = 1060, SIN_SUBS = ("titulo",), POST = dict(...), EDIT, EDGE_NARRADOR según quien narra) + `stick/escenashiloK.py` con las piezas de `stick/hilos.py`.
- **Fondo distinto en cada vídeo** (OBLIGATORIO): `hilos.FONDOS` = carretera (de noche entre pinos), tunel (autovía con luces de sodio), pasillo (hotel infinito, números de puerta que suben), escalera (hueco de escalera visto desde arriba, girando y bajando). Ponlo en el guion como `FONDO = "<nombre>"` y NUNCA repitas el del episodio anterior; ve rotando y, cuando se hayan usado todos, crea uno nuevo en hilos.py (metro vacío, ascensor que no para, bosque con linterna, aparcamiento subterráneo…). Movimiento constante y simétrico, sin cortes: tiene que ser hipnótico. Llama al fondo con el tiempo GLOBAL (fi / FPS) para que el bucle no salte entre escenas.
- Piezas nuevas (hilo 3): `foto_3d()` (foto hecha con el motor 3D, con flash y viñeta), `polaroid()` (foto instantánea con fecha a boli y círculo rojo), `cama_doble()` con `FAMILIA` tumbada, `anuncio_venta()` (SE VENDE con precio tachado), `caja_zapatos()`. `escalera()` acepta `hueco=` (radio del hueco) y `luces=` para iluminar algo al fondo.
- Pieza nueva (hilo 2): `telefono_fijo()` (fijo inalámbrico con pantalla verde e identificador) y `pasillo_infinito(numeros=False, abierta=fn)` para un pasillo de casa con una puerta que se abre.
- Sonidos: `sting()` y `boom()` largos eligen solos una variante distinta en cada vídeo (violines, sonido al revés, metal, glitch, susurro, coro, portazo, caída, campana, golpe metálico, cinta que se para). Además usa directamente las variantes que peguen con la historia (p. ej. `campana` en una historia de pueblo, `susurro` cuando alguien habla cerca).
- Duración 45-60 s, ~8 escenas (desde el 29/11; antes 60-80 s). `bash hacer_episodio.sh hiloK` → `videos/hilos/Hilos_Malditos_K.mp4`.
- Título de YouTube: "<gancho corto> 😨 #shorts". Hashtags: #hilosmalditos #terror #historiasdeterror #historiasreales #miedo #creepy #shorts.

## Banco de ideas
1. [HECHA] La abuela que volvió del pinar.
2. [HECHA] Mi padre lleva 20 años llamando a casa a las 3:07 aunque vive con nosotros. Hoy no ha llamado.
3. [HECHA] Compramos una casa barata. En el desván hay fotos nuestras… de antes de que la viéramos.
4. Mi hermano gemelo murió al nacer. Mi madre sigue poniendo dos cepillos de dientes. Uno siempre está mojado.
5. El vigilabebés capta otra casa. Hoy, en esa casa, alguien ha dicho el nombre de mi hija.
6. En el pueblo de mi madre nadie sale el día de difuntos. Este año yo sí salí.
7. Mi novio habla dormido en un idioma que no existe. Mi abuela lo oyó una noche, lo entendió… y se fue de casa.
8. Hice de canguro. Me pidieron no abrir la habitación del fondo "porque duerme el otro niño". Solo tienen uno.
9. Mi madre me reconoce por teléfono, pero no cuando me ve. Dice que la que va a verla "lleva mi cara".
10. En el grupo de WhatsApp de la familia hay un número que nadie añadió. Manda fotos de nuestra casa. Desde dentro.
11. Llevo una semana despertándome con tierra bajo las uñas. Hoy he encontrado el agujero en el jardín. Tiene mi tamaño.

## Emitidos
- 1 · 26/11 21:00 · fondo carretera · «Mi abuela desapareció 3 días… y volvió DIFERENTE» (youtube.com/shorts/mSFDuuLoDZc)
- 2 · 29/11 · fondo pasillo · «Mi papá llama a casa todas las noches a las 3:07. Y vive con nosotros.»
- 3 · 30/11 · fondo escalera · «En el ático de nuestra casa nueva había fotos de nosotros. De antes de comprarla.»
