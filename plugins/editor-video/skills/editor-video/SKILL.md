---
name: editor-video
description: Edita videos de principio a fin con After Effects, Premiere Pro y un motor propio de texto animado. Quita las tomas repetidas y los errores al hablar, copia el estilo de edición de videos de referencia, crea planos con IA en Google Flow o Magnific, agrega música, efectos y subtítulos, y entrega el MP4 listo para redes. Úsala siempre que pidan editar un video, reel, TikTok, short, anuncio, testimonio o grabación de estudio; "edita este clip", "quita los errores", "corta las pausas", "hazlo como esta referencia", "copia este estilo", "ponle subtítulos animados", "cámbiale el fondo con IA", "usa Flow", "pásamelo a Premiere", "ármalo en After Effects", "sigue con el próximo video", aunque no mencionen la skill ni el programa. También para analizar cómo está editado un video. No es para escribir guiones o planear contenido sin editar nada.
---

# Editor de video

Convierte una grabación cruda en un video terminado. Está hecha a partir de correcciones reales de clientes: cada regla de aquí evita un error que ya pasó.

Habla en español sencillo. La persona suele ser creativa, no programadora: no le enseñes comandos ni nombres de archivos internos.

`S` es la carpeta `scripts/` de esta skill. Todo se corre con `uv run "$S/nombre.py"`, que instala solo lo que necesita. Trabaja en `~/.editor-video/proyectos/<NOMBRE>/` (`PROY`), fuera de Drive o iCloud, porque se generan miles de imágenes y la sincronización lo vuelve lento. Copia ahí la grabación; nunca modifiques la original. Si está en Drive y solo en la nube, la copia puede tardar varios minutos sin mostrar avance: hazla en segundo plano y avisa.

## Ruta de trabajo

1. Conexiones → 2. Encargo y referencias → 3. Corte sin repeticiones → 4. Diseño → 5. Planos con IA (si hacen falta) → 6. Animación → 7. Sonido → 8. Revisión → 9. Entrega

**Antes de empezar cada video lee `references/correcciones.md`** y repásala otra vez antes de entregar. Son errores que ya nos corrigieron; volver a cometer uno es lo que más molesta.

### 1. Conexiones (al empezar)

Corre `uv run "$S/doctor.py"`. Si falta `uv`, ve a `references/conexiones.md`.

Si "CONEXIONES ELEGIDAS" dice que aún no se ha preguntado, **pregunta antes de editar** qué quiere conectar, con una sola pregunta de opción múltiple:

- **Google Flow**: crear tomas nuevas y cambiar fondos con Veo y Nano Banana.
- **Magnific**: transformar la toma original (fondo, luz), mejorar calidad, banco de videos.
- **ElevenLabs**: música original y efectos de sonido.
- **Ninguna por ahora**: todo lo demás funciona igual.

Ofrece también After Effects y Premiere si el revisor los encontró. Sigue `references/conexiones.md` para cada una y guarda lo elegido en `~/.editor-video/config.json`, para no volver a preguntar en cada video. Si ya está guardado, solo comprueba que siga conectado y continúa. Los inicios de sesión, claves y aceptación de términos los hace siempre la persona.

Si faltan programas, di qué se va a descargar y de dónde, y con su permiso corre `doctor.py --instalar`.

### 2. Encargo y referencias

Averigua solo lo que no te hayan dicho: grabación, red o formato, referencias, carpeta de entrega y nombre, marca. Si algo tiene un valor lógico (vertical 1080x1920 para reels), úsalo y dilo.

Si hay **videos de referencia**, lee `references/analizar-referencias.md` antes de diseñar. Se copia la *manera* de editar (ritmo, letra, movimiento, transiciones), no el contenido, la música ni las imágenes del otro.

Sin referencia, elige un estilo de `references/estilos.md` y dilo en una línea.

### 3. Corte sin repeticiones

Es lo más importante: una frase repetida arruina un video aunque lo demás esté perfecto. Lee `references/cortes-sin-repetidos.md` y:

```
uv run "$S/transcribir.py" trozos GRABACION PROY --pista "nombres propios, marcas"
# lee TODA la propuesta, corrige PROY/plan_corte.json
uv run "$S/cortar.py" PROY
uv run "$S/verificar.py" PROY/corte.mov PROY/qa_corte     # vuelve a escuchar el corte
uv run "$S/transcribir.py" palabras PROY/corte.mov PROY    # tiempos para animar
```

El último paso enlista POSIBLES TROPIEZOS: el transcriptor escribe la frase bien aunque la persona se haya trabado, pero el tiempo la delata. Revísalos uno por uno.

La propuesta es automática y se equivoca: una anáfora ("sin contexto, sin rol, sin ejemplo") no es un error, y una toma repetida con otras palabras puede pasar sin marcar. Lee el texto seguido, como guion. No animes hasta que el corte esté limpio, porque todos los tiempos dependen de él.

### 4. Diseño

Haz una tabla breve: segundo, frase, idea visual, entrada, sonido. Reglas que aplican a cualquier estilo:

- **Los primeros 8 segundos mandan.** Cambio visual fuerte desde el primer segundo, sin intro ni logo.
- **Cada apoyo visual muestra lo que se está diciendo en ese momento.** Nada de banco genérico de relleno. Si se menciona una marca o aplicación, se ve esa.
- **La persona no sale todo el tiempo.** Entre 35 y 50 % del video va con material real a pantalla completa (`apoyos.py` para escogerlo, `TOMAS` para ponerlo; ver `references/motor.md`). Pregunta una vez dónde está el material de clientes y detrás de cámaras.
- **Nada repetido**: no uses el mismo recurso dos veces seguidas.
- **Zona segura** (vertical 1080x1920): nada importante arriba de y=200 ni debajo de y=1500; subtítulos alrededor de y=1330 y hasta 860 px de ancho; no tapes la cara; evita la orilla derecha, ahí van los botones.
- **Logo una sola vez**, al final, chico y detrás de la persona. Que no aparezca y desaparezca.
- **La piel se ve natural.** Ni amarilla ni naranja al cambiar la luz.
- No pegues a la persona recortada sobre un fondo nuevo: se nota falso. El recorte sirve para meter texto *detrás* de ella en su mismo set. Para cambiar el lugar, transforma la toma completa con IA.

### 5. Planos con IA

Solo donde la grabación no alcance. Lee `references/flow-y-magnific.md`. Antes de generar di cuántos créditos cuesta y espera el sí; prueba primero con un clip corto.

### 6. Animación: elige el camino

| Camino | Cuándo | Guía |
|---|---|---|
| **Motor propio** | Vertical con una persona hablando; texto que orbita, rodea o pasa detrás de la persona. El más rápido. Entrega MP4. | `references/motor.md` |
| **After Effects** | Piden proyecto editable, otro formato, o efectos propios de AE. | `references/after-effects.md` |
| **Premiere** | Quieren el corte editable para terminarlo a mano, varias cámaras o video largo. | `references/premiere.md` |

Se combinan: el corte siempre sale del paso 3, y cualquier animación puede ir como capa en Premiere. Si piden "en After" o "en Premiere", usa ese.

Revisa muestras en hojas de cuadros **antes** de hacer el render completo, y corre `motor.py PROY revisar`: encuentra palabras encimadas, cortes sin tapar, tomas repetidas y tramos largos con la persona sola. El recorte no debe temblar; cómo lograrlo está en `references/motor.md`.

### 7. Sonido

`sonido.py efectos` (una vez), `sonido.py musica "descripción" segundos` y `PROY/sonidos.json`; luego `sonido.py mezclar PROY musica.mp3`. Un efecto por cada movimiento importante, bajito; si todo suena, nada destaca. La música baja sola cuando hay voz. Detalles en `references/motor.md`.

### 8. Revisión

`uv run "$S/verificar.py" PROY/final.mp4 PROY/qa` y sigue `references/revision.md` y `references/correcciones.md`. Mira las hojas de verdad: abre las imágenes y recorre cuadro por cuadro las transiciones. Di con claridad lo que no puedes comprobar: no oyes el audio, solo mides volumen y lees la transcripción.

### 9. Entrega

Entrega **solo lo que pidieron**, normalmente el MP4, con el nombre y la carpeta acordados. Comprueba que la copia quedó completa. Renombra o mueve las grabaciones originales únicamente si la persona lo pidió. Si tiene la costumbre de marcar las usadas, el formato es `USADO <código> <TEMA>.MP4`.

Cuando te corrijan algo, arréglalo en todo el video y no solo en ese segundo, agrégalo a `references/correcciones.md` y anota la preferencia en `~/.editor-video/config.json` (`"preferencias": [...]`). Léelas al empezar cada video.
