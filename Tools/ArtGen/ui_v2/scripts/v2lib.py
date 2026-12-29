"""Small vector-ish painter: signed-distance shapes, 4x supersampled, premultiplied compositing."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
K=4
def A(c):
    if isinstance(c,str):
        c=c.lstrip("#"); return np.array([int(c[i:i+2],16) for i in (0,2,4)],float)
    return np.array(c,float)
def lerp(a,b,t): return A(a)*(1-t)+A(b)*t
class C:
    def __init__(s,w,h,k=K):
        s.W,s.H,s.k=w,h,k; s.h,s.w=int(h*k),int(w*k); s.c=np.zeros((s.h,s.w,3)); s.a=np.zeros((s.h,s.w)); s.y,s.x=(np.mgrid[0:s.h,0:s.w]+.5)/k
    def rr(s,l,t,r,b,rad):                    # >0 inside, px. rad: number or (tl,tr,br,bl)
        cx,cy=(l+r)/2,(t+b)/2; x,y=s.x-cx,s.y-cy
        if np.isscalar(rad): R=rad
        else:
            tl,tr,br,bl=rad; R=np.where(y<0,np.where(x<0,tl,tr),np.where(x<0,bl,br))
        dx,dy=np.abs(x)-((r-l)/2-R),np.abs(y)-((b-t)/2-R); return R-np.hypot(np.maximum(dx,0),np.maximum(dy,0))-np.minimum(np.maximum(dx,dy),0)
    def circ(s,cx,cy,r): return r-np.hypot(s.x-cx,s.y-cy)
    def aa(s,d): return np.clip(d*s.k+.5,0,1)
    def put(s,m,col,al=1.):
        m=np.clip(m,0,1)*al; col=np.broadcast_to(A(col) if not isinstance(col,np.ndarray) or col.ndim==1 else col,s.c.shape); a=m+s.a*(1-m)
        s.c=(col*m[...,None]+s.c*(s.a*(1-m))[...,None])/np.maximum(a,1e-6)[...,None]; s.a=a
    def fill(s,d,col,al=1.): s.put(s.aa(d),col,al)
    def grad(s,stops,y0,y1,ax="y"):           # vertical (or horizontal) colour ramp
        t=np.clip(((s.y if ax=="y" else s.x)-y0)/(y1-y0),0,1); xs=[p for p,_ in stops]; cs=np.array([A(c) for _,c in stops]); return np.dstack([np.interp(t,xs,cs[:,i]) for i in range(3)])
    def shadow(s,d,blur,col,al,dy=0):         # soft falloff outside an sdf
        if dy: d=ndi.shift(d,(dy*s.k,0),order=1,mode="nearest")
        t=np.clip((d+blur)/(blur*1.35),0,1); s.put(t*t*(3-2*t),col,al)
    def out(s):
        p=np.dstack([s.c*s.a[...,None],s.a*255]); r=p.reshape(s.H,s.k,s.W,s.k,4).mean((1,3)); r[...,:3]/=np.maximum(r[...,3:]/255,1/255)
        return Image.fromarray(np.clip(r+.5,0,255).astype("uint8"))
    def save(s,p): s.bleed(s.out()).save(p)
    @staticmethod
    def bleed(im):                            # keep edge colour in transparent pixels so bilinear filtering never fringes
        a=np.asarray(im).copy(); m=a[...,3]>8
        if m.all() or not m.any(): return im
        ix=ndi.distance_transform_edt(~m,return_distances=False,return_indices=True); a[...,:3]=np.where(m[...,None],a[...,:3],a[ix[0],ix[1],:3]); return Image.fromarray(a)
def poly(c,pts):                              # signed distance (px) to a polygon given in px
    from PIL import ImageDraw
    im=Image.new("L",(c.w,c.h)); ImageDraw.Draw(im).polygon([(x*c.k,y*c.k) for x,y in pts],fill=255); m=np.asarray(im)>127
    return (ndi.distance_transform_edt(m)-ndi.distance_transform_edt(~m))/c.k
def seg(c,x0,y0,x1,y1,r):                     # capsule
    px,py=c.x-x0,c.y-y0; bx,by=x1-x0,y1-y0; t=np.clip((px*bx+py*by)/max(bx*bx+by*by,1e-6),0,1); return r-np.hypot(px-bx*t,py-by*t)
def nine(im,w,h,b):                           # draw a 9-slice sprite at w x h (for mock-ups). b=(l,b,r,t)
    im=im.convert("RGBA"); W,H=im.size; l,bo,r,t=b; o=Image.new("RGBA",(w,h)); xs=[(0,l,0,l),(l,W-r,l,w-r),(W-r,W,w-r,w)]; ys=[(0,t,0,t),(t,H-bo,t,h-bo),(H-bo,H,h-bo,h)]
    for sx0,sx1,dx0,dx1 in xs:
        for sy0,sy1,dy0,dy1 in ys:
            if dx1>dx0 and dy1>dy0 and sx1>sx0 and sy1>sy0: o.paste(im.crop((sx0,sy0,sx1,sy1)).resize((dx1-dx0,dy1-dy0),Image.BILINEAR),(dx0,dy0))
    return o
