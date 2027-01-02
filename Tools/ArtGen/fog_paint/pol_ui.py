# 반드시 다듬기 전 그림(백업)에서 읽는다. 이미 다듬은 그림에 또 돌리면 두 번 칠해진다
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image; from scipy import ndimage as nd
from relight import H,ss,noise; from fxpolish import polish
A="C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/polish_before/_Project/Art/"; SP=os.path.dirname(os.path.abspath(__file__)); O=SP+"/pol_o/"
os.makedirs(O+"Art/UI",exist_ok=True); os.makedirs(O+"Art/Icons",exist_ok=True); os.makedirs(O+"Resources/Air",exist_ok=True)
save=lambda a,p: Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8),"RGBA" if a.shape[-1]==4 else "RGB").save(p)
# 안개 숲: 장비 화면의 숲 그림을 한 톤 가라앉히고 가운데에 빛을 모은다
b=np.asarray(Image.open(A+"UI/lobby_back.png").convert("RGB"),np.float32)/255; h,w,_=b.shape; L=b@np.array([.3,.59,.11],np.float32); lo,hi=np.percentile(L,[1,99.5]); t=np.clip((L-lo)/(hi-lo),0,1)[...,None]
y,x=np.mgrid[0:h,0:w].astype(np.float32); r=np.sqrt(((x/w-.5)/.62)**2+((y/h-.30)/.42)**2); g=(1-ss(0,1,r))[...,None]
m=H("#4f7d75")*(1-t)+H("#a3c4b4")*t; m=m+(H("#e9ecd0")-m)*g*.52; e=ss(.55,1.35,np.sqrt(((x/w-.5)*2)**2+((y/h-.45)*1.7)**2))[...,None]; m=m*(1-e*.45)+H("#41706a")*e*.45
n=(noise(h,w,70,3)-.5)[...,None]; m=m*(1+n*.09); gr=np.random.default_rng(2).normal(0,1,(h,w,1)); m=m+gr*.006; save(m,O+"Resources/Air/mist.png")
# 빛줄기: 또렷한 부채꼴 대신 잎 사이로 새는 빛
S=768; y,x=np.mgrid[0:S,0:S].astype(np.float32); X,Y=(x-S/2+.5)/(S/2),(y-S/2+.5)/(S/2); R=np.hypot(X,Y); T=np.arctan2(Y,X); rng=np.random.default_rng(9); v=np.zeros_like(R)
for k in range(15):
    a=(k+rng.uniform(-.34,.34))*2*np.pi/15; d=np.abs((T-a+np.pi)%(2*np.pi)-np.pi); wd=rng.uniform(.045,.13); v+=np.exp(-(d/wd)**2)*rng.uniform(.4,1.)*(1-ss(rng.uniform(.45,.62),rng.uniform(.84,1.),R))
v=np.clip(v,0,1)*ss(.0,.16,R); core=np.exp(-(R/.30)**2)*.75; a=1-(1-v*.62*(1-.35*R))*(1-core); a=a*(1-ss(.8,.995,R)); save(np.dstack([np.ones((S,S,3),np.float32),a]),O+"Art/UI/ui_rays.png")
# 카드·버튼: 가장자리로 갈수록 살짝 물드는 종이 (9조각으로 늘어나는 가운데는 건드리지 않는다)
def paper(n,tint,k,rim,border):
    a=np.asarray(Image.open(A+"UI/%s.png"%n).convert("RGBA"),np.float32)/255; al=a[...,3]; c=a[...,:3]; z=c.shape[0]; cen=c[z//2-4,c.shape[1]//2]; face=(np.abs(c-cen).max(-1)<.03)&(al>.9); pad=np.pad(face,1); d=nd.distance_transform_edt(pad)[1:-1,1:-1]
    s=(1-ss(0,border*.86,d))**1.5; out=c*(1-(face*s*k)[...,None])+H(tint)*(face*s*k)[...,None]
    top=nd.shift(face.astype(np.float32),(2.2,0),order=1); hl=np.clip(face-top,0,1); hl=nd.gaussian_filter(hl,.6)*face; out=out+(1-out)*(hl*rim)[...,None]; save(np.dstack([out,al]),O+"Art/UI/%s.png"%n)
paper("ui_panel","#dfc9a0",.55,.8,52); paper("ui_card","#dccfa6",.55,.8,48); paper("ui_card_gold","#f6c56a",.45,.5,44); paper("ui_inset","#b9cbb0",.55,0,38)
for n,t in(("ui_button","#c9491a"),("ui_button_blue","#2d5f5b"),("ui_button_red","#8f3324")):
    f=A+"UI/%s.png"%n
    if os.path.exists(f): paper(n,t,.55,.55,62)
# 스킬 아이콘: 원판은 그대로, 그림에만 속빛과 붓결
for f in sorted(glob.glob(A+"Icons/icon_*.png"))+sorted(glob.glob(A+"Icons/emblem_*.png")):
    im=Image.open(f); polish(im,halo=0,soft=.35,core=.6,edge=.0,brush=.10).save(O+"Art/Icons/"+os.path.basename(f))
print("ui ok")
