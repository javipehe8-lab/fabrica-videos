# Subir a YouTube desde el Chrome de Javi (sustituye a Metricool desde el 14/11/2026)

Metricool gratis solo deja 20 publicaciones al mes, y se agotaron. Ahora los vídeos se suben **directamente a YouTube Studio** con Claude en Chrome (el Chrome de Javi, con la sesión de YouTube abierta en el canal "Historias de las 3AM"), y se programan con el programador del propio YouTube.

- Las tareas que **fabrican** vídeos (Turno de noche, Si oyes esto a las 3AM) ya NO usan Metricool: al terminar, añaden el vídeo a `cola_youtube.json` con `"estado": "pendiente"` (serie, parte, video, titulo, descripcion) y hacen commit y push.
- La tarea de **subida** (cada día a las 17:47; necesita el ordenador de Javi encendido con la app de Claude y Chrome abiertos) sube todo lo pendiente. Si un día el ordenador está apagado, no pasa nada: al día siguiente sube lo atrasado y lo reparte en los siguientes días libres.

## Cómo asignar fecha a cada vídeo pendiente
- Hora fija por serie: `cola_youtube.json["horas"]` (3am → 19:00, turno → 23:00, reglas → 23:00, hora de España).
- **turno y reglas comparten la franja de las 23:00**: cuentan como UNA sola serie a efectos de días (nunca dos vídeos a las 23:00 el mismo día). Primero van los "turno" pendientes; "reglas" después. Turno de noche terminó en la Parte 12 (24/11); desde el 25/11 la franja es de Reglas.
- **leyendas (desde el 3/12/2026) sustituye a reglas en la franja de las 23:00, mismos días (martes, jueves y sábado)**: reglas, turno y leyendas cuentan como UNA sola serie a efectos de días (nunca dos vídeos a las 23:00 el mismo día); primero se programan los "reglas" pendientes y después los "leyendas".
- **doble ("¿Cuál es el de verdad?", desde el 28/12/2026) sustituye a leyendas en la franja de las 23:00, mismos días (martes, jueves y sábado)**: reglas, turno, leyendas y doble cuentan como UNA sola serie a efectos de días (nunca dos vídeos a las 23:00 el mismo día); primero se programan los "leyendas" pendientes (la Leyenda 13, la última) y después los "doble".
- **Días por serie (desde el 28/11/2026, `cola_youtube.json["dias"]`)**: 3am todos los días; **reglas solo martes, jueves y sábado** (23:00); **hilos lunes, miércoles, viernes y domingo** (21:00). Al buscar el primer día libre de esas series, salta los días que no les tocan.
- **NUNCA subas dos veces el mismo vídeo** (aunque la primera copia esté en privado): YouTube trata la segunda como duplicada y no la enseña en el feed (pasó con Reglas 1: 9 visualizaciones). Antes de subir, busca en Contenido si ya hay un vídeo con ese título; si lo hay, márcalo "programado" en la cola con su enlace y no lo subas.
- En la descripción, después de escribir el último hashtag, pulsa Escape: el autocompletado de hashtags de YouTube puede cambiar "#shorts" por "#shortsfunny".
- Si un vídeo tiene `"no_antes": "AAAA-MM-DD"`, no lo programes antes de ese día.
- Cada serie publica como mucho un vídeo al día. Para cada serie, en orden de parte, el primer día libre a partir de hoy (si la hora de hoy ya pasó o falta menos de 1 hora, desde mañana), sin repetir un día que ya tenga un vídeo "programado" de esa serie (o de su franja) en la cola.

## Procedimiento en Chrome (probado el 14/11/2026)
Carga las herramientas de Claude en Chrome en UNA llamada a ToolSearch (tabs_context_mcp, tabs_create_mcp, tabs_close_mcp, navigate, computer, find, javascript_tool, browser_batch). Luego:
1. `tabs_context_mcp` (createIfEmpty) → abre una pestaña nueva → `https://studio.youtube.com`. Comprueba en una captura que el canal es "Historias de las 3AM". Si pide iniciar sesión, PARA y avisa a Javi (nunca escribas contraseñas).
2. Para cada vídeo pendiente:
   a. Con `javascript_tool`, descarga el vídeo y mételo en el diálogo de subida (no hace falta tenerlo en el ordenador):
      ```js
      const r = await fetch('https://raw.githubusercontent.com/javipehe8-lab/fabrica-videos/main/<video>');
      window.__v = await r.blob();
      document.querySelector('#upload-icon').click();
      await new Promise(r => setTimeout(r, 2500));
      const inp = document.querySelector('input[type=file]');
      const dt = new DataTransfer(); dt.items.add(new File([window.__v], '<nombre>.mp4', {type: 'video/mp4'}));
      inp.files = dt.files; inp.dispatchEvent(new Event('change', {bubbles: true}));
      'ok ' + window.__v.size
      ```
   b. Título: clic en el cuadro del título, `ctrl+a` y escribe el título. Descripción: busca el cuadro con `find` ("textbox de descripción 'Cuenta a los usuarios de qué va tu vídeo'") y haz clic en su ref (NO por coordenadas: el 14/11 cuatro vídeos se quedaron sin descripción por eso), escríbela y comprueba con una captura que el texto está dentro. Clic en una zona vacía para cerrar las sugerencias de hashtags.
   c. `find` "radio 'No, no está creado para niños'" → `scroll_to` + clic. OBLIGATORIO.
   d. "Siguiente" tres veces (esperando ~2 s entre clics) hasta "Visibilidad".
   e. Abre "Programar". Clic en la fecha → elige el día en el calendario. Clic en la hora → `ctrl+a` → escribe "HH:MM" → Enter. **Comprueba con zoom que fecha y hora son las correctas** antes de seguir (a veces la hora se queda en 0:00: repítelo).
   f. Pulsa "Programar". En el diálogo "Se ha programado la publicación" anota el enlace (youtube.com/shorts/…) y ciérralo.
   g. En `cola_youtube.json` pon ese vídeo a `"estado": "programado"`, con `"fecha"` y `"url"`.
3. Si algo no responde tras 2-3 intentos, no insistas: deja el vídeo como pendiente y sigue con el siguiente. Cierra las pestañas que abriste.
4. Haz commit y push de `cola_youtube.json` (desde la nube) y avisa a Javi con la lista de lo programado (título, fecha y enlace).

Coordenadas orientativas del diálogo en la ventana de Javi (1568x653): "Siguiente"/"Programar" ≈ (1118, 585); apartado "Programar" ≈ (833, 477); fecha ≈ (517, 405); hora ≈ (642, 405). Si la ventana cambia de tamaño, guíate por una captura.

Notas del 28/12/2026: en la página de Contenido no existe `#upload-icon` (usa "Crear" → menuitem "Subir vídeos" y luego mete el archivo con el mismo JS). **NO pulses Escape en el diálogo de subida: lo cierra** (si pasa, el borrador queda guardado: búscalo en el buscador del canal por el título y ábrelo, NO lo vuelvas a subir); para cerrar sugerencias, clic en una zona vacía. Al pulsar "Programar" puede salir "Aún estamos comprobando tu contenido" → "Entendido". El canal ahora se llama "No Te Gires".

El primer comentario NO se puede programar desde Studio (solo se puede comentar tras publicar): de momento se omite.

- **Segundo 3AM (desde el 4/12/2026)**: "3am" tiene DOS franjas: 19:00 todos los días y además 21:00 los lunes, miércoles y viernes (`cola_youtube.json["dias"]["3am_21"]`). Los "3am" pendientes se reparten por orden en la primera franja libre de las dos (sin dejar huecos a las 19:00). "hilos" solo sale los domingos a las 21:00.

- **pueblo (desde el 8/12/2026)**: martes, jueves y sábado a las 21:00. **bloques**: solo se sube si su estado es "pendiente" (los "revisar" esperan a Javi); va en la primera franja de 21:00 libre.


- **Música de "pueblo" (desde el 8/12/2026)**: los vídeos de la serie "pueblo" vienen SIN música. Después de programarlos (y cuando YouTube termine de procesarlos), ábrelo en https://studio.youtube.com/video/<ID>/editor → "Empezar" si sale → "Audio" (+) → en "Buscar o filtrar biblioteca" escribe "phonk" (si ya se usó la primera pista, prueba la siguiente o busca "dark") → pulsa "+" en la pista elegida (evita repetir la del episodio anterior; apunta el nombre en cola_youtube.json, campo "musica") → baja el volumen/mezcla de la pista para que la VOZ se oiga claramente por encima → "Guardar" (y confirma). Pistas ya vistas en la biblioteca con "phonk": Music of Ecstasy (Phonk), Musica Eletronica Pesada, Digifunk, Fog Mist. Si el editor falla 2 veces, deja el vídeo como está (se publica sin música) y avisa a Javi.
  - Detalles probados el 8/12/2026: en el editor, "Audio" (+) → buscador "Buscar o filtrar biblioteca" → escribe "phonk" + Intro → pasa el ratón por la pista y pulsa su botón "Añadir" (find: 'Añadir' in "<nombre de la pista>"). La pista aparece en la línea de tiempo: pulsa sus "⋮" (a la derecha de la pista) → "Nivel de mezcla": arrastra el control hacia la izquierda hasta ~1/3 (que se oiga más la voz) → Escape → "Guardar" → marca "Soy consciente de que estos cambios son permanentes" → "Confirmar cambios". YouTube tarda de minutos a horas en aplicarlo; mientras, el vídeo sigue sin música (no pasa nada).
