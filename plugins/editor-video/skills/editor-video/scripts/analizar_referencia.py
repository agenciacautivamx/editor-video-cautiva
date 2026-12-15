# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Mide cómo está editado un video de referencia.
uv run analizar_referencia.py ref.mp4 [carpeta_salida]
Salida: referencia.json (ritmo, cortes, paleta, golpes de audio) + hoja_XX.png (2.5 fps) + cortes_XX.png (12 fps alrededor de las zonas rápidas)."""
import sys, wave
import numpy as np, cv2
from comun import *
v = Path(sys.argv[1]); out = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE / "referencias" / v.stem.strip(); out.mkdir(parents=True, exist_ok=True)
I = info(v); cap = cv2.VideoCapture(str(v)); fps = I["fps"]; tw = 216 if I["h"] > I["w"] else 384; th = round(tw * I["h"] / I["w"] / 2) * 2
H, D, T, mini = [], [], [], []; prev = None; n = 0
while True:
    ok, f = cap.read()
    if not ok: break
    s = cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
    h = cv2.calcHist([cv2.cvtColor(s, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 4, 4], [0, 180, 0, 256, 0, 256]).ravel(); h /= h.sum()
    if prev is not None: D.append(float(np.abs(g.astype(int) - prev[0]).mean())); H.append(float(np.abs(h - prev[1]).sum() / 2))
    prev = (g.astype(int), h); mini.append(s); T.append(n / fps); n += 1
D, H = np.array(D or [0.]), np.array(H or [0.])
# corte: salto grande de imagen Y de color respecto a su vecindad
cortes = []
for i in range(len(D)):
    vec = np.r_[D[max(0, i - 6):i], D[i + 1:i + 7]]; base = np.median(vec) if len(vec) else 0
    if D[i] > 14 and D[i] > 2.5 * base + 4 and H[i] > .18 and (not cortes or T[i + 1] - cortes[-1] > .12): cortes.append(round(T[i + 1], 2))
dur = n / fps; planos = np.diff([0] + cortes + [dur])
seg = [round(float(D[int(a * fps):int((a + 1) * fps)].mean()), 1) if len(D[int(a * fps):int((a + 1) * fps)]) else 0 for a in range(int(dur))]
px = np.float32(np.concatenate([m.reshape(-1, 3)[::97] for m in mini[::max(1, n // 60)]]))
_, lb, ce = cv2.kmeans(px, 7, None, (3, 30, 1), 3, cv2.KMEANS_PP_CENTERS); pc = np.bincount(lb.ravel(), minlength=7) / len(lb)
pal = [{"hex": "#%02X%02X%02X" % tuple(int(x) for x in ce[i][::-1]), "pct": round(float(pc[i]) * 100)} for i in np.argsort(-pc)]
R = {"archivo": v.name, **I, "cortes": cortes, "cortes_por_minuto": round(len(cortes) / dur * 60, 1), "duracion_plano": {"media": round(float(planos.mean()), 2), "mediana": round(float(np.median(planos)), 2), "min": round(float(planos.min()), 2), "max": round(float(planos.max()), 2)},
     "movimiento_por_segundo": seg, "paleta": pal}
if I["audio"]:
    w = wave.open(str(wav(v, out / "a.wav"))); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    e = np.array([np.sqrt(np.mean(x[i:i + 320] ** 2)) for i in range(0, len(x) - 320, 160)]); o = np.maximum(0, np.diff(np.log(e + 1e-3))); o = np.convolve(o, np.ones(3) / 3, "same")
    pk = [i for i in range(2, len(o) - 2) if o[i] == o[i - 2:i + 3].max() and o[i] > np.percentile(o, 93)]; pt = np.array(pk) / 100
    R["golpes_audio"] = [round(float(p), 2) for p in pt]
    if cortes and len(pt): R["cortes_sobre_golpe_pct"] = round(100 * float(np.mean([np.abs(pt - c).min() < .08 for c in cortes])))
    ac = np.correlate(o - o.mean(), o - o.mean(), "full")[len(o) - 1:]; lags = np.arange(33, 86)
    if len(ac) > 90: R["bpm_aprox"] = round(6000 / int(lags[np.argmax(ac[lags])]))
guardar(out / "referencia.json", R)
def hoja(idx, nom, cols=10, filas=4):
    for k in range(0, len(idx), cols * filas):
        g = []
        for i in idx[k:k + cols * filas]:
            m = mini[i].copy(); cv2.rectangle(m, (0, 0), (74, 22), (0, 0, 0), -1); cv2.putText(m, f"{T[i]:.2f}", (4, 16), 0, .5, (0, 255, 255), 1, cv2.LINE_AA)
            if any(abs(T[i] - c) < .5 / fps for c in cortes): cv2.rectangle(m, (0, 0), (tw - 1, th - 1), (0, 0, 255), 3)
            g.append(m)
        while len(g) % cols: g.append(np.zeros_like(g[0]))
        cv2.imwrite(str(out / f"{nom}_{k // (cols * filas) + 1:02d}.png"), np.vstack([np.hstack(g[a:a + cols]) for a in range(0, len(g), cols)]))
hoja([min(n - 1, round(a * fps)) for a in np.arange(0, dur, .4)], "hoja")
act = [i for i in np.argsort(seg)[::-1][:4]]   # los 4 segundos con más movimiento
hoja([min(n - 1, round((a + k / 12) * fps)) for a in sorted(act) for k in range(12)], "cortes", 12, 4)
print(f"{v.name}: {I['w']}x{I['h']} {fps:.2f} fps {dur:.1f}s | {len(cortes)} cortes ({R['cortes_por_minuto']}/min), plano medio {R['duracion_plano']['media']}s | bpm~{R.get('bpm_aprox')} | cortes sobre golpe {R.get('cortes_sobre_golpe_pct')}%")
print("paleta:", " ".join(f"{p['hex']}({p['pct']}%)" for p in pal)); print("Mira las hojas en", out)
