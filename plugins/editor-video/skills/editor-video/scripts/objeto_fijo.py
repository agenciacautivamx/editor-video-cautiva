# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Recorta un objeto que no se mueve (micrófono, lámpara) para que viaje con la persona y los textos pasen detrás de él.
  uv run objeto_fijo.py PROY "x,y x,y x,y ..." [--oscuro 80]   polígono holgado alrededor del objeto, en pixeles de 1080x1920
Crea PROY/fijo.png (motor.py lo usa solo) y PROY/fijo_prueba.jpg para revisarlo."""
import sys; from pathlib import Path
import cv2, numpy as np
P = Path(sys.argv[1]); pol = np.array([[int(v) for v in p.split(",")] for p in sys.argv[2].split()], np.int32); tope = int(sys.argv[sys.argv.index("--oscuro") + 1]) if "--oscuro" in sys.argv else 80
F = sorted((P / "orig").glob("*.png")); med = np.median([cv2.imread(str(F[i])) for i in np.linspace(0, len(F) - 1, 41).astype(int)], 0).astype(np.uint8)
z = np.zeros(med.shape[:2], np.uint8); cv2.fillPoly(z, [pol], 255); k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
m = ((med.max(2) < tope) & (z > 0)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, k(15)), cv2.MORPH_OPEN, k(7))
n, lb, e, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1 + int(np.argmax(e[1:, 4]))).astype(np.uint8) if n > 1 else m
c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0; cv2.drawContours(m, c, -1, 1, -1)
m = np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5) - .25) * 2, 0, 1); cv2.imwrite(str(P / "fijo.png"), (m * 255).astype(np.uint8))
cv2.imwrite(str(P / "fijo_prueba.jpg"), np.hstack([med, (med * m[..., None] + np.array([225, 240, 243]) * (1 - m[..., None])).astype(np.uint8)])); print("fijo.png listo,", int(m.sum()), "px")
