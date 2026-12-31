"""금화·자석·보석·패시브 그림 2차: 모양은 items.py, 칠은 주인공과 같은 규칙"""
import sys, time; sys.path.insert(0, "C:/AI/p3d"); import gear as G, gear2 as GE, items as I, chest as C; from fogq import *
STL = GE.STL; HRT = Q("#8a2c2c", "#cf4c38", "#ee8066", li=-.085); GL_ = Q("#7da7a6", "#a9cdc6", "#e4f3e4"); SND = Q("#c47d32", "#f0b750", "#ffe09a"); IRN = Q("#1a2429", "#2f3f47", "#4e646c"); T1 = Q("#06585c", "#0f9c96", "#c9fff0"); T2 = Q("#173f94", "#3a7be0", "#d6eaff"); T3 = Q("#5a1f86", "#a44bd0", "#f6d9ff"); RBY = Q("#7f2130", "#c9414a", "#f6938a"); WDK = Q("#4e2c28", "#87523c", "#a8704f"); C1 = Q("#a4632a", "#f0b750", "#ffe09a")
MP = dict(GE.MP); MP.update({I.HEART: HRT, I.SAND: SND, I.GLASS: GL_, I.IRON: IRN, I.T1: T1, I.T2: T2, I.T3: T3, G.RUBY: RBY, G.WOOD: WDK, C.C1: C1, G.STEEL: STL})
def job(n, px, k=2, od=None, fog=0, **v2):
    f, v = G.ITEMS[n]; v = dict(v); v.update(v2); R = rend(remap(f, MP), size=(px*k, px*k), chunk=200000, **v); return paint(R, (px, px), n, fog=fog, od=od)
FACE = Q("#d0903c", "#f0b750", "#f0b750", sh=-.22, ao=.35); FLM = Q("#c47d32", "#ffd98a", "#fff0bc", sh=-.12, ao=.3); EDG = Q("#a4632a", "#dd9f42", "#ffe09a"); ORB = Q("#a83420", "#ef6a35", "#ffc27a"); FEA = Q("#b9ab8c", "#f4e9c8", "#fffaf0", sh=-.06)
def flat_flame(x, y):                                    # 주인공 머리와 같은 불꽃 윤곽 (2차원 거리)
    q = torch.stack([x-.10*torch.sin(y*2.6+.2), y, x*0], -1); a = cap(q, (0, -.22, 0), (.02, .62, 0), .36, .012); b = cap(rot(sub(q, -.10, -.24, 0), "z", 26), (0, 0, 0), (0, .56, 0), .25, .012); c = cap(rot(sub(q, .12, -.24, 0), "z", -28), (0, 0, 0), (0, .46, 0), .24, .012); return su(.05, a, b, c)
def coin2(p):
    x, y, z = p.unbind(-1); r = torch.sqrt(x*x+y*y+1e-9); b = smax(cyl(p, 1.0, .15, .05, "z"), -cyl(sub(p, 0, 0, .15), .79, .06, .02, "z"), .02); f = cyl(sub(p, 0, 0, .02), .80, .085, .01, "z"); fl = smax(flat_flame(x/.95, y/.95)*.9, (z-.12).abs()-.05, .03); fi = smax(flat_flame((x-.0)/.48, (y+.17)/.48)*.46, (z-.13).abs()-.055, .02); return [(b, EDG), (f, FACE), (smax(fl, -fi, .01), FLM), (smax(fi, z-.11, .01), FACE)]
def heart2(p):                                           # 도톰한 하트
    k = 1.52; x, y, z = (p/k).unbind(-1); x = x.abs(); y = y+.56; a = torch.sqrt((x-.25)**2+(y-.75)**2+1e-12)-.35355; m = .5*(x+y).clamp(min=0); b = torch.sqrt(torch.minimum(x*x+(y-1)**2, (x-m)**2+(y-m)**2)+1e-12)*torch.sign(x-y); d = torch.where(x+y > 1, a, b); r = .20; d = torch.sqrt((d+r).clamp(min=0)**2+(z*.95)**2+1e-12)+(d+r).clamp(max=0)*.0-r; return [(d*k*.85, HRT)]
def area2(p):                                            # 가운데 불씨에서 두 겹으로 퍼지는 고리와 네 방향 화살촉
    x, y, z = p.unbind(-1); r = torch.sqrt(x*x+y*y+1e-9); g = lambda R, w: torch.sqrt((r-R)**2+z*z+1e-9)-w; a = None
    for k in range(4): q = rot(p, "z", k*90+45); u_, v = q[..., 0].abs(), q[..., 1]-1.02; h = smax(torch.stack([(u_*.80+v*.60)-.165, -v-.10-u_*.42+.06], -1).amax(-1), q[..., 2].abs()-.10, .03); a = h if a is None else torch.minimum(a, h)
    return [(ell(p, (.23, .23, .20)), ORB), (g(.45, .060), CREAM), (g(.75, .075), STL), (a*.8-.02, GOLD)]
def speed2(p):                                           # 날개 달린 장화
    o = G.boot(sub(p, .16, -.02, 0)); q = sub(p, .44, .06, -.30); w = None; L = []
    for i, (a, l, r) in enumerate(((62, 1.16, .205), (45, 1.04, .20), (28, .86, .19), (10, .62, .17))):
        b = math.radians(a); e = cap(q, (0, .10-.05*i, .02), (.10+.04*i, .10-.05*i+math.sin(b)*l, .02-math.cos(b)*l), r*.80, r*.62); e = smax(e, (q[..., 0]-.05-.055*(3-i)).abs()-.045, .04); L.append(e)
    d = L[0]
    for e in L[1:]: d = smin(d, e, .015)
    return o+[(d, FEA), (ell(sub(q, .20, .08, .06), (.11, .17, .17)), GOLD)]
G.ITEMS.update({"coin": (coin2, dict(yaw=-22, pitch=8, scale=2.35, at=(0, 0, 0))), "icon_heal": (heart2, dict(yaw=-10, pitch=8, scale=2.30, at=(0, .02, 0))), "icon_area": (area2, dict(yaw=-10, pitch=12, scale=2.75, at=(0, 0, 0))), "icon_speed": (speed2, dict(yaw=62, pitch=10, scale=2.75, at=(.1, .04, -.22)))})
SZ = {"coin": 192, "magnet": 192, "icon_heal": 256, "icon_cooldown": 256, "icon_damage": 256, "icon_area": 256, "icon_speed": 256, "icon_lock": 192, "xp_orb": 128, "xp_orb_mid": 128, "xp_orb_large": 160}
if __name__ == "__main__":
    od = "C:/AI/out/p3d/q"
    for n in sys.argv[1].split(","): t = time.time(); job(n, SZ[n], 3 if SZ[n] < 160 else 2, od); print(n, round(time.time()-t, 1), flush=True)
