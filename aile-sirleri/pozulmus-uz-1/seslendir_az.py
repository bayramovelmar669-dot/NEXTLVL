# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["onnxruntime", "numpy", "phonemizer-fork", "espeakng-loader"]
# ///
"""hikaye.json sözlərini azərbaycanca səsləndirir (orucexe/kokoro-tts-azerbaijani, Apache-2.0).
İstifadə: uv run --script seslendir_az.py <model qovluğu>
Model qovluğunda: model.onnx, config.json, af_aoede.pt (hexgrad/Kokoro-82M)."""
import hashlib, json, subprocess, sys, wave, zipfile
from pathlib import Path
import espeakng_loader, numpy as np, onnxruntime as ort
from phonemizer.backend import EspeakBackend
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(espeakng_loader.get_library_path())
EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
M = Path(sys.argv[1])
yer = Path(__file__).resolve().parent
h = json.loads((yer / "hikaye.json").read_text(encoding="utf-8"))
vocab = json.loads((M / "config.json").read_text())["vocab"]
with zipfile.ZipFile(M / "af_aoede.pt") as z:
    pack = np.frombuffer(z.read(next(n for n in z.namelist() if n.endswith("data/0"))), "<f4").reshape(-1, 1, 256)
s = ort.InferenceSession(str(M / "model.onnx"), providers=["CPUExecutionProvider"])
esp = EspeakBackend("az", preserve_punctuation=True, with_stress=False)
out = yer / ".kasaba" / "ses"; out.mkdir(parents=True, exist_ok=True)
for p in h["planlar"]:
    ph = esp.phonemize([p["soz"]], strip=True)[0].replace("ɫ", "l").replace("edir", "edˈir").replace("olur", "olˈur")
    eksik = {c for c in ph if c not in vocab}
    ids = np.array([[0, *[vocab[c] for c in ph if c in vocab], 0]], np.int64)
    ref = pack[min(max(len(ph) - 1, 25), len(pack) - 1)].copy(); ref[:, 128:] *= 1.15
    x, dur = s.run(["waveform", "duration"], {"input_ids": ids, "style": ref, "speed": np.array([1], np.int32)})
    x, dur = x.ravel(), np.asarray(dur, float).ravel()
    # səsi bir az qalın və asta et (nağılçı tembri)
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", "24000", "-ac", "1", "-i", "-", "-af", "asetrate=20160,aresample=24000,atempo=1.0", "-f", "f32le", "-"],
                                     input=x.astype("<f4").tobytes(), capture_output=True, check=True).stdout, "<f4")
    k = hashlib.sha256(json.dumps([p["soz"], h["ses"], h["hiz"]]).encode()).hexdigest()[:16]
    x = x / max(1e-4, abs(x).max()) * .9
    with wave.open(str(out / f"{k}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes((x * 32767).astype("<i2").tobytes())
    # kəlmə anları modelin öz səs uzunluqlarından
    t = np.cumsum(np.r_[0, dur]) * len(x) / 24000 / dur.sum()
    harf, soz, n = [c for c in ph if c in vocab], [], 1
    for q in "".join(harf).split(" "):
        soz.append([float(t[n]), float(t[n + len(q)]), q]); n += len(q) + 1
    (out / f"{k}.json").write_text(json.dumps(soz, ensure_ascii=False), encoding="utf-8")
    print(len(dur) == ids.size, len(soz) == len(p["soz"].split()), k, f"{len(x)/24000:.2f}s", ph, "EKSİK:" + str(eksik) if eksik else "")
