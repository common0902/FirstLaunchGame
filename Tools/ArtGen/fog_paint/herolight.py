"""주인공: 머리의 불빛이 망토 어깨와 지팡이에 번진다 (타이틀 그림과 같은 빛). 머리 그림은 질감만 살짝"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from relight import noise,ss,H
C={"fire":("#ffc27a","#ff8a3c"),"water":("#bfeaff","#4aa9e6"),"grass":("#e3f2a8","#7fb65c")}
def hero(im,el="fire",seed=4):
    a=np.asarray(im.convert("RGBA"),np.float32)/255; rgb,al=a[...,:3].copy(),a[...,3]; h,w=al.shape; px=max(h,w)/256; lum=rgb@np.array([.3,.59,.11],np.float32); sat=rgb.max(-1)-rgb.min(-1); solid=al>.5
    dark=ss(.42,.18,lum)*ss(.45,.2,sat); ys,xs=np.where(solid); y0,y1=ys.min(),ys.max(); H1=y1-y0
    m=solid&(dark<.3); m[int(y0+H1*.46):]=False; yy,xx=np.where(m); cy,cx=yy.mean(),np.median(xx); Y,X=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot(X-cx,(Y-cy)*.9)/H1
    hi,lo=(H(c) for c in C[el]); n=.6*noise(h,w,int(16*px),seed)+.4*noise(h,w,int(5*px),seed+1)
    thick=nd.gaussian_filter(nd.binary_opening(solid,iterations=max(2,int(4*px))).astype(np.float32),1.5*px); below=ss(.16,.24,(Y-cy)/H1)          # 지팡이와 눈은 그대로 둔다
    near=np.clip(1-ss(.14,.60,r),0,1)*dark*thick*below
    k=near*(.20+.20*n); out=rgb*(1-k[...,None])+lo*k[...,None]                                   # 어깨부터 번지는 빛
    sh=nd.shift(al,(1.9*px,0),order=1); top=nd.gaussian_filter(np.clip(al-sh,0,1),.5*px)*al*dark      # 어깨 윗선
    gx=nd.shift(al,(0,2.2*px),order=1); gl=nd.shift(al,(0,-2.2*px),order=1); side=nd.gaussian_filter(np.clip(2*al-gx-gl,0,1),.6*px)*al*dark
    e=np.clip(top*1.0+side*.5,0,1)*(1-ss(.22,.78,r))*(.18+.82*thick)*below; out=out*(1-.85*e[...,None])+hi*(.85*e[...,None])
    f=ss(.62,1.05,(Y-y0)/H1+(n-.5)*.14)*.34*dark; out=out*(1-f[...,None])+H("#6c9a8e")*f[...,None]             # 옷자락은 안개에 물든다
    col=(1-dark)*solid; out=out*(1+((n-.5)*.20*col)[...,None]); hot=ss(.72,.97,lum)*al; g=nd.gaussian_filter(hot,5*px); out=out+(1-out)*(np.clip(g*.28,0,.4)*col*ss(.30,.5,1-sat+.2))[...,None]
    return Image.fromarray((np.concatenate([np.clip(out,0,1),al[...,None]],-1)*255+.5).astype(np.uint8),"RGBA")
