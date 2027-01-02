"""보스의 새 공격 그림: 솟는 물기둥·얼음 가시·불기둥, 불덩이, 회오리, 낙석, 혀, 뿔을 휘두른 자국. foefx.py와 같은 규칙(붉은 테두리 + 크림색 심)"""
import sys, math; sys.path.insert(0, "C:/AI/p3d")
from foefx import *
O2 = "C:/AI/out/rig/fx"; os.makedirs(O2, exist_ok=True)
def grow(p, cx, cy, k): return [((x-cx)*k+cx, (y-cy)*k+cy)+tuple(z) for x, y, *z in p]
def base(c): c.fill([(18, 274), (44, 254), (100, 246), (156, 254), (182, 274), (150, 288), (100, 292), (50, 288)], DK2)
def spout():                                            # 물기둥: 붉은 테두리, 파란 물, 크림 거품
    c = Fog(200, 300, seed=15, ss=3, wob=.6); base(c)
    b = [(100, 22), (124, 50), (118, 92), (132, 150), (128, 210), (158, 270, 1), (42, 270, 1), (72, 210), (66, 150), (82, 92), (76, 40)]
    c.fill(b, RD[1]); c.part([(100, 34), (114, 58), (108, 94), (121, 152), (117, 212), (142, 266, 1), (58, 266, 1), (83, 212), (77, 152), (92, 94), (86, 48)], W_[0], None, inside=lambda k: [k.stroke(p, w, q, a=.3, b=.2) for p, w, q in (([(92, 60), (100, 130), (90, 200), (82, 262)], 13, W_[1]), ([(108, 60), (106, 140), (114, 206), (122, 262)], 9, W_[1]), ([(100, 40), (100, 120), (102, 200), (102, 260)], 6, W_[2]))])
    for x, y, r in ((66, 42, 11), (136, 38, 12), (100, 19, 12), (52, 62, 7), (150, 66, 8)): c.fill(ell(x, y, r+4, r+4), RD[1]); c.fill(ell(x, y, r, r), W_[1]); c.fill(ell(x-r*.25, y-r*.3, r*.45, r*.4), EYE)
    for x, y, r in ((40, 268, 15), (70, 276, 18), (104, 280, 20), (138, 276, 17), (164, 268, 13)): c.fill(ell(x, y, r+4, r*.72+4), RD[1])
    for x, y, r in ((40, 268, 15), (70, 276, 18), (104, 280, 20), (138, 276, 17), (164, 268, 13)): c.fill(ell(x, y, r, r*.72), W_[1]); c.fill(ell(x-2, y-3, r*.6, r*.36), W_[3])
    return c.image()
def icespike():                                         # 얼음 가시 세 개
    c = Fog(200, 300, seed=16, ss=3, wob=.3); base(c)
    def shard(x, top, w, lean, main):
        P = [(x+lean, top, 1), (x+w*.5+lean*.5, top+(272-top)*.34, 1), (x+w*.62, 272, 1), (x-w*.62, 272, 1), (x-w*.42+lean*.5, top+(272-top)*.42, 1)]
        c.fill(grow(P, x, 200, 1.0), RD[1]); Q = [(x+lean, top+17, 1), (x+w*.5+lean*.5-7, top+(272-top)*.36, 1), (x+w*.62-9, 268, 1), (x-w*.62+9, 268, 1), (x-w*.42+lean*.5+7, top+(272-top)*.44, 1)]
        c.part(Q, "#8fb4c8", None, inside=lambda k: (k.fill([(x+lean, top, 1), (x+lean*.4+4, 272, 1), (x-w, 272, 1), (x-w, top, 1)], "#cfe2ec"), k.stroke([(x+lean, top+20), (x+lean*.5+3, top+(272-top)*.5), (x+4, 268)], 5, "#ffffff", a=.3, b=.2)))
    shard(52, 120, 50, -18, 0); shard(150, 96, 52, 20, 0); shard(100, 4, 66, 4, 1)
    for x, y, r in ((38, 274, 14), (80, 281, 18), (126, 281, 18), (164, 273, 13)): c.fill(ell(x, y, r+3, r*.6+3), RD[1]); c.fill(ell(x, y, r, r*.6), S_[1]); c.fill(ell(x-2, y-2, r*.6, r*.32), S_[3] if len(S_) > 3 else S_[2])
    return c.image()
def firespike():                                        # 땅에서 솟는 불기둥 (검은 바위 사이)
    c = Fog(200, 300, seed=17, ss=3, wob=.5); base(c)
    def tong(k, col): c.fill(grow([(106, 4, 1), (116, 60), (140, 40, 1), (134, 110), (152, 160), (148, 262, 1), (52, 262, 1), (46, 168), (62, 112), (54, 66, 1), (82, 92), (92, 48)], 100, 262, k), col)
    for k, col in ((1.0, RD[1]), (.9, F_[0]), (.74, F_[1]), (.54, F_[2]), (.34, F_[3])): tong(k, col)
    for x, w, h in ((40, 32, 34), (76, 40, 24), (122, 42, 26), (160, 32, 36)): c.part([(x-w*.6, 280, 1), (x-w*.4, 280-h, 1), (x+w*.2, 280-h*1.1, 1), (x+w*.6, 280, 1)], DK, None, inside=lambda k: k.stroke([(x-4, 280-h), (x+3, 280)], 4, F_[1], a=.3, b=.3))
    return c.image()
def ember():                                            # 불덩이 탄 (오른쪽으로 날아간다)
    c = Fog(192, 112, seed=18, ss=4, wob=.3)
    def b(k, col): c.fill(grow([(180, 56), (160, 88), (122, 96), (84, 84), (40, 92, 1), (62, 72), (10, 62, 1), (56, 48), (30, 26, 1), (84, 30), (122, 16), (160, 24)], 134, 56, k), col)
    for k, col in ((1.0, RD[0]), (.9, RD[1]), (.70, F_[1]), (.48, F_[2]), (.26, EYE)): b(k, col)
    return c.image()
def whirl(f):                                           # 회오리: 아래가 좁은 바람 기둥. 세 장이 돌아간다
    c = Fog(220, 260, seed=19, ss=3, wob=.3); N = 24; c.fill(ell(110, 242, 42, 12), DK2, .55); ph = f*math.tau/3
    def row(t): y = 240-t*196; return 110+math.sin(t*5.2+ph)*9*(1-t*.5), y, 15+t*60+t*t*18+math.sin(t*17-ph)*3, 6+t*17
    R = [row(i/(N-1)) for i in range(N)]
    def body(g): L = [(x-r-g, y) for x, y, r, _ in R]; Rr = [(x+r+g, y) for x, y, r, _ in R]; return L, Rr
    for g, col in ((7, RD[1]), (0, "#46606384"[:7])):
        L, Rr = body(g); x, y, r, ry = R[-1]; top = [(x+math.cos(a)*(r+g), y-math.sin(a)*(ry+g*.9)) for a in np.linspace(math.pi, 0, 18)]; x, y, r, ry = R[0]; bot = [(x+math.cos(a)*(r+g), y+math.sin(a)*(ry+g)) for a in np.linspace(0, math.pi, 10)]
        c.fill(L+top[1:-1]+Rr[::-1]+bot[1:-1], col)
    for i in range(6):                                  # 기둥을 감고 도는 바람결
        t = ((i+f/3)/6) % 1; x, y, r, ry = row(.06+t*.86); k = .5+.5*t
        P = [(x+math.cos(a)*r*.93, y+math.sin(a)*ry*.9+(a/math.pi-.5)*-10*k) for a in np.linspace(.06*math.pi, .94*math.pi, 16)]
        c.stroke(P, 15*k, "#5f7d7d", a=.2, b=.2); c.stroke([(u, v-5*k) for u, v in P[1:-3]], 6*k, EYE if i % 2 else "#c3d8cb", a=.35, b=.12)
    x, y, r, ry = R[-1]; c.fill(ell(x, y, r*.93, ry*.86), "#6f8f8c"); c.fill(ell(x, y+1, r*.70, ry*.60), "#3a5053"); c.fill(ell(x+2, y+3, r*.40, ry*.32), "#223034"); a0 = f*120
    c.stroke([(x+math.cos(math.radians(a0+z))*r*.82, y+math.sin(math.radians(a0+z))*ry*.74) for z in range(0, 150, 10)], 6, EYE, a=.1, b=.4)
    for z in range(4):
        a = math.radians(f*120+z*90+20); u, v = 110+math.cos(a)*92, 130+math.sin(a)*50+z*9-10; d = math.degrees(a)+50; c.fill(ell(u, v, 11, 6, d), RD[1]); c.fill(ell(u, v, 7.5, 3.4, d), MOSS[1])
    return c.image()
def rock():
    c = Fog(200, 190, seed=20, ss=3, wob=.5); P = [(40, 60, 1), (84, 18, 1), (140, 20, 1), (182, 66, 1), (186, 126, 1), (142, 172, 1), (72, 176, 1), (20, 134, 1)]
    c.fill(grow(P, 102, 98, 1.07), RD[1]); c.part(P, DK, None, inside=lambda k: (k.fill([(40, 60, 1), (84, 18, 1), (140, 20, 1), (182, 66, 1), (120, 74, 1), (74, 88, 1)], "#5f7474"), k.fill([(182, 66, 1), (186, 126, 1), (142, 172, 1), (128, 130, 1), (120, 74, 1)], "#2b3a40"), k.stroke([(74, 88), (92, 124), (72, 176)], 5, DK2, a=.2, b=.3), k.stroke([(120, 74), (128, 130)], 5, DK2, a=.2, b=.3), k.stroke([(54, 62), (88, 30), (132, 30)], 6, "#a9bdb4", a=.3, b=.3)))
    return c.image()
def tongue_strip():                                     # 혀 (왼쪽 72칸은 둥근 뿌리, 나머지만 가로로 늘인다)
    def bar(y0, y1, x0): r = (y1-y0)/2; return [(x0+r-r*math.sin(a*math.pi/12), (y0+y1)/2-r*math.cos(a*math.pi/12), 1) for a in range(13)]+[(256, y1, 1), (256, y0, 1)]
    c = Fog(256, 72, seed=21, ss=4, wob=0)
    for y0, y1, x0, col in ((8, 64, 4, RD[0]), (14, 58, 10, "#d9574f"), (20, 34, 26, "#f08a78"), (42, 46, 34, "#b03a3c")): c.fill(bar(y0, y1, x0), col, wob=0)
    return c.image()
def tongue_tip():
    c = Fog(150, 132, seed=22, ss=4, wob=.2); P = [(4, 38, 1), (48, 30), (84, 10), (126, 20), (144, 62), (128, 108), (86, 122), (48, 102), (4, 94, 1)]
    c.fill(P, RD[0]); c.fill(grow(P, 76, 66, .88), "#d9574f"); c.fill([(18, 46), (56, 42), (88, 24), (116, 32), (122, 50), (86, 48), (54, 60), (18, 60)], "#f08a78"); c.fill(ell(104, 38, 15, 7, -14), EYE, .9); c.stroke([(20, 76), (70, 84), (108, 78)], 5, "#b03a3c", a=.2, b=.3); return c.image()
def sweep():                                            # 뿔을 휘두른 자국: 가운데가 축, 오른쪽을 바라보는 부채꼴 초승달
    c = Fog(512, 512, seed=23, ss=2, wob=0)
    def cres(a0, a1, r1, r0, col, op=1):
        n = 46; A = np.linspace(a0, a1, n); u = np.linspace(0, 1, n); w = np.sin(np.pi*u**1.5)**.75
        o = [(256+math.cos(math.radians(a))*r1, 256-math.sin(math.radians(a))*r1) for a in A]; i = [(256+math.cos(math.radians(a))*(r1-(r1-r0)*k), 256-math.sin(math.radians(a))*(r1-(r1-r0)*k)) for a, k in zip(A[::-1], w[::-1])]
        c.fill([(*o[0], 1)]+o[1:-1]+[(*o[-1], 1)]+i[1:-1], col, op, wob=0)
    cres(-72, 72, 250, 128, RD[1], .55); cres(-66, 70, 244, 158, RD[1]); cres(-60, 69, 238, 176, RD[2]); cres(-50, 68, 232, 196, EYE)
    for k, r in enumerate((150, 176, 204)): c.stroke([(256+math.cos(math.radians(a))*r, 256-math.sin(math.radians(a))*r) for a in np.linspace(-52+k*9, 40+k*7, 24)], 5-k, EYE, a=.3, b=.3, op=.5)
    return c.image()
ALL = {"foe_spike_water": spout, "foe_spike_frost": icespike, "foe_spike_fire": firespike, "foe_fire": ember, "foe_whirl_0": lambda: whirl(0), "foe_whirl_1": lambda: whirl(1), "foe_whirl_2": lambda: whirl(2), "foe_rock": rock, "foe_tongue": tongue_strip, "foe_tongue_tip": tongue_tip, "foe_sweep": sweep}
if __name__ == "__main__":
    L = {}
    for n, f in ALL.items(): L[n] = f(); L[n].save(f"{O2}/{n}.png")
    old = [Image.open(f"C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/Sprites/{n}.png").convert("RGBA") for n in ("foe_root", "foe_shot", "foe_feather")]
    S = Image.new("RGB", (1560, 1150), "#a9c9bb"); x = 10; y = 10
    for i in old+list(L.values()):
        if x+i.width > 1560: x = 10; y += 310
        S.paste(i, (x, y), i); x += i.width+14
    S.save(O2+"/_sheet.png")
