"""보석(재화) 아이콘 7차: 작은 크기에서도 보석으로 읽히게 앞에서 본 다이아몬드 꼴로 그린다. 사용: gem7.py 출력.png"""
import sys, numpy as np; from PIL import Image, ImageDraw, ImageFilter
hx=lambda h:tuple(int(h[i:i+2],16) for i in (1,3,5))
def gem(N=192,Q=6):
    n=N*Q; P=lambda x,y:(x*n,y*n); im=Image.new("RGB",(n,n),hx("#e0558c")); d=ImageDraw.Draw(im)
    L,R,T,G,B=.06,.94,.15,.42,.91; a,b=.27,.73; p,q,m=.34,.66,.5
    F=[([(a,T),(L,G),(p,G)],"#ffc2d6"),([(a,T),(p,G),(m,T)],"#ffe3ec"),([(m,T),(p,G),(q,G)],"#ffb3cb"),([(m,T),(q,G),(b,T)],"#ffd0df"),([(b,T),(q,G),(R,G)],"#f287ae"),
       ([(L,G),(p,G),(m,B)],"#f78db2"),([(p,G),(q,G),(m,B)],"#ee6a9a"),([(q,G),(R,G),(m,B)],"#cf3f79")]
    for pts,c in F: d.polygon([P(*v) for v in pts],fill=hx(c))
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(Q*.5)),float)
    r=np.random.default_rng(4); ns=lambda c:np.asarray(Image.fromarray((r.random((c,c))*255).astype("uint8")).resize((n,n),Image.BICUBIC),float)/255-.5
    A=A*(1+(ns(7)*.14+ns(26)*.08)[...,None]); y,x=np.mgrid[0:n,0:n]/n; gl=np.exp(-(((x-.36)/.10)**2+((y-.27)/.07)**2)); A=A+(255-A)*(gl*.75)[...,None]
    out=[(a-.005,T),(b+.005,T),(R,G),(m,B),(L,G)]
    def mk(g): k=Image.new("L",(n,n),0); ImageDraw.Draw(k).polygon([P(.5+(u-.5)*g,.5+(v-.5)*g) for u,v in out],fill=255); k=k.filter(ImageFilter.GaussianBlur(Q*2.2)); return np.clip((np.asarray(k,float)/255-.42)*7,0,1)
    inn,o=mk(.975),mk(1.045); rim=np.array(hx("#8e2452"),float); C=rim*(1-inn[...,None])+A*inn[...,None]
    im=np.dstack([np.clip(C,0,255)*o[...,None]/255,o]); im=np.dstack([np.asarray(Image.fromarray(im[...,i].astype("float32")).resize((N,N),Image.LANCZOS)) for i in range(4)]); al=np.clip(im[...,3:],0,1); rgb=np.where(al>.003,im[...,:3]/np.maximum(al,.003),rim/255)
    return Image.fromarray((np.dstack([np.clip(rgb,0,1),al])*255+.5).astype("uint8"),"RGBA")
if __name__=="__main__": gem().save(sys.argv[1])
