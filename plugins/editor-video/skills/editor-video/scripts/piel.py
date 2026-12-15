# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Corrige el tono de piel de tomas IA para que coincida con el original.
Uso: piel.py <dir_ai> <dir_orig> <dir_mask> <dir_out> [fuerza]
Calcula media/desv. Lab de la piel (máscara persona ∩ tono piel) en IA y original,
aplica transferencia Reinhard solo dentro de la persona (máscara suavizada)."""
import sys, os, glob
import numpy as np, cv2

ai_d, or_d, m_d, out_d = sys.argv[1:5]
k = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
os.makedirs(out_d, exist_ok=True)
files = sorted(glob.glob(os.path.join(ai_d, "*.png")))

def skin(lab, bgr, mask):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    sk = (mask > 128) & ((h < 25) | (h > 170)) & (s > 40) & (s < 200) & (v > 70)
    # la ropa muy saturada ya queda fuera; aquí se excluye la mesa (parte baja)
    sk[int(sk.shape[0] * .78):] = False
    return lab[sk]

def stats(dir_, use_mask_from_ai):
    acc = []
    for f in files[::6]:
        n = os.path.basename(f)
        bgr = cv2.imread(os.path.join(dir_, n))
        m = cv2.imread(os.path.join(m_d, n), 0)
        if m.shape != bgr.shape[:2]:
            m = cv2.resize(m, (bgr.shape[1], bgr.shape[0]))
        lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
        acc.append(skin(lab, bgr, m))
    a = np.concatenate(acc)
    return a.mean(0), a.std(0)

mo, so = stats(or_d, True)
ma, sa = stats(ai_d, True)
# objetivo: croma del original pero un poco más cálido/limpio (el original tiene spill azul)
tgt_m = mo.copy(); tgt_m[0] = ma[0]          # conservar luminosidad de la IA
tgt_m[2] = mo[2] - 2.5                       # b*: un poco más neutro que el original
tgt_s = so.copy(); tgt_s[0] = sa[0]
print("orig", mo.round(1), "ia", ma.round(1), "tgt", tgt_m.round(1))

for f in files:
    n = os.path.basename(f)
    bgr = cv2.imread(f)
    m = cv2.imread(os.path.join(m_d, n), 0)
    if m.shape != bgr.shape[:2]:
        m = cv2.resize(m, (bgr.shape[1], bgr.shape[0]))
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (0, 0), 6).astype(np.float32) / 255
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    cor = lab.copy()
    r = np.array([0.82, 0.78], np.float32)  # bajar saturación de piel
    cor[..., 1:] = (lab[..., 1:] - ma[1:]) * r + tgt_m[1:]
    # sólo afectar tonos de piel/cálidos fuertemente; el resto (rojo del top, negro) poco
    d2 = ((lab[..., 1] - ma[1]) / (2.2 * sa[1] + 2)) ** 2 + ((lab[..., 2] - ma[2]) / (2.2 * sa[2] + 2)) ** 2
    sk = np.exp(-0.5 * d2)
    w = (m * sk * k)[..., None]
    outl = lab * (1 - w) + cor * w
    out = cv2.cvtColor(np.clip(outl, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    cv2.imwrite(os.path.join(out_d, n), out)
