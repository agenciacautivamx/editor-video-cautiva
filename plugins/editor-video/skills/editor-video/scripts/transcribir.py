# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "faster-whisper", "av<16"]
# ///
"""Transcripción a prueba de repeticiones.
  uv run transcribir.py trozos  GRABACION carpeta_proyecto [--umbral auto] [--union 0.36] [--pista "palabras, propias"]
  uv run transcribir.py palabras corte.mov carpeta_proyecto [--pista "..."]
'trozos' parte el audio en pausas y transcribe cada trozo por separado: Whisper, si oye el archivo completo, esconde las
repeticiones. Marca las tomas repetidas y escribe plan_corte.json (PROPUESTA: hay que leerla y corregirla)."""
import sys, argparse, wave, difflib
import numpy as np
from comun import *
def audio(v, tmp):
    w = wave.open(str(wav(v, tmp))); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def modelo():
    from faster_whisper import WhisperModel
    viejo = Path.home() / "video-tools/models"; d = viejo if viejo.exists() and not (BASE / "modelos").exists() else BASE / "modelos"
    return WhisperModel("large-v3-turbo", download_root=str(d), device="cpu", compute_type="int8")
INVENTOS = ("suscribete", "suscribanse", "gracias por ver", "nos vemos en el proximo", "subtitulos", "amara org", "hasta la proxima", "gracias", "chau")
def niveles(x):
    h = 160; return np.convolve([20 * np.log10(np.sqrt(np.mean(x[i:i + h] ** 2)) + 1e-9) for i in range(0, len(x) - h, h)], np.ones(5) / 5, "same")
def umbral_auto(db):
    """entre el ruido del cuarto y la voz de ESTA grabación: un número fijo muerde palabras si la voz se grabó bajito"""
    v = db[db > -80]; ruido, voz = np.percentile(v, 15), np.percentile(v, 95); return float(np.clip(ruido + .30 * (voz - ruido), ruido + 5, voz - 14)), ruido, voz
def invento(t, dur, s):
    """Whisper rellena los silencios con frases hechas o bucles"""
    p = palabras(t); j = " ".join(p)
    if not p or len(p) > 4 + dur * 7 or s.compression_ratio > 2.6: return True
    return any(j == k or (len(k) > 8 and k in j and len(p) <= 9) for k in INVENTOS) and (dur < .9 or s.avg_logprob < -.5)
def trozos(x, m, umbral=None, union=.36, idioma="es", pista=None, ver=False, tope=25):
    db = niveles(x); um, ruido, voz = umbral_auto(db); um = um if umbral is None else umbral
    if ver: print(f"ruido {ruido:.0f} dB, voz {voz:.0f} dB, umbral {um:.0f} dB", flush=True)
    v = db > um; S = []; i = 0
    while i < len(v):
        if v[i]:
            j = i
            while j < len(v) and v[j]: j += 1
            if S and i - S[-1][1] < union * 100: S[-1][1] = j
            else: S.append([i, j])
            i = j
        else: i += 1
    def partir(a, b, tope, pa=.10, pb=.15):
        if b - a <= tope * 100: return [(a, b, pa, pb)]
        z = db[a + 100:b - 100]; k = a + 100 + int(np.argmin(np.convolve(z, np.ones(9) / 9, "same"))); return partir(a, k, tope, pa, 0) + partir(k, b, tope, 0, pb)     # sin margen en la unión, para no oír dos veces la misma palabra
    R = []
    for a, b, pa, pb in [q for s_ in S for q in partir(*s_, tope)]:
        if b - a < 12: continue
        c = x[int(max(0, a / 100 - pa) * 16000):int((b / 100 + pb) * 16000)]; c = c * min(12, .5 / (np.abs(c).max() + 1e-6)); c = np.r_[np.zeros(8000, np.float32), c, np.zeros(8000, np.float32)]
        g, _ = m.transcribe(c, language=idioma, condition_on_previous_text=False, temperature=0, beam_size=5, initial_prompt=pista, word_timestamps=True, repetition_penalty=1.0)
        g = [s for s in g if s.no_speech_prob < .85 and not invento(s.text, (b - a) / 100, s)]; t = " ".join(s.text.strip() for s in g).strip()
        # (la primera palabra siempre sale larga, no cuenta)
        lar = [w.word.strip() for w in [w for s in g for w in s.words][1:] if w.end - w.start > .95]; R.append({"a": a / 100, "b": b / 100, "texto": t, **({"estiradas": lar} if lar else {})})
        if ver: print(f"  {len(R)-1:3d} {a/100:7.2f}-{b/100:7.2f} {t}" + (f"   [estirada: {', '.join(lar)}]" if lar else ""), flush=True)
    return R
def palabras(t): return [p for p in map(norm, t.split()) if p]
def igual(a, b): return a == b or (min(len(a), len(b)) >= 3 and (a.startswith(b) or b.startswith(a))) or difflib.SequenceMatcher(None, a, b).ratio() > .82
def retoma(A, B):
    """¿B vuelve a empezar lo que A intentó decir?"""
    if not A or not B: return 0
    p = 0
    while p < min(len(A), len(B)) and igual(A[p], B[p]): p += 1
    if p >= 2 or (p == 1 and len(A) == 1 and len(A[0]) > 3) or (p == 1 and len(A) == 2 and len(A[0]) > 3): return p
    r = difflib.SequenceMatcher(None, A, B[:len(A) + 1]).ratio(); return len(A) if len(A) >= 3 and r >= .7 else 0
def repetidas(W, ventana=14):
    """repeticiones dentro de una lista de palabras: 'lo que lo que', 'para tu para tu negocio'"""
    R = []; i = 0; corta = {"no", "si", "muy", "ja", "mas", "que"}
    while i < len(W):
        hit = None
        for n in range(8, 0, -1):
            if i + 2 * n <= len(W) and W[i:i + n] == W[i + n:i + 2 * n] and not (n == 1 and W[i] in corta): hit = (n, i + n); break
        if not hit:
            for n in range(6, 2, -1):
                g = W[i:i + n]; k = next((k for k in range(i + n, min(len(W) - n, i + n + ventana) + 1) if W[k:k + n] == g), None) if len(g) == n else None
                if k: hit = (n, k); break
        if hit: R.append((i, hit[1], " ".join(W[i:i + hit[0]]))); i += hit[0]
        else: i += 1
    return R
def tropiezos(W, x):
    """dónde se trabó al hablar: silencio a media frase o palabra corta que dura de más. Whisper corrige el texto, pero no puede esconder el tiempo"""
    db = niveles(x); um = umbral_auto(db)[0]; R = []
    for i, w in enumerate(W):
        if not norm(w["w"]): continue
        n = len(norm(w["w"])); d = w["e"] - w["s"]; v = db[int(w["s"] * 100) + 3:int(w["e"] * 100)] < um; k = m = 0
        for q in v: k = k + 1 if q else 0; m = max(m, k)
        fin = w["w"][-1] in ".?!,:;…"; nota = []
        if m >= 30 and not fin and i and W[i - 1]["w"][-1] not in ".?!,:;…": nota.append(f"silencio de {m / 100:.2f} s a media frase")
        if d > .42 + .05 * n and not fin and i: nota.append(f"dura {d:.2f} s")
        if nota: R.append((w["s"], " ".join(z["w"] for z in W[max(0, i - 2):i + 3]), w["w"], ", ".join(nota)))
    return R
def marcar(T, W):
    """la ÚLTIMA toma gana; lo que quedó en medio solo se descarta si es un pedazo suelto"""
    for i in range(len(T)):
        for j in range(min(len(T) - 1, i + 6), i, -1):
            p = retoma(W[i], W[j])
            if not p or (j > i + 1 and p < 2): continue
            if T[i]["usar"]: T[i]["usar"] = False; T[i]["nota"] = f"se repite en el trozo {j}"
            for k in range(i + 1, j):
                if not T[k]["usar"] or T[k]["nota"]: continue
                if len(W[k]) <= 3: T[k]["usar"] = False; T[k]["nota"] = f"pedazo suelto entre dos tomas ({i} y {j})"
                else: T[k]["nota"] = f"DECIDE TÚ: quedó entre dos tomas ({i} y {j}); ¿es parte del guion o plática?"
            break
if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("modo", choices=["trozos", "palabras"]); q.add_argument("video"); q.add_argument("proy"); q.add_argument("--umbral", type=float); q.add_argument("--union", type=float, default=.36); q.add_argument("--pista"); q.add_argument("--idioma", default="es"); a = q.parse_args()
    P = Path(a.proy); P.mkdir(parents=True, exist_ok=True); x = audio(a.video, P / "a16.wav"); m = modelo()
    if a.modo == "palabras":
        s, _ = m.transcribe(x, language=a.idioma, word_timestamps=True, condition_on_previous_text=False, initial_prompt=a.pista)
        W = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for g in s for w in g.words]; guardar(P / "palabras.json", W)
        print(" ".join(f"{w['w']}@{w['s']}" for w in W)); L = [w for w in W if w["e"] - w["s"] > .9]
        Z = tropiezos(W, x)
        if Z: print("\nPOSIBLES TROPIEZOS (aunque el texto se lea bien): revisa cada uno; si se trabó, usa otra toma o quita la frase"); [print(f"  {s:6.2f} «{w}» en «{c}»: {n}") for s, c, w, n in Z]
        if L: print("\nOJO, palabras estiradas (>0.9 s): suelen esconder una repetición o un silencio:", [(w["w"], w["s"]) for w in L])
        sys.exit()
    T = trozos(x, m, a.umbral, a.union, a.idioma, a.pista, True); W = [palabras(t["texto"]) for t in T]
    for i, t in enumerate(T):
        t["usar"] = bool(W[i]); t["nota"] = "" if W[i] else "sin voz"
    marcar(T, W)
    # segunda escucha: los trozos largos se parten fino, porque una repetición pegada se esconde dentro de una frase larga
    if a.union > .15:
        print("\nSegunda escucha de trozos largos:", flush=True)
        for i, t in enumerate(T):
            if not t["usar"] or t["b"] - t["a"] < 2.5: continue
            o = max(0, t["a"] - .1); F = trozos(x[int(o * 16000):int((t["b"] + .15) * 16000)], m, umbral_auto(niveles(x))[0] if a.umbral is None else a.umbral, .10, a.idioma, a.pista); w = [palabras(f["texto"]) for f in F]; d = []
            for p in range(len(F) - 1):
                for q_ in range(p + 1, min(len(F), p + 4)):
                    k = retoma(w[p], w[q_])
                    if k and (k >= 2 or q_ == p + 1): d.append(f"{F[p]['a'] + o:.2f} «{F[p]['texto']}» / {F[q_]['a'] + o:.2f} «{F[q_]['texto']}»"); break
            d += [f"«{z[2]}»" for z in repetidas([y for h in w for y in h])]
            if d: t["posibles"] = d; print(f"  {i:3d} " + " ; ".join(d), flush=True)
    for i, t in enumerate(T):
        r = repetidas(W[i])
        if t.get("estiradas") and t["usar"] and not t["nota"]: t["nota"] = "palabra estirada, puede esconder repetición o pausa: " + ", ".join(t["estiradas"])
        if t.get("posibles"): t["nota"] = "POSIBLE REPETICIÓN PEGADA: " + " ; ".join(t["posibles"])
        if r and t["usar"]: t["nota"] = "REPETICIÓN DENTRO DEL TROZO: " + "; ".join(x[2] for x in r) + " (vuelve a partir con --union 0.10)"
    guardar(P / "trozos.json", T); seg = []
    for t in T:
        if not t["usar"]: continue
        if seg and t["a"] - seg[-1]["b"] < .30: seg[-1]["b"] = t["b"]; seg[-1]["texto"] += " " + t["texto"]
        else: seg.append({"a": t["a"], "b": t["b"], "texto": t["texto"]})
    for i, s in enumerate(seg): s["a"] = round(max(0, s["a"] - .05), 2); s["b"] = round(s["b"] + .12, 2)
    for p, q_ in zip(seg, seg[1:]): p["b"] = min(p["b"], q_["a"])
    guardar(P / "plan_corte.json", {"fuente": str(Path(a.video).resolve()), "fps": 30, "segmentos": seg})
    print("\nDESCARTADOS O DUDOSOS (revisa uno por uno):")
    for i, t in enumerate(T):
        if t["nota"]: print(f"  {i:3d} {t['a']:7.2f} «{t['texto']}» -> {t['nota']}")
    print("\nPROPUESTA (plan_corte.json):"); [print(f"  {s['a']:7.2f}-{s['b']:7.2f} {s['texto']}") for s in seg]
    print(f"\nTotal {sum(s['b'] - s['a'] for s in seg):.1f}s. Léela completa como si fuera el guion antes de cortar.")
