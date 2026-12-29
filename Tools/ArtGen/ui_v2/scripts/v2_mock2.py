import sys; sys.argv=["x"]; sys.path.insert(0,r"C:\AI\tools"); from v2_mock import *
FC={"fire":"#f0692a","water":"#2b93dc","grass":"#4da637","gold":"#e79a1c"}
def tile(m,n,x,y,s,col):
    i=ic(n).crop((17,17,175,175)); k=Image.new("L",(632,632)); ImageDraw.Draw(k).rounded_rectangle((0,0,631,631),120,fill=255); i.putalpha(k.resize(i.size,Image.LANCZOS)); m.im(i,x,y,s,s); m.k("ui_round_line",x-s/2,y-s/2,s,s,col)
def hud(m,lv,xp,hp,t,kills,icons,boss=None):
    m.fade(0,300,"#0a0826",.55,True)
    m.k("ui_bar_back",64,22,996,40); m.k("ui_bar_fill",68,26,max(40,988*xp),32,"#5be3a6")
    m.k("ui_disc",18,6,100,100,"#17153c"); m.k("ui_disc_line",18,6,100,100,"#5be3a6"); m.t(68,58,str(lv),50,"#ffffff",4,"#17153c",2)
    m.k("ui_bar_back",130,78,300,40); m.k("ui_bar_fill",134,82,292*hp,32,"#ff5561"); m.im(L("ui_heart"),142,98,66,66); m.t(290,98,"132",32,"#ffffff",3,"#4a0f20")
    if boss is None: m.t(540,112,t,76,"#ffffff",6,"#17153c",4)
    m.im(L("ui_skull"),930,100,56,56); m.t(970,101,str(kills),44,"#ffffff",4,"#17153c",3,anchor="lm")
    for i,(n,l,mx,e) in enumerate(icons):
        x=54+i*86; tile(m,n,x,176,74,FC[e] if e in FC else "#8f93b0"); m.k("ui_pill",x-(26 if mx else 8),196,64 if mx else 46,34,"#ffb02e" if mx else "#17153c"); m.t(x+(6 if mx else 15),213,"MAX" if mx else str(l),24,"#3a1c06" if mx else "#ffffff")
    if boss: 
        m.k("ui_bar_back",150,264,800,52); m.k("ui_bar_fill",155,269,790*boss[1],42,"#e8364f"); m.k("ui_disc",92,232,112,112,"#3a0d22"); m.im(spr("boss"),148,288,96,96); m.k("ui_disc_line",92,232,112,112,"#ff7a86"); m.t(560,290,boss[0],38,"#ffffff",4,"#3a0d22",2)
def ground(p,k=1.):
    g=Image.open(p).convert("RGB"); n=round(8*106.67); g=g.resize((n,n),Image.LANCZOS); o=Image.new("RGBA",(1080,1920)); [o.paste(g,(x,y)) for x in range(-200,1080,n) for y in range(-300,1920,n)]
    return Image.fromarray(np.clip(np.asarray(o).astype(float)*[k,k,k,1],0,255).astype("uint8"))
def world(m,L_):
    for n,x,y,s in sorted(L_,key=lambda a:a[2]): m.im(spr(n),x*106.67,y*106.67,s*106.67,s*106.67)
SL=[("slime",2.2,6.2,1.15),("slime",3.1,7.3,1.15),("slime",8.1,6.9,1.15),("slime",7.4,11.2,1.15),("slime",2.4,12.6,1.15),("slime",6.0,13.3,1.15),("bat",7.6,8.6,1.1),("bat",3.4,10.4,1.1),("golem",8.4,13.6,2.0),("golem",1.4,9.0,2.0),("player",5.06,9.4,1.45)]
def cards(opts,title="레벨 업!",sub="Lv.5",bg=None):
    m=M(bg); m.k("ui_disc",-600,-200,2400,2400,"#0a0826",.78); m.im(L("ui_rays"),540,210,1100,1100,al=.30,tint="#ffd25e"); m.t(540,190,title,120,"#ffe08a",9,"#5a2608",7); m.k("ui_pill",460,270,160,54,"#ffffff",.95); m.t(540,297,sub,34,"#3a2a6a")
    h=286; y=(1920-len(opts)*(h+26))/2+110
    for n,e,tag,name,desc,lv,mx,new in opts:
        m.sh(50,y,980,h,.6,10); m.k("ui_card",50,y,980,h); c=FC[e]; tile(m,n,170,y+118,176,c)
        for i in range(mx): 
            w=20; X=170-(mx*w+(mx-1)*6)/2+i*(w+6); m.k("ui_disc",X,y+226,w,w,c if i<lv else ("#ffb02e" if i==lv else "#d9c9a6"))
        w=m.t(0,-100,tag,28)+36; m.k("ui_pill",290,y+34,w,46,c); m.t(290+w/2,y+57,tag,28); m.t(290,y+118,name,54,"#33235c",anchor="lm")
        for i,s in enumerate(desc.split("\n")): m.t(290,y+176+i*40,s,32,"#7a6a86",anchor="lm")
        if new: m.k("ui_pill",880,y+30,116,52,"#ff4f6d"); m.t(938,y+56,"신규",30)
        else: m.t(996,y+56,f"Lv.{lv+1}",40,c,anchor="rm")
        y+=h+26
    return m
def result(bg,win=True):
    m=M(bg); m.k("ui_disc",-600,-200,2400,2400,"#0a0826",.80); m.im(L("ui_rays"),540,560,1500,1500,al=.38 if win else .12,tint="#ffd25e" if win else "#8fa0ff"); m.t(540,520,"승리!" if win else "패배",210,"#ffe08a" if win else "#c9cbe8",13,"#5a2608" if win else "#1f1d47",10); m.t(540,680,"초록 숲",44,"#ffffff",4,"#1a1236",3)
    m.sh(140,770,800,430,.6); m.k("ui_panel",140,770,800,430)
    for i,(g,a,b) in enumerate((("ui_clock","생존 시간","01:36"),("ui_star","도달 레벨","28"),("ui_skull","처치 수","96"))):
        y=842+i*122; m.k("ui_inset",172,y-50,736,104); m.im(L(g),232,y+2,62,62,tint=("#7fd4ff","#ffcf4a","#ff8f9c")[i]); m.t(288,y+2,a,40,"#cfcaf5",anchor="lm"); m.t(876,y+2,b,58,"#ffffff",anchor="rm")
    m.sh(270,1290,540,160,.5); m.k("ui_button",270,1290,540,160); m.t(540,1364,"로비로",72,"#ffffff",7,"#8a3a08",5); return m
if __name__=="__main__":
    g=ground(PR+"Sprites/ground.png",1.5); m=M(g); world(m,SL); w=m.o.copy(); hud(m,7,.55,1.,"00:30",38,[("icon_meteor",3,0,"fire"),("icon_flame_sword",1,0,"fire"),("icon_vine_chain",7,1,"grass"),("icon_fireball",1,0,"fire"),("icon_area",2,0,"grey")]); a=m.o.copy()
    c=cards([("icon_fireball","fire","불 일반기","화염구","가장 가까운 적에게 화염구를 발사한다.\n충돌하면 범위 폭발.",0,7,1),("icon_vine_chain","grass","풀 일반기","덩굴 사슬","사슬이 더 멀리, 더 많은 적에게 이어진다",3,7,0),("icon_torrent","water","물 일반기","파도","부서질 때 피해 증가",2,7,0)],bg=w).o
    r=result(w).o; m=M(w); hud(m,28,.4,.8,"",96,[("icon_meteor",7,1,"fire"),("icon_flame_sword",4,0,"fire")],("심연의 군주",.82)); b=m.o
    o=Image.new("RGB",(4*548,960)); [o.paste(q.convert("RGB").resize((540,960),Image.LANCZOS),(i*548,0)) for i,q in enumerate((a,c,b,r))]; o.save(r"C:\AI\out\v2\mock2.png")
