"""상자 세 종류 × 닫힘·열림. battle(빨강), equip(남색), element(초록)"""
import sys, time, random; sys.path.insert(0, "C:/AI/p3d"); from chest2 import *; import gear as G, gear2 as GEAR
one = lambda c: Q(c, c, c)
def warm(k, r=1.15, y=.80, z=0., c="#ffbf55"):            # 안에서 올라온 빛을 받는 면: 입구에 가까울수록 등불빛
    a = T(*rgb(c))
    def f(p, col): d = torch.sqrt((p[..., 0]*.62)**2+(p[..., 1]-y)**2+(p[..., 2]-z)**2+1e-9); w = (1-ss(.10, r, d))*k; return col*(1-w[:, None])+a*w[:, None]
    return f
def mats(kind):
    w, wd, wl, b = {"battle": ("#bd4632", "#7f2e2c", "#d9644a", "g"), "equip": ("#2c4655", "#1b2b36", "#42616f", "g"), "element": ("#4f8a5a", "#2f5f49", "#76ad6c", "g")}[kind]; W = lambda **k: Q(wd, w, wl, **k); gd = ("#a86a2a", "#e2a848", "#ffd98a")
    return dict(wood=W(), band=Q(*gd), lock=Q(*gd), line=one(wd), inn=Q(*[mix(x, "#2a1a18", .45) for x in (wd, w, w)], tex=warm(.88, 1.25, .84, -.55, "#ffb14a")), rimb=Q(*gd, tex=warm(.45, 1.1, .84, -.55)))
def mix(a, b, t): A, B = rgb(a), rgb(b); return "#%02x%02x%02x" % tuple(round((x*(1-t)+y*t)*255) for x, y in zip(A, B))
R1, R2, R3 = Q("#a83420", "#ef6a35", "#ffc27a"), Q("#1f6f92", "#45b0d2", "#c2eef2"), Q("#3b7a42", "#7dbb4e", "#dbed98"); COIN = Q("#a4632a", "#e9ae4c", "#ffdc92"); COI2 = Q("#c47d32", "#f7c768", "#ffe9ae")
def within(p, bd, f, n, m=.10):                           # bd 가까이에서만 f를 계산한다 (값 n개)
    d = [bd+m*.8 for _ in range(n)]; i = torch.nonzero(bd < m)[:, 0]
    if len(i):
        d = [x.clone() for x in d]
        for x, v in zip(d, f(p[i])): x[i] = v
    return d
def pile(seed=11):                                       # 앞줄은 앞을 보고 눕고 뒷줄은 기대 선다. 서로 덜 겹치는 자리만 고른다
    r = random.Random(seed); L = []
    for _ in range(4000):
        if len(L) >= 21: break
        x, z = r.uniform(-.74, .74), r.uniform(-.34, .47); h = max(0, (1-(x/.86)**2)*(1-((z+.05)/.66)**2)); y = HY-.015+.27*h
        if all(((x-a)/.27)**2+((z-c)/.17)**2+((y-b)/.10)**2 > 1 for a, b, c, *_ in L): L.append((x, y, z, -x*30+r.uniform(-16, 16), 26+38*h+r.uniform(-12, 12)))
    return L
PILE = pile()
def heap(p):
    bd = ell(sub(p, 0, HY-.02, .05), (1.02, .52, .66))
    def f(q):
        o = b = None
        for x, y, z, rz, rx in PILE: k = rot(rot(sub(q, x, y, z), "z", rz), "x", rx); r = torch.sqrt(k[..., 0]**2+k[..., 2]**2+1e-9); c = cyl(k, .190, .034, .014, "y"); c = smax(c, -smax((r-.132), .024-k[..., 1], .006), .006); e = smax(cyl(k, .134, .026, .006, "y"), k[..., 1]*0-9, .01); o = c if o is None else torch.minimum(o, c); b = e if b is None else torch.minimum(b, e)
        return o, b, ell(sub(q, 0, HY-.10, .04), (.84, .27, .52))
    return within(p, bd, f, 3)
def lockplate(z, lock, emb=None, k=1.0):
    pl = su(.04, cyl(z, .245*k, .055, .035, "z"), box(sub(z, 0, .11*k, 0), (.19*k, .12*k, .055), .04)); hole = su(.02, sph(sub(z, 0, .045, .05), .080), cap(z, (0, .0, .05), (0, -.105, .05), .034, .054))
    return [(smax(pl, -hole, .008), lock), (cyl(sub(z, 0, 0, -.015), .17*k, .05, .01, "z"), LAMP)]
def gems3(z):                                            # 원소 상자: 자물쇠 양옆의 보석 (불·풀), 가운데는 물
    f = lambda x, m: [(cyl(sub(z, x, .0, -.02), .155, .05, .03, "z"), COIN), (ell(sub(z, x, .0, .03), (.108, .108, .07)), m)]
    return f(-.50, R1)+f(.50, R3)
def shieldlock(z):                                       # 장비 상자: 방패 모양 자물쇠판
    x, y, w = z.unbind(-1)
    def sh(k, d): a = torch.sqrt((x.abs()+.16*k)**2+(y-.10*k)**2+1e-9)-.52*k; b = y-.235*k; return smax(smax(smax(a, b, .03), -.60*k-y, .02), w.abs()-d, .02)
    hole = su(.02, sph(sub(z, 0, .045, .07), .078), cap(z, (0, .0, .07), (0, -.125, .07), .034, .054)); return [(sh(1.0, .055), COIN), (smax(sh(.80, .080), -hole, .008), STLB), (cyl(sub(z, 0, -.02, .012), .17, .05, .01, "z"), LAMP)]
STLB = Q("#6f8488", "#b9c7c2", "#eef3e8"); GRIP = Q("#5a2a28", "#8f3a30", "#a94a3c")
def shut(kind):
    m = mats(kind); f = closed(m["wood"], m["band"], m["lock"], m["line"])
    def g(p):
        o = f(p); L = sub(rot(sub(p, 0, HY+.015, -HD), "x", -6), 0, 0, HD); z = sub(L, 0, -.05, HD+.11)
        if kind == "element": o += gems3(z)
        if kind == "equip": o = o[:-2]+shieldlock(z)     # 둥근 자물쇠판 대신 방패
        return o
    return g
def opened(kind, st=.50, sw=.115, ang=-98):
    m = mats(kind)
    def f(p):
        q = taper(p); h = HY/2; bx = torch.minimum((q[..., 0]-st).abs(), (q[..., 0]+st).abs())-sw; big_ = box(q, (HW+.028, h+.012, HD+.030), .08); hol = box(sub(p, 0, HY+.02, 0), (HW-.12, .20, HD-.12), .05); o = [(smax(box(q, (HW, h, HD), .08), -hol, .01), m["wood"])]
        rimt = smax(smax(big_, HY-.115-p[..., 1], .01), -hol, .01); o.append((su(.015, smax(big_, bx, .015), smax(big_, .16-(q[..., 0].abs()-HW+.24), .015)+torch.where(q[..., 1] > -h+.26, .3, 0.), rimt), m["band"])); o.append((smax(smax(box(q, (HW+.004, h, HD+.006), .08), (p[..., 1]-.33).abs()-.012, .003), .07-bx, .01), m["line"]))
        L = sub(rot(sub(p, 0, HY+.015, -HD), "x", ang), 0, 0, HD); lx = torch.minimum((L[..., 0]-st).abs(), (L[..., 0]+st).abs()); out_ = lid_d(L, .625, .78, HW+.02); big = lid_d(L, .665, .82, HW+.055, .06); inn = lid_d(sub(L, 0, -.02, 0), .545, .69, HW-.075, .05)
        sh = smax(out_, -inn, .012); o.append((torch.maximum(sh, -(inn-.045)), m["wood"])); o.append((smax(smax(out_, -inn, .01), inn-.05, .01), m["inn"])); band = su(.015, smax(big, lx-sw, .015), smax(big, .93-L[..., 0].abs(), .015), smax(big, L[..., 1]-.115, .015)); o.append((smax(band, -(inn-.004), .008), m["rimb"]))
        c, c2, c3 = heap(p); o += [(c, COIN), (c2, COI2), (c3, DEEP), (box(sub(p, 0, HY+.02, -HD+.17), (HW-.16, .12, .03), .02), LAMP)]; z = sub(p, 0, HY-.16, HD+.10); o += shieldlock(sub(z, 0, .02, 0)) if kind == "equip" else lockplate(z, m["lock"], k=.92)
        gm = lambda x, y, zz, r, l, a, b, M_: (crystal(rot(rot(sub(p, x, y, zz), "z", a), "x", b), r, l, 6, .8), M_)
        if kind == "battle": o += [gm(-.42, 1.08, .06, .165, .42, 20, 6, R2), gm(.42, 1.08, .06, .165, .42, -20, 6, R3), gm(.0, 1.20, -.06, .185, .50, 2, 2, R1)]
        if kind == "element": o += [gm(-.44, 1.10, .10, .185, .46, 18, 6, R1), gm(.0, 1.20, .02, .205, .54, 2, 4, R2), gm(.44, 1.10, .10, .185, .46, -18, 6, R3)]
        if kind == "equip":                              # 우리 게임의 장비: 갈고리 지팡이와 장화
            q = rot(sub(p, .36, 1.10, -.06), "z", 12); k = .60; w = within(q, sph(sub(q, -.02, .10, 0), .86), lambda a: [d*k for d, _ in STF(a/k)], len(STM)); o += list(zip(w, STM)); q = rot(rot(sub(p, -.42, 1.21, .10), "z", 14), "y", -64); k = .47; w = within(q, sph(q, .62), lambda a: [d*k for d, _ in G.boot(a/k)], len(BTM)); o += list(zip(w, BTM))
        if kind == "element": o += gems3(sub(p, 0, HY-.20, HD+.10))
        return o
    return f
MP = GEAR.MP; DEEP = Q("#8a5222", "#b8742c", "#d1923e")
def STF(p):                                              # 갈고리 부분만 (자루 아래는 금화에 묻힌다)
    S = [(0, -1.2, 0), (0, -.5, 0), (-.03, .10, 0), (-.02, .42, 0), (.12, .74, .02), (.44, .88, .02), (.74, .72, 0), (.82, .42, 0), (.66, .20, 0), (.48, .24, 0)]; p = sub(p, -.36, -.12, 0); w = tube(p, S, .115, None, .03, 24, lambda t: .15-(.075*((t-.62)/.38)**1.2 if t > .62 else 0))
    return [(w*.9, GEAR.BARK), (su(.02, cyl(sub(p, -.03, .12, 0), .225, .060, .035), cyl(sub(p, -.02, -.06, 0), .215, .040, .03)), GOLD), (G.brill(rot(rot(sub(p, .38, .50, .06), "x", 18), "z", 10), .25), GEAR.BLUEG), (leaf3(rot(rot(sub(p, .12, .88, .06), "z", 40), "x", 12), .50, .17), MOSS), (leaf3(rot(rot(sub(p, .22, .92, .02), "z", -8), "x", -8), .40, .14), MOSS)]
_z = torch.zeros(1, 3, device=D); STM = [m for _, m in STF(_z)]; BTM = [MP[m] for _, m in G.boot(_z)]
G2D = Q("#141c20", "#1a2429"); OP = dict(yaw=0, pitch=14, scale=2.52, at=(0, 1.065, 0), fov=.14); CL = VW
def job(n):
    k, o = n.split("_")[0], n.endswith("open"); t = time.time(); R = rend(opened(k) if o else shut(k), size=(768, 704), chunk=270336, **(OP if o else CL)); im = paint(R, (384, 352), n, bleed=.9, od="C:/AI/out/p3d/q"); print(n, round(time.time()-t, 1), flush=True); return im
if __name__ == "__main__": import os; os.makedirs("C:/AI/out/p3d/q", exist_ok=True); [job(n) for n in sys.argv[1].split(",")]
