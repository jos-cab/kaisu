# El traductor por dentro

Traduce entre español y Kaisu en el navegador, sin servidor y sin enviar nada. Esta página explica cómo funciona, cuánto acierta y cómo puede crecer.

## Estado

| | |
| --- | --- |
| Motor en uso | Reglas deterministas. La misma entrada da siempre la misma salida |
| Kaisu → español | Cualquier oración que acepte la gramática oficial |
| Español → Kaisu | Oraciones sencillas y algunas complejas. Lo que no entiende **no lo traduce**, y dice por qué |
| Necesita conexión | No, tras la primera visita |
| Costo por consulta | Cero |

### Cuánto acierta

Se midió con 250 oraciones de [Tatoeba](https://tatoeba.org), de tres a ocho palabras, sorteadas y nunca vistas mientras se escribían las reglas. Se ejecutó una sola vez.

| Resultado | Oraciones | Correctas, a juicio de la IA que lo programó |
| --- | ---: | ---: |
| No las traduce | 149 | |
| Traducción **verificada** | 77 | 64 (83 %) |
| Traducción **sin verificar** | 24 | 19 (79 %) |
| **Total traducido** | **101 (40 %)** | **83 (82 %)** |

«Verificada» quiere decir que la gramática la acepta y que, leída de vuelta, dice lo mismo. **No quiere decir que una persona la haya revisado**, y por eso una de cada seis todavía falla: sobre todo por palabras con dos sentidos y por frases hechas. La muestra con los juicios está en `tools/translator/unseen-sample-1.0.1.tsv`.

## Cómo funciona

```
texto en español
   │  motor: propone una o varias lecturas
   ▼
significado (datos)  ◄──►  glosa oficial
   │  puerta: diccionario, gramática y sonidos oficiales
   ▼
texto en Kaisu  ──►  lectura de vuelta  ──►  estado y avisos
```

### 1. El motor propone

El motor de reglas analiza la oración, busca cada palabra en el diccionario y prueba los patrones que conoce. Da hasta cuatro lecturas, ordenadas.

### 2. El significado es un dato

`semantics.js` representa lo que dice la oración sin depender de ninguno de los dos idiomas: quién participa, qué pasa, cuándo, qué se niega, cuánto, cómo se relacionan las frases. Por ejemplo, {{T: MA no see LO .}} es:

```
{type: "sentence", end: ".", units: [{type: "clause", mood: "statement",
  subject: {type: "person", person: "first"}, time: "past",
  predicate: {type: "event", negated: true, event: "see",
              object: {type: "person", person: "third"}}}]}
```

Esa forma se convierte en glosa y la glosa en esa forma. En los 1.467 textos oficiales el significado se conserva de ida y vuelta.

### 3. La puerta decide

`engine.js` es la única parte que escribe Kaisu. Comprueba que:

- cada palabra está en el diccionario oficial;
- la gramática oficial acepta la oración;
- todo se puede pronunciar;
- leída de vuelta, dice lo mismo.

Un motor **no puede** añadir una palabra ni una regla: lo que no pasa la puerta no se muestra como traducción. Hay una prueba automática con un motor falso que inventa palabras, y la puerta lo rechaza.

### 4. La página no conoce el motor

La interfaz pide una traducción y recibe siempre el mismo formato: resultado, significado, análisis palabra por palabra, reglas usadas, avisos y uno de tres estados.

| Estado | Significa |
| --- | --- |
| Verificada | Pasa la puerta y la lectura de vuelta coincide |
| Sin verificar | Pasa la puerta, pero la lectura de vuelta difiere, o la propuso un modelo |
| No traducida | Ninguna propuesta pasa, con el motivo |

## Añadir un motor

```
KaisuTranslator.register({
  id: 'mi-motor', name: 'Mi motor', kind: 'model', needs: 'download',
  toKaisu: async texto => [{source: texto, candidates: [{gloss: 'MI want water .', confidence: .8}]}]
});
```

Un motor con `kind: 'model'` nunca obtiene el estado «verificada», aunque la lectura de vuelta coincida. Puede entregar glosa o significado. El modelo recibiría el diccionario y las reglas como entrada (`dictionary/dictionary.json`, `rules/rules.json`), y su salida es una propuesta.

## Qué motor conviene

Cifras aproximadas para oraciones cortas, calculadas el 1 de enero de 2027. Son órdenes de magnitud, no presupuestos: hay que revisar los precios antes de decidir.

| | Reglas (en uso) | Modelo en el navegador | API comercial | Híbrido |
| --- | --- | --- | --- | --- |
| Infraestructura | Ninguna | Ninguna; una descarga de 0,3 a 2 GB por persona | Un servidor propio que guarde la llave y limite el uso | La de cada parte |
| Costo por consulta | 0 | 0 para el proyecto; batería y memoria de quien lo usa | Fracciones de centavo a pocos centavos, según el modelo y cuánta gramática se envíe | Solo lo que las reglas no resuelven |
| Espera | Milisegundos | Segundos, y mucho más la primera vez | De uno a varios segundos | Milisegundos en lo resuelto |
| Privacidad | El texto no sale del dispositivo | Igual | El texto va a un tercero | Depende de la parte |
| Cobertura | Baja: 4 de cada 10 oraciones cortas | Desconocida: ningún modelo ha visto Kaisu | Probablemente alta, sin medir | Probablemente alta |
| Riesgo | Calla más de lo que podría | Inventar palabras | Inventar palabras, quedarse sin servicio, factura | Los mismos, detrás de la puerta |
| Mantenimiento | Léxico y patrones | Elegir y actualizar el modelo | Llaves, abusos, cambios de precio | El mayor |
| Crece con las visitas | Sí, gratis | Sí, gratis | El costo crece igual que el uso | Crece menos |

**Ahora:** reglas. Son gratis, privadas, explican cada paso y no mienten cuando no saben.

**Después, si hay demanda:** híbrido. Las reglas primero y un modelo solo para lo que no resuelven, con la puerta en medio y el estado «sin verificar». El primer paso razonable es un modelo local opcional que la persona decide descargar. Una API comercial exige un servidor, un límite de gasto y la autorización del autor: **no está contratada ni prevista**.

Antes de activar cualquier modelo hay que medirlo con una muestra nueva de oraciones y publicar el resultado junto al de las reglas.

## Mejorarlo

- Un sinónimo que falta: una línea en `tools/translator/src/lexicon-es.txt`, siempre hacia una palabra oficial.
- Un patrón que falta: `tools/translator/src/to-kaisu.js`.
- Después, `python3 tools/translator/build.py` y `python3 tests/run.py`.
