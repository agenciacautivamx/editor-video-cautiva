# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Deja listo el corte para animar.   uv run preparar.py carpeta_proyecto [--luz original|calida] [--sin-persona]
Crea cuadros/ (fondo), persona/ (persona con color corregido), mascara/ y pista.json (posición de la cabeza en cada cuadro).
--luz calida: convierte un set azul en ámbar sin tocar piel ni ropa."""
import sys
from concurrent.futures import ThreadPoolExecutor as Pool
import numpy as np, cv2
from comun import *
P = Path(sys.argv[1]); C = leer(P / "corte.json"); N = C["cuadros"]; luz = sys.argv[sys.argv.index("--luz") + 1] if "--luz" in sys.argv else "original"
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
W = C["w"]; suma = None
def f(i):
    a = cv2.imread(str(P / f"mascara/{i:04d}.png"), 0); r = np.where((a > 128).sum(1) > W * .028)[0]
    if not len(r): return np.nan, np.nan
    t = int(r[0]); return t, float(np.median(np.where(a[t:t + int(C["h"] * .12)] > 128)[1]))
with Pool(8) as p: A = np.array(list(p.map(f, range(1, N + 1))), float)
for c in (0, 1):
    v = A[:, c]; ok = ~np.isnan(v)
    if not ok.any(): A[:, 0] = C["h"] * .25; A[:, 1] = W / 2; print("No se encontró a nadie en cuadro"); break
    A[:, c] = np.interp(np.arange(N), np.where(ok)[0], v[ok])
st = [round(s[2] * C["fps"]) for s in C["segs"]] + [N]
for a, b in zip(st, st[1:]):                                   # suaviza dentro de cada corte, nunca a través de él
    for c in (0, 1):
        if b - a > 2: k = np.hanning(13); k /= k.sum(); A[a:b, c] = np.convolve(np.pad(A[a:b, c], 6, "edge"), k, "valid")
guardar(P / "pista.json", A.round(1).tolist()); print("cabeza: arriba en y", A[:, 0].min().round(), "-", A[:, 0].max().round(), "| centro x", A[:, 1].mean().round())
