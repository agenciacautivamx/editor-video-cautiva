# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""Efectos, música y mezcla.
  uv run sonido.py efectos                       -> crea los efectos en ~/.editor-video/sonidos (ElevenLabs si hay clave; si no, sintetizados gratis)
  uv run sonido.py musica "descripción" 45       -> música original con ElevenLabs (gasta créditos: avisa antes)
  uv run sonido.py mezclar PROY [musica.mp3]     -> PROY/mezcla.wav y PROY/final.mp4 (usa PROY/sonidos.json y voz.wav)
sonidos.json: [[segundo, "efecto", dB], ...]"""
import sys, wave, urllib.request, hashlib
import numpy as np
from comun import *
D = BASE / "sonidos"; D.mkdir(parents=True, exist_ok=True); SR = 48000
PR = {"barrido": ("fast cinematic whoosh transition, clean, no reverb tail", .8), "barrido2": ("short soft airy swish, subtle", .5), "golpe": ("deep punchy cinematic impact hit, short, sub bass", 1.0), "pop": ("soft bubble pop UI sound, clean", .5), "subida": ("short tension riser building up", 2.0),
      "campana": ("gentle bright notification ding", 1.0), "papel": ("quick paper sheet slap and swish, stop motion collage transition, dry", .7), "marcador": ("fast marker pen stroke strike through on paper", .5), "enfoque": ("camera autofocus double beep, soft and clean", .5), "tecla": ("soft muted typewriter key tap, single, warm", .5), "neon": ("neon light switching on with a short electric buzz", 1.0), "brillo": ("magical sparkle shimmer, short", 1.0)}
def api(url, body):
    q = urllib.request.Request("https://api.elevenlabs.io/v1/" + url, data=json.dumps(body).encode(), headers={"xi-api-key": clave("ELEVENLABS_API_KEY"), "Content-Type": "application/json"})
    try: return urllib.request.urlopen(q, timeout=300).read()
    except urllib.error.HTTPError as e: sys.exit(f"ElevenLabs respondió {e.code}: {e.read().decode()[:300]}")
def sint(n, d):
    r = np.random.default_rng(3); t = np.arange(int(d * SR)) / SR; u = t / d; z = r.normal(0, 1, len(t)); bajo = lambda k: np.convolve(z, np.ones(k) / k, "same")
    s = {"barrido": lambda: (bajo(9) - bajo(90)) * np.sin(np.pi * u ** .7) ** 3, "barrido2": lambda: (bajo(4) - bajo(40)) * np.sin(np.pi * u) ** 3 * .6, "golpe": lambda: np.sin(2 * np.pi * (45 * t + 6 * (1 - np.exp(-18 * t)))) * np.exp(-5 * t) + bajo(20) * np.exp(-40 * t), "pop": lambda: np.sin(2 * np.pi * (380 * t + 900 * t ** 2 * 3)) * np.exp(-38 * t),
         "subida": lambda: (bajo(6) - bajo(60)) * u ** 2.5 * (1 - ss1(u)), "campana": lambda: (np.sin(2 * np.pi * 1318 * t) + .4 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-5 * t), "papel": lambda: (z - bajo(8)) * np.exp(-16 * t) * (1 + .6 * np.sin(90 * t)), "marcador": lambda: (bajo(3) - bajo(12)) * np.sin(np.pi * u) * (.6 + .4 * np.sin(70 * t)), "enfoque": lambda: np.sin(2 * np.pi * 2300 * t) * (((t % .14) < .05) & (t < .25)),
         "tecla": lambda: bajo(6) * np.exp(-120 * t) + .5 * np.sin(2 * np.pi * 180 * t) * np.exp(-60 * t), "neon": lambda: np.sign(np.sin(2 * np.pi * 120 * t)) * (r.random(len(t)) > .3) * np.exp(-4 * t) * .4, "brillo": lambda: sum(np.sin(2 * np.pi * f * t) * np.exp(-7 * np.maximum(0, t - i * .07)) * (t > i * .07) for i, f in enumerate((2093, 2637, 3136, 4186)))}[n]()
    s = s / (np.abs(s).max() + 1e-9) * .7; f = min(480, len(s)); s[:60] *= np.linspace(0, 1, 60); s[-f:] *= np.linspace(1, 0, f); w = wave.open(str(D / f"{n}.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes()); w.close()
def ss1(x): y = np.clip((x - .97) / .03, 0, 1); return y
def efecto(n):
    for e in (".mp3", ".wav"):
        if (D / (n + e)).exists() and (D / (n + e)).stat().st_size > 500: return D / (n + e)
    sint(n, PR[n][1]); return D / f"{n}.wav"
def mezclar(P, mus):
    C = leer(P / "corte.json"); z = C.get("cierre"); d = z[1] + z[2] if z else C["dur"]; ev = sorted((max(0, t), efecto(n) if n in PR else P / n, db) for t, n, db in leer(P / "sonidos.json", [])); vid = P / "video.mp4"
    a = [ff(), "-v", "error", "-y", "-i", P / "voz.wav"] + (["-i", mus] if mus else []); k = 2 if mus else 1
    for _, p, _ in ev: a += ["-i", p]
    f = f"[0:a]highpass=f=80,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=3dB,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000,apad=whole_dur={d}" + (",asplit=2[v][k];" if mus else "[v];")
    if mus: f += f"[1:a]atrim=0:{d},afade=t=out:st={max(0, d - 1.1)}:d=1.1,loudnorm=I=-27:TP=-6,aresample=48000[m0];[m0][k]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=300[m];"
    mx = "[v]" + ("[m]" if mus else "")
    for i, (t, _, db) in enumerate(ev): f += f"[{i + k}:a]volume={db}dB,aresample=48000,adelay={int(t * 1000)}:all=1[s{i}];"; mx += f"[s{i}]"
    f += f"{mx}amix=inputs={len(ev) + k}:normalize=0:duration=longest,atrim=0:{d},alimiter=limit=0.8:level=0[o]"; run(a + ["-filter_complex", f, "-map", "[o]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", P / "mezcla.wav"])
    import re
    r = subprocess.run([ff(), "-hide_banner", "-nostats", "-i", str(P / "mezcla.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr.split("Summary:")[-1]; L = float(re.search(r"I:\s+(-?[\d.]+)", r)[1])
    if L > -60: run([ff(), "-v", "error", "-y", "-i", P / "mezcla.wav", "-af", f"volume={-15.5 - L:.2f}dB,alimiter=limit=0.82:level=0", "-ar", "48000", "-c:a", "pcm_s16le", P / "mezcla2.wav"]); (P / "mezcla2.wav").replace(P / "mezcla.wav")
    v = vid if vid.exists() else P / "corte.mov"; run([ff(), "-v", "error", "-y", "-i", v, "-i", P / "mezcla.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", P / "final.mp4"]); print("final.mp4", info(P / "final.mp4"), "| imagen:", v.name)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "efectos":
        for n, (p, d) in PR.items():
            if (D / f"{n}.mp3").exists(): continue
            if clave("ELEVENLABS_API_KEY"): (D / f"{n}.mp3").write_bytes(api("sound-generation?output_format=mp3_44100_192", {"text": p, "duration_seconds": max(.5, d), "prompt_influence": .6}))
            else: sint(n, d)
        print("efectos:", " ".join(PR), "en", D, "| ElevenLabs" if clave("ELEVENLABS_API_KEY") else "| sintetizados (sin clave)")
    elif m == "musica":
        if not clave("ELEVENLABS_API_KEY"): sys.exit("Sin clave de ElevenLabs: pide al usuario una pista con licencia")
        p = D / f"musica_{hashlib.md5(sys.argv[2].encode()).hexdigest()[:8]}.mp3"
        if not p.exists(): p.write_bytes(api("music?output_format=mp3_44100_192", {"prompt": sys.argv[2] + ", instrumental, no vocals", "music_length_ms": int(float(sys.argv[3]) * 1000)}))
        print(p)
    else: mezclar(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).expanduser() if len(sys.argv) > 3 else None)
