"""전투 화면 위쪽: 경험치 막대는 이끼 낀 나뭇가지, 시간은 가지에 매단 팻말, 레벨은 잎으로 두른 고리"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
from ui import rr, C
from PIL import ImageDraw
OUT = "C:/AI/out/fog3"; ink.OUT = fog.OUT = OUT; K = 1.4       # 화면 단위의 1.4배로 그려 큰 화면에서도 또렷하게
G_ = ("#3f5f49", "#56794f", "#7fa05c", "#a9c077")
def tuft(c, x, y, k, R, n=5): blades(c, x, y, k, R, G_[1:], n, 4)
def branch():                                           # 1040 x 120. 막대 홈은 가운데 높이 60, x 84~1004
    c = C(1040, 120, 21, 1.5, 2); R = random.Random(4)
    for q in ([(60, 58), (24, 44), (6, 20)], [(980, 58), (1014, 40), (1034, 12)], [(1000, 62), (1026, 74), (1037, 98)], [(906, 44), (934, 22), (968, 12)], [(210, 46), (232, 24), (262, 14)], [(742, 78), (762, 96), (790, 104)]): c.br(q, 15, 3)
    for q in ([(1012, 42), (1008, 22), (1016, 6)], [(934, 23), (930, 10), (936, 2)], [(233, 25), (228, 12), (232, 4)]): c.br(q, 7, 2)
    top = [(30, 40), (150, 33), (300, 36), (460, 32), (640, 36), (800, 32), (930, 36), (1012, 42)]; bot = [(1016, 76), (900, 86), (760, 83), (600, 88), (430, 84), (280, 88), (140, 84), (30, 80)]; c.fill(top+[(1026, 58)]+bot+[(18, 60)], DK)
    c.stroke([(120, 38), (330, 41), (520, 37), (700, 40)], 4, DK2, a=.2); c.stroke([(980, 82), (820, 80), (640, 84)], 4, DK2, a=.2)
    for x, y, l, w, a, q in ((262, 14, 26, 8, -20, 2), (240, 20, 22, 7, 62, 1), (968, 12, 26, 8, -8, 2), (948, 18, 22, 7, 70, 1), (1034, 12, 24, 8, -60, 2), (1016, 6, 20, 6, -110, 1), (790, 104, 24, 7, 10, 2), (772, 100, 20, 6, 74, 1), (1037, 98, 20, 6, 60, 2)): leaf(c, x, y, l, w, a, G_[q], G_[0])
    for x, k in ((340, .62), (372, .5), (690, .6), (724, .72), (858, .5)): tuft(c, x, 37, k, R)
    [c.br([(x, 82), (x+1, 82+l*.6), (x-1, 82+l)], 4, 1.2, G_[1]) for x, l in ((300, 18), (308, 26), (317, 16), (846, 22), (855, 14), (640, 14))]
    shroom(c, 884, 40, .82); shroom(c, 902, 42, .56); return c
def sign():                                             # 300 x 150. 위쪽 28은 줄
    c = C(300, 150, 22, 1.2, 3)
    for x in (64, 236): c.stroke([(x, 0), (x+(1 if x < 150 else -1), 20), (x, 42)], 6, "#8a7358", a=1, b=1); c.fill(ell(x, 42, 6), "#8a7358")
    c.fill([(12, 34, 1), (90, 30), (180, 33), (287, 29, 1), (292, 70), (286, 104), (290, 137, 1), (200, 141), (110, 137), (14, 142, 1), (9, 106), (14, 70)], DK); c.stroke([(26, 128), (110, 126), (200, 130), (272, 126)], 4, DK2, a=.2); c.stroke([(28, 46), (120, 43), (214, 46)], 4, DK2, a=.2)
    [c.stroke([(x, 48), (x+4, 54)], 7, "#50666a", a=1, b=1) for x in (28, 266)]; R = random.Random(9); tuft(c, 262, 36, .66, R); tuft(c, 40, 38, .5, R, 4); shroom(c, 28, 140, .001) if False else None; leaf(c, 288, 128, 24, 7, 24, G_[2], G_[0]); leaf(c, 284, 134, 20, 6, 80, G_[1], G_[0]); return c
def level():                                            # 180 x 180. 잎 고리 + 짙은 원
    c = C(180, 180, 23, 1.0, 3); R = random.Random(2)
    for j, (r, l, w, col, n, tw) in enumerate(((58, 32, 10, G_[0], 13, 34), (56, 30, 9, G_[1], 13, 26), (54, 24, 7, G_[2], 13, 40))): [leaf(c, 90+math.cos(math.radians(a))*r, 90+math.sin(math.radians(a))*r, l*R.uniform(.85, 1.1), w, a+tw, col, G_[0] if j else None) for a in (i*360/n+j*9 for i in range(n))]
    c.fill(ell(90, 90, 62), DK); c.rim(ell(90, 90, 54), 3.5, "#6f8a7c", 1); [c.fill(ell(90+math.cos(a)*66, 90+math.sin(a)*66, 5), RED) for a in (-.7, -.52, 2.5)]; return c
def shine(): c = C(96, 24, 24, .4, 4); c.stroke([(6, 12), (48, 11), (90, 12)], 9, "#ffffff", a=.6, b=.4); return c
IT = {"hud_branch": branch, "hud_sign": sign, "hud_level": level}
def main():
    for n, f in IT.items(): f().image(K).save(f"{OUT}/{n}.png")
def text(d, s, x, y, z, col, font="DoHyeon-Regular", anchor="mm", out=0, oc=CREAM): d.text((x, y), s, font=ImageFont.truetype(os.path.join(H, "../../../Assets/_Project/Fonts/", font+".ttf"), z), fill=rgb(col), anchor=anchor, stroke_width=out, stroke_fill=rgb(oc))
def mock(bg, t, lv, xp, hp, kills, out):
    a = Image.open(bg).convert("RGB"); w = 1080/a.width; a = a.crop((0, 170, a.width, a.height)).resize((1080, round((a.height-170)*w)), Image.LANCZOS).convert("RGBA").crop((0, 0, 1080, 1100))
    def put(n, x, y, w_, h_): q = Image.open(f"{OUT}/{n}.png").resize((w_, h_), Image.LANCZOS); a.alpha_composite(q, (round(x-w_/2), round(y-h_/2)))
    d = ImageDraw.Draw(a); R = lambda b, r, c: d.rounded_rectangle(b, r, fill=rgb(c))
    put("hud_sign", 540, 137, 290, 145); put("hud_branch", 548, 66, 1040, 120); d = ImageDraw.Draw(a)
    R((112, 50, 1032, 82), 16, "#3f5a5c"); R((112, 50, 112+920*xp, 82), 16, "#74d3bd"); R((124, 55, 112+920*xp-12, 61), 3, "#c4f3e6")
    put("hud_level", 82, 88, 176, 176); d = ImageDraw.Draw(a); text(d, "Lv", 82, 60, 28, "#a9c077"); text(d, str(lv), 82, 98, 62, "#fff6dc", "BlackHanSans-Regular")
    text(d, t, 540, 152, 74, "#fff6dc", "BlackHanSans-Regular")
    R((176, 116, 382, 156), 20, DK); R((182, 122, 182+194*hp/100, 150), 14, RED); text(d, str(hp), 286, 136, 30, "#fff6dc")
    R((742, 114, 912, 158), 22, DK); text(d, str(kills), 846, 136, 36, "#fff6dc"); d.ellipse((776, 122, 804, 150), fill=rgb("#fff6dc"))
    d.ellipse((958, 98, 1042, 182), fill=rgb(DK)); R((984, 122, 994, 158), 3, "#fff6dc"); R((1006, 122, 1016, 158), 3, "#fff6dc")
    a.convert("RGB").save(out)
if __name__ == "__main__": main(); SP = sys.argv[1]; mock(SP+"/out_g2B/play_08_t170.png", "2:50", 20, .57, 78, 403, OUT+"/h1.png"); mock(SP+"/out_g2D/play_04_t75.png", "1:15", 9, .2, 100, 43, OUT+"/h2.png"); B = Image.new("RGB", (2180, 1100), "#888"); [B.paste(Image.open(f"{OUT}/h{i+1}.png"), (i*1100, 0)) for i in (0, 1)]; B.save(OUT+"/z.png")
