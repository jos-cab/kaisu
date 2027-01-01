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
| Definición | El significado exacto, en español y en inglés |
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

## 6. Historial

`dictionary/history.csv` guarda 1.431 entradas: las 188 raíces, 47 marcas y 8 etiquetas de la versión anterior, y las 1.188 raíces del prototipo, cada una con su expresión actual.
