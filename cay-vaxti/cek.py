# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy>=1.26,<3","pillow","imageio-ffmpeg","playwright>=1.50,<2","certifi"]
# ///
"""Çay vaxtı: kağız teatrı videosu.  uv run --script cek.py <kasaba aləti qovluğu> bak|yap"""
import base64, os, sys, numpy as np
from pathlib import Path
os.environ["KASABA_YEDEK_SES"] = "1"
sys.path.insert(0, sys.argv[1]); import kasaba as K
from playwright.sync_api import sync_playwright
Y = Path(__file__).resolve().parent; h = K.oku(Y); sozler, son, _ = K.seslendir(Y, h); P = h["planlar"]
def an(i, w): return P[i]["bas"] + next(k["a"] for k in P[i]["kelimeler"] if k["k"].lower().startswith(w))
def musiqi(_, sure):   # 6/8 rəqs ritmi: tar kimi tel, bas və nağara
    n = int(sure * K.SR); x = np.zeros(n + 3 * K.SR); v = .19; hz = lambda m: 440 * 2 ** ((m - 69) / 12); r = np.random.default_rng(2)
    def koy(y, t, k):
        i = int(t * K.SR); z = x[i:i + len(y)]; z += y[:len(z)] * k
    ez = [[62,0,63,66,0,67],[69,0,67,66,67,0],[66,0,63,62,63,66],[62,0,0,62,0,0],[69,0,70,72,0,70],[69,67,66,67,0,69],[67,0,66,63,66,63],[62,0,62,62,0,0]]
    q = np.arange(int(.25 * K.SR)) / K.SR; dum = np.sin(2*np.pi*(70*q + 5*(1-np.exp(-q*30)))) * np.exp(-q/.07); tek = K._suz(r.normal(size=len(q)), 1200, 4200) * np.exp(-q/.018) * 1.5
    o = 0
    while o * 6 * v < sure:
        b = o * 6 * v; koy(K.tel(hz([38,43,38,38,43,38,43,38][o % 8]), 1, .3, 1), b, .5)
        for i, m in enumerate(ez[o % 8]):
            if m:
                koy(K.tel(hz(m), .7, .95, m), b + i * v, .42); koy(K.tel(hz(m) * 1.004, .7, .95, m + 1), b + i * v + .012, .28)
        for i, (d, k) in enumerate(((dum, .8), (tek, .15), (tek, .35), (dum, .5), (tek, .4), (tek, .15))): koy(d, b + i * v, k)
        o += 1
    x = x[:n]; f = int(.8 * K.SR); x[-f:] *= np.linspace(1, 0, f); return x * .9
K.muzik = musiqi
FX = [("vuh", an(0,"çay")-.15), ("pat", an(0,"çay")+.12), ("boing", an(1,"enir")-.1), ("supriz", an(2,"geri")), ("dramatik", an(3,"yata")), ("vuh", an(4,"gizlətdi")-.4), ("pat", an(4,"samovar")), ("uzgun", an(5,"içdi")+.1), ("boing", an(6,"süzdü")+.35), ("dramatik", an(6,"süzdü")+.6), *[("ding", an(7,"qırx")+i*.21) for i in range(3)], ("uzgun", P[8]["bas"] + P[8]["kelimeler"][-1]["b"] + .15)]
def ver(r):
    u = r.request.url.rsplit("/", 1)[1]; f = Path.home() / ".kasaba-ajani" / "yazi"
    if u in ("f1.woff2", "f2.woff2"): return r.fulfill(body=(f / list(K.YAZI_DOSYA)[u == "f2.woff2"]).read_bytes(), content_type="font/woff2")
    r.fulfill(body=(Y / "sehne.html").read_bytes(), content_type="text/html; charset=utf-8")
with sync_playwright() as p:
    b = K.tarayici(p); s = b.new_page(); s.on("pageerror", lambda e: print("XƏTA", e)); s.route("**/*", ver); s.goto("https://cay.test/")
    s.evaluate("h=>window.qur(h)", h); kare = lambda t: base64.b64decode(s.evaluate("t=>window.kare(t)", t).split(",", 1)[1])
    if sys.argv[2] == "bak":
        for g in (0, 5): K.tablo([(f"plan {i+1}", [kare(P[i]["bas"] + P[i]["sure"] * q) for q in (.15, .55, .93)]) for i in range(g, min(g + 5, len(P)))], Y / f"kontrol-{g//5+1}.jpg", 300)
        print(f"{son:.1f} saniyə")
    else:
        wav = Y / ".kasaba" / "ses.wav"; K.karistir(sozler, [(a, t, None, 0) for a, t in FX], h, son, wav)
        k = K.Kayit(Y / "cay-vaxti.mp4", wav, 1080); n = round(son * 30); once = None
        for f in range(n):
            if f % 2 == 0 or once is None or any(abs(q["bas"] * 30 - f) < .6 for q in P): once = kare(f / 30 + .0005)
            k.yaz(once)
            if f % 200 == 0: print(f, n, flush=True)
        k.bitir(); print("HAZIR")
    b.close()
