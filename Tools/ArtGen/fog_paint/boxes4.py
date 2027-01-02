"""고급 상자 (장비·원소) × 닫힘·열림: chest3의 상자를 보라 나무와 왕관으로 바꾼다. 화풍·크기·각도는 chest3 그대로"""
import sys, os, time, math; sys.path.insert(0, "C:/AI/p3d"); import chest3 as C; from chest3 import *
base = C.mats; PW = ("#6b4d92", "#45306b", "#8d6bb5")
def mats(kind):
    m = base(kind); w, wd, wl = PW; m["wood"] = Q(wd, w, wl); m["line"] = one(wd)
    m["inn"] = Q(*[mix(x, "#2a1a18", .45) for x in (wd, w, w)], tex=warm(.88, 1.25, .84, -.55, "#ffb14a")); return m
C.mats = mats
def crown(q, k=1.0):                                     # 가운데 아래가 원점인 왕관: 벌어진 고리 + 뾰족한 다섯 봉우리 (앞에 하나)
    p = q/k; x, y, z = p.unbind(-1); r = torch.sqrt(x**2+z**2+1e-9); R_ = .30+.16*y; a = torch.atan2(x, z); u = (a*6/(2*math.pi)); tri = 1-2*(u-torch.round(u)).abs()   # 봉우리에서 1, 골에서 0
    wall = smax((r-R_).abs()-.042, torch.maximum(-y, (y-(.09+.235*tri))*.62), .012)*.8; base_ = smax((r-.305).abs()-.062, (y-.035).abs()-.045, .02); ball = None
    for i in range(6):
        t = i*math.pi/3; b = sph(sub(p, math.sin(t)*.352, .345, math.cos(t)*.352), .052); ball = b if ball is None else torch.minimum(ball, b)
    gem_ = ell(sub(p, 0, .135, .345), (.062, .075, .040)); inner = smax(smax(r-.27, (y-.05).abs()-.05, .01), -y, .01)
    return [(su(.015, wall, base_)*k, COIN), (ball*k, COI2), (gem_*k, R1), (inner*k, DEEP)]
def shutp(kind):
    f = C.shut(kind)
    def g(p):
        o = f(p); L = sub(rot(sub(p, 0, HY+.015, -HD), "x", -6), 0, 0, HD); return o+crown(rot(sub(L, 0, .655, .06), "x", 10), .98)
    return g
def openp(kind):
    f = C.opened(kind)
    def g(p):
        o = f(p); gm = lambda x, y, z, r, l, a, b, M_: (crystal(rot(rot(sub(p, x, y, z), "z", a), "x", b), r, l, 6, .8), M_)
        V = Q("#5b3f8a", "#9a72cf", "#d8c2f2")                         # 금화 사이에 박힌 작은 자수정
        o += [gm(-.66, .93, .36, .085, .20, 34, 18, V), gm(.64, .94, .36, .085, .20, -30, 18, V)] if kind == "equip" else [gm(-.70, .95, .30, .085, .20, 34, 14, V), gm(.70, .95, .30, .085, .20, -34, 14, V)]
        return o
    return g
def job(n):
    k, o = n.split("_")[0], n.endswith("open"); t = time.time(); R = rend(openp(k) if o else shutp(k), size=(768, 704), chunk=270336, **(OP if o else CL)); im = paint(R, (384, 352), "p"+n, bleed=.9, od="C:/AI/out/p3d/q"); print(n, round(time.time()-t, 1), flush=True)
if __name__ == "__main__": os.makedirs("C:/AI/out/p3d/q", exist_ok=True); [job(n) for n in sys.argv[1].split(",")]
