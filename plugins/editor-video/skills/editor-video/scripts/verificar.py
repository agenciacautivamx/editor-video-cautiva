# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "faster-whisper", "av<16"]
# ///
"""Control de calidad.   uv run verificar.py video.mp4 carpeta_salida [--solo-tecnico] [--pista "..."]
Revisa formato, volumen, palabras repetidas (escuchando por trozos) y hace hojas con la zona segura dibujada."""
import sys, re
from comun import *
v = sys.argv[1]; P = Path(sys.argv[2]); P.mkdir(parents=True, exist_ok=True); I = info(v); mal = []
r = subprocess.run([ff(), "-hide_banner", "-nostats", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
L = re.search(r"I:\s+(-?[\d.]+) LUFS", r); pk = re.search(r"Peak:\s+(-?[\d.]+) dBFS", r); L = float(L[1]) if L else None; pk = float(pk[1]) if pk else None
print(f"FORMATO {I['w']}x{I['h']} {I['fps']:.2f} fps {I['dur']:.2f}s {I['codec']} | VOLUMEN {L} LUFS, pico {pk} dBFS")
if L is not None and not -17.5 <= L <= -13: mal.append(f"volumen {L} LUFS (meta: -16 a -14)")
if pk is not None and pk > -1: mal.append(f"pico {pk} dBFS (meta: -1 o menos)")
if I["h"] > I["w"]:
    sx = 180 / 1080; g = f"drawbox=x=0:y=0:w=iw:h={200*sx:.0f}:color=red@0.25:t=fill,drawbox=x=0:y={1500*sx:.0f}:w=iw:h=ih:color=red@0.25:t=fill"
    run([ff(), "-v", "error", "-y", "-i", v, "-vf", f"fps=1.25,scale=180:320,{g},tile=10x5:padding=2", P / "qa_%02d.png"]); print("Hojas con zona segura (rojo = ahí no va nada importante):", P / "qa_01.png")
else: run([ff(), "-v", "error", "-y", "-i", v, "-vf", "fps=1.25,scale=320:-2,tile=6x6:padding=2", P / "qa_%02d.png"])
if "--solo-tecnico" not in sys.argv:
    from transcribir import audio, modelo, trozos, palabras, repetidas, retoma
    o = Path(v).parent / "voz.wav"; igual = o.exists() and -.12 < I["dur"] - (float(run([ff("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", o]).stdout)) < 3
    print("Escuchando", "la pista de voz limpia (misma duración que el video)" if igual else "el audio del video")   # la música tapa las pausas y confunde
    T = trozos(audio(o if igual else v, P / "qa.wav"), modelo(), None, .22, pista=sys.argv[sys.argv.index("--pista") + 1] if "--pista" in sys.argv else None, tope=8)
    print("TEXTO FINAL:"); [print(f"  {t['a']:6.2f} {t['texto']}") for t in T]
    n = sum(len(palabras(t["texto"])) for t in T)
    if n < I["dur"] * .8: mal.append(f"solo se entendieron {n} palabras en {I['dur']:.0f}s: la revisión de repeticiones NO es confiable; repítela sobre voz.wav o corte.mov")
    W = [(p, t["a"]) for t in T for p in palabras(t["texto"])]
    for i, _, s in repetidas([w for w, _ in W]): mal.append(f"posible repetición «{s}» cerca de {W[i][1]:.1f}s")
    for a, b in zip(T, T[1:]):
        if retoma(palabras(a["texto"]), palabras(b["texto"])): mal.append(f"posible arranque doble en {a['a']:.1f}s: «{a['texto']}» / «{b['texto']}»")
print("\nRESULTADO:", "sin problemas detectados (falta mirar las hojas)" if not mal else ""); [print("  REVISAR:", m) for m in dict.fromkeys(mal)]
