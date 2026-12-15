# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless", "skia-python"]
# ///
"""Motor de animación (vertical 1080x1920): texto cinético que convive con la persona.
  uv run motor.py PROY muestra hoja.png 1.2 3.4 5 ...   -> hoja con esos segundos (segundos, para diseñar)
  uv run motor.py PROY revisar                          -> busca textos encimados o fuera de la zona segura
  uv run motor.py PROY render [procesos]                -> video.mp4 sin audio
El diseño vive en PROY/escenas.py (copia assets/escenas_base.py). Ahí se definen B (detrás de la persona), M (pegado a ella) y FR (al frente)."""
import sys, math, subprocess, os
import numpy as np, cv2, skia
from comun import *
PROY = Path(sys.argv[1]).resolve(); C_ = leer(PROY / "corte.json"); W, H, FPS, NF = C_["w"], C_["h"], C_["fps"], C_["cuadros"]; CIERRE = C_.get("cierre"); N = NF + round(CIERRE[2] * FPS) - (NF - round(CIERRE[1] * FPS)) if CIERRE else NF; DUR = N / FPS     # cierre = [desde, último segundo de imagen, segundos que se suman]
if (W, H) != (1080, 1920): sys.exit("Este motor es para 1080x1920. Para otros formatos usa After Effects (ae_generar.py).")
TR = leer(PROY / "pista.json"); SEG = [x[2] for x in C_["segs"]]; PAL = leer(PROY / "palabras.json", []); MARCA = config()["marca"]
TOP_MED = min(x[0] for x in TR)      # punto más alto de la cabeza en todo el video: los tamaños de letra salen de aquí y no cambian cuadro a cuadro
fm = skia.FontMgr()
def buscar(ops):
    """primer tipo de letra disponible: ruta de archivo o (familia, peso, cursiva, ancho)"""
    for o in ops:
        if isinstance(o, str):
            p = Path(o).expanduser()
            if p.exists(): return skia.Typeface.MakeFromFile(str(p))
            continue
        fa, pe, it, an = (*o, 5)[:4]
        if fm.matchFamily(fa).count() == 0: continue
        t = fm.matchFamilyStyle(fa, skia.FontStyle(pe, an, skia.FontStyle.kItalic_Slant if it else skia.FontStyle.kUpright_Slant))
        if t: return t
    return skia.Typeface.MakeDefault()
L_ = "~/Library/Fonts/HelveticaNeueLTStd"
LETRAS = {"b": [L_ + "Bd.otf", ("Helvetica Neue", 700, 0), ("Arial", 700, 0)], "k": [L_ + "Blk.otf", ("Helvetica Neue", 700, 0), ("Arial Black", 900, 0), ("Arial", 700, 0)],
          "ki": [L_ + "BlkIt.otf", ("Helvetica Neue", 700, 1), ("Arial", 700, 1)], "c": [L_ + "BlkCn.otf", ("Helvetica Neue", 900, 0, 3), ("Impact", 400, 0)],
          "s": [("Baskerville", 600, 1), ("Georgia", 700, 1), ("Times New Roman", 700, 1)], "x": [L_ + "HvEx.otf", ("Helvetica Neue", 800, 0), ("Arial Black", 900, 0)], "xl": [L_ + "MdEx.otf", ("Helvetica Neue", 500, 0), ("Arial", 400, 0)],
          "l": [L_ + "Lt.otf", ("Helvetica Neue", 300, 0), ("Segoe UI", 300, 0), ("Arial", 400, 0)],
          "g": [("Snell Roundhand", 700, 0), ("Segoe Script", 700, 0), ("Georgia", 700, 1)],
          "m": [("Menlo", 700, 0), ("Consolas", 700, 0), ("Courier New", 700, 0)]}
TF = {k: buscar(([MARCA["fuentes"][k]] if MARCA["fuentes"].get(k) else []) + v) for k, v in LETRAS.items()}   # b negrita, k extra negra, ki extra negra cursiva, c condensada, s serif cursiva, m mono
def hexa(h): h = h.lstrip("#"); return skia.Color(*(int(h[i:i + 2], 16) for i in (0, 2, 4)))
Y, WH, BK, CREAM = (hexa(MARCA[k]) for k in ("acento", "claro", "oscuro", "crema")); GRY = skia.Color(150, 142, 130)
_f = {}
def font(f, s):
    k = (f, round(s, 1))
    if k not in _f: x = skia.Font(TF[f], s); x.setSubpixel(True); x.setEdging(skia.Font.Edging.kAntiAlias); _f[k] = x
    return _f[k]
def ss(x, a=0., b=1.):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 4
def back(x): x = min(1, max(0, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def P(col, a=1., **k):
    p = skia.Paint(AntiAlias=True, Color=col, **k); p.setAlphaf(max(0, min(1, a)) * skia.ColorGetA(col) / 255); return p
TRK = {"b": -.03, "k": -.04, "ki": -.045, "c": -.01, "s": -.02, "m": -.02, "g": 0, "l": .01, "x": -.035, "xl": -.045}
def glyphs(txt, f, size):
    fo = font(f, size); adv = fo.getWidths(fo.textToGlyphs(txt)); xs = [0]
    for a in adv: xs.append(xs[-1] + a + TRK[f] * size)
    return xs
def width(txt, f, size): return glyphs(txt, f, size)[-1]
def blob(txt, f, size):
    xs = glyphs(txt, f, size)[:-1]; fo = font(f, size)
    return skia.TextBlob.MakeFromPosTextH(txt, xs, 0, fo)
def dtext(c, txt, f, size, x, y, paint):
    if txt: c.drawTextBlob(blob(txt, f, size), x, y, paint)

CAJAS = None; GRUPO = [0]
def anotar(c, txt, x0, y0, x1, y1, a):
    if CAJAS is not None and a > .25: r = c.getTotalMatrix().mapRect(skia.Rect.MakeLTRB(x0, y0, x1, y1)); CAJAS.append((GRUPO[0], txt, r.left(), r.top(), r.right(), r.bottom()))
def forma(txt, f, size):
    """alto real de las letras: (cuánto suben, cuánto bajan) desde la línea base"""
    fo = font(f, size); b = [r for r in fo.getBounds(fo.textToGlyphs(txt)) if r.height() > 0]; return (-min(r.top() for r in b), max(r.bottom() for r in b)) if b else (0, 0)
def word(c, txt, f, size, x, y, col, pin, pout, a=1., glow=None, shadow=True, dx=46, gold=0, t=0, outline=False):
    """una palabra: entra desenfocada y se asienta; sale desenfocada"""
    if pin <= 0 or pout >= 1: return
    e = eo(pin); al = ss(pin, 0, .55) * (1 - pout) * a
    bl = 15 * (1 - e) + 14 * pout; fm = forma(txt, f, size) if CAJAS is not None else (0, 0); anotar(c, txt, x, y - fm[0], x + width(txt, f, size), y + fm[1], al)
    c.save(); c.translate(dx * (1 - e) - 22 * pout, -10 * (1 - e) * 1 )
    if bl > .4:
        c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(bl * 1.25, bl * .55)))
    if glow:
        for s, g in ((42, .55), (16, .7)):
            dtext(c, txt, f, size, x, y, P(glow, al * g, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s)))
    elif shadow:
        dtext(c, txt, f, size, x, y + 4, P(skia.ColorBLACK, al * .55, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
    if gold:
        for k in range(12, 0, -1): dtext(c, txt, f, size, x + k * .35, y + k, P(skia.Color(96 - k * 3, 70 - k * 3, 0), al))
        sh = (t * .8) % 1.6 - .3; wd = width(txt, f, size)
        p = P(Y, al); p.setShader(skia.GradientShader.MakeLinear([(x, y - size * .75), (x + size * .25, y)], [skia.Color(255, 250, 170), Y, skia.Color(214, 170, 0), skia.Color(255, 226, 40)], [0, .4, .72, 1]))
        dtext(c, txt, f, size, x, y, p)
        p = P(skia.ColorWHITE, al); gx = x + wd * sh
        p.setShader(skia.GradientShader.MakeLinear([(gx - 90, y - 60), (gx + 90, y)], [0x00FFFFFF, 0xDDFFFFFF, 0x00FFFFFF])); dtext(c, txt, f, size, x, y, p)
    elif outline:
        dtext(c, txt, f, size, x, y, P(col, al, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5))
    else: dtext(c, txt, f, size, x, y, P(col, al))
    if bl > .4: c.restore()
    c.restore()

def line(c, t, words, f, size, y, col, out, x=540, al="c", fit=820, rot=0, sk=0, od=.16, idur=.26, **k):
    """words=[(tiempo, texto)]; la linea completa ya esta medida para que nada brinque"""
    GRUPO[0] += 1; out -= .06 if out < DUR else 0     # sale del todo antes de que entre lo siguiente
    sp = size * (.25 if f != "m" else .5)
    ws = [width(w, f, size) for _, w in words]; tot = sum(ws) + sp * (len(ws) - 1)
    s = min(1, fit / tot); pout = ss(t, out - od, out) if out < DUR else 0
    if al == 'c': h = tot * s / 2; x = min(max(x, 88 + h), 992 - h) if h < 452 else 540
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if sk: c.skew(0, sk)
    cx = {"c": -tot / 2, "l": 0, "r": -tot}[al]
    for (t0, w), wd in zip(words, ws):
        word(c, w, f, size, cx, 0, col, (t - t0 + .05) / idur, pout, t=t, **k); cx += wd + sp
    c.restore()

def orbit(c, t, words, hx, top, out, size=78, f="b"):
    GRUPO[0] += 1; X = [-1, 0, 1, 2, 3, 3.6]; px = [150, 10, -195, -300, -345, -345]; py = [-50, -62, -8, 105, 215, 290]; sc = [1, 1, .8, .6, .36, .15]; ro = [8, 0, -17, -12, -6, 0]; sq = [1, 1, .95, .8, .6, .4]
    for i, (t0, w, *ff) in enumerate(words):
        if t < t0 - .05: continue
        u = sum(ss(t, tj - .12, tj + .26) for tj, *_ in words[i + 1:]) + min(.25, .12 * (t - t0))
        if u > 3.5: continue
        g = lambda a: float(np.interp(u, X, a)); fo = ff[0] if ff else f; col = ff[1] if len(ff) > 1 else WH
        wd = lambda q: width(q[1], q[2] if len(q) > 2 else f, size * (1.25 if len(q) > 2 and q[2] == "s" else 1))
        ex = max(0, wd(words[i + 1]) / 2 + wd(words[i]) * .4 + 26 - 205) * min(1, u) if i + 1 < len(words) and u > 0 else 0
        dn = 62 * ss(u, .25, 1) * (1 - ss(u, 2, 3.4))
        c.save(); c.translate(max(hx + g(px) - ex, 80 + wd(words[i]) * g(sc) / 2), top + g(py) + dn); c.rotate(g(ro)); c.scale(g(sc) * g(sq), g(sc))
        word(c, w, fo, size * (1.25 if fo == "s" else 1), -width(w, fo, size * (1.25 if fo == "s" else 1)) / 2, 0, col, (t - t0 + .05) / .26, ss(t, out - .16, out), a=1 - ss(u, 2.6, 3.5), dx=90)
        c.restore()

def brackets(c, x0, y0, x1, y1, l, col, a, w=6):
    p = P(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        q = skia.Path(); q.moveTo(x + sx * l, y); q.lineTo(x, y); q.lineTo(x, y + sy * l); c.drawPath(q, p)
def facebox(c, t, t0, t1, hx, top, n):
    if not t0 <= t < t1: return
    GRUPO[0] += 1; top, hx = TR[min(NF - 1, n)][2:4]     # posición rápida: va pegado al rostro
    e = eo((t - t0) / .35); a = ss(t, t0, t0 + .1) * (1 - ss(t, t1 - .15, t1)); g = 1 + .7 * (1 - e)
    cx, cy = hx - 6, top + 215; w, h = 165 * g, 205 * g
    brackets(c, cx - w, cy - h, cx + w, cy + h, 46, Y, a)
    conf = .93 + .02 * math.sin(n // 5 * .7)
    for k, s in enumerate((f"ROSTRO {conf:.3f}", f"X {int(cx):04d}  Y {int(cy):04d}")):
        s2 = s[:max(0, int((t - t0 - .1) * 40))]; dtext(c, s2, "m", 25, cx - w, cy + h + 40 + k * 32, P(Y, a))

def ribbon(c, pts, p, w=66, a=1):
    """cinta amarilla que se dibuja sola"""
    if p <= 0: return
    q = skia.Path(); q.moveTo(*pts[0])
    for i in range(1, len(pts) - 2, 3): q.cubicTo(*pts[i], *pts[i + 1], *pts[i + 2])
    m = skia.PathMeasure(q, False); s = skia.Path(); m.getSegment(0, m.getLength() * min(1, p), s, True)
    st = dict(Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    c.save(); c.translate(0, 12); c.drawPath(s, P(skia.ColorBLACK, .28 * a, StrokeWidth=w, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14), **st)); c.restore()
    pp = P(Y, a, StrokeWidth=w, **st); pp.setShader(skia.GradientShader.MakeLinear([(0, 200), (1080, 1300)], [skia.Color(255, 244, 60), skia.Color(246, 206, 0), Y, skia.Color(232, 186, 0)], [0, .35, .65, 1])); c.drawPath(s, pp)
R_BACK = [(250, -80), (40, 260), (60, 560), (330, 700), (640, 860), (960, 700), (1200, 860)]
R_FRONT = [(-120, 1330), (200, 1180), (560, 1300), (760, 1250), (900, 1215), (1010, 1150), (1200, 1120)]
R_BACK2 = [(1180, 180), (900, 120), (860, 560), (560, 600), (260, 640), (90, 480), (-120, 640)]
R_FRONT2 = [(1200, 1330), (900, 1200), (620, 1350), (340, 1270), (160, 1215), (60, 1180), (-120, 1210)]

def icon(c, kind, x, y, s, t, t0, out):
    if t < t0 - .03 or t > out: return
    p = back((t - t0 + .03) / .32); o = ss(t, out - .15, out); a = (1 - o)
    c.save(); c.translate(x, y + 6 * math.sin(t * 2.4 + x)); c.scale(s * p * (1 - .4 * o), s * p * (1 - .4 * o)); c.rotate(14 * math.exp(-5 * max(0, t - t0)) * math.sin(14 * (t - t0)))
    r = skia.Rect.MakeXYWH(-62, -62, 124, 124)
    c.drawRoundRect(r.makeOffset(0, 10), 34, 34, P(skia.ColorBLACK, .45 * a, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
    c.drawRoundRect(r, 34, 34, P(Y, a))
    k = P(BK, a, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap); q = skia.Path()
    if kind == "com":
        q.addArc(skia.Rect.MakeXYWH(-34, -36, 68, 66), 110, 325); q.lineTo(-32, 34); q.close()
    elif kind == "save": q.moveTo(-24, -36); q.lineTo(24, -36); q.lineTo(24, 36); q.lineTo(0, 14); q.lineTo(-24, 36); q.close()
    elif kind == "send": q.moveTo(-36, -30); q.lineTo(36, -30); q.lineTo(2, 34); q.lineTo(-8, 0); q.close(); q.moveTo(-8, 0); q.lineTo(36, -30)
    elif kind == "chk": q.moveTo(-28, 2); q.lineTo(-8, 24); q.lineTo(30, -22)
    c.drawPath(q, k); c.restore()

def strike(c, t, t0, x0, x1, y, out, col=Y, w=16):
    if t < t0 or t > out: return
    e = eo((t - t0) / .25); c.drawLine(x0, y + 8, x0 + (x1 - x0) * e, y - 8, P(col, 1 - ss(t, out - .15, out), StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Style=skia.Paint.kStroke_Style))

def chart(c, t, t0, out, x0, y0, w, h, pts, lw=12):
    if t < t0 or t > out: return
    q = skia.Path(); n = len(pts); P0 = [(x0 + w * i / (n - 1), y0 - h * v) for i, v in enumerate(pts)]; q.moveTo(*P0[0])
    for a, b in zip(P0, P0[1:]): m = (a[0] + b[0]) / 2; q.cubicTo(m, a[1], m, b[1], *b)
    m = skia.PathMeasure(q, False); s = skia.Path(); L = m.getLength() * eo((t - t0) / 1.1); m.getSegment(0, L, s, True); a = 1 - ss(t, out - .2, out)
    st = dict(Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    c.drawPath(s, P(Y, .7 * a, StrokeWidth=lw * 2, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20), **st)); c.drawPath(s, P(Y, a, StrokeWidth=lw, **st))
    pos, _ = m.getPosTan(L) if not isinstance(m.getPosTan(L), bool) else ((x0, y0), 0)
    c.drawCircle(pos.x(), pos.y(), lw * 1.5, P(WH, a))

def titulo(c, t, chica, grande, f, col, out, hx, top, tam=208, tc=66, fc="b", y=30, fit=860, colc=None, sombra=True, aire=20, **k):
    """línea chica + palabra fuerte detrás de la cabeza. Mide las letras de verdad para que nunca se toquen ni salgan de la zona segura"""
    tt = " ".join(w for _, w in grande); cc = " ".join(w for _, w in chica); ws = sum(width(w, f, tam) for _, w in grande) + tam * .25 * (len(grande) - 1); sube = forma(tt, f, tam)[0] * min(1, fit / max(1, ws))
    ch = forma(cc, fc, tc) if cc else (0, 0); tope = 225 if cc else 215; cabe = TOP_MED + y - tope - (ch[0] + ch[1] + aire if cc else 0); z = min(1, cabe / max(1, sube))
    if chica: line(c, t, chica, fc, tc, top + y - sube * z - aire - ch[1], colc or WH, out, x=hx, fit=800, shadow=sombra)
    line(c, t, grande, f, tam * z, top + y, col, out, x=hx, fit=fit * z if ws > fit else fit, shadow=sombra, **k)

PLATA = ((250, 252, 252), (112, 176, 186))     # claro y sombra de la letra metálica
def bloque(c, t, lineas, y, out, x=540, ancho=880, curva=0, sube=0, aire=20, od=.12):
    """letra ancha plateada que entra letra por letra (estilo cine). lineas = [([(seg,"palabra")], letra, tamaño, corrimiento_x)]
    curva>0 levanta las puntas, sube>0 inclina hacia arriba a la derecha; todas las líneas comparten la curva y no se tocan"""
    if t >= out: return
    po = ss(t, out - od, out) if out < DUR else 0; yb = y
    for ws, f, tam, dx in lineas:
        tt = " ".join(w for _, w in ws); tam *= min(1, ancho / width(tt, f, tam)); tot = width(tt, f, tam); up, dn = forma(tt, f, tam); yb += up; GRUPO[0] += 1
        x0 = min(max(x + dx - tot / 2, 60), 1020 - tot); G = glyphs(tt, f, tam); k = 0
        for t0, w in ws:
            for i, ch in enumerate(w):
                j = k + i; p = (t - t0 + .05 - i * min(.028, .22 / len(w))) / .24
                if p <= 0: continue
                e = eo(p); al = ss(p, 0, .45) * (1 - po); cx = x0 + (G[j] + G[j + 1]) / 2; u = (cx - 540) / 480; dy = -curva * u * u - sube * u; an = math.degrees(math.atan((-2 * curva * u - sube) / 480)); hw = (G[j + 1] - G[j]) / 2
                c.save(); c.translate(cx + 46 * (1 - e) * (1 + i * .25), yb + dy); c.rotate(an); z = .72 + .28 * e; c.scale(z, z); fm = forma(ch, f, tam); anotar(c, w, -hw, -fm[0], hw, fm[1], al)
                q = max(0, (j / max(1, len(tt) - 1) - .55) / .45) * (.75 + .25 * math.sin(t * 1.7)) if f == "x" else 0; a0, a1 = ([int(m * (1 - v) + n * v) for m, n in zip(*PLATA)] for v in (min(1, .62 * q + .22), .25 * q))
                fo = font(f, tam); bl = 9 * (1 - e) + 10 * po
                c.drawString(ch, -hw, tam * .06, fo, P(skia.ColorBLACK, .62 * al, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6 + tam * .09)))
                pt = P(WH, al, **(dict(MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, bl)) if bl > .6 else {})); pt.setShader(skia.GradientShader.MakeLinear([(0, -up), (0, 0)], [skia.Color(*a0), skia.Color(*a1)])); c.drawString(ch, -hw, 0, fo, pt); c.restore()
            k += len(w) + 1
        yb += dn + aire

def letra_video(c, t, t0, out, txt, y, im=None, tam=300, f="k", fit=900, alto=.5, tinte=None, x=540):
    """palabra gigante rellena con un video o foto (o degradado si im es None). Va en B para pasar detrás de la cabeza.
    alto = qué franja de la imagen se ve (0 arriba, 1 abajo); tinte = (color, color) la pinta sin perder la imagen. Regresa la altura de la letra"""
    tam *= min(1, fit / width(txt, f, tam)); tw = width(txt, f, tam); up, dn = forma(txt, f, tam)
    if not t0 - .05 <= t < out: return up
    GRUPO[0] += 1; po = ss(t, out - .14, out) if out < DUR else 0; x0 = x - tw / 2; G = glyphs(txt, f, tam); R = skia.Rect.MakeLTRB(x0 - 12, y - up - 12, x0 + tw + 12, y + dn + 12); al = ss(t, t0 - .05, t0 + .15) * (1 - po); anotar(c, txt, x0, y - up, x0 + tw, y + dn, al)
    dtext(c, txt, f, tam, x0, y + 8, P(skia.ColorBLACK, .5 * al, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24)))
    bl = 16 * po; lp = skia.Paint(ImageFilter=skia.ImageFilters.Blur(bl, bl * .4)) if bl > .5 else skia.Paint(); lp.setAlphaf(1 - po); c.saveLayer(None, lp)
    for i, ch in enumerate(txt):
        q = (t - t0 + .05 - i * min(.03, .2 / len(txt))) / .34
        if q > 0: c.save(); e = eo(q); c.translate(x0 + G[i], y + 80 * (1 - e)); c.drawString(ch, 0, 0, font(f, tam), P(WH, ss(q, 0, .4))); c.restore()
    c.saveLayer(None, skia.Paint(BlendMode=skia.BlendMode.kSrcIn))
    if im is not None:
        z = max(R.width() / im.width(), R.height() / im.height()) * (1.04 + .03 * (t - t0)); w, h = im.width() * z, im.height() * z; c.drawImageRect(im, skia.Rect.MakeXYWH(R.centerX() - w / 2, min(R.top(), max(R.bottom() - h, R.centerY() - h * alto)), w, h), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        c.drawRect(R, P(WH, .40 if not tinte else .22, BlendMode=skia.BlendMode.kScreen))       # sube los negros: la palabra se lee aunque la imagen sea oscura
    if tinte:
        q = skia.Paint(BlendMode=skia.BlendMode.kColor if im is not None else skia.BlendMode.kSrcOver); d = 60 * math.sin(t * 1.3); q.setShader(skia.GradientShader.MakeLinear([(R.left() + d, R.top()), (R.right() + d, R.bottom())], [tinte[0], tinte[1], tinte[0]], [0, .55, 1])); c.drawRect(R, q)
        if im is not None: q.setBlendMode(skia.BlendMode.kSrcOver); q.setAlphaf(.5); c.drawRect(R, q)
    c.restore()
    if t > t0 + .3: dtext(c, txt, f, tam, x0, y, P(WH, .75 * ss(t, t0 + .3, t0 + .5), Style=skia.Paint.kStroke_Style, StrokeWidth=2.5))
    c.restore(); return up

def pathtext(c, t, runs, path, start, out, size=52, shadow=True, spread=None):
    """runs=[(tiempo, texto, fuente, escala)] colocados a lo largo de un camino"""
    GRUPO[0] += 1; m = skia.PathMeasure(path, False); d = start; po = ss(t, out - .16, out)
    for t0, txt, f, k, col in runs:
        s = size * k; xs = glyphs(txt, f, s); pin = (t - t0 + .05) / .28
        if pin > 0 and po < 1:
            e = eo(pin); bl = 12 * (1 - e) + 12 * po; al = ss(pin, 0, .5) * (1 - po)
            for i, ch in enumerate(txt):
                if ch == " ": continue
                mid = d + (xs[i] + xs[i + 1]) / 2
                if mid < 0 or mid > m.getLength(): continue
                r = m.getPosTan(mid); pos, tan = r
                c.save(); c.translate(pos.x(), pos.y()); c.rotate(math.degrees(math.atan2(tan.y(), tan.x())))
                hw = (xs[i + 1] - xs[i]) / 2; anotar(c, txt, -hw, -s * .7, hw, 0, al)
                kw = dict(MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, bl)) if bl > .5 else {}
                if shadow: c.drawString(ch, -hw, 4, font(f, s), P(skia.ColorBLACK, .5 * al, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
                c.drawString(ch, -hw, 0, font(f, s), P(col, al, **kw)); c.restore()
        d += xs[-1] + size * .27
def arc(cx, cy, r, a0, a1):
    q = skia.Path(); q.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), a0, a1 - a0); return q


def on(t, a, b): return a <= t < b
def tarjeta(c, x, y, w, h, a, col=skia.Color(20, 14, 8)):
    r = skia.Rect.MakeXYWH(x, y, w, h); c.drawRoundRect(r, 30, 30, P(col, .82 * a)); c.drawRoundRect(r, 30, 30, P(WH, .22 * a, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5))
def barra(c, x, y, w, h, e, col, a):
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), h / 2, h / 2, P(WH, .16 * a)); c.drawRoundRect(skia.Rect.MakeXYWH(x, y, max(h, w * e), h), h / 2, h / 2, P(col, a))
def anillo(c, t, hx, top, frente, txt, a0, a1, tam=70):
    """texto girando alrededor de la cabeza: llamar en B con frente=False y en M con frente=True. txt debe repetirse, ej. 'ventas · ' * 3"""
    a = ss(t, a0, a0 + .25) * (1 - ss(t, a1 - .2, a1))
    if a <= 0: return
    GRUPO[0] += 1; R = 400 + 60 * (1 - a); sz = tam * 2 * math.pi * 400 / glyphs(txt, "k", tam)[-1]; xs = glyphs(txt, "k", sz); L = xs[-1]
    for i, ch in enumerate(txt):
        th = 2 * math.pi * (xs[i] + xs[i + 1]) / 2 / L - t * 1.6; z = math.cos(th)
        if z <= 0 or not frente or ch == " ": continue     # solo el frente: ver el texto de atrás al revés estorba la lectura
        s = .82 + .28 * z; c.save(); c.translate(hx + R * math.sin(th), top + 40 + 70 * z); c.rotate(-11 * math.sin(th) * z); c.scale(s * max(.12, abs(z)), s); hw = (xs[i + 1] - xs[i]) / 2; anotar(c, "(anillo)", -hw, -sz * .7, hw, 0, a if frente else 0)
        c.drawString(ch, -hw, 4, font("k", sz), P(skia.ColorBLACK, .5 * a, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8))); c.drawString(ch, -hw, 0, font("k", sz), P(Y, a * (1 if frente else .55))); c.restore()
def _orden(m, piso):
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs: return None
    k = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float32); k = k[(k[:, 1] < piso) & (k[:, 0] > 3) & (k[:, 0] < W - 4)]
    if len(k) < 50: return None
    st = np.argmax(np.linalg.norm(np.diff(np.vstack([k, k[:1]]), axis=0), axis=1)) + 1; k = np.roll(k, -st, axis=0); return k if k[0, 0] <= k[-1, 0] else k[::-1]
def _camino(k): q = skia.Path(); q.addPoly([skia.Point(float(x), float(y)) for x, y in k], False); return q
def silueta(c, t, n, m, t0, t1, col=None, piso=1700):
    """línea punteada que recorre el contorno de la persona (llamar en M)"""
    if not t0 <= t < t1: return
    k = _orden((cv2.GaussianBlur(cv2.dilate(m, np.ones((19, 19), np.uint8)), (0, 0), 9) > 110).astype(np.uint8), piso)
    if k is None: return
    pm = skia.PathMeasure(_camino(k[::3]), False); s = skia.Path(); pm.getSegment(0, pm.getLength() * eo((t - t0) / .9), s, True)
    c.drawPath(s, P(col or WH, 1 - ss(t, t1 - .18, t1), Style=skia.Paint.kStroke_Style, StrokeWidth=6, PathEffect=skia.DashPathEffect.Make([18, 12], -n * 2.2)))
_ct = {}
def texto_contorno(c, t, hx, top, runs, t0, t1, size=84):
    """frase que rodea la silueta. runs=[(tiempo, palabra, fuente, escala, color)] (llamar en M)"""
    if not t0 <= t < t1: return
    if t0 not in _ct:
        i = min(N, int((t0 + .2) * FPS) + 1); m0 = cv2.imread(str(PROY / f"mascara/{i:04d}.png"), 0); m0[1650:] = 0
        k = _orden((cv2.GaussianBlur(cv2.dilate(m0, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (101, 101))), (0, 0), 38) > 120).astype(np.uint8), 1230)
        if k is None: _ct[t0] = None
        else: ker = np.hanning(121); ker /= ker.sum(); _ct[t0] = (np.stack([np.convolve(np.pad(k[:, j], 60, "edge"), ker, "valid") for j in (0, 1)], 1), TR[i - 1])
    if _ct[t0] is None: return
    k, h0 = _ct[t0]; q = _camino((k + np.array([hx - h0[1], top - h0[0]]) * .8)[::4]); tot = sum(glyphs(x, f, size * e)[-1] + size * .27 for _, x, f, e, _ in runs)
    pathtext(c, t, runs, q, max(10, (skia.PathMeasure(q, False).getLength() - tot) / 2), t1, size=size)
def _logo():
    d = Path(MARCA["logo"]).expanduser()
    if d.is_file(): return [skia.Image.open(str(d))]
    return [skia.Image.open(str(p)) for p in sorted(d.glob("p*.png")) + sorted(d.glob("dot.png"))] if d.is_dir() else []
LOGO = _logo()
def logo(c, t, t0, x, y, ancho=270):
    """una sola vez, al final, chico y detrás de la persona (llamar en B). Se arma por partes y ya no se va."""
    for i, im in enumerate(LOGO):
        d = t - t0 - (.4 if i == 7 else i * .045)
        if d > 0: k = ancho / im.width(); c.drawImageRect(im, skia.Rect.MakeXYWH(x - ancho / 2, y - im.height() * k / 2 - 70 * (1 - back(d / .45)), ancho, im.height() * k), skia.SamplingOptions(skia.CubicResampler.Mitchell()), P(skia.ColorWHITE, min(1, d * 8)))
def media(ruta, t, t0):
    """cuadro de un video de apoyo (o foto) ya puesto en PROY; devuelve skia.Image. Usar con recuadro()"""
    ruta = str(PROY / ruta)
    if ruta.lower().endswith((".png", ".jpg", ".jpeg")):
        if ruta not in _ct: _ct[ruta] = skia.Image.open(ruta)
        return _ct[ruta]
    if ruta not in _ct:
        v = cv2.VideoCapture(ruta); _ct[ruta] = [v, v.get(5) or 30, v.get(7), -1, None]
    z = _ct[ruta]; i = int(min(max(0, t - t0) * z[1], z[2] - 1))
    if i != z[3]:
        if i != z[3] + 1: z[0].set(1, i)
        ok, f = z[0].read(); z[3] = i
        if ok: z[4] = img(cv2.cvtColor(f, cv2.COLOR_BGR2BGRA))
    return z[4]
def recuadro(c, im, x, y, w, h, a=1, rot=0, r=36):
    """imagen o video de apoyo con esquinas redondas, llenando la caja"""
    if im is None or a <= 0: return
    k = max(w / im.width(), h / im.height()); sw, sh = w / k, h / k; R = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    c.save(); c.translate(x + w / 2, y + h / 2); c.rotate(rot); c.drawRoundRect(R.makeOffset(0, 14), r, r, P(skia.ColorBLACK, .5 * a, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20)))
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(R, r, r), True); c.drawImageRect(im, skia.Rect.MakeXYWH((im.width() - sw) / 2, (im.height() - sh) / 2, sw, sh), R, skia.SamplingOptions(skia.CubicResampler.Mitchell()), P(skia.ColorWHITE, a)); c.restore()
    c.drawRoundRect(R, r, r, P(WH, .5 * a, Style=skia.Paint.kStroke_Style, StrokeWidth=3)); c.restore()

def img(a): return skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.ColorType.kBGRA_8888_ColorType)
def rgba(bgr, al=None):
    o = np.empty((H, W, 4), np.uint8); o[..., :3] = bgr if al is None else (bgr.astype(np.uint16) * al[..., None] // 255).astype(np.uint8); o[..., 3] = 255 if al is None else al; return o
_cl = {}
def clip(k, u=0):
    """cuadro del segundo u del clip PROY/clips/k (lo crea apoyos.py); si se acaba, regresa hacia atrás sin brincar"""
    if k not in _cl: _cl[k] = sorted((PROY / "clips" / k).glob("*.jpg"))
    g = _cl[k]; m = len(g) - 1
    if m < 0: sys.exit(f"No existe el clip {k}: sácalo con apoyos.py")
    i = int(max(0, u) * FPS) % (2 * m) if m else 0; return skia.Image.open(str(g[min(i, 2 * m - i)]))
def en_toma(t): return next((x for x in TOMAS if x[0] <= t < x[1]), None)
def toma(c, t):
    """video real a pantalla completa, según TOMAS. Llámala primero en FR; los textos van después, abajo (y 1150 a 1400)"""
    x = en_toma(t)
    if not x: return False
    a, b, k, u = x; im = clip(k, t - a + u); e = eo((t - a) / .3); bl = 26 * (1 - e) ** 2; z = max(W / im.width(), H / im.height()) * (1.03 + .09 * (1 - e) + .035 * (t - a)); w, h = im.width() * z, im.height() * z
    c.drawColor(skia.ColorBLACK); c.drawImageRect(im, skia.Rect.MakeXYWH((W - w) / 2, (H - h) / 2, w, h), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(ImageFilter=skia.ImageFilters.Blur(bl, .01)) if bl > .6 else skia.Paint())
    q = skia.Paint(); q.setShader(skia.GradientShader.MakeLinear([(0, 600), (0, H)], [skia.Color(0, 0, 0, o) for o in (0, 22, 90, 150, 205)], [0, .14, .32, .5, 1])); c.drawRect(skia.Rect.MakeWH(W, H), q); return True
SUAVE = skia.SamplingOptions(skia.CubicResampler.Mitchell())
MARFIL, TINTA = skia.Color(247, 244, 236), skia.Color(24, 30, 26)
def cristal(c, x, y, w, h, a=1, r=34, col=skia.Color(252, 252, 249), op=.95):
    """tarjeta clara con sombra suave"""
    R = skia.Rect.MakeXYWH(x, y, w, h); c.drawRoundRect(R.makeOffset(0, 16), r, r, P(skia.ColorBLACK, .30 * a, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))); c.drawRoundRect(R, r, r, P(col, op * a))
def pagina(c, t, n, a, b, caja=(170, 700, 740, 780), fondo=MARFIL, foco=(540, 620), zoom_=1.0, otra=None):
    """página lisa que entra de abajo, con la persona viva dentro de una ventana redondeada (caja = x, y, ancho, alto; None = sin ventana; otra = imagen de clip() en lugar de la persona). Va en FR, sin recorte"""
    if not a <= t < b: return False
    e = eo((t - a) / .42); c.save(); c.clipRect(skia.Rect.MakeLTRB(0, H * (1 - e), W, H)); c.drawColor(fondo); c.restore()
    if caja:
        x, y, w, h = caja; q = eo((t - a - .06) / .55); im = otra or img(rgba(rd("cuadros", "jpg", n))); W2, H2 = im.width(), im.height(); k = max(w / W2, h / H2) * zoom_ * (1.12 - .08 * q + .02 * (t - a)); y += 260 * (1 - q); R = skia.Rect.MakeXYWH(x, y, w, h)
        c.drawRoundRect(R.makeOffset(0, 22), 56, 56, P(skia.ColorBLACK, .28 * q, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 34))); c.save(); c.clipRRect(skia.RRect.MakeRectXY(R, 56, 56), True)
        ox = min(x, max(x + w - W2 * k, x + w / 2 - foco[0] * k)); oy = min(y, max(y + h - H2 * k, y + h / 2 - foco[1] * k)); c.drawImageRect(im, skia.Rect.MakeXYWH(ox, oy, W2 * k, H2 * k), SUAVE); c.restore()
    return True
# ---- valores que escenas.py puede cambiar ----
TOMAS = []      # [(entra, sale, "clip", segundo del clip)] video real a pantalla completa
CREMA = []      # [(inicio, fin, id)] escenas con recorte en blanco y negro sobre papel crema
CAM = [(0, 1.0)]  # cortes de cámara: (segundo, zoom)
BARRIDO = []    # segundos con transición de barrido borroso (siempre en un CAM)
OSCURO = []     # [(inicio, fin)] se apaga la luz
PISO = H        # debajo de este y la persona no se recorta (orilla de la mesa)
FIJO = cv2.imread(str(PROY / "fijo.png"), 0) if (PROY / "fijo.png").exists() else None     # máscara (H, W) uint8 de un objeto que tapa a la persona y debe ir con ella: micrófono, silla
LENTO = None    # (segundo, velocidad): cámara lenta del final, ej. (39.4, .4)
VINETA = .92; GRANO = 4.2
B = M = FR = lambda *a: None
src_ = (PROY / "escenas.py").read_text("utf-8"); exec(compile(src_, "escenas.py", "exec"))
_r = np.random.default_rng(5); GR = [_r.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.06 - .55 * (((xx - 540) / 900) ** 2 + ((yy - 820) / 1250) ** 2), .35, 1.06)[..., None] if VINETA else np.ones((H, W, 1), np.float32); VIGS = VIG * VINETA if VINETA else VIG
def src(n):
    if CIERRE and n >= CIERRE[0] * FPS: a, b = CIERRE[0] * FPS, CIERRE[1] * FPS; return min(NF - 1., a + (b - a) * (1 - (1 - (n - a) / (N - a)) ** 3))     # frena hasta detenerse
    if not LENTO or n < LENTO[0] * FPS: return min(NF - 1., float(n))
    s0 = LENTO[0] * FPS; return min(NF - 1., s0 + (n - s0) * LENTO[1])
def rd(d, ext, n, flag=cv2.IMREAD_COLOR):
    f = src(n); a = int(f); w = f - a; x = cv2.imread(str(PROY / f"{d}/{a + 1:04d}.{ext}"), flag)
    if x is None: return np.zeros((H, W) if flag == 0 else (H, W, 3), np.uint8)
    return x if w < .02 or a + 2 > NF else cv2.addWeighted(x, 1 - w, cv2.imread(str(PROY / f"{d}/{a + 2:04d}.{ext}"), flag), w, 0)
def estado(n):
    f_ = src(n); a_ = int(f_); w_ = f_ - a_; b_ = min(NF - 1, a_ + 1); t = n / FPS; top, hx = [TR[a_][q] * (1 - w_) + TR[b_][q] * w_ for q in (0, 1)]
    k = max(j for j, (a, _) in enumerate(CAM) if t >= a - 1e-6); t0, z = CAM[k]; t1 = CAM[k + 1][0] if k + 1 < len(CAM) else DUR
    z = z * 1.015 * (1 + .035 * (t - t0) / max(1, t1 - t0)) + (.05 * math.exp(-9 * (t - t0)) if t0 else 0)
    wh = max([0] + [1 - (t - w) / .16 for w in BARRIDO if 0 <= t - w < .16] + [1 - (w - t) / .10 for w in BARRIDO if 0 < w - t < .10]); sg = 1 if any(0 <= t - w < .16 for w in BARRIDO) else -1
    return t, top, hx, next((m for a, b, m in CREMA if a <= t < b), None), z, wh, sg
def camara(c, z, wh, sg): c.translate(540 + 120 * wh * wh * sg, 430); c.scale(z + .12 * wh, z + .12 * wh); c.translate(-540, -430)
def frame(n):
    """La toma es UNA sola capa con un solo color. El recorte solo tapa los textos que pasan detrás:
    así, donde no hay texto, es imposible que la orilla de la persona o el fondo tiemblen."""
    t, top, hx, cre, z, wh, sg = estado(n); m = rd("mascara", "png", n, 0); m[PISO:] = 0
    ma = m if FIJO is None else np.maximum(m, FIJO); S = skia.Surface(W, H); c = S.getCanvas()
    if cre is None:
        dk = max([0] + [ss(t, a, a + .07) * (1 - ss(t, b - .03, b + .05)) for a, b in OSCURO]); q = rd("cuadros", "jpg", n).astype(np.float32) * VIGS
        if dk > 0: q *= 1 - dk * (.92 - .08 * m[..., None].astype(np.float32) / 255)
        toma = img(rgba(np.clip(q, 0, 255).astype(np.uint8)))
    else:
        g = np.clip((cv2.cvtColor(rd("persona", "jpg", n), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255 - .10) * 1.55, 0, 1) ** 1.15; toma = img(rgba(np.repeat((g * 250).astype(np.uint8)[..., None], 3, 2), ma))
    if wh > 0: c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(70 * wh, 1)))
    c.save(); camara(c, z, wh, sg)
    if cre is None: c.drawImage(toma, 0, 0, SUAVE)
    else: c.drawColor(CREAM)
    if cre is None:
        c.saveLayer(); B(c, t, hx, top, n, cre); cap = np.zeros((H, W, 4), np.uint8); cap[..., 3] = ma; c.drawImage(img(cap), 0, 0, SUAVE, skia.Paint(BlendMode=skia.BlendMode.kDstOut)); c.restore()
    else: B(c, t, hx, top, n, cre); c.drawImage(toma, 0, 0, SUAVE)
    M(c, t, hx, top, n, cre, ma); c.restore()
    if wh > 0: c.restore()
    FR(c, t, hx, top, n, cre)
    a = S.makeImageSnapshot().toarray(colorType=skia.ColorType.kBGRA_8888_ColorType)[..., :3]
    if GRANO: a = np.clip(a.astype(np.float32) + cv2.resize(GR[n % 6], (W, H))[..., None] * GRANO, 0, 255).astype(np.uint8)
    return np.ascontiguousarray(a)
def revisar():
    """recorre el diseño cada 3 cuadros y avisa de textos encimados o fuera de la zona segura, sin hacer el render"""
    global CAJAS; mal = {}
    for n in range(0, N, 3):
        t, top, hx, cre, z, wh, sg = estado(n); CAJAS = []; GRUPO[0] = 0; r = skia.PictureRecorder(); c = r.beginRecording(skia.Rect.MakeWH(W, H)); c.save(); camara(c, z, 0, 1); B(c, t, hx, top, n, cre)
        m = cv2.imread(str(PROY / f"mascara/{int(src(n)) + 1:04d}.png"), 0); M(c, t, hx, top, n, cre, m); c.restore(); FR(c, t, hx, top, n, cre); K = CAJAS; CAJAS = None
        if wh > .5: continue
        for i, a in enumerate(K):
            if a[3] < 185 or a[5] > 1500 or a[2] < 30 or a[4] > 1050: mal.setdefault(("FUERA DE ZONA", a[1], ""), []).append(t)
            for b in K[i + 1:]:
                if a[0] != b[0]:
                    ix, iy = min(a[4], b[4]) - max(a[2], b[2]), min(a[5], b[5]) - max(a[3], b[3])
                    if ix > 0 and iy > -6: mal.setdefault(("ENCIMADOS", a[1], b[1]), []).append(t)
    for (q, a, b), ts in mal.items(): print(f"  {q}: «{a}»" + (f" con «{b}»" if b else "") + f" de {ts[0]:.2f} a {ts[-1]:.2f}s")
    k = [0, *sorted(x for a, b, *_ in TOMAS for x in (a, b)), DUR]; solo = [(a, b) for a, b in zip(k[::2], k[1::2]) if b - a > 7]; p = sum(b - a for a, b, *_ in TOMAS) / DUR; rep = {x[2] for x in TOMAS if sum(y[2] == x[2] for y in TOMAS) > 1}
    print(f"Persona a cuadro {100 - p * 100:.0f} % del video." + (f" AVISO: mucho tiempo seguido sin video real: {', '.join(f'{a:.1f}-{b:.1f}s' for a, b in solo)}" if solo else "") + (f" AVISO: tomas repetidas: {', '.join(sorted(rep))}" if rep else ""))
    for x, y in ((s - .01, s + .01) for s in SEG[1:]):
        if not any(abs(a - y) < .12 for a, *_ in CAM) and not (en_toma(x) and en_toma(y)): print(f"  AVISO: el corte del segundo {y:.2f} se va a notar: tápalo con una toma o cambia el encuadre ahí")
    print("Revisión de textos:", f"{len(mal)} por corregir" if mal else "limpia"); return mal
def zona(a):
    b = a.copy(); cv2.line(b, (0, 200), (W, 200), (0, 0, 255), 4); cv2.line(b, (0, 1500), (W, 1500), (0, 0, 255), 4); return b
def tramo(a, b, o):
    p = subprocess.Popen([ff(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-g", str(FPS), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(o)], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait() and sys.exit("falló ffmpeg")
if __name__ == "__main__":
    modo = sys.argv[2]
    if modo == "muestra":
        ims = [cv2.resize(zona(frame(min(N - 1, int(float(x) * FPS)))), (270, 480), interpolation=cv2.INTER_AREA) for x in sys.argv[4:]]
        while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])); print(sys.argv[3])
    elif modo == "revisar": sys.exit(1 if revisar() else 0)
    elif modo == "tramo": tramo(int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    else:
        if revisar() and "--asi" not in sys.argv: sys.exit("Corrige los textos antes del render (o agrega --asi si son intencionales).")
        k = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else max(2, min(6, (os.cpu_count() or 4) // 2)); (PROY / "tramos").mkdir(exist_ok=True); e = [round(N * i / k) for i in range(k + 1)]
        ps = [subprocess.Popen([sys.executable, __file__, str(PROY), "tramo", str(a), str(b), str(PROY / f"tramos/{i}.mp4")]) for i, (a, b) in enumerate(zip(e, e[1:]))]
        if any([p.wait() for p in ps]): sys.exit("Un tramo falló; revisa el error de arriba")
        (PROY / "tramos/lista.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(k))); run([ff(), "-v", "error", "-y", "-f", "concat", "-i", PROY / "tramos/lista.txt", "-c", "copy", PROY / "video.mp4"]); I = info(PROY / "video.mp4"); print(f"video.mp4 {I['dur']:.2f}s (debe ser {DUR:.2f}s)")
