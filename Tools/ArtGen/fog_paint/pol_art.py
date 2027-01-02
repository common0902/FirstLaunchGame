# 반드시 다듬기 전 그림(백업)에서 읽는다. 이미 다듬은 그림에 또 돌리면 두 번 칠해진다
import sys,os,glob,re,io; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
A="C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/polish_before/_Project/Art/"; SP=os.path.dirname(os.path.abspath(__file__)); O=SP+"/pol_o/Art/"
EL={"fire":"fire","water":"water","frost":"frost","grass":"grass"}
FAM="slime moth golem burr cap coal jelly wolf elite_slime elite_moth elite_golem boss elder owl toad tortoise volcano bat".split()
def jobs():
    L=[]
    for f in sorted(glob.glob(A+"Sprites/*.png")):
        n=os.path.basename(f)[:-4]; m=[x for x in FAM if re.fullmatch(re.escape(x)+r"(_(fire|water|frost|grass))?(_roll)?(_?\d+)?",n)]
        if not m: continue
        e=next((v for k,v in EL.items() if "_"+k in n),"fire" if n.startswith(("coal","volcano")) else "grass"); L.append((f,n,e,m[0]))
    return L
def do(j):
    from relight import relight
    f,n,e,fam=j; big=fam in("boss","elder","owl","toad","tortoise","volcano"); im=relight(Image.open(f),e,seed=len(fam)*7+ord(fam[0]),fog=1.15 if big else .9,body=1.1 if big else 1.); os.makedirs(O+"Sprites",exist_ok=True); im.save(O+"Sprites/"+n+".png"); return n
if __name__=="__main__":
    J=jobs(); print(len(J)); 
    with ProcessPoolExecutor(6) as ex: r=list(ex.map(do,J,chunksize=4))
    print("painted",len(r))
