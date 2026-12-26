"""Vlog montajı: montaj.py <iş qovluğu (s1.mp4, s2.mp4)> <orijinal video> <çıxış.mp4> [bak]"""
import sys,io,json,subprocess,wave,numpy as np,cv2
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
S,SRC,OUT=Path(sys.argv[1]),sys.argv[2],sys.argv[3]; BAK=len(sys.argv)>4; FF=Path(__file__).resolve().parent.parent/'aile-sirleri/uslub-sinaq'
W,H,F,SR=1080,1920,30,48000; KES=11.767
# (başlanğıc, son, yaxınlaşma, səs)  orijinal saniyələrlə
GIR=[(2.1,2.9,1.0,0),(34.2,34.9,1.08,0),(74.55,75.45,1.0,0)]
SEQ=GIR+[(2.95,8.8,1.0,1),(10.72,11.7,1.1,1),(16.7,21.95,1.0,1),(23.3,25.15,1.12,1),(25.8,29.25,1.0,1),(29.75,33.95,1.1,1),(34.1,35.0,1.0,1),(35.45,39.85,1.0,1),(39.95,43.8,1.0,1),(43.95,49.8,1.1,1),(50.45,53.7,1.0,1),(53.75,56.0,1.08,1),(56.15,58.1,1.0,1),(58.4,60.45,1.08,1),(60.9,64.55,1.0,1),(65.4,66.95,1.1,1),(69.4,72.8,1.0,1),(73.4,75.75,1.0,1)]
n=[round((b-a)*F) for a,b,_,_ in SEQ]; bas=np.cumsum([0]+n)/F; SON=2.2; UZ=bas[-1]+SON
KC=next(i for i,q in enumerate(SEQ) if q[0]==10.72)
def yer(t):   # orijinal vaxt -> montaj vaxtı
    for i,(a,b,_,s) in enumerate(SEQ):
        if s and a<=t<b: return bas[i]+t-a
    raise ValueError(t)
def ft(p,z):
    t=TTFont(FF/p); t.flavor=None; b=io.BytesIO(); t.save(b); b.seek(0); return ImageFont.truetype(b,z)
MT_=json.loads((Path(__file__).parent/'metn.json').read_text())   # layihənin mətnləri (lokal, git-ə düşmür)
C={}
def font(k,z):
    if (k,z) not in C: C[k,z]=(ft(k+'1.woff2',z),ft(k+'2.woff2',z))
    return C[k,z]
def yaz(d,x,y,s,k,z,c):
    A,B=font(k,z)
    for ch in s: f=B if 0x100<=ord(ch)<0x2b0 and ch!='ı' else A; d.text((x,y),ch,font=f,fill=c,anchor='ls'); x+=d.textlength(ch,font=f)
    return x
def en(s,k,z): return yaz(ImageDraw.Draw(Image.new('L',(8,8))),0,0,s,k,z,0)
CEH=(214,27,106,255); AG=(255,255,255,255); QR=(24,20,24,255)
def kolge(im,r=16,a=110):
    s=Image.new('RGBA',im.size); al=np.array(im)[:,:,3].astype(np.float32); al=cv2.GaussianBlur(al,(0,0),r)*a/255; al=np.roll(al,8,0); s=np.zeros((*al.shape,4),np.uint8); s[:,:,3]=al.clip(0,255); return Image.alpha_composite(Image.fromarray(s),im)
def lent(s,tik=0,reng=AG,yc=QR,z=58):
    w=int(en(s,'k',z)); p=38; ek=(z+22)*tik; im=Image.new('RGBA',(w+2*p+ek+80,z*2+80)); d=ImageDraw.Draw(im); d.rounded_rectangle((40,40,40+w+2*p+ek,40+z*2),z*.55,fill=reng); yaz(d,40+p,40+z*1.36,s,'k',z,yc)
    for i in range(tik):
        x=40+p+w+24+i*(z+22); y=40+z*.5; d.ellipse((x,y,x+z,y+z),fill=CEH); d.line([(x+z*.26,y+z*.52),(x+z*.44,y+z*.7),(x+z*.76,y+z*.32)],fill=AG,width=7,joint='curve')
    return np.array(kolge(im))
def baslik(a):
    im=Image.new('RGBA',(W,760)); d=ImageDraw.Draw(im); y=60
    for s,z,c in a:
        f=min(1,980/en(s,'h',z)); z=int(z*f); y+=z*.86; w=en(s,'h',z); yaz(d,(W-w)/2,y,s,'h',z,c); y+=z*.12
    return np.array(kolge(im,22,190))
b0=bas[len(GIR)]; IK={}
def ik(n,z):
    if (n,z) not in IK: m=np.array(Image.open(Path(__file__).parent/'ikon'/f'{n}.png').convert('RGBA').resize((z,z),Image.LANCZOS)); c=Image.new('RGBA',(z+60,z+60)); c.paste(Image.fromarray(m),(30,30)); IK[n,z]=np.array(kolge(c,12,120))
    return IK[n,z]
def alt(soz,akt,z=80):   # altyazı: deyilən söz çəhrayı lövhədə
    q=soz.split(); bw=z*.30; L=[[]]; w=0
    for i,x in enumerate(q):
        e=en(x,'k',z)
        if w+e>900: L.append([]); w=0
        L[-1].append((i,x,e)); w+=e+bw
    im=Image.new('RGBA',(W,int(len(L)*z*1.42)+80)); d=ImageDraw.Draw(im)
    for r,row in enumerate(L):
        x=(W-sum(e for _,_,e in row)-bw*(len(row)-1))/2; y=40+z+r*z*1.42
        for i,t,e in row:
            if i==akt: d.rounded_rectangle((x-18,y-z*.96,x+e+18,y+z*.32),22,fill=CEH)
            yazk(d,x,y,t,z,i==akt); x+=e+bw
    return np.array(kolge(im,9,150))
def yazk(d,x,y,s,z,a):
    A,B=font('k',z)
    for ch in s: f=B if 0x100<=ord(ch)<0x2b0 and ch!='ı' else A; d.text((x,y),ch,font=f,fill=AG,anchor='ls',stroke_width=0 if a else 7,stroke_fill=QR); x+=d.textlength(ch,font=f)
    if not a:
        pass
PY=1390
# altyazılar: (orijinal başlanğıc, son, mətn, ikon)
ALT=MT_['ALT']
A2=[]
for a,b,m,ic in ALT:
    q=m.split(); u=np.cumsum([0]+[len(x)+2 for x in q]); u=yer(a)+(b-a)*u/u[-1]; ims=[alt(m,i) for i in range(len(q))]; e0=u[-1]+.12; A2.append((u,ims,e0,ic,ims[0].shape[0]))
# etiketlər: (orijinal vaxt, uzunluq, mətn, ikon)
ET=MT_['ET']
def etiket(m,ic,z=54):
    a=lent(m,z=z,reng=AG,yc=QR); i=ik(ic,150); h,w=a.shape[:2]; im=Image.new('RGBA',(w+110,max(h,210))); im.paste(Image.fromarray(a),(110,(im.height-h)//2)); im.alpha_composite(Image.fromarray(i),(0,(im.height-210)//2)); return np.array(im)
Q=[(baslik([(MT_['bas1'],270,AG),(MT_['bas2'],330,(255,92,160,255))]),0.12,b0+.45,1460,'b')]
Q+=[(etiket(m,ic),yer(t),u,PY+30,'l') for t,u,m,ic in ET]
Q+=[(baslik([(MT_['son1'],230,AG),(MT_['son2'],300,(255,92,160,255))]),bas[-1]+.1,SON,960,'b')]
# sərbəst ikonlar: (montaj vaxtı, uzunluq, ikon, ölçü, x, y)
ST=[(.25,b0-.1,'buildings',230,250,1060),(.45,b0-.3,'video-camera',200,840,1060),(yer(8.0),.75,'fork-knife',190,190,1180),(yer(44.2),2.0,'confetti',200,880,1240),(yer(73.5),2.2,'confetti',230,220,1300),(yer(73.9),1.8,'sparkle',190,860,1300),(bas[-1]+.35,SON,'hand-waving',240,540,490)]
def test3():   # ikonlu lövhə
    im=Image.new('RGBA',(980,330)); d=ImageDraw.Draw(im); d.rounded_rectangle((40,40,940,290),46,fill=AG); yaz(d,84,185,MT_['lovhe'],'k',84,QR); return np.array(kolge(im))
T3=(test3(),yer(25.85),3.3,PY+20,'l'); T3I=[(yer(25.9),'test-tube',490),(yer(26.6),'drop',660),(yer(28.0),'stethoscope',830)]
# yuxarıda mərhələ paneli
AD=MT_['AD']; HV=[yer(25.0),yer(30.3),yer(32.0),yer(48.0)]; HA,HB=yer(16.9),bas[-1]-.1
def panel(v):
    im=Image.new('RGBA',(W,310)); d=ImageDraw.Draw(im); d.rounded_rectangle((50,30,1030,275),52,fill=(24,20,24,215))
    for x,m in ((172,MT_['m1']),(662,MT_['m2'])): yaz(d,x-en(m,'k',32)/2,254,m,'k',32,(255,140,186,255))
    d.line((294,214,294,258),fill=(120,112,120,255),width=3)
    for i,(m,ic) in enumerate(AD):
        x=172+i*245; on=i<v; 
        if i<3: d.line((x+62,96,x+183,96),fill=CEH if i<v-1 else (120,112,120,255),width=8)
        d.ellipse((x-50,46,x+50,146),fill=CEH if on else (78,72,80,255)); c=Image.fromarray(ik(ic+'-sade',58)); im.alpha_composite(c,(x-59,37)); 
        if i==0 and v>0: im.alpha_composite(Image.fromarray(ik('check',44)),(x+2,82))
        w=en(m,'k',38); yaz(d,x-w/2,192,m,'k',38,AG if on else (170,162,170,255))
    return np.array(im)
PN=[panel(v) for v in range(5)]
def el(t,d=.5):
    t/=d; return 0 if t<=0 else 1 if t>1.6 else 1-np.exp(-5*t)*np.cos(8*t)
def ust(f,im,cx,cy,c=1.,s=1.,r=0.):   # im-i mərkəzi (cx,cy) olmaqla üstünə qoyur
    if c<=0 or s<.04: return
    if r: h,w=im.shape[:2]; im=cv2.warpAffine(im,cv2.getRotationMatrix2D((w/2,h/2),r,1),(w,h))
    if abs(s-1)>.004: im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    h,w=im.shape[:2]; x,y=int(cx-w/2),int(cy-h/2); x0,x1,y0,y1=max(0,x),min(W,x+w),max(0,y),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    im=im[y0-y:y1-y,x0-x:x1-x]; al=im[:,:,3:].astype(np.float32)*(c/255); f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-al)+im[:,:,2::-1]*al).clip(0,255).astype(np.uint8)
HL=np.zeros((420,420,4),np.uint8); HL[:,:,:3]=255; _h=np.zeros((420,420),np.uint8); cv2.circle(_h,(210,210),190,255,9,cv2.LINE_AA); HL[:,:,3]=_h
def halqa(f,x,y,t):
    if 0<t<.5: q=t/.5; ust(f,HL,x,y,.75*(1-q),.42+.75*(1-(1-q)**3))
def gz(t,a,u): return min(1,(t-a)/.1,(a+u-t)/.14)
def qoy(f,q,t):
    im,a,u,cy,tip=q
    if a<=t<a+u: k=el(t-a,.45); ust(f,im,W/2,cy,gz(t,a,u),.3+.7*k if tip=='b' else k)
def hamisi(f,t):
    if HA<=t<HB:
        v=sum(t>=x for x in HV[:3]); k=el(t-HA,.6); ust(f,PN[v],W/2,-140+375*k,min(1,(HB-t)/.2))
        for i,x in enumerate(HV):
            if 0<=t-x<.7: ust(f,ik(AD[i][1]+'-sade',58),172+i*245,235-155+96,1,1+1.1*np.sin(np.pi*(t-x)/.7))
    for q in Q: qoy(f,q,t)
    qoy(f,T3,t)
    for a,ic,x in T3I:
        if a<=t<T3[1]+T3[2]: ust(f,ik(ic,130),x,T3[3],gz(t,a,T3[1]+T3[2]-a),el(t-a),-16*np.exp(-9*(t-a)))
    for u,ims,e0,ic,h in A2:
        if u[0]<=t<e0:
            i=min(len(ims)-1,int(np.searchsorted(u,t,'right'))-1); k=el(t-u[0],.35); ust(f,ims[i],W/2,PY+h/2-60,gz(t,u[0],e0-u[0]),.85+.15*k); halqa(f,W/2,PY-150,t-u[0]-.1); ust(f,ik(ic,176),W/2,PY-150,gz(t,u[0],e0-u[0]),el(t-u[0]-.08),-16*np.exp(-9*(t-u[0])))
    for a,u,ic,z,x,y in ST:
        if a<=t<a+u: ust(f,ik(ic,z),x,y+10*np.sin(t*3+x),gz(t,a,u),el(t-a),-16*np.exp(-9*(t-a)))
def kadrlar(a,m):
    f,o=(('s1',0) if a<KES else ('s2',KES)); p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(0,a-o):.3f}','-i',str(S/f'{f}.mp4'),'-frames:v',str(m),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); son=None
    for _ in range(m):
        b=p.stdout.read(720*1280*3)
        if len(b)==720*1280*3: son=np.frombuffer(b,np.uint8).reshape(1280,720,3)
        yield son
    p.stdout.close(); p.wait()
lu=lambda g:(np.linspace(0,1,256)**(1/g)*255).astype(np.uint8)
X=np.arange(256)/255.; EY=(255*np.clip(X+.045*np.sin(2*np.pi*(X-.5))*-1*-1-.05*np.clip(X-.8,0,1),0,1)).astype(np.uint8)
D_=1.10; YK=np.array([.114,.587,.299]); MT=(np.diag([.975,1.0,1.02])@(D_*np.eye(3)+(1-D_)*np.tile(YK,(3,1)))).astype(np.float32)
def reng(f,g): return cv2.transform(cv2.LUT(f,EY[lu(g)]),MT)
def ana_yer(f):   # çəhrayı şərf + qırmızı saç mərkəzi (yaxınlaşma üçün)
    h=cv2.cvtColor(f[::8,::8],cv2.COLOR_BGR2HSV); m=((h[:,:,0]>160)|(h[:,:,0]<4))&(h[:,:,1]>75)&(h[:,:,2]>45); ys,xs=np.where(m); return (xs.mean()*8,ys.mean()*8-90) if len(xs)>150 else (360,560)
def sehne(yalniz=None):
    j=0; son=None
    for i,(a,b,z,_) in enumerate(SEQ):
        if yalniz is not None and i not in yalniz: j+=n[i]; continue
        px=None; g=None
        for k,f in enumerate(kadrlar(a,n[i])):
            t=j/F; j+=1; x,y=ana_yer(f); px=(x,y) if px is None else (px[0]*.94+x*.06,px[1]*.94+y*.06)
            med=np.median(cv2.cvtColor(f[300:1100:6,::6],cv2.COLOR_BGR2GRAY)); h_=np.clip((95/max(med,20))**.55,1.0,1.75); g=h_ if g is None else g*.9+h_*.1
            s=z*(1+.035*k/n[i]); w,h=720/s,1280/s; x0=np.clip(px[0]-w/2,0,720-w); y0=np.clip(px[1]+60-h/2,0,1280-h)
            M=np.float32([[W/w,0,-x0*W/w],[0,H/h,-y0*H/h]]); r=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); r=reng(r,g); r=cv2.addWeighted(r,1.4,cv2.GaussianBlur(r,(9,9),2.0),-.4,0)
            if i==len(GIR) and k<5: r=cv2.addWeighted(r,1-(1-k/5)*.6,np.full_like(r,255),(1-k/5)*.6,0)
            q=(k-n[i]+6)/5 if i==KC else (5-k)/5 if i==KC+1 else 0   # ön kameraya keçid: sürətli yana sovrulma
            if q>0: q=min(1,q); r=np.roll(cv2.blur(r,(int(20+330*q),1)),int((-1 if i==KC else 1)*420*q*q),1)
            son=r; yield t,r
    if yalniz is None or len(SEQ)-1 in yalniz:
        b=cv2.GaussianBlur(son,(0,0),22)*.55
        for k in range(round(SON*F)): e=min(1,k/8); yield j/F,(son*(1-e)+b*e)*min(1,(SON*F-k)/10); j+=1
def bitir(t,f):
    f=np.array(f).clip(0,255).astype(np.uint8); hamisi(f,t); return f
def ses():
    raw=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-af','highpass=f=110,lowpass=f=11000,afftdn=nr=14:nf=-32:tn=1,acompressor=threshold=-24dB:ratio=3.5:attack=8:release=160:makeup=5,dynaudnorm=f=250:g=11:m=6','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; a=np.frombuffer(raw,np.float32); N=int(UZ*SR); v=np.zeros(N+SR); 
    for i,(A,B,_,s) in enumerate(SEQ):
        if not s: continue
        y=a[int(A*SR):int(A*SR)+int(n[i]/F*SR)].copy(); r=int(.018*SR); y[:r]*=np.linspace(0,1,r); y[-r:]*=np.linspace(1,0,r); p=int(bas[i]*SR); v[p:p+len(y)]+=y
    v=v[:N]; m=np.zeros(N+4*SR); hz=lambda q:440*2**((q-69)/12); rg=np.random.default_rng(3)
    def nota(q,u,g,p):
        t=np.arange(int(u*SR))/SR; f=hz(q); y=(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*5)+.15*np.sin(6*np.pi*f*t)*np.exp(-t*9))*np.exp(-t*2.6)*np.minimum(1,t/.006)*g; i=int(p*SR); y=y[:max(0,len(m)-i)]; m[i:i+len(y)]+=y
    te=np.arange(int(.3*SR))/SR; kik=np.sin(2*np.pi*(50*te+5*(1-np.exp(-te*30))))*np.exp(-te*11); sh=np.diff(rg.normal(size=int(.05*SR)+1))*np.linspace(1,0,int(.05*SR))**3
    AK=[(57,60,64,67),(53,57,60,64),(48,55,59,64),(55,59,62,67)]; v8=60/104/2
    for k in range(int(UZ/v8)):
        p=k*v8; ak=AK[k//8%4]
        if k%8 in (0,3,6): [nota(q,1.4,.13,p) for q in ak]; nota(ak[0]-12,.9,.3,p)
        if k%2: nota(ak[(k*3)%4]+12,.7,.09,p)
        for y,g,o in ((kik,.5,k%8 in (0,5)),(sh,.10,k%2==1)):
            if o: i=int(p*SR); m[i:i+len(y)]+=y*g
    m=m[:N]; e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,'same')[::480]); e=np.interp(np.arange(N),np.arange(len(e))*480,np.convolve(e,np.ones(30)/30,'same')); m*=.62*(1-.70*np.clip(e/.06,0,1)); m[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))
    def vuh(p,g=.22):
        L=int(.4*SR); y=np.convolve(rg.normal(size=L),np.ones(9)/9,'same')*np.sin(np.linspace(0,np.pi,L))**3*g; i=max(0,int((p-.2)*SR)); y=y[:N-i]; m[i:i+len(y)]+=y
    def pop(p):
        t=np.arange(int(.09*SR))/SR; y=np.sin(2*np.pi*(520*t+2600*t*t))*np.exp(-t*45)*.17; i=int(p*SR); m[i:i+len(y)]+=y[:N-i]
    [vuh(b) for b in bas[1:len(GIR)+1]]; vuh(bas[-1]); vuh(bas[KC+1],.4); [pop(x) for x in sorted({round(y,2) for y in [q[1] for q in Q[1:-1]]+[q[0][0] for q in A2]+[q[0] for q in ST]+[q[0] for q in T3I]+HV})]
    x=v*1.0+m; x/=max(1,abs(x).max()); w=wave.open(str(S/'m.wav'),'wb'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((x*32000).astype(np.int16).tobytes()); w.close()
KOD=['-c:v','libx264','-crf','20','-preset','fast','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-g','60']
def bol(k):   # planları kadr sayına görə k hissəyə bölür
    c=np.cumsum(n); return [[i for i in range(len(n)) if int((c[i]-n[i]/2)*k/c[-1])==j] for j in range(k)]
if __name__=='__main__':
    if len(sys.argv)>4 and sys.argv[4].isdigit():   # işçi proses
        cv2.setNumThreads(1); z=int(sys.argv[4]); bx=len(sys.argv)>5; L=[]
        if not bx: p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-threads','2',*KOD,str(S/f'h{z}.mp4')],stdin=subprocess.PIPE)
        for t,f in sehne(bol(4)[z]):
            if bx:
                if round(t*F)%36==22: L.append(cv2.resize(bitir(t,f),(243,432),interpolation=cv2.INTER_AREA))
            else: p.stdin.write(bitir(t,f).tobytes())
        if bx: np.save(S/f'b{z}.npy',np.array(L))
        else: p.stdin.close(); sys.exit(p.wait())
        sys.exit()
    print('uzunluq',round(UZ,1),flush=True)
    ps=[subprocess.Popen([sys.executable,__file__,*sys.argv[1:4],str(i),*(['bak'] if BAK else [])]) for i in range(4)]
    if not BAK: ses()
    if any([q.wait() for q in ps]): sys.exit('XƏTA')
    if BAK:
        L=[x for i in range(4) for x in np.load(S/f'b{i}.npy')]
        while len(L)%14: L.append(L[-1]*0)
        cv2.imwrite(OUT,np.vstack([np.hstack(L[i:i+14]) for i in range(0,len(L),14)]))
    else:
        (S/'l.txt').write_text(''.join(f"file 'h{i}.mp4'\n" for i in range(4)))
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',str(S/'l.txt'),'-i',str(S/'m.wav'),'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',OUT],check=True); print('HAZIR')
