# Diseño del video. motor.py lo ejecuta con todas sus herramientas ya cargadas.
# Esta base arma sola un primer borrador con las palabras reales: es un punto de partida, NO el resultado final.
# Rediseña cada frase importante a mano (ver references/estilos.md) y deja el automático solo donde funcione.
CAM = [(0, 1.0)] + [(s, 1.05 if i % 2 == 0 else 1.0) for i, s in enumerate(SEG[1:])]
BARRIDO = [s for a, s in zip([0] + SEG, SEG[1:]) if s > 1.5][::3]
CREMA = []
LOGO_T = max(0, DUR - 1.8)
AIRE = float(np.median([a for a, *_ in TR])) >= 360   # ¿cabe texto arriba de la cabeza? se decide una vez para que nada brinque

def frases(W_, maxp=5, maxs=2.3):
    """agrupa palabras en frases de lectura: corta en pausas, puntuación y cambios de toma"""
    F, f = [], []
    for w in W_:
        if f and (w["s"] - f[-1]["e"] > .28 or len(f) >= maxp or w["e"] - f[0]["s"] > maxs or f[-1]["w"][-1] in ".?!,:;" or any(f[0]["s"] < s <= w["s"] + .05 for s in SEG[1:])): F.append(f); f = []
        f.append(w)
    return F + [f] if f else F
FRASES = frases(PAL)
VACIAS = set("de la el los las un una y o a en que con por para tu su mi se te lo es al del no si más muy como cómo qué".split())

def auto(c, t, hx, top, detras):
    """línea chica arriba + palabra fuerte grande. Va detrás de la cabeza si hay aire arriba; si no, al frente en la zona segura."""
    for i, f in enumerate(FRASES):
        fin = FRASES[i + 1][0]["s"] if i + 1 < len(FRASES) else DUR + 1
        if not f[0]["s"] - .06 <= t < fin: continue
        k = max(range(len(f)), key=lambda j: (norm(f[j]["w"]) not in VACIAS, len(f[j]["w"]), j)); chica, grande = f[:k], f[k:] if len(f) - k <= 2 else [f[k]]
        resto = [] if len(f) - k <= 2 else f[k + 1:]; aire = AIRE and fin <= LOGO_T + .3
        if aire != detras: return
        y = max(top, 385) + 15 if aire else 1300; x = hx if aire else 540; est = [("s", 200, Y), ("c", 215, WH), ("s", 200, WH), ("c", 215, Y)][i % 4]
        mk = lambda z: [(w["s"], w["w"].upper() if est[0] == "c" and z is grande else w["w"]) for w in z]
        if aire: titulo(c, t, mk(chica), mk(grande), est[0], est[2], fin, hx, top); (line(c, t, mk(resto), "ki", 84, 1300, WH, fin) if resto else None); continue
        if chica: line(c, t, mk(chica), "b", 76, y - 178, WH, fin, x=x)
        line(c, t, mk(grande), est[0], est[1], y, est[2], fin, x=x, fit=860)
        if resto: line(c, t, mk(resto), "ki", 84, 1420, WH, fin)

def B(c, t, hx, top, n, cre):
    auto(c, t, hx, top, True)
    if t >= LOGO_T and AIRE: logo(c, t, LOGO_T, min(max(hx, 250), 830), max(265, top - 100))
def M(c, t, hx, top, n, cre, m): pass
def FR(c, t, hx, top, n, cre): auto(c, t, hx, top, False)
