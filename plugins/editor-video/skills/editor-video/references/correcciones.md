# Lista de correcciones

Cada renglón es algo que un cliente ya pidió corregir. Léela al empezar, antes del corte, y repásala punto por punto antes de entregar. Si algo no se cumple, arréglalo: no esperes a que lo vuelvan a pedir.

## Voz y corte

- [ ] **Cero repeticiones.** Si la persona se equivoca y vuelve a empezar, solo queda la última toma completa.
- [ ] **Cero tropiezos**, aunque el texto se lea perfecto. `transcribir.py palabras` enlista los POSIBLES TROPIEZOS: revisa cada uno. Si se trabó, usa otra toma; si no hay otra, quita la frase cuando el resto se entienda sin ella.
- [ ] **Ningún corte se nota.** Sobre cada corte va una toma a pantalla completa que empieza antes y termina después, o un cambio claro de encuadre. `motor.py revisar` avisa cuáles quedaron descubiertos.
- [ ] **Cada frase dice lo que debe.** Un "no" que falta cambia el mensaje. Avisa qué quitaste.
- [ ] **No quedó corto.** Conserva todas las ideas del guion. Compara la lista de ideas de la grabación con la del corte y explica la duración si es mucho menor.

## Imagen

- [ ] **La persona no está a cuadro todo el video.** Entre 35 y 50 % del tiempo va con video real a pantalla completa (`TOMAS`), de 0.8 a 2 s por toma, sin pasar 7 s seguidos de la persona sola. Ella sale en el inicio, las frases fuertes y el cierre.
- [ ] **El apoyo es material real**: clientes, productos y detrás de cámaras propios. Ni banco genérico, ni capturas de otros videos de la agencia, ni de los videos de referencia. Si se menciona una marca, se ve esa marca.
- [ ] **Cada toma corresponde a la palabra que suena.** Ninguna toma se repite en el mismo video.
- [ ] **Pacientes no.** Solo salen doctores, equipo y clientes; avisa a quién se ve para confirmar permiso, sobre todo si ya no es cliente.
- [ ] **El recorte no tiembla** y la persona no se pega sobre un fondo nuevo.
- [ ] **Piel natural**, ni amarilla ni naranja.
- [ ] **Persona centrada** en el encuadre.

## Texto y marca

- [ ] **Ningún texto encima de otro**, ni cortado en la orilla, ni tapando la cara.
- [ ] **Zona segura**: subtítulos alrededor de y=1330, nada importante arriba de 200 ni debajo de 1500.
- [ ] **Logo una sola vez**, al final, chico y detrás de la persona.
- [ ] **Nombres propios** confirmados en los archivos del cliente, no en la transcripción.

## Estilo

- [ ] **Distinto al video anterior.** Rota los estilos de `estilos.md` y los de las referencias.
- [ ] **Primeros 8 segundos con mucho movimiento**, para retener.

## Entrega

- [ ] Solo el MP4, con número y tema, en la carpeta del mes. El crudo se renombra `USADO <código> <TEMA>.MP4` si la persona trabaja así.
- [ ] Una corrección reemplaza el archivo con el mismo nombre; la versión anterior se guarda en `PROY`.

Cuando llegue una corrección nueva, agrégala aquí como regla general, sin nombres de clientes. Si se puede medir, ponla también en el programa que revisa.
