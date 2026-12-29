"""Full-screen portrait paintings for the lobby (one per stage) and the wizard's study. v2_scenes.py gen [names] | seeds=1,2,3"""
import sys,os; A=sys.argv[1:]; sys.path.insert(0,r"C:\AI\tools"); sys.argv=["x","none"]
import p1_ui_gen as G
from PIL import Image
G.OUT=r"C:\AI\out\v2"
HU=G.NEG.replace("human, 1girl, 1boy, face, ","")+", close-up, portrait, upper body, big character, multiple people, crowd, busy, cluttered, split screen, multiple views"
NO=G.NEG+", busy, cluttered, split screen, multiple views"
WZ="tiny lone wizard seen from behind in the middle distance, solo, purple witch hat, purple cloak, wooden staff with glowing blue orb, walking away, "
SC={
 "forest":(WZ+"scenery, very wide shot, vertical composition, day, bright lush green forest, gigantic ancient tree with a natural archway, winding dirt path through short grass leading to the archway, sunbeams, floating pollen, wild flowers, mushrooms, open simple grass foreground, fresh green and gold palette",HU),
 "swamp":(WZ+"scenery, very wide shot, vertical composition, dusk, huge crimson sunset sky, misty swamp, one gigantic twisted dead tree, old wooden boardwalk leading over calm dark water, glowing teal mushrooms, reeds, lily pads, hanging lanterns, simple dark foreground, crimson orange and deep olive palette",HU),
 "frost":(WZ+"scenery, very wide shot, vertical composition, snow, frozen ruins of an ancient kingdom, towering broken castle gate of ice and stone, soft aurora in the sky, wide snowy stone stairs leading to the gate, icicles, gentle snowfall, simple snowfield foreground, pale blue and lavender palette, warm small lantern lights",HU),
 "study":("scenery, no humans, indoors, vertical composition, cozy wizard study at night, tall bookshelves on both sides, large round window with a big moon in the center, potion bottles, candles, floating small lights, empty wooden floor in the center foreground, violet and indigo palette, warm candle light",NO)}
if __name__=="__main__" and "hires" in A:      # v2_scenes.py hires forest_2 swamp_1 ...  -> hi_<stage>.png (1152x2016)
    jobs={}
    for n in A[1:]:
        k=n.split("_")[0]; Image.open(f"{G.OUT}\\{n}.png").convert("RGB").resize((1152,2016),Image.LANCZOS).save(f"{G.INPUT}\\em_v2_{k}.png"); G.NEG=SC[k][1]; jobs[G.node(SC[k][0],0,0,7,.33,f"em_v2_{k}.png")]=f"hi_{k}"
    G.run(jobs)
elif __name__=="__main__":
    ks=[k for k in SC if k in A] or list(SC); sd=[1,2,3,4]
    for a in A:
        if a.startswith("seeds="): sd=[int(x) for x in a[6:].split(",")]
    jobs={}
    for k in ks:
        for s in sd:
            G.NEG=SC[k][1]; jobs[G.node(SC[k][0],768,1344,s)]=f"{k}_{s}"
    names=list(jobs.values()); G.run(jobs); G.sheet(names,"sheet_"+"_".join(ks),len(sd),380)
