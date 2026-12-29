import sys; sys.argv=["x"]; sys.path.insert(0,r"C:\AI\tools"); from v2_mock2 import *
GD="C:/AI/out/v2/ground/"; U=106.67
def gfield(n,seed=3,sx=60,sy=60):
    T=[Image.open(f"{GD}ground_{n}_{v}.png").convert("RGB") for v in(1,2,3,4)]; g=np.random.default_rng(seed); t=round(8*U); o=Image.new("RGB",(t*3,t*4)); [o.paste(T[int(g.integers(4))].resize((t,t),Image.LANCZOS),(x*t,y*t)) for x in range(3) for y in range(4)]; return o.crop((sx,sy,sx+1080,sy+1920)).convert("RGBA")
def props(m,n,L_,gain=1.35):
    for k,x,y in L_:
        i=Image.open(PR+f"Stage/prop_{k}.png").convert("RGBA"); a=np.asarray(i).astype(float).copy(); g=(a[...,:3]@[.3,.59,.11])[...,None]; a[...,:3]=np.clip((g+(a[...,:3]-g)*1.2)*gain,0,255); i=Image.fromarray(a.astype("uint8")); w=i.width/160*U; m.im(i,x*U,y*U,w,w*i.height/i.width)
E=[("player",5.06,9.0,1.25)]+[("slime",x,y,1.12) for x,y in((2.2,5.6),(3.0,6.8),(8.2,6.4),(7.3,11.0),(2.4,12.4),(6.1,13.0),(6.9,12.2),(3.4,8.2),(1.6,10.2),(8.8,9.4))]+[("bat",7.6,8.3,1.15),("bat",3.6,10.6,1.15),("bat",5.9,6.1,1.15),("golem",8.4,14.0,1.9),("golem",1.4,14.6,1.9)]
P_={"forest":[("shroom",1.6,4.1),("stump",8.7,4.6),("flowers",4.4,15.6),("tuft",7.2,16.4)],"swamp":[("reeds",1.6,4.2),("deadbranch",8.2,4.4),("shroom",4.6,15.8)],"frost":[("snowrock",1.8,4.0),("frosttuft",8.4,4.8),("snowrock",4.6,15.9)]}
if __name__=="__main__":
    o=Image.new("RGB",(3*664,1180))
    for i,n in enumerate(("forest","swamp","frost")):
        m=M(gfield(n)); props(m,n,P_[n]); world(m,E); m.k("ui_vignette",0,0,1080,1920,"#0a0826",.45); hud(m,7,.55,1.,"00:30",38,[("icon_meteor",3,0,"fire"),("icon_vine_chain",7,1,"grass")]); 
        for x,y,t,c in((2.5,5.1,"24","#ffffff"),(3.2,6.2,"49","#ffd27a"),(7.6,10.4,"16","#9fe6ff")): m.t(x*U,y*U,t,46,c,5,"#1a1236",3)
        o.paste(m.o.convert("RGB").resize((660,1173),Image.LANCZOS),(i*664,0))
    o.save(r"C:\AI\out\v2\mock3.png")
