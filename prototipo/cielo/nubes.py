# Nubes propias del portafolio (cúmulos con volumen). Uso: python nubes.py carpeta_salida
import sys,numpy as np
from PIL import Image,ImageFilter
L=np.array([-.5,-.72,.48]);L/=np.linalg.norm(L)
STOPS=np.array([0,.28,.55,.8,1]);COL=np.array([[104,150,212],[143,184,232],[196,221,246],[243,250,255],[255,255,255]],float)
def cloud(W,H,blobs,seed,n=26):
    r=np.random.default_rng(seed);S=[]
    for bx,by,br in blobs:
        B=(bx*W,by*H,br*W)
        for k in range(n):                       # bultos medianos sobre cada bulto grande
            a=r.uniform(0,2*np.pi);u=r.uniform(0,1)**.5
            v=np.array([np.cos(a)*u,np.sin(a)*u*.9,np.sqrt(max(0,1-u*u))]);m=B[2]*r.uniform(.26,.5)
            c=(B[0]+v[0]*B[2]*.82,B[1]+v[1]*B[2]*.82,v[2]*B[2]*.8)
            for j in range(34):                  # y bultitos sobre los medianos
                a=r.uniform(0,2*np.pi);q=r.uniform(0,1)**.5
                w=np.array([np.cos(a)*q,np.sin(a)*q,np.sqrt(max(0,1-q*q))]);s=m*r.uniform(.16,.42)
                S.append((c[0]+w[0]*m*.9,c[1]+w[1]*m*.9,c[2]+w[2]*m*.9+by*W*.35,s,v,w))
    S.sort(key=lambda t:t[2])
    rgb=np.zeros((H,W,3));A=np.zeros((H,W))
    for x,y,z,s,v,w in S:
        if y-s>.93*H: continue
        x0,x1,y0,y1=int(max(0,x-s)),int(min(W,x+s+1)),int(max(0,y-s)),int(min(H,y+s+1))
        if x1<=x0 or y1<=y0: continue
        Y,X=np.mgrid[y0:y1,x0:x1];dx=(X-x)/s;dy=(Y-y)/s;d=dx*dx+dy*dy
        nz=np.sqrt(np.clip(1-d,0,1));l=(dx*L[0]+dy*L[1]+nz*L[2])
        t=.46+.22*(v@L)+.2*(w@L)+.2*l-.34*max(0,y/H-.5)
        t=np.clip(t,0,1);c=np.stack([np.interp(t,STOPS,COL[:,k]) for k in range(3)],-1)
        a=np.clip((1-np.sqrt(d))*2.6,0,1)*.9;a=a[...,None]
        rgb[y0:y1,x0:x1]=rgb[y0:y1,x0:x1]*(1-a)+c*a;A[y0:y1,x0:x1]=1-(1-A[y0:y1,x0:x1])*(1-a[...,0])
    rgb/=np.maximum(A,1e-3)[...,None]
    yy=np.linspace(0,1,H)[:,None];A=A*np.clip((.96-yy)/.3,0,1)**.8   # la base se deshace en el aire
    im=Image.fromarray(np.dstack([np.clip(rgb,0,255),A*255]).astype('uint8'),'RGBA')
    return im.resize((W//2,H//2),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5))
out=sys.argv[1]
C={'a':(3200,1800,[(.5,.36,.13),(.4,.5,.14),(.6,.5,.13),(.27,.6,.11),(.73,.6,.12),(.5,.66,.15),(.15,.72,.08),(.85,.72,.08),(.36,.72,.12),(.64,.74,.12)],7),
'b':(2800,1500,[(.36,.4,.13),(.5,.52,.13),(.24,.58,.11),(.64,.56,.11),(.78,.66,.09),(.13,.7,.07),(.42,.7,.12),(.6,.72,.11),(.89,.74,.055)],21),
'c':(1600,760,[(.45,.44,.12),(.6,.52,.1),(.32,.56,.09),(.73,.62,.07),(.2,.66,.06),(.49,.6,.09),(.84,.68,.045)],5)}
for k,(W,H,b,s) in C.items():
    i=cloud(W,H,b,s);b=i.getchannel('A').point(lambda v:255*(v>3)).getbbox();i=i.crop(b);i.save(f'{out}/nube-{k}.webp',quality=86,method=6);print(k,i.size)
