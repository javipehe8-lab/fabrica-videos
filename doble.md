# Serie: "¿CUÁL ES EL DE VERDAD?" (franja de las 23:00 desde el 28/12/2026; sustituye a "Leyendas", leyendas.md)

> **Voz y español neutro:** ~75 % de la audiencia es latinoamericana (esta semana España 50 % de las visitas pero 40 % se quedan; México 50 %, Perú 54 %, Colombia 54 %). Narrador **es-MX-JorgeNeural** (narradora es-MX-DaliaNeural). Español neutro ("ustedes", "celular", nada de "vale"/"tío"). Usa el ritmo de CLAUDE.md ("Voz y ritmo").

Cada episodio enseña a **un familiar y a su doble** (dos mamás, dos abuelas, dos papás…), los dos a la vez, marcados **A** y **B**. En 35-40 s se dan 3 pistas y el vídeo termina preguntando **"¿CUÁL ES EL DE VERDAD? ¿A o B?"** sin desvelarlo: la gente lo discute en los comentarios. La respuesta se da en el episodio siguiente (en la tarjeta final y en la descripción, nunca al principio). Historias propias: NUNCA copies guiones, títulos o personajes de otros canales.

## Por qué existe (datos del 28/12/2026)
- **Leyendas cayó por debajo del umbral**: las hechas con la regla del 10/12 quedaron en 42,8 % de media "se quedaron viendo" (Xtabay 51,1 · Grýla 50,2 · Siguanaba 45,1 · Sombrerón 55,9 · **Santa Compaña 25,3 · Patasola 29,4**), por debajo del 48 % fijado el 16/12; en la semana 21-27/12, 36,9 % frente al 46,4 % del canal, y ~51 % visto frente a 64,7 %. Sus fotogramas 0 son 3D de bloques, oscuros, y la anomalía no se ve.
- **Lo que mejor engancha del canal son los dobles de un familiar en dibujo plano y luminoso**: 3AM reflejo de la abuela **64,0 %** (el 2.º mejor de la historia del canal), monitor de la abuela 59,8 %, dos hermanitas 57,5 %, dos papás 56,1 %. Con una sola figura (Santa al teléfono, la tía en la cocina) bajan a 45-46 %.
- **Competencia (28/12)**: el impostor de mamá sigue siendo lo que más sube: "Tu madre te pide que abras la puerta… ¡y te está llamando!" **1,6 M en 4 días** (la cara de mamá en el videoportero), "Quién es mi mamá · Parte 2" 65 K en 17 h, "Nadie le dice que no es mi mamá" 34 K en 22 h, "No es mi mamá · Parte 1" 261 K en 13 días; las leyendas contadas solas siguen en 1-17 K.
- El A/B da comentarios (el algoritmo los premia) y la respuesta en el siguiente episodio da un motivo para seguir el canal, sin que cada vídeo deje de entenderse solo.

## Aprendizajes de los datos (se actualiza solo; el último manda)
- **28/12/2026 (creación)**: punto de partida = las reglas de fotograma 0 de 3AM del 22-24/12 (2 figuras grandes, el mismo familiar en dos estados, dibujo plano y luminoso). Se mide a los 6 episodios con "se quedaron viendo" (objetivo ≥ 50 %) y comentarios por cada 1.000 visitas.

## Formato de cada episodio (OBLIGATORIO)
1. **Fotograma 0**: las DOS versiones del familiar, una al lado de la otra (o una dentro del espejo/puerta/ventana y la otra delante), **cada una ≥ 35 % de la altura**, bien iluminadas, en dibujo plano y luminoso como los 3AM (nada de 3D, nada oscuro), con una letra **A** y **B** grande en un círculo junto a cada una. Las dos tienen que parecer la de verdad a primera vista; la pista 1 ya está en la imagen, pequeña pero visible (una sombra que falta, el anillo en la otra mano, una sonrisa un poco demasiado ancha).
2. `ROTULO0` de 2 líneas (≤ 14 caracteres por línea): `"DOS MAMÁS\n*¿CUÁL ES?*"`, `"LA ABUELA X2\n*SOLO UNA ES*"`… Nada de palabras que pidan contexto.
3. **Primera frase** = la situación entera en una línea, en segunda persona: "Mamá te llama desde la cocina… y también desde su cuarto."
4. **3 pistas**, una por escena (escenas 2-4): una frase que el de verdad nunca diría, un detalle visual (sombra, reflejo, mano, ropa al revés), y una prueba que haces tú (la palabra secreta, el perro, el apodo). Las 3 apuntan al MISMO falso y se pueden comprobar volviendo a ver el vídeo. Ninguna pista dice la respuesta en voz alta.
5. **Escena 5-6**: el pico: los dos te piden lo mismo a la vez ("Ven conmigo") — 1 frase de diálogo como mucho, con `MONSTRUOS` solo si es el falso.
6. **Final**: usa `ELECCION = ("¿CUÁL ES\nEL DE VERDAD?", "A", "B")` (la escena "final" se sustituye por la tarjeta). Texto narrado: "¿Cuál es el de verdad? ¿A o B? Comenta. En el próximo video te digo." Desde el episodio 2, en la tarjeta (`ETIQUETAS`/texto pequeño abajo) va "EL ANTERIOR ERA: <letra>" — sin alargar el vídeo.
7. **7 escenas, 35-40 s** (máx. 42). Frases de máx. ~12 palabras. Sin gore, sin niños en peligro como gancho.
8. Antes de escribir, elige al azar en qué lado va el de verdad con `python3 -c "import random; print(random.choice('AB'))"` (el banco ya trae la letra; si cambias la idea, vuelve a sortearla) y apúntalo en "Emitidos" con las 3 pistas.

## Título y descripción
- Título (≤ 70 caracteres): la contradicción + la pregunta. `Hay dos mamás en tu casa. ¿Cuál es la de verdad? 😨 #shorts`, `La abuela llegó dos veces a la cena. Solo una respira 😨 #shorts`. Nunca "Parte N".
- Descripción: "¿A o B? 👇 Comenta cuál es la de verdad." + 1 frase sin desvelar + (desde el 2) "Respuesta del video anterior: <letra> (<la pista que lo delataba>)." + `\n\n#terror #historiasdeterror #miedo #cualeseldeverdad #creepy #animacion #shorts`.

## Técnica
- Prefijo de archivos y de EP: `doble` · serie en `cola_youtube.json`: `doble` (23:00, martes, jueves y sábado). Archivos: `stick/guiondobleK.py` y `stick/escenasdobleK.py`. `TITULO = "¿CUÁL ES EL DE VERDAD?"`, `PARTE = None`, sin `GANCHO`, con `ROTULO0` y `ELECCION`.
- Reutiliza las piezas de los 3AM (`escenas3am1.py` y los últimos `escenas3am6x.py`: MAMA, PAPA, abuela, hermanita, espejo, cuarto_casa, puerta_cocina, iluminar…). La letra A/B: círculo blanco con borde negro y la letra en negro, ~120 px, junto a la cabeza (añádelo como `letra_ab(img, "A", x, y)` reutilizable en `escenasdoble1.py`).
- Sonido: bloque `if os.environ.get("EP") == "dobleK": ... continue` en `stick/sonido.py`. `MUSICA` "caja" o "piano" (no la del episodio anterior). Sin "pum pum".
- `bash hacer_episodio.sh dobleK` → `videos/doble/Cual_Es_El_De_Verdad_K.mp4`.

## Banco de ideas (usa la primera sin [HECHA]; marca [HECHA] al usarla) — "real" = dónde está el de verdad
1. [HECHA] **Dos mamás** (real: B) — A: mamá en la puerta de tu cuarto, en bata. B: mamá en la cocina, al fondo del pasillo, con la taza. Las dos te llaman. Pistas: A te llama por tu nombre completo (mamá nunca); bajo la lámpara A no tiene sombra; le preguntas el nombre del perro y A dice el del perro que murió.
2. **La abuela llegó dos veces** (real: A) — Cena de Año Nuevo: la abuela ya está sentada (A) y tocan: es la abuela otra vez, con el mismo chal (B). Pistas: B no se empaña los lentes al entrar del frío; B se come las 12 uvas sin masticar; el perro se esconde de B.
3. **Dos papás** (real: A) — A: papá en videollamada desde el hotel de su viaje. B: papá en el sofá, con la tele apagada. Pistas: en la pantalla negra de la tele B no se refleja; B tiene el reloj en la muñeca equivocada; B no sabe el apodo con el que papá te dice buenas noches.
4. **Dos hermanitas** (real: B) — En la litera hay dos hermanitas idénticas, arriba (A) y abajo (B). Pistas: tu hermanita perdió un diente hoy y A tiene todos; A no tiene la curita de la rodilla; A canta la canción de la escuela con otra letra.
5. **Dos Papá Noel** (real: B; hasta el 6/1) — Papá se disfrazó de Papá Noel para dejar los regalos; ahora hay dos en la sala, junto al árbol (A) y en la escalera (B). Pistas: la campana de A no suena cuando se mueve; la nieve de las botas de A no se derrite; B tiene los lentes de papá debajo de la barba.
6. **El tío del yeso** (real: B) — El tío Beto se rompió el brazo izquierdo la semana pasada. A las 3 hay dos tíos Beto: uno en la puerta (A) y otro dormido en el sofá (B). Pistas: A tiene el yeso en el brazo derecho (como en un espejo); A escribe con la mano del yeso; las firmas del yeso de A están al revés.
7. **El anillo de mamá** (real: A) — Mamá te llama por video desde el turno del hospital (A) y mamá entra a tu cuarto con el uniforme (B). Pistas: B lleva el anillo en la mano derecha; la credencial de B está al revés; B no conoce la palabra secreta de la familia.
8. **Dos esposos** (real: B; para adultos) — Tu esposo ronca a tu lado (A) y a la vez te escribe desde su turno de noche (B, en la foto que manda). Pistas: A ronca pero su pecho no se mueve; el reloj de A está parado en las 3:00; A tiene tierra en las uñas.
9. **La abuela de los tamales** (real: B) — Hay dos abuelas en la cocina: una amasando (A) y otra en la puerta con el paraguas mojado (B). Pistas: A amasa sin harina en las manos; A tararea una canción que la abuela no se sabe; el vapor de la olla atraviesa a A.
10. **Dos primas** (real: A) — Tu prima se queda a dormir: una en el colchón (A) y otra en la ventana, por fuera, pidiendo que abras (B). Pistas: B no tiene vaho en el vidrio; B lleva la pijama que tu prima dejó en su casa; B sabe tu nombre pero no el de tu mascota.
11. **Dos papás en la nieve** (real: A) — Papá salió a quitar la nieve del carro. Por la ventana ves a papá con la pala (A) y oyes a papá tocando la puerta de atrás (B). Pistas: B no dejó huellas en la nieve; el aliento de B no echa vaho; B pide que abras "antes de que vuelva el otro".
12. **Dos abuelos en la foto de Navidad** (real: A) — Tu abuelo está en el sillón (A) y en la puerta del patio (B), los dos con el suéter de renos. Pistas: los renos del suéter de B miran al otro lado; B no tiene la cicatriz de la ceja; el gato le bufa a B.

## Emitidos
- **1 · Dos mamás** (30/12/2026, `doble1`, 37,2 s, música piano) — real: **B** (la de la cocina con la taza; sorteado B). Pistas contra A: 1) A te llama "¡José Manuel!" (nombre completo) y B "¡Mijo!"; 2) bajo la lámpara A no tiene sombra (visible desde el fotograma 0); 3) preguntas por el perro: B dice "Toby" (dormido a sus pies) y A dice "Canela", la perrita que murió (su foto con moño negro en la pared). Respuesta para el episodio 2: "EL ANTERIOR ERA: B" (A no tenía sombra).
