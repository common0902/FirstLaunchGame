"""뚜껑이 살짝 들려 빛이 새는 상자 여섯 (장비·원소 × 일반·고급·왕실). 모양·색은 chest3/boxes4/shop5 그대로, 뚜껑 각도만 다르다"""
import sys, os, time; sys.path.insert(0, "C:/AI/p3d"); import chest3 as C, boxes4 as B, shop5 as S; from chest3 import *
TILT, GAP = -19, .22; PUP = .114                       # 고급은 왕관이 잘리지 않게 위로 32픽셀 더 그린다 (바닥 줄은 같다)
OUTD = "C:/AI/out/p3d/ajar"
def lid(p): return sub(rot(sub(p, 0, HY+.015, -HD), "x", TILT), 0, 0, HD)
def ajar(kind, tier, m):
    f = closed(m["wood"], m["band"], m["lock"], m["line"], gap=GAP, tilt=TILT)
    def g(p):
        o = f(p); L = lid(p); z = sub(L, 0, -.05, HD+.11)
        if kind == "element": o += gems3(z)
        else: o = o[:-2]+shieldlock(z)
        if tier == "premium": o += B.crown(rot(sub(L, 0, .655, .06), "x", 10), .98)
        if tier == "royal":
            o += S.crown2(rot(sub(L, 0, .655, .06), "x", 10), 1.16)
            for s in (-1, 1): o += [(S.gem(L, s*.50, .30, .665, .105, 0, 62), S.P1), (S.gem(p, s*.80, .30, .655, .085, 0, 80), S.P2)]
        return o
    return g
def job(n):
    tier, kind = n.split("_"); t = time.time()
    m = S.IVORY(kind) if tier == "royal" else B.mats(kind) if tier == "premium" else B.base(kind)
    pr = tier == "premium"; R = rend(ajar(kind, tier, m), size=(768, 768 if pr else 704), chunk=200000, **(S.RC if tier == "royal" else dict(CL, scale=2.45*768/704, at=(0, .72+PUP, 0)) if pr else CL)); paint(R, (384, 384 if pr else 352), n, bleed=1.25, od=OUTD); print(n, round(time.time()-t, 1), flush=True)
if __name__ == "__main__": os.makedirs(OUTD, exist_ok=True); [job(n) for n in (sys.argv[1].split(",") if len(sys.argv) > 1 else [t+"_"+k for t in ("normal", "premium", "royal") for k in ("equip", "element")])]
