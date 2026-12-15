# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Deja listo el corte para animar.   uv run preparar.py carpeta_proyecto [--luz original|calida|teal|grafito|rosa] [--sin-persona] [--solo-recorte] [--solo-color]
Crea cuadros/ (fondo), persona/ (persona con color corregido), mascara/ y pista.json (posición de la cabeza en cada cuadro).
--luz calida: convierte un set azul en ámbar sin tocar piel ni ropa. --luz teal, grafito o rosa: set azul a verde azulado, gris neutro de cine o rosa, con halo detrás."""
import sys
from concurrent.futures import ThreadPoolExecutor as Pool
import numpy as np, cv2
from comun import *
P = Path(sys.argv[1]); C = leer(P / "corte.json"); N = C["cuadros"]; luz = sys.argv[sys.argv.index("--luz") + 1] if "--luz" in sys.argv else "original"
SOLO = "--solo-recorte" in sys.argv           # repite nada más el recorte; no vuelve a sacar cuadros ni color
def base():
    for d in ("orig", "cuadros", "persona", "mascara"):
        (P / d).mkdir(exist_ok=True)
    run([ff(), "-v", "error", "-y", "-i", P / "corte.mov", "-vf", "format=rgb24", "-start_number", "1", P / "orig/%04d.png"])
    def lut(fn, nom):
        r = np.arange(33) / 32; s = ["LUT_3D_SIZE 33"] + ["%.5f %.5f %.5f" % fn(a, b, c) for c in r for b in r for a in r]; (P / nom).write_text("\n".join(s))
    def ss(x, a, b): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
    def calido(r, g, b):
        w = ss(b - max(r * 1.02, g), 0, .10); l = min(1, (.5 * b + .5 * max(r, g)) * .95) ** 1.25; b2 = g + (b - g) * .25 if b > g and r >= b * .6 else b
        k = ss(b - g, .02, .12); b = b * (1 - k) + b2 * k if w < 1 else b; return r * (1 - w) + min(1, l * 1.12) * w, g * (1 - w) + l * .62 * w, b * (1 - w) + l * .27 * w
    def piel(r, g, b):                                             # quita el derrame azul de la orilla de la persona
        w = ss(b - max(r, g), -.01, .08); l = .2126 * r + .7152 * g + .0722 * b; return r * (1 - w) + l * 1.06 * w, g * (1 - w) + l * .98 * w, b * (1 - w) + l * .88 * w
    if luz == "calida":
        lut(calido, "fondo.cube"); lut(piel, "persona.cube")
        for d, c in (("cuadros", "fondo"), ("persona", "persona")): run([ff(), "-v", "error", "-y", "-i", "orig/%04d.png", "-vf", f"lut3d={c}.cube", "-q:v", "2", f"{d}/%04d.jpg"], cwd=P)
    else:
        for d in ("cuadros", "persona"): run([ff(), "-v", "error", "-y", "-i", "orig/%04d.png", "-q:v", "2", f"{d}/%04d.jpg"], cwd=P)
TONOS = {"teal": ([.80, .72, .10], [.50, .55, .45]), "grafito": ([.47, .42, .39], [.40, .39, .40]), "rosa": ([.52, .17, .80], [.60, .46, .86])}      # color de la pared y del halo (B, G, R)
def teal():
    """separa el set por su tono azul (no por recorte: así la orilla no tiembla), lo vuelve verde azulado y le pone un halo detrás de la persona"""
    h, w = C["h"], C["w"]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.sqrt(((xx / w - .48) / .52) ** 2 + ((yy / h - .375) / .323) ** 2); halo = np.exp(-d * d * 1.5)[..., None]; cae = np.clip(1.08 - .62 * np.clip(d - .35, 0, 2), .10, 1)[..., None]
    S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    def uno(p):
        q = cv2.imread(str(p)).astype(np.float32) / 255; b, g, r = cv2.split(q); k = S(b - np.maximum(r * 1.02, g), 0, .12)[..., None]; l = .16 + .95 * np.clip(.62 * b + .38 * np.maximum(r, g), 0, 1)[..., None]
        f = l ** 1.15 * np.array(TONOS[luz][0], np.float32) * (.22 + 1.05 * halo) + halo ** 2.2 * l * np.array(TONOS[luz][1], np.float32); q[..., 0] = np.minimum(b, np.maximum(g * 1.15, r * .9))
        o = q * np.clip(.55 + .5 * cae, 0, 1.03) * (1 - k) + f * cae ** .6 * k; cv2.imwrite(str(P / "cuadros" / (p.stem + ".jpg")), (np.clip(o, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
    with Pool(8) as x: list(x.map(uno, sorted((P / "orig").glob("*.png"))))
if not SOLO and "--solo-color" not in sys.argv: base()
if luz in TONOS and not SOLO: teal()
if "--solo-color" in sys.argv: sys.exit()
N = min(N, len(list((P / "orig").glob("*.png")))); C["cuadros"] = N; C["dur"] = N / C["fps"]; guardar(P / "corte.json", C); print(N, "cuadros, luz", luz, flush=True)
if "--sin-persona" in sys.argv: 
    cv2.imwrite(str(P / "mascara/0001.png"), np.zeros((C["h"], C["w"]), np.uint8)); z = (P / "mascara/0001.png").read_bytes()
    for i in range(2, N + 1): (P / f"mascara/{i:04d}.png").write_bytes(z)
    guardar(P / "pista.json", [[C["h"] * .15, C["w"] / 2]] * N); print("Sin recorte de persona: los textos irán al frente."); sys.exit()
m = BASE / "bin/mask"
if MAC and m.exists(): run([m, P / "orig", P / "mascara", "person"])
else:
    print("Usando rembg (más lento)", flush=True)
    run(["uv", "run", "-q", "--with", "rembg[cpu]", "--with", "opencv-python-headless", "python", SKILL / "scripts/mascara_rembg.py", P / "orig", P / "mascara"])
W, H = C["w"], C["h"]
def estabilizar():
    """Quita el temblor del recorte. 1) saca lo que no se mueve nunca (silla, pared) comparando con el set vacío;
    2) promedia cada máscara con sus vecinas siguiendo el movimiento; 3) ajusta la orilla a la imagen real."""
    w, h = W // 2 // 8 * 8, H // 2 // 8 * 8; st = [round(s[2] * C["fps"]) for s in C["segs"]] + [N]; chico = lambda p, f: cv2.resize(cv2.imread(str(p), f), (w, h), interpolation=cv2.INTER_AREA)
    with Pool(8) as p: I_ = list(p.map(lambda i: chico(P / f"orig/{i:04d}.png", 1), range(1, N + 1))); A_ = np.array(list(p.map(lambda i: chico(P / f"mascara/{i:04d}.png", 0), range(1, N + 1))))
    mu = np.linspace(0, N - 1, min(N, 121)).astype(int); pl = np.zeros((h, w, 3), np.uint8); hay = np.zeros((h, w), bool); J = np.array([I_[i] for i in mu]); B_ = A_[mu]
    for y in range(h):                                         # set vacío: mediana de los cuadros donde ahí no había nadie
        q = B_[:, y] < 60; ok = q.sum(0) >= 8; f = np.where(q[..., None], J[:, y].astype(np.float32), np.nan)
        if ok.any(): pl[y, ok] = np.nanmedian(f[:, ok], 0); hay[y] = ok
    cv2.imwrite(str(P / "set_vacio.png"), np.where(hay[..., None], pl, (0, 0, 255)).astype(np.uint8))
    neutro = (hay & (np.ptp(pl.astype(np.int16), 2) < 30) & (pl.max(2) > 34) & (pl.max(2) < 150)).astype(np.uint8); silla = cv2.dilate(cv2.morphologyEx(neutro, cv2.MORPH_OPEN, np.ones((21, 21), np.uint8)), np.ones((31, 31), np.uint8)) > 0
    PL = []                                                    # el set recorrido unos pixeles: la silla gira con la persona
    for dx in (-15, -10, -6, -3, 3, 6, 10, 15):
        for dy in (-4, 0, 4): M = np.float32([[1, 0, dx], [0, 1, dy]]); PL.append((cv2.warpAffine(pl * hay[..., None], M, (w, h)).astype(np.int16), cv2.warpAffine(hay.astype(np.uint8), M, (w, h)) > 0))
    az = pl[hay].astype(np.int16); set_azul = np.median(az[:, 0] - np.maximum(az[:, 1], az[:, 2])) > 15
    def limpiar(i):
        I = cv2.GaussianBlur(I_[i], (0, 0), 1.2).astype(np.int16); m = A_[i].astype(np.float32) / 255
        f = hay & (cv2.GaussianBlur(np.abs(I - pl).max(2).astype(np.float32), (0, 0), 2.5) < 9); D = np.full((h, w), 999, np.float32)
        for p_, q_ in PL: d = cv2.blur(np.abs(I - p_).max(2).astype(np.float32), (7, 7)); d[~q_] = 999; D = np.minimum(D, d)
        f |= silla & (D < 16)
        if set_azul: f |= (I[..., 0] - np.maximum(I[..., 1], I[..., 2]) > 22) & (cv2.erode((m > .5).astype(np.uint8), cv2.getStructuringElement(2, (31, 31))) == 0)     # lo azul de la orilla es set, no persona
        f = cv2.morphologyEx(f.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); m *= 1 - cv2.GaussianBlur(f.astype(np.float32), (0, 0), 1.5)
        b = cv2.morphologyEx((m > .4).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(2, (9, 9))); k, lb, e, _ = cv2.connectedComponentsWithStats(b, connectivity=4)
        if k > 1: g = 1 + int(np.argmax(e[1:, 4])); z = np.isin(lb, [q for q in range(1, k) if q == g or e[q, 4] > .02 * e[g, 4]]); m *= cv2.GaussianBlur(cv2.dilate(z.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 1)
        return m
    with Pool(8) as p: S_ = list(p.map(limpiar, range(N)))
    G = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in I_]; xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); R_ = 3
    def uno(i):
        s0 = max(a for a in st[:-1] if a <= i); s1 = min(b for b in st[1:] if b > i); f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); V, Z = [S_[i]], [np.full((h, w), 1.2, np.float32)]
        for k in range(max(s0, i - R_), min(s1, i + R_ + 1)):
            if k == i: continue
            o = f.calc(G[i], G[k], None); mx, my = xx + o[..., 0], yy + o[..., 1]; V.append(cv2.remap(S_[k], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
            e = np.abs(cv2.remap(G[k], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) - G[i]); Z.append(np.exp(-cv2.GaussianBlur(e, (0, 0), 2) / 8) * (1 - .15 * abs(k - i)))
        V, Z = np.array(V), np.array(Z); o = np.argsort(V, 0); V, Z = np.take_along_axis(V, o, 0), np.take_along_axis(Z, o, 0); c = np.cumsum(Z, 0) / Z.sum(0); j = (c >= .5).argmax(0)[None]; md = np.take_along_axis(V, j, 0)[0]
        g = I_[i].astype(np.float32).mean(2) / 255; r = (9, 9); bl = lambda z: cv2.blur(z, r); mg, mp = bl(g), bl(md); a = (bl(g * md) - mg * mp) / (bl(g * g) - mg * mg + 1e-3); out = bl(a) * g + bl(mp - a * mg)
        borde = cv2.GaussianBlur(((md > .05) & (md < .95)).astype(np.float32), (0, 0), 2) > .02; md = np.where(borde, .5 * md + .5 * out, md); md = np.clip((md - .12) / .76, 0, 1)
        cv2.imwrite(str(P / f"mascara/{i + 1:04d}.png"), (cv2.resize(md, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    with Pool(8) as p: list(p.map(uno, range(N)))
def temblor():
    """cuánto cambia el recorte donde la imagen NO cambia (px por cuadro)"""
    r = []
    for i in np.linspace(1, N - 2, 40).astype(int):
        a, b = (cv2.imread(str(P / f"mascara/{k:04d}.png"), 0).astype(np.float32) / 255 for k in (i, i + 1)); f, g = (cv2.imread(str(P / f"orig/{k:04d}.png"), 0).astype(np.float32) for k in (i, i + 1)); r.append((np.abs(a - b) * (cv2.GaussianBlur(np.abs(f - g), (0, 0), 4) < 2.5)).sum())
    return float(np.median(r)), float(np.percentile(r, 95))
print("temblor antes (mediana, p95): %.0f %.0f" % temblor(), flush=True); estabilizar(); print("temblor después: %.0f %.0f" % temblor(), flush=True)
def f(i):
    a = cv2.imread(str(P / f"mascara/{i:04d}.png"), 0); r = np.where((a > 128).sum(1) > W * .028)[0]
    if not len(r): return np.nan, np.nan
    t = int(r[0]); return t, float(np.median(np.where(a[t:t + int(H * .12)] > 128)[1]))
with Pool(8) as p: A = np.array(list(p.map(f, range(1, N + 1))), float)
for c in (0, 1):
    v = A[:, c]; ok = ~np.isnan(v)
    if not ok.any(): A[:, 0] = H * .25; A[:, 1] = W / 2; print("No se encontró a nadie en cuadro"); break
    A[:, c] = np.interp(np.arange(N), np.where(ok)[0], v[ok])
def suave(v, s): r = int(s * 3); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); return np.convolve(np.pad(v, r, "edge"), k / k.sum(), "valid")
st = [round(s[2] * C["fps"]) for s in C["segs"]] + [N]; A = np.hstack([A, A])
for a, b in zip(st, st[1:]):                                   # dentro de cada toma, nunca a través del corte. Columnas 0-1: lentas, para texto; 2-3: rápidas, para lo que va pegado al rostro
    for c in range(4): A[a:b, c] = suave(A[a:b, c], 16 if c < 2 else 4)
guardar(P / "pista.json", A.round(2).tolist()); print("cabeza: arriba en y", A[:, 0].min().round(), "-", A[:, 0].max().round(), "| centro x", A[:, 1].mean().round())
