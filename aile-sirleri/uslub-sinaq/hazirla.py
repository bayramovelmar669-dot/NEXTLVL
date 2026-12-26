"""AI şəkillərdən kollaj hissələri: fon kəsmə (BiRefNet), stiker kənarı, qrafit ailə şəkli."""
import sys,numpy as np,cv2,openvino as ov
from pathlib import Path
O,M,D=Path(sys.argv[1]),sys.argv[2],Path(__file__).parent/'s'
net=ov.Core().compile_model(M,'CPU'); r=np.random.default_rng(1)
def leke(a):   # burundakı qırmızı ləkə
    l=cv2.cvtColor(a,cv2.COLOR_BGR2LAB); f=np.zeros(a.shape[:2],np.uint8); m=(l[:,:,1]>158).astype(np.uint8); f[225:290,300:420]=m[225:290,300:420]; return cv2.inpaint(a,cv2.dilate(f,np.ones((7,7))),5,cv2.INPAINT_TELEA)
def kes(ad,y1=None,ust=0):
    a=cv2.imread(str(O/f'{ad}.png'))
    if ad=='oglan': a=leke(a)
    if y1: a=a[ust:y1]
    q=cv2.resize(a,(1024,1024))[:,:,::-1]/255.; t=((q-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    m=1/(1+np.exp(-net(t)[0][0,0])); m=cv2.resize(m,(a.shape[1],a.shape[0])); m=np.clip((m-.35)/.4,0,1); n,l,st,_=cv2.connectedComponentsWithStats((m>.3).astype(np.uint8)); 
    if n>2: m*=cv2.dilate((l==1+np.argmax(st[1:,4])).astype(np.uint8),np.ones((5,5)))
    return a.astype(np.float32),m.astype(np.float32)
def qirp(a,m,p=0):
    ys,xs=np.where(m>.2); s=np.s_[max(ys.min()-p,0):ys.max()+1+p,max(xs.min()-p,0):xs.max()+1+p]; return a[s],m[s]
def yaz(n,a,m): cv2.imwrite(str(D/n),np.dstack([np.clip(a,0,255),m*255]).astype(np.uint8))
def stiker(n,a,m,alt=True):   # rəngli variant ağ kağız kənarı ilə, _q variantı ağ-qara
    a,m=qirp(a,m); p=26; b=0 if alt else p; A=cv2.copyMakeBorder(a,p,b,p,p,cv2.BORDER_REPLICATE); X=cv2.copyMakeBorder(m,p,b,p,p,cv2.BORDER_REPLICATE if False else cv2.BORDER_CONSTANT,value=0)
    if alt: X[-1:]=X[-2:-1]
    e=cv2.GaussianBlur(cv2.dilate(X,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))),(0,0),1.2); c=A*X[:,:,None]+np.array([226,240,246])*(1-X[:,:,None]); yaz(f'{n}.png',(c-128)*1.08+128,e)
    g=cv2.cvtColor(np.clip(A,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(2.2,(6,6)).apply(g).astype(np.float32); g=np.clip((g-118)*1.18+124+r.normal(0,5,g.shape),0,255); yaz(f'{n}_q.png',np.dstack([g]*3),cv2.erode(X,np.ones((3,3)))); return a,m
K={}
for n,f,y,al in (('ata','ata2',None,1),('ana','ana',760,1),('oglan','oglan',560,1),('ogul','ogul1',None,1),('qiz','qiz1',None,1),('qovluq','qovluq',None,0),('lampa','lampa',None,0),('saat','saat',None,0)): K[n]=stiker(n,*kes(f,y),bool(al))
c=cv2.imread(str(O/'cerceve.png')).astype(np.float32); H,W=c.shape[:2]; c=c[int(.13*H):int(.915*H),int(.07*W):int(.93*W)]; m=np.ones(c.shape[:2],np.float32); lx=c.shape[1]
cv2.fillPoly(c,[np.array([[lx-250,0],[lx-140,0],[lx,140],[lx,250]])],(22,18,20)); yaz('cerceve.png',c,m); g=cv2.cvtColor(c.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY); yaz('cerceve_q.png',np.dstack([g]*3).astype(np.float32),m)
# ailə şəkli
PW,PH=900,1120; kag=np.full((PH,PW),244,np.float32)+cv2.GaussianBlur(r.normal(0,14,(PH,PW)).astype(np.float32),(0,0),1.2)
def eskiz(a):
    g=cv2.cvtColor(a.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(2,(6,6)).apply(g); b=cv2.GaussianBlur(255-g,(0,0),11); d=np.minimum(255,g.astype(np.float32)*255/(256-b.astype(np.float32))); return np.clip(d*.72+g*.33-8,0,255)
def portret(pz):
    p=kag.copy(); q=[]
    for n,cx,top,h in (('ata',300,60,980),('ana',610,120,900),('oglan',215,640,640),('qiz',655,470,860)):
        a,m=K[n]; s=h/a.shape[0]; 
        if n=='oglan': s*=.82
        a=cv2.resize(a,None,fx=s,fy=s); m=cv2.resize(m,(a.shape[1],a.shape[0])); e=eskiz(a); hh,ww=e.shape
        # cizgi teksturu
        yy,xx=np.mgrid[:hh,:ww]; ht=np.sin((xx+yy)*.9+r.normal(0,.5,e.shape))*9; e=np.clip(e+ht*(e<215),0,255)
        k=cv2.Canny((m*255).astype(np.uint8),60,120); e=np.where(cv2.GaussianBlur(k,(3,3),0)>60,70,e)
        x0=cx-ww//2; ya,yb=top,min(PH,top+hh); xa,xb=max(0,x0),min(PW,x0+ww); mm=m[:yb-ya,xa-x0:xb-x0]; p[ya:yb,xa:xb]=p[ya:yb,xa:xb]*(1-mm)+np.minimum(kag[ya:yb,xa:xb],e[:yb-ya,xa-x0:xb-x0])*mm
        q.append((n,x0,top,ww,hh))
    f=np.clip((np.mgrid[:PH,:PW][0]-PH+150)/130.,0,1); p=p*(1-f)+kag*f
    fx,fy=655,470+int(860*.27)
    if pz:
        b=cv2.GaussianBlur(p,(0,0),17); ov_=np.zeros_like(p); 
        for i in range(34):
            y=fy+r.integers(-120,120); x=fx+r.integers(-45,45); L=r.integers(60,115); cv2.line(ov_,(int(x-L),int(y+L*.35)),(int(x+L),int(y-L*.35)),float(r.uniform(.4,1)),int(r.integers(8,24)))
        ov_=cv2.GaussianBlur(ov_,(0,0),3); mk=np.zeros_like(p); cv2.ellipse(mk,(fx,fy),(92,128),0,0,360,1,-1); mk=cv2.GaussianBlur(mk,(0,0),14); p=p*(1-mk)+(b*.55+110*.45)*mk; z=np.clip(ov_*mk*1.1,0,.92); p=p*(1-z)+240*z
    return p
for n,z in (('sekil',1),('sekil_t',0)):
    p=portret(z); yaz(f'{n}.png',np.dstack([p*.93,p*.985,p]),np.ones_like(p))
for n in ('otaq','otaq2','masa'):
    a=cv2.imread(str(O/f'{n}.png'))
    if n=='otaq': a=a[:560,:470]
    cv2.imwrite(str(D/f'{n}.jpg'),cv2.resize(a,(1500,int(1500*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_CUBIC),[1,88])
