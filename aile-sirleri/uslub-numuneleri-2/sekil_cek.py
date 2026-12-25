# SDXL (Hyper-SD) OpenVINO, mərhələli: yaddaşda eyni anda yalnız bir model
import sys,time,json,gc,resource
from pathlib import Path
import numpy as np, openvino as ov, torch
from transformers import CLIPTokenizer
from diffusers import LCMScheduler
from PIL import Image
R=Path(__file__).parent; M=R/'m/sdxl'; (R/'o').mkdir(exist_ok=True)
w,h,steps=map(int,sys.argv[1:4]); jobs=json.load(open(sys.argv[4])); core=ov.Core()
cfg={"INFERENCE_PRECISION_HINT":"bf16","PERFORMANCE_HINT":"LATENCY"}; mem=lambda:round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,1)
def yukle(ad,shape=None,c=cfg):
    m=core.read_model(M/ad/'openvino_model.xml')
    if shape: m.reshape({i:shape(i) for i in m.inputs})
    k=core.compile_model(m,'CPU',c); del m; gc.collect(); return k
def emb(ad,tok):
    t=CLIPTokenizer.from_pretrained(M/tok); k=yukle(ad,c={}); o=[]
    for _,p,_ in jobs:
        r=k({k.inputs[0]:t(p,padding='max_length',max_length=77,truncation=True,return_tensors='np').input_ids}); d={}
        for q,v in r.items():
            for n in q.get_names(): d[n]=v.copy()
        o.append(d)
    return o
A=emb('text_encoder','tokenizer'); B=emb('text_encoder_2','tokenizer_2'); gc.collect()
hs=lambda d:d[sorted((n for n in d if n.startswith('hidden_states')),key=lambda n:int(n.split('.')[1]))[-2]]
pooled=lambda d:d.get('text_embeds',d.get('pooler_output'))
t=time.time(); lh,lw=h//8,w//8
sh={'sample':[1,4,lh,lw],'timestep':[1],'encoder_hidden_states':[1,77,2048],'text_embeds':[1,1280],'time_ids':[1,6],'timestep_cond':[1,256]}
raw=core.read_model(M/'unet/openvino_model.xml'); ad=[i.get_any_name() for i in raw.inputs]; raw.reshape({n:(sh[n] if n!='timestep' else ([] if raw.input(n).partial_shape.rank.get_length()==0 else [1])) for n in ad}); u=core.compile_model(raw,'CPU',cfg); del raw; gc.collect(); print('unet',round(time.time()-t),'s',mem(),'GB',flush=True)
sc=LCMScheduler.from_pretrained(M/'scheduler'); L=[]
for i,(n,_,seed) in enumerate(jobs):
    t=time.time(); G=torch.Generator().manual_seed(seed); x=torch.randn(1,4,lh,lw,generator=G)
    if steps==1: sc.set_timesteps(timesteps=[800])
    else: sc.set_timesteps(steps)
    e=np.concatenate([hs(A[i]),hs(B[i])],-1)
    for q in sc.timesteps:
        inp={'sample':x.numpy(),'timestep':np.array(q.item() if u.input('timestep').partial_shape.rank.get_length()==0 else [q.item()],dtype=u.input('timestep').element_type.to_dtype()),'encoder_hidden_states':e,'text_embeds':pooled(B[i]),'time_ids':np.array([[h,w,0,0,h,w]],dtype=np.float32)}
        y=u({k:v for k,v in inp.items() if k in ad})[0]; x=sc.step(torch.from_numpy(y.copy()),q,x,generator=G).prev_sample
    L.append(x.numpy()/.13025); print(n,round(time.time()-t,1),'s',flush=True)
del u; gc.collect(); t=time.time(); v=yukle('vae_decoder',lambda i:[1,4,lh,lw],{"INFERENCE_PRECISION_HINT":"f32"})
for (n,_,_),z in zip(jobs,L):
    im=v(z)[0][0].transpose(1,2,0); Image.fromarray((np.clip(im/2+.5,0,1)*255).astype('uint8')).save(R/'o'/f'{n}.png')
print('vae',round(time.time()-t),'s',mem(),'GB')
