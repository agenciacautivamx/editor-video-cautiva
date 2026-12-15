# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Material real de apoyo (clientes, detrás de cámaras).
  uv run apoyos.py hoja  PROY nombre CARPETA [CARPETA...] [--por 9]   # hoja numerada para escoger + PROY/apoyos/nombre.txt
  uv run apoyos.py sacar PROY "clip=nombre:12@.45" "otro=nombre:3" ... # 4.2 s de cada video a PROY/clips/clip/ (@ = en qué parte del video)
Lee los originales sin tocarlos. Los de iPhone HDR se pasan a color normal. --por = cuántos videos ver de cada carpeta."""
import sys, os
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from comun import *
modo, P = sys.argv[1], Path(sys.argv[2]).resolve(); A = P / "apoyos"; A.mkdir(parents=True, exist_ok=True); X = sys.argv[3:]
EXT = (".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png")
def probar(f, e, *s):
    try: return subprocess.run([ff("ffprobe"), "-v", "error", *s, "-show_entries", e, "-of", "csv=p=0", str(f)], capture_output=True, text=True, timeout=180).stdout.strip()
    except subprocess.TimeoutExpired: return ""
def dur(f):
    try: return float(probar(f, "format=duration").split()[0])
    except (ValueError, IndexError): return 0
def foto(f): return cv2.imdecode(np.fromfile(str(f), np.uint8), 1)
def celda(im, txt, w=150, h=250):
    c = np.zeros((h, w, 3), np.uint8)
    if im is not None: z = min(w / im.shape[1], (h - 20) / im.shape[0]); q = cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)[:h - 20, :w]; c[20:20 + q.shape[0], :q.shape[1]] = q
    cv2.putText(c, txt, (3, 15), 0, .45, (0, 255, 255), 1); return c
def mosaico(T, cols, out):
    while len(T) % cols: T.append(np.zeros_like(T[0]))
    cv2.imencode(".jpg", np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]))[1].tofile(str(out)); print("Mira:", out)
if modo == "hoja":
    por = int(X[X.index("--por") + 1]) if "--por" in X else 9; X = X[:X.index("--por")] if "--por" in X else X; n, L = X[0], []
    for d in X[1:]:
        g = sorted(Path(r) / f for r, _, fs in os.walk(d) for f in fs if f.lower().endswith(EXT) and not f.startswith("._")); k = max(1, len(g) / por); L += [g[int(i * k)] for i in range(min(por, len(g)))]
    if not L: sys.exit("No hay videos ni fotos en esas carpetas")
    def ver(a):
        i, f = a; im = None
        if f.suffix.lower() in EXT[3:]: im = foto(f)
        else:
            try: b = subprocess.run([ff(), "-v", "error", "-ss", str(dur(f) * .5), "-i", str(f), "-frames:v", "1", "-vf", "scale=-2:400", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, timeout=180).stdout; im = cv2.imdecode(np.frombuffer(b, np.uint8), 1) if b else None
            except subprocess.TimeoutExpired: pass      # está solo en la nube y tarda: la celda queda negra
        return celda(im, str(i))
    with ThreadPoolExecutor(8) as x: T = list(x.map(ver, enumerate(L)))
    (A / f"{n}.txt").write_text("\n".join(f"{i}\t{f.resolve()}" for i, f in enumerate(L)), "utf-8"); mosaico(T, 18, A / f"{n}.jpg")
elif modo == "sacar":
    def uno(s):
        k, r = s.split("=", 1); r, q = r.rsplit("@", 1) if "@" in r else (r, ".45"); n, i = r.rsplit(":", 1); f = dict(l.split("\t", 1) for l in (A / f"{n}.txt").read_text("utf-8").splitlines())[i]; o = P / "clips" / k; shutil.rmtree(o, ignore_errors=True); o.mkdir(parents=True)
        if f.lower().endswith(EXT[3:]): im = foto(f); z = 1080 / min(im.shape[:2]); cv2.imencode(".jpg", cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_AREA))[1].tofile(str(o / "0001.jpg")); return k, "foto"
        D = dur(f); t = max(0, min(D * float(q), D - 4.2)); hdr = any(h in probar(f, "stream=color_transfer", "-select_streams", "v") for h in ("arib", "smpte2084"))
        v = ("zscale=t=linear:npl=260,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=pc,format=yuv444p," if hdr else "") + "fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos"
        r = subprocess.run([ff(), "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", f, "-t", "4.2", "-vf", v, "-q:v", "2", str(o / "%04d.jpg")], capture_output=True, text=True, errors="replace"); return k, f"{len(list(o.glob('*.jpg')))} cuadros desde {t:.1f}s de {D:.1f}s {r.stderr[-120:]}"
    with ThreadPoolExecutor(4) as x:
        for r in x.map(uno, X): print(*r)
    T = []
    for s in X:
        k = s.split("=", 1)[0]; g = sorted((P / "clips" / k).glob("*.jpg")); T += [celda(foto(g[int(q * (len(g) - 1))]) if g else None, k if not j else "") for j, q in enumerate((0, .33, .66, 1))]
    mosaico(T, 16, A / "clips.jpg")
else: sys.exit(__doc__)
