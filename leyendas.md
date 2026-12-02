# Serie 3D: "LEYENDAS" (sustituye a "Reglas" en la franja de las 23:00 desde el 3/12/2026)

> **Voz y español neutro:** ~75 % de la audiencia es latinoamericana (México 22 %, España 21 %, Argentina, Colombia, Perú). Narrador **es-MX-JorgeNeural** (narradora es-MX-DaliaNeural). Español neutro; los nombres propios y expresiones del país de la leyenda sí se dicen como allí. Usa el ritmo de CLAUDE.md ("Voz y ritmo").

Cada episodio cuenta UNA leyenda popular real de un país hispanohablante (El Silbón, La Llorona, El Charro Negro…), en el 3D estilo PS2 de Reglas (`stick/motor3d.py`, `stick/escenarios3d.py`, piezas de `stick/turno3d.py`). Las leyendas son folclore tradicional: la historia la escribimos nosotros, NUNCA copies el guion, el título ni el estilo de otro canal.

## Por qué existe (datos del 29/11/2026)
- Reglas era la serie más floja del canal: 27-63 % medio visto y ~18 s vistos por vídeo (3AM: 55-80 %, ~29 s).
- Búsqueda de Shorts de terror en español (29/11): los que más visitas acumulan son **leyendas tradicionales con el país en el título** (series de leyendas por país con 12-23 M de visitas cada una, "El Charro Negro" 43 M, "Un ente quiso llevársela" 18 M) y "historias reales" con un personaje concreto. Lo que se repite: **nombre de la criatura en MAYÚSCULAS + bandera del país + "real"/"aterradora"**, el monstruo visible desde el primer segundo y una pregunta que hace comentar ("¿en tu país también la cuentan?").
- Encaja con nuestra audiencia: cada leyenda apela directamente a un país (México, Colombia, Argentina, Perú, Venezuela…), y la gente comenta su versión → más comentarios → más empuje del algoritmo.

## Aprendizajes de los datos (se actualiza solo; el último manda)
- **29/11/2026**: serie nueva, sin datos propios todavía. Hipótesis a comprobar en 2 semanas: "se quedaron viendo" ≥ 55 % y más comentarios que Reglas.
- **1/12/2026**: la Leyenda 1 (El Silbón) se estrena el 3/12; sin datos propios aún. En la competencia de esta semana, las leyendas con el nombre del personaje en MAYÚSCULAS siguen siendo lo que más acumula ("historia real de LA PASCUALITA" 🇲🇽: 12 M en 2 meses). En el canal, los vídeos que mejor enganchan (3AM palabra secreta, 66 % se quedaron viendo) tienen la amenaza concreta clara desde el primer segundo. Mantén el formato; el rótulo del fotograma 0 lleva el NOMBRE y debajo la regla en 2-4 palabras si cabe (ej.: "EL SILBÓN" / "SI LO OYES LEJOS…"). Comprobar en el próximo análisis: "se quedaron viendo" ≥ 55 %.

## Formato de cada episodio (OBLIGATORIO)
1. **Fotograma 0:** la criatura VISIBLE, oscura y amenazante en su sitio típico (llano, río, camino de tierra, cerro, cementerio…), con un rótulo grande arriba: `"<NOMBRE DE LA LEYENDA>"` + la bandera del país dibujada al lado (franjas de colores sencillas). Nunca un escenario luminoso o bonito.
2. **Primera frase = el dato más aterrador de la leyenda**, en una línea (ej.: "Si oyes su silbido cerca, estás a salvo. Si lo oyes lejos… ya está detrás de ti.").
3. **Escena 2:** quién es y de dónde, en UNA frase ("En los llanos de Venezuela y Colombia lo llaman El Silbón.").
4. **Escenas 3-6:** un encuentro concreto contado como leyenda ("Dicen que un arriero, en 1980…", "Cuentan en Ecatepec que…"): personaje con nombre inventado y una regla de la leyenda (lo que NO hay que hacer). Rompe la regla y la criatura aparece. Nunca digas que es una noticia ni uses nombres de personas reales.
5. **Escena 7:** el giro o el detalle final que lo empeora (ej.: "Sus huesos suenan en el saco. Si los cuentas todos… el siguiente eres tú.").
6. **Escena "final":** el nombre de la leyenda en grande + bandera + "¿En tu país cómo la cuentan? Comenta de dónde eres" (texto en pantalla y narrado), y "SÍGUEME PARA MÁS".
7. 8 escenas, **35-42 s**, frases de máx. ~12 palabras, tercera persona. 1 diálogo como mucho (la voz de la criatura, 2-5 palabras, con `MONSTRUOS`).
8. Sin gore ni sangre; sin niños en peligro como gancho (YouTube los enseña menos).
9. Nunca dos leyendas del mismo país seguidas. Apunta cada episodio en "Emitidas".

## Título y descripción
- Título: `La leyenda de <NOMBRE EN MAYÚSCULAS>: <regla o amenaza corta> <bandera> #shorts` (máx. ~70 caracteres). Ej.: `La leyenda de EL SILBÓN: si lo oyes lejos, corre 🇻🇪 #shorts`.
- Descripción: 2 frases sin desvelar el final + "¿En tu país también la cuentan? Dime de dónde eres 👇" + `\n\n#leyendas #terror #leyendasurbanas #miedo #<país sin tildes> #creepy #animacion #shorts`.

## Técnica
- Prefijo de archivos y de EP: `leyenda` · serie en `cola_youtube.json`: `leyendas`. Archivos: `stick/guionleyendaK.py` y `stick/escenasleyendaK.py`. `TITULO = "LEYENDAS"`, `PARTE = None`, `ESTILO = "ps2_3d"`, `MUSICA` según el tono (no la misma que el episodio anterior).
- Reutiliza el kit 3D de Reglas (`escenarios3d.py`: escena, exteriores, luces, niebla; `turno3d.py`: aclarar, figuras, etiquetas). Las criaturas nuevas (sombrero enorme, figura alta y delgada, mujer de blanco, perro negro de ojos rojos, jinete…) añádelas como funciones reutilizables en `escenarios3d.py` (`criatura_<nombre>(...)`). Para la bandera, una función `bandera(img, pais, x, y, w)` con las franjas de colores.
- Sonido: bloque `if os.environ.get("EP") == "leyendaK": ... continue` en `stick/sonido.py`, con efectos de exterior (viento, grillos, río, cascos, silbido) además de las variantes de susto.
- `bash hacer_episodio.sh leyendaK` → `videos/leyendas/Leyenda_K.mp4`.

## Banco de leyendas (usa la primera sin [HECHA]; marca [HECHA] al usarla; alterna países)
1. [HECHA] **El Silbón 🇻🇪🇨🇴** — silba la escala do-re-mi…; cerca = lejos y lejos = cerca. Carga un saco con los huesos de su padre. Regla: si oyes el silbido lejos, no te quedes quieto.
2. [HECHA] **La Pascualita 🇲🇽** — maniquí de una tienda de vestidos de novia de Chihuahua; dicen que cambia de postura y que sus manos tienen venas. Regla: si de noche te sigue con la mirada desde el escaparate, no le sostengas los ojos.
3. **El Tunche 🇵🇪** — espíritu de la selva amazónica que silba entre los árboles. Regla: si lo oyes silbar, no le contestes con otro silbido.
4. **La Cegua 🇨🇷🇳🇮** — mujer hermosa que pide que la lleves en el caballo o el auto; al mirarla de cerca tiene cara de calavera de caballo. Regla: no subas a nadie en el camino de noche.
5. **El Lobisón 🇦🇷🇺🇾🇵🇾** — el séptimo hijo varón se convierte en bestia los viernes de luna llena. Regla: un viernes de luna llena no le abras la puerta al séptimo hermano.
6. **La Viuda 🇨🇴🇨🇱** — mujer de luto que aparece en la orilla de los caminos a los hombres que vuelven tarde. Regla: si te pide que la acompañes, no le preguntes por su marido.
7. **El Cuero 🇨🇱🇦🇷** — un cuero de vaca extendido que flota en las lagunas del sur y envuelve a quien se baña. Regla: si ves un cuero flotando en la laguna, no te metas al agua a sacarlo.
8. **La Llorona 🇲🇽** — "¡Ay, mis hijos!" junto al río. Regla: si la oyes llorar, no te asomes al agua.
9. **La Luz Mala 🇦🇷** — luz que flota en el campo de noche. Regla: nunca la sigas ni la señales con el dedo.
10. **El Charro Negro 🇲🇽** — jinete elegante que ofrece llevarte o prestarte dinero. Regla: nunca subas a su caballo ni aceptes su oro.
11. **La Patasola 🇨🇴** — mujer de una sola pierna en el monte. Regla: si oyes a alguien saltar a tu alrededor, no grites nombres.
12. **El Muqui 🇵🇪** — duende de las minas andinas. Regla: si te ofrece un trato bajo tierra, no le des la mano.
13. **La Sayona 🇻🇪** — mujer de blanco que se aparece a los infieles. Regla: si una mujer te pide que la acompañes por el camino, no la mires a la cara.
14. **El Cadejo 🇸🇻🇬🇹🇭🇳🇳🇮** — perro enorme de ojos rojos que sigue a los que caminan de noche. Regla: si lo ves detrás, no corras.
15. **La Santa Compaña 🇪🇸** — procesión de almas en Galicia. Regla: si se cruza contigo, no cojas la vela que te ofrecen.
16. **El Pombero 🇵🇾🇦🇷** — dueño del monte que silba en la siesta y en la noche. Regla: si lo oyes, deja tabaco o miel; nunca lo nombres.
17. **La Siguanaba 🇬🇹🇸🇻** — mujer hermosa de espaldas en el río; de frente, cara de caballo. Regla: no la sigas.
18. **El Nahual 🇲🇽** — brujo que se convierte en animal. Regla: si un perro o un coyote te mira como persona, no le digas tu nombre.
19. **La Tunda 🇨🇴🇪🇨** — se convierte en alguien que amas para llevarte a la selva. Regla: si tu madre te llama desde el monte, no vayas.
20. **El Sombrerón 🇬🇹** — hombrecito de sombrero gigante que trenza el pelo de las mujeres dormidas. Regla: si amaneces con trenzas, no salgas de casa.
21. **El Familiar 🇦🇷** — perro negro que cuida ingenios azucareros a cambio de un trabajador. Regla: no trabajes solo de noche en el cañaveral.
22. **El Tue Tue 🇨🇱** — pájaro que grita "tue tue" de noche. Regla: si lo oyes en el techo, no le respondas.

## Emitidas
- Leyenda 1 (30/11/2026): **El Silbón** 🇻🇪🇨🇴 — Ramiro, arriero, oye el silbido cerca y se calma; luego lo oye lejos y se queda quieto. Al amanecer solo queda su sombrero. Música "tension". Piezas nuevas en escenarios3d.py: llano(), luna(), palma(), criatura_silbon(), llanero(), bandera()/banderas(), rotulo_leyenda(), tarjeta_leyenda(), notas().
- Leyenda 2 (2/12/2026): **La Pascualita** 🇲🇽 — Julián, el velador de la tienda de vestidos de novia de Chihuahua, le sostiene la mirada; ella parpadea, el escaparate queda vacío y está detrás de él ("Quédate conmigo"). Al amanecer hay un maniquí nuevo con su uniforme. Música "caja". Rótulo del fotograma 0 con la regla ("NO LA MIRES A LOS OJOS", parámetro `regla` de rotulo_leyenda). Piezas nuevas en escenarios3d.py: segmento(), tienda_novias(), criatura_pascualita(), venas(), gorra(), velador().
