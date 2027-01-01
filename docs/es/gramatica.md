# Gramática 1.0

Decisiones: CLD-22 a CLD-26, CLD-30, CLD-31, CLD-32 y CLD-36. Implementación: `kaisu/grammar.py`.

Todas las oraciones de este documento las comprueba el analizador. Los ejemplos tachados son errores.

## 1. La oración

**Sujeto, evento, objeto.** Siempre en ese orden.

- **mi wok mansai.** `MI see dog`, veo un perro.
- **mansai wok mo.** `dog see MO`, el perro me ve.
- ~~mi mansai ton.~~ y ~~ton mansai mi.~~ no existen.

Lo que se es, cómo se es o dónde se está va en el lugar del evento, sin verbo «ser»:

- **mi cau-cin.** `MI person-heal`, soy médico.
- **jen loi li hjo.** `house this LI old`, esta casa es vieja.
- **la je main.** `LA at city`, estaba en la ciudad.

Para decir que algo existe o que hay algo: **gjak li lok.** `problem LI exist`, hay un problema.

## 2. Persona y tiempo

Una sílaba une las dos cosas. La consonante dice la persona y la vocal dice el tiempo.

| | -i presente o general | -a pasado | -u futuro | -e condicional | -o no sujeto, o deseo |
| --- | --- | --- | --- | --- | --- |
| **m-** yo | **mi** | **ma** | **mu** | **me** | **mo** |
| **t-** tú, ustedes | **ti** | **ta** | **tu** | **te** | **to** |
| **l-** él, ella, ello, ellos | **li** | **la** | **lu** | **le** | **lo** |
| **d-** nosotros | **di** | **da** | **du** | **de** | **do** |
| **g-** ellos; «se», la gente | **gi** | **ga** | **gu** | **ge** | **go** |
| **c-** que (relativo) | **ci** | **ca** | **cu** | **ce** | **co** |

- Las formas en **-i, -a, -u, -e** solo son sujeto y van justo antes de lo que se dice del sujeto.
- La forma en **-o** es todo lo demás: objeto, tras palabra de enlace, dueño. **la caun mo pak to.** `LA give MO book TO`, me dio tu libro.
- **Sujeto con sustantivo:** sustantivo + **l-** + evento. **pjok mo la twa.** `mother MO LA come`, vino mi madre.
- El **condicional** dice lo que pasaría: **jak te nau, me mai to.** `if TE ask , ME help TO`, si preguntaras, te ayudaría.
- **g-** sirve para no decir quién: **ga nesin hun mo.** `GA steal car MO`, me robaron el coche. Es la «voz pasiva» del idioma.
- El número no es obligatorio. Si importa: **cau posa** «personas», **to wai** «todos ustedes».

El tiempo se marca en cada predicado y se cuenta desde el momento en que se habla. En el contenido de decir, pensar, saber y similares, se cuenta **desde el evento principal**: **la cai li wal man.** `LA say LI want water`, dijo que quería agua; **la cai la ton.** `LA say LA eat`, dijo que había comido.

### Omitir li

En presente, **li** se omite cuando se cumplen las tres condiciones:

1. El sujeto es una cosa o un nombre con descripciones simples, sin **wak** «de», frase de enlace ni relativa, y no es un evento.
2. Detrás viene un evento, solo o con un adverbio delante.
3. No hay negación.

- **mansai ton.** `dog eat`, el perro come. **mansai hwal hjon ton.** `dog big always eat`, el perro grande siempre come.
- Con li: **mansai li hwal.** `dog LI big` (cualidad), **mansai ci koi li ton.** `dog CI run LI eat` (relativa), **mansai li joi ton.** `dog LI no eat` (negación).
- **mansai joi ton.** `dog no eat` significa otra cosa: ningún perro come.

Con **la, lu, le** nunca se omite, porque llevan el tiempo. Omitir li no añade ninguna estructura posible en los casos medidos.

## 3. Negación

**joi** va **delante** de lo que niega y **detrás** de una cosa para decir «ninguno».

- **mi joi col.** `MI no know`, no sé.
- **mi wal joi wau.** `MI want no go`, quiero no ir. **mi joi wal wau.** `MI no want go`, no quiero ir.
- **mi wok cau joi.** `MI see person no`, no veo a nadie. Basta una negación.
- **joi winsu lo!** `no touch LO !`, ¡no lo toques!
- Al unir o aclarar puede ir delante de una cosa: **mi wal hunsil, joi taksi.** `MI want tea , no coffee`, quiero té, no café.

**nal**, unido con guion, forma el contrario de una palabra: **nal-lon** «corto». No niega: *no largo* puede ser mediano.

## 4. Las cosas y lo que las describe

**Todo va detrás de la cosa:** cualidad, número, cantidad, dueño, otra cosa.

- **jen hwal kaun mo.** `house big three MO`, mis tres casas grandes.
- **pak wai loi.** `book all this`, todos estos libros.
- ~~loi win loi jen li hjo.~~ Un puntero delante de la cosa no existe.

| Qué describe | Cómo se dice |
| --- | --- |
| Cualidad | **man gau.** agua fría |
| Dueño con pronombre | **jen mo.** mi casa |
| Dueño o relación con nombre o cosa simple | **jen Hana.** la casa de Ana |
| Dueño con sus propias descripciones | **jen wak bjau mo.** la casa de mi amigo |
| Cantidad | **man jan.** mucha agua |
| Orden | **coin bol kaun.** el tercer día |
| Un evento o una frase | con relativo: **cau ci koi.** la persona que corre |

Un evento nunca describe directamente a una cosa: hace falta **ci** o **co**.

No hay artículo. Si hace falta precisar: **loi** «este», **can** «ese», **hau** «algún».

## 5. Los eventos

Cada evento admite ciertas partes detrás. El diccionario las da con letras:

| Marco | Detrás puede ir | Ejemplo |
| --- | --- | --- |
| i | nada; con objeto, el sujeto **hace que** el objeto lo haga | **kan gun.** el niño duerme · **mi gun kan.** duermo al niño |
| t | un objeto | **mi ton daisol.** |
| d | quien recibe y el objeto | **mi caun lo pak.** |
| c | una oración completa | **mi col ti lai.** |
| v | otro evento del mismo sujeto | **mi wal ton.** |
| w | una oración que es el efecto | **mi twai lo gwil.** |
| b | una cualidad, cosa o evento que completa | **la gjol hjo.** |
| m | el lugar adonde se va, o para qué | **mi wau main.** · **mi wau ton.** |

**Causar no lleva marca.** Un evento de marco *i* con objeto, o una cualidad con objeto, dice que el sujeto lo causa:

- **pju linsin.** `paper burn`, el papel arde. **ma linsin pju.** `MA burn paper`, quemé el papel.
- **mi pol gwa.** `MI clean hand`, me limpio las manos: hago que estén limpias.
- **gil hel mo.** `news happy MO`, la noticia me alegra.

Cuando se hace que alguien haga algo, se usa **twai** «hacer», **mjo** «permitir», **nusi** «ordenar», **den** «pedir» o **mai** «ayudar» con una oración: **ma twai lo gjau.** `MA make LO wait`, lo hice esperar. En esa oración, que es el efecto, el sujeto va en **-o** y sin tiempo. Con **wal** «querer» es igual: **mi wal lo wau.** `MI want LO go`, quiero que se vaya. En cambio, lo que se sabe o se dice es una oración normal: **mi col li wau.** `MI know LI go`, sé que se va.

**Quien recibe** va antes del objeto si es un pronombre o un nombre; si no, con **woi** «a»: **ma caun pak woi bjau mo.** `MA give book to friend MO`

**Modo y grado.** Una cualidad justo después del evento dice cómo: **li koi cen.** `LI run fast`, corre rápido. Una palabra de grado justo después del evento se refiere siempre al evento: **mi pjau jan.** `MI work much`, trabajo mucho. La cantidad de una cosa va tras la cosa: **mi cuk pjau jan.** `MI have work much`, tengo mucho trabajo.

**Adverbios** antes del evento y después de la persona: **li hjon pjau.** `LI always work`, **ma nan ton.** `MA already eat`, ya comí. Con ellos se dicen los matices que otras lenguas ponen en el verbo: **lak** «estar haciendo», **nan** «ya», **jun** «todavía», **hwin** «otra vez», **hjon** «siempre».

**cun** «solo», **lek** «también» y **moin** «incluso» van delante de lo que destacan.

## 6. Palabras de enlace

Lugar, origen, compañía, medio, tema o finalidad se dicen con una palabra de enlace delante de la cosa: **je** «en», **woi** «a», **cak** «de, desde», **wan** «con», **twan** «por medio de», **lau** «para», **lain** «sobre», **twek** «a través de», y otras del diccionario.

- **mi laun je main wan gal mo.** `MI live at city with family MO`, vivo en la ciudad con mi familia.
- Un evento tras palabra de enlace conserva su objeto: **la twil taun wok mo.** `LA leave without see MO`, se fue sin verme.

### A qué se une cada frase

> **Cada frase se une a lo último que quedó abierto y que puede recibirla. La coma lo cierra.**

- Tras el evento, una frase de enlace pertenece **al evento**: **ma wok win wan cinsa-wok.** `MA see man with glass-see`, vi al hombre usando anteojos: los usé yo.
- Para que describa a la cosa, **ci**: **ma wok win ci wan cinsa-wok.** `MA see man CI with glass-see`, vi al hombre que tiene anteojos.
- En el sujeto, antes de li, pertenece a la cosa: **win wan cinsa-wok li bjau mo.** `man with glass-see LI friend MO`, el hombre de los anteojos es mi amigo.
- Tras una coma, la frase vuelve a la oración principal: **mi col la twa, hik la mjul mo.** `MI know LA come , because LA tell MO`, lo sé porque me lo contó. Sin la coma: sé que vino porque me lo contó.

Al hablar, la coma se dice con una pausa o con la palabra **wise**. Usarla es obligatorio solo cuando, sin ella, la frase se uniría a otra cosa.

## 7. Relativas

- El relativo es **sujeto**: **ci, ca, cu, ce**. **cau ca mai mo, li je mja.** `person CA help MO , LI at here`, la persona que me ayudó está aquí.
- Es **cualquier otra parte**: **co** + oración, y su lugar queda vacío. **pak co mi tel.** `book CO MI read`, el libro que leo.
- Con palabra de enlace, esta se queda en su sitio: **jen co mi laun je, li hjo.** `house CO MI live at , LI old`, la casa en que vivo es vieja.
- **co** tras una palabra como «idea» o «noticia» da su contenido: **gil co la mjal.** `news CO LA die`, la noticia de que murió.
- «Lo que…»: **mi joi col mjak co li wal.** `MI no know thing CO LI want`, no sé lo que quiere.

Si detrás de la relativa sigue el evento principal, la coma la cierra. Con li es clara sin coma, pero la coma ayuda.

## 8. Un evento como cosa

Un evento puede ser sujeto u objeto sin cambiar de forma: **cekson li lai.** `swim LI good`, nadar es bueno.

Entonces se comporta como una cosa:

- Un pronombre detrás es su dueño: **dun to li nak.** `answer TO LI right`, tu respuesta es correcta.
- Una cosa detrás es aquello de lo que trata: **twai daisol li talsoi.** `make bread LI simple`, hacer pan es fácil.
- Quien lo hace, si va con objeto o es largo, con **wak** «de».

Un evento en el lugar del predicado siempre lo hace el sujeto. Para decir que algo **es** un evento, se usa **loi** «este» y dos puntos, o una cosa: **pjau mo li loi: nasoi jen.** `work MO LI this : build house`, mi trabajo es construir casas.

## 9. Preguntas

- **De sí o no:** **hjan** al final. **Es obligatoria**; la melodía sola no basta. **ti cuk man hjan?** `TI have water q ?`, ¿tienes agua?
- Se responde **hai** «sí» o **joi** «no».
- **Con palabra de pregunta**, sin **hjan**: **jau** «qué», **hoin** «quién» en el sitio de la respuesta; **hjak** «dónde», **huk** «cuándo», **hjau** «por qué», **wain** «cómo» al principio o al final.
  - **ti wok hoin?** `TI see who ?`, ¿a quién ves? **hoin la wok to?** `who LA see TO ?`, ¿quién te vio?
  - **hjau ta twil?** `why TA leave ?`, ¿por qué te fuiste?
  - **ti wal pak jau?** `TI want book what ?`, ¿qué libro quieres? **cik jau wak cau la twa?** `number what of person LA come ?`, ¿cuántas personas vinieron?
- **Indirectas:** **mi joi col hjak li laun.** `MI no know where LI live`, no sé dónde vive. «Si» es **jak** «si»: **nau lo jak lu twa.** `ask LO if LU come`, pregúntale si vendrá.

## 10. Órdenes y deseos

- **Orden:** el evento sin sujeto. **gjau mo!** `wait MO !`, ¡espérame! **joi hu!** `no fear !`, ¡no tengas miedo!
- **Deseo o propuesta:** la forma en -o delante. **do wau!** `DO go !`, ¡vamos! **lo tok.** `LO rest`, que descanse.
- Por cortesía, **maun** «por favor» al principio o al final, con coma.

## 11. Unir oraciones

- **wo** «y», **lan** «o», **jai** «pero». Sin coma unen cosas, cualidades o eventos del mismo sujeto: **la gjon wo ton.** `LA sit and eat`
- Con sujeto nuevo: pronombre, o coma antes de la conjunción. **ma hjok, jai cau joi la dun.** `MA call , but person no LA answer`
- Enlaces de oración: **jak** «si», **hik** «porque», **join** «así que», **hal** «mientras, cuando», **hja** «antes de», **wil** «después de», **tain** «hasta».
- La oración que va primero se cierra con coma: **hal ma gun, la twil.** `while MA sleep , LA leave`, mientras dormía, se fue.

## 12. Tiempo y lugar

- Delante de la oración: **daun mi joi pjau.** `today MI no work`, **je jol mansai gun.** `at night dog sleep`
- Una cosa de tiempo sola al principio pide coma, salvo ante pronombre sujeto: **jol, mansai gun.** `night , dog sleep`, **coin mal mu nuk.** `day next MU travel`
- En otro lugar lleva **je** «en»: **mu nuk je coin mal.** `MU travel at day next`
- «Hace» y «dentro de»: **hja** «antes de» o **wil** «después de» + cantidad de tiempo. **la mjal hja lun loin.** `LA die before year two`, murió hace dos años.

## 13. Comparar

- **hak** «más» y **mun** «menos» tras la cualidad; lo comparado, con **cak** «de»: **mansai li hwal hak cak neksik.** `dog LI big more from cat`, el perro es más grande que el gato.
- **hon** «el más»: **jen loi li hjo hon.** `house this LI old most`, esta casa es la más vieja.
- Igualdad: **lal** «como», o **honsain** «igual»: **li hwal lal to.** `LI big like TO`, es grande como tú.
- **mjok** «demasiado» y **hen** «bastante» también van detrás: **man li kun mjok.** `water LI hot too`, el agua está demasiado caliente.

## 14. Frases sin evento

Sirven como respuesta, título o saludo: **pak moisi.** `book red`, **wan bjau mo.** `with friend MO`, **wi!** `thank !`. En ellas, una frase de enlace describe a la cosa.

## 15. Lo que no se marca

Número, género, lo ya conocido y el aspecto no se marcan si no importan. Cuando importan, hay palabras: **posa** «varios», **hwesau** «macho», **gausal** «hembra», **loi** «este», **nan** «ya», **jun** «todavía». La certeza se dice con **ha** «quizás», **bain** «probablemente», **jok** «seguro» o con quién lo dijo.

## 16. Una sola lectura oficial

La regla de unión da siempre una lectura. Si se quitara esa regla, el 72 % de las 101 unidades de la muestra a ciegas tendría una sola estructura, y el 91 %, tres o menos. La regla hace el resto del trabajo, así que aprenderla es importante; si las personas la usan bien es una de las pruebas pendientes.
