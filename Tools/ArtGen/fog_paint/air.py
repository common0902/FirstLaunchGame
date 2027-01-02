"""전장의 공기: 이음새 없는 1024 그림 한 장. R=바닥에 드리운 나뭇가지 그림자, G=안개 얼룩, B=나뭇잎 사이로 새는 빛, A=고운 결"""
import numpy as np, math, random, sys
from PIL import Image, ImageDraw
from scipy import ndimage as nd
N=1024
def fbm(seed,base=4,oct=5,gain=.55):                     # 주기가 있는 잡음 (이어 붙여도 이음새가 없다)
    r=np.random.default_rng(seed); out=np.zeros((N,N),np.float32); amp=1; f=base; tot=0
    for _ in range(oct):
        g=r.random((f,f)).astype(np.float32); z=nd.map_coordinates(g,np.mgrid[0:N,0:N].astype(np.float32)*f/N,order=3,mode="grid-wrap"); out+=z*amp; tot+=amp; amp*=gain; f*=2
    out/=tot; lo,hi=np.percentile(out,[1,99]); return np.clip((out-lo)/(hi-lo),0,1)
def branches(seed,count,w0,S=2):
    rnd=random.Random(seed); im=Image.new("L",(N*S,N*S),0); d=ImageDraw.Draw(im); segs=[]
    def grow(x,y,a,w,L,depth):
        n=max(3,int(L/26)); 
        for i in range(n):
            a+=rnd.uniform(-13,13); st=L/n; x2,y2=x+math.cos(math.radians(a))*st,y+math.sin(math.radians(a))*st; w2=w*(1-.55*(i+1)/n); segs.append((x,y,x2,y2,w*(1-.55*i/n),w2)); x,y=x2,y2
            if depth>0 and i>0 and rnd.random()<.62: grow(x,y,a+rnd.choice((-1,1))*rnd.uniform(28,62),w2*.72,L*rnd.uniform(.38,.62),depth-1)
    for _ in range(count): grow(rnd.uniform(0,N),rnd.uniform(0,N),rnd.uniform(20,60)+rnd.choice((0,180)),w0*rnd.uniform(.75,1.2),rnd.uniform(560,860),3)
    for x,y,x2,y2,w,w2 in segs:
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                X,Y,X2,Y2=[(v+o)*S for v,o in((x,ox),(y,oy),(x2,ox),(y2,oy))]
                if max(X,X2)<-60 or min(X,X2)>N*S+60 or max(Y,Y2)<-60 or min(Y,Y2)>N*S+60: continue
                d.line((X,Y,X2,Y2),fill=255,width=max(1,int((w+w2)*.5*S))); r=w2*S*.5; d.ellipse((X2-r,Y2-r,X2+r,Y2+r),fill=255)
    return np.asarray(im.resize((N,N),Image.LANCZOS),np.float32)/255
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
blur=lambda a,s: nd.gaussian_filter(a,s,mode="wrap")
def leaves(seed,n,r0,r1):
    rnd=random.Random(seed); S=2; im=Image.new("L",(N*S,N*S),0); d=ImageDraw.Draw(im)
    cl=[(rnd.uniform(0,N),rnd.uniform(0,N)) for _ in range(9)]
    for _ in range(n):
        cx,cy=rnd.choice(cl); x,y=cx+rnd.gauss(0,92),cy+rnd.gauss(0,64); L=rnd.uniform(r0,r1); a=math.radians(rnd.uniform(0,360)); c,s=math.cos(a),math.sin(a); pts=[(x+(u*c-v*s)*L,y+(u*s+v*c)*L) for u,v in((-1,0),(-.45,.34),(.2,.36),(1,0),(.2,-.36),(-.45,-.34))]
        for ox in(-N,0,N):
            for oy in(-N,0,N): d.polygon([((px+ox)*S,(py+oy)*S) for px,py in pts],fill=255)
    return np.asarray(im.resize((N,N),Image.LANCZOS),np.float32)/255
def make(path):
    far=blur(branches(3,3,30),7)*.7; near=blur(branches(8,3,24),2.6); lf=blur(leaves(5,420,15,30),3.6)
    sh=1-(1-far*.8)*(1-near)*(1-lf*.6); base=blur(fbm(21,3,3),6); sh=np.clip(sh*(.55+.55*base)+.34*ss(.45,.95,base),0,1)
    fog=fbm(11,3,5,.5); fog=np.clip((fog-.38)/.5,0,1)**1.25
    sun=fbm(31,5,3,.5); sun=np.clip((sun-.52)/.34,0,1); sun=blur(sun*(1-sh*.8),5)
    gr=fbm(41,64,4,.7)
    out=np.stack([sh,fog,sun,gr],-1); Image.fromarray((np.clip(out,0,1)*255+.5).astype(np.uint8),"RGBA").save(path); return out
if __name__=="__main__": o=make(sys.argv[1]); print([round(float(o[...,i].mean()),3) for i in range(4)])
