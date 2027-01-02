"""스킬 그림 다듬기: 타이틀의 불꽃처럼 면의 경계를 풀고, 붓결과 속빛·번짐을 더한다. 크기와 모양은 그대로"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from relight import noise,ss,H
import colorsys
def pre_blur(rgb,a,s):
    A=nd.gaussian_filter(a,s); return np.stack([nd.gaussian_filter(rgb[...,i]*a,s) for i in range(3)],-1)/(A[...,None]+1e-5),A
def tone(rgb,mode):
    mx,mn=rgb.max(-1),rgb.min(-1); l=(rgb@np.array([.3,.59,.11],np.float32))[...,None]
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    green=(ss(.02,.22,g-np.maximum(r,b)))[...,None]; out=l+(rgb-l)*(1-.24*green); out=out*(1-green*.10)+np.array([.36,.60,.44],np.float32)*green*.10            # 형광 초록 → 숲의 초록
    pink=(ss(.05,.25,r-g)*ss(-.05,.12,b-g))[...,None]; out=out*(1-pink*.30)+(out*np.array([1.,.97,.86],np.float32)+np.array([.0,.02,.0],np.float32))*pink*.30
    cy=(ss(.05,.3,b-r))[...,None]; out=out*(1-cy*.0)
    return np.clip(out,0,1)
def polish(im,halo=1.0,hs=.062,soft=.55,brush=.17,core=.55,edge=.85,seed=3,pad=True,tint=None):
    a=np.asarray(im.convert("RGBA"),np.float32)/255; rgb,al=a[...,:3],a[...,3]; h,w=al.shape; px=max(h,w)/256; rgb=tone(rgb,None)
    filled,_=pre_blur(rgb,al,2*px); rgb=np.where(al[...,None]>.02,rgb,filled)
    b1,_=pre_blur(rgb,al,2.6*px); b2,_=pre_blur(rgb,al,7*px)
    d=nd.distance_transform_edt(al>.5); e=np.exp(-(d/(2.2*px))**2)[...,None]                        # 진한 테두리를 안쪽 색으로 풀어 준다
    lum=lambda c:(c@np.array([.3,.59,.11],np.float32))[...,None]; darker=ss(.02,.22,lum(b2)-lum(rgb)); out=rgb*(1-e*darker*edge)+b2*(e*darker*edge)
    out=out*(1-soft)+b1*soft
    n=.5*noise(h,w,max(4,int(26*px)),seed)+.3*noise(h,w,max(3,int(9*px)),seed+1)+.2*noise(h,w,max(2,int(3.2*px)),seed+2); mid=1-np.abs(lum(out)*2-1.15).clip(0,1)*.6; out=out*(1+(n[...,None]-.5)*2*brush*mid)
    L=lum(out); hot=ss(.62,.95,L); glow=nd.gaussian_filter((hot[...,0]*al),5*px)[...,None]; out=out+(1-out)*np.clip(glow*core,0,.6)                            # 밝은 속에서 빛이 번진다
    out=np.clip(out,0,1)
    if halo>0:
        hc,ha=pre_blur(rgb,al,max(h,w)*hs); sat=hc.max(-1,keepdims=True); hc=np.clip(hc/(sat+1e-4)*np.maximum(sat,.86),0,1); hc=hc*.72+H("#fff3d6")*.28 if tint is None else H(tint)
        y,x=np.mgrid[0:h,0:w]; m=np.minimum(np.minimum(x,w-1-x)/w,np.minimum(y,h-1-y)/h); ha=np.clip(ha*halo,0,1)*ss(0,.07,m)
        A=al+ha*(1-al); out=(out*al[...,None]+hc*(ha*(1-al))[...,None])/(A[...,None]+1e-5); al=A
    return Image.fromarray((np.clip(np.concatenate([out,al[...,None]],-1),0,1)*255+.5).astype(np.uint8),"RGBA")
def white(im,amount=.15,seed=5):
    """색을 코드에서 입히는 흰 그림: 밝기 차이만 넣어 물감처럼 보이게 한다"""
    a=np.asarray(im.convert("RGBA"),np.float32)/255; al=a[...,3]; h,w=al.shape; px=max(h,w)/256; d=nd.distance_transform_edt(al>.5); m=max(d.max(),1)
    n=.55*noise(h,w,max(4,int(30*px)),seed)+.45*noise(h,w,max(3,int(9*px)),seed+1); v=1-amount*(1-ss(0,.75,d/m))*.8-amount*.6*(n-.3).clip(0,1); rgb=a[...,:3]*v[...,None]; return Image.fromarray((np.clip(np.concatenate([rgb,al[...,None]],-1),0,1)*255+.5).astype(np.uint8),"RGBA")
def shadow(w=256,h=64):
    y,x=np.mgrid[0:h,0:w].astype(np.float32); r=np.sqrt(((x-w/2+.5)/(w/2))**2+((y-h/2+.5)/(h/2))**2); a=.34*(1-ss(.35,1.,r))+.24*(1-ss(.1,.62,r)); c=np.ones((h,w,3),np.float32)*H("#1e3038"); return Image.fromarray((np.concatenate([c,a[...,None]],-1)*255+.5).astype(np.uint8),"RGBA")
