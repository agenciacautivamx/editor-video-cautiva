# Motor propio (vertical 1080x1920)

```
uv run "$S/preparar.py" PROY --luz original      # o calida, o --sin-persona
cp "$S/../assets/escenas_base.py" PROY/escenas.py
uv run "$S/motor.py" PROY muestra PROY/m1.png 0.3 1 2 3.5 ...
uv run "$S/motor.py" PROY revisar        # textos encimados o fuera de zona; se corre solo antes del render
uv run "$S/motor.py" PROY render
```

`escenas_base.py` arma un borrador automático con las palabras reales. Sirve para ver tamaños y ritmo; el video bueno se diseña frase por frase encima de él. Mira `PROY/palabras.json` para los tiempos.

## Cómo se diseña

Tres funciones reciben `c` (lienzo), `t` (segundo), `hx` y `top` (centro x y punto más alto de la cabeza), `n`, `cre`:

- `B`: detrás de la persona. `M`: pegado a ella (recibe además su máscara `m`). `FR`: al frente, no se mueve con la cámara.

Letras: `b` negrita, `k` extra negra, `ki` extra negra cursiva, `c` condensada, `s` serif cursiva, `m` mono. Colores: `Y` acento, `WH` claro, `BK` oscuro, `GRY`, o `skia.Color(r,g,b)`.

```python
def B(c, t, hx, top, n, cre):
    if on(t, 2.1, 4.4): titulo(c, t, [(2.12, "probablemente"), (2.7, "estás")], [(2.9, "midiendo")], "s", Y, 4.4, hx, top)
```

Usa `titulo` para todo lo que va detrás de la cabeza: mide las letras reales, separa la línea chica de la grande y ajusta el tamaño para que quepa en la zona segura. Poner las dos líneas a mano con `line` fue lo que hizo que se encimaran.

| Función | Hace |
|---|---|
| `bloque(c,t,lineas,y,fin,curva=,sube=,aire=30)` | Letra ancha plateada, letra por letra. `lineas=[([(seg,"palabra")],"x" o "xl",tamaño,corrimiento)]` |
| `letra_video(c,t,entra,fin,"PALABRA",y,imagen,tam,letra,fit=,alto=,tinte=)` | Palabra gigante rellena con video o foto, detrás de la persona |
| `pagina(c,t,n,entra,sale,caja=,fondo=,otra=)` | Página lisa con la persona, o un clip, en ventana redondeada. Va en `FR`; no usa recorte |
| `cristal(c,x,y,w,h,a)` | Tarjeta clara con sombra |
| `titulo(c,t,chica,grande,letra,color,fin,hx,top,gold=1,glow=)` | Línea chica + palabra fuerte, sin tocarse. `chica` puede ir vacía |
| `line(c,t,[(seg,"palabra")],letra,tam,y,color,fin,x=,fit=,rot=,gold=1,glow=color,outline=True,shadow=)` | Línea sincronizada palabra por palabra |
| `orbit(c,t,[(seg,"pal")],hx,top,fin,size=)` | Palabras que nacen detrás de la cabeza y se alejan |
| `anillo(c,t,hx,top,frente,"texto · "*3,t0,t1)` | Anillo girando, solo el frente: en `M` con `True`. No pongas otro texto a su altura |
| `silueta(c,t,n,m,t0,t1)` | Contorno punteado (en `M`) |
| `texto_contorno(c,t,hx,top,[(seg,"pal",letra,escala,color)],t0,t1)` | Frase que rodea a la persona (en `M`) |
| `facebox(c,t,t0,t1,hx,top,n)` | Esquinas que siguen el rostro |
| `ribbon(c,R_BACK,eo((t-t0)/.6))` y `R_FRONT` | Cinta que pasa detrás y delante |
| `icon(c,"com|save|send|chk",x,y,escala,t,t0,fin)` | Icono animado |
| `strike`, `chart`, `tarjeta`, `barra`, `pathtext`+`arc` | Tachado, gráfica, tarjeta, barra, texto curvo |
| `recuadro(c, media("clip.mp4",t,t0), x,y,w,h,a,rot)` | Video o foto de apoyo |
| `logo(c,t,t0,x,y)` | Logo final |

Curvas: `ss(t,a,b)` suave de 0 a 1, `eo(x)` frena al llegar, `back(x)` rebota.

Variables globales de `escenas.py`: `CAM=[(seg,zoom)]`, `BARRIDO=[seg]`, `CREMA=[(a,b,id)]`, `OSCURO=[(a,b)]`, `PISO` (y de la mesa), `TOMAS`, `FIJO` (máscara de micrófono o silla), `LENTO=(seg,velocidad)`, `VINETA`, `GRANO`.

## Tomas reales a pantalla completa

```
uv run "$S/apoyos.py" hoja  PROY doctores "CARPETA 1" "CARPETA 2"      # hoja numerada; ábrela y escoge
uv run "$S/apoyos.py" sacar PROY "cirugia=doctores:12@.45" "horno=comida:3"   # mira PROY/apoyos/clips.jpg
```

```python
TOMAS = [(9.2, 10.9, "cirugia", .5)]      # entra, sale, clip, desde qué segundo del clip
def FR(c, t, hx, top, n, cre):
    toma(c, t)                            # primero; los textos van después, entre y=1150 y 1400
```

- Usa crudos limpios, no reels terminados: esos ya traen textos encima.
- Mientras `en_toma(t)`, no dibujes en `B` lo que irá al frente: la toma lo tapa. Pasa la palabra grande abajo con `line` o `letra_video`.
- Un texto que dura más que la toma brinca de lugar. Termina la toma y el texto al mismo tiempo.
- `clip("nombre", segundo)` da el cuadro para tarjetas (`recuadro`) o letras (`letra_video`).

## Cuidados

- Si `top` es menor a 330 no hay aire arriba de la cabeza; usa `FR` entre y=1200 y 1450.
- Dos textos no comparten lugar y tiempo. `revisar` lo busca en todo el video y el render no arranca si encuentra algo. No ve iconos, tarjetas ni gráficas: esos se miran en las hojas.
- El micrófono y la mesa quedan fuera del recorte. Si hay micrófono, haz su silueta una vez con `uv run "$S/objeto_fijo.py" PROY "x,y x,y ..."` (polígono holgado) y mira `fijo_prueba.jpg`; sin eso sale hueco en las escenas claras y los gráficos se pintan encima. `PISO` = y de la orilla de la mesa.

## Recorte sin temblor

El recorte se calcula cuadro por cuadro y por eso vibra. Se resuelve en dos lugares:

1. `preparar.py` lo estabiliza: quita silla y pared comparando con el set vacío, promedia cada cuadro con sus vecinos siguiendo el movimiento y ajusta la orilla a la imagen. Imprime el temblor antes y después; en una toma de estudio normal baja más de 80 %. Si baja poco, mira `set_vacio.png`: debe verse el set sin la persona.
2. `motor.py` dibuja la toma como **una sola capa** y usa el recorte nada más para tapar los textos. No vuelvas a armar a la persona sobre el fondo con distinto brillo o color: cualquier diferencia hace visible la orilla, y el fondo parece temblar.

Las escenas `CREMA` sí enseñan la orilla completa. Úsalas solo si `set_vacio.png` y una muestra de cerca salen limpias. Con pelo negro sobre silla negra no salen: ahí pon `titulo` y `ribbon` en el set real.

El encuadre también cuenta: zoom lento y continuo, y textos que siguen la cabeza con la pista suavizada. Para repetir solo el recorte: `preparar.py PROY --solo-recorte`.
- Cambia `escenas.py`, saca muestra, corrige y hasta el final haz el render.

## Cierre legible

El llamado final debe leerse al menos 1.5 s. Si la toma acaba antes, agrega a `corte.json` `"cierre": [80.3, 80.5, 1.4]`: desde el segundo 80.3 la imagen frena hasta detenerse en 80.5 y se sostiene 1.4 s. Elige un cuadro con ojos abiertos.

## Sonidos

`PROY/sonidos.json`: `[[0.0,"golpe",-9],[2.05,"barrido",-11],[5.0,"pop",-12]]`. Disponibles: barrido, barrido2, golpe, pop, subida, campana, papel, marcador, enfoque, tecla, neon, brillo, o un archivo propio dentro de PROY. `golpe` en la frase fuerte, `barrido` en transiciones, `subida` un segundo antes de una revelación, `campana` en el llamado final.
