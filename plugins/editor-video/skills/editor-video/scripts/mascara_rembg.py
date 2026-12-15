"""Recorte de persona para Windows/Linux (o Mac sin Xcode). Lo llama preparar.py."""
import sys, cv2
from pathlib import Path
from rembg import new_session, remove
a, b = map(Path, sys.argv[1:3]); s = new_session("u2net_human_seg")
for f in sorted(a.glob("*.png")): cv2.imwrite(str(b / f.name), remove(cv2.imread(str(f)), session=s, only_mask=True))
