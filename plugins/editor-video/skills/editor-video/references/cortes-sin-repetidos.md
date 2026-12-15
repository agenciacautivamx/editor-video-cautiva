# Cortes sin palabras repetidas

## Por qué falla lo normal

Un transcriptor que oye la grabación completa "arregla" el texto: si la persona dice "para tu… para tu negocio", escribe una sola vez "para tu negocio" y estira una palabra para tapar el hueco. El texto se ve perfecto y el error queda en el video. Por eso `transcribir.py trozos` parte el audio en pausas y transcribe cada trozo sin contexto.

## Método

1. **Trozos.** Corre el modo `trozos`. Cada línea es un pedazo entre pausas.
2. **La última toma completa gana.** Quien se equivoca vuelve a empezar hasta que le sale. Se conserva el último intento completo y se quitan los anteriores, también su arranque ("y si… y si quieres").
3. **Lee de corrido la propuesta.** Busca:
   - el mismo inicio dos veces, aunque cambien palabras ("lo que hacemos es" / "lo que nosotros hacemos");
   - frases cortadas a la mitad que se retoman después;
   - muletillas, risas, "ay no", "va de nuevo", indicaciones a cámara;
   - inicio y final: "¿ya?", "listo", aplauso.
   No quites repeticiones con intención: listas, énfasis ("nunca, nunca"), anáforas. Si hay guion, compáralo.
   El umbral de voz se ajusta solo a cada grabación. Si salen trozos de una sílaba o faltan palabras, prueba `--umbral` unos 5 dB más bajo; si todo sale pegado, 5 dB más alto. Whisper inventa frases en los silencios ("suscríbete", "gracias por ver"): se filtran, pero desconfía si aparece alguna.
4. **Si un trozo trae una repetición adentro**, vuelve a partir más fino: `--union 0.10`, o recorta a mano.
5. **Edita `plan_corte.json`** (`a` y `b` en segundos de la grabación) y corre `cortar.py`.
6. **Escucha otra vez el corte** con `verificar.py PROY/corte.mov PROY/qa_corte`. Si marca algo, vuelve al paso 3. Repite hasta que salga limpio.
7. Después del render final, repite la verificación sobre el MP4 de entrega.

## Orillas

- Los finales suaves ("que nadie **ve**", "día**s**") bajan de -50 dB y se pierden. Deja 0.10 a 0.20 s después de la última palabra. `cortar.py` encima la cola de cada palabra en el corte siguiente y avisa si una orilla cae sobre sonido fuerte.
- El inicio necesita unos 0.05 s de aire; las consonantes p, t y k son lo primero que se pierde.
- Una palabra que dura más de 0.9 s en la lista de tiempos casi siempre esconde una repetición o una pausa.
- Pausas entre frases: 0.05 a 0.15 s en redes. Deja respirar (0.3 s) antes de la frase clave.
- Elige también por la imagen: ojos cerrados, mirada al guion o manos a medio gesto en el borde se notan. Tapa el salto con cambio de zoom (100 % → 105 %) o un barrido.

## Dos tomas buenas de la misma frase

Gana la de mejor energía y mirada. Si empatan, la última. Nunca unas mitades de dos tomas a media palabra.

## Frases que dicen lo contrario

Lee si cada frase tiene sentido, no solo si se repite. Si falta un "no" o la persona se equivocó, quita ese pedazo cuando el resto se sostenga solo, y avisa qué quitaste.

Si la duda es una sola palabra ("sin que" o "así que"), transcribe ese pedazo solo y mira el sonido antes de quitar la frase.

El conteo "3, 2, 1" para retomar se queda pegado al final de la frase anterior y el transcriptor lo oculta alargando la siguiente palabra. Una palabra de más de 0.9 s al lado de un corte: escúchala aparte.

## Esconder un corte

Si hay que quitar una frase trabada, corta en el silencio y pon encima una toma a pantalla completa que empiece antes del corte y termine después. La transcripción corrige sola los tropiezos: si el usuario oye uno, confía en su oído y quita la frase.
