"""Utilidades compartidas: rutas, ffmpeg, configuración y claves. Sin dependencias externas."""
import json, os, shutil, subprocess, sys, platform
from pathlib import Path
from fractions import Fraction

BASE = Path(os.environ.get("EDITOR_VIDEO_HOME", Path.home() / ".editor-video"))
SKILL = Path(__file__).resolve().parent.parent
MAC, WIN = platform.system() == "Darwin", platform.system() == "Windows"
EXE = ".exe" if WIN else ""

def bin_(n):
    for p in (BASE / "bin" / (n + EXE), Path.home() / "video-tools/bin" / (n + EXE)):
        if p.exists(): return str(p)
    return shutil.which(n)
def ff(n="ffmpeg"):
    p = bin_(n)
    if not p: sys.exit(f"Falta {n}. Corre: uv run doctor.py --instalar")
    return p
def run(a, **k):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
    if r.returncode: sys.exit(f"Falló {Path(str(a[0])).name}:\n{r.stderr[-1500:]}")
    return r
def leer(p, d=None):
    p = Path(p); return json.loads(p.read_text("utf-8")) if p.exists() else d
def guardar(p, o): Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1), "utf-8")

MARCA = {"nombre": "Cautiva", "acento": "#FFEF00", "claro": "#FFFAF0", "oscuro": "#12100C", "crema": "#F3EFE4",
         "logo": str(SKILL / "assets/marca-cautiva"), "fuentes": {}}
def config():
    c = leer(BASE / "config.json", {}); c["marca"] = {**MARCA, **c.get("marca", {})}; return c
def clave(nombre):
    """Lee una clave sin mostrarla nunca. Orden: entorno, ~/.editor-video/.env, ~/.config/fabrica-virales/.env"""
    if os.environ.get(nombre): return os.environ[nombre]
    for p in (BASE / ".env", Path.home() / ".config/fabrica-virales/.env"):
        if p.exists():
            for l in p.read_text("utf-8").splitlines():
                if l.strip().startswith(nombre + "="):
                    v = l.split("=", 1)[1].strip().strip("\"'")
                    if v: return v
def info(v):
    d = json.loads(run([ff("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", v]).stdout)
    s = next(x for x in d["streams"] if x["codec_type"] == "video")
    w, h = s["width"], s["height"]
    rot = next((abs(int(x["rotation"])) for x in s.get("side_data_list", []) if "rotation" in x), 0)
    if rot % 180 == 90: w, h = h, w
    return {"w": w, "h": h, "fps": float(Fraction(s["avg_frame_rate"])), "dur": float(d["format"]["duration"]),
            "audio": any(x["codec_type"] == "audio" for x in d["streams"]), "codec": s["codec_name"]}
def wav(v, out, sr=16000):
    run([ff(), "-v", "error", "-y", "-i", v, "-vn", "-ac", "1", "-ar", sr, "-c:a", "pcm_s16le", out]); return out
def norm(w):
    import re, unicodedata
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in unicodedata.normalize("NFD", w.lower().replace("ñ", "\0")) if not unicodedata.combining(c)).replace("\0", "ñ"))
