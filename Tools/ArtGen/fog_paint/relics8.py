"""판 안에서 얻는 유물 8개. 장비와 같은 방법: 모양은 입체로 빚고, 칠은 주인공과 같은 규칙(fogq)"""
import sys, time, os; sys.path.insert(0, "C:/AI/p3d"); import gear as G; from fogq import *
IRON = Q("#1a2429", "#2f3f47", "#4a606a"); EMB = Q("#d1501f", "#f08a34", "#ffbf55", glow=1); HOT = Q("#ffbf55", "#ffd98a", "#fff0c0", glow=1); ROCK = Q("#3c4d52", "#6f8688", "#a9bab2"); ROCK2 = Q("#33444b", "#5d757b", "#94a8a4")
LEAF = Q("#35633c", "#5f9a4c", "#9cc667"); FEA = Q("#6f97a6", "#bcd6d6", "#f2f6ea"); MOON = Q("#bd8f3c", "#f0d27c", "#fff2bf"); BLUE = Q("#1c5a6e", "#3f9cba", "#a6e0e6"); DARK = Q("#141c20", "#1a2429"); CORK = Q("#6b4129", "#a8703f", "#c9955c"); WHITE = Q("#d9e6dc", "#f6f8ea", "#ffffff", glow=1)
S2 = lambda *a: torch.stack(a, -1)
def ember(p):                                            # 금 간 무쇠 항아리 속에서 불씨가 새어 나온다
    b = sub(p, 0, -.28, 0); cr = (vn(b*1.75+T(3.1, .7, 1.9)).abs()-.085)*.42; o = [(smax(sph(b, .80), -cr, .02), IRON), (sph(b, .745), EMB)]
    o.append((smax(su(.03, torus(sub(p, 0, .47, 0), .40, .105), cyl(sub(p, 0, .40, 0), .44, .07, .04)), -cyl(sub(p, 0, .6, 0), .27, .3), .03), GOLD)); f = sub(p, 0, .62, 0); return o+[(G.flame3(f, 1.30), EMB), (G.flame3(sub(f, .02, -.03, .19), .80), HOT)]
def bell(p):                                             # 붉은 끈을 맨 둥근 방울
    p = rot(p, "z", 8); b = sub(p, 0, -.30, 0); x, y, z = b.unbind(-1); s = sph(b, .80); slit = su(.02, box(S2(x, y+.52, z-.5), (.50, .050, .6), .04), cyl(S2(x.abs()-.50, y+.52, z-.5), .115, .6, .02, "z")); o = [(smax(s, -slit, .025), GOLD), (sph(b, .70), DARK), (torus(b, .80, .065), GOLD), (torus(sub(p, 0, .66, 0), .165, .062, "z"), GOLD)]
    q = sub(p, 0, .50, .12); w = S2(q[..., 0].abs(), q[..., 1], q[..., 2]); lp = ell(rot(sub(w, .42, .12, .02), "z", 24), (.40, .215, .15)); lp = smax(lp, -ell(rot(sub(w, .47, .13, .10), "z", 24), (.20, .085, .14)), .03); tl = tube(w, [(.05, -.02, .17), (.20, -.22, .45), (.40, -.56, .62)], .075, .125, .03, 10); return o+[(su(.03, lp, sph(sub(q, 0, .02, .10), .155)), RED), (tl, RED)]
def cairn(p):                                            # 이끼 낀 돌탑
    o = []; mo = None
    for i, (cx, cy, rx, ry, rz, t) in enumerate([(0, -.86, 1.02, .34, .74, 2), (.08, -.30, .76, .30, .58, -5), (-.06, .17, .54, .25, .44, 6), (.05, .56, .34, .20, .30, -7)]):
        q = rot(sub(p, cx, cy, 0), "z", t); n = vn(q*2.6+i*7.3)*.055+vn(q*5.5+i)*.018; d = (ell(q, (rx, ry, rz))+n)*.82; o.append((d, ROCK if i % 2 == 0 else ROCK2)); h = q[..., 1]-ry*.34+vn(q*3.4+i*3.1)*.16; m = smax(d-.045, -h*.8, .05); m = smax(m, (q[..., 0]*(1 if i % 2 else -1)-rx*.30)*.8, .05); mo = m if mo is None else torch.minimum(mo, m)
    o.append((mo, MOSS)); t = sub(p, .05, .74, 0); return o+[(G.leaf3(rot(rot(t, "z", 38), "x", 10), .46, .16), LEAF), (G.leaf3(rot(rot(t, "z", -30), "x", -6), .38, .14), LEAF)]
def feather(p):                                          # 안개빛 깃털, 금빛 깃대
    p = rot(p, "z", -30); x, y, z = p.unbind(-1); cx = .16*torch.sin((y+1.2)*1.15)-.10; u_ = x-cx; t = ((y+.72)/2.0).clamp(0, 1); w = (.10+.46*torch.sin((t.clamp(min=1e-4)**.72)*math.pi).clamp(min=1e-4)**.72*(1-.25*t)); side = torch.sign(u_)
    nt = 0
    for a, b in ((.34, .09), (.62, .07), (.86, .06)): s_ = (y-(a*2-.72)+.55*u_.abs()); nt = nt+torch.exp(-(s_/.055)**2)*b*(1 if a != .62 else .6)
    v = smax((u_.abs()-w+nt*(side > 0)+.7*nt*(side < 0))*.72, z.abs()-.055-.05*(1-(u_.abs()/w.clamp(min=.05)).clamp(max=1)), .035); v = smax(v, -.74-y, .03); v = smax(v, y-1.27, .03)
    sp = tube(p, [(.02, -1.34, .0), (-.03, -.95, .03), (.0, -.6, .08), (.06, .1, .115), (.04, .75, .10), (-.03, 1.18, .07)], .055, .022, .02, 24); barb = (torch.remainder(y*6.4+u_.abs()*4.2, 1)-.5).abs()
    FE = Q("#6f97a6", "#bcd6d6", "#f2f6ea", tex=lambda q, k: torch.where((q[:, 1:2] > .74-.30*q[:, :1].abs()), k*T(.45, .62, .72)+T(.02, .04, .06), k)) if not hasattr(feather, "m") else feather.m; feather.m = FE
    return [(v, FE), (sp, CREAM), (su(.02, cyl(sub(p, -.015, -.80, .02), .125, .075, .035), cyl(sub(p, -.02, -.97, .02), .105, .045, .03)), GOLD), (ell(sub(p, -.01, -.80, .14), (.075, .075, .05)), BLUE)]
def moon(p):                                             # 초승달에 푸른 물방울이 매달려 있다
    p = rot(p, "z", 18); x, y, z = p.unbind(-1); a = torch.sqrt(x*x+y*y+1e-9)-.98; q = torch.sqrt((x-.46)**2+(y-.16)**2+1e-9)-.80; f = smax(a, -q, .05); th = .30*(1-(a+.0).clamp(-1, 0)*0); d = smax(f, z.abs()-.20, .12)+vn(p*3.2)*.014
    for cx, cy, r in ((-.66, -.02, .13), (-.46, -.52, .10), (-.56, .42, .085)): d = smax(d, -ell(sub(p, cx, cy, .25), (r, r, .10)), .03)
    o = [(d*.85, MOON)]; c = [(.30, .78, .02)]; c = [(.235, .875, .0), (.33, .62, .02), (.36, .33, .03)]; o.append((tube(p, c, .030, .030, .01, 8), GOLD)); g = rot(sub(p, .36, -.06, .04), "z", -18); dr = su(.06, sph(sub(g, 0, -.10, 0), .245), cap(g, (0, -.02, 0), (0, .36, 0), .18, .02)); return o+[(dr, BLUE), (sph(sub(p, .36, .30, .04), .075), GOLD)]
def bottle(p):                                           # 이슬이 담긴 둥근 병
    p = rot(p, "z", -10); y = p[..., 1]; b = su(.10, ell(sub(p, 0, -.38, 0), (.84, .80, .78)), cyl(sub(p, 0, .50, 0), .265, .30, .04)); b = smax(b, -1.10-y, .06)
    if not hasattr(bottle, "m"):
        def tx(q, k): ln_ = -.16+.045*torch.sin(q[:, :1]*5+1); return torch.where(q[:, 1:2] > ln_+.05, k*.35+T(.53, .60, .56), torch.where(q[:, 1:2] > ln_, T(.90, .98, .93), k))
        bottle.m = Q("#1f6f74", "#37a3a0", "#93dccb", tex=tx)
    o = [(b, bottle.m), (su(.03, torus(sub(p, 0, .42, 0), .285, .070), cyl(sub(p, 0, .42, 0), .30, .05, .03)), GOLD), (torus(sub(p, 0, .80, 0), .27, .065), GOLD), (cap(p, (0, .84, 0), (0, 1.02, 0), .205, .235), CORK)]
    for cx, cy, r in ((-.34, -.30, .060), (.18, -.44, .085), (-.08, -.66, .055), (.40, -.66, .05)): o.append((ell(sub(p, cx, cy, .78*math.sqrt(max(.05, 1-(cx/.84)**2-((cy+.38)/.8)**2))), (r, r, .05)), WHITE))
    o.append((ell(rot(sub(p, -.47, -.10, .55), "z", -28), (.055, .17, .09)), WHITE)); return o
def clover(p):                                           # 네 잎 클로버
    p = rot(p, "x", -8); o = []; d = None; vn_ = None
    for i in range(4):
        q = rot(sub(p, 0, .22, 0), "z", i*90+45+8); q = sub(q, 0, .10, .05*(i % 2)); x, y, z = q.unbind(-1); ax = S2(x.abs(), y, z-.10*(x.abs()*.5+y*.35)); h = su(.05, ell(sub(rot(ax, "z", 0), .235, .56, 0), (.315, .315, .105)), cap(ax, (.10, .36, 0), (.0, .05, 0), .235, .03)*.0+ell(rot(sub(ax, .12, .30, 0), "z", -34), (.19, .40, .10))); d = h if d is None else torch.minimum(d, h); e = smax(h-.018, x.abs()-.026-.02*(1-y), .01); e = smax(e, .05-y, .01); vn_ = e if vn_ is None else torch.minimum(vn_, e)
    st = tube(p, [(0, .20, -.06), (.03, -.25, -.05), (.16, -.72, .0), (.44, -1.10, .03)], .060, .090, .02, 16); return [(d, LEAF), (vn_, Q0), (st, LEAF), (sph(sub(p, 0, .22, .06), .10), Q0)]
Q0 = Q("#7fae57", "#a9cf74", "#d3e8a0")
def heart(p):                                            # 깎은 유리 심장. 금이 가 있다
    p = rot(p, "z", 7); x, y, z = p.unbind(-1); ax, az = x.abs(), z.abs(); V = [(0., .34), (.26, .74), (.62, .82), (.94, .52), (.98, .14), (.56, -.52), (0., -1.10)]; d = None
    for (x1, y1), (x2, y2) in zip(V[:-1], V[1:]):
        nx, ny = -(y2-y1), x2-x1; L = math.hypot(nx, ny); nx, ny = nx/L, ny/L; nx, ny = (nx, ny) if nx*(x1-.3)+ny*(y1-0) > 0 else (-nx, -ny); k = ax*nx+y*ny-(x1*nx+y1*ny)
        if x1 == 0. and y1 > 0: k = k*1.0
        c = k*.66+az*.75-.16; c2 = k*.40+az*.92-.27; e = torch.maximum(torch.maximum(k, c), c2); d = e if d is None else torch.maximum(d, e)
    d = torch.maximum(d, az-.40)
    if not hasattr(heart, "m"):
        C = [(-.30, .72), (-.10, .36), (-.26, .12), (.06, -.14), (-.06, -.40), (.10, -.66)]
        def tx(q, k):
            m = None
            for (a, b), (c, e) in zip(C[:-1], C[1:]): u_, v_ = c-a, e-b; t = (((q[:, 0]-a)*u_+(q[:, 1]-b)*v_)/(u_*u_+v_*v_)).clamp(0, 1); s = torch.sqrt((q[:, 0]-a-u_*t)**2+(q[:, 1]-b-v_*t)**2+1e-9); m = s if m is None else torch.minimum(m, s)
            m = m[:, None]; return torch.where((m < .030) & (q[:, 2:] > 0), T(1., .90, .84), k)
        heart.m = Q("#86213a", "#cf4257", "#f4938f", tex=tx, sh=.03, li=-.10)
    return [(d*.9, heart.m)]
ITEMS = {"relic_ember": (ember, dict(yaw=-12, pitch=10, scale=3.05, at=(0, .12, 0)), .9), "relic_bell": (bell, dict(yaw=-10, pitch=8, scale=2.75, at=(0, -.10, 0)), 0), "relic_cairn": (cairn, dict(yaw=-14, pitch=12, scale=2.95, at=(0, .03, 0)), 0), "relic_feather": (feather, dict(yaw=-8, pitch=4, scale=2.85, at=(0, 0, 0)), 0),
 "relic_moon": (moon, dict(yaw=-14, pitch=6, scale=2.60, at=(0, 0, 0)), 0), "relic_bottle": (bottle, dict(yaw=-10, pitch=8, scale=2.75, at=(0, -.02, 0)), 0), "relic_clover": (clover, dict(yaw=-8, pitch=6, scale=2.85, at=(.02, -.02, 0)), 0), "relic_heart": (heart, dict(yaw=-16, pitch=8, scale=2.55, at=(0, -.12, 0)), 0)}
def job(n, px=256, k=3, od=None): f, v, b = ITEMS[n]; R = rend(f, size=(px*k, px*k), chunk=200000, **v); return paint(R, (px, px), n, fog=.0, bleed=b, od=od)
if __name__ == "__main__":
    od = "C:/AI/out/relic"; os.makedirs(od, exist_ok=True)
    for n in [n for n in ITEMS if len(sys.argv) < 2 or any(a in n for a in sys.argv[1].split(","))]:
        t = time.time(); job(n, od=od); print(n, round(time.time()-t, 1), flush=True)
