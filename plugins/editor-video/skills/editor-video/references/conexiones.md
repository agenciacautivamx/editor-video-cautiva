# Conexiones

Se pregunta una vez y se guarda en `~/.editor-video/config.json`:

```json
{
  "conexiones": {"flow": "chrome", "magnific": "mcp", "elevenlabs": "clave", "after_effects": true, "premiere": true},
  "marca": {"nombre": "Mi marca", "acento": "#FFEF00", "claro": "#FFFAF0", "oscuro": "#12100C", "crema": "#F3EFE4", "logo": "/ruta/logo.png", "fuentes": {"s": "/ruta/MiSerif-Italic.otf"}},
  "entrega": {"carpeta": "/ruta", "nombre": "NN TEMA.mp4"},
  "preferencias": []
}
```

Si no hay marca, se usa la de Cautiva. Con otro cliente pide color, logo y letra, y crea su configuración. `logo` puede ser un PNG o una carpeta con piezas `p0.png, p1.png… dot.png` que se arman en pantalla.

**Regla de seguridad:** contraseñas, claves, códigos y aceptación de términos los pone la persona. No pidas una clave por el chat. No muestres `.env` ni copies su contenido.

## Base: uv y ffmpeg

- `uv` en Mac: `curl -LsSf https://astral.sh/uv/install.sh | sh`. En Windows: `winget install astral-sh.uv`.
- `uv run doctor.py --instalar` baja ffmpeg en Mac (ffmpeg.martin-riedl.de) y compila el recortador de personas, que usa Apple Vision y necesita `xcode-select --install`. En Windows: `winget install Gyan.FFmpeg`; el recorte usa rembg, más lento.
- La primera transcripción descarga un modelo de unos 1.6 GB. Avísalo.

## Google Flow

Al escribir esto no encontramos una API ni un conector oficial de Flow. Se usa **desde el navegador de la persona** con Claude en Chrome:

1. Comprueba que existan las herramientas `mcp__claude-in-chrome__*`. Si no, pide instalar la extensión Claude in Chrome y conectarla.
2. Abre `https://labs.google/flow`. Si pide sesión, la persona entra con su cuenta de Google.
3. Lee en pantalla el plan y los créditos disponibles y guarda `"flow": "chrome"`.

Alternativa sin navegador: los mismos modelos de Google (Veo, imágenes) por la API de Gemini con `GEMINI_API_KEY`. Se cobra aparte de Flow y por segundo de video, así que confirma el precio vigente y el permiso antes.

## Magnific (antes Freepik)

Tiene conector oficial y usa los créditos de la cuenta, sin clave. Busca primero si ya hay herramientas de Magnific disponibles.

- **App de Claude:** abrir https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Magnific&connectorUrl=https%3A%2F%2Fmcp.magnific.com → Add → Connect → iniciar sesión.
- **Claude Code en terminal:** `claude mcp add --transport http magnific https://mcp.magnific.com`; el inicio de sesión se abre en el navegador.
- **Respaldo:** la web con Claude en Chrome.

El conector puede necesitar una conversación nueva para aparecer.

## ElevenLabs (música y efectos)

La persona crea su clave en elevenlabs.io y ella misma la escribe en `~/.editor-video/.env`:

```
ELEVENLABS_API_KEY=...
```

Crea el archivo vacío con esa línea y ábrelo en su editor. `doctor.py` confirma que está sin mostrarla. Sin clave, los efectos se sintetizan gratis y la música la da la persona, con licencia.

## Otras útiles (ofrécelas solo si el trabajo las pide)

- **Google Drive**: grabaciones y entregas. Con Drive para escritorio basta la carpeta local.
- **Adobe** (conector oficial, en el directorio de Claude): imágenes y Creative Cloud. No controla Premiere ni After del equipo; eso lo hacen los programas de esta skill.
- **Canva**: piezas de marca y portadas.
- **Notion**: calendario de contenido y guiones. Tener el guion ayuda mucho a detectar errores al hablar.

Si la sesión tiene buscador de conectores (`search_mcp_registry`, `suggest_connectors`), úsalo para mostrar el botón de conectar.
