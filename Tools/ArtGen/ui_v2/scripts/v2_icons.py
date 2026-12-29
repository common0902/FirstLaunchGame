"""Icons on clean gradient tiles with a crisp element-coloured frame. v2_icons.py <outdir> [a|b|c]  (parts so they can run side by side)"""
import sys; D=sys.argv[1]; PART=sys.argv[2:] or ["a","b","c"]; sys.path.insert(0,r"C:\AI\tools")
sys.argv=["x",D,"watch=2","emflame=2","emdrop=1","emleaf=2","staff=2","wand=1","neck=1","glove=2","robe=2","cloak=2","belt=1","boots=2","tshield=2","swords=2","lock=2"]
import p1_icons_final as F; from p1_icons_final import *
#          centre          edge           frame light      frame dark
TH={"fire":((226,98,50),(96,26,38),(255,190,96),(232,104,38)),"water":((66,152,218),(20,52,116),(150,226,255),(54,146,226)),"grass":((104,176,84),(24,80,58),(204,246,128),(96,180,66)),
    "ufire":((226,98,50),(96,26,38),(255,240,150),(242,164,38)),"uwater":((66,152,218),(20,52,116),(255,240,150),(242,164,38)),"tree":((104,176,84),(24,80,58),(255,240,150),(242,164,38)),
    "gold":((78,124,214),(30,34,104),(255,244,170),(255,178,40)),"grey":((124,130,186),(50,50,102),(222,226,250),(142,144,202)),"heal":((112,206,150),(28,94,82),(206,255,214),(88,204,138)),"eq":((132,108,206),(46,36,104),(196,180,232),(124,104,172))}
F.T.update(TH); _c={}
def tile(k):
    if k in _c: return tuple(v.copy() for v in _c[k])
    c,e,r1,r2=[np.array(v,float) for v in TH[k]]; y,x=np.mgrid[0:S,0:S]+.5; t=np.clip(np.hypot(x-S/2,y-S*.44)/(S*.60),0,1); t=(t*t*(3-2*t))[...,None]; bg=c*(1-t)+e*t; aa=lambda d:np.clip(d/3+.5,0,1)
    if k=="eq":                                     # the equipment frame is drawn in the game (gold when worn)
        o=F.sd(4,164); i=F.sd(10,158); inner=np.exp(-np.clip(o,0,999)/26)*.30; return np.clip(bg*(1-inner[...,None]),0,255),aa(o),aa(i)
    o,r,i=F.sd(5,170),F.sd(18,157),F.sd(50,125); f=np.clip((y-20)/(S-40),0,1)[...,None]; rim=r1*(1-f)+r2*f; hl=np.clip(1-np.abs(r-6)/5,0,1)*np.clip((S*.42-y)/(S*.36),0,1); rim=rim+(255-rim)*(hl*.75)[...,None]
    sh=np.exp(-np.clip(i,0,999)/16)*.42*np.clip(1.15-y/S*.8,0,1); bg=bg*(1-sh[...,None]); m,mr=aa(i)[...,None],aa(r)[...,None]; col=np.array([24,17,46.])*(1-mr)+rim*mr; col=col*(1-m)+bg*m; _c[k]=(np.clip(col,0,255),aa(o),aa(i-2)); return tuple(v.copy() for v in _c[k])
F.tile=tile; g=F.g; ic=F.icon
if "a" in PART:
    ic("icon_fireball","fire",[(spr("fireball"),.80,.5,.5,28)],halo=.15); ic("icon_flame_ring","fire",[(spr("flame_ring"),.80)],halo=.15); ic("icon_meteor","fire",[(spr("meteor"),.86,.51,.5,-38,True,{"gain":1.15})],halo=.2); ic("icon_flame_sword","fire",[(spr("fireball"),.94,.56,.44,225),(g("sword"),.78)],halo=.1)
    ic("icon_fire_pillar","ufire",[(spr("pillar"),.84)],halo=.12); ic("icon_great_pillar","gold",[(spr("pillar_blue"),.90,.48,.53),F.star],halo=.2); ic("icon_abyss_vortex","uwater",[(spr("vortex"),.78)],halo=.2); ic("icon_torrent","water",[(g("wave",cut_black),.76)],halo=.2); ic("icon_rain","water",[(g("cloud",cut_black),.76,{"gain":1.18})],halo=.2)
if "b" in PART:
    ic("icon_water_jet","water",[(F.fat(spr("jet")),.96,.5,.5,34,{"gain":1.1})],halo=.2); b=spr("water_blade"); ic("icon_water_swarm","water",[(b,.56,.42,.28,18,{"gain":1.2}),(b,.62,.60,.52,18,{"gain":1.2}),(b,.52,.38,.75,18,{"gain":1.2})],halo=.2)
    ic("icon_bramble","grass",[(spr("thorn_patch"),.82,{"gain":1.22})],halo=.3); ic("icon_flytrap","grass",[(spr("sprout"),.46,.45,.74),(spr("flytrap_head"),.72,.5,.41,{"gain":1.08})],halo=.2); ic("icon_thorn_shield","grass",[(spr("thorn_shield"),.84,{"gain":1.25}),(g("shield"),.43,{"gain":1.3})],halo=.3); ic("icon_vine_chain","grass",[(g("vine"),.88,{"gain":1.4})],halo=.3); ic("icon_world_tree","tree",[(spr("world_tree"),.82,.5,.51,{"gain":1.2})],halo=.25)
    ic("icon_area","grey",[F.rings]); ic("icon_cooldown","grey",[(F.face(g("watch")),.74)],halo=.15); ic("icon_damage","grey",[(g("crystal"),.74,{"gain":1.15})],halo=.2); ic("icon_speed","grey",[(g("boot"),.78,{"gain":1.15})],halo=.2); ic("icon_heal","heal",[(F.vol(g("heart")),.68),F.cross],halo=.2)
if "c" in PART:
    for n,k,z,gn in (("staff","staff",.90,1.2),("wand","wand",.90,1.2),("necklace","neck",.88,1.1),("gloves","glove",.84,1.1),("robe","robe",.88,1.22),("cloak","cloak",.86,1.15),("belt","belt",.92,1.15),("boots","boots",.82,1.1)): ic("eq_"+n,"eq",[(g(k),z,{"gain":gn})],halo=.25)
    # element orbs: glassy disc, bright ring, emblem on top
    for n,im,z,gn in (("fire",g("emflame",cut_black),.62,1.12),("water",g("emdrop",cut_black),.62,1.15),("grass",g("emleaf").rotate(-24,Image.BICUBIC,expand=True),.66,1.18)):
        c,e,r1,r2=[np.array(v,float) for v in TH[n]]; y,x=np.mgrid[0:S,0:S]+.5; R=np.hypot(x-S/2,y-S/2); aa=lambda d:np.clip(d/3+.5,0,1); o,r,i=S/2-5-R,S/2-19-R,S/2-52-R; f=np.clip(y/S,0,1)[...,None]; rim=r1*(1-f)+r2*f; t=np.clip(np.hypot(x-S/2,y-S*.66)/(S*.62),0,1)[...,None]; bg=(c*.92+18)*(1-t)+e*t*1.02
        gl=np.clip(1-np.hypot((x-S/2)/(S*.33),(y-S*.23)/(S*.13)),0,1)**.8*.30; bg=bg+(255-bg)*(gl*aa(i))[...,None]; L=np.zeros((S,S,4)); put(L,im,z,.5,.51,gain=gn); al=L[...,3]/255; sh=ndi.shift(ndi.gaussian_filter(al,14),(12,0))*.5; bg=bg*(1-sh[...,None])
        mr,mi=aa(r)[...,None],aa(i)[...,None]; col=np.array([24,17,46.])*(1-mr)+rim*mr; col=col*(1-mi)+bg*mi; col=col*(1-al[...,None])+np.clip(L[...,:3],0,255); A_=aa(o); q=np.dstack([np.clip(col,0,255)*A_[...,None],A_*255]); ch=[np.asarray(Image.fromarray(q[...,j].astype("float32")).resize((OUT,OUT),Image.LANCZOS)) for j in range(4)]; q=np.dstack(ch); q[...,:3]/=np.maximum(q[...,3:]/255,1/255); Image.fromarray(np.clip(q,0,255).astype("uint8")).save(f"{D}/emblem_{n}.png")
