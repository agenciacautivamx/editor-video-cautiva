# Analizar referencias y replicarlas

1. Consigue el archivo. Si mandan un enlace de Instagram o TikTok, pide el video o una grabación de pantalla; no descargues de sitios dudosos.
2. `uv run "$S/analizar_referencia.py" referencia.mp4`. Entrega ritmo, cortes, paleta, golpes de audio y hojas de imágenes con el segundo escrito (borde rojo = corte).
3. **Mira todas las hojas.** Los números dan el ritmo; el estilo solo se ve. Si un efecto dura menos de medio segundo, saca más cuadros de esa parte:
   `ffmpeg -ss 4.0 -t 1.5 -i ref.mp4 -vf "fps=24,scale=200:-2,tile=12x3" zoom.png` (usa PNG).
4. Llena la ficha y guárdala en `PROY/ficha_referencia.md`:

| Aspecto | Qué anotar |
|---|---|
| Gancho | Qué pasa en el segundo 0 a 3 |
| Ritmo | Cortes por minuto, duración típica, dónde acelera o respira |
| Letra | Familias (serif, sans, condensada), mezcla, tamaños, mayúsculas, cuántas palabras a la vez |
| Posición | Detrás o delante de la persona, sigue la cabeza, siempre en el mismo sitio |
| Entrada y salida | Desenfoque, rebote, golpe, máquina de escribir; cuántos cuadros dura |
| Color | Fondo, acento, contraste, tratamiento de la piel |
| Transiciones | Barrido, zoom, destello, papel, corte seco |
| Cámara | Empuje lento, sacudida, acercamientos |
| Recursos | Cintas, contornos, flechas, gráficas, iconos, recortes, 3D |
| Apoyo visual | Qué muestra y cada cuánto |
| Sonido | Tipo de música, efectos, si los cortes caen en el golpe |
| Cierre | Llamado a la acción y logo |

5. **Traduce**, no calques. Para cada recurso decide cómo se hace (motor, After Effects, Flow) y en qué frase del video nuevo tiene sentido. Enseña en pocas líneas qué vas a tomar y sigue, salvo que pidan aprobar antes.
6. **Compara al final.** Pon una hoja de la referencia junto a una del resultado y revisa la ficha renglón por renglón. Ritmo con diferencia menor a 20 % y los 3 recursos más característicos presentes. Si no, ajusta.

Con varias referencias, no las mezcles todas: pregunta cuál manda o toma una base y un detalle de otra. Si dicen "al estilo de la 02", es solo esa.

Se copia técnica y estilo. No se reutilizan sus clips, música, textos, marca ni la cara de sus personas.
