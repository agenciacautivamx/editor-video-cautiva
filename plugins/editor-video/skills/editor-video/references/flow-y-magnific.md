# Crear y transformar planos con IA

## Cuál usar

| Necesidad | Herramienta |
|---|---|
| Plano nuevo que no se grabó (producto, lugar, idea abstracta) | **Flow**: texto a video o imagen a video |
| Objeto o personaje constante en varias tomas | **Flow**: imagen primero, luego animarla, usándola como referencia |
| Pasar de una imagen a otra | **Flow**: primer y último cuadro |
| Cambiar fondo o luz **conservando a la persona y sus labios** | **Magnific**, modificador de video (video a video) |
| Subir calidad de una toma | **Magnific**, mejora |
| Video de banco | Magnific (banco) o Pexels |

Los modelos y botones cambian seguido: lee la página antes de actuar y usa lo que veas, no nombres de memoria.

## Flow con Claude en Chrome

1. Abre `https://labs.google/flow` y comprueba sesión y créditos.
2. Crea un proyecto con el nombre del video. Elige formato **9:16** antes de generar.
3. Para control, genera primero la **imagen** y, aprobada, anímala. Sale más barato que repetir videos.
4. Lee el costo que muestra la página. Di "son N tomas, X créditos" y espera el sí. Genera una, revísala, y luego las demás.
5. Descarga a la mejor resolución disponible (con permiso para descargar), muévela a `PROY/ia/` y mira varios cuadros.
6. Revisa: manos, letras, logotipos deformes, caras que cambian, objetos que aparecen de la nada. Los textos y logos se ponen después, nunca dentro de la IA.

### Cómo pedir la toma

`[plano y lente] de [sujeto y detalle] [acción ya en curso], en [lugar], [luz], [movimiento de cámara], [estilo]. Sin texto ni logotipos.`

> Primer plano con lente de 50 mm de unas manos revisando gráficas en un celular, dedo deslizando la pantalla, escritorio de madera oscura, luz ámbar lateral, acercamiento lento, grano de cine. Sin texto ni logotipos.

Escribe la acción ya empezada, una sola acción por toma, 4 a 8 segundos. Repite la misma descripción de luz en todas para que parezcan del mismo video. Pide sin diálogo y quita el audio generado.

## Transformar la toma original (Magnific)

1. Corta primero (paso 3), y transforma **solo los tramos elegidos**. Cobra por segundo.
2. Reduce el clip: 720p y menos de 10 MB suele ser el límite de subida.
3. Indicación: describe el lugar y la luz nuevos y agrega "conserva exactamente la misma persona, cara, ropa, gestos, labios y posición de cámara; piel de tono natural".
4. Al recibirlo, comprueba duración y cuadros por segundo contra el original. Si cambia, ajusta la velocidad para que los labios coincidan.
5. Si la piel queda amarilla o anaranjada: `uv run "$S/piel.py" carpeta_ia carpeta_original carpeta_mascaras salida`. Usa las mismas máscaras que creó `preparar.py`.
6. Compara la cara con el original. Si ya no se parece, no se usa.

En su momento un cambio de fondo costó cerca de 585 créditos por segundo: confirma el precio actual en pantalla.

## Límites

- Transformar a una persona real requiere que sea la propia persona o que haya dado permiso; no cambies su cuerpo ni la hagas decir o hacer algo que no hizo.
- No uses marcas, famosos ni material ajeno como si fuera del cliente.
- Nada generado se presenta como prueba real: resultados, clientes o testimonios.
- En redes, activa la etiqueta de contenido con IA cuando la plataforma la pida; recuérdaselo a la persona.
