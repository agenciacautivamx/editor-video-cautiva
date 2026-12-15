# Motor propio (vertical 1080x1920)

```
uv run "$S/preparar.py" PROY --luz original      # o calida, o --sin-persona
cp "$S/../assets/escenas_base.py" PROY/escenas.py
uv run "$S/motor.py" PROY muestra PROY/m1.png 0.3 1 2 3.5 ...
uv run "$S/motor.py" PROY render
```

`escenas_base.py` arma un borrador automático con las palabras reales. Sirve para ver tamaños y ritmo; el video bueno se diseña frase por frase encima de él. Mira `PROY/palabras.json` para los tiempos.

## Cómo se diseña

Tres funciones reciben `c` (lienzo), `t` (segundo), `hx` y `top` (centro x y punto más alto de la cabeza), `n`, `cre`:

- `B`: detrás de la persona. `M`: pegado a ella (recibe además su máscara `m`). `FR`: al frente, no se mueve con la cámara.

Letras: `b` negrita, `k` extra negra, `ki` extra negra cursiva, `c` condensada, `s` serif cursiva, `m` mono. Colores: `Y` acento, `WH` claro, `BK` oscuro, `GRY`, o `skia.Color(r,g,b)`.

```python
def B(c, t, hx, top, n, cre):
    if on(t, 2.1, 4.4):
        line(c, t, [(2.12, "probablemente"), (2.7, "estás")], "b", 74, top - 190, WH, 4.4, x=hx)
        line(c, t, [(2.9, "midiendo")], "s", 215, top - 8, Y, 4.4, x=hx, fit=860)
```

| Función | Hace |
|---|---|
| `line(c,t,[(seg,"palabra")],letra,tam,y,color,fin,x=,fit=,rot=,gold=1,glow=color,outline=True,shadow=)` | Línea sincronizada palabra por palabra |
| `orbit(c,t,[(seg,"pal")],hx,top,fin,size=)` | Palabras que nacen detrás de la cabeza y se alejan |
| `anillo(c,t,hx,top,frente,"texto · "*3,t0,t1)` | Anillo girando: en `B` con `False` y en `M` con `True` |
| `silueta(c,t,n,m,t0,t1)` | Contorno punteado (en `M`) |
| `texto_contorno(c,t,hx,top,[(seg,"pal",letra,escala,color)],t0,t1)` | Frase que rodea a la persona (en `M`) |
| `facebox(c,t,t0,t1,hx,top,n)` | Esquinas que siguen el rostro |
| `ribbon(c,R_BACK,eo((t-t0)/.6))` y `R_FRONT` | Cinta que pasa detrás y delante |
| `icon(c,"com|save|send|chk",x,y,escala,t,t0,fin)` | Icono animado |
| `strike`, `chart`, `tarjeta`, `barra`, `pathtext`+`arc` | Tachado, gráfica, tarjeta, barra, texto curvo |
| `recuadro(c, media("clip.mp4",t,t0), x,y,w,h,a,rot)` | Video o foto de apoyo |
| `logo(c,t,t0,x,y)` | Logo final |

Curvas: `ss(t,a,b)` suave de 0 a 1, `eo(x)` frena al llegar, `back(x)` rebota.

Variables globales de `escenas.py`: `CAM=[(seg,zoom)]`, `BARRIDO=[seg]`, `CREMA=[(a,b,id)]`, `OSCURO=[(a,b)]`, `PISO` (y de la mesa), `FIJO` (máscara de micrófono o silla), `LENTO=(seg,velocidad)`, `VINETA`, `GRANO`.

## Cuidados

- `top` es la coronilla: la línea grande va cerca de `top-10` y la chica cerca de `top-190`. Si `top` es menor a 400 no hay aire; usa `FR` entre y=1200 y 1450.
- Dos textos no comparten lugar y tiempo. Con frases encimadas, termina una antes de empezar la otra.
- El micrófono y la mesa suelen quedar fuera del recorte: si un gráfico se ve a través, define `FIJO` y `PISO`.
- Cambia `escenas.py`, saca muestra, corrige y hasta el final haz el render.

## Sonidos

`PROY/sonidos.json`: `[[0.0,"golpe",-9],[2.05,"barrido",-11],[5.0,"pop",-12]]`. Disponibles: barrido, barrido2, golpe, pop, subida, campana, papel, marcador, enfoque, tecla, neon, brillo, o un archivo propio dentro de PROY. `golpe` en la frase fuerte, `barrido` en transiciones, `subida` un segundo antes de una revelación, `campana` en el llamado final.
