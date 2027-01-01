# La voz

El sitio dice en voz alta cualquier palabra o frase de Kaisu. No usa la voz en español del sistema: leería la *j*, la *g*, la *h* o la *c* según la ortografía española. Cada sonido sale de la [fonología oficial](fonologia.md).

> **Es una voz sintética, no de una persona que hable Kaisu.** Sirve para saber cómo suena cada letra y dónde se divide cada palabra. No es un modelo de acento ni de entonación.

## De la letra al sonido

`site/js/voice/phonetics.js` repite las reglas de `kaisu/phonology.py`, y una prueba automática comprueba que las dos coinciden en todo el diccionario. Para un texto da:

1. palabras, con las partes de cada compuesto por separado;
2. sílabas;
3. sonidos, en el alfabeto fonético internacional;
4. fuerza en la primera sílaba, que es un consejo de la norma;
5. pausas según la puntuación. La melodía no cambia en las preguntas: en Kaisu nunca significa nada.

## Dos voces

| | Voz grabada por piezas | Sintetizador por formantes |
| --- | --- | --- |
| Uso | La normal | Reserva, y se puede elegir |
| Qué es | 1.429 tomas cortas de las 447 sílabas, las partes internas con *s* y las palabras de dos sílabas. Se hicieron con una voz neuronal libre a la que se le dieron **sonidos**, no letras | Un programa que calcula la onda a partir de las frecuencias de cada sonido |
| Suena | Bastante natural | Artificial |
| Tamaño | 4,5 MB en total; se descarga solo lo que hace falta | 12 KB |
| Sin conexión | Lo ya escuchado, o todo si se descarga desde [Sonidos](https://jos-cab.github.io/kaisu/pronunciacion/#sin-conexion) | Siempre |

Ninguna necesita servidor, llave ni pago, y ningún texto sale del dispositivo.

## Qué tan fiel es

Se midió con un reconocedor automático de sonidos que no conoce Kaisu. Para cada toma se miró en qué puesto quedaba la unidad correcta entre todas las posibles: 447 sílabas, o las palabras de su tipo.

| Unidad correcta | En primer lugar | Entre las 3 primeras | Entre las 10 primeras |
| --- | ---: | ---: | ---: |
| Voz grabada, dentro de una frase | 89 % | 97 % | 99,7 % |
| Voz grabada, sola o al final | 63 % | 92 % | 99 % |
| Formantes, dentro de una frase | 37 a 39 % | 61 a 66 % | 79 a 83 % |
| Formantes, al final | 30 % | 49 % | 69 % |

Hay que leerlo con cuidado:

- De cada unidad se guardó la mejor de varias tomas según ese mismo reconocedor, así que las cifras son **optimistas**.
- El reconocedor falla más al final de una frase y con los diptongos, también con voces humanas.
- **Nadie ha comprobado con oyentes** si se entiende.

## Sonidos que no salen del todo bien

| Sonido | Qué pasa |
| --- | --- |
| *g* al principio | A veces suena débil, cerca de *d* o de *b*. Es la consonante más floja de la voz |
| *ain, aun, oin* | La *n* final puede quedar tapada por el diptongo |
| *h* | Suena como una jota suave, que la norma admite. No es el soplo de la *h* inglesa |
| *p, t, k* finales de sílaba | Solo existe *k*, y es breve |
| Dos consonantes iguales seguidas | Se dicen las dos, separadas por una pausa mínima. Una persona las alargaría |
| Frases | Son palabras unidas. El ritmo es más parejo que el de una persona |
| Nombres propios largos | Se arman con sílabas sueltas, y el reproductor lo avisa |

La lista de tomas dudosas está en `site/audio/check.json`.

## Cambiar de voz

Una voz es un objeto con un nombre y una función `render`, que recibe palabras con sus sonidos y devuelve una onda. Se añade con `register()` en `site/js/voice/voice.js`. La interfaz no cambia. Lo que más mejoraría el sitio es **una persona que grabe las 447 sílabas**: el guion es la lista de `site/audio/index.json`, y `tools/voice/pack.py` arma los archivos.

## Rehacerla

`tools/voice/` tiene los programas que generaron las tomas. El modelo y sus datos no están en el repositorio: la voz es [davefx](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/davefx/medium), de Piper, entrenada con grabaciones de dominio público.
