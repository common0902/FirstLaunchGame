"""Clean UI kit, version 2: flat shapes, one light source, no texture. v2_kit.py <outdir>"""
import sys,os; sys.path.insert(0,r"C:\AI\tools"); from v2lib import *
D=sys.argv[1] if len(sys.argv)>1 else r"C:\AI\out\v2\kit"; os.makedirs(D,exist_ok=True); P=lambda n:f"{D}/{n}.png"
NIGHT="#16143a"; INK="#1a1236"
B={}                                                   # 9-slice borders (l,b,r,t)
def panel(n,top,bot,stroke,r=44,S=128,al=1.,sw=3,sal=1.,hi=None,lip=None):
    c=C(S,S); d=c.rr(0,0,S,S,r)
    if lip: c.fill(d,lip); f=c.rr(0,0,S,S-9,r)
    else: f=d
    c.put(c.aa(f),c.grad([(0,top),(1,bot)],0,S),al if not lip else 1); e=c.aa(f)*c.aa(sw-f); c.put(e,stroke,sal)
    if hi: c.put(c.aa(f-sw)*c.aa(2.5-(f-sw))*np.clip((r-c.y)/r*1.3,0,1),hi,.9)
    c.save(P(n)); b=r+12; B[n]=(b,b,b,b)
panel("ui_panel","#2d2a66","#232052","#6a64c0",al=.94,sal=.75)          # night glass
panel("ui_panel_solid","#2f2b69","#211e4e","#5a54ad",sal=.9)
panel("ui_card","#fffaf0","#fdf1da","#ffffff",r=40,lip="#d3b588",sal=.95)  # cream card with a small base
panel("ui_card_gold","#fff7d6","#ffdf86","#fffdf0",r=40,lip="#b9741a",sal=1.)  # special evolution card
panel("ui_inset","#15133a","#1b1947","#3b377c",r=30,S=96,al=.9,sal=.8,sw=2.5)
panel("ui_inset_light","#f3e3c4","#f6e9cf","#e0c89c",r=26,S=88,sw=2.5)
# soft shadow that sits under any rounded panel (margin 40)
c=C(168,168); d=c.rr(40,40,128,128,40); c.shadow(d,38,"#080618",1.); c.save(P("ui_shadow")); B["ui_shadow"]=(80,80,80,80)
def button(n,out,lip,top,bot,hi,W=220,H=168,r=58,lh=14,ow=5):
    c=C(W,H); c.fill(c.rr(0,0,W,H,r),out); c.fill(c.rr(ow,ow,W-ow,H-ow,r-ow),lip); f=c.rr(ow,ow,W-ow,H-ow-lh,r-ow)
    c.put(c.aa(f),c.grad([(0,top),(.55,lerp(top,bot,.62)),(1,bot)],ow,H-ow-lh)); g=c.aa(f)*c.aa(5-f)*np.clip((H*.5-c.y)/(H*.4),0,1); c.put(g,hi,.95)
    gl=c.rr(ow+14,ow+10,W-ow-14,H*.46,r-22); c.put(c.aa(gl)*np.clip((H*.46-c.y)/(H*.4),0,1),"#ffffff",.30); c.save(P(n)); B[n]=(r+14,r+14,r+14,r+10)
button("ui_button","#7a3208","#d2690f","#ffe27d","#ffab1f","#fffbe0")
button("ui_button_alt","#1d1550","#3d2fa0","#a294ff","#6a55ec","#e6e0ff")
button("ui_button_off","#24223f","#43415f","#a5a4bb","#7b7a95","#dddde8")
# white shapes for tinting
c=C(96,64); c.put(c.aa(c.rr(0,0,96,64,32)),c.grad([(0,"#ffffff"),(1,"#e4e4ea")],0,64)); c.save(P("ui_pill")); B["ui_pill"]=(38,30,38,30)
c=C(96,96); c.fill(c.rr(0,0,96,96,30),"#ffffff"); c.save(P("ui_round")); B["ui_round"]=(36,36,36,36)
c=C(96,96); d=c.rr(0,0,96,96,30); c.put(c.aa(np.minimum(d,6-d)),"#ffffff"); c.save(P("ui_round_line")); B["ui_round_line"]=(36,36,36,36)
c=C(192,192); d=c.circ(96,96,95); c.fill(d,"#ffffff"); c.save(P("ui_disc"))
c=C(192,192); d=c.circ(96,96,95); c.put(c.aa(np.minimum(d,6-d)),"#ffffff"); c.save(P("ui_disc_line"))
# gauges
c=C(88,44); d=c.rr(0,0,88,44,22); c.fill(d,"#0d0b28",.82); c.put(c.aa(np.minimum(d,2.5-d)),"#ffffff",.22); c.save(P("ui_bar_back")); B["ui_bar_back"]=(26,20,26,20)
c=C(72,34); d=c.rr(0,0,72,34,17); v=c.grad([(0,"#ffffff"),(.40,"#f3f3f3"),(.62,"#dedede"),(1,"#bcbcbc")],0,34); c.put(c.aa(d),v); c.put(c.aa(c.rr(10,5,62,12,3.5)),"#ffffff",.75); c.save(P("ui_bar_fill")); B["ui_bar_fill"]=(20,15,20,15)
# scrims, vignette, glow, rays
c=C(16,256,1); c.put(np.clip(c.y/256,0,1)**1.6,"#ffffff"); c.out().save(P("ui_fade"))            # clear at the top, solid at the bottom
c=C(256,64,1); t=np.clip(np.minimum(c.x,256-c.x)/92,0,1); c.put(t*t*(3-2*t)*np.clip(np.minimum(c.y,64-c.y)/2.5,0,1),"#ffffff"); c.out().save(P("ui_band"))
c=C(128,128,1); r=np.hypot((c.x-64)/64,(c.y-64)/64); c.put(np.clip((r-.60)/.80,0,1)**1.7,"#ffffff"); c.out().save(P("ui_vignette"))
S=768; c=C(S,S,1); X,Y=c.x-S/2,c.y-S/2; r=np.hypot(X,Y)/(S/2); th=np.arctan2(Y,X); n=16; p=np.abs(((th/(2*np.pi)*n)%1)-.5)*2; w=.44+.12*np.sin(th*3+1); m=np.clip((w-p)*r*S/2*np.pi/n/3.5+.5,0,1); a=m*np.clip((1-r)/.75,0,1)**1.4*np.clip(r/.12,0,1); c.put(a,"#ffffff"); c.out().save(P("ui_rays"))
# glyphs (white, rounded strokes)
def glyph(n,f,S=96):
    c=C(S,S); f(c); c.save(P(n))
glyph("ui_chevron",lambda c:c.fill(np.maximum(seg(c,36,22,62,48,8),seg(c,62,48,36,74,8)),"#ffffff"))
glyph("ui_plus",lambda c:c.fill(np.maximum(seg(c,48,22,48,74,8),seg(c,22,48,74,48,8)),"#ffffff"))
glyph("ui_check",lambda c:c.fill(np.maximum(seg(c,24,50,41,67,8.5),seg(c,41,67,74,31,8.5)),"#ffffff"))
def swap(c):
    r=np.hypot(c.x-48,c.y-48); th=np.degrees(np.arctan2(c.y-48,c.x-48)); arc=6.5-np.abs(r-27)
    for s in (0,180):
        t=(th-s+360)%360; c.put(c.aa(arc)*((t>20)&(t<150)),"#ffffff")
        a=np.radians(s+14); q=np.radians(s+14-90); x,y=48+27*np.cos(a),48+27*np.sin(a); ux,uy=np.cos(q),np.sin(q); nx,ny=np.cos(a),np.sin(a); c.fill(poly(c,[(x+ux*17,y+uy*17),(x+nx*15-ux*4,y+ny*15-uy*4),(x-nx*15-ux*4,y-ny*15-uy*4)]),"#ffffff")
glyph("ui_swap",swap)
def skull(c):
    h=np.maximum(c.rr(16,12,80,66,30),c.rr(30,50,66,84,8)); c.fill(h,"#ffffff")
    for x in (35,61): c.put(c.aa(9.5-np.hypot((c.x-x),(c.y-44)*.92)),INK)
    c.fill(poly(c,[(48,52),(53,62),(43,62)]),INK)
    for x in (42,54): c.fill(seg(c,x,73,x,86,1.8),INK)
glyph("ui_skull",skull)
def clock(c): c.fill(c.circ(48,48,38),"#ffffff"); c.fill(c.circ(48,48,29),INK); c.fill(np.maximum(seg(c,48,48,48,29,4.5),seg(c,48,48,61,55,4.5)),"#ffffff")
glyph("ui_clock",clock)
def star(c):
    import math; pts=[(48+(40 if i%2==0 else 19)*math.sin(i*math.pi/5),50-(40 if i%2==0 else 19)*math.cos(i*math.pi/5)) for i in range(10)]; c.fill(ndi.gaussian_filter(poly(c,pts),5)+1.5,"#ffffff")
glyph("ui_star",star)
def heart(c):
    t=np.linspace(0,2*np.pi,200); x=16*np.sin(t)**3; y=13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t); d=poly(c,np.c_[48+x*2.25,44-y*2.25]); c.fill(d+5,"#3a0d22"); c.put(c.aa(d),c.grad([(0,"#ff8d8f"),(.45,"#ff4d5e"),(1,"#d8243f")],12,82)); c.put(c.aa(8-np.hypot((c.x-32)*.9,(c.y-31)*1.25)),"#ffffff",.75)
glyph("ui_heart",heart)
# joystick
c=C(280,280); d=c.circ(140,140,136); c.put(c.aa(d),"#ffffff",.10); c.put(c.aa(np.minimum(d,5-d)),"#ffffff",.55); c.put(c.aa(np.minimum(d-24,2-(d-24))),"#ffffff",.18)
for k in range(4):
    a=k*np.pi/2; u=np.cos(a),np.sin(a); q=lambda r,o:(140+u[0]*r-u[1]*o,140+u[1]*r+u[0]*o); c.fill(np.maximum(seg(c,*q(108,-9),*q(117,0),2.6),seg(c,*q(117,0),*q(108,9),2.6)),"#ffffff",.8)
c.save(P("ui_joy_base"))
c=C(140,140); c.shadow(c.circ(70,72,56),13,"#080618",.55); d=c.circ(70,68,58); c.put(c.aa(d),c.grad([(0,"#ffffff"),(1,"#cfcaf2")],10,126)); c.put(c.aa(np.minimum(d,4-d)),"#ffffff"); c.put(c.aa(np.minimum(d-14,2.5-(d-14))),"#8e86d6",.35); c.save(P("ui_joy_knob"))
# tab bar: flat board with a bright top edge; selected tab is a raised glow
c=C(64,220); c.put(np.ones_like(c.a),c.grad([(0,"#2a2762"),(1,"#17153c")],0,220)); c.put((c.y<4)*1.,"#6f68cc"); c.put(np.clip((12-c.y)/8,0,1)*(c.y>=4),"#6f68cc",.25); c.out().save(P("ui_tabbar"))
c=C(200,220); d=c.rr(0,0,200,260,(40,40,0,0)); c.put(c.aa(d),c.grad([(0,"#8f7dff"),(.5,"#5a48c8"),(1,"#2f2a78")],0,220)); c.put(c.aa(np.minimum(d,5-d))*np.clip((170-c.y)/150,0,1),"#d6ceff",.95); c.save(P("ui_tab_on")); B["ui_tab_on"]=(52,20,52,60)
import json; json.dump(B,open(f"{D}/borders.json","w")); print("kit",len(os.listdir(D)))
