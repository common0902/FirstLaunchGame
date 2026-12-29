"""바닥 타일, 바닥 장식, 로비 풍경"""
from kit import *
import math, random, fx, chars
def blob(cx, cy, rx, ry, seed, n=9, j=.22):
    R = random.Random(seed); pts = []
    for i in range(n):
        a = 2*math.pi*i/n; k = 1 - j*R.random(); pts.append((cx+rx*k*math.cos(a), cy+ry*k*math.sin(a)))
    d = ""; m = [((pts[i][0]+pts[(i+1) % n][0])/2, (pts[i][1]+pts[(i+1) % n][1])/2) for i in range(n)]
    d = f"M{m[-1][0]:.0f},{m[-1][1]:.0f}"
    for i in range(n): d += f"Q{pts[i][0]:.0f},{pts[i][1]:.0f} {m[i][0]:.0f},{m[i][1]:.0f}"
    return d + "Z"
def wrap(svg, x, y, r):
    s = ""
    for dx in (-1024, 0, 1024):
        for dy in (-1024, 0, 1024):
            if -r < x+dx < 1024+r and -r < y+dy < 1024+r: s += f'<g transform="translate({x+dx:.0f},{y+dy:.0f})">{svg}</g>'
    return s
# ---- 바닥
PAL = {"forest": dict(base="#79bd5c", hi="#88ca68", lo="#69ab50", line="#579743", dot="#fff2b0", dot2="#ffb7cf"),
       "swamp": dict(base="#a3a04f", hi="#b4b05e", lo="#8f8c45", line="#747137", dot="#ffe3a0", dot2="#f08a5a"),
       "frost": dict(base="#abc8ea", hi="#c0d9f4", lo="#97b7de", line="#7d9fcb", dot="#ffffff", dot2="#ffffff")}
def tuft(c, k=1, n=3):
    s = ""
    for i in range(n): x = (i-(n-1)/2)*11*k; s += f"M{x:.0f},0Q{x+(-3+3*i)*k:.0f},{-10*k:.0f} {x+(-8+8*i)*k:.0f},{-(17+(5 if i==1 else 0))*k:.0f}"
    return L(s, c, 5*k)
def pebble(c1, c2, r): return P(blob(0, 0, r, r*.72, int(r*7), 7), c2) + P(blob(-r*.12, -r*.16, r*.78, r*.5, int(r*7), 7), c1)
def ground(kind, v):
    p = PAL[kind]; R = random.Random(f"{kind}{v}"); E = random.Random(f"{kind}edge"); s = P("M0,0H1024V1024H0Z", p["base"])
    put = []
    def free(x, y, r):
        if any((x-a)**2+(y-b)**2 < (r+c)**2 for a, b, c in put): return False
        put.append((x, y, r)); return True
    for i in range(9):
        for _ in range(60):
            a, b = 80+R.random()*95, 46+R.random()*50; x, y = R.uniform(a+8, 1016-a), R.uniform(b+8, 1016-b)
            if free(x, y, (a+b)*.5+10): s += P(blob(x, y, a, b, R.random(), 8, .3), p["hi"] if i % 2 else p["lo"]); break
    if kind == "swamp":
        for i in range(2):
            x, y = R.uniform(260, 760), R.uniform(240, 780); a, b = 110+R.random()*50, 58+R.random()*24; q = R.random()
            s += P(blob(x, y, a+14, b+12, q), "#7f7a40") + P(blob(x, y+4, a, b, q), "#4f8f86") + P(blob(x-10, y+10, a*.78, b*.66, q), "#62a699") + L(f"M{x-a*.4:.0f},{y-6:.0f}h{a*.42:.0f}M{x+a*.02:.0f},{y+18:.0f}h{a*.3:.0f}", "#9ed4c4", 5)
    if kind == "frost":
        for i in range(2):
            x, y = R.uniform(240, 780), R.uniform(240, 780); s += L(f"M{x-70:.0f},{y-20:.0f}l44,16l20,34l40,-6M{x-6:.0f},{y+30:.0f}l-12,36M{x-26:.0f},{y-4:.0f}l34,-30", p["line"], 5, op=.7)
    put = []
    for i in range(20):
        for _ in range(20):
            x, y = R.uniform(40, 984), R.uniform(50, 984)
            if free(x, y, 70): break
        q = R.random(); g = f'<g transform="translate({x:.0f},{y:.0f})">'
        if q < .58: s += g + (tuft(p["line"], .8+R.random()*.35) if kind != "frost" or q < .25 else P(ell(0, 0, 26, 8), p["hi"]) + P(ell(-3, -4, 20, 6), "#e2f0fc")) + "</g>"
        elif q < .78: s += g + "".join(P(ell(a, b, 4.5), p["dot"] if q < .7 else p["dot2"]) for a, b in ((-10, 2), (6, -7), (13, 7))) + "</g>"
        else: s += g + pebble(p["hi"] if kind != "frost" else "#dcebfa", p["line"], 10+R.random()*9) + "</g>"
    return s
# ---- 장식: 굵은 외곽선. 캐릭터보다 눈에 덜 띄도록 외곽선을 한 톤 부드럽게 쓴다
PI = "#3a2a4a"
def sh(cx, cy, rx, ry): return P(ell(cx, cy, rx, ry), "#1c1030", .22)
def fig(): return Fig(outer=6, inner=5, ink=PI)
def prop_stump():
    f = fig(); f.add("M36,48C40,84 32,112 16,130C40,128 52,140 66,134C82,144 98,144 112,134C126,140 140,128 160,130C146,112 138,84 142,48Z", "#a5673f", "#7d4630", (12, 0), L("M66,80V112M104,72V100", "#7d4630", 6)); f.add(ell(89, 44, 54, 24), "#ffd9a0", "#e0b07c", (0, -4), L(ell(89, 44, 34, 14), "#d09a62", 5) + L(ell(89, 44, 14, 5), "#d09a62", 5)); f.add("M116,64C134,52 156,62 150,78C140,90 118,84 116,64Z", "#8ad04e", "#5ba844", (4, 5)); return sh(88, 132, 78, 14) + f.svg()
def prop_stones():
    f = fig(); f.add("M44,112C30,84 46,44 80,28C104,18 136,30 144,60C150,84 146,104 138,114Z", "#c5c0d0", "#8f8aa8", (16, 8), P("M66,52C76,38 92,34 106,38C94,46 80,56 70,72Z", "#e6e2ee") + P("M36,120C50,92 74,98 90,108L96,124H36Z", "#8ad04e")); f.add("M126,116C122,92 140,74 164,76C188,80 196,102 188,118Z", "#c5c0d0", "#8f8aa8", (12, 6), P(ell(154, 90, 12, 6), "#e6e2ee")); return sh(114, 114, 92, 14) + f.svg()
def shroomi(f, x, y, k, c1="#ff6a4e", c2="#cc3a3e"):
    t = f"translate({x},{y}) scale({k})"; f.add("M-13,0C-10,-18 -10,-26 -12,-36H12C10,-26 10,-18 13,0C8,6 -8,6 -13,0Z", "#fff0d6", "#dcc0a0", (7, 0), tf=t); f.add("M-40,-32C-40,-66 -18,-78 0,-78C18,-78 40,-66 40,-32C24,-24 -24,-24 -40,-32Z", c1, c2, (7, 9), "".join(P(ell(a, b, r, r*.8), "#fff0d6") for a, b, r in ((-16, -56, 9), (12, -62, 7), (22, -42, 7), (-6, -38, 6))), tf=t)
def prop_shroom():
    f = fig(); shroomi(f, 42, 106, .74); shroomi(f, 128, 106, .66); shroomi(f, 86, 108, 1.22); return sh(86, 106, 70, 12) + f.svg()
def flower(f, x, y, c, c2, k=1):
    f.raw(L(f"M{x},{y}Q{x+4},{y+30*k:.0f} {x},{150}", PI, 12) + L(f"M{x},{y}Q{x+4},{y+30*k:.0f} {x},{150}", "#5ba844", 5)); 
    for i in range(5): a = math.radians(i*72-90); f.add(ell(x+15*k*math.cos(a), y+15*k*math.sin(a), 13*k), c, c2, (3, 4), line=3)
    f.add(ell(x, y, 9*k), "#ffd84a", None, line=4)
def grassclump(f, x, y, w, h, c="#6cb84a", c2="#4a9440"):
    d = f"M{x-w},{y}"; n = 5
    for i in range(n):
        a = x-w+2*w*i/n; b = x-w+2*w*(i+1)/n; m = (a+b)/2; hh = h*(1-.45*abs(i-(n-1)/2)/((n-1)/2)); d += f"Q{m-6:.0f},{y-hh*.4:.0f} {m+(i-2)*9:.0f},{y-hh:.0f}Q{m+8:.0f},{y-hh*.4:.0f} {b:.0f},{y}"
    f.add(d + "Z", c, c2, (5, 3), line=2.5)
def prop_flowers():
    f = fig(); flower(f, 62, 66, "#b98cff", "#8a5ae0"); flower(f, 150, 74, "#fff6e0", "#e6d3b4"); flower(f, 106, 46, "#ff9ac4", "#e0609a", 1.15); grassclump(f, 104, 158, 66, 54); return sh(104, 158, 78, 12) + f.svg()
def prop_tuft():
    f = fig(); grassclump(f, 108, 160, 74, 120, "#8ad04e", "#5ba844"); return sh(108, 160, 84, 13) + f.svg()
def prop_frosttuft():
    f = fig(); grassclump(f, 112, 172, 70, 118, "#cfeaf5", "#8fb9dc"); f.add("M30,176C40,154 74,152 96,162C120,148 170,150 196,178C160,190 60,190 30,176Z", "#ffffff", "#c4dcf4", (0, 9)); return sh(112, 180, 90, 13) + f.svg()
def prop_reeds():
    f = fig()
    for x, y, t in ((90, 70, -8), (144, 34, 0), (196, 78, 8)):
        f.raw(L(f"M{x},{y}Q{x-t},150 {144+(x-144)*.5:.0f},236", PI, 13) + L(f"M{x},{y}Q{x-t},150 {144+(x-144)*.5:.0f},236", "#7a9a3e", 6)); f.add(rrect(x-12, y-8, 24, 62, 12), "#b8713f", "#7d4630", (6, 4), tf=f"rotate({t} {x} {y})")
    grassclump(f, 144, 242, 88, 110, "#9ab24c", "#6f8a3c"); return sh(144, 242, 104, 14) + f.svg()
def prop_deadbranch():
    f = fig(); f.add("M20,128C70,120 110,112 150,96C146,70 128,52 112,40L126,30C146,44 160,58 168,78C186,64 196,44 198,20L214,22C214,52 206,74 190,92C214,96 240,92 264,80L270,94C240,112 208,116 178,116C130,132 70,146 22,146Z", "#9a7a68", "#6c5052", (5, 9)); f.add("M60,128C64,108 92,104 100,120C96,136 66,142 60,128Z", "#b7c24e", "#84903c", (4, 5)); return sh(140, 142, 112, 13) + f.svg()
def prop_snowrock():
    f = fig(); f.add("M30,152C20,110 44,60 92,46C128,38 158,62 164,100C168,128 166,146 158,158Z", "#9aa8d0", "#6c78ac", (18, 8), L("M96,104L84,124L100,140", "#6c78ac", 6)); f.add("M144,160C140,130 160,110 186,112C210,116 220,140 212,160Z", "#9aa8d0", "#6c78ac", (12, 5)); f.add("M30,112C30,70 62,40 98,42C136,44 160,72 164,104C152,114 146,98 134,102C126,118 112,112 106,100C94,96 90,116 76,114C64,104 48,122 30,112Z", "#ffffff", "#c4dcf4", (0, 9)); f.add("M144,140C146,118 166,108 184,112C206,116 214,132 214,144C200,150 196,136 184,140C172,148 156,146 144,140Z", "#ffffff", "#c4dcf4", (0, 6)); return sh(122, 160, 104, 15) + f.svg()
def prop_bush():
    f = fig(); f.add("M26,128C4,120 8,88 34,86C34,56 70,44 88,60C104,36 148,40 154,68C184,62 204,92 188,112C190,128 176,134 164,132Z", "#58b84c", "#2f8a4a", (12, 14), P("M52,86C60,68 80,66 90,78C100,60 126,58 136,74C112,74 104,90 98,100C82,88 66,90 52,86Z", "#94dc58")); 
    for x, y in ((66, 106), (118, 92), (156, 106)): f.add(ell(x, y, 9), "#ff5a5a", "#c9302c", (3, 3), line=4, back=False)
    return sh(108, 130, 94, 14) + f.svg()
def prop_crystal():
    f = fig()
    for p, c in (([(44, 70), (66, 92), (70, 146), (36, 146), (26, 100)], 50), ([(152, 58), (172, 92), (162, 146), (126, 146), (130, 84)], 146)): f.add(poly(*p), "#8fe0ff", "#4aa8e8", (10, 0))
    f.add(poly((100, 14), (130, 54), (124, 148), (72, 148), (68, 54)), "#b4ecff", None, (0, 0), P(poly((100, 14), (130, 54), (124, 148), (98, 148), (106, 62)), "#5cb8f0") + P(poly((100, 14), (106, 62), (68, 54)), "#f0fcff")); f.add("M18,150C34,134 60,138 78,142C104,132 150,134 182,150C150,162 50,162 18,150Z", "#ffffff", "#c4dcf4", (0, 7)); return sh(100, 152, 88, 12) + f.svg()

# ---- 로비 풍경 1024x2048. 멀수록 외곽선을 없애고 색을 옅게 한다
W, H = 1024, 2048
def cloud(x, y, k, c="#fff", c2=None, op=1):
    d = "M0,60C-36,60 -36,14 0,16C4,-26 66,-34 84,-2C116,-22 160,4 150,34C178,40 174,60 150,60Z"
    return f'<g transform="translate({x},{y}) scale({k})" opacity="{op}">' + P(d, c2 or c) + (P(d, c, None, "translate(-4,-9) scale(.98,.9)") if c2 else "") + "</g>"
def rtree(x, y, k, c1, c2, c3, tr="#8a5a4a", tr2="#6b4040", ink=None, w=10):
    f = Fig(outer=w if ink else 0, inner=w*.6 if ink else 0, ink=ink or INK)
    f.add("M-22,0C-14,-60 -16,-110 -18,-160H18C16,-110 14,-60 24,0Z", tr, tr2, (12, 0))
    f.add("M-60,-120C-116,-112 -142,-164 -112,-200C-150,-250 -104,-306 -56,-296C-36,-352 48,-350 62,-296C112,-306 148,-250 112,-200C142,-160 112,-110 60,-120C30,-100 -30,-100 -60,-120Z", c1, c2, (20, 26), P("M-84,-232C-76,-270 -44,-276 -28,-262C-12,-300 30,-300 46,-272C10,-272 -6,-248 -14,-226C-36,-244 -62,-232 -84,-232Z", c3))
    return f'<g transform="translate({x},{y}) scale({k})">{f.svg()}</g>'
def pine(x, y, k, c1, c2, snow=None, ink=None, w=10):
    f = Fig(outer=w if ink else 0, inner=w*.6 if ink else 0, ink=ink or INK); f.add("M-16,0V-60H16V0Z", "#8a5a4a", "#6b4040", (8, 0))
    for yy, ww, hh in ((-40, 104, 120), (-120, 84, 110), (-192, 62, 108)):
        f.add(f"M{-ww},{yy}Q0,{yy+20} {ww},{yy}Q{ww*.4},{yy-hh*.5} 0,{yy-hh}Q{-ww*.4},{yy-hh*.5} {-ww},{yy}Z", c1, c2, (16, 8), P(f"M{-ww*.62},{yy-hh*.42}Q{-ww*.3},{yy-hh*.3} {-ww*.18},{yy-hh*.42}Q0,{yy-hh*.2} {ww*.2},{yy-hh*.42}Q{ww*.4},{yy-hh*.3} {ww*.66},{yy-hh*.42}L0,{yy-hh-14}Z", snow) if snow else "")
    return f'<g transform="translate({x},{y}) scale({k})">{f.svg()}</g>'
def hills(y, amp, n, c, seed, base=H):
    R = random.Random(seed); d = f"M-40,{y}"; st = (W+80)/n
    for i in range(n): d += f"Q{-40+st*(i+.5):.0f},{y-amp*(.6+R.random()):.0f} {-40+st*(i+1):.0f},{y+R.uniform(-20,20):.0f}"
    return P(d + f"V{base}H-40Z", c)
def bush(x, y, k, c1, c2, c3, ink=INK, w=10):
    f = Fig(outer=w, inner=w*.6, ink=ink); f.add("M-170,40C-216,20 -206,-50 -150,-50C-150,-110 -80,-126 -48,-90C-18,-146 70,-140 84,-80C140,-100 190,-50 168,-6C206,10 200,50 170,60H-170Z", c1, c2, (18, 24), P("M-118,-52C-104,-90 -66,-88 -50,-62C-26,-106 34,-104 52,-66C16,-66 -2,-42 -14,-16C-44,-46 -84,-42 -118,-52Z", c3)); return f'<g transform="translate({x},{y}) scale({k})">{f.svg()}</g>'
def put(svg, x, y, k, flip=False, rot=0): return f'<g transform="translate({x},{y}) scale({-k if flip else k},{k}) rotate({rot})">{svg}</g>'
def grad(stops, x=False):
    g = uid(); return f'<linearGradient id="{g}" x1="0" y1="0" x2="{1 if x else 0}" y2="{0 if x else 1}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>", f"url(#{g})"
def plateau(c1, c2, side, side2, y=1370):
    f = Fig(outer=11, inner=0)
    f.add(f"M-60,{y+30}C80,{y-26} 300,{y-44} 512,{y-44}C724,{y-44} 944,{y-26} 1090,{y+30}V2100H-60Z", side, side2, (0, 0))
    s = f.svg(); top = f"M-60,{y+30}C80,{y-26} 300,{y-44} 512,{y-44}C724,{y-44} 944,{y-26} 1090,{y+30}V{y+150}"
    n = 12; x = 1090
    for i in range(n): x2 = 1090-1150*(i+1)/n; top += f"Q{(x+x2)/2:.0f},{y+150+(64 if i%2 else 34)} {x2:.0f},{y+150-(0 if i%3 else 14)}"; x = x2
    return s + P(top + "Z", c1) + L(top + "Z", INK, 9)
def scene_forest():
    g, u = grad(((0, "#3fb4f0", 1), (.45, "#a8e6f8", 1), (.62, "#fff3c4", 1)))
    s = g + P(f"M0,0H{W}V{H}H0Z", u) + P(ell(512, 1010, 300), "#fffbe0", .4) + P(ell(512, 1010, 190), "#fffbe0", .6)
    s += cloud(70, 560, 1.7, "#ffffff", "#d3f1fb") + cloud(700, 700, 1.5, "#ffffff", "#d3f1fb") + cloud(610, 190, 1.2, "#ffffff", "#d3f1fb", .8) + cloud(-60, 250, 1.3, "#fff", "#d3f1fb", .8)
    s += hills(1120, 130, 4, "#a6dcb8", 3) + hills(1180, 90, 5, "#83cb98", 5)
    for x, k in ((60, .9), (210, .7), (360, .62), (640, .6), (790, .74), (950, .95)): s += rtree(x, 1230, k, "#5fb884", "#4aa274", "#7fd098", "#6b8a78", "#5a7a6c")
    s += hills(1250, 40, 6, "#6abf6a", 9)
    s += plateau("#8fd45a", None, "#b87a4c", "#8a5238")
    # 오솔길
    s += P("M430,1326C470,1322 560,1322 600,1326C640,1390 690,1440 760,1520H270C340,1440 396,1390 430,1326Z", "#f2d79a") + P("M300,1486H728L760,1524H270Z", "#dcb878")
    for x, y in ((180, 1390), (250, 1450), (860, 1400), (790, 1460), (120, 1470), (930, 1480)): s += f'<g transform="translate({x},{y})">{tuft("#62ad48", 1.5)}</g>'
    s += rtree(20, 1430, 1.75, "#3fa65a", "#26804e", "#6cc85a", "#a5673f", "#7d4630", INK, 7) + rtree(1010, 1450, 1.9, "#3fa65a", "#26804e", "#6cc85a", "#a5673f", "#7d4630", INK, 6)
    s += put(prop_flowers(), 120, 1300, 1.05) + put(prop_shroom(), 762, 1330, 1.1) + put(prop_stones(), 640, 1250, .7)
    s += put(chars.slime(), 236, 1184, .66) + put(chars.slime(), 800, 1200, .46, True)
    for x, y, r in ((300, 1600, 34), (560, 1680, 26), (760, 1580, 40), (420, 1780, 30), (660, 1820, 34), (180, 1720, 24), (880, 1740, 26)): s += P(blob(x, y, r, r*.7, x, 7), "#a06642") + P(blob(x-4, y-5, r*.7, r*.42, x, 7), "#cf9465")
    s += bush(90, 1960, 1.6, "#2f8f55", "#1c6a4a", "#56b85c") + bush(960, 1980, 1.7, "#2f8f55", "#1c6a4a", "#56b85c")
    return s
def scene_swamp():
    g, u = grad(((0, "#5a2f7e", 1), (.3, "#c44a78", 1), (.52, "#ff9a5a", 1), (.64, "#ffd87e", 1)))
    s = g + P(f"M0,0H{W}V{H}H0Z", u) + P(ell(512, 1040, 330), "#ffe79a", .28) + P(ell(512, 1040, 220), "#fff0b0", .9)
    for y, w in ((1000, 330), (1060, 420), (1110, 380)): s += P(rrect(512-w/2, y, w, 13, 6), "#ffb066", .8)
    s += cloud(40, 640, 1.8, "#ff9f8a", "#e0708a", .9) + cloud(690, 540, 1.6, "#ff9f8a", "#e0708a", .9) + cloud(560, 250, 1.3, "#a8508c", "#8a3f80", .8)
    s += hills(1140, 90, 4, "#c4607a", 12) + hills(1190, 70, 5, "#93466e", 15)
    def dead(x, y, k, c, ink=None):
        f = Fig(outer=9 if ink else 0, inner=5 if ink else 0); f.add("M-30,0C-10,-90 -22,-190 -66,-262C-92,-300 -130,-312 -160,-306C-122,-330 -80,-318 -52,-280C-46,-330 -64,-372 -92,-398C-46,-384 -22,-340 -14,-286C0,-350 34,-400 88,-420C48,-380 32,-330 30,-280C58,-312 100,-326 142,-314C94,-300 58,-262 40,-214C28,-150 34,-70 52,0Z", c[0], c[1], (12, 0)); return f'<g transform="translate({x},{y}) scale({k})">{f.svg()}</g>'
    for x, k in ((130, .8), (330, .5), (720, .56), (900, .84)): s += dead(x, 1236, k, ("#6d3560", "#5b2a54"))
    g2, u2 = grad(((0, "#ff9f6a", 1), (.5, "#8a5a86", 1), (1, "#3b5a7e", 1))); s += g2 + P(f"M0,1226H{W}V2048H0Z", u2)
    for x, y, w in ((400, 1250, 220), (250, 1290, 140), (640, 1284, 170), (120, 1330, 110), (800, 1340, 130)): s += P(rrect(x, y, w, 9, 4), "#ffd89a", .8)
    f = Fig(outer=11, inner=7); f.add("M150,1410C170,1340 340,1316 512,1316C684,1316 860,1340 876,1410C880,1470 700,1500 512,1500C324,1500 146,1470 150,1410Z", "#a5a24e", "#6e6a3c", (0, 34)); s += f.svg()
    for x, y in ((280, 1390), (740, 1396), (650, 1440), (360, 1450)): s += f'<g transform="translate({x},{y})">{tuft("#7f7c3c", 1.5)}</g>'
    def pad(x, y, k): f = Fig(outer=9, inner=5); f.add("M0,0L90,-16C84,26 40,44 0,44C-56,44 -92,24 -92,0C-92,-26 -50,-44 0,-44C30,-44 56,-38 72,-28Z", "#7cae54", "#4f8448", (0, 14)); return f'<g transform="translate({x},{y}) scale({k})">{f.svg()}</g>'
    s += pad(90, 1560, 1.1) + pad(930, 1540, 1.2) + pad(210, 1660, .9) + pad(800, 1680, 1)
    s += dead(20, 1520, 1.9, ("#7a4a5a", "#57304a"), 1) + put(dead(0, 0, 1.8, ("#7a4a5a", "#57304a"), 1), 1010, 1530, 1, True)
    s += put(prop_reeds(), 170, 1170, .86) + put(prop_shroom(), 716, 1312, 1.05) + put(prop_reeds(), 760, 1660, 1.4) + put(prop_reeds(), -40, 1700, 1.5)
    s += put(chars.bat(), 120, 930, .72, False, -8) + put(chars.bat(), 900, 860, .56, True, -6) + put(chars.bat(), 730, 1050, .36)
    s += bush(60, 2010, 1.5, "#5c6a3e", "#414e36", "#87904a") + bush(980, 2010, 1.6, "#5c6a3e", "#414e36", "#87904a")
    return s
def scene_frost():
    g, u = grad(((0, "#1f3a8a", 1), (.35, "#4a78d0", 1), (.62, "#b8e2ff", 1)))
    s = g + P(f"M0,0H{W}V{H}H0Z", u)
    s += P("M-40,520C200,380 420,640 700,470C860,380 980,430 1080,380V560C900,580 820,560 700,640C440,790 220,560 -40,690Z", "#7af0d0", .28) + P("M-40,600C200,480 440,720 720,560C880,480 980,510 1080,470V560C900,580 820,590 700,660C440,800 220,620 -40,720Z", "#b0ffe4", .28)
    R = random.Random(4)
    for i in range(46): s += P(ell(R.uniform(10, 1014), R.uniform(20, 900), R.choice((2.5, 3.5, 5))), "#fff", R.uniform(.5, .95))
    s += P(poly((-60, 1240), (110, 900), (200, 1010), (330, 800), (470, 1060), (560, 960), (720, 1100), (850, 820), (980, 1010), (1090, 900), (1090, 1300), (-60, 1300)), "#8fb8ea") + "".join(P(poly((x, y), (x-w, y+h), (x-w*.4, y+h*.76), (x, y+h*1.05), (x+w*.45, y+h*.74), (x+w, y+h)), "#e4f3ff") for x, y, w, h in ((110, 900, 62, 124), (330, 800, 76, 148), (850, 820, 70, 130)))
    # 얼어붙은 성
    def tower(x, y, w, h, c="#5c78c0", c2="#4660a8"): return P(f"M{x},{y}h{w}v{h}h{-w}Z", c) + P(f"M{x+w*.6:.0f},{y}h{w*.4:.0f}v{h}h{-w*.4:.0f}Z", c2) + P(poly((x-14, y+4), (x+w/2, y-w*1.15), (x+w+14, y+4)), "#3a52a0") + P(poly((x+w*.1, y-w*.4), (x+w/2, y-w*1.15), (x+w*.9, y-w*.4), (x+w*.6, y-w*.52), (x+w*.42, y-w*.34)), "#e4f3ff") + P(rrect(x+w*.36, y+34, w*.28, 40, 8), "#ffe48a")
    s += tower(400, 1000, 70, 260) + tower(556, 1000, 70, 260) + tower(470, 900, 86, 360) + P(poly((380, 1130), (646, 1130), (646, 1270), (380, 1270)), "#5c78c0") + P("M478,1270V1200C478,1160 548,1160 548,1200V1270Z", "#2c3f86")
    s += hills(1230, 50, 5, "#b4d6f6", 21)
    for x, k in ((60, 1), (200, .74), (310, .56), (720, .58), (830, .76), (965, 1.02)): s += pine(x, 1260, k, "#5a96c8", "#4780b4", "#e4f3ff")
    s += hills(1280, 30, 6, "#d3e8fb", 23)
    s += plateau("#f2f9ff", None, "#8fb0e0", "#6c8ec8")
    s += P("M60,1440C240,1400 340,1424 420,1410C560,1390 760,1430 960,1420C860,1470 700,1450 560,1462C400,1476 200,1480 60,1440Z", "#d3e6fa")
    s += pine(40, 1470, 1.8, "#3a7cb8", "#28609c", "#ffffff", INK, 7) + pine(1000, 1480, 1.95, "#3a7cb8", "#28609c", "#ffffff", INK, 6)
    s += put(prop_crystal(), 150, 1270, 1) + put(prop_snowrock(), 690, 1262, .9)
    s += put(chars.golem(), 960, 1130, .66, True)
    f = Fig(outer=16, inner=0); f.add("M-60,1900C60,1820 200,1830 300,1900C420,1840 620,1850 720,1900C820,1830 980,1820 1090,1890V2100H-60Z", "#ffffff", "#c4dcf4", (0, -30)); s += f.svg()
    return s
def room():
    g, u = grad(((0, "#5b3fae", 1), (.5, "#43308c", 1), (1, "#2c2168", 1))); s = g + P("M0,0H576V1008H0Z", u)
    for j in range(16):
        for i in range(8): s += P(poly((i*82+(41 if j % 2 else 0), j*66-22), (i*82+(41 if j % 2 else 0)+16, j*66), (i*82+(41 if j % 2 else 0), j*66+22), (i*82+(41 if j % 2 else 0)-16, j*66)), "#ffffff", .035)
    # 둥근 창과 달
    s += P(ell(288, 210, 206), "#2c1c5c") + P(ell(288, 210, 190), "#7d64e0") + P(ell(288, 210, 160), "#8f78f0", .6)
    R = random.Random(2)
    for y in (470,):
        s += P(f"M0,{y}H576V{y+18}H0Z", "#8a5a4a") + P(f"M0,{y+18}H576V{y+28}H0Z", "#5e3a3c")
    for side in (0, 1):
        x0 = 0 if side == 0 else 486
        for y in (150, 262, 374, 470):
            s += P(f"M{x0},{y}h90v12h-90Z", "#8a5a4a", .9); x = x0+6
            while x < x0+76: w = R.choice((12, 15, 18)); h = R.randint(48, 78); s += P(rrect(x, y-h, w, h, 3), R.choice(("#d8546a", "#f0a040", "#3fa8c8", "#5cb070", "#b06ae0")), .75); x += w+3
    return s + P("M0,498H576V1008H0Z", "#241a58", .45)
G = {}
for k in ("forest", "swamp", "frost"):
    for v in range(1, 5): G[f"ground_{k}_{v}"] = (1024, 1024, ground(k, v))
G["ground"] = (1024, 1024, ground("forest", 1))
PR = {"prop_stump": (176, 151), "prop_stones": (216, 133), "prop_shroom": (168, 121), "prop_flowers": (208, 178), "prop_tuft": (216, 181), "prop_frosttuft": (224, 201), "prop_reeds": (288, 266), "prop_deadbranch": (288, 170), "prop_snowrock": (240, 190), "prop_bush": (216, 152), "prop_crystal": (200, 170)}
PROPS = {k: (w, h, globals()[k]()) for k, (w, h) in PR.items()}
SC = {"scene_forest": (1024, 2048, scene_forest()), "scene_swamp": (1024, 2048, scene_swamp()), "scene_frost": (1024, 2048, scene_frost()), "lobby_back": (576, 1008, room())}
if __name__ == "__main__":
    render(G, "ground", 1, 4200); render(PROPS, "props"); render(SC, "scenes", 1, 3700)
    sheet(list(PROPS), OUT + "/s_props.png", 230, 6, (121, 189, 92)); sheet(list(SC), OUT + "/s_scenes.png", 900, 4, (30, 30, 40)); sheet(list(G), OUT + "/s_ground.png", 380, 4, (0, 0, 0))
