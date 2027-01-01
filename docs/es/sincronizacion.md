# Notion y GitHub

El proyecto vive en dos sitios. Cada tipo de contenido tiene **una sola versión oficial**; el otro sitio la enlaza o guarda una copia con versión.

| Contenido | Versión oficial | También en |
| --- | --- | --- |
| Decisiones: aprobadas, pendientes, sustituidas | Notion, base **Decisions** | GitHub, [resumen](decisiones.md) |
| Desarrollo, investigación, ideas | Notion | |
| Diccionario | Notion, base **Dictionary** | GitHub, `dictionary/`, con versión |
| Documentos técnicos: fonología, gramática, palabras, escritura, validación | GitHub, `docs/` | Notion, páginas para leer |
| Manual de aprendizaje | Notion, en español, para aprender | GitHub, [Manual para aprender Kaisu](manual.md), en español y en inglés, generado desde fuentes comprobadas |
| Programas, traductor, comparación con otras lenguas y sus datos | GitHub | Notion, resumen de resultados y una copia del traductor |
| Historial de versiones | GitHub, cambios guardados y `CHANGELOG.md` | |
| Cambios del idioma | Notion, **Decisions**, y `CHANGELOG.md` | |

## No hay sincronización automática

Ningún programa conecta GitHub con Notion. Esa conexión necesitaría guardar en GitHub una llave del espacio privado de Notion, y podría meter una propuesta sin aprobar en la versión oficial. En su lugar hay un procedimiento manual corto y una herramienta que encuentra las diferencias.

Lo que **sí** es automático: con cada envío, GitHub ejecuta las pruebas. Fallan si un ejemplo no es gramatical, si una página está desactualizada, si cambia la forma de una palabra oficial o si la comparación deja de dar el mismo resultado.

## Cómo entra un cambio del idioma

1. **Proponer.** Crea un registro en Decisions con estado *Proposed*. No cambia nada más.
2. **Aprobar.** Lo aprueba el autor. Solo entonces entra.
3. **Notion.** Actualiza la base Dictionary o la página que corresponda.
4. **GitHub.** Para el diccionario, exporta la base en CSV (••• › Exportar › CSV) y ejecuta:
   ```
   python3 tools/sync_dictionary.py export.csv
   python3 tools/sync_dictionary.py export.csv --apply --decision CLD-40
   ```
   La primera orden muestra las diferencias. La segunda las aplica, y **se niega a funcionar sin un número de decisión**. Nunca cambia una forma ni añade o quita palabras: las enumera para hacerlo a mano. Para la gramática, edita `kaisu/grammar.py`, `rules/rules.json` y `docs/source/`.
5. **Reconstruir y probar.**
   ```
   python3 tools/build_dictionary.py
   python3 tools/build_docs.py
   python3 tools/translator/build.py
   python3 tests/run.py
   ```
6. **Registrar.** Añade una línea a `CHANGELOG.md` con el número de la decisión, sube `VERSION`, guarda el cambio y etiqueta la versión.
7. **Cerrar.** En Notion, anota la versión en la decisión y sustituye la copia del traductor si cambió.

Una raíz nueva necesita además una glosa de ejemplo y una definición en español, que la base no contiene.

## Cómo comprobar que coinciden

Exporta la base y ejecuta la primera orden del paso 4. La respuesta debe ser `0 difference(s)`. El 1 de enero de 2027 ambos tenían las mismas 623 raíces y 414 compuestos.

## Números de versión

`MAYOR.MENOR.PARCHE`. **Mayor:** un texto correcto deja de serlo. **Menor:** palabras o reglas nuevas; los textos anteriores siguen siendo correctos. **Parche:** correcciones de documentos, ejemplos o programas que no cambian el idioma.

## Visibilidad

El repositorio es privado. El autor no autorizó expresamente publicar el idioma, así que hacerlo público le corresponde solo a él. Antes conviene elegir una licencia y leer `THIRD_PARTY.md`.
