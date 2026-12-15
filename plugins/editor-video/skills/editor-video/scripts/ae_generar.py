# /// script
# requires-python = ">=3.10"
# ///
"""Arma un proyecto editable de After Effects a partir de escenas_ae.json.
  uv run ae_generar.py PROY [--render]     -> PROY/proyecto.aep  (y PROY/video.mp4 con --render)
Necesita After Effects abierto o instalado. No toca un proyecto abierto con cambios sin guardar: avisa y se detiene.
Formato de escenas_ae.json en references/after-effects.md"""
import sys, glob, time
from comun import *
P = Path(sys.argv[1]).resolve(); E = leer(P / "escenas_ae.json"); C = leer(P / "corte.json"); W, H, FPS, DUR = C["w"], C["h"], C["fps"], C["dur"]; MA = config()["marca"]
j = lambda v: json.dumps(v, ensure_ascii=False)
rgb = lambda h: [round(int(h.lstrip("#")[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]
COL = {"acento": rgb(MA["acento"]), "claro": rgb(MA["claro"]), "oscuro": rgb(MA["oscuro"])}; col = lambda c: COL.get(c) or rgb(c or MA["claro"])
FU = {"negra": "HelveticaNeue-Bold", "condensada": "HelveticaNeue-CondensedBlack", "serif": "Baskerville-SemiBoldItalic", **({"negra": "Arial-BoldMT", "condensada": "Impact", "serif": "Georgia-BoldItalic"} if WIN else {}), **MA.get("fuentes_ae", {}), **E.get("fuentes", {})}
def persona():
    """corte + máscara -> mov con transparencia"""
    o = P / "persona.mov"
    if (P / "mascara/0001.png").exists() and not (o.exists() and o.stat().st_mtime > (P / "mascara/0001.png").stat().st_mtime):
        run([ff(), "-v", "error", "-y", "-framerate", FPS, "-i", P / "persona/%04d.jpg", "-framerate", FPS, "-i", P / "mascara/%04d.png", "-filter_complex", "[1:v]format=gray,erosion,gblur=sigma=1.5[m];[0:v][m]alphamerge,format=yuva444p10le[v]", "-map", "[v]", "-c:v", "prores_ks", "-profile:v", "4444", "-vendor", "apl0", o])
    return o if o.exists() else None
L = [(SKILL / "assets/ae_base.jsx").read_text("utf-8")]; a = L.append; pers = persona()
a(f"""var DUR={DUR};app.newProject();var scene=app.project.items.addComp("ESCENA",{W},{H},1,DUR,{FPS});var main=app.project.items.addComp("PRINCIPAL",{W},{H},1,DUR,{FPS});scene.motionBlur=true;main.motionBlur=true;
var pl0=scene.layers.add(imp({j(str(P / E.get('fondo', 'corte.mov')))}));pl0.name="toma";pl0.audioEnabled=false;""")
def texto(comp, x, i):
    f = FU.get(x.get("letra", "negra"), x.get("letra")); o = {"tr": x.get("espaciado", -20), "fit": x.get("ancho", 860 if comp == "main" else 880)}
    if x.get("brillo"): o["glow"] = 1
    if x.get("sombra", comp == "main"): o["shadow"] = 1
    a(f"""(function(){{var l=TXT({comp},{j(x['texto'])},{j(f)},{x.get('tam', 120)},{j(col(x.get('color')))},{x.get('x', W // 2)},{x.get('y', 1330)},{x['de']},{min(x.get('a', DUR), DUR)},{j(x.get('entrada', 'pop'))},{j(o)});
if({j(x.get('entrada', 'pop'))}!="pop"){{var r=l.sourceRectAtTime({x['de']},false);if(r.width>{o['fit']}){{var k=100*{o['fit']}/r.width;TR(l).property("ADBE Scale").setValue([k,k]);}}}}}})();""")
for n, b in enumerate(E.get("apoyos", [])):                     # videos o fotos de apoyo en recuadro
    w, h = b.get("w", 860), b.get("h", 484)
    a(f"""(function(){{var f=imp({j(str(P / b['archivo']))});var pc=app.project.items.addComp("APOYO {n + 1}",{w},{h},1,DUR,{FPS});var fl=pc.layers.add(f);if(f.hasAudio)fl.audioEnabled=false;var s=100*Math.max({w}/f.width,{h}/f.height);TR(fl).property("ADBE Scale").setValue([s,s]);
var m=RECT(pc,"mascara",{w},{h},{w / 2},{h / 2},40,100,0,[1,1,1],0,DUR);TR(m).property("ADBE Opacity").expression="";try{{fl.setTrackMatte(m,TrackMatteType.ALPHA);}}catch(e){{fl.trackMatteType=TrackMatteType.ALPHA;}}
var L={'scene' if b.get('detras', True) else 'main'}.layers.add(pc);L.startTime={b['de']};L.inPoint={b['de']};L.outPoint={b['a']};L.motionBlur=true;TR(L).property("ADBE Position").setValue([{b.get('x', W // 2)},{b.get('y', 575)}]);TR(L).property("ADBE Scale").expression=EXP_POP;TR(L).property("ADBE Opacity").expression=EXP_FADE;}})();""")
for i, x in enumerate(E.get("detras", [])): texto("scene", x, i)
lg = Path(MA["logo"]).expanduser(); lt = E.get("logo", {})
if lt is not False and lg.exists():
    fs = [lg] if lg.is_file() else sorted(lg.glob("p*.png")) + sorted(lg.glob("dot.png")); t0 = lt.get("de", max(0, DUR - 1.8)); an = lt.get("ancho", 270)
    for i, f in enumerate(fs): a(f"""(function(){{var f=imp({j(str(f))});var l=scene.layers.add(f);var s=100*{an}/f.width;TR(l).property("ADBE Scale").setValue([s,s]);TR(l).property("ADBE Position").setValue([{lt.get('x', W // 2)},{lt.get('y', 330)}]);l.inPoint={min(DUR - .05, t0 + i * .06)};l.outPoint=DUR;TR(l).property("ADBE Position").expression="var t=time-inPoint;var e=t<0?0:1-Math.exp(-12*t)*Math.cos(14*t);value+[0,-140*(1-e)]";}})();""")
if pers: a(f"""var pp=scene.layers.add(imp({j(str(pers))}));pp.name="persona";""")
a(f"""var sl=main.layers.add(scene);sl.motionBlur=true;var ST=TR(sl);ST.property("ADBE Anchor Point").setValue([{W / 2},{H * .41}]);ST.property("ADBE Position").setValue([{W / 2},{H * .41}]);""")
zk = ",".join(f"[{t},{v}]" for t, v in E.get("zoom", [[0, 100], [DUR, 104]])); gp = ",".join(map(str, E.get("golpes", []))); fl = ",".join(map(str, E.get("destellos", [])))
a(f"""ST.property("ADBE Scale").expression="var k=[{zk}];var v=k[0][1];for(var i=0;i<k.length-1;i++){{if(time>=k[i][0]&&time<k[i+1][0]){{var d=k[i+1][0]-k[i][0];v=d<0.2?ease(time,k[i][0],k[i+1][0],k[i][1],k[i+1][1]):linear(time,k[i][0],k[i+1][0],k[i][1],k[i+1][1]);}}}}if(time>=k[k.length-1][0])v=k[k.length-1][1];[v,v]";""")
if gp: a(f"""ST.property("ADBE Position").expression="var s=[{gp}];var a=0;for(var i=0;i<s.length;i++){{var d=time-s[i];if(d>=0&&d<0.35)a=Math.max(a,26*(1-d/0.35));}}var w=wiggle(30,1);value+[(w[0]-value[0])*a,(w[1]-value[1])*a]";""")
for i, x in enumerate(E.get("frente", [])): texto("main", x, i)
S = E.get("subtitulos", [])
for i, x in enumerate(S): texto("main", {"letra": "negra", "tam": 78, "y": 1330, "ancho": 800, "a": S[i + 1]["de"] if i + 1 < len(S) else DUR, **x}, i)
if fl: a(f"""(function(){{var w=main.layers.addSolid([1,1,1],"destello",{W},{H},1,DUR);w.blendingMode=BlendingMode.ADD;TR(w).property("ADBE Opacity").expression="var s=[{fl}];var a=0;for(var i=0;i<s.length;i++){{var d=time-s[i];if(d>=0&&d<0.18)a=Math.max(a,70*(1-d/0.18));}}a";}})();""")
aep = P / "proyecto.aep"
a(f"""main.openInViewer();app.project.renderQueue.items.add(main);app.project.save(new File({j(str(aep))}));""")
cuerpo = "\n".join(L)
# AE suele tener prohibido a los guiones escribir archivos (y osascript solo devuelve 1), pero sí puede guardar proyectos:
# los mensajes viajan en el nombre de un .aep
jsx = f"""(function(){{var AVISOS=[];function DECIR(t,s){{app.project.save(new File({j(str(P))}+"/"+t+"_"+String(s).replace(/[^A-Za-z0-9áéíóúñ .,-]/g," ").substring(0,150)+".aep"));}}
if(app.project&&app.project.dirty&&app.project.numItems>0)return;
app.beginSuppressDialogs();try{{{cuerpo}
if(AVISOS.length){{DECIR("AVISO",AVISOS.join(". "));app.project.save(new File({j(str(aep))}));}}app.endSuppressDialogs(false);}}catch(err){{app.endSuppressDialogs(false);DECIR("ERROR","linea "+err.line+" "+err.toString());}}}})();"""
(P / "proyecto.jsx").write_text("\ufeff" + jsx, "utf-8")
viejos = lambda: [*P.glob("ERROR_*.aep"), *P.glob("AVISO_*.aep")]
for q in viejos(): q.unlink()
ini = time.time() - 1
ap = sorted(glob.glob("/Applications/Adobe After Effects 20*" if MAC else "C:/Program Files/Adobe/Adobe After Effects 20*"))
if not ap: sys.exit(f"After Effects no está instalado. El guion quedó en {P / 'proyecto.jsx'} (Archivo > Secuencias de comandos > Ejecutar).")
err = ""
if MAC: err = subprocess.run(["osascript", "-e", "with timeout of 600 seconds", "-e", f'tell application "{Path(ap[-1]).name}" to DoScriptFile {j(str(P / "proyecto.jsx"))}', "-e", "end timeout"], capture_output=True, text=True).stderr
else: subprocess.Popen([ap[-1] + "/Support Files/AfterFX.exe", "-r", str(P / "proyecto.jsx")])
listo = lambda: aep.exists() and aep.stat().st_mtime > ini
for _ in range(3 if MAC else 600):
    if listo() or any(q.name.startswith("ERROR") for q in viejos()): break
    time.sleep(1)
time.sleep(.5); ms = [q.stem for q in viejos()]; [q.unlink() for q in viejos()]; er = [m for m in ms if m.startswith("ERROR")]
if er: sys.exit("After Effects marcó un error: " + er[0][6:])
if not listo(): sys.exit("After Effects no creó el proyecto. Lo más probable: 1) hay un proyecto abierto con cambios sin guardar (no se toca para no perderlo: pide que lo guarden o cierren); 2) hay una ventana de aviso abierta; 3) la pantalla está bloqueada; 4) falta permitir el control de After Effects en Ajustes > Privacidad > Automatización. " + err)
print("Proyecto editable:", aep, *[m.replace("_", ": ", 1) for m in ms], sep="\n")
if "--render" in sys.argv:
    ar = ap[-1] + ("/aerender" if MAC else "/Support Files/aerender.exe"); bruto = P / ("ae.mov" if WIN else "ae.mp4"); bruto.unlink(missing_ok=True)
    r = subprocess.run([ar, "-project", str(aep), "-rqindex", "1", "-output", str(bruto)], capture_output=True, text=True, errors="replace"); (P / "ae.log").write_text(r.stdout + r.stderr)
    sal = next(iter(sorted(P.glob("ae.m[po][4v]"), key=lambda p: -p.stat().st_mtime)), None)
    if r.returncode or not sal: sys.exit("aerender falló: " + (r.stdout + r.stderr)[-900:])
    run([ff(), "-v", "error", "-y", "-i", sal, "-an", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", P / "video.mp4"]); print("video.mp4", info(P / "video.mp4"))
