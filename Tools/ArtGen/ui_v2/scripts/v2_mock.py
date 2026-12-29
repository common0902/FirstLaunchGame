"""PIL mock-ups of the redesigned screens (1080x1920). v2_mock.py [battle equip level hud result]"""
import sys,json; sys.path.insert(0,r"C:\AI\tools"); from v2lib import *
from PIL import ImageDraw,ImageFont,ImageFilter
W=sys.argv[1:]; KD=r"C:\AI\out\v2\kit"; B=json.load(open(KD+"/borders.json")); PR="C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/"; FT=r"C:\AI\out\font_jua\Jua-Regular.ttf"
L=lambda n:Image.open(f"{KD}/{n}.png").convert("RGBA")
def tintim(i,t,al=1.):
    a=np.asarray(i).astype(float).copy(); a[...,:3]*=A(t)/255; a[...,3]*=al; return Image.fromarray(a.astype("uint8"))
class M:
    def __init__(s,bg=None): s.o=Image.new("RGBA",(1080,1920),(20,18,50,255)) if bg is None else cover(bg)
    def im(s,i,x,y,w=None,h=None,al=1.,tint=None,anchor="c"):
        if w: i=i.resize((int(w),int(h or w*i.height/i.width)),Image.LANCZOS)
        if tint or al<1: i=tintim(i,tint or "#ffffff",al)
        if anchor=="c": x,y=x-i.width/2,y-i.height/2
        q=Image.new("RGBA",s.o.size); q.paste(i,(int(x),int(y))); s.o.alpha_composite(q)
    def k(s,n,x,y,w,h,tint=None,al=1.):      # kit piece, top-left
        i=L(n); i=nine(i,int(w),int(h),B[n]) if n in B else i.resize((int(w),int(h)),Image.LANCZOS); s.im(i,x,y,tint=tint,al=al,anchor="tl")
    def sh(s,x,y,w,h,al=.55,dy=8): s.k("ui_shadow",x-40,y-40+dy,w+80,h+80,al=al)
    def t(s,x,y,text,size,col="#ffffff",ol=0,oc="#1a1236",sd=0,anchor="mm",al=1.):
        f=ImageFont.truetype(FT,size); q=Image.new("RGBA",s.o.size); d=ImageDraw.Draw(q)
        if sd: d.text((x,y+sd),text,font=f,fill=tuple(int(v) for v in A(oc))+(235,),anchor=anchor,stroke_width=ol,stroke_fill=tuple(int(v) for v in A(oc))+(235,))
        d.text((x,y),text,font=f,fill=tuple(int(v) for v in A(col))+(255,),anchor=anchor,stroke_width=ol,stroke_fill=tuple(int(v) for v in A(oc))+(255,))
        if al<1: q=tintim(q,"#ffffff",al)
        s.o.alpha_composite(q); return f.getlength(text)
    def fade(s,top,h,col,al,up=False):
        i=L("ui_fade").resize((1080,h)); i=i.transpose(Image.FLIP_TOP_BOTTOM) if up else i; s.im(i,0,top,tint=col,al=al,anchor="tl")
def cover(p,shift=0):
    i=(Image.open(p) if isinstance(p,str) else p).convert("RGBA"); k=max(1080/i.width,1920/i.height); i=i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS); x=(i.width-1080)//2; return i.crop((x,0,x+1080,1920))
ic=lambda n:Image.open(PR+"Icons/"+n+".png").convert("RGBA"); spr=lambda n:Image.open(PR+"Sprites/"+n+".png").convert("RGBA")
def tabs(m,on):
    m.k("ui_tabbar",0,1730,1080,190)
    for i,(n,t) in enumerate((("tab_equip","장비"),("tab_battle","전투"),("tab_codex","도감"))):
        x=180+i*360
        if i==on: m.k("ui_tab_on",x-180,1702,360,218); m.im(ic(n),x,1776,124,124); m.t(x,1868,t,44,"#ffffff",4,"#241a5c",3)
        else: m.im(ic(n),x,1796,92,92,al=.75); m.t(x,1872,t,34,"#a9a3dc")
def orb(m,x,y,r,e):
    c={"fire":("#ff9a4a","#8c2413"),"water":("#6fd0ff","#144a94"),"grass":("#a5e36a","#1f6636")}[e]; q=C(200,200); d=q.circ(100,100,96); q.fill(d,"#0f0c2c"); d2=q.circ(100,100,91); rr=np.hypot(q.x-100,q.y-70)/130; g=np.dstack([np.interp(rr,[0,1],[A(c[0])[i]*.62+30,A(c[1])[i]*.75]) for i in range(3)]); q.put(q.aa(d2),g); q.put(q.aa(np.minimum(d2,6-d2)),c[0]); m.im(q.out(),x,y,2*r,2*r); m.im(ic("emblem_"+e),x,y-2,r*1.62,r*1.62)
def item(m,n,x,y,s,on=False):
    i=ic(n).crop((17,17,175,175)); k=Image.new("L",(632,632)); ImageDraw.Draw(k).rounded_rectangle((0,0,631,631),110,fill=255); i.putalpha(k.resize(i.size,Image.LANCZOS)); m.im(i,x,y,s,s)
    m.k("ui_round_line",x-s/2,y-s/2,s,s,"#ffcf4a" if on else "#7a74cf")
def battle(bg,num,name,desc,el=("fire","grass"),out="battle"):
    m=M(bg); m.fade(0,560,"#0a0826",.78,True); m.fade(1080,840,"#0a0826",.92)
    m.t(540,120,"원소 마법사",118,"#ffe08a",10,"#2a1650",8)
    m.k("ui_pill",440,232,200,58,"#ffb02e"); m.t(540,261,"스테이지 %d"%num,34,"#3a1c06")
    m.t(540,352,name,104,"#ffffff",8,"#1a1236",6); m.t(540,440,desc,36,"#e6e2ff",3,"#1a1236",2)
    for x,f in ((78,1),(1002,0)): m.k("ui_disc",x-54,866,108,108,"#120f34",.62); m.k("ui_disc_line",x-54,866,108,108,"#ffffff",.5); g=L("ui_chevron"); m.im(g.transpose(Image.FLIP_LEFT_RIGHT) if f else g,x,920,66,66)
    for i in range(3): m.k("ui_disc",502+i*30-(4 if i==num-1 else 0),1256-(4 if i==num-1 else 0),16+(8 if i==num-1 else 0),16+(8 if i==num-1 else 0),"#ffffff" if i==num-1 else "#8b86c4")
    m.k("ui_panel",190,1306,700,148); orb(m,276,1380,54,el[0]); m.im(L("ui_plus"),354,1380,38,38,al=.8); orb(m,432,1380,54,el[1]); m.t(520,1354,"불 + 풀",44,"#ffffff",anchor="lm"); m.t(520,1408,"원소 반응 · 산불",32,"#ffc45c",anchor="lm"); m.im(L("ui_swap"),836,1380,52,52,al=.7)
    m.sh(230,1494,620,170,.5); m.k("ui_button",230,1494,620,170); m.t(540,1572,"전투 시작",80,"#ffffff",7,"#8a3a08",5)
    tabs(m,1); m.o.convert("RGB").save(rf"C:\AI\out\v2\mock_{out}.png")
def equip(bg):
    m=M(Image.open(bg).filter(ImageFilter.GaussianBlur(5))); m.fade(0,1920,"#0a0826",.55,True); m.fade(500,1420,"#0a0826",.95)
    m.im(Image.open(PR+"UI/ui_rune.png").convert("RGBA"),540,390,560,560,al=.55,tint="#ffe2a0"); m.im(Image.open("C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/p1_sprites/hires/player.png").convert("RGBA"),540,384,560,560)
    for i,n in enumerate(("eq_staff","eq_necklace","eq_gloves")): item(m,n,124,180+i*186,156,True)
    for i,n in enumerate(("eq_robe","eq_belt","eq_boots")): item(m,n,956,180+i*186,156,True)
    for i,(n,t) in enumerate((("ui_heart","+32%"),("tab_battle","+16%"),("icon_speed","+6%"),("icon_area","+8%"))):
        x=52+i*248; m.k("ui_inset",x,668,232,72); m.im(L(n) if n.startswith("ui_") else (ic(n) if n.startswith("tab") else ic(n).crop((17,17,175,175))),x+42,704,50,50); m.t(x+140,705,t,38,"#ffe08a")
    m.k("ui_panel",40,764,1000,150); m.t(84,812,"원소",40,"#ffffff",anchor="lm"); m.t(84,862,"눌러서 변경",28,"#a9a3dc",anchor="lm"); orb(m,350,839,58,"fire"); m.im(L("ui_plus"),434,839,40,40,al=.8); orb(m,518,839,58,"grass"); m.t(620,814,"불 + 풀",42,anchor="lm"); m.t(620,866,"원소 반응 · 산불",32,"#ffc45c",anchor="lm")
    m.k("ui_panel",40,934,1000,772); m.t(84,984,"보유 장비",42,anchor="lm"); m.t(996,984,"6 / 8 장착",30,"#a9a3dc",anchor="rm")
    for i,(n,t,on) in enumerate((("eq_staff","견습생 지팡이",1),("eq_wand","불씨 완드",0),("eq_necklace","수정 목걸이",1),("eq_gloves","가죽 장갑",1),("eq_robe","여행자 로브",1),("eq_cloak","바람 망토",0),("eq_belt","튼튼한 벨트",1),("eq_boots","가벼운 장화",1))):
        x=170+(i%4)*247; y=1120+(i//4)*262; item(m,n,x,y,186,on); m.t(x,y+122,t,30,"#ffffff" if on else "#c4bff0")
        if on: m.k("ui_disc",x+52,y-108,56,56,"#ffb02e"); m.im(L("ui_check"),x+80,y-80,42,42)
    m.k("ui_inset",72,1600,936,78); m.t(540,1639,"장비를 누르면 장착하거나 해제합니다",32,"#cfcaf5"); tabs(m,0); m.o.convert("RGB").save(r"C:\AI\out\v2\mock_equip.png")
if __name__=="__main__":
    battle(r"C:\AI\out\ui\lobby_hi.png",1,"초록 숲","슬라임이 모여드는 평화로운 숲"); equip(r"C:\AI\out\ui\lobby_2.png")
    a,b=[Image.open(rf"C:\AI\out\v2\mock_{n}.png") for n in("battle","equip")]; o=Image.new("RGB",(1450,1286)); o.paste(a.resize((720,1280),Image.LANCZOS),(0,0)); o.paste(b.resize((720,1280),Image.LANCZOS),(728,0)); o.save(r"C:\AI\out\v2\mock1.png")
