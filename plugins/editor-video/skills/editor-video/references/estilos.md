# Estilos que ya funcionaron

## A. Editorial cinético (aprobado, el preferido para persona hablando)

- **Mezcla de letras**: línea chica en sans negrita (70 a 80) + palabra clave enorme en serif cursiva (190 a 230) o condensada en mayúsculas (200 a 300).
- Cada palabra entra **desenfocada y se asienta** justo cuando se pronuncia. Sale igual.
- El texto vive **detrás de la cabeza** y la sigue; parte queda tapada y eso da profundidad. La palabra se debe poder leer: si la cabeza tapa letras clave, súbela o pásala al frente.
- Recursos para repartir, uno por frase: palabras en órbita, anillo de texto que gira, contorno punteado con frase alrededor, cuadro que sigue el rostro con datos, cinta amarilla por detrás y por delante, persona en blanco y negro sobre papel crema, letras doradas con volumen, brillo neón, tachado, gráfica que sube, tarjetas comparativas, apagón en la frase triste.
- Barrido borroso cada 2 o 3 cortes, empuje lento de cámara, grano fino, viñeta.
- Luz cálida si el set es azul (`--luz calida`), con la piel intacta.

## B. Golpe y energía (anuncios, promociones)

Fondo transformado con IA, texto extra negro que cae con sacudida, destello en los cortes, tarjetas de cristal, símbolos flotantes, subtítulo de 2 a 3 palabras con rebote. Muy rápido: un evento visual cada 0.8 a 1.5 s.

## C. Caso de éxito o testimonio

Menos efectos, más prueba: números grandes que cuentan hasta el valor real, capturas o producto del cliente, nombre y giro. Los datos se toman de lo que dice la persona; no inventes cifras.

## D. Comercial de producto

- Cada toma entra con la acción **ya en curso** (vapor, caída, corte), nunca cuando apenas arranca.
- Más producto que gente. Evita planos de personas masticando.
- Abre con la toma más antojable. Estabiliza la cámara en mano.
- Números con destello, entradas con zoom y barrido, cierre con logo armado por piezas.

## E. Cine verde azulado (letra ancha plateada)

Sirve para servicios, médicos y marcas serias. Ritmo de 1.5 a 2 s por idea.

- `preparar.py PROY --luz teal`: set azul a verde azulado con halo detrás de la persona y orillas casi negras. Con `--solo-color` cambia la luz sin repetir el recorte.
- Texto **delante** de la persona, a la altura del pecho (y 1050 a 1400), con `bloque()`: línea chica y una palabra enorme en mayúsculas, en escalera, en curva (`curva=40`) o inclinado (`sube=30`). Nunca tapa la cara.
- Acercamientos con `CAM` en cada idea: cerca 1.3 a 1.38, medio 1.1, abierto 1.0.
- Tarjetas con trabajos reales de la agencia que brotan detrás de la cabeza; que no se salgan de la pantalla.
- Enumeraciones a pantalla completa: columna que sube, con una tarjeta y una palabra por servicio.
- Un destello blanco corto solo en 2 o 3 cambios de tema.

## F. Palabra gigante con video adentro

Sirve para anuncios de servicio que nombran giros o resultados. Una palabra clave cada 1 a 3 s.

- `letra_video()` en `B`: palabra enorme detrás de la cabeza, rellena con material real de clientes (`PROY/clips/`). Sin video real del giro, usa degradado; no metas banco.
- Palabras de 4 letras o menos: más chicas o a un lado de la cabeza, porque la cabeza las tapa. De 10 o más: letra condensada `"c"`.
- Línea chica en mayúsculas arriba y subtítulo de 1 a 3 palabras al pecho. No repitas en el subtítulo lo que ya dice la palabra gigante.
- Remates al frente: negra más manuscrita (`"g"`). Una sola frase borrosa que cruza la pantalla.
- `--luz grafito` vuelve gris neutro un set azul. En sets de otro color solo oscurece las orillas.

## G. Editorial limpio con páginas

Sirve para servicios que se explican paso a paso, médicos y tecnología. Se ve elegante y descansa la vista entre tomas oscuras.

- Se alternan tres planos: toma real a pantalla completa, persona en su set y `pagina()` lisa en marfil o en un color de la marca.
- En la página: línea chica en mayúsculas ligeras (`"l"`), remate manuscrito (`"g"`) y una sola idea visual: ventana redondeada con la persona, celular, calendario, contador o días de la semana.
- `cristal()` para avisos y mensajes. Los mensajes inventados son ilustraciones: nada de nombres ni datos que parezcan de un paciente real.
- El llamado final se escribe solo dentro de una caja de mensaje con botón de enviar.
- Cada palabra fuerte se queda al menos 0.6 s a la vista.

## H. Pop de campaña (comentar la campaña de una marca)

- El set toma el color de la campaña (`--luz rosa` para set azul) y las letras imitan su logo: calcomanía con borde grueso y degradado.
- Páginas del mismo color que la foto oficial del producto, con trama de puntos: la foto se funde sin recortarla.
- Fotos horizontales o chicas van dentro de un marco, como televisor. A pantalla completa solo las grandes, con acercamiento lento y un encuadre distinto cada vez.
- Solo fotos de la sala de prensa de la marca o imágenes publicadas por ella; avisa su origen. Revisa la fecha: si la campaña ya pasó, dilo antes de publicar.
- Una página no debe deslizarse si la toma anterior también tapaba a la persona: se asoma un instante.

## I. Foco y vidrio (casos de clientes, resultados con datos)

- Set a gris (`--luz grafito`) y un solo acento lima. Palabra fuerte con degradado de blanco a lima que sube letra por letra desde una línea invisible y un brillo que la recorre; subtítulos en minúsculas.
- Páginas negras con un foco suave del color del acento, signos `+` discretos y paneles de vidrio oscuro con filo de luz.
- La prueba se muestra de verdad: muro de portadas publicadas de varios clientes, calendario del mes con cada portada en el día en que salió (la fecha suele venir en el nombre del archivo), agenda con fecha, hora y formato tomada del archivo del cliente. No inventes cifras ni días.
- Revisa cada portada antes de ponerla: hay plantillas que se quedaron con textos de ejemplo.
- Cada cliente mencionado aparece: su toma, su logo en placa de vidrio o su calendario. El nombre se confirma en contratos, carpetas o planeaciones antes de escribirlo.
- Cierre: dos botones (seguir y escribir) y un cursor que pulsa el primero.

## Errores que ya nos corrigieron

| Pasó | Qué hacer |
|---|---|
| Frases repetidas en el video final | `cortes-sin-repetidos.md`, y verificar el MP4 terminado |
| Subtítulos muy abajo, tapados por Instagram | y≈1330, límite 1500 |
| Logo que entra y sale varias veces | Una vez, al final, chico, detrás de la persona |
| Persona mal recortada sobre fondo de IA | Transformar la toma completa, o dejar el set real |
| Piel amarilla | Bajar el filtro en la persona; `piel.py` |
| Videos de banco genéricos | Solo lo que se menciona en esa frase |
| El mismo estilo en todos los videos | Variar; preguntar si quieren seguir con el último aprobado |
| Apoyos tomados de otros videos propios | Material real de clientes y detrás de cámaras |
| La persona hablando a cuadro todo el video | Tomas reales a pantalla completa en cerca del 40 % del tiempo, de 1 a 2 s cada una, ligadas a lo que se dice; la persona en el inicio y el cierre |
