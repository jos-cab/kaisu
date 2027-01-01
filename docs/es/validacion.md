# Validación

> **Ninguna persona ha probado el idioma.** Los resultados de esta página vienen de programas.

## 1. Cuatro niveles de evidencia

| Nivel | Qué significa | Qué hay hoy |
| --- | --- | --- |
| **Verificado automáticamente** | Un programa comprobó una regla exacta | Fonología, límites, diccionario, gramática de los ejemplos, nombres, números y escritura |
| **Evaluado mediante modelos de IA** | Un modelo tradujo o juzgó. No dice nada seguro sobre personas | La traducción del corpus y las definiciones las hizo la IA que diseñó el idioma. La comprensión solo se evaluó en el prototipo v3 |
| **Revisado por el diseñador** | Alguien del proyecto lo leyó y aprobó | El autor autorizó las decisiones. No consta que haya revisado las entradas una a una |
| **Pendiente de participantes humanos** | Solo lo puede responder una persona | Todo lo de [Pruebas con personas](pruebas-con-personas.md) |

## 2. Pruebas automáticas

`python3 tests/run.py` ejecuta las 111 pruebas. GitHub las repite con cada cambio.

| Archivo | Qué comprueba |
| --- | --- |
| `test_phonology.py` | Inventario, 447 sílabas, secuencias, 199.809 parejas de sílabas y cadenas largas con una sola división |
| `test_dictionary.py` | Campos completos, formas válidas y sin choques, distancia, clases, marcos, ejemplos, relaciones, compuestos e historial |
| `test_grammar.py` | Persona, tiempo, negación, preguntas, orden, unión, relativas, causa, lo que debe rechazarse y todo el corpus |
| `test_names_numbers.py` | 112 nombres, 20.000 al azar, cierre y números de ida y vuelta |
| `test_script.py` | Signos distintos, ida y vuelta, lectura desde la imagen, ocho orientaciones, fuente |
| `test_integration.py` | De la glosa a los signos y vuelta; coherencia entre diccionario, gramática y corpus |
| `test_docs.py` | Cada ejemplo de esta documentación y del manual, y que esté actualizada |
| `test_rules.py` | Las reglas en formato para programas y sus ejemplos |
| `test_translator.py` | El traductor: su analizador coincide con el oficial, lo que da siempre es gramatical, la capa de significado no pierde nada y ningún motor puede inventar palabras |
| `test_voice.py` | Los sonidos del sitio son los de la fonología oficial, y hay una toma grabada para cada sílaba y cada palabra |
| `test_site.py` | El sitio: enlaces, ejemplos válidos, signos iguales a los oficiales, diccionario completo, nada privado |
| `test_benchmarks.py` | Las entradas congeladas de la comparación no cambiaron y sus resultados se repiten |

`node tests/browser.mjs` prueba el sitio en un navegador: buscar, traducir, oír, los ejercicios, el teclado, sin conexión y la accesibilidad que un programa puede comprobar. Se ejecuta en Chromium antes de cada publicación, y aparte en los motores de Firefox y Safari.

## 3. Eficiencia

### La comparación principal

218 mensajes en catorce categorías, siete lenguas, con traducciones humanas publicadas en seis de ellas. El protocolo se escribió antes de traducir. Total de Kaisu frente a cada lengua; negativo es más corto. Entre corchetes, intervalo del 95 %.

| Frente a | Sílabas | Sonidos | Caracteres |
| --- | --- | --- | --- |
| Inglés | **−13,4 %** [−16,4, −10,2] | −2,1 % [−5,4, +1,3], sin diferencia clara | −13,6 % |
| Español | −39,1 % | −24,1 % | −19,9 % |
| Chino mandarín | −20,2 % | −12,0 % | **+161,6 %**, mucho más largo |
| Turco | −37,6 % | −22,2 % | −12,6 % |
| Vietnamita | −10,1 % | −7,4 % | −16,7 % |
| Esperanto | −36,8 % | −22,1 % | −15,4 % |

Resultados por categoría, método y límites: [informe](../../benchmarks/REPORT.md), en inglés.

### Las medidas anteriores

Se hicieron al diseñar la versión 1.0, con otras oraciones más largas y formales. Parte de ellas vienen de charlas cuya licencia no permite publicarlas aquí, así que estas cifras **no se pueden repetir solo con este repositorio**. Frente a otras lenguas, en sílabas.

| Comparación | A ciegas, 91 oraciones | Regresión, 390 oraciones |
| --- | --- | --- |
| Inglés, todo | **−20,9 %** [−24,6, −16,6] | −20,5 % [−22,7, −18,3] |
| Inglés, cotidiano | −13,2 % [−18,1, −7,9] | −15,8 % [−18,0, −13,6] |
| Inglés, formal | −25,8 % [−31,2, −20,1] | −23,8 % [−27,2, −20,3] |
| Español | −42,7 % | −44,5 % |
| Esperanto | −40,9 % | −40,3 % |
| Sonidos, frente al inglés | −11,0 % | −11,0 % |

- La muestra a ciegas se sorteó **después** de congelar el idioma. Su primera traducción, sin ninguna corrección, da −20,7 %; la cifra de la tabla incluye las correcciones posteriores, explicadas en el registro del proyecto.
- El corpus de regresión sirvió para diseñar: su cifra **no** es una prueba independiente.
- Si cada nombre llevara la marca **nisu**, el ahorro a ciegas sería −13,5 %.

| | Idioma anterior (CLD-18) | Prototipo v3 | Versión 1.0 |
| --- | --- | --- | --- |
| Sílabas en 24 oraciones comunes | 557 | 142 | 144 |
| Frente al inglés, muestra a ciegas de cada versión | no medido | −20,5 % | −20,9 % |
| Cotidiano, muestra a ciegas de cada versión | no medido | −17,7 % | −13,2 % |
| Raíces | 185 | 1.188, sin definir | 623, definidas |
| Oraciones con una sola estructura posible | todas | ninguna | 72 % de las unidades; con la regla de unión, todas |

Las muestras a ciegas del prototipo y de la 1.0 son distintas, así que esas cifras se comparan con cautela. En lo cotidiano la 1.0 ahorra menos que lo que se midió en el prototipo.

## 4. Claridad

- **Estructuras posibles sin la regla de unión**, a ciegas: mediana 1, media 2,26, máximo 50. Con la regla, siempre una.
- **Omitir li** no aumentó las estructuras en ninguna de las 25 unidades medidas.
- **Ruido, simulado con un oyente ideal:**

| Palabras recuperadas, a ciegas | Sin ruido | Ruido 0,1 | Ruido 0,2 |
| --- | --- | --- | --- |
| Este idioma | 99,7 % | 94,3 % | 89,3 % |
| Este idioma, sin oír la *s* | 99,3 % | 93,9 % | 88,0 % |
| Inglés | 99,6 % | 96,1 % | 91,4 % |

Con ruido, el idioma sale **algo peor que el inglés**. Es el precio de las palabras cortas.

## 5. Límites

1. Tradujo al idioma la misma IA que lo diseñó, conociendo la meta. Vale para las dos medidas. En el prototipo, dos traductores independientes ahorraron menos: −13,7 % y −12,4 %. Con la 1.0 no se ha repetido.
2. Menos sílabas no es lo mismo que menos tiempo: la velocidad real se desconoce.
3. Dos consonantes iguales en un límite podrían fundirse: 2,8 % de los límites, en 18 de 91 oraciones.
4. Las frecuencias vienen del inglés.
5. Las glosas en español las escribió y revisó una IA.
6. Un programa dice si una oración sigue las reglas, no si se entiende.
7. Hay pocas oraciones de cada tipo: las cifras por categoría son orientativas.
8. El analizador es más tolerante que la regla en un punto: acepta **hjan** junto a «dónde» o «qué», donde la regla pide no ponerla. No puede distinguirlo de una pregunta indirecta.
