# /// script
# requires-python = ">=3.10"
# ///
"""Crea una secuencia para Premiere Pro (XML de Final Cut 7) con los cortes ya hechos sobre la grabación ORIGINAL, editable.
  uv run premiere_xml.py PROY [--capa video.mp4] [--audio mezcla.wav]
Escribe secuencia.xml (Archivo > Importar en Premiere) y subtitulos.srt. Pone un marcador por frase."""
import sys
from urllib.parse import quote
from xml.sax.saxutils import escape
from comun import *
P = Path(sys.argv[1]).resolve(); C = leer(P / "corte.json"); plan = leer(P / "plan_corte.json"); W, H, f = C["w"], C["h"], C["fps"]; src = C["fuente"]; I = info(src); N = C["cuadros"]
op = lambda k: (P / sys.argv[sys.argv.index(k) + 1]).resolve() if k in sys.argv else None
ntsc = abs(I["fps"] - round(I["fps"])) > .005; R = lambda b, nt="FALSE": f"<rate><timebase>{b}</timebase><ntsc>{nt}</ntsc></rate>"; rs = R(round(I["fps"]), "TRUE" if ntsc else "FALSE"); rq = R(f)
url = lambda p: "file://localhost" + ("" if str(p).startswith("/") else "/") + quote(str(p).replace("\\", "/"), safe="/:")
vistos = set()
def archivo(i, p, d, w=None, h=None, au=2, r=None):
    if i in vistos: return f'<file id="{i}"/>'
    vistos.add(i); v = f"<video><samplecharacteristics>{r or rq}<width>{w}</width><height>{h}</height></samplecharacteristics></video>" if w else ""
    return f'<file id="{i}"><name>{escape(Path(p).name)}</name><pathurl>{escape(url(p))}</pathurl>{r or rq}<duration>{d}</duration><media>{v}{f"<audio><channelcount>{au}</channelcount></audio>" if au else ""}</media></file>'
rec = plan.get("recorte"); ew, eh = (rec[0], rec[1]) if rec else (I["w"], I["h"]); esc = max(W / ew, H / eh) * 100
cx = -((rec[2] + rec[0] / 2) - I["w"] / 2) / I["w"] * esc / 100 if rec else 0; cy = -((rec[3] + rec[1] / 2) - I["h"] / 2) / I["h"] * esc / 100 if rec else 0
mov = f"<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype><parameter><parameterid>scale</parameterid><name>Scale</name><value>{esc:.3f}</value></parameter><parameter><parameterid>center</parameterid><name>Center</name><value><horiz>{cx:.5f}</horiz><vert>{cy:.5f}</vert></value></parameter></effect></filter>"
V, A, M, srt = [], [], [], []; k = I["fps"] / f if not ntsc else I["fps"] / f; D = round(I["dur"] * I["fps"])
hms = lambda t: f"{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t)%60:02d},{int(round(t%1*1000))%1000:03d}"
for n, ((a, b, t), s) in enumerate(zip(C["segs"], plan["segmentos"])):
    e0, e1 = round(t * f), round((t + b - a) * f); i0 = round(a * I["fps"]); com = f"<name>{escape(Path(src).name)}</name><duration>{D}</duration>{rs}<start>{e0}</start><end>{e1}</end><in>{i0}</in><out>{i0 + round((e1 - e0) * k)}</out>"
    enl = f'<link><linkclipref>v{n}</linkclipref><mediatype>video</mediatype><trackindex>1</trackindex><clipindex>{n+1}</clipindex></link><link><linkclipref>a{n}</linkclipref><mediatype>audio</mediatype><trackindex>1</trackindex><clipindex>{n+1}</clipindex></link>'
    V.append(f'<clipitem id="v{n}">{com}{archivo("fuente", src, D, I["w"], I["h"], r=rs)}{mov}{enl}</clipitem>'); A.append(f'<clipitem id="a{n}">{com}{archivo("fuente", src, D)}<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>{enl}</clipitem>')
    M.append(f"<marker><name>{escape(s.get('texto', '')[:60])}</name><comment></comment><in>{e0}</in><out>-1</out></marker>")
PAL = leer(P / "palabras.json", []); g = []
for w in PAL + [None]:
    if g and (w is None or len(g) >= 4 or w["s"] - g[-1]["e"] > .3 or g[-1]["w"][-1] in ".?!,"): srt.append(f"{len(srt)+1}\n{hms(g[0]['s'])} --> {hms(g[-1]['e'])}\n{' '.join(x['w'] for x in g)}\n"); g = []
    if w: g.append(w)
def entero(i, p, video):
    x = info(p) if video else None; q = round(x["dur"] * f) if video else N
    return f'<track><clipitem id="{i}"><name>{escape(p.name)}</name><duration>{q}</duration>{rq}<start>0</start><end>{min(N, q)}</end><in>0</in><out>{min(N, q)}</out>{archivo("f" + i, p, q, *( (x["w"], x["h"], 0) if video else (None, None, 2)))}</clipitem></track>'
capa, au = op("--capa"), op("--audio")
xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="s1"><name>{escape(P.name)}</name><duration>{N}</duration>{rq}<media><video><format><samplecharacteristics>{rq}<width>{W}</width><height>{H}</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format><track>{"".join(V)}</track>{entero("capa", capa, True) if capa else ""}</video><audio><track>{"".join(A)}</track>{entero("mezcla", au, False) if au else ""}</audio></media>{"".join(M)}</sequence></xmeml>'
(P / "secuencia.xml").write_text(xml, "utf-8"); (P / "subtitulos.srt").write_text("\n".join(srt), "utf-8")
import xml.dom.minidom as md; md.parseString(xml.encode()); print(f"secuencia.xml: {len(V)} cortes sobre {Path(src).name}; subtitulos.srt: {len(srt)} bloques")
