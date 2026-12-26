# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy>=1.26,<3","pillow","imageio-ffmpeg","playwright>=1.50,<2","certifi"]
# ///
"""Ailə sirləri: üslub sınağı.  uv run --script cek.py <kasaba aləti qovluğu> bak|yap a|b [plan...]"""
import base64, os, sys, numpy as np
from pathlib import Path
os.environ["KASABA_YEDEK_SES"] = "1"
sys.path.insert(0, sys.argv[1]); import kasaba as K
from playwright.sync_api import sync_playwright
Y = Path(__file__).resolve().parent; h = K.oku(Y); sozler, son, _ = K.seslendir(Y, h); P = h["planlar"]
V = sys.argv[3]; h["v"] = V    # a: 3D kollaj, b: qırmızı-qara-ağ tipoqrafiya
def an(i, w): return P[i]["bas"] + next(k["a"] for k in P[i]["kelimeler"] if k["k"].lower().startswith(w))
def musiqi(_, sure):
    n = int(sure * K.SR); x = np.zeros(n + 6 * K.SR); hz = lambda m: 440 * 2 ** ((m - 69) / 12); r = np.random.default_rng(6); t = np.arange(n) / K.SR
    def koy(y, a, g):
        i = int(a * K.SR); z = x[i:i + len(y)]; z += y[:len(z)] * g
    te = np.arange(int(.4 * K.SR)) / K.SR; vur = np.sin(2*np.pi*(48*te + 5*(1-np.exp(-te*28)))) * np.exp(-te*9)
    xs = K._suz(r.normal(size=int(.06*K.SR)), 5000, 12000) * np.linspace(1, 0, int(.06*K.SR)) ** 2
    v = .28 if V == "a" else .25; bs = [45, 45, 41, 40]
    for k in range(int(sure / v)):
        a = k * v; b = bs[k // 16 % 4]
        if V == "a":
            q = [0, 7, 12, 15, 12, 7, 14, 7][k % 8]; koy(K.tel(hz(b + 12 + q), .9, .4, k), a, .26)
            if k % 8 in (0, 5): koy(vur, a, .8)
            if k % 4 == 2: koy(xs, a, .5)
        else:
            if k % 4 == 0: koy(vur, a, 1.0)
            if k % 2: koy(xs, a, .45)
            if k % 8 in (0, 3, 6): koy(K.tel(hz(b), .8, .3, k), a, .7)
    x = x[:n]; x += sum(np.sin(2*np.pi*f*t + p) for f, p in ((55, 0), (82.4, 1))) * .1
    f = int(1.2 * K.SR); x[-f:] *= np.linspace(1, 0, f); return x * 1.1
K.muzik = musiqi
FX = [*[("vuh", q["bas"] - .25) for q in P[1:]], ("pat", an(0, "ailə")), ("ding", an(1, "üz")), ("pat", an(2, "qırx")), ("pat", an(2, "şəkil")), ("dramatik", an(3, "qız")), ("dramatik", an(4, "olmayıb")), ("pat", an(5, "atam")), ("pat", an(5, "anam"))]
def ver(r):
    u = r.request.url.split("/", 3)[3]; f = Y / (u or "sehne.html")
    if f.is_file(): return r.fulfill(body=f.read_bytes(), content_type={".html": "text/html; charset=utf-8", ".woff2": "font/woff2", ".png": "image/png", ".jpg": "image/jpeg"}[f.suffix])
    r.fulfill(status=404)
KD = Y / ".kasaba" / f"kadr-{V}"; n = round(son * 30)
siy = list(range(n))
if sys.argv[2] == "yap":      # kadrlar 4 prosesdə paralel çəkilir
    import shutil, subprocess
    shutil.rmtree(KD, ignore_errors=True); KD.mkdir(parents=True)
    ps = [subprocess.Popen([sys.executable, __file__, sys.argv[1], "hisse", V, str(i)]) for i in range(4)]
    if any(q.wait() for q in ps): sys.exit("XƏTA: kadr prosesi")
    wav = Y / ".kasaba" / f"ses-{V}.wav"; K.karistir(sozler, [(a, t, None, 0) for a, t in FX], h, son, wav)
    k = K.Kayit(Y / f"uslub-{V}.mp4", wav, 1080); once = None; ss = set(siy)
    for f in range(n):
        if f in ss: once = (KD / f"{f}.jpg").read_bytes()
        k.yaz(once)
    k.bitir(); print("HAZIR"); sys.exit()
with sync_playwright() as p:
    b = K.tarayici(p); s = b.new_page(); s.on("pageerror", lambda e: print("XƏTA", e)); s.route("**/*", ver); s.goto("https://cay.test/")
    s.evaluate("h=>window.qur(h)", h); kare = lambda t: base64.b64decode(s.evaluate("t=>window.kare(t)", t).split(",", 1)[1])
    if sys.argv[2] == "bak":
        se = [int(x) - 1 for x in sys.argv[4:]] or range(len(P)); se = list(se)
        for g in range(0, len(se), 3): K.tablo([(f"plan {i+1}", [kare(P[i]["bas"] + P[i]["sure"] * q) for q in (.05, .3, .6, .9)]) for i in se[g:g+3]], Y / f"kontrol-{V}{g//3+1}.jpg", 330)
        print(f"{son:.1f} saniyə")
    else:
        for f in siy[int(sys.argv[4])::4]: (KD / f"{f}.jpg").write_bytes(kare(f / 30 + .0005))
    b.close()
