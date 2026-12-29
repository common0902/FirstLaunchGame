"""굽이치는 길 그림. 위아래가 이어지는 512x1024 한 장을 게임에서 굽은 띠에 반복해 붙인다. 가로 512 = 띠 폭"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
import world2
OUT = "C:/AI/out/fog2"; ink.OUT = fog.OUT = OUT; W, HT = 512, 1024
def side(R, amp, n=5):                                  # 위아래가 이어지는 구불구불한 옆선
    w = [(k, R.uniform(0, 6.283), amp/(k**.75)) for k in (1, 2, 3, 5, 8, 13)[:n]]; return lambda y: sum(a*np.sin(y/HT*6.283*k+p) for k, p, a in w)
def strip(c, L, Rr, col, op=1.0): y = np.arange(-40, HT+41, 4.0); c.fill(np.concatenate([np.stack([L(y), y], 1), np.stack([Rr(y), y], 1)[::-1]]), col, op, wob=0)
def rep(f, y): [f(y+d) for d in (0, HT, -HT)]
def path(kind):
    R = random.Random({"forest": 3, "swamp": 5, "frost": 9}[kind]); c = Fog(W, HT, seed=60, ss=2, wob=0); a, b, a2, b2 = side(R, 9), side(R, 9), side(R, 7), side(R, 7)
    if kind == "forest":
        strip(c, lambda y: 62+a(y), lambda y: 450+b(y), "#cfdcc3", .75); strip(c, lambda y: 88+a(y)+a2(y), lambda y: 424+b(y)+b2(y), "#dde3c8"); strip(c, lambda y: 150+a2(y)*2.4, lambda y: 356+b2(y)*2.4, "#e7ead4", .8)
        for _ in range(46): x, y, r = R.gauss(256, 96), R.uniform(0, HT), R.uniform(3.5, 9); 104 < x < 408 and rep(lambda Y: (c.fill(ell(x+1.5, Y+2.5, r, r*.72), "#bcc6a6"), c.fill(ell(x, Y, r, r*.72), "#cdd4b8" if r < 6 else "#d3d8c2")), y)
        for _ in range(7): x, y, l, t = R.uniform(140, 370), R.uniform(0, HT), R.uniform(16, 26), R.uniform(0, 360); rep(lambda Y: leaf(c, x, Y, l, l*.24, t, "#c4cfa6", "#aebb90"), y)
        tuft_c = ("#7ea08c", "#94b39a", "#5f8577")
    elif kind == "swamp":
        strip(c, lambda y: 52+a(y), lambda y: 460+b(y), "#c7b592", .7); strip(c, lambda y: 74+a(y)+a2(y)*.5, lambda y: 438+b(y)+b2(y)*.5, "#b9a987"); strip(c, lambda y: 92+a(y)+a2(y), lambda y: 420+b(y)+b2(y), "#9fb4a6"); strip(c, lambda y: 136+a(y)+a2(y)*2.2, lambda y: 376+b(y)+b2(y)*2.2, "#adc1b2", .9)
        for _ in range(30): x, y, l = R.uniform(130, 330), R.uniform(0, HT), R.uniform(26, 78); rep(lambda Y: c.stroke([(x, Y), (x+l*.5, Y-3), (x+l, Y+1)], 3.4, "#d3dfcf", a=.4, b=.4), y)
        for _ in range(12): x, y, l = R.uniform(120, 340), R.uniform(0, HT), R.uniform(30, 70); rep(lambda Y: c.stroke([(x, Y), (x+l*.5, Y+3), (x+l, Y)], 3, "#8fa698", a=.4, b=.4), y)
        tuft_c = ("#a8916c", "#bba57e", "#8c7654")
    else:                                                # 눈에 반쯤 덮인 옛 왕궁의 돌길
        strip(c, lambda y: 60+a(y), lambda y: 452+b(y), "#dbe7ee", .8); strip(c, lambda y: 84+a(y), lambda y: 428+b(y), "#b3c6d2"); y = 0; row = 0; H_ = (118, 104, 126, 98, 112, 108, 124, 110, 124)
        for h in H_:
            x = 96+(row % 2)*-46+R.uniform(-8, 8)
            while x < 420:
                w = R.uniform(78, 122); x0, x1 = max(x, 92+a(y)), min(x+w, 420+b(y)); g = 5
                if x1-x0 > 26:
                    k = R.random(); col = "#cfdde6" if k < .4 else "#c5d5df" if k < .75 else "#d9e5ec"; j = [R.uniform(-4, 4) for _ in range(8)]
                    if R.random() > .1: rep(lambda Y: c.part([(x0+g+j[0], Y+g+8+j[1]), (x0+g+10, Y+g), (x1-g-10, Y+g+j[2]*.5), (x1-g+j[3], Y+g+10), (x1-g+j[4], Y+h-g-10), (x1-g-12, Y+h-g+j[5]*.5), (x0+g+10, Y+h-g), (x0+g+j[6], Y+h-g-12)], col, mix(col, "#9db4c3", .45), (0, 7), grain=.05), y); R.random() < .3 and rep(lambda Y: c.stroke([(x0+w*.3, Y+h*.25), (x0+w*.45, Y+h*.5), (x0+w*.38, Y+h*.72)], 3, "#a4b9c7", a=.3, b=.2), y)
                x += w
            y += h; row += 1
        for sx, f in ((1, a), (-1, b)):                 # 양옆에서 밀려든 눈
            q = side(R, 26, 6); strip(c, (lambda y: 40+a(y)) if sx > 0 else (lambda y: 400+b(y)+q(y)), (lambda y: 112+a(y)+q(y)) if sx > 0 else (lambda y: 472+b(y)), "#eef5f8")
        for _ in range(9): x, y, r = R.uniform(150, 360), R.uniform(0, HT), R.uniform(16, 34); P = [(math.cos(k*.785)*r*R.uniform(.8, 1.2), math.sin(k*.785)*r*.5*R.uniform(.8, 1.2)) for k in range(8)]; rep(lambda Y: c.fill([(x+u, Y+v) for u, v in P], "#eef5f8"), y)
        tuft_c = ("#8fa9ba", "#a7bfcd", "#7494a8")
    for _ in range(15 if kind != "frost" else 9):         # 길가에 걸친 풀
        s = R.choice((-1, 1)); y = R.uniform(0, HT); x = (92 if s < 0 else 420)+R.uniform(-16, 16); k, m, sd = R.uniform(.9, 1.45), R.choice((3, 4, 5)), R.randrange(999)
        def tf_(Y, x=x, k=k, m=m, sd=sd): q = random.Random(sd); col = q.choice(tuft_c); [c.br([(x+(u-(m-1)/2)*4*k, Y), (x+(u-(m-1)/2)*7*k, Y-13*k), (x+(u-(m-1)/2)*12*k+q.uniform(-3, 3), Y-(28-abs(u-(m-1)/2)*5+q.uniform(0, 6))*k)], 5.2*k, 1, col) for u in range(m)]
        rep(tf_, y)
    return c
def job(n): path(n[5:]).save(n)
if __name__ == "__main__": fog.run([f"path_{k}" for k in ("forest", "swamp", "frost")], "path2", 700, 3, "#c3d6c2", n=3)
