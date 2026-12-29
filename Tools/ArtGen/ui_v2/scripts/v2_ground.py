"""Painted battle grounds: four interchangeable 8x8-unit tiles per stage (any tile fits next to any other). v2_ground.py <outdir> [forest swamp frost]"""
import sys,os; import numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as ndi
D=sys.argv[1]; WANT=sys.argv[2:] or ["forest","swamp","frost"]; os.makedirs(D,exist_ok=True); N=1024; BAND=70; Q=2; M=N*Q; V=4
C=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def nz(r,sy,sx,n=N): a=ndi.gaussian_filter(r.standard_normal((n,n)),(sy,sx),mode="wrap"); return a/a.std()
yy,xx=np.mgrid[0:N,0:N]; ed=np.minimum.reduce([yy,xx,N-1-yy,N-1-xx])/N; EW=np.clip(1-(ed-.072)/.17,0,1); EW=EW*EW*(3-2*EW)      # 1 at the borders (shared), 0 inside (own)
def mix(shared,own): m=shared*EW+own*(1-EW); return m/np.sqrt(EW**2+(1-EW)**2)
class P:                                        # painter with wrap-around strokes at 2x
    def __init__(s,a): s.im=Image.fromarray(np.clip(a,0,255).astype("uint8")).resize((M,M),Image.BICUBIC); s.d=ImageDraw.Draw(s.im)
    def dots(s,pts,rad,col):
        col=tuple(int(np.clip(v,0,255)) for v in col); x0,x1=min(p[0] for p in pts)-rad.max(),max(p[0] for p in pts)+rad.max(); y0,y1=min(p[1] for p in pts)-rad.max(),max(p[1] for p in pts)+rad.max()
        for ox in (-N,0,N):
            if x1+ox<0 or x0+ox>N: continue
            for oy in (-N,0,N):
                if y1+oy<0 or y0+oy>N: continue
                for (x,y),r in zip(pts,rad): X,Y,R=(x+ox)*Q,(y+oy)*Q,r*Q; s.d.ellipse((X-R,Y-R,X+R,Y+R),fill=col)
    def blade(s,x,y,L,w,a,col,bend=0.,tip=.35):
        n=max(8,int(L/2.2)); t=np.linspace(0,1,n); A=a+bend*t; px=x+np.cumsum(np.sin(A))*L/n; py=y-np.cumsum(np.cos(A))*L/n; r=w/2*np.clip(np.minimum(.55+1.6*t,1),0,1)*(1-(1-tip)*np.clip((t-.45)/.55,0,1)**1.4); s.dots(list(zip(px,py)),r,col)
    def oval(s,x,y,rx,ry,col,rot=0.):
        th=np.linspace(0,2*np.pi,26); X=x+rx*np.cos(th)*np.cos(rot)-ry*np.sin(th)*np.sin(rot); Y=y+rx*np.cos(th)*np.sin(rot)+ry*np.sin(th)*np.cos(rot); col=tuple(int(np.clip(v,0,255)) for v in col)
        for ox in (-N,0,N):
            for oy in (-N,0,N):
                if X.max()+ox<0 or X.min()+ox>N or Y.max()+oy<0 or Y.min()+oy>N: continue
                s.d.polygon([((a+ox)*Q,(b+oy)*Q) for a,b in zip(X,Y)],fill=col)
    def out(s): return s.im.resize((N,N),Image.LANCZOS)
def spots(r,n,gap,border):                      # poisson-ish points; border=True: only near the edge, False: only inside
    pts=[]
    for _ in range(n*60):
        if len(pts)>=n: break
        x,y=r.uniform(0,N,2); e=min(x,y,N-x,N-y)
        if (e<BAND)!=border: continue
        if all((min(abs(x-a),N-abs(x-a)))**2+(min(abs(y-b),N-abs(y-b))*1.25)**2>gap*gap for a,b in pts): pts.append((x,y))
    return pts
S={"forest":dict(base="#4a7653",dark="#416c4d",lit="#598852",lit2="#669553",blades=["#5f9455","#7fb35c","#a3c96a","#3d6a4a"],dry=["#d9d29a","#c9bd84"],peb=["#9b8b7b","#b8a996","#7d7268"],flo=["#fff4d8","#ffe07a","#f7b7cf"],seed=5,th=.30),
   "swamp":dict(base="#57563c",dark="#4a4b38",lit="#636641",lit2="#6d7043",blades=["#7a7d44","#969450","#5c6340","#454b38"],dry=["#c0a266","#a98750"],peb=["#7f7a68","#938c76","#625f54"],flo=["#c8743a","#b05a34","#d99a4a"],seed=17,th=.42),
   "frost":dict(base="#5d749c",dark="#536a92",lit="#7f97bf",lit2="#8fa7cd",blades=["#8aa0c4","#aebfda","#54698f","#c3d2e8"],dry=["#cfd6e2","#b9c3d4"],peb=["#7d8ba6","#94a2bb","#66748f"],flo=["#e9f4ff","#d5e8ff","#ffffff"],seed=29,th=.05)}
def field(rs,r,sy,sx): return mix(nz(rs,sy,sx),nz(r,sy,sx))
def tuft(p,r,x,y,k,c,dry,z=1.):
    n=int(r.integers(3,6)); sp=r.uniform(7,10)*z
    p.oval(x+sp*(n-1)/2,y+2,sp*n*.62,5*z,C(c["dark"])*.93)
    for i in range(n):
        q=(i-(n-1)/2)/max(n-1,1); L=r.uniform(17,30)*z*(1.15-abs(q)*.7); col=C(c["blades"][int(r.choice(len(c["blades"])-1))]) if not dry else C(c["dry"][int(r.integers(2))]); p.blade(x+i*sp,y+r.uniform(-2,2),L,r.uniform(4.6,6.6)*z,q*.95+r.uniform(-.12,.12),col*r.uniform(.95,1.05),q*.5)
def paint(name,v):
    c=S[name]; rs=np.random.default_rng(c["seed"]); r=np.random.default_rng(c["seed"]*100+v)
    b,dk,l1,l2=[C(c[k]) for k in("base","dark","lit","lit2")]; low=field(rs,r,70,110); a=b+(dk-b)*np.clip(low*.55+.2,0,1)[...,None]
    f=field(rs,r,48,84)+.24*field(rs,r,13,26)+.05*field(rs,r,4,8); th=c["th"]; m=np.clip((f-th)/.035,0,1); inner=np.clip((f-th)/1.25,0,1); step=np.clip((inner-.34+.03*field(rs,r,5,14))/.05,0,1)
    if name=="frost":                            # snow: a lit top edge and a cool shaded rim below, so it reads as thickness
        up=np.clip((ndi.shift(f,(-9,-2),mode="wrap")-th)/.035,0,1); rim=np.clip(m-np.clip((ndi.shift(f,(9,0),mode="wrap")-th)/.035,0,1),0,1); low_=np.clip(m-up,0,1); sh=np.clip((ndi.shift(f,(11,3),mode="wrap")-th)/.05,0,1)*(1-m)
        a=a*(1-.17*sh[...,None]); sn=l1+(l2-l1)*step[...,None]; sn=sn*(1-.13*low_[...,None]); a=a*(1-m[...,None])+sn*m[...,None]
    else:
        sh=np.clip((ndi.shift(f,(8,3),mode="wrap")-th)/.05,0,1)*(1-m); a=a*(1-.11*sh[...,None]); a=a*(1-m[...,None])+(l1+(l2-l1)*step[...,None])*m[...,None]
    a*=(1+.008*field(rs,r,2,16))[...,None]
    w=None
    if name=="swamp":                            # still, dark puddles with a pale rim and a few reflection streaks
        w=field(rs,r,44,92)*.9-f*.55+.12*field(rs,r,10,24); t=1.45; pm=np.clip((w-t)/.04,0,1); rim=np.clip((w-t+.16)/.05,0,1)*(1-pm); a=a*(1-.16*rim[...,None]); wc=C("#3a4f4d")+(C("#4b6662")-C("#3a4f4d"))*np.clip((w-t)/1.2,0,1)[...,None]; st=np.clip((field(rs,r,2.2,46)-1.1)/.3,0,1)*np.clip((w-t-.25)/.2,0,1); wc=wc+st[...,None]*22; edge=np.clip(pm-np.clip((w-t-.05)/.04,0,1),0,1); wc=wc*(1-.22*edge[...,None]); a=a*(1-pm[...,None])+wc*pm[...,None]
    p=P(a); dryw=np.clip(w-1.0,0,1) if w is not None else None
    def wet(x,y): return w is not None and w[int(y)%N,int(x)%N]>1.02
    if name=="forest":                           # short blades grow along the patch edges
        gy,gx=np.gradient(ndi.gaussian_filter(f,3)); E=np.argwhere((np.abs(f-th)<.03)&(gy>0.004)); rr=rs if False else r
        e_=np.minimum.reduce([E[:,0],E[:,1],N-E[:,0],N-E[:,1]])<BAND if len(E) else np.zeros(0,bool)
        for src,bord,k in ((np.random.default_rng([c["seed"],1]),True,70),(r,False,170)):
            G=E[e_==bord]; o=src.permutation(len(G)); cnt=0
            for i in o:
                y,x=G[i]
                p.blade(x,y+6,src.uniform(12,21),src.uniform(4,5.6),src.uniform(-.45,.45),(l1 if src.random()<.7 else l2)*src.uniform(.98,1.04)); cnt+=1
                if cnt>=k: break
    n={"forest":(15,34),"swamp":(11,24),"frost":(9,20)}[name]
    for src,bord,k in ((np.random.default_rng([c["seed"],2]),True,n[0]),(r,False,n[1])):
        for x,y in sorted(spots(src,k,92,bord),key=lambda q:q[1]):
            if not wet(x,y): tuft(p,src,x,y,0,c,src.random()<.22,src.uniform(.8,1.12))
    for src,bord,k in ((np.random.default_rng([c["seed"],3]),True,8),(r,False,15)):  # pebbles, fallen leaves, tiny flowers / sparkles
        for x,y in spots(src,k,105,bord):
            if wet(x,y): continue
            u=src.random()
            if u<.5:
                for j in range(int(src.integers(1,4))):
                    X,Y=x+j*src.uniform(12,18),y+src.uniform(-6,6); R=src.uniform(4.5,8.5); col=C(c["peb"][int(src.integers(3))]); p.oval(X+1.5,Y+2.8,R*1.25,R*.8,dk*.80); p.oval(X,Y,R*1.2,R*.78,col*.86); p.oval(X-R*.12,Y-R*.16,R*.95,R*.52,col)
            elif name=="forest":
                col=C(c["flo"][int(src.integers(3))])
                for j in range(int(src.integers(2,5))):
                    X,Y=x+src.uniform(-20,20),y+src.uniform(-13,13); p.blade(X,Y+9,9,2.6,0,C(c["blades"][0]))
                    for q in range(5): p.oval(X+3.6*np.cos(q*1.257),Y+3.2*np.sin(q*1.257),2.7,2.5,col)
                    p.oval(X,Y,1.9,1.8,C("#f0a93a"))
            elif name=="swamp":
                for j in range(int(src.integers(1,4))):
                    X,Y=x+src.uniform(-26,26),y+src.uniform(-16,16); rot=src.uniform(0,3.1); col=C(c["flo"][int(src.integers(3))]); p.oval(X+1,Y+2.6,10,4.6,dk*.82,rot); p.oval(X,Y,10,4.4,col*.92,rot); p.blade(X-8*np.cos(rot),Y-8*np.sin(rot),16,1.4,rot+np.pi/2,col*.72)
            else:
                for j in range(int(src.integers(1,3))):
                    X,Y=x+src.uniform(-18,18),y+src.uniform(-14,14); R=src.uniform(5,9); col=C("#eef6ff"); p.d.polygon([((X+dx)*Q,(Y+dy)*Q) for dx,dy in ((0,-R),(R*.22,-R*.22),(R,0),(R*.22,R*.22),(0,R),(-R*.22,R*.22),(-R,0),(-R*.22,-R*.22))],fill=tuple(int(q) for q in col))
    return p.out()
if __name__=="__main__":
    for n in WANT:
        T=[paint(n,v) for v in range(V)]
        for v,t in enumerate(T): t.save(f"{D}/ground_{n}_{v+1}.png")
        g=np.random.default_rng(3); o=Image.new("RGB",(4*N//2,4*N//2)); [o.paste(T[int(g.integers(V))].resize((N//2,N//2),Image.LANCZOS),(x*N//2,y*N//2)) for x in range(4) for y in range(4)]; o.save(f"{D}/_prev_{n}.png"); print(n,[round(float((np.asarray(t).astype(float)@[.3,.59,.11]).mean()),1) for t in T])
