# Premiere Pro

```
uv run "$S/premiere_xml.py" PROY [--capa video.mp4] [--audio mezcla.wav]
```

Crea `secuencia.xml` con cada corte puesto sobre la **grabación original**, así que en Premiere se puede alargar o recortar cada toma. Agrega el encuadre, un marcador por frase y `subtitulos.srt`.

Para abrirlo: Archivo > Importar > `secuencia.xml`, o en Mac `open -a "Adobe Premiere Pro 2025" secuencia.xml` (con Premiere cerrado crea un proyecto nuevo con la secuencia ya puesta; si hay un proyecto abierto, usa Importar). Si sale el aviso de actualización de Adobe, lo cierra la persona. Los subtítulos: importar `subtitulos.srt` y arrastrarlo a la secuencia. La animación del motor o de AE va como capa (`--capa`), o el `proyecto.aep` por Dynamic Link (Archivo > Adobe Dynamic Link > Importar composición).

- Premiere no tiene un modo de guiones tan abierto como AE: lo normal es entregar esta secuencia lista. Si piden terminarlo dentro del programa y hay control del equipo (computer-use), importa y revisa ahí, con permiso.
- Las rutas son absolutas: si mueven la grabación, Premiere pedirá volver a vincularla. Deja la grabación en una carpeta estable antes de crear el XML.
- Con `--audio` quedan la voz original y la mezcla en pistas distintas: silencia una o sonará doble.
- Exportar: H.264, "Match Source – Adaptive High Bitrate", o 1080x1920 a 12–16 Mbps.

Para un proyecto ya editado en Premiere, pide exportar `Archivo > Exportar > Final Cut Pro XML` y trabaja sobre una copia.
