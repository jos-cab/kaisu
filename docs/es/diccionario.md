# Guía del diccionario

- **Para leer:** [Diccionario completo](diccionario-completo.md), con las 623 raíces y los 414 compuestos fijados.
- **Para buscar y navegar:** abre `tools/translator/kaisu.html` en un navegador. Busca por palabra o por significado, filtra por clase y campo, y salta entre palabras relacionadas. Funciona sin conexión.
- **Desde la terminal:** `python3 -m kaisu search agua`, en español, en inglés o en Kaisu.
- **Para programas:** `dictionary/dictionary.json`. Se genera desde `dictionary/roots.csv` y `dictionary/compounds.csv`.

## 1. Qué dice cada entrada

| Campo | Contenido |
| --- | --- |
| Forma y pronunciación | Cómo se escribe y suena |
| Glosa | Su nombre en inglés, único. Solo es una etiqueta: **manda la definición** |
| Clase | Qué papel hace en la oración |
| Marco | Solo en eventos y algunas cualidades: qué puede ir detrás |
| Definición | El significado exacto, en español y en inglés. Un compuesto solo la lleva si una decisión fijó su alcance |
| Español | Las palabras españolas que mejor corresponden |
| Ejemplo | Una oración comprobada por el analizador |
| Relaciones | `~` cercana, `!` opuesta |
| Frecuencia | Usos estimados por millón de palabras: decidió el largo |

## 2. Clases

Cada raíz tiene **una sola clase**.

| Clase | Raíces | Qué hace |
| --- | --- | --- |
| T cosa | 242 | Sujeto, objeto, o descripción de otra cosa |
| E evento | 200 | Lo que pasa o se hace. También puede ser cosa: «nadar es bueno» |
| Q cualidad | 85 | Describe una cosa, dice cómo es el sujeto, o cómo se hace algo |
| P palabra de enlace | 27 | Lugar, tiempo, causa, compañía… |
| K cantidad o puntero | 17 | Todo, algún, mucho, este, ese… |
| N número | 16 | |
| A adverbio | 12 | Ya, todavía, siempre, solo, quizás… |
| D circunstancia | 9 | Aquí, ahora, dónde, cuándo… |
| I interjección | 4 | Sí, oye, por favor, adiós |
| C conjunción | 3 | Y, o, pero |
| M marca | 3 | Pregunta, presentar un nombre, cerrar |
| O formador | 2 | «De» y «contrario» |
| W pregunta | 2 | Qué, quién |
| X negación | 1 | No |

Aparte están las 30 sílabas de persona y tiempo.

## 3. Marcos

Las letras se explican en la [gramática, sección 5](gramatica.md#5-los-eventos). Una raíz con varias letras admite varias construcciones: **col** tiene *tc*, así que se sabe **algo** o se sabe **que** algo pasa.

Un evento sin la letra *t* no lleva objeto, salvo *i*, donde el objeto significa causar.

## 4. Cómo se eligieron las formas

Se asignaron todas a la vez, mirando el inventario entero:

1. Las 340 raíces más frecuentes reciben una sílaba; las demás, dos.
2. Ninguna pareja cercana en significado se distingue solo por un contraste débil.
3. Entre todo lo permitido, se buscó que las palabras frecuentes y cercanas se confundan lo menos posible, según datos publicados de confusión de sonidos.
4. Se evitan sílabas ofensivas en lenguas muy habladas.

Es la mejor solución encontrada, **no** un óptimo demostrado. No hay relación entre sonido y significado: dos palabras parecidas no son parientes.

Quedan sin usar 63 formas de una sílaba. Según el campo de la palabra nueva, cumplen la distancia mínima entre 35 y 63; para un objeto, 57. De dos sílabas, para un objeto, 9.186.

## 5. Añadir o cambiar una palabra

La base **Dictionary** de Notion es la versión oficial; aquí hay una copia con versión. Ningún cambio entra sin una decisión aprobada.

1. Busca si una raíz, regla o compuesto ya lo dice.
2. Si no, sigue el criterio de [Palabras, sección 1](palabras.md#cuándo-crear-una-raíz).
3. Pide una forma libre: `python3 tools/free_forms.py --field object --near table,seat`.
4. Registra la decisión en Notion y, cuando esté aprobada, añade la entrada a la base.
5. Sigue el procedimiento de [Notion y GitHub](sincronizacion.md) para traerla aquí.

Una forma asignada **no se cambia ni se reutiliza**. Una prueba automática lo vigila con la lista `tests/forms-1.0.tsv`.

### Cómo se juzga un significado dudoso

Tres preguntas, en este orden (CLD-43):

1. **Partes.** ¿El significado se desprende razonablemente de las partes del compuesto?
2. **Intención.** ¿Hay una decisión, una explicación o un antecedente que lo justifique?
3. **Uso.** ¿Hay ejemplos o textos oficiales que lo respalden?

La conclusión es una de tres: **conservar**, si tiene fundamento; **corregir**, si hay pruebas de que es erróneo o demasiado amplio; o **dejar pendiente**, si las pruebas no alcanzan. Que el español y el inglés digan cosas distintas es una razón para mirar, pero **no basta para cambiar nada**: dos idiomas no reparten los significados igual.

Un caso pendiente se cierra con una prueba nueva o con una decisión del autor. Entonces figura como **decidido**: es un significado que se adopta desde ese día, no uno que el historial confirme.

## 6. Historial

`dictionary/history.csv` guarda 1.431 entradas: las 188 raíces, 47 marcas y 8 etiquetas de la versión anterior, y las 1.188 raíces del prototipo, cada una con su expresión actual.

`dictionary/meaning-history.csv` guarda los significados revisados, con lo que decían antes:

| Compuesto | Antes | Después | Conclusión | Por qué | Decisión |
| --- | --- | --- | --- | --- | --- |
| **hwen-junsi** | almuerzo, cena | cena | Corregido, 1.0.2 | La palabra nombra una parte del día. Ningún motivo escrito ni texto oficial incluye el almuerzo. | CLD-42 |
| **nal-gjal** | cruel, tacaño | cruel | Corregido, 1.0.3 | «Tacaño» no es lo contrario de «agradable y bueno con los demás». La raíz anterior solo decía «cruel», y un texto oficial dice «tacaño» de otra manera: nal-caun jan, con lo contrario de «dar». | CLD-44 |
| **jain-lai** | hacer bien, lograr | hacer bien | Corregido, 1.0.3 | «Lograr» no sale de «hacer» y «bien». No hay ningún motivo escrito, y la definición oficial de jel ya lo dice: «lograr lo que se intentaba». | CLD-45 |
| **mjak-mjau** | hecho, verdad | hecho | Corregido, 1.0.3 | El historial separa las dos ideas: «hecho» aquí y «verdad» en waun-mjau. Los textos oficiales dicen «verdad» con la segunda. «Una verdad», como cosa cierta, es un hecho. | CLD-46 |
| **poisan-nelsil** | manta, sábana | manta, sábana | Conservado, 1.0.3 | Las dos son telas para la cama. «Manta» viene de la raíz anterior; «sábana» se apoya solo en las partes, pero nada la contradice. | CLD-43 |
| **pju-nain** | factura, recibo | factura, recibo | Conservado, 1.0.3 | Un papel sobre un pago. La factura está en la raíz anterior y en un texto oficial. Otro llama pju-nain-poi al sello, un papel que muestra un pago, como el recibo. | CLD-43 |
| **pjan-bjan** | llamar por teléfono, transmitir | llamar por teléfono, transmitir | Pendiente, 1.0.3 | «Hablar» y «máquina» admiten los dos sentidos, y no hay motivo escrito, raíz anterior ni texto que elija uno. Para el teléfono ya está hjok, pero eso no prueba que aquí sobre. | CLD-47 |
| **pjan-bjan** | llamar por teléfono, transmitir | transmitir, emitir un mensaje hablado | Decidido, 1.0.4 | Decisión nueva del autor, no un significado confirmado por el historial. «Hablar» y «máquina» apuntan a transmitir el habla por un medio técnico, y hjok ya dice «llamar por teléfono». Solo voz o mensajes hablados, no datos en general. | CLD-47 |
