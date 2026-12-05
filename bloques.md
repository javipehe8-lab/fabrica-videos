# Serie piloto: "SERVIDOR VACÍO" (estilo juego de bloques, desde el 5/12/2026)

> Voz y español neutro como el resto del canal (narrador es-MX-JorgeNeural; voces de personajes latinas). Ritmo de CLAUDE.md. **Sin "pum pum"** (nada de bombos ni golpes repetidos).

## Idea
Terror dentro de un videojuego online de bloques: muñecos cuadrados de colores vivos, mundos de bloques, plataformas flotantes, chat del juego en pantalla. El nicho de "historias de terror de juegos de bloques" en Shorts mueve muchísimas visitas en español. Javi quiere probarlo.

## LÍMITES (OBLIGATORIO)
- Diseño 100 % PROPIO. NUNCA uses el nombre, logo, interfaz, sonidos, avatares o personajes de ningún juego real (nada de "Roblox", "Minecraft", ni sus colores de avatar por defecto, ni su "oof", ni sus menús). Ni en el vídeo, ni en el título, ni en la descripción, ni en los hashtags.
- El juego de la historia es inventado: se llama **"BLOKITOS"** (logo propio: letras de bloques de colores).
- Avatares propios: cabeza cúbica con cara dibujada sencilla (ojos de puntos, boca de línea), cuerpo de bloques, colores elegidos por episodio (naranja/gris, rosa/negro, verde lima/morado…). El "intruso" o la amenaza: un avatar con algo MAL (sin cara, cara que sonríe demasiado, que no anima al andar, nombre de usuario con números raros, siempre de pie mirando).

## Formato
1. Fotograma 0: el avatar-amenaza visible en primer plano dentro del mundo de bloques (ambiente oscuro o de noche dentro del juego), con un mensaje del chat del juego en pantalla que da miedo (ej.: `[???]: ya sé dónde vives`).
2. Primera frase = la situación entera en segunda persona ("Entras a tu servidor a las 3 de la mañana… y hay alguien que no invitaste.").
3. 8 escenas, 35-42 s. Mezcla de planos del mundo de bloques (3D) y del chat del juego (texto tipo burbujas, nombres de usuario de colores).
4. Giro que sale del juego a la vida real (ej.: el avatar sabe algo que solo sabrías tú; tu cámara se enciende; tu nombre de usuario aparece desconectado… y sigues jugando).
5. Final: regla en grande ("Si alguien entra a tu servidor vacío… no le escribas") + "SÍGUEME PARA MÁS".

## Música
- Estilo nuevo `phonk` en `sonido.py`: cencerro (cowbell) en melodía menor con reverb, bajo 808 que se desliza (glide) en notas largas, charles rápidos; **sin bombo**. Volumen por debajo de la voz.

## Técnica
- Motor 3D estilo PS2 (`stick/motor3d.py`, kit `stick/escenarios3d.py`) pero con paleta de colores vivos y saturados (no gris PS2) y sin bruma pesada. Añade en `escenarios3d.py` (o en un módulo nuevo `stick/bloques3d.py`) piezas reutilizables: `avatar_bloque(colores, cara, pose)`, `plataforma(...)`, `mundo_bloques(...)`, `chat_juego(img, mensajes)`, `logo_blokitos(img, ...)`.
- Prefijo de archivos y EP: `bloque` · serie en la cola: `bloques`. Archivos `stick/guionbloqueK.py`, `stick/escenasbloqueK.py`; `bash hacer_episodio.sh bloqueK` → `videos/bloques/Bloques_K.mp4` (añade el caso al script).
- Título: `Si un jugador entra a tu servidor vacío… no le escribas 😨 #shorts` (situación + regla, máx. ~70 caracteres). Descripción: 2 frases + pregunta + `\n\n#terror #historiasdeterror #videojuegos #gamer #miedo #creepy #animacion #shorts`.

## Banco
1. [HECHA] **Servidor vacío**: a las 3AM entra un jugador sin cara a tu servidor privado; no se mueve, solo escribe tu nombre real.
2. **El amigo que no se desconecta**: tu mejor amigo murió hace un mes; su avatar sigue conectado y hoy te invitó a jugar.
3. **El mapa de tu casa**: alguien construyó en el juego una copia exacta de tu casa… con una habitación que tú no tienes.
4. **El avatar que te copia**: un jugador con tu mismo avatar entra y hace todo lo que tú haces en la vida real.
5. **Mensaje del servidor**: "Este servidor se cerrará cuando te duermas."

## Emitidos
- **5/12/2026 · Bloques 1 — "Servidor vacío"** (piloto, `videos/bloques/Bloques_1.mp4`): a las 3 entra a tu servidor privado un jugador sin cara (`0000000`); te contesta con tu nombre real; "Bonito cuarto" y se enciende tu cámara; su cara pasa a ser la tuya, en vivo. Regla: "Si alguien entra a tu servidor vacío… no le escribas". Música "phonk". Estado: en revisión (Javi tiene que aprobarlo).
