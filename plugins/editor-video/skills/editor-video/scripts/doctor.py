# /// script
# requires-python = ">=3.10"
# ///
"""Revisa qué hay instalado y conectado.  uv run doctor.py [--instalar] [--json]
--instalar: descarga ffmpeg/ffprobe (solo Mac) a ~/.editor-video/bin y compila el recortador de personas. Pide permiso antes de usarlo."""
import sys, json, glob, zipfile, io, platform, shutil, subprocess, urllib.request
from comun import *

def instalar():
    b = BASE / "bin"; b.mkdir(parents=True, exist_ok=True)
    if not (bin_("ffmpeg") and bin_("ffprobe")):
        if not MAC: print("Instala ffmpeg con:  winget install Gyan.FFmpeg   (Windows)  o  apt install ffmpeg  (Linux)")
        else:
            arq = "arm64" if platform.machine() == "arm64" else "amd64"
            for n in ("ffmpeg", "ffprobe"):
                u = f"https://ffmpeg.martin-riedl.de/redirect/latest/macos/{arq}/release/{n}.zip"; print("Descargando", u)
                q = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(q, timeout=300).read())); (b / n).write_bytes(z.read(n)); (b / n).chmod(0o755)
    if MAC and not (b / "mask").exists():
        if shutil.which("swiftc"): run(["swiftc", "-O", SKILL / "scripts/mask.swift", "-o", b / "mask"]); print("Recortador de personas compilado")
        else: print("Falta swiftc: corre  xcode-select --install  (mientras tanto se usa rembg)")

def app(n):
    if MAC: r = sorted(glob.glob(f"/Applications/{n} 20*"))
    elif WIN: r = sorted(glob.glob(f"C:/Program Files/Adobe/{n} 20*"))
    else: r = []
    return r[-1] if r else None

if "--instalar" in sys.argv: instalar()
c = leer(BASE / "config.json", {})
R = {"programas": {"uv": shutil.which("uv"), "ffmpeg": bin_("ffmpeg"), "ffprobe": bin_("ffprobe"),
                   "recortador (Apple Vision)": str(BASE / "bin/mask") if (BASE / "bin/mask").exists() else None,
                   "After Effects": app("Adobe After Effects"), "Premiere Pro": app("Adobe Premiere Pro"),
                   "modelo de transcripción": next(iter(glob.glob(str(BASE / "modelos/models--*"))), None)},
     "claves": {k: bool(clave(k)) for k in ("ELEVENLABS_API_KEY", "GEMINI_API_KEY", "PEXELS_API_KEY")},
     "conexiones elegidas": c.get("conexiones"), "marca": config()["marca"]["nombre"],
     "disco libre GB": round(shutil.disk_usage(Path.home()).free / 1e9)}
if "--json" in sys.argv: print(json.dumps(R, ensure_ascii=False, indent=1)); sys.exit()
print("PROGRAMAS")
for k, v in R["programas"].items(): print(f"  {'OK   ' if v else 'FALTA'} {k}")
print("CLAVES (no se muestran)")
for k, v in R["claves"].items(): print(f"  {'OK   ' if v else '--   '} {k}")
print("CONEXIONES ELEGIDAS:", json.dumps(R["conexiones elegidas"], ensure_ascii=False) if R["conexiones elegidas"] else "aún no se ha preguntado")
print("MARCA:", R["marca"], "| DISCO LIBRE:", R["disco libre GB"], "GB")
