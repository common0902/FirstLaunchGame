"""아이콘 6차. 스킬: 게임에서 실제로 그리는 효과 그림을 전장의 바닥 위에 그대로 놓은 한 장면. 패시브·강화: 단색 바탕 + 크림색 단순 기호"""
import sys, os, math, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageChops
P = sys.argv[1] if len(sys.argv) > 1 else "C:/UnityProjects/FirstLaunchGame/Assets/_Project"; OUT = sys.argv[2] if len(sys.argv) > 2 else "C:/AI/out/icons6"; A = P+"/Art/Sprites/"; S = 256; K = 2; N = S*K
hx = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def mask(r=46): m = Image.new("L", (N*2, N*2), 0); ImageDraw.Draw(m).rounded_rectangle((8*K, 8*K, N*2-8*K-1, N*2-8*K-1), r*K*2, fill=255); return m.resize((N, N), Image.LANCZOS)
M = mask()
def sp(n, w, rot=0, flip=False, crop=None, tint=None, bright=1.0):
    im = Image.open(A+n+".png").convert("RGBA"); im = im.crop(crop) if crop else im; w = round(w*K)
    if flip: im = im.transpose(Image.FLIP_TOP_BOTTOM)
    im = im.resize((w, max(1, round(w*im.height/im.width))), Image.LANCZOS)
    if tint: a = np.asarray(im, float); a[..., :3] = a[..., :3]/255*np.array(tint); im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    return im.rotate(rot, Image.BICUBIC, expand=True) if rot else im
class Tile:
    def __init__(s, lo, hi, tex=True):               # 안개 낀 바닥: 위가 밝고 아래가 깊다. 게임 바닥의 얼룩을 옅게 얹는다
        y, x = np.mgrid[0:N, 0:N]/(N-1.); t = np.clip(((x-.42)**2*.7+(y-.34)**2)**.5*1.25, 0, 1)[..., None]; c = np.array(hx(hi))*(1-t)+np.array(hx(lo))*t
        if tex: g = np.asarray(Image.open(P+"/Art/Stage/ground_forest_2.png").convert("L").resize((N*2, N*2)).crop((int(N*.45), int(N*.5), int(N*.45)+N, int(N*.5)+N)).filter(ImageFilter.GaussianBlur(7)), float); c = c*(1+(g-g.mean())[..., None]/g.std()*.045)
        s.im = Image.fromarray(c.clip(0, 255).astype("uint8")).convert("RGBA")
    def put(s, im, x, y, a=1.0): L = Image.new("RGBA", (N, N)); L.paste(im, (round(x*K-im.width/2), round(y*K-im.height/2))); L.putalpha(L.getchannel("A").point(lambda v: round(v*a))); s.im.alpha_composite(L); return s
    def shade(s, x, y, w, h, a=.34): L = Image.new("L", (N, N), 0); ImageDraw.Draw(L).ellipse(((x-w/2)*K, (y-h/2)*K, (x+w/2)*K, (y+h/2)*K), fill=round(255*a)); s.im = Image.composite(Image.new("RGBA", (N, N), (18, 34, 38, 255)), s.im, L.filter(ImageFilter.GaussianBlur(9*K))); return s
    def glow(s, x, y, d, c, a): L = Image.new("L", (N, N), 0); ImageDraw.Draw(L).ellipse(((x-d/2)*K, (y-d/2)*K, (x+d/2)*K, (y+d/2)*K), fill=round(255*a)); L = L.filter(ImageFilter.GaussianBlur(d*.17*K)); b = np.asarray(s.im.convert("RGB"), float); l = np.asarray(L, float)[..., None]/255; s.im = Image.fromarray((255-(255-b)*(1-l*np.array(hx(c))/255)).clip(0, 255).astype("uint8")).convert("RGBA"); return s
    def dots(s, pts, c="#ffc878"): d = ImageDraw.Draw(s.im); [d.ellipse(((x-r)*K, (y-r)*K, (x+r)*K, (y+r)*K), fill=hx(c)+(255,)) for x, y, r in pts]; return s
    def save(s, n, edge): o = s.im.copy(); o.putalpha(M); e = ImageChops.subtract(M, M.resize((N-10*K, N-10*K), Image.LANCZOS).convert("L") if 0 else inner(7)); L = Image.new("RGBA", (N, N), hx(edge)+(255,)); L.putalpha(e); o.alpha_composite(L); o.resize((S, S), Image.LANCZOS).save(f"{OUT}/{n}.png")
def inner(w): m = Image.new("L", (N*2, N*2), 0); q = (8+w)*K; ImageDraw.Draw(m).rounded_rectangle((q*1, q*1, N*2-q-1, N*2-q-1), (46-w/2)*K*2, fill=255); return m.resize((N, N), Image.LANCZOS)
FIRE, WATER, GRASS = ("#2b4746", "#6f9588"), ("#1f3c4b", "#4d7c8b"), ("#27453b", "#648f72"); EF, EW, EG, EU = "#d9642c", "#3c8fb4", "#5d9a4c", "#f0b04a"
def skills():
    T = Tile(*FIRE); T.glow(148, 118, 190, "#ff8a3c", .55).put(sp("tail_fire_1", 150, 30), 74, 172, .8).put(sp("fireball", 232, 30), 128, 128); T.dots([(50, 120, 4), (96, 214, 5), (186, 216, 3.5), (30, 178, 3)]).save("icon_fireball", EF)
    T = Tile(*FIRE); T.glow(140, 128, 220, "#ff8a3c", .5).put(sp("slash_fire_2", 330, 38), 78, 168); T.dots([(70, 90, 4), (40, 150, 3.5), (120, 196, 4.5), (196, 214, 3.5), (226, 60, 3)]).put(sp("hit_star", 66, 20, tint=(255, 246, 214)), 196, 84).save("icon_flame_sword", EF)
    T = Tile(*FIRE); T.glow(128, 128, 210, "#ff8a3c", .5).put(sp("flame_ring", 226), 128, 128).save("icon_flame_ring", EF)
    T = Tile(*FIRE); T.glow(128, 128, 230, "#ff8a3c", .6).put(sp("pillar", 232), 128, 128).save("icon_fire_pillar", EF)
    T = Tile("#33405c", "#8096b4"); T.glow(128, 128, 230, "#5a86ff", .6).put(sp("pillar_blue", 232), 128, 128).save("icon_great_pillar", EU)
    T = Tile(*FIRE); T.shade(104, 206, 150, 44).glow(120, 140, 200, "#ff8a3c", .55).put(sp("meteor", 236, -24), 126, 120); T.dots([(208, 130, 4), (60, 70, 4), (226, 84, 3)]).save("icon_meteor", EU)
    T = Tile(*WATER); T.glow(128, 128, 200, "#2f94c4", .35)
    for x, y, w, r in ((96, 74, 128, 24), (170, 138, 140, 24), (82, 180, 118, 24)): T.put(sp("droplet", w, r), x, y)
    T.save("icon_water_swarm", EW)
    T = Tile(*WATER); T.glow(150, 110, 200, "#2f94c4", .35).put(sp("jet", 330, 34), 112, 142).put(sp("splash_1", 132, -24), 198, 78).save("icon_water_jet", EW)
    T = Tile(*WATER); T.shade(128, 190, 210, 60, .22)
    for x, y, w in ((84, 196, 74), (174, 206, 88), (134, 168, 60)): T.put(sp("splash_1", w), x, y)
    for x, y, h, a in ((60, 70, 1, .95), (104, 112, 1.1, 1), (150, 62, 1.1, 1), (196, 120, 1.15, 1), (222, 52, .9, .8), (30, 130, .8, .7), (128, 22, .8, .8)): T.put(sp("rain_streak", 30*h, -8), x, y, a)
    T.save("icon_rain", EW)
    T = Tile(*WATER); T.glow(150, 128, 200, "#2f94c4", .35); st = sp("torrent", 210, 14, tint=(120, 205, 240)); T.put(st, 74, 148, .75).put(st, 92, 120, .5).put(sp("wave_crest", 118, 14), 166, 126); T.dots([(226, 60, 3.5), (238, 128, 3), (222, 196, 4)], "#e6fbff"); T.save("icon_torrent", EW)
    T = Tile(*WATER); T.glow(128, 128, 230, "#2f94c4", .4).put(sp("vortex", 232), 128, 128).save("icon_abyss_vortex", EU)
    T = Tile(*GRASS); T.glow(128, 128, 200, "#7fc04c", .4).put(sp("vine", 400, 38), 128, 128).put(sp("root_bind", 176), 128, 132).save("icon_vine_chain", EG)
    T = Tile(*GRASS); T.glow(128, 128, 200, "#7fc04c", .45).put(sp("thorn_patch", 250), 128, 128).save("icon_bramble", EG)
    T = Tile(*GRASS); T.glow(150, 118, 200, "#7fc04c", .35).put(sp("flytrap_neck", 120, 52), 62, 202).put(sp("flytrap_head", 220, 14), 138, 112).save("icon_flytrap", EG)
    T = Tile(*GRASS); T.glow(128, 128, 220, "#7fc04c", .4).put(sp("thorn_shield", 226), 128, 128).put(sp("sprout", 108), 130, 128).save("icon_thorn_shield", EG)
    T = Tile(*GRASS); T.glow(128, 110, 230, "#7fc04c", .45); g = sp("grove", 236); g = g.resize((g.width, round(g.height*.40)), Image.LANCZOS); T.put(g, 128, 196, .9).put(sp("world_tree", 218), 128, 118).save("icon_world_tree", EU)
# ---------- 단순 기호: 크림색 한 가지로 면만 쓴다 ----------
CR = "#fbf4de"
class Glyph:
    def __init__(s, bg): s.q = 4; s.m = Image.new("L", (S*4, S*4), 0); s.d = ImageDraw.Draw(s.m); s.bg = bg
    p = lambda s, L: [(x*4, y*4) for x, y in L]
    def poly(s, L, v=255): s.d.polygon(s.p(L), fill=v); return s
    def line(s, L, w, v=255):
        s.d.line(s.p(L), fill=v, width=round(w*4), joint="curve"); [s.d.ellipse(((x-w/2)*4, (y-w/2)*4, (x+w/2)*4, (y+w/2)*4), fill=v) for x, y in (L[0], L[-1])]; return s
    def disc(s, x, y, r, v=255, ry=None): ry = ry or r; s.d.ellipse(((x-r)*4, (y-ry)*4, (x+r)*4, (y+ry)*4), fill=v); return s
    def ring(s, x, y, r, w): s.disc(x, y, r+w/2); return s.disc(x, y, r-w/2, 0)
    def arc(s, x, y, r, w, a, b): s.d.arc(((x-r-w/2)*4, (y-r-w/2)*4, (x+r+w/2)*4, (y+r+w/2)*4), a, b, fill=255, width=round(w*4)); [s.disc(x+r*math.cos(math.radians(t)), y+r*math.sin(math.radians(t)), w/2) for t in (a, b)]; return s
    def rr(s, x0, y0, x1, y1, r, v=255): s.d.rounded_rectangle((x0*4, y0*4, x1*4, y1*4), r*4, fill=v); return s
    def save(s, n):
        m = s.m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, (v-96)*4))).resize((N, N), Image.LANCZOS)     # 모서리를 조금 둥글린다
        mx = lambda a, b, t: "#%02x%02x%02x" % tuple(round(p*(1-t)+q*t) for p, q in zip(hx(a), hx(b))); T = Tile(mx("#1d2b31", s.bg, .26), mx("#334a4d", s.bg, .42)); sh = Image.new("L", (N, N), 0); sh.paste(m.point(lambda v: round(v*.28)), (0, 5*K)); T.im = Image.composite(Image.new("RGBA", (N, N), (22, 34, 38, 255)), T.im, sh)
        T.im = Image.composite(Image.new("RGBA", (N, N), hx(CR)+(255,)), T.im, m); T.save(n, mx("#8aa39a", s.bg, .62))
star = lambda x, y, R, r, n=5, a0=-90: [(x+(R if i % 2 == 0 else r)*math.cos(math.radians(a0+i*180/n)), y+(R if i % 2 == 0 else r)*math.sin(math.radians(a0+i*180/n))) for i in range(2*n)]
def heart(g, x, y, k, v=255): g.disc(x-26*k, y-18*k, 31*k, v).disc(x+26*k, y-18*k, 31*k, v).poly([(x-54*k, y-4*k), (x+54*k, y-4*k), (x, y+58*k)], v); return g.poly([(x-40*k, y-22*k), (x+40*k, y-22*k), (x+30*k, y+10*k), (x-30*k, y+10*k)], v)
def flame(g, x, y, k, v=255): return g.disc(x, y+22*k, 42*k, v).poly([(x-42*k, y+20*k), (x-30*k, y-22*k), (x-14*k, y-4*k), (x+6*k, y-72*k), (x+30*k, y-20*k), (x+42*k, y+20*k)], v)
def glyphs():
    g = Glyph("#c98a34"); g.disc(128, 128, 20); g.arc(128, 128, 50, 14, 0, 359.9)                                                     # 범위: 점에서 밖으로 퍼지는 네 화살표
    for a in range(45, 405, 90): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = lambda f, t: (128+c*f-s*t, 128+s*f+c*t); g.poly([q(100, 0), q(70, 24), q(70, -24)])
    g.save("icon_area")
    g = Glyph("#c4503a"); flame(g, 128, 132, 1.18); flame(g, 130, 152, .56, 0); g.save("icon_damage")                                                    # 피해: 불꽃
    g = Glyph("#4779a8"); g.ring(128, 134, 62, 17); g.line([(128, 134), (128, 98)], 14).line([(128, 134), (152, 148)], 14); g.rr(114, 42, 142, 60, 6).line([(178, 74), (188, 84)], 15); g.save("icon_cooldown")   # 쿨타임: 회중시계
    g = Glyph("#5b8f5a"); [g.line([(66+i*44, 78), (110+i*44, 128), (66+i*44, 178)], 20) for i in range(3)]; g.save("icon_speed")                                                            # 이동: 앞으로 향한 세 꺾쇠
    g = Glyph("#b9483f"); heart(g, 128, 124, 1.12); g.save("icon_heal")
    # ---- 강화 탭
    g = Glyph("#b9483f"); heart(g, 128, 124, 1.12); g.rr(119, 88, 137, 148, 3, 0).rr(98, 109, 158, 127, 3, 0); g.save("up_health")
    g = Glyph("#c4503a"); g.poly(star(128, 130, 84, 34, 4)); g.disc(128, 130, 13, 0); g.poly(star(192, 66, 26, 9, 4)); g.save("up_power")
    g = Glyph("#4779a8"); g.poly([(128, 46), (196, 70), (196, 126), (184, 164), (128, 212), (72, 164), (60, 126), (60, 70)]); g.poly([(128, 74), (128, 184), (92, 152), (84, 124), (84, 88)], 0); g.save("up_guard")
    g = Glyph("#5b8f5a"); [g.line([(66+i*44, 78), (110+i*44, 128), (66+i*44, 178)], 20) for i in range(3)]; g.save("up_speed")
    g = Glyph("#3f8b8a"); g.poly([(128, 44), (182, 116), (128, 212), (74, 116)]); g.poly([(128, 78), (128, 118), (92, 116)], 0); g.poly(star(200, 66, 24, 8, 4)).poly(star(58, 186, 20, 7, 4)); g.save("up_learn")
    g = Glyph("#7a62ad"); g.arc(128, 116, 54, 34, 180, 360).rr(57, 116, 91, 176, 2).rr(165, 116, 199, 176, 2); g.rr(50, 146, 206, 154, 0, 0); g.save("up_reach")
    g = Glyph("#c98a34"); g.disc(128, 156, 62, 255, 52).poly([(98, 84), (158, 84), (176, 128), (80, 128)]).rr(92, 62, 164, 84, 10); g.rr(88, 86, 168, 95, 2, 0); g.disc(128, 156, 24, 0).disc(128, 156, 15); g.save("up_purse")
    g = Glyph("#8a6244"); g.rr(56, 86, 200, 196, 16); g.rr(50, 124, 206, 133, 0, 0); g.rr(108, 110, 148, 158, 8, 0).rr(116, 118, 140, 150, 5); g.save("up_loot")
    g = Glyph("#4b7f78"); g.arc(128, 128, 58, 20, 200, 340).arc(128, 128, 58, 20, 20, 160); g.poly([(206, 84), (190, 136), (152, 104)]).poly([(50, 172), (66, 120), (104, 152)]); g.save("up_reroll")
    g = Glyph("#d9742c"); flame(g, 128, 112, .98); g.line([(64, 188), (92, 200), (128, 204), (164, 200), (192, 188)], 16); g.save("up_revive")
SK = "fireball flame_sword flame_ring fire_pillar meteor great_pillar water_swarm water_jet rain torrent abyss_vortex vine_chain bramble flytrap thorn_shield world_tree".split(); PA = ["icon_"+n for n in "area damage cooldown speed heal".split()]; UP = ["up_"+n for n in "health power guard speed learn reach purse loot reroll revive".split()]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); skills(); glyphs(); L = ["icon_"+n for n in SK]+PA+UP; o = Image.new("RGB", (11*150, 3*150+110), "#f4efdc")
    for i, n in enumerate(L): z = Image.open(f"{OUT}/{n}.png").resize((142, 142), Image.LANCZOS); o.paste(z, (i % 11*150+4, i//11*150+4), z); z = z.resize((48, 48), Image.LANCZOS); o.paste(z, (i % 31*52+6, 3*150+10), z)
    o.save("C:/AI/out/icons6_sheet.png")
