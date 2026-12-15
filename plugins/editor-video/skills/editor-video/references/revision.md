# Revisión antes de entregar

`verificar.py` mide; tú miras. Las dos cosas hacen falta.

**Mide:** tamaño y cuadros por segundo, duración contra el corte, volumen entre -17 y -14 LUFS con pico de -1 dB o menos, repeticiones por trozos en el MP4 final.

**Mira** (abre las hojas):

- [ ] Lee todo el texto en pantalla: ortografía, acentos, signos de apertura, nombres propios. Corrige lo que el transcriptor entendió mal.
- [ ] Ninguna palabra en las franjas rojas, ninguna sobre la cara, ninguna cortada en la orilla.
- [ ] Cada palabra aparece cuando se dice.
- [ ] Textos que no se enciman entre sí. Cuadros cada 0.1 s alrededor de cada cambio:
      `ffmpeg -ss 12.0 -t 1 -i final.mp4 -vf "fps=12,scale=240:-2,tile=12x1" t.png`
- [ ] Orilla de la persona limpia: pelo, micrófono, manos, mesa.
- [ ] Piel natural comparada con la grabación.
- [ ] Logo una vez, al final.
- [ ] Último cuadro digno: ojos abiertos, llamado a la acción legible al menos 1.5 s.
- [ ] Cada apoyo visual corresponde a la frase.
- [ ] Si hubo referencia, ficha comparada.
- [ ] `correcciones.md` completa.

**Di lo que no se comprobó.** No se puede oír: la armonía entre música y voz la confirma la persona. Nunca digas "quedó perfecto" por el solo hecho de que el programa no marcó errores.

Después de copiar a la carpeta de entrega, compara tamaño o contenido con el original.
