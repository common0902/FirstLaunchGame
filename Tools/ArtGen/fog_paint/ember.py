"""화염 맵 「잿불 협곡」: 바닥 네 장, 주상절리 길, 로비 풍경. 다른 맵과 같은 원칙(안개처럼 옅은 바탕, 진한 색은 몬스터와 마법에만)"""
import sys, os; sys.path.insert(0, "C:/AI/p3d")
import elem, fireboss; from elem import *
import ground7, ground5, path2, scenes, inspect
from scenes import lerp3, glow, mist, lay, cv, tree, W, HH, GY
OUT = "C:/AI/out/ember"; os.makedirs(OUT, exist_ok=True)
ground7.C6["ember"] = dict(base="#cfbfba", lo="#c0adaa", hi="#dfcfc5", hi2="#ebdccd", leaf=("#cf9a7c", "#bd8d78"), peb="#b19c99"); ground5.BL["ember"] = ("#b39d9a", "#bfaba6", "#a68e8b")
def ground(v):                                            # 재 바닥. 칸 안쪽 한두 곳이 재 밑의 잿불로 은은히 달아올라 있다 (칸 가장자리는 네 장이 같아야 이어진다)
    im = np.asarray(ground7.ground("ember", v), np.float32)/255; n = 1024; R = random.Random(9100+v); c = Fog(n, n, seed=9100+v, ss=2, wob=.4); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); G = np.zeros((n, n), np.float32); H = G.copy(); put = []; k = np.random.default_rng(77+v); wob = noise(xx/60+v, yy/60)*30
    while len(put) < (3 if v % 2 else 2):
        x, y = R.uniform(250, n-250), R.uniform(230, n-230)
        if any(math.hypot(x-a, y-b) < 300 for a, b in put): continue
        put.append((x, y)); s = R.uniform(.85, 1.2); d = np.hypot((xx-x+wob)/(150*s), (yy-y+wob*.6)/(92*s)); G = np.maximum(G, np.clip(1-d, 0, 1)**1.3); H = np.maximum(H, np.clip(1-d*1.9, 0, 1)**1.2)
        for _ in range(R.randint(5, 7)):
            a, q = R.uniform(0, 6.28), R.uniform(.05, .62)**.8; X, Y = x+math.cos(a)*q*140*s, y+math.sin(a)*q*86*s; u = R.uniform(.7, 1.35); c.fill(ell(X, Y, 4.6*u, 2.8*u), R.choice(("#d98d66", "#e39c70", "#cf8465")))
    for M, col, op in ((G, "#e9b695", .62), (H, "#f2c8a0", .55)): m = (M*op)[..., None]; im = im*(1-m)+np.array(rgb(col), np.float32)/255*m
    o = Image.fromarray((im*255+.5).clip(0, 255).astype(np.uint8)).convert("RGBA"); o.alpha_composite(c.image().convert("RGBA")); return o.convert("RGB")
def path():                                               # 식은 용암이 여섯모로 갈라진 돌길. 틈에 옅은 온기만 남아 있다 (밟아도 되는 길이라 밝은 주황은 쓰지 않는다)
    HT = path2.HT; R = random.Random(14); c = Fog(path2.W, HT, seed=60, ss=2, wob=0); a, b, a2, b2 = path2.side(R, 9), path2.side(R, 9), path2.side(R, 7), path2.side(R, 7); rep, strip = path2.rep, path2.strip
    strip(c, lambda y: 58+a(y), lambda y: 454+b(y), "#c9b7b1", .7); strip(c, lambda y: 82+a(y)+a2(y)*.6, lambda y: 430+b(y)+b2(y)*.6, "#ad9994"); rows = 14; dy = HT/rows; dx = 88; J = {}
    for r in range(rows):
        for k in range(-1, 6): J[r, k] = (R.uniform(-9, 9), R.uniform(-8, 8), R.random(), R.random())
    for r in range(rows):
        for k in range(-1, 6):
            jx, jy, t, z = J[r, k]; x = 44+k*dx+(r % 2)*dx/2+jx; y = (r+.5)*dy+jy; L, Q = 88+a(y)+a2(y)*.6, 424+b(y)+b2(y)*.6
            if x < L+10 or x > Q-10 or t < .05: continue
            H = [(max(L, min(Q, x+math.cos(math.radians(30+q*60))*dx*.565)), y+math.sin(math.radians(30+q*60))*dy*.655) for q in range(6)]; m = np.mean(H, 0); col = ("#c2b0ab", "#cbbab4", "#d3c4bc", "#bcaaa5")[int(z*4)]
            if t > .90: rep(lambda Y: c.fill(tf([(u-m[0], v-m[1], 1) for u, v in H], m[0], Y+m[1]-y, 0, 1.03), "#cfa48f"), y)
            rep(lambda Y: c.part(tf([(u-m[0], v-m[1], 1) for u, v in H], m[0], Y+m[1]-y, 0, .93), col, mix(col, "#927c78", .34), (0, 6), grain=.05), y)
            if t < .2: rep(lambda Y: c.stroke([(x-14, Y-18), (x-2, Y-4), (x-8, Y+16)], 2.8, "#a08a87", a=.3, b=.2), y)
    for s, f in ((1, a), (-1, b)): q = path2.side(R, 15, 6); strip(c, (lambda y: 44+a(y)) if s > 0 else (lambda y: 412+b(y)+q(y)), (lambda y: 100+a(y)+q(y)) if s > 0 else (lambda y: 468+b(y)), "#d8c8bf")
    for _ in range(26): x, y, r = R.choice((R.gauss(96, 22), R.gauss(416, 22))), R.uniform(0, HT), R.uniform(3, 7.5); 60 < x < 452 and rep(lambda Y: (c.fill(ell(x+1.5, Y+2.5, r, r*.7), "#a8928f"), c.fill(ell(x, Y, r, r*.7), "#bba7a2")), y)
    return c
def wall(c, s, xs, col, top, R, step=34):                 # 층층이 깎인 협곡 벽 (s=1 왼쪽, -1 오른쪽)
    P = [(-30, -30, 1), (xs[0], -30, 1)]; y = top; led = []
    for i, x in enumerate(xs): led.append((x, y+step)); P += [(x, y, 1), (x+R.uniform(-3, 5), y+step*R.uniform(.7, 1.3), 1)]; y = P[-1][1]+R.uniform(1, 6)
    P += [(xs[-1]+14, HH+20, 1), (-30, HH+20, 1)]; c.fill([(p[0] if s > 0 else W-p[0], p[1], 1) for p in P], col); return led
def spire(c, x, w, y0, col, R):                           # 각진 돌기둥 무리
    for k in range(4): u = x+(k-1.5)*w*.27; h = y0+abs(k-1.4)*w*.45+R.uniform(-14, 14); q = w*.15; c.fill([(u-q, HH, 1), (u-q, h+9, 1), (u-q*.35, h, 1), (u+q*.8, h+4, 1), (u+q, h+14, 1), (u+q, HH, 1)], col)
def beast(im, col, k, w, y):                              # 안개 너머의 화산뿔. 눈과 용암만 비친다
    old = fireboss.tongue; fireboss.tongue = lambda c, x, y, h, v, l: old(c, x, y, h*.75, v*.92, l); b = fireboss.boss(0); fireboss.tongue = old   # 짧은 화면(16:9)에서 불꽃이 속성 글자에 닿지 않게 낮춘다
    a = np.asarray(b, np.float32).copy(); m = a[..., :3]; e = np.clip((m.max(-1, keepdims=True)-m.min(-1, keepdims=True)*.9-70)/90, 0, 1)*np.clip((m[..., :1]-150)/70, 0, 1); eye_ = np.clip((m.min(-1, keepdims=True)-190)/20, 0, 1); q = k*(1-.42*e)*(1-eye_); a[..., :3] = m*(1-q)+np.array(rgb(col))*q
    a = np.concatenate([a[..., :3]*a[..., 3:]/255, a[..., 3:]], -1).astype(np.uint8); z = Image.fromarray(a, "RGBa").resize((w, round(w*b.height/b.width)), Image.LANCZOS).convert("RGBA"); im.paste(z, (round(W-w/2), round(y-z.height)), z); return [(W+s*44/640*w, y-z.height+z.height*474/724) for s in (-1, 1)]
def scene():
    im = lerp3(("#cdb3b6", "#fbe9d4", "#c39c92")); glow(im, W, 740, 760, "#fff4df", .95); R = random.Random(21); FC = "#f8e2cf"
    for i, (col, xs, top, my, mk, bl) in enumerate((("#e0c4bb", (60, 84, 98, 122, 130, 150, 158, 176, 188), 96, 1240, .62, 3), ("#cba79f", (24, 40, 62, 74, 98, 106, 128, 140), 176, 1300, .66, 2))):
        c = cv(40+i); led = {s: wall(c, s, xs, col, top+(0 if s > 0 else 46), R, 52) for s in (1, -1)}
        for s, k, w, h in (((1, 3, 8, 300), (-1, 4, 10, 330)) if i == 0 else ((1, 5, 9, 230),)):   # 벽의 턱에서 넘쳐 벽면을 타고 떨어지는 용암
            x, y = led[s][k]; x = (x-9) if s > 0 else W-x+9; [c.fill([(x-w*m*1.5, y+2, 1), (x+w*m*1.5, y+2, 1), (x+w*m*.62, y+18), (x+w*m*.5, y+h*.5), (x+w*m*.8, y+h, 1), (x-w*m*.8, y+h, 1), (x-w*m*.46, y+h*.5), (x-w*m*.62, y+18)], q) for m, q in ((1.5, "#eab196"), (.9, "#f6bd8c"), (.36, "#ffe6bd"))]
        lay(im, c, None, 0); im = mist(im, my-620, my+620, FC, mk, i*3)
    c = cv(44); [spire(c, x, w, y, "#bd9790", R) for x, w, y in ((92, 74, 560), (420, 84, 520), (26, 60, 470), (492, 60, 600))]; lay(im, c); im = mist(im, 1000, 1960, FC, .74, 7)
    E = beast(im, "#d3aba0", .52, 813, 1597); im = mist(im, 1290, 1960, FC, .84, 5); [glow(im, x, y, 70, "#fff3dc", .4) for x, y in E]
    c = cv(45); Lv = [(-10, 772), (90, 764), (200, 774), (330, 766), (430, 776), (522, 768), (522, 1034, 1), (-10, 1034, 1)]; c.fill(Lv, "#eea276"); c.fill([(x, y+9)+tuple(z) for x, y, *z in Lv], "#f6bb83")     # 협곡 바닥을 흐르는 용암 강
    [c.stroke([(x, y), (x+l/2, y-2), (x+l, y)], h, "#ffe6bd", a=.1, b=.1) for x, y, l, h in ((52, 792, 110, 5), (190, 806, 130, 6), (330, 788, 120, 5), (110, 822, 90, 5), (312, 826, 120, 5))]; [c.fill([(x-w, y, 1), (x-w*.5, y-h, 1), (x+w*.55, y-h*.9, 1), (x+w, y, 1), (x+w*.3, y+h*.7, 1), (x-w*.6, y+h*.6, 1)], "#a87468") for x, y, w, h in ((150, 786, 26, 6), (376, 804, 30, 7), (268, 794, 17, 4), (36, 806, 22, 6), (468, 790, 24, 6))]; lay(im, c)
    B = "#3a2c30"; c = cv(9)
    for x, w, h, s in ((-2, 82, 236, 1), (518, 76, 334, -1)):   # 타 버린 나무 둥치
        c.fill([(x-w*.62, HH, 1), (x-w*.40, HH*.7), (x-w*.34, h+60), (x-w*.30, h+8, 1), (x-w*.12, h+34, 1), (x+w*.02, h-26, 1), (x+w*.14, h+22, 1), (x+w*.30, h-4, 1), (x+w*.34, h+70), (x+w*.42, HH*.7), (x+w*.64, HH, 1)], B)
        [[c.stroke(P, q*m, col, a=.3, b=.15, op=op) for m, col, op in ((2.6, F_[0], .4), (1.3, F_[1], 1), (.55, F_[2], 1))] for P, q in (([(x+s*w*.18, h+150), (x+s*w*.26, h+196), (x+s*w*.12, h+236), (x+s*w*.24, h+290)], 5), ([(x+s*w*.30, h+352), (x+s*w*.16, h+396), (x+s*w*.30, h+440)], 4.6), ([(x+s*w*.12, h+470), (x+s*w*.32, h+520), (x+s*w*.18, h+566)], 5))]
    [c.br(p, a, 1.6, B) for p, a in (([(8, 330), (56, 300), (104, 298), (146, 264)], 19), ([(86, 299), (112, 318), (132, 316)], 7), ([(62, 299), (82, 268), (84, 246)], 7), ([(506, 430), (462, 402), (418, 404), (384, 380)], 17), ([(452, 403), (434, 374), (432, 352)], 7), ([(10, 566), (44, 544), (70, 546)], 13))]
    G0 = [(-20, GY-24), (64, GY-38), (150, GY-12), (256, GY-2), (356, GY-12), (446, GY-40), (532, GY-26), (532, HH+20, 1), (-20, HH+20, 1)]; c.fill(G0, DK); top = curve(G0[:7], step=2)
    for _ in range(80): x, y = top[R.randrange(len(top))]; k = .45 if 180 < x < 336 else 1; h = R.uniform(7, 22)*k; c.br([(x, y+5), (x+R.uniform(-3, 3), y-h*.6), (x+R.uniform(-8, 8), y-h)], 3.6, 1.2, DK)
    for x, y, w, h in ((74, GY-34, 40, 30), (118, GY-20, 26, 17), (438, GY-34, 46, 36), (396, GY-18, 24, 15)): c.fill([(x-w*.5, y+10, 1), (x-w*.44, y-h*.55, 1), (x-w*.1, y-h, 1), (x+w*.34, y-h*.7, 1), (x+w*.5, y+10, 1)], DK)      # 발치의 바위
    [tongue(c, x, y, h, w, l) for x, y, h, w, l in ((82, GY-62, 40, 20, -3), (68, GY-56, 26, 15, -6), (440, GY-68, 46, 23, 4), (456, GY-58, 28, 16, 8), (112, GY-34, 22, 13, 2))]; lay(im, c)
    glow(im, W, GY*2-250, 320, "#ffe2b4", .5); glow(im, 160, GY*2-110, 210, "#ffb060", .28); glow(im, 890, GY*2-120, 230, "#ffb060", .28); scenes.fire(im, [(R.uniform(110, 920), R.uniform(760, 1560), R.uniform(2, 5)) for _ in range(26)], "#ff9a4a"); return im.convert("RGB")
IT = {**{f"ground_ember_{v}": (lambda v=v: ground(v)) for v in range(1, 5)}, "path_ember": lambda: path().image(1), "scene_ember": scene}
def job(n): IT[n]().save(f"{OUT}/{n}.png")
if __name__ == "__main__":
    import time; from multiprocessing import Pool; t = time.time()
    with Pool(6) as p: p.map(job, [n for n in IT if len(sys.argv) < 2 or any(a in n for a in sys.argv[1:])], chunksize=1)
    print(round(time.time()-t, 1))
