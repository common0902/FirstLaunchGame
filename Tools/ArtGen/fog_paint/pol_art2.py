# 반드시 다듬기 전 그림(백업)에서 읽는다. 이미 다듬은 그림에 또 돌리면 두 번 칠해진다
import sys,os,glob,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
A="C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/polish_before/_Project/Art/Sprites/"; SP=os.path.dirname(os.path.abspath(__file__)); O=SP+"/pol_o/Art/Sprites/"
COL="bloom elite_ring fireball flame_ring flame_ring_blue flytrap flytrap_closed flytrap_head foe_feather foe_shot grove jet_pulse lava_pool lava_rock meteor meteor_blue pillar pillar_blue root_bind slash_blue_? slash_fire_? spin_blue_? splash_? sprout sword_wave tail_blue_? tail_fire_? thorn_patch thorn_shield vortex water_blade wave_blue world_tree droplet rain_streak".split()
TILE="jet vine wave_crest flytrap_neck root foe_root".split()          # 이어 붙이거나 길이를 맞추는 그림: 바깥 번짐 없이 속만
WHITE="burst_a? burst_b? burst_grass_?? burst_water_?? burst_core hit_star puff leaf_bit ember".split()
def jobs():
    L=[]
    for k,G in(("c",COL),("t",TILE),("w",WHITE)):
        for g in G: L+=[(k,f) for f in sorted(glob.glob(A+g+".png"))]
    L+=[("h",f) for f in sorted(glob.glob(A+"player*.png"))]; return L+[("s",A+"shadow.png"),("r",A+"ring.png")]
def do(j):
    from fxpolish import polish,white,shadow
    from herolight import hero
    k,f=j; n=os.path.basename(f)[:-4]; im=Image.open(f); z=im.size
    r=polish(im) if k=="c" else polish(im,halo=0,soft=.25,core=.3,edge=.35,brush=.08) if k=="t" else white(im) if k=="w" else shadow() if k=="s" else polish(im,halo=.9,hs=.03,tint="#ffffff",soft=0,brush=.0) if k=="r" else hero(im,next((e for e in("water","grass") if e in n),"fire")); assert r.size==z,(n,r.size,z); r.save(O+n+".png"); return n
if __name__=="__main__":
    J=jobs(); os.makedirs(O,exist_ok=True)
    with ProcessPoolExecutor(6) as ex: print("painted",len(list(ex.map(do,J,chunksize=3))))
