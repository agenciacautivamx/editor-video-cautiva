# Editor de video Cautiva

Skill para Claude que edita una grabación de principio a fin:

- **Quita errores al hablar**: detecta frases repetidas, arranques falsos y pausas, y vuelve a revisar el video terminado.
- **Copia el estilo de una referencia**: mide ritmo, cortes y colores, y replica letra, movimiento y transiciones.
- **After Effects**: arma un proyecto editable y lo exporta.
- **Premiere**: entrega la secuencia con los cortes sobre la grabación original, marcadores y subtítulos.
- **IA con Google Flow y Magnific**: planos nuevos, fondos y luz.
- **Sonido**: efectos, música original con ElevenLabs y mezcla.

Al usarla por primera vez pregunta qué quieres conectar. Todo es opcional.

## Qué necesitas

- La app de Claude para escritorio (pestaña **Code**) o Claude Code. En el chat normal no puede usar los programas de tu equipo.
- Mac con Apple Silicon o Intel. En Windows está preparada pero **todavía no se ha probado**.
- After Effects o Premiere, solo si quieres proyectos editables.
- Unos 5 GB libres. La primera vez descarga el modelo de transcripción.

## Instalar

El repositorio es privado: primero acepta la invitación de GitHub que te llegó por correo.

### Opción 1. Pídeselo a Claude (la más fácil)

En la pestaña Code, escribe:

> Instala la skill del repositorio github.com/agenciacautivamx/editor-video-cautiva siguiendo su README

### Opción 2. Descargar

1. En GitHub: **Code > Download ZIP**, y descomprime.
2. En la Terminal, entra a esa carpeta y corre:

```bash
bash instalar.sh
```

En Windows, copia la carpeta `plugins/editor-video/skills/editor-video` dentro de `C:\Users\TU_USUARIO\.claude\skills\`.

### Opción 3. Como plugin en Claude Code

Necesita que tu equipo ya tenga acceso a GitHub.

```
/plugin marketplace add agenciacautivamx/editor-video-cautiva
/plugin install editor-video@cautiva
```

## Usarla

Abre una conversación nueva y pide, por ejemplo:

- «Edita esta grabación para un reel, quita los errores»
- «Hazlo con el estilo de este video de referencia»
- «Ármalo en After Effects para que yo lo termine»
- «Pásame los cortes a Premiere»
- «Necesito una toma de una cafetería llena, hazla con Flow»

## Conexiones

| Para | Conexión | Cómo |
|---|---|---|
| Planos con IA | Google Flow | Tu Chrome con la extensión Claude in Chrome y tu cuenta de Google |
| Fondos, luz, calidad | Magnific | Conector oficial, con tu cuenta |
| Música y efectos | ElevenLabs | Tu clave, guardada solo en tu equipo en `~/.editor-video/.env` |

Cada quien usa sus propias cuentas y créditos. **Nunca subas claves a este repositorio.**

## Otra marca

De fábrica usa los colores y el logo de Cautiva. Para otro cliente, dile a Claude su color, logo y letra. Las letras comerciales (Helvetica Neue LT, por ejemplo) no vienen incluidas; si no las tienes, usa las de tu sistema.

## Actualizar

Vuelve a descargar y corre `bash instalar.sh`, o en Claude Code: `/plugin marketplace update cautiva`.
