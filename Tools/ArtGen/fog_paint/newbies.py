"""더 나오는 일반 몬스터 넷: 숲쥐(떼) · 봉숭이(터지는 씨) · 떠돌이 등불(맴돈다) · 달팽이(껍데기에 숨는다). 규칙은 beasts.py와 같다"""
import sys, os; sys.path.insert(0, "C:/AI/p3d")
import beasts; from beasts import *
OUT = "C:/AI/out/newbies"; os.makedirs(OUT, exist_ok=True)
FL = lambda im: im.transpose(Image.FLIP_LEFT_RIGHT)
GL4 = {"grass": ("#7f9a3e", "#c9d873", "#f3f6c0"), "water": ("#2f86a8", "#86d3e6", "#effcff"), "frost": ("#8fb4ca", "#d5e8f0", "#ffffff"), "fire": ("#c9501f", "#f9a242", "#fff0bd")}
def mouse(e, f=0):
    """숲쥐: 귀가 큰 작은 쥐. 네 마리씩 떼로 달려온다"""
    c = Fog(400, 300, seed=51); w = (0, 1, -1)[f]; b = (0, -7, 2)[f]; A = ACC[e]
    c.br([(286, 226), (336, 214-w*6), (366, 172-w*12), (356, 128-w*16), (384, 104-w*16)], 15, 5, DK3)                    # 꼬리
    if e == "fire": tongue(c, 384, 112-w*16, 40, 23, 6)
    if e == "water": drop(c, 384, 116-w*16, 7)
    if e == "frost": c.fill(ell(384, 102-w*16, 8, 7), S_[1])
    if e == "grass": leaf(c, 384, 108-w*16, 30, 9, -50, MOSS[2], MOSS[0])
    for x, d in ((150, w), (196, -w), (252, -w), (284, w)): y = 284-max(0, d)*14; c.br([(x+6, 232), (x+d*9, y-8)], 24, 13, DK3); c.br([(x+d*9, y-5), (x-12+d*9, y-4)], 12, 9, DK3)
    c.oy = b; top = [(168, 150), (212, 116), (262, 116), (304, 152), (318, 196)]; behind(c, e, top, .85, f, 4)
    c.part([(120, 212), (146, 158), (206, 118), (264, 116), (310, 156), (322, 212), (296, 252), (220, 264), (146, 254)], DK, None, inside=lambda k: (vein(k, e if e in ("fire", "water") else "grass", ([(262, 150), (276, 184), (262, 214)], [(222, 158), (232, 186)]), 4.6), tide(k, 100, 330, 226, 4, 2, f*1.3) if e == "water" else None))
    if e == "grass": moss(c, top[:4], .78, 6, 13)
    elif e != "fire": mantle(c, e, top, 23, .8, 4, 5)
    hx, hy = 122, 176+w*3; H = lambda P: [(hx+x, hy+y)+tuple(z) for x, y, *z in P]
    c.part(ell(hx+52, hy-58, 35, 39, 14, n=80), DK3); c.fill(ell(hx+54, hy-55, 22, 26, 14, n=60), DK2)                     # 먼 쪽 귀
    c.part(H([(-96, 30), (-70, 2), (-34, -28), (14, -44), (58, -24), (70, 18), (46, 54), (0, 62), (-54, 54), (-88, 46)]), DK)
    c.part(ell(hx+10, hy-60, 42, 46, -8, n=90), DK); c.fill(ell(hx+9, hy-57, 29, 33, -8, n=70), A[0]); c.fill(ell(hx+7, hy-53, 19, 24, -8, n=60), A[1])                       # 가까운 귀
    if e == "frost": snow(c, H([(-26, -82), (-8, -102), (14, -107), (36, -98), (48, -80)]), 15, 3, 4, 3)
    c.fill(ell(hx-96, hy+30, 11, 9.5), {"grass": "#a5574b", "water": W_[1], "frost": S_[1], "fire": F_[1]}[e])
    for q in (-1, 0, 1): c.stroke(H([(-72, 36+q*6), (-104, 40+q*17)]), 2.6, DK2, a=.2, b=.8)
    [c.fill(H([(x, 48, 1), (x+10, 49, 1), (x+5, 65, 1)]), EYE) for x in (-70, -58)]
    cfade(c, .62, FD[e], .4 if e != "water" else .16); eyes(c, ((hx-34, hy+2, 18), (hx+12, hy+4, 14))); return FL(c.image(2))
def pod(e, f=0, full=False):
    """봉숭이: 씨가 꽉 찬 꼬투리. 가까이 오면 부풀어 터진다"""
    c = Fog(340, 380, seed=53); w = (0, 1, -1)[f]; b = (0, -7, -7)[f] if not full else 0; X, Y = 170, 216; A, G = ACC[e], GL4[e]; rx, ry = (118, 112) if full else (96, 108)
    for x, d in ((136, w), (204, -w)): y = 358-max(0, d)*17; c.fill([(x-16, y-44, 1), (x+16, y-44, 1), (x+20, y-6), (x+24, y+2, 1), (x-24, y+2, 1), (x-20, y-6)], DK3)
    c.oy = b; t = w*4
    c.br([(X, Y-ry+14), (X+4+t, Y-ry-26), (X+22+t*2, Y-ry-54)], 15, 8, "#5a4a42" if e != "frost" else "#54626a")            # 심지 같은 꼭지
    tip = (X+24+t*2, Y-ry-58)
    if e == "fire": fire(c, tip[0], tip[1]+8, 1.15 if full else .95, (3, -4, 4)[f])
    elif e == "water": drop(c, tip[0], tip[1]+2, 13); bob(c, tip[0]+26, tip[1]-16+(0, 4, 2)[f], 5)
    elif e == "frost": [c.stroke([(tip[0]-math.cos(a)*19, tip[1]-math.sin(a)*19), (tip[0]+math.cos(a)*19, tip[1]+math.sin(a)*19)], 5, S_[2], a=.5, b=.5) for a in (0, math.pi/3, math.pi*2/3)]
    else: c.fill(ell(tip[0], tip[1], 17, 16), "#8e3b33"); c.fill(ell(tip[0]-2, tip[1]-2, 13, 12), "#c9584a"); c.fill(ell(tip[0]-5, tip[1]-6, 4.5, 4), "#efb09b")
    def ins(k):
        k.glow(X, Y+30, 120 if full else 84, G[0], .85 if full else .4)
        for s in (-1, 0, 1):                              # 벌어지는 솔기 사이로 빛이 샌다
            P = [(X+s*rx*.16, Y-ry*.94), (X+s*rx*.66, Y-ry*.40), (X+s*rx*.72, Y+ry*.24), (X+s*rx*.30, Y+ry*.90)] if s else [(X, Y+ry*.44), (X+3, Y+ry*.68), (X, Y+ry*.94)]; wd = 15 if full else 8
            for m, col in ((1.5, DK3), (1.0, G[0]), (.64, G[1]), (.28, G[2])): k.stroke(P, wd*m, col, a=.3, b=.3, peak=.5)
    c.part([(X, Y-ry, 1), (X+rx*.62, Y-ry*.80), (X+rx, Y-ry*.05), (X+rx*.80, Y+ry*.68), (X, Y+ry), (X-rx*.80, Y+ry*.68), (X-rx, Y-ry*.05), (X-rx*.62, Y-ry*.80)], DK, None, inside=ins)
    cap_ = [(X-rx*.74, Y-ry*.62), (X-rx*.40, Y-ry*.90), (X, Y-ry*1.0), (X+rx*.40, Y-ry*.90), (X+rx*.74, Y-ry*.62)]
    if e == "grass": [leaf(c, X+q*8, Y-ry+8, l, 15, a, MOSS[1+i % 2], MOSS[0]) for i, (q, l, a) in enumerate(((-1, 70, 152), (1, 70, 28), (-.5, 56, 196), (.5, 56, -16)))]
    elif e != "fire": mantle(c, e, cap_, 25, .9, 5, 6)
    else: [leaf(c, X+q*8, Y-ry+8, 62, 14, a, "#7a2f1c", "#4a1f18") for q, a in ((-1, 154), (1, 26))]
    if full: [spark(c, X+math.cos(a)*(rx+26), Y+math.sin(a)*(ry+20), r) if e == "fire" else c.fill(ell(X+math.cos(a)*(rx+26), Y+math.sin(a)*(ry+20), r, r), G[1]) for a, r in ((-.5, 5), (-2.5, 6), (.35, 4), (2.9, 4))]
    cfade(c, .66, FD[e], .34 if e != "water" else .14)
    if full: [c.stroke([(x-17, 206-s*10), (x+s*3, 214), (x-17 if s < 0 else x-17, 224)] if s > 0 else [(x+17, 196), (x-3, 206), (x+17, 216)], 6.5, EYE, a=.5, b=.5) for x, s in ((136, 1), (206, -1))] if False else [c.stroke(P, 6.5, EYE, a=.5, b=.5) for P in ([(120, 194), (150, 208), (120, 222)], [(222, 194), (192, 208), (222, 222)])]; c.fill(ell(171, 246, 15, 17), DK3)
    else: eyes(c, ((140, 208, 16), (200, 206, 19)))
    return c.image(2)
def lantern(e, f=0):
    """떠돌이 등불: 주인을 잃은 낡은 등불. 둘레를 맴돌다 파고든다"""
    c = Fog(320, 440, seed=55); q = (0, 1, -1)[f]; X = 160; A, G = ACC[e], GL4[e]; sw = lambda y: q*(y-200)*.05
    for i, (x, L, w0) in enumerate(((118, 74, 13), (160, 108, 17), (202, 82, 13))): c.br([(x+(0 if j < 1 else math.sin(j*1.3+i+f*2.1)*9), 300+L*j/5) for j in range(6)], w0, 2.5, DK3 if i != 1 else DK2)     # 해진 천 자락
    c.stroke([(X-34, 92), (X-30, 52), (X+q*3, 34), (X+30, 52), (X+34, 92)], 11, DK3, a=.8, b=.8); c.stroke([(X-8+q*3, 34), (X+q*3, 18), (X+10+q*3, 22), (X+9+q*3, 36)], 7, DK3, a=.8, b=.5)                  # 손잡이와 고리
    if e == "fire": [tongue(c, x, 104+abs(x-160)*.2, h, 22, (x-160)*.1+(3, -4, 4)[f]) for x, h in ((112, 38), (208, 38))]
    c.fill(ell(X, 208, 96, 100, n=120), G[0]); c.fill(ell(X, 212, 84, 88, n=120), G[1]); c.fill(ell(X-4, 216, 58, 64, n=120), G[2], .75)           # 유리 속의 불빛
    l = (0, 7, -7)[f]; c.fill([(X+6+l, 150, 1), (X+26+l*.5, 184), (X+50, 216), (X+52, 252), (X+30, 280), (X-30, 280), (X-52, 252), (X-50, 214), (X-22+l*.3, 196)], DK)      # 불빛 속에 들어앉은 검은 불꽃
    c.part([(74, 152, 1), (246, 152, 1), (238, 186), (222, 176), (160, 168), (98, 176), (82, 186)], DK); c.part([(80, 246), (98, 258), (160, 266), (222, 258), (240, 246), (246, 284, 1), (214, 312, 1), (106, 312, 1), (74, 284, 1)], DK, None, inside=(lambda k: tide(k, 60, 260, 284, 3, 2, f*1.4)) if e == "water" else None)
    for s in (-1, 1): c.br([(X+s*86, 150), (X+s*99, 206), (X+s*86, 262)], 15, 15, DK); c.br([(X+s*44, 160), (X+s*52, 176)], 9, 3, DK3); c.br([(X+s*44, 268), (X+s*52, 250)], 9, 3, DK3)
    c.part([(62, 158, 1), (76, 124), (112, 96), (X, 84), (208, 96), (244, 124), (258, 158, 1), (X, 168)], DK, None, inside=lambda k: [k.stroke([(X+x*.5, 92), (X+x, 158)], 4, DK2, a=.4, b=.3) for x in (-52, 0, 52)])
    roof = [(72, 138), (112, 100), (X, 86), (208, 100), (248, 138)]
    if e == "grass": moss(c, roof, .85, 7, 14); leaf(c, 244, 158, 34, 9, 66, MOSS[1], MOSS[0]); leaf(c, 78, 160, 28, 8, 112, MOSS[2], MOSS[0])
    elif e != "fire": mantle(c, e, roof, 24, .9, 6, 6)
    if e == "frost": [ice(c, x, 162, l, 5) for x, l in ((80, 18), (106, 12), (214, 13), (240, 19))]; [ice(c, x, 311, l, 5) for x, l in ((124, 13), (196, 15))]
    if e == "water": [drop(c, x, y, r) for x, y, r in ((70, 180+(0, 6, 3)[f], 6), (250, 186+(0, 2, 7)[f], 7))]
    if e == "fire": crack(c, [(112, 292), (136, 284), (160, 294)], 4.6); crack(c, [(196, 290), (212, 282)], 4); [spark(c, x, y, r) for x, y, r in (((58, 92, 4), (262, 70, 4)), ((66, 72, 4), (254, 88, 3.4)), ((52, 78, 3.4), (268, 84, 4)))[f]]
    eyes(c, ((141, 232, 14), (181, 230, 17))); return c.image(2)
def snail(e, f=0, hide=False):
    """달팽이: 껍데기를 진 느린 달팽이. 다치면 껍데기 속으로 숨는다"""
    c = Fog(440, 360, seed=57); w = (0, 1, -1)[f]; A, G = ACC[e], GL4[e]; z = w*6
    if not hide:
        for x0, x1, y1, r in ((112, 74-z*.4, 66+w*4, 15), (142, 134-z*.3, 48-w*3, 18)): c.br([(x0+8, 222), (x0-4, 150), (x1, y1+12)], 24, 14, DK3)
        c.part([(16-z, 338, 1), (40-z, 318), (62, 288), (44, 262), (40, 222), (66, 190), (112, 178), (154, 200), (178, 262), (250, 292), (350, 304), (424+z, 338, 1), (300, 342), (120, 344)], DK3, None, inside=lambda k: (tide(k, 20, 430, 314, 3, 4, f*1.4) if e == "water" else None, [k.stroke([(200+i*44, 334), (214+i*44, 312)], 4, DK2, a=.3, b=.3) for i in range(5)]))
        c.stroke([(50, 250), (70, 264), (96, 258)], 5, DK2, a=.3, b=.3)
    else: c.part([(150, 342, 1), (160, 316), (220, 306), (340, 308), (388, 342, 1)], DK3)
    c.oy = (0, -3, 2)[f] if not hide else 8; X, Y, r = 262, 194, 124
    shell = [(X-r*.94, Y+r*.60), (X-r*1.0, Y-r*.10), (X-r*.66, Y-r*.78), (X, Y-r*1.04), (X+r*.70, Y-r*.76), (X+r*1.02, Y-r*.05), (X+r*.86, Y+r*.66), (X+r*.30, Y+r*.98), (X-r*.50, Y+r*.94)]; top = [(X-r*.94, Y-r*.28), (X-r*.64, Y-r*.79), (X, Y-r*1.04), (X+r*.68, Y-r*.77), (X+r*.98, Y-r*.22)]
    behind(c, e, top, 1.1, f, 5)
    a = np.linspace(.3, 4.5*math.pi, 90); sp = [(X+6+math.cos(t+.5)*(r*.90-t*7.4), Y+6+math.sin(t+.5)*(r*.88-t*7.2)) for t in a]
    def ins(k):
        k.glow(X, Y+20, 120, G[0], .35); k.stroke(sp, 22, DK3, a=.05, b=.25)
        if e == "fire": crack(k, sp[6:], 7)
        else: [k.stroke(sp, m, col, a=.05, b=.3) for m, col in ((11, A[0]), (6, A[1]))]; k.stroke(sp[8:60], 2.4, A[2], a=.3, b=.3)
    c.part(shell, DK, None, inside=ins)
    if e == "grass": moss(c, top, 1.05, 8, 12); shroom(c, X+54, Y-r*.90, 1.25); shroom(c, X+80, Y-r*.74, .85)
    elif e != "fire": mantle(c, e, top, 36, 1.1, 9, 8)
    if e == "frost": [ice(c, x, Y+r*.84, l, 6) for x, l in ((X-64, 18), (X+52, 21), (X+84, 14))]
    if e == "water": [drop(c, x, y+(0, 5, 2)[f], q) for x, y, q in ((X-r-6, Y+40, 7), (X+r+6, Y+34, 8))]
    cfade(c, .68, FD[e], .4 if e != "water" else .16)
    if hide: c.part(ell(X-r*.80, Y+r*.62, 42, 38, n=90), DK3); eyes(c, ((X-r*.92, Y+r*.60, 11), (X-r*.66, Y+r*.60, 12)))
    else: c.oy = 0; eyes(c, ((74-z*.4, 66+w*4, 20), (134-z*.3, 48-w*3, 24)))
    return FL(c.image(2))
NEW = {"mouse": (mouse, (192, 396, 568, .232)), "pod": (pod, (256, 340, 720, .31)), "lantern": (lantern, (256, 320, 820, .285)), "snail": (snail, (288, 440, 684, .315))}
IT2 = {f"{n}_{e}_{f}": (lambda fn=fn, a=a, e=e, f=f: square(fn(e, f), *a)) for n, (fn, a) in NEW.items() for e in ELS for f in range(3)}
for e_ in ELS: IT2[f"pod_{e_}_full"] = lambda e=e_: square(pod(e, 0, True), *NEW["pod"][1]); IT2[f"snail_{e_}_hide"] = lambda e=e_: square(snail(e, 0, True), *NEW["snail"][1])
def job(n): IT2[n]().save(f"{OUT}/{n}.png")
if __name__ == "__main__":
    from multiprocessing import Pool; import time; t = time.time(); N = [n for n in IT2 if sys.argv[1] == "all" or any(a in n for a in sys.argv[1].split(","))]
    with Pool(10) as p: p.map(job, N, chunksize=1)
    print(len(N), round(time.time()-t, 1))
    if len(sys.argv) > 2: k = 250; c = int(sys.argv[3]); b = Image.new("RGBA", (c*k, (len(N)+c-1)//c*k), "#a9c6b4"); [b.paste(m, (i % c*k, i//c*k), m) for i, m in enumerate(Image.open(f"{OUT}/{n}.png").resize((k, k), Image.LANCZOS) for n in N)]; b.save(sys.argv[2])
