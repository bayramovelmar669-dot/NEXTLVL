import subprocess,io,numpy as np,cv2,openvino as ov
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
R=Path(__file__).parent; D=Path('/home/user/NEXTLVL/aile-sirleri/uslub-numuneleri-2'); Y=Path.home()/'.kasaba-ajani/yazi'
def ft(n,z):
    t=TTFont(Y/n); t.flavor=None; b=io.BytesIO(); t.save(b); b.seek(0); return ImageFont.truetype(b,z)
def yaz(d,x,y,s,z,c,orta=False):
    A,B=ft('montserrat-latin-800-normal.woff2',z),ft('montserrat-latin-ext-800-normal.woff2',z); f=[(ch,B if ch in 'əƏşŞğĞİ' else A) for ch in s]
    if orta: x-=sum(d.textlength(c_,font=k) for c_,k in f)/2
    for ch,k in f: d.text((x,y),ch,font=k,fill=c,anchor='ls',stroke_width=4,stroke_fill='#17131c'); x+=d.textlength(ch,font=k)
L=[('yagli-1','Yağlı boya'),('akvarel-1','Akvarel'),('quas-1','Quaş, kitab illüstrasiyası'),('noir-1','Rəngli qrafik roman'),('kino-1','Kino kadrı'),('kolge-1','Kölgə teatrı')]
im=Image.new('RGB',(3*600+4*30,2*(1050+80)+40),'#17131c'); d=ImageDraw.Draw(im)
for i,(f,n) in enumerate(L):
    p=Image.open(R/'o'/f'{f}.png').convert('RGB'); p.save(D/f'{i+1}-{f[:-2]}.jpg',quality=93); x=30+(i%3)*630; y=30+(i//3)*1130; im.paste(p.resize((600,1050),Image.LANCZOS),(x,y)); yaz(d,x+4,y+1105,f'{i+1}. {n}',36,'#f6e7c8')
im.save(D/'0-muqayise.jpg',quality=92)
net=ov.Core().compile_model(str(R/'m/da/m.onnx'),'CPU'); W,H,F=1080,1920,30
v=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(D/'hereket-numunesi.mp4')],stdin=subprocess.PIPE)
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); r=np.random.default_rng(2); toz=r.random((60,5))
for f,n in (L[2],L[0],L[3],L[4]):
    a=cv2.imread(str(R/'o'/f'{f}.png')); q=cv2.resize(a,(518,910)); t=((q[:,:,::-1]/255.-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    z=net(t)[0][0]; z=(z-z.min())/(z.max()-z.min()); w=int(a.shape[0]*W/H); o=(a.shape[1]-w)//2; big=cv2.resize(a[:,o:o+w],(W,H),interpolation=cv2.INTER_LANCZOS4)
    z=cv2.resize(z,(a.shape[1],a.shape[0]))[:,o:o+w]; z=cv2.GaussianBlur(cv2.dilate(cv2.resize(z,(W,H)),np.ones((17,17))),(0,0),9)
    hsv=cv2.cvtColor(big,cv2.COLOR_BGR2HSV); isiq=cv2.GaussianBlur(((hsv[:,:,2]>205)&(hsv[:,:,0]<28)&(hsv[:,:,1]>70)).astype(np.float32),(0,0),70)[:,:,None]; isiq/=max(isiq.max(),1e-3)
    lb=Image.new('RGBA',(W,H)); yaz(ImageDraw.Draw(lb),W/2,1760,n,62,'#ffe9b8',True); lb=np.array(lb); la=lb[:,:,3:]/255.; lc=lb[:,:,2::-1]
    N=int(3.2*F)
    for i in range(N):
        k=i/N; e=k*k*(3-2*k); s=1.05+.07*e; dx=(e-.5)*64; dy=(.5-e)*20; zs=s+z*.05*e
        fr=cv2.remap(big,(gx-W/2)/zs+W/2+dx*(z-.45),(gy-H/2)/zs+H/2+dy*(z-.45),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        fl=.10+.07*np.sin(i*.9)+.05*np.sin(i*.37+1); fr*=1+isiq*fl*np.array([.5,.9,1.3])
        ov_=np.zeros((H//2,W//2),np.float32)
        for x,y,u,c,b in toz: cv2.circle(ov_,(int(((x+.02*np.sin(i*.03+c*9)+i*.0004*u)%1)*W/2),int(((y-i*.0009*(.4+u))%1)*H/2)),1+int(b*2),float(.25+.35*np.sin(i*.08+c*6)**2),-1)
        fr+=cv2.resize(cv2.GaussianBlur(ov_,(0,0),1.6),(W,H))[:,:,None]*np.array([120,190,235]); fr*=min(1,i/6,(N-1-i)/6+.0)
        fr=fr*(1-la)+lc*la; v.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
v.stdin.close(); v.wait(); print('ok')
