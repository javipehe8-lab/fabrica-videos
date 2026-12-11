# Parrilla del canal "No Te Gires" (la mantiene la tarea de análisis; las tareas de producción la leen)

| Franja | Días | Serie actual | Archivo de reglas | Desde |
|---|---|---|---|---|
| 19:00 | todos | Si oyes esto a las 3AM | tres_am.md | 31/10/2026 |
| 21:00 | lun, mié, vie | **Si oyes esto a las 3AM (2.º episodio del día)** | tres_am.md | 4/12/2026 |
| 21:00 | mar, jue, sáb | **En este pueblo…** (55-60 s desde el 11/12, a prueba) | pueblo.md | 8/12/2026 |
| 21:00 | dom | Hilos Malditos (a prueba) | hilos.md | 26/11/2026; desde el 4/12 solo domingos |
| 23:00 | mar, jue, sáb | **Leyendas** | leyendas.md | 3/12/2026 (antes Reglas, reglas.md) |

## Cómo se cambia un formato (autonomía de la tarea de análisis)
- Solo la franja de las **23:00** la puede cambiar sola la tarea de análisis: la tarea que fabrica esa franja lee esta tabla y hace un episodio de la serie que ponga aquí.
- Se cambia un formato cuando, con **al menos 6 episodios y 2 semanas de datos**, retiene claramente peor que el resto del canal ("se quedaron viendo" y % medio visto) y hay un formato mejor respaldado por datos (los Shorts de terror en español que más visitas tienen esa semana y lo que funciona en el canal).
- Para cambiarlo: crea `<serie>.md` con el mismo esquema que leyendas.md (voz, por qué existe con datos, aprendizajes, formato, título/descripción, técnica, banco de 12+ ideas), añade su caso en `hacer_episodio.sh`, sus `horas`/`dias` en `cola_youtube.json` y la regla de franja en `subir_youtube.md`, y actualiza esta tabla con la fecha. La serie retirada no se borra (sus vídeos siguen publicados).
- Las franjas de 19:00 y 21:00 solo se cambian con permiso de Javi: la tarea de análisis se lo propone con los datos.

## Cambios
- **03/12/2026**: Hilos Malditos baja a 1 por semana (domingo): Hilos 3 (59 s) 190 visitas y 32,7 % se quedaron viendo; Hilos 4, 378 el primer día. 3AM es lo que mejor funciona (Palabra secreta: 2.798 visitas, 66,8 % se quedaron viendo, 75 % visto), así que lunes, miércoles y viernes a las 21:00 sale un segundo 3AM. Si los 2 próximos Hilos siguen por debajo de 45 % "se quedaron viendo" y 700 visitas, se retira y el domingo también pasa a 3AM.
- **03/12/2026 (análisis)**: sin cambio de formato a las 23:00 (Leyendas se estrena hoy; hacen falta 6 episodios y 2 semanas de datos). Hilos 4 también quedó bajo el umbral (365 visitas, 32,7 %); la prueba sigue con Hilos 5 y 6 como se decidió.
- **06/12/2026**: Javi pide historias "En este pueblo…" de 1-2 min: nueva serie a prueba en la franja libre de 21:00 (mar/jue/sáb). Piloto "Servidor vacío" (bloques) publicado; si funciona, se le busca franja.
- **07/12/2026 (análisis)**: sin cambio de formato a las 23:00: Leyendas lleva 4 episodios y 4 días (hacen falta 6 y 2 semanas); engancha como 3AM (52-53 %) pero retiene menos (48-55 % visto) → baja a 30-38 s y especial Navidad hasta el 6/1. Hilos 5 sale el 13/12: la prueba de retirada sigue con Hilos 5 y 6.
- **10/12/2026 (análisis)**: sin cambio de formato a las 23:00: Leyendas lleva 5 episodios y 1 semana (hacen falta 6 y 2 semanas → se decide el 17/12). Alerta: El Hombre del Saco 317 visitas y 29,6 % se quedaron viendo (el peor del canal); Silbón 51,8 % y Pascualita 53,6 % aguantan. Si Lechuza y Misa también quedan por debajo de 45 %, el 17/12 se sustituye. Pueblo 1: 1.025 visitas, 38 % visto (sobre el umbral de 35 %): sigue a prueba.
- **11/12/2026 (revisión)**: Pueblo 2: 827 visitas, 28,6 % se quedaron viendo, 27,8 % visto (bajo el umbral de 35 %): se acorta a 55-60 s y 3 reglas desde el episodio 3; si el 3 sigue por debajo, se propone a Javi retirarlo. Leyendas: La Lechuza 1.033 visitas, 45,3 % (justo sobre el 45 %); la decisión de la franja de 23:00 sigue para el 17/12.
