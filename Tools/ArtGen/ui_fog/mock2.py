"""전투 화면 구도 시안. 게임과 같은 비율(세로 18칸)로 새 그림을 합쳐 본다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
from PIL import ImageDraw
A2, A1 = "C:/AI/out/fog2", "C:/AI/out/fog"; FN = os.path.join(H, "../../../Assets/_Project/Fonts/"); PX = 120; WW, HH = 1080, 2160
def L(n): p = f"{A2}/{n}.png"; return Image.open(p if os.path.exists(p) else f"{A1}/{n}.png").convert("RGBA")
def tint(im, col, a=1.0): q = np.asarray(im, np.float32); q = q*np.array([*(np.array(rgb(col))/255), a]); return Image.fromarray(q.astype(np.uint8))
def paint(im, s, x, y, w, rot=0, flip=False, a=1.0):     # x, y: 월드 좌표(화면 가운데가 0,0), w: 월드 폭
    k = w*PX/s.width; q = s.resize((max(1, round(s.width*k)), max(1, round(s.height*k))), Image.LANCZOS); q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; q = q.rotate(rot, Image.BICUBIC, expand=True) if rot else q
    if a < 1: q.putalpha(q.getchannel("A").point(lambda v: int(v*a)))
    im.alpha_composite(q, (0, 0)) if False else im.paste(q, (round(WW/2+x*PX-q.width/2), round(HH/2-y*PX-q.height/2)), q)
def text(d, s, x, y, size, col, font="DoHyeon-Regular", out=0, oc="#fffbe8", anchor="mm"): d.text((x, y), s, font=ImageFont.truetype(FN+font+".ttf", size), fill=rgb(col), anchor=anchor, stroke_width=out, stroke_fill=rgb(oc))
PATH = {"forest": "#dfe6cd", "swamp": "#b5c3b0", "frost": "#e4eff4"}; PEDGE = {"forest": "#cddcc4", "swamp": "#c9cbab", "frost": "#d5e5ed"}
BIG = {"forest": (("big_bush_1", 3.4), ("big_bush_2", 3.8), ("big_bush_3", 2.7), ("big_fern", 2.4), ("big_log", 3.2), ("big_rock", 2.4), ("big_shroom", 1.9), ("big_flowers", 2.0)), "swamp": (("big_sbush_1", 3.4), ("big_sbush_2", 3.8), ("big_reeds", 2.7), ("big_roots", 3.1), ("big_srock", 2.4), ("big_sfern", 2.4), ("big_reeds", 2.3)), "frost": (("big_fbush_1", 3.8), ("big_fbush_2", 2.8), ("big_pillar_1", 1.9), ("big_pillar_2", 3.3), ("big_crystal", 2.3), ("big_snowrock", 2.4), ("big_ffern", 2.3))}
def main(st):
    im = Image.new("RGBA", (WW, HH)); R = random.Random({"forest": 5, "swamp": 6, "frost": 8}[st]); [im.paste(L(f"ground_{st}_{(i*2+j) % 4+1}").resize((960, 960), Image.LANCZOS), (i*960-420, j*960-300)) for i in range(2) for j in range(3)]
    d = ImageDraw.Draw(im); px = lambda y: 1.15*math.sin(y*.42+.6)+.55*math.sin(y*.93+2)
    def road(w, col, off=0): [d.ellipse((WW/2+x*PX-r, HH/2-y*PX-r, WW/2+x*PX+r, HH/2-y*PX+r), fill=rgb(col)) for y in np.arange(-10, 10, .03) for x, r in (((px(y)+off*math.sin(y*1.7)), w/2*PX),)]
    road(2.35, PEDGE[st], .16); road(2.0, PATH[st], .16); road(1.8, PATH[st], -.2)
    if st == "swamp": [paint(im, L("big_lily"), x, y, w) for x, y, w in ((px(4.6)+.2, 4.6, 1.5), (px(-5.4)-.2, -5.4, 1.7))]
    spots = [(-4.3, 6.4), (4.1, 5.0), (-3.9, .6), (4.4, -1.6), (-4.2, -5.0), (3.9, -7.6), (-3.2, -8.6), (1.9, 7.6)]
    for i, (x, y) in enumerate(spots): n, w = BIG[st][i % len(BIG[st])]; paint(im, L(n), x, y, w, flip=i % 2 == 1)
    def shadow(x, y, w): paint(im, L("shadow"), x, y, w)
    def char(n, x, y, w, flip=False, fy=.4): s = L(n); shadow(x, y-w*fy, w*.78); paint(im, s, x, y, w, flip=flip)
    q = L("soft_circle"); paint(im, tint(q, "#ffe2a0", .5), 0, -.2, 6.4)
    E = []; pts = []
    while len(pts) < 30:
        a, r = R.random()*6.283, 2.3+R.random()**.7*6.2; x, y = math.cos(a)*r*.62, math.sin(a)*r
        if abs(x) < 4.4 and -8.2 < y < 7.1 and all(math.hypot(x-u, y-v) > .86 for u, v in pts): pts.append((x, y))
    for i, (x, y) in enumerate(pts): t = i % 7; k = .9+.22*R.random(); E.append((("slime_00", 1.32*k) if t in (0, 1, 4) else ("slime_10", 1.32*k) if t in (2, 5) else ("moth_0", 1.5) if t == 3 else ("golem_0", 2.0) if i % 3 == 0 else ("slime_01", 1.3*k), x, y))
    E.append((("player_fire_0", 1.95), 0, 0))
    for (n, w), x, y in sorted(E, key=lambda e: -(e[2]-e[0][1]*.4)): char(n, x, y, w, x > 0 and n[0] != "p")
    for x, y in ((1.3, 1.6), (-1.4, 1.1), (1.9, -1.2), (-.9, -2.4), (.6, 2.6)): paint(im, L("xp_orb"), x, y, .42)
    def boom(x, y, r): paint(im, tint(L("soft_circle"), "#ffb45a", .5), x, y, r*4.4); paint(im, tint(L("burst_a1"), "#ee7a34"), x, y, r*2.1); paint(im, tint(L("burst_b1"), "#ffc45c"), x, y, r*2.1); paint(im, tint(L("burst_core"), "#fff5d2"), x, y, r*.62)
    boom(2.5, 2.1, .95); boom(-2.4, 3.4, .95); paint(im, L("slash_fire_1"), 0, 0, 5.0, 90); paint(im, L("fireball"), -1.5, -3.6, 1.25, 215); paint(im, L("flame_ring"), 2.3, -4.6, 2.6)
    d = ImageDraw.Draw(im)
    for s, x, y, z in (("31", 2.9, 3.0, 62), ("28", -2.0, 4.3, 60), ("42", .7, 2.5, 72), ("9", -3.2, 2.7, 46), ("12", 1.6, -3.6, 50)): text(d, s, WW/2+x*PX, HH/2-y*PX, z, DK, out=6)
    # ---- 화면 표시
    f = Image.new("RGBA", (WW, 300)); f.putalpha(Image.fromarray((np.clip(1-np.arange(300)/300, 0, 1)[:, None]**1.3*.72*255*np.ones((1, WW))).astype(np.uint8))); f = Image.merge("RGBA", (*Image.new("RGB", f.size, rgb({"forest": "#e4ecd8", "swamp": "#efe3cc", "frost": "#e4eef2"}[st])).split(), f.getchannel("A"))); im.alpha_composite(f, (0, 0)); d = ImageDraw.Draw(im, "RGBA"); O = 40
    rr = lambda b, r, c, a=255: d.rounded_rectangle(b, r, fill=rgb(c)+(a,))
    rr((36, O+6, 1044, O+22), 8, "#7f9c92", 190); rr((36, O+6, 640, O+22), 8, DK)
    text(d, "3:24", 540, O+90, 96, DK, out=6); text(d, "Lv. 13", 540, O+160, 40, DK, out=5)
    ht = L("heart") if os.path.exists(f"{A1}/heart.png") else None; rr((84, O+72, 344, O+106), 17, DK); rr((90, O+78, 290, O+100), 11, RED)
    if ht: q = ht.resize((66, 66)); im.paste(q, (44, O+56), q); d = ImageDraw.Draw(im, "RGBA")
    text(d, "78", 226, O+130, 36, DK, out=4, anchor="mm")
    text(d, "132", 880, O+90, 56, DK, out=5, anchor="rm"); q = tint(L("skull"), DK).resize((52, 52)) if os.path.exists(f"{A1}/skull.png") else None; q and im.paste(q, (900, O+62), q); d = ImageDraw.Draw(im, "RGBA"); d.ellipse((960, O+44, 1048, O+132), fill=rgb(DK)); rr((988, O+68, 1000, O+108), 4, CREAM); rr((1010, O+68, 1022, O+108), 4, CREAM)
    A = ("icon_fireball", "icon_flame_sword", "icon_flame_ring", None, None); y = HH-168
    for i, n in enumerate(A):
        x = 540+(i-2)*132
        if n is None: d.ellipse((x-50, y-50, x+50, y+50), fill=rgb(DK)+(70,)); continue
        q = L(n).resize((116, 116), Image.LANCZOS); im.paste(q, (x-58, y-58), q); d = ImageDraw.Draw(im, "RGBA"); d.ellipse((x+20, y+18, x+62, y+60), fill=rgb(CREAM)); text(d, str((3, 5, 2)[i]), x+41, y+40, 32, DK)
    for i, n in enumerate(("icon_damage", "icon_area", None, None, None)):
        x = 540+(i-2)*82; Y = HH-66
        if n is None: d.ellipse((x-9, Y-9, x+9, Y+9), fill=rgb(DK)+(80,)); continue
        q = L(n).resize((68, 68), Image.LANCZOS); im.paste(q, (x-34, Y-34), q); d = ImageDraw.Draw(im, "RGBA"); d.ellipse((x+12, Y+10, x+40, Y+38), fill=rgb(CREAM)); text(d, "2", x+26, Y+25, 23, DK)
    im.convert("RGB").save(f"{A2}/m_{st}.png")
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(3) as p: p.map(main, ("forest", "swamp", "frost"))
    B = Image.new("RGB", (2200, 1440), "#888"); [B.paste(Image.open(f"{A2}/m_{s}.png").resize((720, 1440), Image.LANCZOS), (i*740, 0)) for i, s in enumerate(("forest", "swamp", "frost"))]; B.save(f"{A2}/s_mock.png")
