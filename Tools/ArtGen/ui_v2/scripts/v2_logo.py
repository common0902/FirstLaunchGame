"""Game logo from the Jua lettering: arched letters, gold ramp, deep outline, wizard hat and the three elements. v2_logo.py <out.png>"""
import sys; sys.path.insert(0,r"C:\AI\tools"); from v2lib import *; from PIL import ImageDraw,ImageFont,ImageFilter
OUT=sys.argv[1]; Z=2; W,H=900*Z,360*Z; FT=ImageFont.truetype(r"C:\AI\out\font_jua\Jua-Regular.ttf",176*Z); TXT="원소 마법사"
adv=[FT.getlength(ch) if ch!=" " else FT.getlength(" ")*.62 for ch in TXT]; tr=2*Z; tot=sum(adv)+tr*(len(TXT)-1); x=(W-tot)/2; m=Image.new("L",(W,H)); POS=[]
for ch,a in zip(TXT,adv):
    cx=x+a/2; u=(cx-W/2)/(tot/2); y=H*.62+24*Z*u*u; rot=-6.5*u
    if ch!=" ":
        t=Image.new("L",(int(a+120*Z),320*Z)); ImageDraw.Draw(t).text((t.width/2,t.height/2),ch,font=FT,fill=255,anchor="mm"); t=t.rotate(rot,Image.BICUBIC); q=Image.new("L",(W,H)); q.paste(t,(int(cx-t.width/2),int(y-t.height/2))); m=Image.fromarray(np.maximum(np.asarray(m),np.asarray(q))); POS.append((cx,y,rot))
    x+=a+tr
a=np.asarray(m).astype(float)/255; ins=a>.5; din=ndi.distance_transform_edt(ins); dout=ndi.distance_transform_edt(~ins); sd=np.where(ins,din-.5,-(dout-.5)); yy,xx=np.mgrid[0:H,0:W].astype(float)
rgb=np.zeros((H,W,3)); al=np.zeros((H,W))
def put(mask,col,k=1.):
    global rgb,al
    mask=np.clip(mask,0,1)*k; col=np.broadcast_to(np.array(A(col) if isinstance(col,str) else col,float),(H,W,3)); n=mask+al*(1-mask); rgb=(col*mask[...,None]+rgb*(al*(1-mask))[...,None])/np.maximum(n,1e-6)[...,None]; al=n
aa=lambda d:np.clip(d+.5,0,1); dn=lambda d,k:ndi.shift(d,(k*Z,0),order=1,mode="nearest"); up=lambda k:sd+k*Z
put(np.clip(ndi.gaussian_filter(aa(dn(up(20),8)),13*Z),0,1),"#0a0626",.75)                # soft drop shadow
ext=np.maximum.reduce([dn(up(15),k) for k in range(0,17,2)]); put(aa(ext),"#160b3d"); ext2=np.maximum.reduce([dn(up(10),k) for k in range(0,15,2)]); put(aa(ext2),"#4a2fb0"); put(aa(np.maximum.reduce([dn(up(10),k) for k in range(8,15,2)])),"#33208a"); put(aa(up(10)),"#6a4be0"); put(aa(up(10))*np.clip(1-(yy-H*.25)/(H*.4),0,1),"#a48bff",.75)   # violet body with a base
put(aa(up(5)),"#4d1c06")
base=np.array([p[1] for p in POS]).mean(); ys=np.zeros((H,W)); cxs=np.array([p[0] for p in POS]); cys=np.array([p[1] for p in POS]); ys=np.interp(np.arange(W),cxs,cys)[None,:]; v=np.clip((yy-ys)/(150*Z)+.5,0,1)
ramp=[(0,"#fffbd6"),(.32,"#ffe680"),(.52,"#ffc93c"),(.56,"#ffb526"),(1,"#ff8d1a")]; col=np.dstack([np.interp(v,[p for p,_ in ramp],[A(c)[i] for _,c in ramp]) for i in range(3)]); put(aa(sd),col)
hl=aa(sd-3*Z)*aa(6.2*Z-(sd))*np.clip(.62-v,0,.5)*2; hl*=np.clip((ndi.shift(sd,(3*Z,0),order=1)-sd)/(1.2*Z)*-1+.2,0,1); put(hl,"#ffffff",.95)
o=Image.fromarray(np.dstack([np.clip(rgb,0,255),al*255]).astype("uint8"))
def hat(sz):                                    # flat purple hat with a gold band and star
    k=sz/200; c=C(260,230,3); crown=ndi.gaussian_filter(poly(c,[(58,150),(92,64),(104,38),(150,14),(196,30),(168,44),(176,74),(202,150)]),6)
    brim=1-((c.x-130)/118)**2-((c.y-(158+10*np.cos((c.x-130)/60)))/27)**2; brim=ndi.gaussian_filter(brim*24,3); u=np.maximum(crown,brim); c.fill(u+13,"#160b3d"); c.put(c.aa(crown+4),c.grad([(0,"#a77bff"),(.6,"#7246d6"),(1,"#4d2ba6")],20,160)); c.put(c.aa(crown+4)*c.aa(poly(c,[(150,0),(260,0),(260,230),(150,230),(140,90)])),"#3b1f8c",.35)
    c.put(c.aa(crown+4)*np.clip(1-np.abs(c.y-136-8*np.cos((c.x-130)/50))/13,0,1).__gt__(.02),"#ffb526"); c.put(c.aa(crown+4)*(np.abs(c.y-131-8*np.cos((c.x-130)/50))<4),"#ffe680"); c.put(c.aa(brim+3),c.grad([(0,"#8f63f0"),(1,"#4d2ba6")],134,182)); 
    import math; st=[(130+(26 if i%2==0 else 12)*math.sin(i*math.pi/5),108-(26 if i%2==0 else 12)*math.cos(i*math.pi/5)) for i in range(10)]; s=ndi.gaussian_filter(poly(c,st),3)+1; c.fill(s+5,"#4d1c06"); c.fill(s,"#ffe06a"); im=c.out(); return im.resize((round(260*k),round(230*k)),Image.LANCZOS)
h=hat(112*Z).rotate(15,Image.BICUBIC,expand=True); p=POS[0]; o.alpha_composite(h,(int(p[0]-h.width*.72),int(p[1]-h.height-34*Z)))
I="C:/AI/out/v2/icons/"
for n,x_,y_,s,r in (("fire",.775,.20,62,8),("water",.858,.225,62,-4),("grass",.934,.31,62,6)):
    e=Image.open(f"{I}emblem_{n}.png").convert("RGBA").resize((s*Z,s*Z),Image.LANCZOS).rotate(r,Image.BICUBIC,expand=True); o.alpha_composite(e,(int(W*x_-e.width/2),int(H*y_-e.height/2)))
q=np.asarray(o).astype(float); q[...,:3]*=q[...,3:]/255; q=np.dstack([np.asarray(Image.fromarray(q[...,j].astype("float32")).resize((W//Z,H//Z),Image.LANCZOS)) for j in range(4)]); q[...,:3]/=np.maximum(q[...,3:]/255,1/255); q=np.clip(q,0,255).astype("uint8"); ys,xs=np.where(q[...,3]>6); q=q[max(ys.min()-2,0):ys.max()+3,max(xs.min()-2,0):xs.max()+3]; im=C.bleed(Image.fromarray(q)); im.save(OUT); print("logo",im.size)
