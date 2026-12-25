# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy>=1.26,<3","pillow","imageio-ffmpeg","playwright>=1.50,<2","certifi"]
# ///
"""Ailə sirləri: Pozulmuş üz, 1-ci seriya, qələm eskizi.  uv run --script cek.py <kasaba aləti qovluğu> bak [plan...]|yap"""
import base64, os, sys, numpy as np
from pathlib import Path
os.environ["KASABA_YEDEK_SES"] = "1"
sys.path.insert(0, sys.argv[1]); import kasaba as K
from playwright.sync_api import sync_playwright
Y = Path(__file__).resolve().parent; h = K.oku(Y); sozler, son, _ = K.seslendir(Y, h); P = h["planlar"]
def an(i, w): return P[i]["bas"] + next(k["a"] for k in P[i]["kelimeler"] if k["k"].lower().startswith(w))
def musiqi(_, sure):   # seyrək musiqi qutusu, uğultu, qələm xışıltısı, saat tıqqıltısı ("dünən"də kəsilir)
    n = int(sure * K.SR); x = np.zeros(n + 6 * K.SR); hz = lambda m: 440 * 2 ** ((m - 69) / 12); r = np.random.default_rng(6); t = np.arange(n) / K.SR
    def koy(y, a, g):
        i = int(a * K.SR); z = x[i:i + len(y)]; z += y[:len(z)] * g
    v = .46; ez = [76,0,72,0,69,0,71,72, 74,0,71,0,67,0,69,0, 72,0,69,0,65,0,67,69, 71,0,68,0,64,0,0,0]; bs = [45, 43, 41, 40]; dn = an(10, "dünən")
    for k in range(int(sure / v)):
        a = k * v
        if dn - .5 < a < P[11]["bas"]: continue
        if ez[k % 32]: koy(K.tel(hz(ez[k % 32]), 1.8, .35, k), a, .3); koy(K.tel(hz(ez[k % 32] - 12), 1.8, .5, k + 1), a + .01, .2)
        if k % 8 == 0: koy(K.tel(hz(bs[k // 8 % 4]), 3.4, .3, k), a, .75)
    x = x[:n]; x += sum(np.sin(2*np.pi*f*t + p) for f, p in ((55, 0), (82.4, 1), (110.3, 2))) * (.09 + .04*np.sin(2*np.pi*.13*t))
    ci = np.zeros(n); u = K._suz(r.normal(size=n), 1800, 7000)
    for A, B in ((0, P[0]["bas"]+P[0]["sure"]-.5), (P[4]["bas"]+.35, an(5, "üzü")+.5), (P[6]["bas"]+.5, an(6, "bacın")+.35)):
        ci[int(A*K.SR):int(B*K.SR)] = 1
    x += u * ci * (.25 + .75*np.abs(np.sin(2*np.pi*3.3*t))) * .5
    for k in range(int((dn - P[8]["bas"]) / .5)):
        koy_ = K._suz(r.normal(size=int(.03*K.SR)), 1500, 5000) * np.linspace(1, 0, int(.03*K.SR)) ** 2; i = int((P[8]["bas"] + k*.5) * K.SR); x[i:i+len(koy_)] += koy_ * (1.0 if k % 2 else .7)
    f = int(1.2 * K.SR); x[-f:] *= np.linspace(1, 0, f); return x * 1.2
K.muzik = musiqi
FX = [*[("vuh", P[1]["bas"]+i*.28) for i in range(3)], ("ding", an(1,"üz")), ("vuh", an(3,"həmin")-.3), ("dramatik", an(5,"üzü")+.3), ("ding", an(6,"bacın")+.3), ("dramatik", an(8,"olmayıb")+.3), ("vuh", P[9]["bas"]+.05), ("dramatik", an(10,"dünən")+.25), ("vuh", an(10,"dünən")+.6), ("pat", an(11,"atam")), ("pat", an(11,"anam")), ("ding", an(12,"kim")), ("dramatik", P[12]["bas"]+P[12]["sure"]-2.7)]
def ver(r):
    u = r.request.url.rsplit("/", 1)[1]; f = Path.home() / ".kasaba-ajani" / "yazi"
    if u in ("b1.woff2", "b2.woff2"): return r.fulfill(body=(Y / u).read_bytes(), content_type="font/woff2")
    if u in ("f1.woff2", "f2.woff2"): return r.fulfill(body=(f / list(K.YAZI_DOSYA)[u == "f2.woff2"]).read_bytes(), content_type="font/woff2")
    r.fulfill(body=(Y / "sehne.html").read_bytes(), content_type="text/html; charset=utf-8")
KD = Y / ".kasaba" / "kadr"; n = round(son * 30)
siy = [f for f in range(n) if f % 2 == 0 or any(abs(q["bas"] * 30 - f) < .6 for q in P)]
if sys.argv[2] == "yap":      # kadrlar 4 prosesdə paralel çəkilir
    import shutil, subprocess
    shutil.rmtree(KD, ignore_errors=True); KD.mkdir(parents=True)
    ps = [subprocess.Popen([sys.executable, __file__, sys.argv[1], "hisse", str(i)]) for i in range(4)]
    if any(q.wait() for q in ps): sys.exit("XƏTA: kadr prosesi")
    wav = Y / ".kasaba" / "ses.wav"; K.karistir(sozler, [(a, t, None, 0) for a, t in FX], h, son, wav)
    k = K.Kayit(Y / f"{Y.name}.mp4", wav, 1080); once = None; ss = set(siy)
    for f in range(n):
        if f in ss: once = (KD / f"{f}.jpg").read_bytes()
        k.yaz(once)
    k.bitir(); print("HAZIR"); sys.exit()
with sync_playwright() as p:
    b = K.tarayici(p); s = b.new_page(); s.on("pageerror", lambda e: print("XƏTA", e)); s.route("**/*", ver); s.goto("https://cay.test/")
    s.evaluate("h=>window.qur(h)", h); kare = lambda t: base64.b64decode(s.evaluate("t=>window.kare(t)", t).split(",", 1)[1])
    if sys.argv[2] == "bak":
        se = [int(x) - 1 for x in sys.argv[3:]] or range(len(P)); se = list(se)
        for g in range(0, len(se), 4): K.tablo([(f"plan {i+1}", [kare(P[i]["bas"] + P[i]["sure"] * q) for q in (.12, .55, .93)]) for i in se[g:g+4]], Y / f"kontrol-{g//4+1}.jpg", 380)
        print(f"{son:.1f} saniyə")
    else:
        for f in siy[int(sys.argv[3])::4]: (KD / f"{f}.jpg").write_bytes(kare(f / 30 + .0005))
    b.close()
