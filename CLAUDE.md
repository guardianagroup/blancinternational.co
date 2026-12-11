# Blanc International — guía de redacción

Diario digital en https://blancinternational.co. Todo se escribe en **español** (Colombia).

**Ediciones:** solo dos, Colombia e Internacional (la edición España se eliminó en diciembre de 2026). El diario sale solo en español, sin selector de idioma.

**Las dos ediciones van bien separadas (pedido del dueño, dic. 2026): Colombia es Colombia e Internacional es internacional.**

- La portada `/` es la **edición Colombia** (la que se abre al entrar): solo noticias de Colombia. `/internacional/` es la **edición Internacional**: solo lo que pasa fuera de Colombia.
- Una noticia es de **Colombia** si su `section` es `colombia` o `politica`, o si lleva `colombia` en `also`. Todo lo demás es **internacional**. Si una noticia de Colombia lleva además `mundo` en `also`, sale en las dos ediciones (úsalo solo cuando de verdad toca a los dos, como un fenómeno mundial con efecto en Colombia).
- Por eso, en cada noticia nueva hay que decidir bien el `also`: una nota de economía, deporte, ciencia o cultura **sobre Colombia** lleva `also: [colombia]`; una del resto del mundo **no** lo lleva.
- **Solo la edición Colombia tiene menú y secciones** (`/economia/`, `/deportes/`…). La edición Internacional **no tiene menú ni secciones** (pedido del dueño, 10 dic. 2026): todas sus noticias salen mezcladas en `/internacional/`, de la más nueva a la más antigua. Las direcciones antiguas (`/mundo/`, `/internacional/economia/`…) llevan solas a `/internacional/`. **Máximo dos días** (pedido del dueño, 11 dic. 2026): en `/internacional/` solo salen las noticias propias de las últimas 48 horas; las anteriores quedan en `/internacional/todas/`. Debajo van 40 titulares del mundo, que llegan solos. El menú no lleva botón «Portada»: el logo lleva a la portada.
- Los titulares de agencias también se separan: en `data/feeds.json`, una fuente de Colombia lleva `"country": "co"` (o `section: colombia`).
- En cada edición, lo más importante va arriba: noticia principal, segunda y más noticias; después «¿Cómo se arregla?» y lo demás.
- **Portada corta** (pedido del dueño y consejo de ChatGPT, Gemini y Grok, 10 dic. 2026): «Más de Colombia» con 3 noticias con foto y 3 titulares; «¿Sabías que…?» y la memoria del saqueo no van como bloques aparte (se entra desde el menú y desde la franja del contador); y como mucho 2 noticias propias por sección, sin titulares de agencias al lado. No volver a alargarla.

**Todo gratis (dueño, 11 dic. 2026: «que el pueblo y nuestros lectores puedan leer gratis mucha información que desconocen»):** el diario se lee entero sin pagar, sin registro y sin muro de pago. Las investigaciones largas también.

**Quién paga el diario (pedido del dueño, 10 dic. 2026):** no hay publicidad ni patrocinadores; todo sale del bolsillo de quienes lo hacen. Se dice en el pie de todas las páginas y en `/quienes-somos/`. No añadir anuncios, contenido patrocinado ni enlaces pagados.

**Quién hace el diario (dato del dueño, 10 dic. 2026):** la redacción son dos personas y herramientas de inteligencia artificial. Así lo dice `/quienes-somos/`. No escribir «nuestros periodistas» ni «nuestros reporteros», ni dar a entender que hay un equipo grande.

**Compartir:** cada noticia y cada página llevan un solo botón «Compartir». En el teléfono abre la hoja de compartir del propio teléfono; en el computador abre un menú (WhatsApp, Telegram, correo, Facebook, X y copiar enlace). Tiene que ser fácil: no añadir más botones. **Todo se puede compartir, una cosa por una** (pedido del dueño, 10 dic. 2026: «revisa todas las secciones para que sean compartibles todas una por una»): todas las páginas llevan «Compartir» arriba (secciones, temas, Colombia, «Lo que hay que saber», ayudas, páginas) y abajo; y cada pieza suelta de una página lleva su propio «Compartir» pequeño (`share_item` en `_macros.html`), que manda el enlace directo a esa pieza (`#id`): cada caso de la memoria del saqueo, cada ficha de «¿Cómo se arregla?», cada «¿Sabías que…?» y cada ayuda. Al añadir una página o un listado nuevo, ponerle lo mismo. Otra excepción (pedido del dueño, 10 dic. 2026: «los vídeos se deben poder enviar»): una noticia con vídeo lleva debajo del vídeo «Enviar el vídeo», que manda el archivo (en el teléfono, por WhatsApp u otra app; en el computador, lo descarga).

**Seguridad:** no publicar en la web ni en este repositorio direcciones, NIT, teléfonos ni nombres del equipo. Única excepción, ordenada por el dueño el 10 de diciembre de 2026: los dos nombres que figuran en `/nuestra-propuesta/` (ver esa sección). En ningún otro sitio se publican nombres. En el pie solo va «© Blanc International · Contacto». **Datos legales de la empresa (dueño, 10 dic. 2026):** en `/terminos/` y `/privacidad/` va solo lo mínimo que exige la ley (Decreto 1074 de 2015, art. 2.2.2.25.3.1): la razón social GUARDIANA GROUP S.A.S., su domicilio (Cartagena de Indias), el correo, la dirección de la empresa («Edificio Prodegi, pisos 17 y 18, Bocagrande, Cartagena de Indias (Colombia)», dada por el dueño el 10 dic. 2026) y el teléfono y WhatsApp de la empresa (+34 621 024 973, dado por el dueño el 10 dic. 2026; va solo en `/privacidad/`, que es donde lo exige la ley). Nunca el domicilio ni el celular personal de nadie, y en ningún otro sitio. El NIT no hace falta. El único correo del diario es **redaccion@blancinternational.co** (para derecho de respuesta, rectificaciones y denuncias); no usar ningún otro.

## Línea editorial (obligatoria)

- **Ni de derechas ni de izquierdas**: de las cosas bien hechas, de la lógica, del corazón y del bien hacer de la gente. Se critica a todos los gobiernos y a todos los partidos con la misma vara. Si una noticia golpea a un bando, se buscan también los casos del otro.
- **Datos antes que opiniones.** Cada cifra lleva su fuente, enlazada en `sources`. Nada de memoria: todo se verifica en internet el mismo día.
- **Colombia primero**: política, dinero público, corrupción (pasada y actual), qué se habría podido hacer con ese dinero, privilegios, presupuesto, el terremoto y la reconstrucción, economía, banca, deporte. Después el mundo: política, economía y bolsa, tecnología, ciencia y avances, curiosidades, cultura.
- **Presunción de inocencia**: distinguir siempre condena / fallo fiscal / juicio / investigación / denuncia. Usar «presunto» cuando corresponda. Nunca llamar ladrón o delincuente a nadie sin condena.
- **Derecho de respuesta**: en notas sobre personas o entidades concretas, incluir lo que dijeron (campo `reply` o caja `> [!respuesta]`).
- **Derechos de autor**: nunca copiar párrafos de otros medios. Todo se reescribe con palabras propias. Como máximo una cita corta (menos de 15 palabras) por fuente.
- **Nunca una noticia plana o aburrida.** Cada nota necesita un gancho: qué se habría podido hacer con esa plata, comparaciones que sorprendan, el antes y el después, lo que nadie está contando, el dato que el lector va a repetir en la mesa. Interesante siempre, pero sin exagerar ni inventar.
- **No basta con denunciar: hay que decir cómo se arregla.** Toda nota de Colombia sobre un problema (plata pública, violencia, educación, justicia, salud, bolsillo) lleva una caja `> [!arreglo]` con lo que ya funcionó en otro país o ciudad, o con lo que proponen los expertos, siempre con fuente. Ver «¿Cómo se arregla?» más abajo.
- **Violencia y orden público**: se cubre siempre, con cifras de todos los gobiernos medidas con la misma vara (este, el anterior y los de antes), con lo que dicen las comunidades y sin dar por probado lo que solo es versión oficial.
- **Alcaldías y gobernaciones**: buscar cada semana contratos, gastos y obras de municipios y departamentos (SECOP, contralorías, Transparencia por Colombia, veedurías), no solo del Gobierno nacional. Preguntar siempre qué se habría podido hacer con esa plata.
- Estilo atrapante pero veraz: titular claro con la cifra clave, `dek` con los 2 o 3 datos más fuertes, cajas «¿Sabías que…?» o «Para dimensionarlo» que traduzcan las cifras a cosas cotidianas (viviendas, hospitales, salarios mínimos, pesos por colombiano). Cerrar con una pregunta que invite a comentar.

## Lenguaje sencillo (obligatorio)

Escribimos para que nos entienda **un niño de 10 años y una persona de 90**, sin dejar de ser profesionales.

- Frases cortas: una idea por frase, máximo unas 20 palabras.
- Palabras de todos los días. Si hay que usar un término técnico (tutela, UTL, fallo fiscal, CONPES, usura…), se explica la primera vez y se añade al `glosario`.
- Nada de abreviaturas en cifras: «$54.589 millones», no «$54.589 M»; «billones», no «B»; «31 veces», no «31×».
- Titular directo con la cifra clave, redondeada si ayuda («$55 millones al mes», «2 de cada 10»).
- Listas con viñetas para enumerar datos; tablas solo si se entienden de un vistazo.
- Cada artículo lleva `simple`: 3 frases que resumen lo esencial. Salen justo debajo del titular como «Lo más importante» (pedido del dueño, 10 dic. 2026: quien no quiera leerla toda, lee lo más importante).
- Traducir las cifras a cosas cotidianas: viviendas, salarios mínimos, pesos por colombiano.
- **Explicar siempre muy claro** (pedido del dueño, 10 dic. 2026, 23:56: «hay que explicarle muy claro al cliente, que sea fácil de entender siempre… claro, entendible y profesional a la vez»): toda guía con cuentas empieza con el bloque «Antes de empezar: cómo leer estas cuentas». Explica cada palabra que se va a repetir (lo que entra, lo que sale, inversión, funcionamiento, plata por habitante, «de cada 100 pesos») con un ejemplo de todos los días (las cuentas de una casa) y un ejemplo con números. Las etiquetas se entienden solas: «Lo que entra», «Lo que sale», «Plata por habitante»; no «Entra», «Sale» ni «De dónde sale». La plata por habitante siempre lleva la aclaración de que no es plata que le llegue a cada persona.

## Interacción con el lector (obligatorio)

Somos un diario de nueva generación: el lector participa.

- Cada artículo lleva `adivina`: una pregunta de 4 opciones sobre el dato más sorprendente de la nota, con la respuesta correcta (`correcta`, contando desde 0) y una explicación con su fuente (`explica`). Sale al final del texto, como «¿Te quedó claro?» (desde el 10 dic. 2026: arriba va el resumen, que daría la respuesta).
- La respuesta correcta debe estar verificada y aparecer en el cuerpo de la nota. Las opciones falsas deben ser creíbles, no absurdas.
- Cerrar siempre con una pregunta concreta que invite a comentar.

## ¿Cómo se arregla? (obligatorio)

La sección grande del diario es `/colombia/como-se-arregla/`: lo que ya funcionó en otros países para los problemas de Colombia. El lector apoya cada cambio con un botón y comenta. Sus fichas están en `data/arreglos.json`.

- **Solo lo que se midió.** Cada ficha lleva: la cifra del problema en Colombia con su fuente, uno o dos lugares donde algo funcionó con el resultado medido (años y cifras), lo que Colombia ya tiene, y el campo `ojo` con los límites y las críticas del modelo. El campo `ojo` es obligatorio: nada de propaganda ni de recetas mágicas.
- **Sin partido.** Se proponen ideas, no personas ni partidos. Vale igual una idea que guste a la derecha o a la izquierda si tiene resultados. No se pide el voto por nadie.
- **Clasificado por temas** (`categorias`): plata pública, educación, hambre y desigualdad, seguridad, justicia, política. Se pueden añadir: economía y bancos, salud, energía, discapacidad, campo.
- **Viva, no fija** (pedido del dueño, 10 dic. 2026): `build.py` busca qué noticias enlazan a cada ficha (enlace `/colombia/como-se-arregla/#id` o `nota_blanc`) y las pone en la ficha («Las noticias que lo cuentan») y arriba de la página («Hoy en las noticias»). Las 3 fichas de la portada son las de las noticias más recientes. Por eso cada noticia de un problema enlaza a su ficha.
- **El `id` de una ficha no se cambia nunca**: los apoyos de los lectores van atados a él. `portada` elige las 3 fichas que salen en la portada.
- **Cada edición** intenta añadir una ficha nueva o mejorar una con un dato más reciente, y enlaza desde la noticia del día a su ficha (`nota_blanc` en la ficha y caja `> [!arreglo]` en la noticia).
- Los apoyos se guardan en Supabase (tabla `votes`, en `supabase/schema.sql`). No tienen valor legal y la página lo dice. No se piden nombres, correos ni cédulas. **La tabla `votes` solo guarda qué se apoya y un código al azar del teléfono** (rediseño del 10 dic. 2026, porque las opiniones políticas son datos sensibles): la huella de la conexión va aparte, en `vote_limits`, con una clave al azar que cambia cada día, y se borra sola a las 24 horas. No volver a guardar la huella junto al voto.

### «Nuestra propuesta» (opinión)

`/nuestra-propuesta/` (`content/pages/nuestra-propuesta.md`) es la opinión de quienes hacen el diario: los cambios que proponen, enlazados a las fichas. Reglas:

- Es **opinión** y lo dice arriba. Nunca se mezcla con las noticias ni se cita en ellas como si fuera un hecho.
- **Qué propone (dictado por el dueño el 10 dic. 2026):** un cambio de raíz en el gobierno, en los sueldos y en la justicia. Seis bloques: dar ejemplo desde arriba (quien gobierna gana **dos salarios mínimos**, y los jueces de todos los niveles también: cambiado por el dueño el 11 dic. 2026; antes era un salario mínimo. Confirmado por el dueño el 11 dic., 06:54: «máximo 2 salarios mínimos para todos los jueces y un sistema de anticorrupción para que no puedan ser corruptos»: bienes y cuentas a la vista, casos por sorteo y audiencias grabadas. Lleva su «Ojo»: con los jueces el riesgo es mayor, hay que cambiar leyes y ningún sistema borra la corrupción. Ampliado el 11 dic., 07:20: «los ministros también… todo el gobierno y política de Colombia máximo 2 salarios mínimos por ley»: vale también para vicepresidencia, viceministros, gobernadores, alcaldes, diputados y concejales; la cuenta del ahorro de todos los cargos no está hecha), primero los más frágiles (niños, discapacidad, enfermedad mental), salud y educación gratis y buenas, luz que se pueda pagar y crédito sin usura, cada peso a la vista, y una justicia que funcione. Todo se decide con el voto de la gente (referendo).
- **Cada bloque lleva su «Ojo»**: lo que salió mal, lo que cuesta o lo que todavía no se sabe. Cada cifra nueva lleva su enlace a la fuente. Lo que ya tiene ficha o noticia en el diario se enlaza ahí.
- **No se prometen porcentajes sin la cuenta hecha.** El dueño preguntó por bajar la luz a la mitad: hoy no hay datos que lo demuestren para todo el país, y la página lo dice. Si aparece el dato medido, se cambia.
- **Luz pública y gasolina: metas, no promesas** (dueño, 11 dic. 2026, 07:24: «la luz pasa a pública… no habrá ganancias para nadie… intentar luz gratis para todos y solo cobraremos impuesto para el mantenimiento»; 07:25: «si no se puede llegar hasta ahí, pues el 50 %»; 07:26: gasolina comprada a Venezuela, «el galón a 5.000 pesos, por ejemplo»). Van en «Nuestro proyecto» y en «Nuestra propuesta» como **meta**, con su «Ojo»: la Constitución (art. 365) obliga a pagar antes a las empresas; EPM ya es pública y el recibo sube igual; falta la cuenta de cuánto ganan las empresas; y hoy unos $5.000 del galón son impuestos, transporte y márgenes (CREG, circular 339 de 2026). Cuando la cuenta esté hecha, se cambia.
- **La ayuda va según el ingreso del hogar, no según el estrato** (el dueño pidió usar el mejor ejemplo del mundo si lo había; es lo que dice la ficha `subsidios-por-ingreso`).
- Los temas que el dueño pide y aún no tienen datos van en «Lo que estamos estudiando», sin propuesta, hasta que salga la noticia con sus fuentes.
- **No se pide el voto** por ninguna persona ni partido, ni se anuncia ninguna candidatura. Eso solo lo decide y lo redacta el dueño.
- **Nombres:** el dueño ordenó de forma expresa (10 dic. 2026) publicar aquí los nombres de las dos personas que hacen el diario y el nombre de su movimiento ciudadano. No se quitan ni se añaden otros sin una orden nueva, y no se repiten en noticias ni en otras páginas.
- **Enlace al movimiento:** desde el 10 dic. 2026 la página del movimiento vive en el diario, en `/la-gran-colombia/`, y «Nuestra propuesta» la enlaza.
- Las noticias siguen midiendo a todos con la misma vara. Si una noticia toca a alguien del diario, se dice.

### «Dos en uno»: diario y movimiento (`/diario-y-movimiento/`)

Pedido del dueño (10 dic. 2026: «explicar por qué somos 2 en 1, diario y partido político para solucionar»). Explica por qué el diario cuenta los problemas y el movimiento lleva las soluciones a la política, y las reglas que separan las dos cosas (noticia y opinión separadas, nunca pedir el voto en las noticias, la misma vara, presunción de inocencia, derecho de respuesta, errores a la vista, sin publicidad, sin datos personales, la ley al pie de la letra para el socio extranjero). **Dice «movimiento ciudadano», nunca «partido»**, aunque el dueño lo llame así: para ser partido hace falta la personería jurídica del CNE. Sin nombres (van solo en «Nuestra propuesta»). La enlazan «Quiénes somos», «Nuestra propuesta», el pie del diario y el pie del movimiento (`to_diario.py`, paso 9l).

### La Gran Colombia: la página del movimiento (`/la-gran-colombia/`)

Pedido del dueño (10 dic. 2026): la página del movimiento, con su diseño propio (la que cambia de color al bajar), dentro del diario y con acceso en la barra de arriba.

- **Archivo:** `root/la-gran-colombia/index.html` y sus fotos. No usa las plantillas del diario. `build.py` la copia tal cual, le pasa la conexión pública de Supabase y la pone en el mapa del sitio.
- **Nombre:** «movimiento ciudadano» (al dueño le gustó). Nunca «partido» mientras el Consejo Nacional Electoral no le dé personería jurídica.
- **Lo dice arriba y en el pie:** es el movimiento de las dos personas que hacen el diario, y el diario sigue midiendo a todos con la misma vara.
- **Volver al diario desde cualquier parte** (pedido del dueño, 10 dic. 2026): en el movimiento, la primera pestaña de la barra de abajo es «Blanc»; en «Nuestro proyecto», la franja de arriba («← La Gran Colombia · Blanc International») queda fija al bajar. No quitarlas.
- **Los apoyos ya tienen su tabla en Supabase** (creada con permiso del dueño el 10 dic. 2026, 17:07, con el diseño nuevo de `supabase/schema.sql`; comprobado: `vote_counts` responde 200 y la tabla no se puede leer desde fuera). Si algún día se cambia ese SQL, se vuelve a ejecutar en el editor SQL de Supabase solo con permiso del dueño.
- **Actualizar como en el diario** (pedido del dueño, 10 dic. 2026): en la app instalada, tirar hacia abajo recarga la página del movimiento, con el mismo indicador de tres colores y el aviso «Actualizado · hora» (`to_diario.py`, paso 9f).
- **Página más corta** (pedido del dueño, 10 dic. 2026: «redúcelo por secciones… dale paso a lo más importante»; `to_diario.py`, paso 9k): a la vista, el plan son las tarjetas de «Nuestro proyecto» (11 desde el 10 dic. 2026; se leen solas de su página al ejecutar `to_diario.py`). La cuenta, los casos, la justicia, «¿Sabías que…?», el plan largo, los 100 días y «Desde hoy» quedan plegados en «Para saber más» (no se borra nada; un enlace con # a algo de dentro lo abre solo). **Ojo:** el plan largo promete cosas que «Nuestro proyecto» no promete (luz a la mitad, medicamento en 48 horas, 6.000 equipos de salud, 200.000 cupos). Preguntar al dueño si se quita o se alinea.
- **Fotos del inicio que se deslizan** (pedido del dueño, 10 dic. 2026): Nathalie primero y, al deslizar, Francisco, con flecha y puntos para que se note. Está en `to_diario.py` (paso 9d).
- **Compartir:** botón «Compartir La Gran Colombia» en el inicio y en «Comparte» (`to_diario.py`, paso 9c).
- **Invitar a firmar** (pedido del dueño, 10 dic. 2026): en «Tu firma», el botón «Invita a alguien a firmar» (y el de después de firmar) comparte el enlace directo `/la-gran-colombia/#firma`; quien llega así ve latir el botón de firmar (`to_diario.py`, paso 9g).
- **TikTok del movimiento:** @lagrancolombia.co (decidido por el dueño el 10 dic. 2026: la cuenta es del movimiento, no del diario). El nombre visible pasa a «La Gran Colombia» desde el 17 dic. 2026 (TikTok solo deja cambiarlo cada 7 días). El diario puede abrir después su propia cuenta (@blancinternational estaba libre).
- **Firma doble** (10 dic. 2026, 19:30, con permiso del dueño): aplicado en Supabase `supabase/2026-12-10-firma-repetida.sql`. Si desde la misma conexión y el mismo tipo de teléfono ya se contó un compromiso en las últimas 24 horas (por ejemplo, desde Safari y después desde la app), se pregunta «¿Eres otra persona?» antes de contar otro. Comprobado: prueba que se deshace sola (`primera=7 segunda=repetido`) y la web pública responde. Las dos firmas de prueba del dueño siguen contadas: no se pueden distinguir de las demás.
- **Sin datos personales:** el compromiso de firma y «Tu voz» se cuentan sin nombre, con la misma función de apoyos de «¿Cómo se arregla?» (`cast_vote` y `vote_counts`; elementos `lgc-compromiso` y `lgc-voz-q1-a` … `lgc-voz-q5-d`). No pedir nombres, celulares ni cédulas sin una política de datos con responsable y un canal de contacto propio del movimiento, y sin permiso del dueño.
- **Condenados y casos:** solo sentencias comprobadas, con su fuente. Se quitaron el 10 dic. 2026, hasta verificarlos uno por uno: Iván Moreno, Otto Bula, Mario Castaño, Musa Besaile, Alejandro Lyons, Kiko Gómez, Gustavo Malo y Luis Gustavo Moreno. Olmedo López aceptó los cargos en mayo de 2026: poner su pena cuando se compruebe.
- **Pendiente de verificar en esa página:** las cifras de «La justicia, en números» (4 % de sentencias, 93 % sin pasar de indagación, 20 casos prescritos al día, 44 de cada 100 absoluciones), la malla vial de Bogotá (22 % y $12 billones), los 67 niños muertos por desnutrición en La Guajira en 2023 y los sueldos de los parlamentos extranjeros.
- **Francisco es español:** no puede formar parte del comité inscriptor, firmar ni financiar la campaña (Ley 1475 de 2011, artículo 27). Su papel en el movimiento, consultarlo con un abogado electoral.
- **«Nuestro proyecto» (`/la-gran-colombia/proyecto/`)** (pedido del dueño, 10 dic. 2026): el proyecto político completo, área por área (seguridad y cocaína primero; luz y gasolina; educación; salud; «gota a gota»; corrupción; justicia; salario mínimo para quien gobierna; los más frágiles; de dónde sale la plata; la Gran Reforma; cómo vamos a llegar). Lo genera `/home/claude/lgc/proyecto.py` (todo el texto y las fuentes están ahí: se cambia ahí y se vuelve a ejecutar). Cada área lleva «Hoy» (cifras con fuente), «Lo que haremos», «Dónde ya funcionó» (solo lo medido, casi todo de las fichas de «¿Cómo se arregla?»), «Cuánto cuesta y de dónde sale», «Cuándo» y «Ojo». **En tres niveles** (pedido del dueño, 10 dic. 2026: «más profesional, de primer nivel mundial y fácil de entender»): arriba, «El proyecto en un minuto» (una tarjeta con una frase por área); en cada área, la frase (`FRASES`), la cifra principal y tres puntos (`TRES`); y, al tocar «Ver el plan completo», todo lo demás con sus fuentes y su «Ojo». Las frases y los puntos salen de «Lo que haremos»: no añaden promesas nuevas. Si una cuenta no está hecha, se dice; no se inventan cifras. **Once áreas desde el 10 dic. 2026** (pedido del dueño: «analices Colombia profundamente… dónde podemos ahorrar… no solamente a nivel nacional, sino también de municipios»): «La plata de todos» (id `plata`: deuda, intereses, evasión, descuentos de impuestos, contratos de servicios; Jamaica e India) y «La plata de tu municipio» (id `municipios`: auditorías por sorteo, pliegos tipo, presupuesto participativo). Sus datos salen de la guía «Las cuentas de Colombia» y de las fichas `deuda-que-baja` y `auditorias-por-sorteo`. El ahorro se dice con ejemplos y como «cuenta de La Gran Colombia», nunca como promesa. **Gráficas** (pedido del dueño, 10 dic. 2026): cada área lleva una a la vista (`GRAF`) y puede llevar más dentro del plan (`GRAF2`); solo con cifras que ya están en la página o en el diario, con su fuente. **Compartir esta parte**: cada área tiene su enlace, que manda `/la-gran-colombia/proyecto/#id` con la frase del área. **Diseño minimalista** (pedido del dueño, 10 dic. 2026): sin cajas ni fondos; rayas finas, letra con serifa y los colores de las franjas. Los estilos van al final de `CSS`. La tarjeta `.c1` no cambia de forma: `to_diario.py` la lee para las tarjetas del movimiento. Se entra desde el botón grande y dorado que va debajo del nombre del movimiento (pedido del dueño, 10 dic. 2026: «más grande y más abajo»; ya no va en la franja de arriba) y desde la parte del plan (`to_diario.py`, pasos 9 y 9h).
- **El voto:** la ley solo permite pedirlo en los tres meses antes de cada elección (Ley 1475 de 2011, art. 35). Hasta entonces, el proyecto pide compromiso, voz, difusión y, cuando toque, firmas.
- **Calendario (verificado el 10 dic. 2026):** elecciones locales el 31 oct. 2027 (comités de firmas hasta el 30 jun. 2027; inscripción de candidatos hasta el 31 jul. 2027); Congreso en marzo de 2030 (umbral del Senado en 2026: 584.362 votos); Presidencia en mayo y junio de 2030. Un alcalde que quiera ser presidente debe dejar el cargo un año antes de la elección (Constitución, art. 197).

### El reto (quitado) y los indicadores

- **El reto se quitó el 10 dic. 2026, de momento** (pedido del dueño): ya no hay franja del reto en la portada y `/reto/` lleva a la portada. **No se ofrecen premios ni dinero**: ningún diario serio lo hace. Las preguntas `adivina` de cada noticia se quedan.
- `data/indicadores.json`: inflación, tasa del Banco de la República, usura y salario mínimo que salen en la franja de arriba junto al dólar y al euro. Cada edición revisa si salió un dato nuevo y lo cambia ahí.
- `data/bolsas.json`: bolsas, materias primas y grandes empresas del mundo en la misma franja (pedido del dueño, 10 dic. 2026: S&P 500, Nasdaq, Dow Jones, DAX, IBEX, Nikkei, Brent, café, oro, Ecopetrol, Nvidia, Apple…). Los precios llegan solos (`fetch_live.py`, como mucho cada 10 minutos, con al menos 15 minutos de retraso) y cada uno lleva a su página oficial. Si en 4 días no llega ningún dato, no se muestran. Con tantos datos, la franja pasa sola también en el computador y se para al poner el ratón encima.
- **Cada dato de la franja lleva a su fuente oficial** (pedido del dueño, 10 dic. 2026): al tocarlo se abre la página donde se comprueba (DANE, Banco de la República, Superintendencia Financiera, el decreto, el Banco Central Europeo). Por eso cada dato de `indicadores.json` lleva `fuente` y `url`. Al cambiar un dato, cambiar también su `url`, y que sea la página oficial, no una noticia.

### Investigaciones pendientes (pedidas por el dueño, dic. 2026)

Hacer una por edición, con datos verificados y su ficha de «¿Cómo se arregla?»:

1. **Congreso**: asistencia, llegadas tarde, sesiones levantadas por falta de quórum y lo que cuesta cada sesión. Comparar con otros parlamentos.
2. **Bancos y usura**: tasas de crédito y de tarjetas en Colombia frente a otros países, el «gota a gota» y qué hicieron otros para abaratar el crédito. Actualizar `bancos-usura-y-margenes`.
3. **Discapacidad**: ayudas y pensiones en Colombia frente a países de ingreso parecido. Actualizar `discapacidad-colombia`.
4. **Energía**: cuánto se paga de luz en la Costa y en el resto del país, subsidios y qué hacen los países con mucho sol.
5. **Los grandes saqueos de los últimos 30 o 40 años**: ampliar `data/casos.json` con su estado judicial real y qué se habría hecho con esa plata.
6. **Cárceles y casa por cárcel**: quién la recibe y por qué, con cifras. Presunción de inocencia siempre: de ninguna persona se dice que es culpable sin condena en firme.
7. **Las cuentas del país, a la vista**: cuánta plata entra, cuánta se gasta, cuánto se debe y a quién, explicado con 100 pesos. Qué países publican sus cuentas en tiempo real. **Hecha el 10 dic. 2026** (`cuentas-de-colombia-cuanto-entra-cuanto-se-gasta-cuanto-se-debe`, ficha `deuda-que-baja`). La segunda parte, municipios y departamentos, salió el mismo día (`cuentas-de-tu-alcaldia-municipios-departamentos-plata-publica`, ficha `auditorias-por-sorteo`). La tercera parte, las cinco ciudades grandes, también (`cuentas-de-tu-ciudad-presupuesto-2027-bogota-medellin-cali-barranquilla-cartagena`: presupuesto de 2027 por habitante, pago de deuda y qué sube y qué baja; cada ciudad tiene su ancla, `#bogota`, `#cartagena`…). La cuarta, nueve capitales medianas con la plata que entra y cómo se reparte (`presupuesto-2027-bucaramanga-cucuta-…-pasto`). Falta: las capitales que quedan (Villavicencio, Armenia, Neiva, Popayán…) y qué países publican sus cuentas en tiempo real.
8. **Salud**: qué cubre hoy el sistema, cuánto paga la gente de su bolsillo y cómo lo resuelven países de ingreso parecido.
9. **Educación cara**: cuánto cuesta estudiar (colegio y universidad) frente al ingreso de una familia, y modelos que la abarataron.
10. **La factura de la luz**: por qué es tan cara en la Costa, cuánto bajaría con energía solar y eólica (La Guajira) y qué países lograron bajar la cuenta. No prometer porcentajes: publicar solo lo que esté medido.
11. **Partidos políticos, uno por uno**: qué prometió cada partido, qué hizo cuando gobernó o legisló, y sus casos judiciales con su estado real. La misma ficha y las mismas preguntas para todos los partidos. Resumen de 5 líneas y un «¿Adivinas?» por partido.
12. **Los presidentes de los últimos 30 años** (desde 1994): qué prometió cada uno y qué cumplió, con cifras del inicio y del final de cada gobierno (pobreza, homicidios, deuda, empleo). Misma tabla para todos.
13. **Los escándalos por ciudad y departamento**: la memoria del saqueo ordenada por regiones, para que cada lector encuentre los de su tierra.
14. **Países que salieron adelante**: qué hicieron Singapur, Corea del Sur, Estonia o Irlanda, cuánto tardaron, qué costó y qué no se puede copiar.
15. **Cómo trabajan los mejores diarios del mundo** (correcciones a la vista, datos abiertos, explicadores, periodismo de soluciones) y qué falta aplicar aquí.
16. **Gasolina y vecinos**: precios, subsidios y qué tan viable es comprar combustible a países vecinos, con lo que digan Ecopetrol, el Ministerio de Minas y los expertos.
17. **Peajes**: cuántos hay, quién los cobra (el Estado o una empresa con concesión), cuánto recaudan y a dónde va esa plata. Comparar con otros países. No decir que Colombia es «de los países con más peajes» sin el dato que lo pruebe.
18. **Vías, huecos y muertes en carretera**: cuánta gente muere al año, cuánta plata hay para mantenimiento y qué hicieron los países que bajaron las muertes.
19. **El orden en el Congreso**: qué dicen las reglas sobre la atención y el uso del celular en las sesiones y cómo lo manejan otros parlamentos. Con datos y reglas, no con impresiones. Va junto a la número 1.
20. **Colombia con corrupción y sin ella**: ampliar `donde-deberia-estar` con ejemplos que se vean (vías, hospitales, colegios). Solo estimaciones con fuente, dichas como estimaciones.

21. **El 4×1000**: nació en noviembre de 1998 como un cobro de un año (2×1000) y se quedó. Cuánto recoge ($16,2 billones en 2025, según la DIAN), a quién le pesa más y con qué se reemplazaría si se quita. Qué plan tiene el Gobierno.
22. **La «vacuna» (extorsión)**: cuántas denuncias hay, a quién le cobran (tiendas, transportadores, vendedores de la calle), en qué ciudades y qué funcionó en otros países para acabarla.

23. **«Lo que ganan los que mandan»** (pedido del dueño, 11 dic. 2026: «de todos los sectores que sean públicos… para que la gente sepa con detalle todo»): una nota por sector, con la misma forma: «Antes de empezar: cómo leer estas cifras», la escalera con gráfica, cuántos salarios mínimos son y el decreto oficial. Segunda entrega (11 dic.): el Gobierno (`cuanto-gana-el-presidente-de-colombia-y-los-ministros`: presidente, unos $52 millones, cifra aproximada; vicepresidente, $41.335.491; ministro, $30.770.246; viceministro, $17.060.248; faltan el decreto con el total del presidente y los jefes de los órganos de control). Primera entrega: jueces (`cuanto-gana-un-juez-en-colombia`; falta el total oficial del magistrado de tribunal: buscar el Decreto 0313 de 2026). Siguen: fiscales y procuradores, presidente y ministros, altos cargos, gobernadores y diputados, militares y policías, maestros y médicos públicos.
24. **Los casos de corrupción en la justicia**, caso por caso y con su estado real (condena, juicio o investigación), cada uno verificado el mismo día.
25. **Para «Nuestro proyecto»** (pedidos del dueño, 10 y 11 dic. 2026): cómo llevar más plata a salud y educación; dónde hacer plantas de viento y de sol, sitio por sitio, y cuánto bajaría la factura (el dueño quiere 50 % o más: **no se promete sin la cuenta hecha**); cómo bajar la deuda del país; y qué hicieron los países con menos corrupción y castigo más firme. Primero la noticia con sus fuentes; después entra al proyecto.

26. **El negocio de la luz: ¿público o privado?** (pedido del dueño, 11 dic. 2026). Primera parte publicada (`de-quien-es-el-negocio-de-la-luz-en-colombia-publico-o-privado`): seis empresas tienen el 72 % de las plantas; EPM es pública, Enel mixta, Isagén, Celsia, AES y Tebsa privadas. Falta la segunda parte: las torres grandes (ISA y otras), cuánto gana cada empresa y cuánto gira a su dueño, cifras de 2026 por empresa y el futuro de Air-e.
27. **Los presidentes, uno por uno, desde hace 30 años** (pedido de nuevo el 11 dic. 2026, 07:16: «investigación completa… con el máximo de información verificada»). Es una serie: una entrega por presidente (Samper, Pastrana, Uribe, Santos, Duque, Petro y el actual), todas con la misma ficha: cifras al llegar y al irse (pobreza, homicidios, desempleo, deuda, crecimiento), promesas principales con punto verde o rojo y sus dos fuentes, y casos judiciales con su estado real. La misma vara para todos.

28. **Desigualdad y hambre** (dueño, 11 dic. 2026, 07:28: «no puede haber niños ni familias con hambre… y los servicios sociales aplicados desde ya, como España»): cuánta desigualdad hay, cuántos niños y familias pasan hambre, qué servicios sociales tiene España y cuánto costaría aquí. Ficha `hambre-con-metas`.
29. **El campo: grandes cosechas** (07:29: «hay mucha tierra buena para cultivar y agua»): cuánta tierra sirve y cuánta se usa, qué se importa que se podría sembrar aquí y qué hicieron los países que lo lograron.
30. **Los recursos: petróleo, minas, carbón, oro, gas** (07:34): cuánto produce el país, quién lo saca, cuánto deja en regalías e impuestos y a dónde va esa plata.
31. **Normas de tránsito y una policía respetada, con castigo firme** (07:36: «como en España… copia modelos actuales que funcionen»), y **una justicia rápida** (07:38: «ahora tarda años… explicado en nuestro proyecto cómo se hará»). Primero la investigación con cifras; después entra a «Nuestro proyecto».

32. **Alcaldías y gobernaciones: las finanzas de cada una y un ranking** (dueño, 11 dic. 2026, 07:40: «noticia y después en investigaciones»). Con la misma vara: plata por habitante, cuánto es propio y cuánto llega de la Nación, deuda e inversión. Fuente común para todas (el CHIP de la Contaduría o el DNP), no comunicados sueltos.
33. **Los escándalos, uno por uno** (07:40-07:41: «destapa todas las cosas que puedas… la gente merece conocer la verdad»). Se hace con las reglas de siempre: cada caso verificado el mismo día, con su estado real (condena, fallo fiscal, juicio, investigación o denuncia), presunción de inocencia y derecho de respuesta. Nada de rumores ni de «sabotajes» sin prueba.

34. **Gasolina: ¿comprarla a Venezuela o producirla aquí?** (dueño, 11 dic. 2026, 07:46: «¿será más barata seguro que producirla nosotros? Haz una investigación ahí también profunda»). Cuánta gasolina produce Colombia y cuánta importa, de dónde, a qué precio; qué produce y qué exporta hoy Venezuela; sanciones; calidad; y la cuenta del galón puesto en Colombia. Sin dar por hecho que es más barata.

**Pedidas de nuevo por el dueño el 10 dic. 2026, van primero:** la 10 (la luz y La Guajira: analizar a fondo el viento y el sol), la 7 (las cuentas del país), la 8 (salud), la 9 (educación), la 13 (lista de municipios con casos, cada uno con su estado real: condena, fallo fiscal, juicio, investigación o denuncia), y las nuevas 17, 18, 19, 21 y 22. También la 6 (casa por cárcel y penas) y la 12 (lo que prometió y lo que cumplió cada gobierno de los últimos 30 años): el dueño la quiere como **una sección propia**, con un punto verde en lo cumplido y uno rojo en lo no cumplido, promesa por promesa. La misma vara y el mismo número de promesas para todos, cada una con la fuente de la promesa y la fuente del resultado; lo que quedó a medias se dice que quedó a medias.

Datos ya comprobados para la 10 (10 dic. 2026): la línea Colectora mide 475 km, estaba hecha en un 90 % en julio de 2026 y se aplazó a abril de 2027 porque faltan por consultar 18 comunidades; ninguno de los siete parques eólicos que debe conectar (unos 1.050 megavatios, cerca del 10 % de la demanda máxima) está construido; producir la energía es cerca de un tercio de la factura.

**Investigación profunda con otras IA (pedido del dueño, 11 dic. 2026: «ayúdate de las IA en modo investigación, ChatGPT»):** para las investigaciones grandes se puede pedir un informe a ChatGPT en modo «Investigación en profundidad» desde el Chrome del dueño. El 11 dic. 2026 la cuenta gratis de ChatGPT respondió «Se ha alcanzado el límite de tasa» y no hizo el informe; Gemini ya no muestra «Deep Research» a la vista (solo «Chat» y «Tarea»): preguntar al dueño antes de usar «Tarea». Su informe es solo una pista: cada cifra se comprueba en su fuente original el mismo día, y no se copia su texto. Si su dato y la fuente no coinciden, manda la fuente.

## Investigaciones (antes «Imperdibles»; `/investigaciones/`)

**Cambio de nombre** (pedido del dueño, 11 dic. 2026, 07:10: «quiero una sección que se llame Investigaciones… sustituye a Imperdibles y guías»): la sección se llama «Investigaciones» en el menú, en la portada, al final de cada noticia y en su página, que ahora es `/investigaciones/` (`/imperdibles/` lleva sola allí). Enlaza a la memoria del saqueo para los grandes casos. Las noticias se siguen marcando con `imperdible: true`; lo que sigue vale igual.

Pedido del dueño (10 dic. 2026, al ver la comparación de sueldos de congresistas): «las noticias escandalosas son las que quiero que la gente pueda ver enseguida y que no se las pierda… que quede para verla junto con otras en una sección para siempre después de ser noticia en portada».

- **Primero noticia principal, después aquí para siempre** (dueño, 11 dic. 2026, 07:33: «todo eso lo quiero en investigaciones… primero como noticia principal; después lo pasas automático a investigaciones para que quede ahí siempre»): cada investigación nueva sale con `featured: true` e `imperdible: true`. La que era principal pasa a `segunda: true`. Como lleva `imperdible`, cuando sale de la portada se queda sola en `/investigaciones/`.
- **Serie «Los presidentes, uno por uno»** (tema `presidentes`): primera entrega, Samper (`gobierno-de-ernesto-samper-1994-1998-lo-que-prometio-y-lo-que-cumplio`). Todas con la misma ficha: «Cómo leer esta serie», quién y cuándo, cifras al llegar y al irse (desempleo, crecimiento, inflación, homicidios, plata social, pobreza), **cuatro promesas** con 🟢 🟡 🔴, casos ante la justicia con su estado real, respuesta, «Lo que no pudimos comprobar todavía» y la próxima entrega. **Las cuatro promesas son siempre las mismas** (así la vara es igual): su bandera principal, el empleo, el crecimiento y la inflación. Segunda entrega, Pastrana (`gobierno-de-andres-pastrana-1998-2002-lo-que-prometio-y-lo-que-cumplio`), con una parte más, «Lo que casi nadie recuerda» (el 4×1000, el IVA, el Plan Colombia). Cada entrega enlaza a la anterior y a la siguiente. Siguen Uribe, Santos, Duque, Petro y De la Espriella. Falta en las dos primeras: deuda, salario mínimo, pobreza comparable; en la de Samper, homicidios año por año; en la de Pastrana, los escándalos de su gobierno (Dragacol, Chambacú…) con su estado real.
- **Qué entra:** noticias de Colombia con una cifra fuerte y verificada sobre sueldos del poder, privilegios y plata pública (no denuncias sin probar ni noticias del día). Se marcan con `imperdible: true` y `imperdible_t: "título corto"`; `imperdible_orden` (opcional) la sube. La cifra que se muestra es `cover.number`.
- **Dónde sale:** primera del menú («Lo importante»), una franja en la portada justo debajo de la noticia principal (4 en el computador, 3 en el teléfono; no repite la principal ni la segunda), un recuadro al final de cada noticia de la edición Colombia (3) y su página `/imperdibles/`, con todas, de la más nueva a la más antigua.
- **Cuando una noticia fuerte sale de la portada, se queda aquí.** Si la cifra cambia, se pone al día la noticia con `updated:`.
- **Nombre:** «Imperdibles», no «escándalos»: el diario no califica, muestra la cifra y su fuente. La misma vara para todos los gobiernos y partidos.
- **Diseño (pedido del dueño, 10 dic. 2026: «minimalismo y máxima calidad de texto solemne»):** sin cajas ni fondos y sin botones: letra con serifa, la cifra grande y rayas finas. Textos sobrios y cortos. Vale para lo nuevo que se diseñe en el diario y en la página del movimiento. **Pero con orden de color** (queja del dueño el mismo día, 21:25: «todo está en el mismo tono»): minimalista no es de un solo tono. La cifra lleva el color de su noticia (`cover.tone`: rojo, dorado, azul o verde) con una raya corta encima; el titular va en tinta y el resumen en gris. Regla para todo lo nuevo: tres escalones que se distingan de un vistazo (color para la cifra o la etiqueta, tinta para el titular, gris para lo secundario), también en modo noche. Revisión de toda la web del 10 dic. 2026 (pedido del dueño: «revisa toda la web»), hecha en modo noche a 390 px: se dio color a las cifras de cada noticia (`.art-cover`) y de la noticia principal (`.hero-data`), a la calculadora de la memoria, a los títulos del pie (un color por columna) y a los temas de «Lo que hay que saber». Los estilos están al final de `static/style.css`. Para repetir la revisión: `/tmp/pt/t_rev.py dark` saca cada página entera.

**El menú «Secciones», en tres grupos** (pedido del dueño, 10 dic. 2026: «veo muchas secciones y hay mucho lío, la gente se puede perder»): «Lo importante» (Imperdibles, Lo que hay que saber, ¿Cómo se arregla?, Memoria del saqueo), «Noticias» (las secciones y el minuto a minuto) y «Para ti» (Ayudas y convocatorias, La Gran Colombia, Quiénes somos). No añadir grupos ni entradas sin quitar otra. **Con orden de color** (queja del dueño, 10 dic. 2026, 21:22: «se ve toda del mismo color, no veo orden visual ni de color»): cada grupo lleva un color de la bandera (dorado, azul y rojo), con su raya bajo el título y una marca en cada enlace; «Lo importante» va en una sola columna, más grande y con serifa (clases `g1`, `g2` y `g3` en `base.html`; estilos al final de `style.css`). El color solo ordena: sin cajas ni fondos. Probar en modo día y noche.

## Lo que hay que saber (ahora dentro de `/imperdibles/`)

**Unida a «Imperdibles» el 11 dic. 2026** (pedido del dueño: «fusiónalo con imperdibles para hacer la web más corta»): una sola página, `/imperdibles/`, con las cifras arriba y las guías debajo (`#guias`), en lista y sin fotos, por temas (cada tema conserva su ancla, `#servicios`, `#tu-ciudad`…). `/lo-que-hay-que-saber/` lleva sola a `/imperdibles/#guias`. Ya no tiene entrada en el menú (la de Imperdibles se llama «Imperdibles y guías») ni franja en la portada. Lo que sigue vale igual para marcar una guía (`saber:`).

Pedido del dueño (10 dic. 2026): «hay noticias que van cambiando cada día, pero hay otras de interés general que quiero que estén siempre, por secciones… para que la gente coja conciencia y sepa». Son **guías fijas**: no se pierden entre las noticias del día.

- **Temas** en `data/saber.json` (servicios, transporte, bolsillo, congreso, democracia, plata pública, seguridad, ayudas y derechos). Se pueden añadir más (salud, educación, gasolina…). «Tu voto y la democracia» nació el 10 dic. 2026 con «¿Se puede sacar a un presidente en Colombia?» (pregunta del dueño por la recogida de firmas de la exfiscal Angélica Monsalve): vale para cualquier presidente, con las dos versiones de su captura y sin tomar partido.
- **Una noticia entra** con `saber: <tema>`, `saber_t: "título corto"` y `saber_orden` (1 = la primera de su tema: es la que sale en la portada). Si el tema no existe, `build.py` se para con un aviso.
- **Dónde sale:** su página `/lo-que-hay-que-saber/`, el primer lugar de «Especiales» en el menú, el pie, la página de Colombia, una franja corta en la portada (una guía por tema, debajo de «Más de Colombia»), el recuadro «Siempre a mano» arriba de cada sección y una etiqueta en la propia noticia.
- **Tema «Tu ciudad»** (10 dic. 2026, pedido del dueño: cuentas «de todas las ciudades» y «los extras de la política… por ciudades»): la plata de tu alcaldía, las cuentas de las cinco ciudades grandes y cuánto ganan y qué extras tienen alcaldes y concejales (`cuanto-gana-un-concejal-y-un-alcalde-en-colombia-extras-por-ciudad`). Falta por comprobar, y la nota lo dice: el costo de los equipos de los concejales de Barranquilla y Cartagena, cuántos concejales tienen hoy carro blindado en cada ciudad (el último dato completo es de 2022) y los viáticos de cada concejo. **La plata que entra y cómo se reparte** (pedido del dueño, 10 dic. 2026, 21:45: «más datos por alcaldía, la plata que entra y cómo se distribuye»): cada ciudad lleva «Entra» (giros de la Nación, impuestos propios, crédito) y «Sale» (salud, educación, funcionamiento, deuda), de cada 100 pesos cuando se puede. Cuarta guía: nueve capitales medianas (`presupuesto-2027-bucaramanga-cucuta-pereira-ibague-santa-marta-manizales-monteria-valledupar-pasto`, cada una con su ancla, `#cucuta`, `#pasto`…). Bogotá ya tiene lo que entra (44 de cada 100 pesos son impuestos propios, 25 llegan de la Nación y 7 son créditos; Secretaría de Hacienda, vía La República). Falta: lo que entra en Cali y Medellín (sus comunicados no lo desglosan: buscarlo en los acuerdos o en el CHIP de la Contaduría), el detalle de Pasto, la aprobación de Villavicencio y las capitales que quedan (Armenia, Neiva, Popayán, Sincelejo, Riohacha, Tunja…). Cotejar las cifras de prensa con los acuerdos cuando se publiquen.
- **No caducan:** cuando sale un dato nuevo se pone al día la guía (con `updated:` y el dato nuevo), en vez de escribir otra nota igual.
- **Solo explicaciones de interés general** que sigan valiendo dentro de meses (qué pagas, cuánto cuesta, qué dice la regla). Una noticia del día no es una guía.

## Ayudas, convocatorias y leyes (`/ayudas-y-convocatorias/`)

Pedido del dueño (10 dic. 2026), «importantísima»: como el BOE de España, para que nadie se quede sin una ayuda, una beca, un empleo o una ley nueva por no enterarse. Está en «Secciones» (Especiales) y en el pie.

- **Guía «Ayudas que existen hoy»** (`data/ayudas.json`): cada ayuda con para quién, cuánto, cómo pedirla, cómo va, enlace oficial y fuente. **Revisarla cada semana**: montos, fechas y estado cambian. Al revisarla, cambiar `verificado`. Lo que está anunciado pero no abierto se dice así («Anunciado. Aún no abre»).
- **«Lo último de las entidades públicas»** (`data/oficial_feeds.json` → `scripts/fetch_live.py` → `data/oficial.json`): titulares automáticos de dominios oficiales (.gov.co y sena.edu.co), con filtro por tipo (ayudas, convocatorias, empleo público, leyes) y por región. Solo titular, entidad, fecha y enlace, como en el minuto a minuto. Si una región o un tipo no trae nada, se busca otra fuente oficial y se añade a `oficial_feeds.json`.
- **Siempre visible:** los trámites del Estado son gratis; nunca pagar a intermediarios ni dar claves. Nada de enlaces a páginas que no sean oficiales, salvo las fuentes de la guía.
- **Nunca subir a git un `data/oficial.json` de prueba.**

## Google y buscadores (crecimiento orgánico)

Cada nota debe poder encontrarse buscando en Google lo que la gente escribe de verdad.

- `slug` con las palabras que se buscan: `cuanto-gana-un-congresista`, no `nota-congreso-3`.
- Si el titular pasa de unos 65 caracteres, añade `seo_title`: versión corta con la palabra clave al principio («Megacárceles de De la Espriella: siguen sin terrenos ni plata»).
- `description` responde la pregunta del lector en 1 o 2 frases, con la cifra clave.
- `temas`: 1 a 3 claves de `data/temas.json` (terremoto, presupuesto, congreso, corrupcion, justicia). Si un asunto se repite y no tiene tema, créalo allí. Cada tema con 2 o más notas tiene su página `/tema/<clave>/`.
- Dentro del texto, enlaza 1 o 2 notas anteriores del diario relacionadas («Lee también…»).
- Si una nota anterior queda desactualizada, actualízala con `updated:` y el dato nuevo, en vez de repetir la misma historia.
- La web avisa sola a Google (sitemaps) y a Bing y otros buscadores (IndexNow) cada vez que se publica.

## Fotos

Las noticias principales (la de portada y las primeras de cada sección) **siempre** van con foto, como en los diarios serios. La portada muestra el segundo nivel solo con titular, así que la foto nunca se puede saltar en una nota nueva.


Cada artículo debe tener foto. Se añade en `data/photos.json` con el nombre exacto de un archivo de **Wikimedia Commons** con licencia libre (CC BY, CC BY-SA, CC0 o dominio público), un pie (`caption`) y un texto alternativo (`alt`). GitHub Actions la descarga, la recorta a 16:9 y pone autor y licencia en el pie. Nunca usar fotos de otros medios ni de agencias, ni retratos de personas reales: mejor lugares, edificios y objetos. **Ninguna foto se repite** (queja del dueño, 10 dic. 2026: «fotos duplicadas»; dos noticias seguidas salían con la misma foto): cada noticia lleva un archivo distinto de Commons, y que no se parezca al de las noticias del mismo tema (no tres fachadas del Capitolio seguidas). `build.py` avisa en su última línea («AVISO, FOTOS REPETIDAS») si dos noticias comparten archivo. Para comprobar un archivo nuevo sin salir del navegador: desde una pestaña de Chrome, `fetch("https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch=…&prop=imageinfo&iiprop=extmetadata|size|mime&format=json&origin=*")` da el nombre exacto, el tamaño y la licencia; y conviene mirar la miniatura (`Special:FilePath/<archivo>?width=420`) antes de usarla. Después del push, comprobar en el registro de GitHub Actions que salga «Foto OK» y no «Foto ERROR». Si la foto no es del hecho, el pie dice «Foto de archivo» o «Imagen de referencia».

**Vídeo en las noticias** (pedido del dueño, 10 dic. 2026): una noticia principal puede llevar un vídeo vertical propio de menos de 30 segundos (`video: {src, poster, caption}` en el artículo; archivos en `static/video/<slug>.mp4` y `.jpg`). Se hace con `/home/claude/tiktok/gen.py <nombre> blanc` (con la marca del diario, sin el sol del movimiento) y la música propia de `/home/claude/tiktok/musica.py`. Nunca vídeos de otros medios ni de agencias, nunca se reproduce solo y cada cifra lleva su fuente en pantalla. El vídeo no reemplaza a la foto.

## Diseño: «Blanc en movimiento» (rediseño del 10 de dic. de 2026)

El diario y la página del movimiento comparten la misma mano (pedido del dueño): tinta `#0a0f1e`, dorado `#f2c230`, azul `#2b57c8` y `#0f2250`, y rojo `#c8202f`. El fondo sigue siendo blanco: «Blanc» es blanco.

- **Franjas de color** (`.scene` con `data-scene="gold|blue|night"`, en `templates/home.html`): «¿Cómo se arregla?» va en azul profundo y el contador del saqueo en azul noche. Van a todo el ancho y se encienden una sola vez, al llegar a ellas.
- **Movimiento** (ampliado el 10 dic. 2026 a pedido del dueño, «como la página del movimiento»): los bloques y el texto de las noticias y páginas aparecen al bajar, los títulos grandes y los subtítulos entran palabra por palabra, bajo cada subtítulo se dibuja una raya dorada, las fotos entran con un leve acercamiento, las cifras grandes cuentan hasta su valor y cada noticia lleva una barra de lectura con los colores de la bandera. Está al final de `static/app.js` y de `static/style.css`. Al tocarlo, comprobar que tras bajar toda una noticia no queda ningún texto transparente.
- **Reglas**: sin librerías ni vídeos automáticos. Solo se anima lo que está más abajo de la pantalla; lo que ya se ve no se toca. Sin JavaScript, o si el lector pide menos movimiento, todo se ve completo y con su color. Las cifras terminan siempre en el texto exacto.
- **La cabecera** (decidida por el dueño el 10 dic. 2026, segunda versión): junto al logo, a la derecha, va el botón «Secciones» (☰), que abre el menú con el buscador, las secciones y los especiales. Debajo del logo, **toda la franja es un botón**: «La Gran Colombia · Movimiento ciudadano», fondo azul noche, el sol y una pastilla dorada «Entrar →» para que se note que se toca. La edición Internacional no lleva ni el menú ni la franja. Al cambiarla, medir de 320 a 1280 px que el logo no choca con «Secciones» y que todo se lee en modo día y noche.
- **Aviso «Blanc en tu pantalla de inicio»** (pedido del dueño, 10 dic. 2026: que no le salga a quien ya la tiene): dentro de la app no sale nunca; en Android y en el computador solo sale si el navegador dice que se puede instalar; en el iPhone, Safari no deja saber si ya está instalada, así que sale como mucho una vez al mes, con «Ya la tengo instalada» para no verlo más. En los navegadores de Instagram, Facebook, TikTok o Google no sale (allí no se puede instalar).
- **La hora**: en la barra de arriba, debajo de la fecha, va la hora exacta de Colombia, con segundos. Va un poco separada de la fecha, para que no se vea pegada (pedido del dueño, 10 dic. 2026). En el móvil sale solo la hora.
- **Minuto a minuto de la portada** (pedido del dueño, 10 dic. 2026): lo nuevo entra arriba y lo anterior queda debajo, en fila. Guarda 40 titulares y se recorre dentro del recuadro; abajo, «Ver cronología completa».
- **Nunca recargar sola la página** (10 dic. 2026): con el diario publicando cada 2 minutos, la recarga automática de la portada se repetía sin parar en la app del iPhone («la web se puso bloqueada y temblando»). Ahora, si hay una edición nueva, sale arriba «Hay noticias nuevas · Actualizar» y solo se recarga si el lector lo toca. El minuto a minuto se actualiza solo, sin recargar. **Excepción** (pedido del dueño, 10 dic. 2026: «que se actualice solo, automático»): si el lector vuelve a la app tras más de 3 minutos fuera y hay edición nueva, la portada (o una sección) se pone al día sola, como mucho una vez cada 10 minutos (freno contra el bucle). En una noticia nunca se recarga sola. Al abrir la app, el teléfono siempre pide la versión más nueva (`root/sw.js`).
- **Menú «Secciones» a pantalla completa** (pedido del dueño, 10 dic. 2026: «la parte de atrás queda fija y pisada»): tapa toda la página, se recorre por dentro, la página de atrás no se mueve y se cierra con «Cerrar» o con Escape. La página solo se mueve arriba y abajo (`overflow-x: clip`): nada puede asomar por los lados.
- **App del iPhone**: la hora y la batería iban encima del texto. En la app instalada se le deja a la barra de estado su espacio (`viewport-fit=cover` y `env(safe-area-inset-top)`).
- **Comentarios** (pedido del dueño, 10 dic. 2026: «que ponga publicado, profesional»): al publicar, el formulario se cambia por un aviso verde «Tu comentario está publicado», con «Ver mi comentario» (lo resalta en la lista) y «Escribir otro comentario». Sin las burbujas del navegador («Llena este campo»).
- **Actualizar**: al recargar sale arriba un aviso corto, «Actualizado · hora». En la app instalada, tirar hacia abajo desde arriba recarga la página con un indicador propio (en el navegador se deja el gesto del navegador).
- **Campos donde el lector escribe** (comentarios, buscador, calculadoras): llevan siempre su propio color de texto. El 10 dic. 2026 no se veía lo que se escribía en un iPhone en modo oscuro con el diario en modo día: el teléfono ponía la letra blanca sobre el fondo blanco. El modo del diario manda (`color-scheme` va con el tema elegido). Probar los comentarios en las cuatro combinaciones: teléfono claro u oscuro, diario día o noche.
- **Letra más grande** (pedido del dueño, 11 dic. 2026: «pon una opción para letra más grande»): el botón «A+» de la barra de arriba tiene tres pasos (normal, grande y muy grande) y el teléfono lo recuerda (`blanc-letra`). En el teléfono crece solo el texto (`text-size-adjust`); en el computador, toda la página (`zoom`). La barra de arriba no crece. Ningún texto de lectura baja de 13 px. Prueba: `/tmp/pt/t_letra.py`.
- **Modo lector**: el texto de la noticia nunca está transparente (`html.fx .body .rv{opacity:1}`), para que Safari y otros lectores lo lean entero. Falta comprobarlo en un iPhone de verdad.
- **Leyendas «de cada 100»**: el cuadrito de color va a la altura de la primera línea, junto a la cifra, aunque el texto ocupe dos líneas (queja del dueño, 11 dic. 2026).
- Antes de publicar un cambio de diseño, comprobar en móvil (320, 360 y 390 px), en tableta y en computador que no se corta nada, en modo día y en modo noche.

## Formato de artículo

Archivo `content/articles/<slug>.md`:

```markdown
---
title: "Titular con la cifra clave"
slug: slug-en-minusculas-con-guiones
section: colombia            # colombia | politica | mundo | economia | deportes | tecnologia | ciencia | curiosidades | cultura
also: [politica]             # otras secciones donde aparece (opcional)
kicker: "Etiqueta del tema"
temas: [presupuesto]         # 1 a 3 claves de data/temas.json
seo_title: "Opcional: titular corto para Google"
date: 2026-12-01T06:50:00-05:00   # hora de Bogotá, ISO
dek: "Subtítulo de 1 o 2 frases con los datos más fuertes."
description: "Descripción para Google, máximo unos 300 caracteres."
cover: {number: "$54.589 M", unit: "texto corto", tone: red}   # tone: red | blue | gold | green
facts:                        # 2 a 4 cifras clave (opcional)
  - {n: "776.119", u: "personas", l: "explicación y fuente"}
sources:
  - {name: "Medio — titular", url: "https://..."}
reply: "Opcional: la versión de la persona o entidad mencionada."
simple:                       # «En pocas palabras»: 3 frases cortas (obligatorio)
  - "Frase 1."
  - "Frase 2."
  - "Frase 3."
adivina:                      # «¿Adivinas?» y «El reto de hoy» (obligatorio)
  pregunta: "¿Cuántos presos hay por cada 4 cupos en las cárceles?"
  opciones: ["3", "4", "Casi 5", "8"]
  correcta: 2                 # posición de la opción correcta, empezando en 0
  explica: "Casi 5: 102.949 presos para 81.025 cupos (INPEC, marzo de 2026)."
glosario:                     # palabras difíciles explicadas (recomendado)
  - {t: "Tutela", d: "Una acción ante un juez para proteger un derecho."}
---

Cuerpo en Markdown. Usa subtítulos ##, tablas y cajas:
> [!dato] **Para dimensionarlo.** …
> [!pregunta] Preguntas abiertas…
> [!respuesta] Lo que dice la otra parte…
> [!arreglo] **¿Cómo se arregla?** Lo que funcionó en otro lugar, con fuente, y enlace a /colombia/como-se-arregla/
```

**Gráficas** (pedido del dueño, 10 dic. 2026: «añade gráficas»): una nota puede llevar gráficas de barras escritas a mano dentro del texto, sin librerías: `<figure class="barras">` con `<figcaption>`, una línea `<p class="b-sub">` (qué se mide y de cuándo), una lista `<ol>` donde cada `<li>` lleva `<span class="b-n">` (nombre), `<span class="b-t" aria-hidden="true"><span class="b-b" style="--v:NN%"></span></span>` (largo en % del mayor) y `<span class="b-v">` (la cifra), y al final `<p class="b-f">` con las fuentes o la forma de la cuenta. La fila de Colombia lleva `class="yo"` (va en rojo). Sin líneas en blanco dentro de la figura. Ejemplo: la nota de sueldos de congresistas en el mundo. Solo cifras con fuente; si la cuenta es de Blanc, se dice. **Diseño minimalista** (pedido del dueño, 10 dic. 2026): sin cajas ni colores; tinta, gris y el rojo solo para la fila que importa (`class="yo"`); `class="tinta"` pone una fila en negro (sirve para comparar). Para etiquetas largas, `<figure class="barras v-ancha">`. Para nombres largos de una sola palabra (Bucaramanga, Barranquilla), `<figure class="barras v-nombre">`: a 320 px no se parten. Para «de cada 100 pesos», una sola barra partida: `<div class="cien" aria-hidden="true">` con trozos `<span class="c1" style="--v:47%">` (c1 tinta, c2 rojo, c3 y c4 grises) y su leyenda `<ul class="cien-l">` con `<li><i class="c1"></i><b>47</b><span>texto</span></li>`. Ejemplo: la guía «Las cuentas de Colombia». Etiquetas cortas: a 320 px caben unas 3 palabras por línea.

**Última hora** (pedido del dueño, 10 dic. 2026: «cuando haya noticias importantes, dale más importancia»): `ultima_hora: true` en una noticia pone una franja roja «Última hora» bajo la cabecera de todas las páginas de su edición y una etiqueta roja en la noticia, durante 12 horas desde su `date` (o hasta `ultima_hora_hasta`; `ultima_hora_texto` cambia el texto de la franja). Solo una a la vez: manda la más nueva. Úsala solo para lo de verdad importante que acaba de pasar (un atentado, una decisión del Gobierno o de la justicia que afecta a todos, un desastre), nunca para dar empujón a una nota vieja. Sin signos de exclamación ni palabras alarmistas.

`featured: true` pone el artículo como noticia principal de portada (solo uno a la vez). Al poner una apertura nueva, la anterior **no desaparece**: a esa le quitas `featured` y le pones `segunda: true`, y así se ve justo debajo, como en los diarios. Solo puede haber una `segunda`: quítasela a la que la tuviera antes.

## Datos de referencia verificados (actualizar si cambian)

- Salario mínimo 2026: $1.750.905 (+ auxilio de transporte = $2.000.000). Tope VIP 2026: $157.581.450.
- Congreso: 286 curules (103 senadores y 183 representantes) en 2026-2030. Sueldo ≈ $55,1 millones/mes (prima especial vigente tras la suspensión del Decreto 030 por el Consejo de Estado, 16 jul. 2026). UTL: hasta 50 salarios mínimos/mes.
- Presupuesto 2027: $634,9 billones (aprobado el 20 oct. 2026): funcionamiento $396 billones, deuda $144 billones, inversión $94,8 billones.
- Inflación: 6,62 % anual en noviembre de 2026 (DANE). Tasa del Banco de la República: 12,25 % (próxima junta, 18 dic. 2026). Usura de diciembre de 2026: 29,27 % (Superfinanciera, Resolución 1908).
- Corrupción estimada (Contraloría): ~$50 billones/año (estimación, no medición).
- Terremoto del 10 ago. 2026: magnitud 7,4, 331 muertos, 776.119 afectados (RUD, 3 nov.).

## Datos y especiales

- `data/casos.json`: memoria del saqueo (`/colombia/memoria/`). Añadir casos con fuentes y su estado real.
- `data/arreglos.json`: fichas de «¿Cómo se arregla?» (`/colombia/como-se-arregla/`). Ver las reglas arriba.
- `data/sabias.json`: tarjetas «¿Sabías que…?». Cada una con fuente y URL. El texto continúa la pregunta: «…?».
- `data/feeds.json`: fuentes RSS del minuto a minuto (solo titular + medio + enlace). Nunca su texto ni sus fotos. La página del minuto a minuto avisa que si un medio no quiere aparecer, se le quita ese mismo día (pregunta del dueño, 10 dic. 2026: «¿no pasa nada por publicar noticias de otros medios?»). Si un medio lo pide, se borra su fuente de `feeds.json` y se anota aquí. **Repetidos:** `fetch_live.py` quita los titulares repetidos aunque lleguen cortados, con una palabra de más o con el nombre del medio al final (`es_repetido`).

## Publicar

1. `pip install jinja2 markdown pyyaml pillow` si faltan, y `python3 scripts/build.py` para comprobar que genera sin errores.
2. Commit en español y `git push` a `main`. GitHub Actions publica en 1 o 2 minutos y regenera `sitemap.xml` y `news-sitemap.xml` (Google los lee solo).
3. No tocar `config.json` (claves y ajustes de Supabase) ni el DNS del dominio.

**Última hora al instante (pedido del dueño, 10 dic. 2026: «que seamos los primeros»).** El reloj de GitHub para `site.yml` casi nunca se cumple (corría 1 o 2 veces al día). Por eso existe el **vigía** (`.github/workflows/vigia.yml` y `scripts/vigia.py`): mira las fuentes de `data/feeds.json` cada 2 minutos y, en cuanto hay un titular que la web no tiene, pide publicar el diario (como mucho una vez cada 2 minutos, las 24 horas: pedido del dueño del 10 dic. 2026). Cada turno dura unos 55 minutos y deja pedido el siguiente. Para pararlo: `gh workflow disable vigia.yml`. El teléfono pide siempre las páginas frescas (`root/sw.js`) y el minuto a minuto se refresca solo cada minuto sin recargar. Las fuentes se leen en paralelo; si una deja de responder, sale «ERR» en el registro de «Publicar diario»: cambiarla o quitarla de `data/feeds.json`.
