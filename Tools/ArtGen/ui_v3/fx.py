"""스킬 이펙트·투사체·줍는 물건. 원소마다 짙은 가장자리색 1개 + 3톤."""
from kit import *
import math, random
FIRE = ("#8a1626", "#f0452c", "#ff9a24", "#ffe27a", "#fff8dc")
BLUE = ("#1a2a8c", "#2c62ee", "#38b0ff", "#a4ecff", "#f2fdff")
WATER = ("#14408f", "#2684e6", "#42bdf8", "#a8ebff", "#f4feff")
GRASS = ("#1c4a34", "#3a9148", "#68c04c", "#b4e768", "#f0ffc8")
def pt(cx, cy, r, a):
    a = math.radians(a); return round(cx+r*math.cos(a), 1), round(cy+r*math.sin(a), 1)

def tongues(cx, cy, base, tip, n, sweep, jit=.12, seed=1, wide=.5, phase=0):
    """중심 둘레로 휘어 오르는 불꽃 혀. base=안쪽 반지름, tip=끝 반지름, sweep=휘는 각도"""
    R = random.Random(seed); st = 360/n; d = ""
    for i in range(n):
        a = phase + i*st; t = tip*(1 - jit*R.random())*(1 if i % 2 == 0 else .88)
        p0 = pt(cx, cy, base, a - st*wide); p1 = pt(cx, cy, base, a + st*wide); q = pt(cx, cy, t, a + sweep)
        c0 = pt(cx, cy, base + (t-base)*.62, a - st*wide*.5 + sweep*.18); c1 = pt(cx, cy, base + (t-base)*.42, a + st*wide*1.05 + sweep*.35)
        d += ("M%s,%s" % p0 if i == 0 else "L%s,%s" % p0) + "Q%s,%s %s,%s" % (*c0, *q) + "Q%s,%s %s,%s" % (*c1, *p1)
    return d + "Z"
def edge(d, col, w): return f'<path d="{d}" fill="{col}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"/>'
def hole(cx, cy, r): return ell(cx, cy, r)
def eo(d, fill, w=0, col=None):
    return f'<path d="{d}" fill="{fill}" fill-rule="evenodd"' + (f' stroke="{col}" stroke-width="{w}" stroke-linejoin="round"' if w else "") + "/>"

def fireball(c=FIRE):
    s = ""
    def body(k, tail, seed):
        return f"M{188+0},{128-56*k}C{222+4*k},{128-56*k} {188+56*k},{128-30*k} {188+56*k},128C{188+56*k},{128+30*k} {222+4*k},{128+56*k} 188,{128+56*k}C150,{128+58*k} {128-tail*.2},{128+50*k} {150-tail*.62},{128+44*k}Q{166-tail*.45},{128+34*k} {176-tail*.55},{128+22*k}Q{150-tail*.5},{128+18*k} {186-tail},{128+4*k}Q{170-tail*.5},{128-4*k} {174-tail*.55},{128-18*k}Q{140-tail*.3},{128-24*k} {160-tail*.72},{128-46*k}C{150-tail*.2},{128-48*k} 156,{128-58*k} 188,{128-56*k}Z"
    s += edge(body(1, 164, 1), c[0], 9) + P(body(1, 164, 1), c[1]) + P(body(.74, 122, 1), c[2]) + P(body(.48, 74, 1), c[3]) + P(ell(200, 124, 17, 15), c[4])
    return s
def flame_ring(c):
    r = 152
    o = tongues(256, 256, r+26, 250, 18, 26, seed=3); m = tongues(256, 256, r+20, 226, 18, 22, seed=3); h = tongues(256, 256, r+14, 200, 18, 16, seed=5)
    s = eo(o + hole(256, 256, r), c[1], 9, c[0]) + eo(m + hole(256, 256, r+2), c[2]) + eo(h + hole(256, 256, r+4), c[3])
    return s + L(ell(256, 256, r+9), c[4], 7, op=.95)
def pillar(c):
    s = edge(tongues(256, 258, 130, 250, 16, 30, seed=7), c[0], 9) + P(tongues(256, 258, 130, 250, 16, 30, seed=7), c[1])
    s += P(tongues(256, 258, 104, 214, 16, 26, seed=8, phase=8), c[2]) + P(tongues(256, 258, 74, 166, 12, 22, seed=9), c[3]) + P(tongues(256, 258, 46, 108, 10, 18, seed=4), c[4])
    return s
def meteor(c, rock=("#8a5a4a", "#5d3a44", "#b98468")):
    def fl(k, h):  # 위로 치솟는 불꼬리
        w = 92*k
        return f"M{194-w},286C{194-w*1.06},{236-h*.1} {194-w*.72},{196-h*.2} {194-w*.7},{168-h*.34}Q{194-w*.52},{186-h*.2} {194-w*.42},{196-h*.2}Q{194-w*.44},{130-h*.55} {194-w*.05},{140-h}Q{194+w*.02},{150-h*.55} {194+w*.3},{186-h*.24}Q{194+w*.36},{160-h*.4} {194+w*.56},{140-h*.44}Q{194+w*.62},{196-h*.2} {194+w*.86},{226-h*.1}C{194+w*1.02},{250} {194+w},270 {194+w},286C{194+w},330 {194+w*.6},{286+76*k} 194,{286+76*k}C{194-w*.6},{286+76*k} {194-w},330 {194-w},286Z"
    s = edge(fl(1, 118), c[0], 10) + P(fl(1, 118), c[1]) + P(fl(.82, 74), c[2]) + P(fl(.64, 22), c[3])
    f = Fig(outer=0, inner=7, ink=INK)
    r = "M150,254L182,234L222,238L248,264L252,304L228,336L188,346L152,330L136,294Z"
    f.add(r, rock[0], rock[1], (14, 12), P("M152,262L184,242L206,246L176,270L154,292Z", rock[2]) + P(ell(214, 290, 13, 11), rock[1]) + P(ell(178, 312, 9, 8), rock[1]) + L("M206,246L196,268L214,280", c[2], 6))
    return s + f.svg()
def burst():
    return P(tongues(192, 192, 82, 188, 16, 10, seed=11), "#fff", .55) + P(tongues(192, 192, 62, 150, 14, 8, seed=12, phase=6), "#fff", .8) + P(tongues(192, 192, 40, 100, 10, 6, seed=13), "#fff")
def crescent(x, y0, y1, bulge, thick):
    """오른쪽으로 부푼 초승달. bulge=튀어나온 폭, thick=가운데 두께"""
    h = (y1-y0)/2
    return f"M{x},{y0}A{bulge},{h} 0 0 1 {x},{y1}A{bulge-thick},{h} 0 0 0 {x},{y0}Z"
def slash():
    return P(crescent(292, 24, 498, 200, 92), "#fff", .45) + P(crescent(322, 56, 466, 164, 70), "#fff", .85) + P(crescent(366, 110, 412, 116, 40), "#fff")
def sword_wave():
    return P(crescent(46, 14, 370, 138, 74), "#fff", .45) + P(crescent(66, 42, 342, 114, 56), "#fff", .85) + P(crescent(96, 88, 296, 80, 32), "#fff")

def droplet():
    c = WATER; d = "M4,64C36,54 58,36 84,34C108,33 124,46 124,64C124,82 108,95 84,94C58,92 36,74 4,64Z"
    f = Fig(outer=0, inner=6, ink=c[0]); f.add(d, c[2], c[1], (0, 12), P("M62,54C72,46 84,42 98,44C88,48 76,52 68,60Z", c[4]) + P(ell(106, 54, 5, 4), c[4]))
    return f.svg()
def water_blade():
    c = WATER; d = "M4,48C50,34 90,8 140,6C190,8 222,34 252,48C222,62 190,88 140,90C90,88 50,62 4,48Z"
    f = Fig(outer=0, inner=6, ink=c[0]); f.add(d, c[2], c[1], (0, 16), P("M30,48C76,36 110,28 146,28C184,30 208,40 232,48C200,46 170,46 140,48C100,50 60,50 30,48Z", c[4]))
    return f.svg()
def jet():
    c = WATER
    def w(y0, amp, n, x0, x1, ph=0):
        top = "M%d,63" % x0; st = (x1-x0)/n
        for i in range(n): top += f"Q{x0+st*(i+.5):.0f},{63-y0-(amp if (i+ph)%2 else -amp*.3):.0f} {x0+st*(i+1):.0f},{63-y0 if i<n-1 else 63}"
        for i in reversed(range(n)): top += f"Q{x0+st*(i+.5):.0f},{63+y0+(amp if (i+ph)%2==0 else -amp*.3):.0f} {x0+st*i:.0f},{63+y0 if i else 63}"
        return top + "Z"
    o = w(48, 13, 12, 6, 760)
    return edge(o, c[0], 6) + P(o, c[1]) + P(w(35, 10, 10, 16, 748, 1), c[2]) + P(w(20, 8, 9, 26, 738), c[3]) + P(w(9, 4, 7, 40, 726, 1), c[4])
def jet_pulse():
    c = WATER; d = crescent(12, 6, 250, 140, 82)
    return edge(d, c[0], 7) + P(d, c[1]) + P(crescent(34, 24, 232, 116, 58), c[2]) + P(crescent(68, 54, 202, 78, 30), c[4])
def vortex():
    c = WATER; s = edge(tongues(256, 256, 218, 250, 14, 22, seed=2), c[0], 8) + P(tongues(256, 256, 218, 250, 14, 22, seed=2), c[1])
    def arm(a, r0, w, tw):
        L1, L2 = [], []
        for i in range(25):
            t = i/24; r = r0*(1-t)+18*t; b = a + tw*t; ww = w*math.sin(math.pi*min(1, t*1.02+.02))**.7
            L1.append(pt(256, 256, r, b)); L2.append(pt(256, 256, r, b + ww))
        return "M" + "L".join("%s,%s" % p for p in L1 + L2[::-1]) + "Z"
    for i in range(5): s += P(arm(i*72, 216, 42, 300), "#1a63c4")
    for i in range(5): s += P(arm(i*72+36, 210, 26, 300), c[2])
    for i in range(5): s += P(arm(i*72+42, 200, 11, 300), c[4])
    return s + P(ell(256, 256, 32), c[0]) + P(ell(256, 256, 18), "#0a1c52")
def wave_crest():
    c = WATER; R = random.Random(5); n = 9; st = 628/n
    def side(x, amp, ph):
        d = ""
        for i in range(n): d += f"Q{x+(amp if (i+ph)%2==0 else amp*.45):.0f},{6+st*(i+.5):.0f} {x-(6 if i<n-1 else 90):.0f},{6+st*(i+1):.0f}"
        return d
    g = uid()
    s = f'<linearGradient id="{g}"><stop offset="0" stop-color="{c[1]}" stop-opacity="0"/><stop offset=".45" stop-color="{c[1]}"/></linearGradient>'
    s += P("M10,6H196" + side(196, 44, 0) + "H10Z", f"url(#{g})") + P("M120,20H178" + side(178, 40, 1) + "H120Q90,320 120,20Z", c[2])
    for y in (90, 200, 330, 450, 560): s += P(f"M{70+R.random()*30:.0f},{y}Q120,{y-14} 170,{y-4}Q120,{y+4} 70,{y}Z", c[3], .8)
    # 거품: 둥근 덩어리를 이어 붙인 하얀 물마루
    ys = [22 + i*39.5 for i in range(16)]; foam = ""
    for k, y in enumerate(ys): foam += ell(196 + (10 if k % 2 else -4), y, 26 + (5 if k % 3 == 0 else 0))
    s += "".join(edge(ell(196 + (10 if k % 2 else -4), y, 26 + (5 if k % 3 == 0 else 0)), c[0], 10) for k, y in enumerate(ys))
    s += P(foam, c[3]) + "".join(P(ell(200 + (10 if k % 2 else -4), y-5, 20 + (5 if k % 3 == 0 else 0)), c[4]) for k, y in enumerate(ys))
    return s
def rain_streak(): return P("M15,4C17,60 24,92 24,110A9,12 0 0 1 6,110C6,92 13,60 15,4Z", WATER[2]) + P("M15,70C16,90 20,98 20,108A5,8 0 0 1 11,108C11,98 14,90 15,70Z", WATER[4])

def leaf(x, y, l, w, a, c1=GRASS[2], c2=GRASS[1], ink=GRASS[0], sw=5):
    d = f"M0,0C{l*.25},{-w} {l*.7},{-w} {l},0C{l*.7},{w} {l*.25},{w} 0,0Z"
    return f'<g transform="translate({x},{y}) rotate({a})">' + P(d, c1) + P(f"M0,0C{l*.25},{w} {l*.7},{w} {l},0Z", c2) + L(f"M0,0H{l*.7}", ink, sw*.6) + L(d, ink, sw) + "</g>"
def thorn(x, y, l, w, a, c1="#fff0cf", c2="#d9b48c", sw=5):
    d = poly((0, -w), (l, 0), (0, w))
    return f'<g transform="translate({x},{y}) rotate({a})">' + P(d, c1) + P(poly((0, 0), (l, 0), (0, w)), c2) + L(d, GRASS[0], sw) + "</g>"
def sprout():
    s = L("M64,122C62,100 66,84 64,66", GRASS[0], 17) + L("M64,120C62,100 66,84 64,68", GRASS[2], 8)
    return s + leaf(66, 70, 54, 24, -28, GRASS[3], GRASS[2], sw=6) + leaf(62, 70, 54, 24, 208, GRASS[3], GRASS[2], sw=6)
def vine_path(n=2, amp=20, y=48, W=512):
    st = W/(n*2); d = f"M{-st},{y}"
    for i in range(-1, n*2+1): d += f"Q{st*(i+.5):.0f},{y+(amp*2 if i%2 else -amp*2):.0f} {st*(i+1):.0f},{y}"
    return d
def vine():
    d = vine_path(); s = L(d, GRASS[0], 25) + L(d, GRASS[1], 15) + L(d, GRASS[2], 7, "translate(0,-3)")
    for x, y, a, l in ((40, 30, -60, 34), (150, 62, 60, 34), (296, 30, -60, 34), (406, 62, 60, 34)): s += leaf(x, y, l, 13, a, GRASS[3], GRASS[2], sw=5)
    for x, y, a in ((96, 36, -80), (212, 58, 82), (352, 36, -80), (468, 58, 82)): s += thorn(x, y, 24, 8, a)
    return s
def root():
    d = "M0,8C120,2 300,16 512,30C300,46 120,62 0,56Z"
    s = edge(d, INK, 8) + P(d, "#a5673f") + P("M0,38C120,42 300,38 512,30C300,46 120,62 0,56Z", "#7d4630")
    for x, y, a in ((90, 10, -50), (230, 16, -52), (360, 22, -54), (150, 52, 50), (300, 42, 52)): s += thorn(x, y, 22, 8, a)
    return s
def root_bind():
    e = ell(128, 66, 108, 40); s = L(e, GRASS[0], 32) + L(e, GRASS[1], 20) + L("M22,60C30,36 76,26 128,26C180,26 226,36 234,60", GRASS[2], 8)
    for x, y, a, l in ((30, 48, 215, 32), (226, 52, -30, 32), (92, 104, 110, 28), (166, 104, 70, 28), (150, 26, -70, 28)): s += leaf(x, y, l, 12, a, GRASS[3], GRASS[2])
    for x, y, a in ((60, 96, 120), (200, 96, 60), (128, 108, 90), (90, 28, -100)): s += thorn(x, y, 24, 9, a)
    return s
def thorn_patch():
    """가운데 꽃에서 사방으로 뻗은 덩굴 9가닥 + 둥근 덩굴 고리"""
    s = ""; e = ell(258, 250, 118, 114)
    s += L(e, GRASS[0], 26) + L(e, GRASS[1], 16) + L(e, GRASS[2], 6, "translate(-2,-3)")
    for i in range(12): x, y = pt(258, 250, 118, i*30+8); s += thorn(x, y, 28, 10, i*30+8 + (0 if i % 2 else 180), sw=5)
    for r in range(9):
        l = 206 if r % 2 == 0 else 176; k = 16 if r % 2 == 0 else -16
        d = f"M30,0Q{l*.35:.0f},{k} {l*.6:.0f},{k*.3:.0f}T{l},{k*.5:.0f}"
        g = L(d, GRASS[0], 24) + L(d, GRASS[1], 14) + L(d, GRASS[2], 6, "translate(0,-3)") + thorn(l-6, k*.45, 26, 10, 0, sw=5)
        for x, b in ((84, -75), (112, 75), (150, -75), (l-18, 80)): g += thorn(x, 0, 24, 9, b, sw=5)
        g += leaf(l*.62, 0, 40, 14, -38 if r % 2 else 38, GRASS[3], GRASS[2])
        s += f'<g transform="translate(258,250) rotate({r*40})">{g}</g>'
    return s + "".join(leaf(258, 250, 62, 20, i*60+20, GRASS[3], GRASS[2], sw=6) for i in range(6)) + P(ell(258, 250, 16), "#ffd84a") + L(ell(258, 250, 16), GRASS[0], 5)
def thorn_shield():
    s = ""
    for i in range(16): x, y = pt(192, 192, 146, i*22.5); s += thorn(x, y, 42, 14, i*22.5, sw=6)
    e = ell(192, 192, 144); s += L(e, GRASS[0], 34) + L(e, "#a5673f", 22) + L(e, "#c98a55", 7, "translate(-3,-4)")
    for i in range(8): x, y = pt(192, 192, 140, i*45+24); s += leaf(x, y, 34, 13, i*45+150, GRASS[3], GRASS[2])
    return s
def trap(open_):
    f = Fig(outer=8, inner=6, ink=GRASS[0]); G, G2, G3 = "#6cc84a", "#3a9148", "#b4e768"
    if open_:
        f.add("M66,150C96,140 180,142 262,206C268,214 262,224 250,226C190,246 110,240 74,206C60,190 56,164 66,150Z", G, G2, (4, 16))
        f.add("M70,152C110,142 190,146 252,204C200,214 110,206 70,152Z", "#ff5d7e", "#d0305e", (0, 10), P(ell(150, 192, 52, 16), "#ff9ab0"))
        up = "M60,158C36,110 58,46 124,28C196,10 272,34 292,96C294,108 286,114 276,110C200,100 130,118 60,158Z"
        for x, y, a in ((112, 122, 78), (152, 110, 82), (194, 104, 86), (236, 104, 90), (270, 108, 92)): f.raw(thorn(x, y, 30, 12, a, "#fff", "#e6dcc0", 6))
        for x, y, a in ((110, 186, -80), (152, 206, -84), (196, 214, -88), (236, 212, -92)): f.raw(thorn(x, y, 26, 11, a, "#fff", "#e6dcc0", 6))
        ex, ey = 176, 66
    else:
        f.add("M40,134C70,150 200,158 276,136C278,176 220,204 150,204C84,204 40,176 40,134Z", G, G2, (4, 12))
        up = "M34,136C28,84 80,50 150,50C224,50 278,84 280,134C210,154 90,154 34,136Z"
        for x in (78, 118, 158, 198, 238): f.raw(thorn(x, 142, 24, 11, 90, "#fff", "#e6dcc0", 6))
        ex, ey = 196, 90
    f.add(up, G, G2, (6, 14), "".join(P(ell(x, y, r, r*.8), G3) for x, y, r in (((96, 78, 12), (128, 52, 9), (112, 106, 8)) if open_ else ((92, 90, 12), (128, 74, 9), (74, 114, 8)))))
    f.raw(P(ell(ex, ey, 23), "#fff") + L(ell(ex, ey, 23), GRASS[0], 6) + eye(ex+6, ey+2, 9, 12) + L(f"M{ex-30},{ey-24}L{ex+20},{ey-14}", GRASS[0], 10))
    return f.svg()
def flytrap():
    s = L("M84,156C76,130 92,118 84,96", GRASS[0], 18) + L("M84,154C76,130 92,118 84,96", GRASS[2], 9) + leaf(82, 146, 44, 15, -24) + leaf(82, 146, 44, 15, 204)
    return s + group(trap(True), "translate(12,8) scale(.45)")
def bloom():
    s = ""
    for i in range(6): s += f'<g transform="translate(196,194) rotate({i*60-30})">' + leaf(0, 0, 152, 34, 0, GRASS[2], GRASS[1], sw=7) + "</g>"
    for i in range(6):
        d = "M0,0C36,-56 104,-60 158,-8C164,0 164,4 158,10C104,58 36,54 0,0Z"
        s += f'<g transform="translate(196,194) rotate({i*60})">' + P(d, "#ff8fc0") + P("M0,0C36,54 104,58 158,10C110,24 50,24 0,0Z", "#e85a9e") + L("M44,0H116", "#ffd0e4", 8) + L(d, "#7a1d5a", 8) + "</g>"
    return s + P(ell(196, 194, 34), "#ffd84a") + P(ell(202, 200, 26), "#f5a623") + P(ell(194, 190, 24), "#ffe98a") + L(ell(196, 194, 34), "#7a1d5a", 8)
def world_tree():
    f = Fig(outer=15, inner=8)
    f.add("M262,350C272,430 262,520 206,596C196,612 212,622 232,616C262,606 286,600 300,622C312,632 326,632 338,620C356,600 384,606 412,616C430,622 446,610 434,594C380,520 372,430 382,350Z", "#a5673f", "#7d4630", (22, 4), L("M300,420C304,480 296,530 270,572M342,440C344,490 352,530 376,566", "#7d4630", 10))
    can = "M320,30C376,20 430,52 444,98C500,96 548,140 542,196C590,226 594,300 546,332C524,384 448,402 404,376C366,404 288,408 246,378C196,404 116,386 96,334C46,304 48,228 98,198C90,142 140,96 198,98C214,52 264,22 320,30Z"
    f.add(can, "#58b84c", "#2f8a4a", (24, 34), P("M150,150C190,110 240,110 262,140C290,90 360,80 392,124C330,120 300,150 290,184C250,160 190,164 170,200C130,220 110,190 150,150Z", "#94dc58") + "".join(P(ell(x, y, r, r*.7), "#94dc58", .8) for x, y, r in ((420, 180, 26), (470, 250, 20), (330, 250, 22), (190, 280, 20))))
    for x, y in ((170, 230), (300, 160), (430, 226), (244, 320), (372, 318), (486, 312)):
        f.add(ell(x, y, 27), "#ffc83d", "#f08a24", (8, 8), P(ell(x-9, y-9, 7, 6), "#fff6c8"), 7, back=False)
    return f.svg()

def gem(w, h, pts, c1, c2, c3, hi, extra=None):
    cx, cy = w/2, h/2
    f = Fig(outer=w*.055, inner=w*.045)
    f.add(poly(*pts), c1, None, (0, 0), extra or "")
    return f.svg()
def xp_orb():
    f = Fig(outer=4, inner=3); f.add(poly((32, 9), (49, 32), (32, 55), (15, 32)), "#46dc7a", None, (0, 0), P(poly((32, 9), (49, 32), (32, 55)), "#1fa65e") + P(poly((32, 9), (38, 28), (26, 32), (15, 32)), "#c2ffd0")); return f.svg()
def xp_mid():
    f = Fig(outer=5, inner=4); f.add(poly((48, 14), (77, 36), (66, 72), (30, 72), (19, 36)), "#3f9cff", None, (0, 0), P(poly((48, 14), (77, 36), (66, 72), (48, 72), (58, 40)), "#2563d8") + P(poly((48, 14), (58, 40), (38, 40), (19, 36)), "#bfe6ff")); return f.svg()
def xp_large():
    f = Fig(outer=7, inner=5)
    f.add(poly((64, 12), (106, 42), (92, 104), (36, 104), (22, 42)), "#ffc83d", "#e8932a", (6, 5))
    f.add(poly((64, 26), (92, 47), (82, 92), (46, 92), (36, 47)), "#b45cff", None, (0, 0), P(poly((64, 26), (92, 47), (82, 92), (64, 92), (76, 52)), "#7a2fd0") + P(poly((64, 26), (76, 52), (52, 52), (36, 47)), "#ecd2ff"), back=False); return f.svg()
def magnet():
    f = Fig(outer=7, inner=5); d = "M18,18H46V66C46,84 82,84 82,66V18H110V68C110,130 18,130 18,68Z"
    f.add(d, "#ff4f5e", "#c42a4a", (7, 7), P("M10,10h110v32h-110Z", "#f4f0ff") + P("M36,10h14v32h-14ZM100,10h14v32h-14Z", "#b9b2d8") + L("M10,42H120", INK, 5) + L("M26,52V70C27,84 32,94 40,100", "#ff9aa0", 6)); return f.svg()
def pickup_arrow():
    f = Fig(outer=6, inner=4); f.add("M22,16L84,48L22,80L36,48Z", "#fff", "#c9c4e6", (3, 7)); return f.svg()

ITEMS = {"fireball": (256, 256, fireball()), "flame_ring": (512, 512, flame_ring(FIRE)), "flame_ring_blue": (512, 512, flame_ring(BLUE)), "pillar": (512, 512, pillar(FIRE)), "pillar_blue": (512, 512, pillar(BLUE)),
    "meteor": (384, 384, meteor(FIRE)), "meteor_blue": (384, 384, meteor(BLUE, ("#5a6aa8", "#38407c", "#8ea4dc"))), "burst": (384, 384, burst()), "slash": (512, 512, slash()), "sword_wave": (192, 384, sword_wave()),
    "droplet": (128, 128, droplet()), "water_blade": (256, 96, water_blade()), "jet": (768, 126, jet()), "jet_pulse": (160, 256, jet_pulse()), "vortex": (512, 512, vortex()), "wave_crest": (256, 640, wave_crest()), "rain_streak": (32, 128, rain_streak()),
    "sprout": (128, 128, sprout()), "vine": (512, 96, vine()), "root": (512, 64, root()), "root_bind": (256, 128, root_bind()), "thorn_patch": (512, 512, thorn_patch()), "thorn_shield": (384, 384, thorn_shield()),
    "flytrap": (160, 160, flytrap()), "flytrap_head": (320, 280, trap(True)), "flytrap_closed": (320, 280, trap(False)), "bloom": (384, 384, bloom()), "world_tree": (640, 640, world_tree()),
    "xp_orb": (64, 64, xp_orb()), "xp_orb_mid": (96, 96, xp_mid()), "xp_orb_large": (128, 128, xp_large()), "magnet": (128, 128, magnet()), "pickup_arrow": (96, 96, pickup_arrow())}
if __name__ == "__main__":
    render(ITEMS, "fx"); sheet(list(ITEMS), OUT + "/s_fx.png", 230, 8)
