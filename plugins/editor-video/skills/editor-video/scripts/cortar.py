# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""Corta según plan_corte.json, exacto al cuadro.   uv run cortar.py carpeta_proyecto [--formato vertical|horizontal|cuadrado|original]
plan: {"fuente":..., "fps":30, "recorte":[w,h,x,y] (opcional, en pixeles de la fuente), "segmentos":[{"a":s,"b":s}, ...]}
Escribe corte.mov, voz.wav (con las colas de palabra encimadas en el siguiente corte) y corte.json. Avisa si un corte cae sobre voz."""
import sys, wave
import numpy as np
from comun import *
P = Path(sys.argv[1]); J = leer(P / "plan_corte.json"); fps = J.get("fps", 30); src = J["fuente"]; I = info(src)
fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else J.get("formato", "vertical")
W, H = {"vertical": (1080, 1920), "horizontal": (1920, 1080), "cuadrado": (1080, 1080), "original": (I["w"] // 2 * 2, I["h"] // 2 * 2)}[fm]
F = [(round(s["a"] * fps), round(s["b"] * fps)) for s in J["segmentos"]]; assert F and all(b > a for a, b in F), "segmentos vacíos o invertidos"
rc = "crop={}:{}:{}:{},".format(*J["recorte"]) if J.get("recorte") else ""
esc = f"{rc}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
n = len(F); fc = f"[0:v]fps={fps},{esc},split={n}" + "".join(f"[s{i}]" for i in range(n)) + ";"; t = 0; S = []
for i, (a, b) in enumerate(F): fc += f"[s{i}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}];"; S.append([a / fps, b / fps, t]); t += (b - a) / fps
fc += "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]"
w = wave.open(str(wav(src, P / "a48.wav", 48000))); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); sr = 48000; o = np.zeros(int(t * sr) + sr, np.float32)
COLA = .15
for k, (a, b, t0) in enumerate(S):
    sig = S[k + 1][0] if k + 1 < n and S[k + 1][0] >= b else 1e9      # no invadir lo que ya empieza después en la fuente
    cola = min(COLA, max(.02, sig - b)) if sig - b > .001 else .02
    s = x[int(a * sr):int((b + cola) * sr)].copy(); e = min(480, len(s)); s[:e] *= np.linspace(0, 1, e); c = min(len(s), int(cola * sr)); s[-c:] *= np.linspace(1, 0, c) ** 1.3
    i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s
o = o[:int(t * sr)]; v = wave.open(str(P / "voz.wav"), "wb"); v.setnchannels(1); v.setsampwidth(2); v.setframerate(sr); v.writeframes(np.clip(o, -32768, 32767).astype(np.int16).tobytes()); v.close()
(P / "filtro.txt").write_text(fc)
run([ff(), "-v", "error", "-y", "-i", src, "-i", P / "voz.wav", "-/filter_complex", P / "filtro.txt", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", P / "corte.mov"])
guardar(P / "corte.json", {"fuente": src, "fps": fps, "w": W, "h": H, "dur": round(t, 4), "cuadros": sum(b - a for a, b in F), "segs": S})
db = lambda u: 20 * np.log10(np.sqrt(np.mean((x[int(max(0, u) * sr):int(max(0, u) * sr) + 1920] / 32768) ** 2)) + 1e-9) if u * sr + 1920 < len(x) else -90
mal = [(i, "inicio", round(a, 2)) for i, (a, b, _) in enumerate(S) if db(a) > -38] + [(i, "final", round(b, 2)) for i, (a, b, _) in enumerate(S) if db(b) > -38]
print(f"corte.mov: {n} segmentos, {t:.2f}s, {W}x{H}. Cortes en:", [round(s[2], 2) for s in S])
if mal: print("OJO: estos bordes caen sobre sonido fuerte, puede haber una palabra mordida (segmento, borde, segundo de la fuente):", mal)
