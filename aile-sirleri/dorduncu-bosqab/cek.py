# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy>=1.26,<3","pillow","imageio-ffmpeg","playwright>=1.50,<2","certifi"]
# ///
"""Ailə sirləri: Dördüncü boşqab, tünd kağız teatrı.  uv run --script cek.py <kasaba aləti qovluğu> bak|yap"""
import base64, os, sys, numpy as np
from pathlib import Path
os.environ["KASABA_YEDEK_SES"] = "1"
sys.path.insert(0, sys.argv[1]); import kasaba as K
from playwright.sync_api import sync_playwright
Y = Path(__file__).resolve().parent; h = K.oku(Y); sozler, son, _ = K.seslendir(Y, h); P = h["planlar"]
def an(i, w): return P[i]["bas"] + next(k["a"] for k in P[i]["kelimeler"] if k["k"].lower().startswith(w))
def musiqi(_, sure):   # asta minor: alçaq uğultu, seyrək tar, yağış; açılışda dayanır
    n = int(sure * K.SR); x = np.zeros(n + 6 * K.SR); hz = lambda m: 440 * 2 ** ((m - 69) / 12); r = np.random.default_rng(4); t = np.arange(n) / K.SR
    def koy(m, a, g, s=2.6, p=.6):
        y = K.tel(hz(m), s, p, m); i = int(a * K.SR); z = x[i:i + len(y)]; z += y[:len(z)] * g
    v = .52; ez = [57,0,64,0,65,64, 62,0,64,0,60,0, 57,0,60,62,64,0, 63,0,62,0,59,0]; bs = [45, 41, 38, 40]
    qapi, ac = P[8]["bas"], P[9]["bas"]
    for k in range(int(sure / v)):
        a = k * v
        if qapi - .3 < a < ac + .4: continue      # qapı döyüləndə sükut
        if ez[k % 24]: koy(ez[k % 24], a, .5); koy(ez[k % 24] + 12, a + .02, .12)
        if k % 6 == 0: koy(bs[k // 6 % 4], a, .8, 3.2, .3)
    x = x[:n]; ug = sum(np.sin(2*np.pi*f*t + p) for f, p in ((55, 0), (82.4, 1), (110.3, 2))) * (.10 + .05*np.sin(2*np.pi*.11*t))
    yag = K._suz(r.normal(size=n), 900, 6000) * .16; q = np.interp(t, [0, qapi, ac + .1, ac + .5, P[11]["bas"], P[11]["bas"] + .6], [.5, .5, .7, 1.8, 1.6, .5])
    x = x + ug + yag * q; f = int(1.2 * K.SR); x[-f:] *= np.linspace(1, 0, f); return x * 1.25
K.muzik = musiqi
dy = an(8, "döyüldü")
FX = [("pat", an(0,"boşqab")+.02), ("ding", an(1,"dörd")), ("vuh", an(4,"qutu")-.25), ("vuh", an(5,"şəkil")-.45), ("vuh", P[6]["bas"]+.1), ("dramatik", an(6,"çatmadı")+.15), ("pat", an(7,"qoydum")), *[(e, dy+d) for d in (0,.28,.56,1.35,1.6) for e in ("pat","pat")], ("dramatik", an(9,"üzüm")), ("vuh", an(10,"eyni")-.2), ("ding", an(11,"qoyurdu")-.3), ("dramatik", an(11,"qoyurdu")+1.95)]
def ver(r):
    u = r.request.url.rsplit("/", 1)[1]; f = Path.home() / ".kasaba-ajani" / "yazi"
    if u in ("b1.woff2", "b2.woff2"): return r.fulfill(body=(Y / u).read_bytes(), content_type="font/woff2")
    if u in ("f1.woff2", "f2.woff2"): return r.fulfill(body=(f / list(K.YAZI_DOSYA)[u == "f2.woff2"]).read_bytes(), content_type="font/woff2")
    r.fulfill(body=(Y / "sehne.html").read_bytes(), content_type="text/html; charset=utf-8")
with sync_playwright() as p:
    b = K.tarayici(p); s = b.new_page(); s.on("pageerror", lambda e: print("XƏTA", e)); s.route("**/*", ver); s.goto("https://cay.test/")
    s.evaluate("h=>window.qur(h)", h); kare = lambda t: base64.b64decode(s.evaluate("t=>window.kare(t)", t).split(",", 1)[1])
    if sys.argv[2] == "bak":
        for g in (0, 4, 8): K.tablo([(f"plan {i+1}", [kare(P[i]["bas"] + P[i]["sure"] * q) for q in (.2, .6, .93)]) for i in range(g, min(g + 4, len(P)))], Y / f"kontrol-{g//4+1}.jpg", 300)
        print(f"{son:.1f} saniyə")
    else:
        wav = Y / ".kasaba" / "ses.wav"; K.karistir(sozler, [(a, t, None, 0) for a, t in FX], h, son, wav)
        k = K.Kayit(Y / "dorduncu-bosqab.mp4", wav, 1080); n = round(son * 30); once = None
        for f in range(n):
            if f % 2 == 0 or once is None or any(abs(q["bas"] * 30 - f) < .6 for q in P): once = kare(f / 30 + .0005)
            k.yaz(once)
            if f % 200 == 0: print(f, n, flush=True)
        k.bitir(); print("HAZIR")
    b.close()
