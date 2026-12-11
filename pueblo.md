# Serie: "EN ESTE PUEBLO…" (desde el 8/12/2026, martes, jueves y sábado a las 21:00)

> Voz y español neutro (narrador es-MX-JorgeNeural; personajes con voces latinas). Ritmo de CLAUDE.md. **Sin "pum pum"**.

## Idea (pedida por Javi, 6/12/2026)
Historias inquietantes de un pueblo inventado con costumbres o reglas extrañas que todos cumplen y nadie explica. Empiezan siempre con "En este pueblo…" y duran **55-60 s** (desde el 11/12/2026; al principio 60-110 s) (formato más largo que el resto del canal). Ejemplo de tono: "En este pueblo, nadie cierra las cortinas por la noche. No es por confianza. Es para que vean que sigues dentro."

## Cambio de Javi (8/12/2026) — OBLIGATORIO desde el episodio 1 rehecho
- **Estilo visual BLOKITOS** (el del piloto "Servidor vacío"): el pueblo es un mundo del juego de bloques inventado "BLOKITOS" — casas, iglesia, plaza, pozo y vecinos hechos de bloques con colores vivos pero de noche, con las piezas de `stick/bloques3d.py` (avatar_bloque, mundo_bloques, plataforma…) más las que hagan falta en `stick/pueblo3d.py` versión bloques. Diseño 100 % propio (mismos LÍMITES que bloques.md: nada de nombres, logos, avatares o interfaces de juegos reales). Sin rótulo de serie arriba a la izquierda (`TITULO = ""`).
- **Música = una pista de la Biblioteca de audio de YouTube** (gratis y sin problemas de derechos), que añade la tarea de subida desde el Editor de YouTube Studio (ver subir_youtube.md). El vídeo se fabrica **SIN música** (`MUSICA = "ninguna"`): solo voz alta y efectos suaves. Javi no tiene que hacer nada: estos vídeos van a la cola como "pendiente", igual que el resto. (Los sonidos de la biblioteca de Shorts solo se pueden poner desde la app del móvil y no se pueden grabar y pegar en el vídeo: daría problemas de derechos.)
- **Narrador más rápido**: `VEL_NARRADOR = 1.18` en el guion (y pausas más cortas). Con eso el episodio queda más cerca de 60-80 s.

## Por qué y riesgo (datos del canal)
- Las historias largas pierden gente: Hilos 2 (77 s) se vio al 41 %. Para que 1-2 min funcione, hay que dar una razón para quedarse **cada 12-15 s**: estructura en 3-5 "cosas" o reglas numeradas que van escalando, y la peor al final.
- Se mide a las 2 semanas: si el % medio visto baja del 35 % o se queda por debajo de 700 visitas, se acorta o se retira (lo decide la tarea de análisis; parrilla.md).

## Aprendizajes de los datos (se actualiza solo; el último manda)
- **6/12/2026**: serie nueva, sin datos propios todavía.
- **07/12/2026 (análisis)**: sin datos propios (se estrena el 8/12). Respaldo de la competencia para el formato largo: "2 vecinas murieron. Solo 1 olía a flores" (93 s, un pueblo con vecinas en traje típico, primera palabra "En Yucatán…") lleva 396 K en 6 días, y "Si Papá Noel te encuentra despierto esta noche… te lleva" (87 s) 345 K en 5 días. Las dos duran ~90 s y enganchan con **un contraste o una urgencia en el título** ("solo una…", "esta noche"). Úsalo: el título y el rótulo del fotograma 0 enfrentan dos cosas o ponen un plazo ("En este pueblo, dos casas no apagan la luz. Solo una tiene a alguien vivo"). En diciembre, una de cada dos costumbres puede ser navideña (posadas, Nochebuena, Misa de Gallo).
- **10/12/2026 (análisis)**: episodio 1 (cortinas, 70 s): **1.025 visitas, 40,3 % se quedaron viendo, 38,0 % visto** (~27 s de 70): por encima del umbral de retirada (35 % visto, 700 visitas) pero por debajo del resto del canal (3AM 45-61 %). Su fotograma 0 son muchos vecinos pequeños de espaldas + la ventana del chat: demasiadas cosas pequeñas, no hay una cara que se vea. Lo que más engancha esta semana en el canal es **una sola cara grande e iluminada** (Papá Noel, 58,3 %). En la competencia, el formato largo sí funciona cuando son varias historias cortas seguidas: "Experiencias perturbadoras en Navidad" 1,1-1,2 M en días con 2 min. Por eso, desde el episodio 3: **fotograma 0 = UN vecino en primer plano (cara ≥ 40 % de la altura) mirando a cámara**, con el pueblo detrás; sin chat ni rótulos pequeños en el fotograma 0; **duración 55-70 s** (no más) y la primera regla antes del segundo 8. Se vuelve a medir el 17/12 con los episodios 2-4.
- **11/12/2026 (revisión)**: **episodio 2 (plato de más, 69 s): 827 visitas, 28,6 % se quedaron viendo y 27,8 % visto** (~19 s de 69), por debajo del umbral de retirada (35 % visto). Ep. 1: 1.028 visitas, 40,4 %, 38,0 % visto. Su fotograma 0 repetía el problema (vecino pequeño, chat, rótulo de 3 líneas). Por eso, OBLIGATORIO desde el episodio 3: **55-60 s como máximo**, 3 reglas (la primera antes del segundo 6), fotograma 0 = un vecino en primer plano con la cara ≥ 40 % de la altura, rótulo de 2 líneas y SIN chat. Si el episodio 3 también baja del 35 % visto, la tarea de análisis propondrá a Javi retirar la serie o pasar a 40-45 s (la franja de 21:00 solo se cambia con su permiso).

## Formato (OBLIGATORIO)
1. **Fotograma 0:** plano oscuro del pueblo con lo más inquietante visible (todas las ventanas iluminadas con alguien mirando, una figura en la plaza, una puerta marcada) y un rótulo grande "EN ESTE PUEBLO…" + la amenaza en 2 líneas cortas.
2. **Primera frase:** "En este pueblo, <la costumbre más rara>." + por qué da miedo, en una línea.
3. **Cuerpo:** 3-5 bloques numerados en pantalla ("1", "2", "3"…), cada uno una costumbre o regla del pueblo y lo que pasa si no la cumples, cada vez peor. Entre bloques, un plano nuevo (calle, iglesia, pozo, plaza, bosque, casas con velas…), nunca el mismo dos veces.
4. **Giro final** que conecta todas las reglas y te mete dentro ("Las reglas no son para protegerte de ellos. Son para que ellos sepan quién es nuevo… y tú acabas de llegar.").
5. **Cierre:** "¿Te quedarías a vivir aquí? Comenta" + "SÍGUEME PARA MÁS".
6. **55-60 s** (desde el 11/12/2026; antes 60-110 s), 8-10 escenas de 5-7 s, 3 reglas numeradas (no 4-5), frases de máx. ~14 palabras, segunda persona o narrador de pueblo. 1-2 diálogos como mucho (vecinos, el alcalde, una voz).
7. Pueblo inventado y sin nombre de país concreto (vale para toda Latinoamérica y España). Nada de gore.

## Título y descripción
- Título: `En este pueblo, <costumbre rara>… y nadie dice por qué 😨 #shorts` (máx. ~70 caracteres; varía el final).
- Descripción: 2 frases + "¿Te quedarías a vivir aquí? 👇" + `\n\n#terror #historiasdeterror #pueblo #misterio #miedo #creepy #animacion #shorts`.

## Técnica
- **Desde el episodio 1 rehecho: piezas BLOKITOS de `stick/bloques3d.py` (sección PUEBLO DE BLOQUES) y SIN `ESTILO` (nada de filtro PS2), como el piloto bloque1.** Antes: motor 3D estilo PS2 (`stick/motor3d.py`, `stick/escenarios3d.py`, `stick/turno3d.py`). Piezas antiguas reutilizables en `stick/pueblo3d.py`: `casa_pueblo(...)`, `calle_pueblo(...)`, `plaza(...)`, `iglesia(...)`, `pozo(...)`, `vecino(...)` (figura quieta mirando), `numero_bloque(img, n)` (número grande para los bloques).
- Prefijo de archivos y EP: `pueblo` · serie en la cola: `pueblo`. `stick/guionpuebloK.py`, `stick/escenaspuebloK.py`; `bash hacer_episodio.sh puebloK` → `videos/pueblo/En_Este_Pueblo_K.mp4` (añade el caso al script).
- `MUSICA = "ninguna"` (ver "Cambio de Javi").

## Banco de ideas (usa la primera sin [HECHA])
1. [HECHA] **Las cortinas abiertas**: nadie las cierra de noche; si ven una cerrada, entran a ver por qué.
2. [HECHA] **El sitio vacío en la mesa**: cada familia pone un plato de más; un día alguien se sienta.
3. **Las campanas a las 3:07**: suenan solas; quien las cuenta y le salen 4 en vez de 3, desaparece.
4. **El censo**: cada año viene alguien a contar a los vecinos… y siempre sale uno más.
5. **Los perros no ladran**: ningún perro ladra nunca; el día que uno ladra, todos se encierran.
6. **No se saluda a los que llegan de noche**: si les respondes, se quedan en tu casa.
7. **El pozo**: se echa una moneda por cada vecino que muere; el pozo devuelve las monedas.
8. **Las fotos de grupo**: nunca se hacen; en la última que se hizo salen dos personas que nadie conocía… y hoy viven en el pueblo.

## Emitidos
- **1 · Las cortinas abiertas** (8/12/2026, 21:00): 4 reglas (los vecinos miran dentro; una vela por persona en Nochebuena; si cierras, el pueblo entero espera fuera; no mires a un vecino a los ojos por el vidrio: mira lo que tienes detrás). Giro: dos velas en tu ventana y vives solo… y alguien a tu espalda cierra la cortina. Rótulo 0: "TODAS ABIERTAS. / MENOS UNA." Música: piano. Piezas nuevas en `stick/pueblo3d.py` (calle, casa, ventana con cortinas/siluetas/velas, iglesia, sala, vecino, habitante, rótulos).
  - **Rehecho el 8/12/2026 en estilo BLOKITOS** (sin música, `VEL_NARRADOR = 1.18`, ~70 s; la música de la Biblioteca de audio la añade la tarea de subida desde el Editor de Studio). Piezas de pueblo de bloques reutilizables en `stick/bloques3d.py` (sección PUEBLO DE BLOQUES): `escena_pueblo_b`, `calle_b`, `casa_b`, `ventana_b` (cortinas, siluetas "v"/"alto", velas), `iglesia_b`, `pozo_b`, `plaza_b`, `sala_b`, `vecino_b` (cara "mirada": ojos que brillan), `habitante_b` (cara "hueca"), `placa`, `numero_juego`, `rotulo_pueblo_b`, `tarjeta_pueblo_b`. Truco de fotograma 0: vecinos de espaldas mirando la casa cerrada… con la cabeza girada del todo hacia la cámara, y el chat del juego hablándote.
- **2 · El plato de más** (10/12/2026, 21:00; idea "El sitio vacío en la mesa"): 4 reglas (cada noche se sirve un plato de más, caliente, que nadie toca —por la mañana aparece limpio y la silla tibia—; a las 21:00 suena la campana y el pueblo calla: "está entrando"; si una familia olvida el plato, a medianoche tocan a su puerta y al día siguiente sobra una silla, que dejan junto al pozo con las demás; si la silla vacía se mueve, no levantes la vista del plato). Giro: en Nochebuena cenas solo y pones su plato; suena la campana, su silla no se mueve… se mueve la tuya, y levantas la vista. "El plato no es para darle de comer: es para que no tenga que elegir." Por la mañana la vecina lleva tu silla al pozo. Rótulo 0: "UN PLATO DE MÁS. / ESTA NOCHE SE SIENTA." (la cosa sentada en la cabecera, mirándote). Sin música, ~69 s. Piezas nuevas en `stick/bloques3d.py` (sección COMEDOR DE BLOQUES): `silla_b`, `plato_b` (con vapor), `comedor_b` (mesa de Nochebuena, familia sentada a los dos lados, silla de más en la cabecera, ventana con vecinos mirando, arbolito), `arbol_b`, `pila_sillas_b`, y la pose `sentado`/`mesa` de `avatar_bloque`.
