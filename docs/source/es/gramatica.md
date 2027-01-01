# Gramática 1.0

Decisiones: CLD-22 a CLD-26, CLD-30, CLD-31, CLD-32 y CLD-36. Implementación: `kaisu/grammar.py`.

Todas las oraciones de este documento las comprueba el analizador. Los ejemplos tachados son errores.

## 1. La oración

**Sujeto, evento, objeto.** Siempre en ese orden.

- {{G: MI see dog .}}, veo un perro.
- {{G: dog see MO .}}, el perro me ve.
- {{X: MI dog eat .}} y {{X: eat dog MI .}} no existen.

Lo que se es, cómo se es o dónde se está va en el lugar del evento, sin verbo «ser»:

- {{G: MI person-heal .}}, soy médico.
- {{G: house this LI old .}}, esta casa es vieja.
- {{G: LA at city .}}, estaba en la ciudad.

Para decir que algo existe o que hay algo: {{G: problem LI exist .}}, hay un problema.

## 2. Persona y tiempo

Una sílaba une las dos cosas. La consonante dice la persona y la vocal dice el tiempo.

| | -i presente o general | -a pasado | -u futuro | -e condicional | -o no sujeto, o deseo |
| --- | --- | --- | --- | --- | --- |
| **m-** yo | {{W: MI}} | {{W: MA}} | {{W: MU}} | {{W: ME}} | {{W: MO}} |
| **t-** tú, ustedes | {{W: TI}} | {{W: TA}} | {{W: TU}} | {{W: TE}} | {{W: TO}} |
| **l-** él, ella, ello, ellos | {{W: LI}} | {{W: LA}} | {{W: LU}} | {{W: LE}} | {{W: LO}} |
| **d-** nosotros | {{W: DI}} | {{W: DA}} | {{W: DU}} | {{W: DE}} | {{W: DO}} |
| **g-** ellos; «se», la gente | {{W: GI}} | {{W: GA}} | {{W: GU}} | {{W: GE}} | {{W: GO}} |
| **c-** que (relativo) | {{W: CI}} | {{W: CA}} | {{W: CU}} | {{W: CE}} | {{W: CO}} |

- Las formas en **-i, -a, -u, -e** solo son sujeto y van justo antes de lo que se dice del sujeto.
- La forma en **-o** es todo lo demás: objeto, tras palabra de enlace, dueño. {{G: LA give MO book TO .}}, me dio tu libro.
- **Sujeto con sustantivo:** sustantivo + **l-** + evento. {{G: mother MO LA come .}}, vino mi madre.
- El **condicional** dice lo que pasaría: {{G: if TE ask , ME help TO .}}, si preguntaras, te ayudaría.
- **g-** sirve para no decir quién: {{G: GA steal car MO .}}, me robaron el coche. Es la «voz pasiva» del idioma.
- El número no es obligatorio. Si importa: {{W: person pl}} «personas», {{W: TO all}} «todos ustedes».

El tiempo se marca en cada predicado y se cuenta desde el momento en que se habla. En el contenido de decir, pensar, saber y similares, se cuenta **desde el evento principal**: {{G: LA say LI want water .}}, dijo que quería agua; {{G: LA say LA eat .}}, dijo que había comido.

### Omitir li

En presente, **li** se omite cuando se cumplen las tres condiciones:

1. El sujeto es una cosa o un nombre con descripciones simples, sin {{W: of}} «de», frase de enlace ni relativa, y no es un evento.
2. Detrás viene un evento, solo o con un adverbio delante.
3. No hay negación.

- {{G: dog eat .}}, el perro come. {{G: dog big always eat .}}, el perro grande siempre come.
- Con li: {{G: dog LI big .}} (cualidad), {{G: dog CI run LI eat .}} (relativa), {{G: dog LI no eat .}} (negación).
- {{G: dog no eat .}} significa otra cosa: ningún perro come.

Con **la, lu, le** nunca se omite, porque llevan el tiempo. Omitir li no añade ninguna estructura posible en los casos medidos.

## 3. Negación

{{W: no}} va **delante** de lo que niega y **detrás** de una cosa para decir «ninguno».

- {{G: MI no know .}}, no sé.
- {{G: MI want no go .}}, quiero no ir. {{G: MI no want go .}}, no quiero ir.
- {{G: MI see person no .}}, no veo a nadie. Basta una negación.
- {{G: no touch LO !}}, ¡no lo toques!
- Al unir o aclarar puede ir delante de una cosa: {{G: MI want tea , no coffee .}}, quiero té, no café.

{{W: opp}}, unido con guion, forma el contrario de una palabra: {{W: opp-long}} «corto». No niega: *no largo* puede ser mediano.

## 4. Las cosas y lo que las describe

**Todo va detrás de la cosa:** cualidad, número, cantidad, dueño, otra cosa.

- {{G: house big three MO .}}, mis tres casas grandes.
- {{G: book all this .}}, todos estos libros.
- {{X: this man this house LI old .}} Un puntero delante de la cosa no existe.

| Qué describe | Cómo se dice |
| --- | --- |
| Cualidad | {{T: water cold .}} agua fría |
| Dueño con pronombre | {{T: house MO .}} mi casa |
| Dueño o relación con nombre o cosa simple | {{T: house =Ana .}} la casa de Ana |
| Dueño con sus propias descripciones | {{T: house of friend MO .}} la casa de mi amigo |
| Cantidad | {{T: water much .}} mucha agua |
| Orden | {{T: day nth three .}} el tercer día |
| Un evento o una frase | con relativo: {{T: person CI run .}} la persona que corre |

Un evento nunca describe directamente a una cosa: hace falta **ci** o **co**.

No hay artículo. Si hace falta precisar: {{W: this}} «este», {{W: that}} «ese», {{W: some}} «algún».

## 5. Los eventos

Cada evento admite ciertas partes detrás. El diccionario las da con letras:

| Marco | Detrás puede ir | Ejemplo |
| --- | --- | --- |
| i | nada; con objeto, el sujeto **hace que** el objeto lo haga | {{T: child sleep .}} el niño duerme · {{T: MI sleep child .}} duermo al niño |
| t | un objeto | {{T: MI eat bread .}} |
| d | quien recibe y el objeto | {{T: MI give LO book .}} |
| c | una oración completa | {{T: MI know TI good .}} |
| v | otro evento del mismo sujeto | {{T: MI want eat .}} |
| w | una oración que es el efecto | {{T: MI make LO laugh .}} |
| b | una cualidad, cosa o evento que completa | {{T: LA become old .}} |
| m | el lugar adonde se va, o para qué | {{T: MI go city .}} · {{T: MI go eat .}} |

**Causar no lleva marca.** Un evento de marco *i* con objeto, o una cualidad con objeto, dice que el sujeto lo causa:

- {{G: paper burn .}}, el papel arde. {{G: MA burn paper .}}, quemé el papel.
- {{G: MI clean hand .}}, me limpio las manos: hago que estén limpias.
- {{G: news happy MO .}}, la noticia me alegra.

Cuando se hace que alguien haga algo, se usa {{V: make}}, {{V: allow}}, {{V: order}}, {{V: request}} o {{V: help}} con una oración: {{G: MA make LO wait .}}, lo hice esperar. En esa oración, que es el efecto, el sujeto va en **-o** y sin tiempo. Con {{V: want}} es igual: {{G: MI want LO go .}}, quiero que se vaya. En cambio, lo que se sabe o se dice es una oración normal: {{G: MI know LI go .}}, sé que se va.

**Quien recibe** va antes del objeto si es un pronombre o un nombre; si no, con {{V: to}}: {{G: MA give book to friend MO .}}

**Modo y grado.** Una cualidad justo después del evento dice cómo: {{G: LI run fast .}}, corre rápido. Una palabra de grado justo después del evento se refiere siempre al evento: {{G: MI work much .}}, trabajo mucho. La cantidad de una cosa va tras la cosa: {{G: MI have work much .}}, tengo mucho trabajo.

**Adverbios** antes del evento y después de la persona: {{G: LI always work .}}, {{G: MA already eat .}}, ya comí. Con ellos se dicen los matices que otras lenguas ponen en el verbo: {{W: now}} «estar haciendo», {{V: already}}, {{V: still}}, {{V: again}}, {{V: always}}.

{{V: only}}, {{V: also}} y {{V: even}} van delante de lo que destacan.

## 6. Palabras de enlace

Lugar, origen, compañía, medio, tema o finalidad se dicen con una palabra de enlace delante de la cosa: {{W: at}} «en», {{W: to}} «a», {{W: from}} «de, desde», {{W: with}} «con», {{W: by}} «por medio de», {{W: for}} «para», {{W: about}} «sobre», {{W: through}} «a través de», y otras del diccionario.

- {{G: MI live at city with family MO .}}, vivo en la ciudad con mi familia.
- Un evento tras palabra de enlace conserva su objeto: {{G: LA leave without see MO .}}, se fue sin verme.

### A qué se une cada frase

> **Cada frase se une a lo último que quedó abierto y que puede recibirla. La coma lo cierra.**

- Tras el evento, una frase de enlace pertenece **al evento**: {{G: MA see man with glass-see .}}, vi al hombre usando anteojos: los usé yo.
- Para que describa a la cosa, **ci**: {{G: MA see man CI with glass-see .}}, vi al hombre que tiene anteojos.
- En el sujeto, antes de li, pertenece a la cosa: {{G: man with glass-see LI friend MO .}}, el hombre de los anteojos es mi amigo.
- Tras una coma, la frase vuelve a la oración principal: {{G: MI know LA come , because LA tell MO .}}, lo sé porque me lo contó. Sin la coma: sé que vino porque me lo contó.

Al hablar, la coma se dice con una pausa o con la palabra {{W: closer}}. Usarla es obligatorio solo cuando, sin ella, la frase se uniría a otra cosa.

## 7. Relativas

- El relativo es **sujeto**: **ci, ca, cu, ce**. {{G: person CA help MO , LI at here .}}, la persona que me ayudó está aquí.
- Es **cualquier otra parte**: **co** + oración, y su lugar queda vacío. {{G: book CO MI read .}}, el libro que leo.
- Con palabra de enlace, esta se queda en su sitio: {{G: house CO MI live at , LI old .}}, la casa en que vivo es vieja.
- **co** tras una palabra como «idea» o «noticia» da su contenido: {{G: news CO LA die .}}, la noticia de que murió.
- «Lo que…»: {{G: MI no know thing CO LI want .}}, no sé lo que quiere.

Si detrás de la relativa sigue el evento principal, la coma la cierra. Con li es clara sin coma, pero la coma ayuda.

## 8. Un evento como cosa

Un evento puede ser sujeto u objeto sin cambiar de forma: {{G: swim LI good .}}, nadar es bueno.

Entonces se comporta como una cosa:

- Un pronombre detrás es su dueño: {{G: answer TO LI right .}}, tu respuesta es correcta.
- Una cosa detrás es aquello de lo que trata: {{G: make bread LI simple .}}, hacer pan es fácil.
- Quien lo hace, si va con objeto o es largo, con {{V: of}}.

Un evento en el lugar del predicado siempre lo hace el sujeto. Para decir que algo **es** un evento, se usa {{V: this}} y dos puntos, o una cosa: {{G: work MO LI this : build house .}}, mi trabajo es construir casas.

## 9. Preguntas

- **De sí o no:** {{W: q}} al final. **Es obligatoria**; la melodía sola no basta. {{G: TI have water q ?}}, ¿tienes agua?
- Se responde {{V: yes}} o {{V: no}}.
- **Con palabra de pregunta**, sin {{W: q}}: {{V: what}}, {{V: who}} en el sitio de la respuesta; {{V: where}}, {{V: when}}, {{V: why}}, {{V: how}} al principio o al final.
  - {{G: TI see who ?}}, ¿a quién ves? {{G: who LA see TO ?}}, ¿quién te vio?
  - {{G: why TA leave ?}}, ¿por qué te fuiste?
  - {{G: TI want book what ?}}, ¿qué libro quieres? {{G: number what of person LA come ?}}, ¿cuántas personas vinieron?
- **Indirectas:** {{G: MI no know where LI live .}}, no sé dónde vive. «Si» es {{V: if}}: {{G: ask LO if LU come .}}, pregúntale si vendrá.

## 10. Órdenes y deseos

- **Orden:** el evento sin sujeto. {{G: wait MO !}}, ¡espérame! {{G: no fear !}}, ¡no tengas miedo!
- **Deseo o propuesta:** la forma en -o delante. {{G: DO go !}}, ¡vamos! {{G: LO rest .}}, que descanse.
- Por cortesía, {{V: please}} al principio o al final, con coma.

## 11. Unir oraciones

- {{V: and}}, {{V: or}}, {{V: but}}. Sin coma unen cosas, cualidades o eventos del mismo sujeto: {{G: LA sit and eat .}}
- Con sujeto nuevo: pronombre, o coma antes de la conjunción. {{G: MA call , but person no LA answer .}}
- Enlaces de oración: {{W: if}} «si», {{W: because}} «porque», {{W: so}} «así que», {{W: while}} «mientras, cuando», {{V: before}}, {{V: after}}, {{V: until}}.
- La oración que va primero se cierra con coma: {{G: while MA sleep , LA leave .}}, mientras dormía, se fue.

## 12. Tiempo y lugar

- Delante de la oración: {{G: today MI no work .}}, {{G: at night dog sleep .}}
- Una cosa de tiempo sola al principio pide coma, salvo ante pronombre sujeto: {{G: night , dog sleep .}}, {{G: day next MU travel .}}
- En otro lugar lleva {{V: at}}: {{G: MU travel at day next .}}
- «Hace» y «dentro de»: {{V: before}} o {{V: after}} + cantidad de tiempo. {{G: LA die before year two .}}, murió hace dos años.

## 13. Comparar

- {{V: more}} y {{V: less}} tras la cualidad; lo comparado, con {{V: from}}: {{G: dog LI big more from cat .}}, el perro es más grande que el gato.
- {{V: most}}: {{G: house this LI old most .}}, esta casa es la más vieja.
- Igualdad: {{V: like}}, o {{V: equal}}: {{G: LI big like TO .}}, es grande como tú.
- {{V: too}} y {{V: enough}} también van detrás: {{G: water LI hot too .}}, el agua está demasiado caliente.

## 14. Frases sin evento

Sirven como respuesta, título o saludo: {{G: book red .}}, {{G: with friend MO .}}, {{G: thank !}}. En ellas, una frase de enlace describe a la cosa.

## 15. Lo que no se marca

Número, género, lo ya conocido y el aspecto no se marcan si no importan. Cuando importan, hay palabras: {{V: pl}}, {{V: male}}, {{V: female}}, {{V: this}}, {{V: already}}, {{V: still}}. La certeza se dice con {{V: maybe}}, {{V: likely}}, {{V: certain}} o con quién lo dijo.

## 16. Una sola lectura oficial

La regla de unión da siempre una lectura. Si se quitara esa regla, el 72 % de las 101 unidades de la muestra a ciegas tendría una sola estructura, y el 91 %, tres o menos. La regla hace el resto del trabajo, así que aprenderla es importante; si las personas la usan bien es una de las pruebas pendientes.
