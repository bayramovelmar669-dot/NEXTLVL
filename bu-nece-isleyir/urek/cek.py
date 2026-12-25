# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy>=1.26,<3","pillow","imageio-ffmpeg","playwright>=1.50,<2","certifi"]
# ///
"""Bu necə işləyir?: ürək, rəngli karandaş.  uv run --script cek.py <kasaba aləti qovluğu> bak [plan...]|yap"""
import base64, os, sys, numpy as np
from pathlib import Path
os.environ["KASABA_YEDEK_SES"] = "1"
sys.path.insert(0, sys.argv[1]); import kasaba as K
from playwright.sync_api import sync_playwright
Y = Path(__file__).resolve().parent; h = K.oku(Y); sozler, son, _ = K.seslendir(Y, h); P = h["planlar"]
def an(i, w): return P[i]["bas"] + next(k["a"] for k in P[i]["kelimeler"] if k["k"].lower().startswith(w))
def musiqi(_, sure):   # şən marimba, bas və ürək döyüntüsü (0.8 s, şəkillə eyni faza)
    n = int(sure * K.SR); x = np.zeros(n + 6 * K.SR); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def koy(y, a, g):
        i = int(a * K.SR); z = x[i:i + len(y)]; z += y[:len(z)] * g
    def mar(m, s=.7):
        t = np.arange(int(s * K.SR)) / K.SR; f = hz(m); return (np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*4*f*t)*np.exp(-t*22)) * np.exp(-t*7) * np.minimum(1, t*400)
    def dup(f, s=.2):
        t = np.arange(int(s * K.SR)) / K.SR; return np.sin(2*np.pi*(f*t + 9*(1-np.exp(-t*30))/30*3)) * np.exp(-t*19) * np.minimum(1, t*300)
    ez = [72,0,76,79,0,76,72,0, 69,0,72,76,0,72,69,0, 65,0,69,72,0,69,65,0, 67,0,71,74,0,79,74,71]; bs = [48,45,41,43]
    for k in range(int(sure / .2)):
        a = k * .2; sus = P[8]["bas"] + 1.2 < a < P[10]["bas"]      # qapaq və "dup-dup"da melodiya susur
        if ez[k % 32] and not sus: koy(mar(ez[k % 32]), a, .34)
        if k % 8 in (0, 5) and not sus: koy(K.tel(hz(bs[k // 8 % 4] - 12), .9, .3, k), a, .6)
    for k in range(int(sure / .8)):
        g = 1.5 if P[9]["bas"] <= k*.8 < P[10]["bas"] else (.85 if k*.8 < P[1]["bas"] else .38); koy(dup(58), k*.8, g); koy(dup(76, .15), k*.8 + .32, g*.75)
    x = x[:n]; f = int(1.0 * K.SR); x[-f:] *= np.linspace(1, 0, f); return x * 1.1
K.muzik = musiqi
FX = [("ding", an(0,"yüz")+.85), ("pat", an(1,"iki")), ("pat", an(1,"nasosdur")), ("vuh", an(3,"ciyərlərə")-.4), ("ding", an(4,"oksigen")), ("vuh", P[5]["bas"]+.1), ("ding", an(6,"axmır")), *[("pat", an(7,"dörd")-.5+i*.2) for i in range(4)], ("pat", an(8,"qapanır")), ("pat", an(8,"qapanır")+.02), ("ding", P[10]["bas"]+P[10]["sure"]-.35), ("ding", an(11,"yeddi")+1.15), ("vuh", an(12,"əlli")-.5), ("ding", an(12,"vanna")), ("ding", P[13]["bas"]+P[13]["sure"]-2.7)]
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
