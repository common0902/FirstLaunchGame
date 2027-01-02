"""챕터별 시간대: 새벽·노을·달밤·그믐. 로비 풍경 네 곳을 같은 붓으로 다시 그리되 하늘·안개·나무의 색을 시간대에 맞추고, 안개 속에는 그 챕터의 보스를 세운다.
바닥과 길은 그림을 새로 만들지 않고 게임 안에서 같은 식(어두운 색–밝은 색)으로 물들인다"""
import sys, os; sys.path.insert(0, "C:/AI/p3d")
import importlib.util
_s = importlib.util.spec_from_file_location("scenes", "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog/scenes.py"); scenes = importlib.util.module_from_spec(_s); sys.modules["scenes"] = scenes; _s.loader.exec_module(scenes)
import beasts; from beasts import *
import ember
OUT = "C:/AI/out/times"; os.makedirs(OUT, exist_ok=True); W, HH, GY = scenes.W, scenes.HH, scenes.GY
# 하늘 위·가운데·아래 / 물들일 어두운 색·밝은 색·세기 / 안개 / 바닥용(어두운 색, 밝은 색, 세기)
T = {"dawn": dict(sky=("#b3a9cf", "#ffe3d3", "#b9a6bd"), ramp=("#39405c", "#fff0e6", .58), fog="#fbe4dc", ground=("#4a4f78", "#ffeae2", .50), boss="owl"),
     "dusk": dict(sky=("#c9647a", "#ffcf86", "#b8625a"), ramp=("#40262f", "#ffdc9c", .66), fog="#ffcf92", ground=("#5b2f3c", "#ffd9a2", .56), boss="tortoise"),
     "moon": dict(sky=("#54719f", "#bcd6ee", "#5f7ea8"), ramp=("#1e2b4a", "#d6eafc", .70), fog="#b4cfe8", ground=("#1f3157", "#cfe4f8", .66), boss="toad"),
     "dark": dict(sky=("#4d4479", "#c3a9d8", "#6b5a95"), ramp=("#241f40", "#ecd9f6", .72), fog="#b9a2d2", ground=("#2c2450", "#e2d0f2", .68), boss="elder")}
LUM = np.array([.30, .59, .11], np.float32)
def tone(a, t):                                           # a: 0~1 RGB. 밝기로 두 색 사이를 고르고, 원래 색을 조금 남긴다. 불빛처럼 진하고 따뜻한 색은 덜 물든다
    d, l, k = t; L = (a*LUM).sum(-1, keepdims=True); hot = np.clip((a[..., :1]-a[..., 2:3]-.38)/.3, 0, 1)*np.clip((a[..., :1]-.72)/.15, 0, 1); k = k*(1-.75*hot); d, l = (np.array(rgb(q), np.float32)/255 for q in (d, l)); return a*(1-k)+(d+(l-d)*L)*k
def tint(col, t): return "#%02x%02x%02x" % tuple(int(v*255+.5) for v in tone((np.array(rgb(col), np.float32)/255)[None], t)[0].clip(0, 1))
NAME = lambda x, y: 96 < x < 416 and 262 < y < 362             # 스테이지 이름이 놓이는 자리에는 별을 두지 않는다
def sky(kind, im):
    R = random.Random(77); c = Fog(W, HH, seed=77, ss=2, wob=.3)
    if kind == "dawn":                                    # 지평선 가까이 낮게 뜨는 해와 긴 구름
        scenes_glow(im, W, 1180, 820, "#fff1dc", .9); c.fill(ell(256, 560, 78, n=120), "#fff6e4")
        for x, y, l, h in ((90, 214, 210, 11), (210, 232, 170, 9), (330, 168, 230, 11), (420, 188, 150, 8), (40, 330, 180, 9), (380, 352, 190, 10), (190, 404, 160, 7)): c.fill([(x-l*.5, y, 1), (x-l*.2, y-h), (x+l*.18, y-h*.8), (x+l*.5, y, 1), (x+l*.1, y+h*.5), (x-l*.25, y+h*.45)], "#fbd9d6", .75)
    if kind == "dusk":
        scenes_glow(im, W, 900, 900, "#ffe2a0", .85); c.fill(ell(256, 452, 122, n=160), "#ffe7ae"); c.fill(ell(256, 452, 108, n=160), "#fff3cf")
        for x, y, l, h in ((110, 190, 260, 14), (350, 150, 240, 12), (420, 262, 200, 12), (70, 302, 190, 11), (300, 386, 250, 9), (190, 486, 260, 9), (360, 520, 230, 8)): c.fill([(x-l*.5, y, 1), (x-l*.2, y-h), (x+l*.18, y-h*.8), (x+l*.5, y, 1), (x+l*.1, y+h*.5), (x-l*.25, y+h*.45)], "#e88a72", .62)
    if kind == "moon":
        scenes_glow(im, W, 930, 780, "#eaf5ff", .8); [c.fill(ell(R.uniform(10, 502), R.uniform(10, 560), R.uniform(.9, 2.4), n=10), "#f4fbff", R.uniform(.5, .95), wob=0) for _ in range(110)]
        c.fill(ell(256, 474, 116, n=180), "#eef6fb"); [c.fill(ell(256+x, 474+y, r, r*.86, n=60), "#d3e3ef", .8) for x, y, r in ((-40, -34, 26), (30, 22, 34), (44, -48, 15), (-52, 40, 17), (-6, 70, 12), (74, -6, 10))]
    if kind == "dark":                                    # 그믐달과 별무리
        scenes_glow(im, W, 760, 760, "#f2e2fb", .6)
        for k in range(420): u = R.random(); x = -30+u*570; y = 470-u*400+R.gauss(0, 38); s = ell(x, y, R.uniform(.7, 2.0), n=8); q = R.choice(("#fff6ff", "#e9d4ff", "#ffe9d2")); o = R.uniform(.35, .9); NAME(x, y) or c.fill(s, q, o, wob=0)
        [NAME(x, y) or c.fill(ell(x, y, s, n=10), "#fbf4ff", o, wob=0) for x, y, s, o in [(R.uniform(10, 502), R.uniform(10, 620), R.uniform(.9, 2.2), R.uniform(.5, .95)) for _ in range(90)]]
        for x, y, r in ((446, 372, 7), (70, 430, 6)): c.fill([(x, y-r*1.9, 1), (x+r*.36, y-r*.36), (x+r*1.9, y, 1), (x+r*.36, y+r*.36), (x, y+r*1.9, 1), (x-r*.36, y+r*.36), (x-r*1.9, y, 1), (x-r*.36, y-r*.36)], "#fffaf0", wob=0)
        z = np.linspace(math.radians(-70), math.radians(150), 50); o = [(252+math.cos(q)*60, 418+math.sin(q)*60) for q in z]; i = [(236+math.cos(q)*50, 404+math.sin(q)*50) for q in np.linspace(math.radians(150), math.radians(-70), 50)]; c.fill([(*o[0], 1)]+o[1:-1]+[(*o[-1], 1)]+i[1:-1], "#fff3da", wob=0)
    q = c.image(2); im.paste(q, (0, 0), q); return im
scenes_glow = scenes.glow
EY_ = {"owl": ((-74, 274), 52), "tortoise": ((-44, 386), 29), "toad": ((-130, 246), 46), "elder": ((-58, 412), 33)}
WIDE = {"owl": 900, "tortoise": 880, "toad": 900, "elder": 900}; FOOT = {"owl": lambda y: min(y, 1748)+30, "tortoise": lambda y: 1718, "toad": lambda y: min(y, 1748)+40, "elder": lambda y: 1690}   # 눈이 주인공의 불꽃 위로 보이게 세운다
def with_boss(name, el, t, seen):
    fn = BOSS[name][0]; beasts.NECK = 120; b = fn(el, 0); beasts.NECK = 0; (ex, ey), er = EY_[name]; ey += 22
    def beast(im, col, k, w, y, x=None):
        w = WIDE[name]; y = FOOT[name](y); seen[0] = 1; k = max(.40, k-.04); a = np.asarray(b, np.float32).copy(); h, n = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:n]/1.5; e = np.zeros((h, n), bool)
        for s in (-1, 1): e |= (((xx-(320-s*ex))/er)**2+((yy-ey)/er)**2 < 1)
        e = (e & (a[..., :3].min(-1) > 150))[..., None]; m = a[..., :3]; q = k*(1-.5*np.clip((m.max(-1, keepdims=True)-m.min(-1, keepdims=True)-60)/80, 0, 1)); m2 = tone(m/255, (t["ramp"][0], t["ramp"][1], t["ramp"][2]*.45))*255; a[..., :3] = np.where(e, m, m2*(1-q)+np.array(rgb(tint(col, t["ramp"])))*q)
        a = np.concatenate([a[..., :3]*a[..., 3:]/255, a[..., 3:]], -1).astype(np.uint8); z = Image.fromarray(a, "RGBa").resize((w, round(w*b.height/b.width)), Image.LANCZOS).convert("RGBA"); x = x or W; im.paste(z, (round(x-w/2), round(y-z.height)), z); return [(x-s*ex/640*w, y-z.height+z.height*ey/724) for s in (-1, 1)]
    return beast
def scene(mp, kind):
    """원래 풍경 함수를 그대로 부르되, 색을 쓰는 붓들만 시간대의 색으로 바꿔 끼운다"""
    t = T[kind]; r = t["ramp"]; G = [scenes, ember]; keep = [{k: getattr(g, k) for k in ("lerp3", "glow", "mist", "lay", "beast")} for g in G]; o = keep[0]; n = [0]; el = {"forest": "grass", "swamp": "water", "frost": "frost", "ember": "fire"}[mp]
    fogc = "#%02x%02x%02x" % tuple(int(.72*a+.28*b_) for a, b_ in zip(rgb(t["fog"]), rgb({"forest": "#cfe6d0", "swamp": "#f2dcb4", "frost": "#dfeef8", "ember": "#f4c8b4"}[mp])))
    seen = [0]; grad = np.asarray(o["lerp3"](t["sky"]), np.float32)/255; dk = np.array(rgb(r[0]), np.float32)/255      # 먼 나무와 벽은 그 높이의 하늘색보다 조금 어둡게. 밤하늘보다 밝은 나무가 생기지 않는다
    def lerp3(cols): return sky(kind, o["lerp3"](t["sky"]))
    def glow(im, x, y, rr, col, k):
        n[0] += 1
        if n[0] == 1: return                              # 원래 해의 빛 번짐은 하늘에서 새로 그렸다
        o["glow"](im, x, y, rr, col if y > 1100 and rr < 260 else tint(col, (r[0], r[1], r[2]*.6)), k*(.8 if rr > 260 else 1))
    def mist(im, y0, y1, col, k, seed=0): return o["mist"](im, y0, y1, fogc, k, seed)
    def lay(im, c, col=None, blur=0):
        if mp == "swamp" and not hasattr(lay, "sun"): lay.sun = 1; return      # 늪 그림에 이미 있던 해는 뺀다
        if col:
            d = float(np.clip((.97-(np.array(rgb(col))/255*LUM).sum())*1.15, .12, .8)); m = c.image(2).getchannel("A"); m = m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
            im.paste(Image.fromarray(((grad*(1-d)+dk*d)*255).clip(0, 255).astype(np.uint8)), (0, 0), m); return
        q = np.asarray(c.image(2), np.float32)/255; q = np.concatenate([tone(q[..., :3], (r[0], r[1], r[2]*.62)), q[..., 3:]], -1)
        if mp == "ember" and not seen[0]:
            a = q[..., :3]; raw = np.asarray(c.image(2), np.float32)[..., :3]/255; hot = np.clip((raw[..., :1]-raw[..., 2:3]-.2)/.12, 0, 1); d = np.clip((.95-(raw*LUM).sum(-1, keepdims=True))*1.1, .1, .6); q[..., :3] = a*(.28+.72*hot)+(grad*(1-d)+dk*d)*.72*(1-hot)
        z = Image.fromarray((q*255+.5).clip(0, 255).astype(np.uint8), "RGBA"); im.paste(z, (0, 0), z)
    try:
        for g in G: g.lerp3, g.glow, g.mist, g.lay, g.beast = lerp3, glow, mist, lay, with_boss(t["boss"], el, t, seen)
        im = (ember.scene if mp == "ember" else getattr(scenes, mp))().convert("RGB")
    finally:
        for g, k in zip(G, keep): [setattr(g, a, b) for a, b in k.items()]
    return ground_ink(im)
def ground_ink(im):                                       # 맨 아래 땅은 로비의 메뉴 막대와 같은 색으로 이어진다
    a = np.asarray(im, np.float32); h = a.shape[0]; t = np.clip((np.arange(h)-1690)/150, 0, 1); t = (t*t*(3-2*t))[:, None, None]; return Image.fromarray((a*(1-t)+np.array(rgb(DK))*t+.5).astype(np.uint8))
MAPS = ("forest", "swamp", "frost", "ember"); IT = [(m, k) for k in T for m in MAPS]
def job(a): scene(*a).save(f"{OUT}/scene_{a[0]}_{a[1]}.png")
if __name__ == "__main__":
    import time; from multiprocessing import Pool; t0 = time.time(); N = [i for i in IT if len(sys.argv) < 2 or any(q in i for q in sys.argv[1:])]
    with Pool(6) as p: p.map(job, N, chunksize=1)
    S = Image.new("RGB", (4*300+4*150, 4*600)); A = "C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/Stage/"
    for j, k in enumerate(T):
        for i, m in enumerate(MAPS):
            f = f"{OUT}/scene_{m}_{k}.png"; os.path.exists(f) and S.paste(Image.open(f).resize((300, 600), Image.LANCZOS), (i*300, j*600))
            for v, (n, h) in enumerate(((f"ground_{m}_1", 150), (f"path_{m}", 300))):
                g = np.asarray(Image.open(A+n+".png").convert("RGBA").resize((150, h), Image.LANCZOS), np.float32)/255; g = (tone(g[..., :3], T[k]["ground"])*255).clip(0, 255).astype(np.uint8); S.paste(Image.fromarray(g), (1200+i*150, j*600+v*170))
    S.save(f"{OUT}/_sheet.png"); print(len(N), round(time.time()-t0, 1))
