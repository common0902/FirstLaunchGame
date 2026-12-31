"""장비 8종 2차: 모양은 gear.py, 칠은 주인공과 같은 규칙(fogq)"""
import sys, time; sys.path.insert(0, "C:/AI/p3d"); import gear as G; from fogq import *
def core(cx, cy, r): 
    def f(p, c): t = torch.exp(-(((p[..., 0]-cx)/r)**2+((p[..., 1]-cy)/r)**2))[:, None]; return c[1]*(1-ss(.10, .16, t))+(c[2]*ss(.10, .16, t)) if False else torch.where(t > .45, c[2], torch.where(t > .12, c[1], c[0]))
    return f
BARK = Q("#1a2429", "#2f3f47", "#435760"); LEA_ = Q("#4e2c28", "#82493a", "#a5634c"); LEA2_ = Q("#36201f", "#5c342c", "#74473a"); BLUEG = Q("#1c5a6e", "#3f9cba", "#a6e0e6"); VIOL = Q("#4a2a63", "#8152a8", "#c49be0"); CLO = Q("#2f5a4e", "#4f8570", "#74a98e"); DARK = Q("#141c20", "#1a2429"); STL = Q("#54696f", "#8ba1a3", "#cbd8d2"); EMBR = Q("#d1501f", "#f08a34", "#ffbf55", glow=1); EMB2 = Q("#ffbf55", "#ffd98a", "#fff6d2", glow=1)
MP = {G.WOOD: BARK, G.GOLD: GOLD, G.STEEL: STL, G.TEAL: BLUEG, G.VIO: VIOL, G.RUBY: RED, G.LEAF: MOSS, G.LEA: LEA_, G.LEA2: LEA2_, G.RED: RED, G.NAVY: NAVY, G.CLOTH: CLO, G.INNER: DARK, G.CREAM: CREAM, G.FLAME: EMBR, G.HOT: EMB2, None: NAVY}
GLV = dict(MP); GLV.update({G.LEA: RED, G.CREAM: CREAM, G.LEA2: LEA2_, G.STEEL: LEA2_, G.RED: NAVY})   # 장갑만 빨간 가죽
def job(n, px=320, k=2, od=None, bleed=None):
    f, v = G.ITEMS[n]; R = rend(remap(f, GLV if n == "eq_gloves" else MP), size=(px*k, px*k), chunk=200000, **v); return paint(R, (px, px), n, fog=.0, bleed=.9 if n == "eq_wand" else 0, od=od)
if __name__ == "__main__":
    import os; od = "C:/AI/out/p3d/q"; os.makedirs(od, exist_ok=True); N = [n for n in G.ITEMS if len(sys.argv) < 2 or any(a in n for a in sys.argv[1].split(","))]; im = []
    for n in N: t = time.time(); im.append(job(n, od=od)); print(n, round(time.time()-t, 1), flush=True)
    W = 330; S = Image.new("RGB", (4*W, 2*W), "#dfe6cf"); [S.paste(z, (i % 4*W+5, i//4*W+5), z) for i, z in enumerate(im)]; S.save(OUT+"/s_gear2.png")
