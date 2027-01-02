"""전투 그림 다시 칠하기: 타이틀 보스처럼 (1) 위에서 오는 안개빛 가장자리 (2) 아래로 갈수록 안개에 물드는 몸 (3) 붓결 (4) 빛나는 눈.
원래 모양·크기·알파는 그대로 두고 색만 바꾼다. 여러 번 돌려도 되게 항상 백업 원본에서 읽는다"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
H=lambda c: np.array([int(c[i:i+2],16)/255 for i in (1,3,5)],np.float32)
#            가장자리 빛    윗몸 빛      아래 안개
PAL={"grass":("#e9f3cf","#7fa08a","#6f9a8a"),"water":("#d2f1f6","#6f9db0","#5f93a8"),"frost":("#f2f8ff","#93aec4","#8fb0c8"),"fire":("#ffd9a0","#8d6257","#7d4c42")}
def noise(h,w,s,seed):
    r=np.random.default_rng(seed); n=r.random((h//s+3,w//s+3)).astype(np.float32); z=nd.zoom(n,(s,s),order=3)[:h,:w]; return (z-z.min())/(np.ptp(z)+1e-6)
def ss(a,b,x): t=np.clip((x-a)/(b-a+1e-9),0,1); return t*t*(3-2*t)
def relight(im,el="grass",rim=1.0,fog=1.0,body=1.0,seed=1,px=None,eyes=True):
    a=np.asarray(im.convert("RGBA"),np.float32)/255; rgb,al=a[...,:3].copy(),a[...,3]; h,w=al.shape; px=px or max(h,w)/256
    R,U,B=(H(c) for c in PAL[el]); solid=(al>.5)
    if not solid.any(): return im
    ys,xs=np.where(solid); y0,y1=ys.min(),ys.max(); yy=(np.arange(h)[:,None]-y0)/max(1,y1-y0); yy=np.repeat(yy,w,1)
    lum=rgb@np.array([.3,.59,.11],np.float32); sat=rgb.max(-1)-rgb.min(-1)
    dark=ss(.46,.20,lum)*ss(.42,.16,sat)                      # 새까만 몸 부분만 크게 바꾼다
    # 둥근 몸이라고 보고 안쪽 깊이에서 면의 방향을 얻는다
    d=nd.distance_transform_edt(solid); r=max(6.,np.percentile(d[solid],97)); z=np.sqrt(np.clip(1-(1-np.clip(d/r,0,1))**2,0,1))*r; z=nd.gaussian_filter(z,4.5*px); gy,gx=np.gradient(z); n=np.stack([-gx,-gy,np.ones_like(z)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    L=np.array([-.42,-.80,.43],np.float32); L/=np.linalg.norm(L); lit=np.clip(n@L,0,1)
    brush=.55*noise(h,w,int(18*px),seed)+.45*noise(h,w,int(6*px),seed+1); lit2=lit+(brush-.5)*.09
    out=rgb
    m=(dark*body)[...,None]; top=ss(.34,.86,lit2)[...,None]; out=out*(1-m*top*.34)+U*(m*top*.34)          # 위쪽 면: 넓고 은은한 빛
    out=out*(1-m*.05*ss(.3,.9,brush)[...,None])+U*(m*.05*ss(.3,.9,brush)[...,None])
    f=(ss(.45,1.05,yy+(brush-.5)*.08)*.34*fog)[...,None]*m; out=out*(1-f)+B*f                          # 아래: 안개에 잠긴다
    det=lum-nd.gaussian_filter(lum*al,3*px)/(nd.gaussian_filter(al,3*px)+1e-4); out=np.clip(out+(det*.9*dark*solid)[...,None],0,1)
    # 가장자리 빛: 위·왼쪽 윤곽 안쪽에 또렷한 띠
    k=2.6*px; sh=nd.shift(al,(k*.92,k*.5),order=1,mode="constant"); edge=np.clip(al-sh,0,1); edge=nd.gaussian_filter(edge,.55*px)*al
    wob=.55+.75*noise(h,w,int(12*px),seed+2); e=np.clip(edge*1.35*wob,0,1)*(1-.55*ss(.5,1.,yy))*(.35+.65*dark)*rim; out=out*(1-.80*e[...,None])+R*(.80*e[...,None])
    g=np.random.default_rng(seed+5).normal(0,1,(h,w)).astype(np.float32); g=nd.gaussian_filter(g,.7*px); g/=g.std()+1e-6; out=out*(1+.022*g[...,None])
    if eyes:                                                  # 눈(밝고 색 없는 점) 둘레의 은은한 빛
        ey=((lum>.80)&(sat<.22)&(al>.9)&(yy>.12)); ey=nd.binary_opening(ey,iterations=max(1,int(px)))
        if ey.any(): gl=nd.gaussian_filter(ey.astype(np.float32),6*px); gl=np.clip(gl*1.3,0,.20)*(1-ey)*dark; out=out*(1-gl[...,None])+H("#fff1c4")*gl[...,None]
    return Image.fromarray((np.concatenate([np.clip(out,0,1),al[...,None]],-1)*255+.5).astype(np.uint8),"RGBA")
