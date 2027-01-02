"""부위 그림 + 동작(boss_motion.json)을 합쳐 미리 본다. 유니티의 애니메이션 클립과 같은 규칙: 부위의 축을 중심으로 회전(도, 반시계 +)·이동(그림판 픽셀, 위 +)·크기"""
import sys, json, math, os
import numpy as np
from PIL import Image, ImageDraw
ROUT="C:/AI/out/rig"; RIG=json.load(open(ROUT+"/rig.json")); PX=640; U=1.5*.545/640   # 그림판 1칸 = U (캐릭터 폭 기준)
_c={}
def sheet(n,e):
    k=n+"_"+e
    if k not in _c: _c[k]=(Image.open(f"{ROUT}/{k}.png").convert("RGBA"),json.load(open(f"{ROUT}/{k}.json")))
    return _c[k]
def ev(keys,t):                                              # [시각, 회전, dx, dy, sx, sy] 키 사이를 부드럽게 (양 끝과 꺾이는 곳은 평평하게)
    K=[list(k)+[0,0,0,1,1][len(k)-1:] for k in keys]; T=[k[0] for k in K]
    if t<=T[0]: return K[0][1:]
    if t>=T[-1]: return K[-1][1:]
    i=max(j for j in range(len(T)) if T[j]<=t); a,b=K[i],K[i+1]; h=b[0]-a[0]; u=(t-a[0])/h; o=[]
    def tan(j,c):
        if j==0 or j==len(K)-1: return 0
        l,r=(K[j][c]-K[j-1][c])/(K[j][0]-K[j-1][0]),(K[j+1][c]-K[j][c])/(K[j+1][0]-K[j][0])
        return 0 if l*r<=0 else 2*l*r/(l+r)
    for c in range(1,6): m,n=tan(i,c)*h,tan(i+1,c)*h; o.append((2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*m+(-2*u**3+3*u*u)*b[c]+(u**3-u*u)*n)
    return o
def tracks(clip):                                            # 이름 끝에 *가 붙으면 왼쪽·오른쪽(거울) 모두
    o={}
    for p,k in clip["parts"].items():
        if p.endswith("*"): o[p[:-1]+"R"]=k; o[p[:-1]+"L"]=[[q[0]]+[(-v if i in (0,1) else v) for i,v in enumerate(q[1:])] for q in k]
        else: o[p]=k
    return o
def pose(n,clip,t):
    R=RIG[n]; tr=tracks(clip) if clip else {}; M={}
    def mat(p):
        if p in M: return M[p]
        x,y,par=(0,0,None) if p=="All" else (R[p]["x"],R[p]["y"],R[p]["parent"]); px,py=(0,0) if par in (None,"All") else (R[par]["x"],R[par]["y"])
        r,dx,dy,sx,sy=ev(tr[p],t) if p in tr else ((0,0,0,1,1) if p!="Mouth" or n=="elder" else (0,0,0,1,0)); a=math.radians(r); L=np.array([[math.cos(a)*sx,-math.sin(a)*sy,x-px+dx*U],[math.sin(a)*sx,math.cos(a)*sy,y-py+dy*U],[0,0,1]]); M[p]=L if par is None else mat(par)@L; return M[p]
    return {p:mat(p) for p in R}
def frame(n,e,clip=None,t=0,size=320,view=1.3,cy=.47,bg="#a9c9bb",lift=0):
    S,J=sheet(n,e); W=Image.new("RGBA",(size,size),bg); k=size/view
    for p in sorted(RIG[n],key=lambda p:RIG[n][p]["z"]):
        m=pose(n,clip,t)[p] if False else None
    P=pose(n,clip,t)
    d=ImageDraw.Draw(W); d.ellipse((size/2-.39*k,size/2+cy*k-.07*k,size/2+.39*k,size/2+cy*k+.07*k),fill="#7fa79a")
    for p in sorted(RIG[n],key=lambda p:RIG[n][p]["z"]):
        m=P[p]; r=J["parts"][p]["rect"]; pv=J["parts"][p]["pivot"]
        if abs(m[0,0]*m[1,1]-m[0,1]*m[1,0])<1e-4: continue
        im=S.crop((r[0],S.height-r[1]-r[3],r[0]+r[2],S.height-r[1]))
        # 화면 픽셀 → 부위 그림 픽셀
        A=np.array([[k,0,size/2],[0,-k,size/2+(cy-lift)*k],[0,0,1]])@m@np.array([[1/PX,0,-pv[0]*r[2]/PX],[0,-1/PX,(1-pv[1])*r[3]/PX],[0,0,1]]); I=np.linalg.inv(A)
        W.alpha_composite(im.transform((size,size),Image.AFFINE,I[:2].flatten(),Image.BICUBIC))
    return W
def strip(n,e,name,C,count=8,size=230):
    c=C[n][name]; L=c["len"]; S=Image.new("RGB",(size*count,size),"#fff")
    for i in range(count): S.paste(frame(n,e,c,L*i/(count if c.get("loop") else count-1),size).convert("RGB"),(i*size,0))
    ImageDraw.Draw(S).text((6,4),f"{n} {name} {L}s",fill="#000"); return S
def sheets(n,e,names,out,C,count=8,size=230):
    L=[strip(n,e,a,C,count,size) for a in names]; S=Image.new("RGB",(L[0].width,sum(i.height+4 for i in L)),"#fff"); y=0
    for i in L: S.paste(i,(0,y)); y+=i.height+4
    S.save(out); print(out,S.size)
if __name__=="__main__":
    a=sys.argv[1]
    if a=="rest":
        A="C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/Sprites/"; N=[("stag","grass","boss"),("stag","water","boss_water_0"),("stag","frost","boss_frost_0"),("volcano","fire","volcano_0"),("owl","grass","owl_grass_0"),("owl","fire","owl_fire_0"),("tortoise","grass","tortoise_grass_0"),("tortoise","fire","tortoise_fire_0"),("toad","grass","toad_grass_0"),("toad","water","toad_water_0"),("elder","grass","elder_grass_0"),("elder","frost","elder_frost_0")]; z=300; S=Image.new("RGB",(z*8,z*3),"#a9c9bb")
        for i,(n,e,f) in enumerate(N):
            x,y=i%4*2*z,i//4*z; o=Image.open(A+f+".png").convert("RGBA").resize((z,z)); S.paste(o,(x,y),o); S.paste(frame(n,e,None,0,z,1.0,.4).convert("RGB"),(x+z,y))
        S.save("C:/AI/out/rig/_rest.png")
    else:
        C=json.load(open(sys.argv[2],encoding="utf-8")); n=a; e=sys.argv[3]; names=sys.argv[4].split(",") if len(sys.argv)>4 and sys.argv[4]!="all" else list(C[n]); sheets(n,e,names,sys.argv[5] if len(sys.argv)>5 and sys.argv[5] else f"{ROUT}/_{n}.png",C,int(sys.argv[6]) if len(sys.argv)>6 else 8)
