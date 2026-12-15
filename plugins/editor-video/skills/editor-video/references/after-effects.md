# After Effects

```
uv run "$S/preparar.py" PROY          # recorte de la persona
# escribe PROY/escenas_ae.json
uv run "$S/ae_generar.py" PROY        # crea proyecto.aep editable
uv run "$S/ae_generar.py" PROY --render
```

`escenas_ae.json`:

```json
{
  "fondo": "corte.mov",
  "detras": [{"texto": "ERRORES", "letra": "negra", "tam": 255, "color": "acento", "x": 540, "y": 560, "de": 7.64, "a": 8.79, "entrada": "pop", "brillo": true}],
  "frente": [{"texto": "Si sientes que", "letra": "serif", "tam": 92, "y": 300, "de": 0.12, "a": 3.45, "entrada": "slideUp"}],
  "subtitulos": [{"de": 0.12, "texto": "SI SIENTES QUE"}, {"de": 1.10, "texto": "CHATGPT", "color": "acento"}],
  "apoyos": [{"archivo": "chat.mp4", "de": 2.0, "a": 3.45, "x": 540, "y": 575, "w": 860, "h": 484, "detras": true}],
  "zoom": [[0, 130], [0.4, 100], [4.84, 100], [4.92, 115]],
  "golpes": [4.86, 7.64],
  "destellos": [0, 5.9],
  "logo": {"de": 23.5, "x": 540, "y": 330, "ancho": 270}
}
```

Entradas: `pop` (rebote), `slam` (cae desde grande), `slideUp` (sube). Colores: `acento`, `claro`, `oscuro` o `#hex`. Letras: `negra`, `condensada`, `serif` o el nombre PostScript. `fondo` puede ser la toma transformada con IA, con la misma duración que el corte.

El proyecto queda en dos composiciones: ESCENA (toma, textos detrás, persona) y PRINCIPAL (cámara, textos al frente). Todo es editable. Para efectos que el JSON no cubre, pide a AE un guion JSX adicional sobre `proyecto.aep`, guardando una copia.

## Problemas conocidos

- **Proyecto sin guardar abierto:** el programa se detiene para no perderlo. Pide a la persona que lo guarde.
- **Se queda sin responder:** casi siempre hay una ventana de aviso abierta o la pantalla está bloqueada. Pide que la cierren o desbloqueen.
- **Permiso de guiones:** Preferencias > Scripts y expresiones > permitir que escriban archivos y accedan a la red. Lo activa la persona.
- **Imagen con extensión equivocada** (un JPG llamado .png) congela la importación. Conviértela con ffmpeg antes.
- **Letra faltante:** AE la cambia en silencio; el programa la reporta.
- **Automatización de Mac:** la primera vez el sistema pide permiso para controlar After Effects; lo acepta la persona.
