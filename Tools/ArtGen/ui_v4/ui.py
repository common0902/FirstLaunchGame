"""UI 판·버튼·기호·로고·앱 아이콘. 비스듬히 잘린 먹색 판, 납작한 색, 둥근 알약과 광택 없음."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import *
import icons, chars
WH, BONE, OCH, OCH2 = "#ffffff", "#e8dfc6", "#dd9d30", "#92591c"
def cutrect(x0, y0, x1, y1, big, small): return poly((x0+big, y0), (x1-small, y0), (x1, y0+small), (x1, y1-big), (x1-big, y1), (x0+small, y1), (x0, y1-small), (x0, y0+big), step=3)
def plate(w, h, fill, big, border, line=None, lineop=.25, top=None, seed=1, m=5):
    c = Canvas(w, h, line=border, ss=4, seed=seed, wob=.7); p = cutrect(m, m, w-m-2, h-m-3, big, 7); c.edge(p, border, thin=.8); c.fill(p, fill)
    if top: c.fill(tf(cutrect(m+3, m+3, w-m-5, m+big+8, big-2, 5), 0, 0), top)
    if line: q = cutrect(m+9, m+9, w-m-11, h-m-12, big-3, 5); c.a0 = c.a.copy(); c.edge(q, 2.6, line, thin=1); c.a = c.a0*(1-lineop)+c.a*lineop
    return c
def button(a, b, hi):
    c = Canvas(220, 168, line=11, ss=4, seed=3, wob=.8); p = poly((20, 12), (211, 8), (201, 148), (9, 152), step=3); c.edge(tf(p, 0, 4), 13, thin=.9); c.edge(p, 11, thin=.9); c.fill(p, b); c.fill(poly((20, 12), (211, 8), (203, 124), (12, 128), step=3), a); c.stroke([(30, 24), (100, 21), (198, 19)], 6, hi, a=1, b=1); c.stroke([(28, 26), (26, 60), (24, 84)], 5, hi, a=1, b=0, peak=.1); return c
def W(draw, seed=1, line=8, w=96): c = Canvas(w, w, line=line, ss=4, seed=seed, wob=.7); draw(c); return c
def g_pause(c): c.fill(poly((24, 18), (42, 17), (41, 79), (22, 80)), WH); c.fill(poly((56, 17), (75, 16), (73, 80), (55, 79)), WH)
def g_gear(c):
    for a in range(0, 360, 45): c.fill(tf(poly((-9, -45), (9, -45), (12, -28), (-12, -28)), 48, 48, a), WH)
    c.fill(ell(48, 48, 32), WH); c.cut(ell(48, 48, 13))
def g_sound(c): c.fill(poly((10, 36), (26, 35), (48, 15), (48, 81), (26, 61), (10, 60)), WH); c.stroke([(60, 34), (68, 48), (60, 62)], 9, WH, a=1, b=1); c.stroke([(72, 22), (86, 48), (72, 74)], 9, WH, a=1, b=1)
def g_music(c): c.stroke([(35, 74), (36, 18)], 9, WH, a=1, b=1); c.stroke([(76, 64), (77, 12)], 9, WH, a=1, b=1); c.fill(poly((32, 14), (81, 7), (81, 26), (32, 33)), WH); c.fill(ell(26, 74, 15, 12, -15), WH); c.fill(ell(67, 65, 15, 12, -15), WH)
def g_vib(c): p = poly((34, 14), (63, 13), (62, 83), (33, 82)); c.fill(p, WH); c.cut(poly((42, 25), (55, 24), (54, 64), (41, 64))); [c.stroke(z, 8, WH, a=1, b=1) for z in ([(20, 32), (15, 48), (20, 64)], [(76, 32), (81, 48), (76, 64)])]
def g_close(c): c.stroke([(20, 20), (48, 49), (77, 78)], 18, WH, a=.9, b=.8); c.stroke([(76, 19), (49, 48), (19, 77)], 18, WH, a=.9, b=.8)
def g_check(c): c.stroke([(17, 50), (38, 74)], 18, WH, a=.8, b=1); c.stroke([(38, 74), (54, 44), (81, 19)], 18, WH, a=1, b=.6, peak=.1)
def g_chev(c): c.fill(poly((28, 12), (46, 12), (76, 48), (46, 84), (28, 84), (54, 48)), WH)
def g_plus(c): c.fill(poly((39, 14), (57, 13), (56, 82), (39, 83)), WH); c.fill(poly((13, 40), (83, 38), (83, 56), (13, 57)), WH)
def g_swap(c): c.stroke([(20, 34), (50, 32)], 11, WH, a=1, b=1); c.fill(poly((48, 14), (82, 32), (48, 51)), WH); c.stroke([(76, 66), (46, 64)], 11, WH, a=1, b=1); c.fill(poly((48, 47), (14, 65), (48, 83)), WH)
def g_clock(c): c.fill(ell(48, 50, 39), WH); c.cut(ell(48, 50, 29)); c.fill(poly((38, 3), (58, 3), (56, 13), (40, 13)), WH); c.stroke([(48, 52), (48, 30)], 8, WH, a=1, b=1); c.stroke([(48, 51), (63, 58)], 8, WH, a=1, b=1)
def g_star(c): c.fill(poly(*[(48+math.sin(k*math.pi/5)*(44 if k % 2 == 0 else 19), 51-math.cos(k*math.pi/5)*(44 if k % 2 == 0 else 19)) for k in range(10)], step=3), WH)
def g_skull(c): c.fill([(48, 8), (74, 14), (87, 38), (82, 60), (68, 66, 1), (68, 86, 1), (29, 87, 1), (28, 66, 1), (14, 60), (9, 38), (22, 14)], WH); c.cut([(20, 40), (32, 34), (43, 42), (40, 56), (26, 58)]); c.cut([(76, 40), (64, 34), (53, 42), (56, 56), (70, 58)]); c.cut(poly((48, 56), (54, 68), (42, 68))); [c.cutstroke([(x, 74), (x, 90)], 5, a=1, b=1) for x in (40, 50, 59)]
def heart96(): c = Canvas(192, 192, line=16, ss=3, seed=4, wob=1); icons.heart(c, k=1.12); return c.image(.5)
def disc(): c = Canvas(192, 192, line=12, ss=3, seed=5, wob=1.3); p = cutrect(11, 11, 179, 178, 34, 14); c.edge(p, 15, thin=.8); c.fill(p, WH); return c
def disc_line(): c = Canvas(192, 192, line=12, ss=3, seed=5, wob=1.3); c.edge(cutrect(25, 25, 165, 164, 29, 10), 8, WH, thin=.9); return c
def pill(): c = Canvas(96, 64, line=5, ss=4, seed=6, wob=.5); p = poly((19, 5), (91, 5), (77, 58), (5, 58), step=3); c.edge(p, 7, thin=.9); c.fill(p, WH); return c
def band():
    c = Canvas(512, 128, line=6, ss=2, seed=7, wob=1.6); c.fill(poly((36, 16), (506, 10), (476, 110), (6, 116)), WH)
    for y, x0, x1 in ((8, 60, 380), (122, 120, 470), (118, 30, 200)): c.stroke([(x0, y), ((x0+x1)/2, y-2), (x1, y)], 6, WH, a=.2)
    for x in (22, 38): c.cutstroke([(x+20, 14), (x+4, 64), (x-10, 118)], 5)
    for x in (476, 460): c.cutstroke([(x+22, 10), (x+8, 60), (x-6, 116)], 5)
    return c
def barback(): c = Canvas(88, 44, line=4, ss=4, seed=8, wob=.4); c.fill(poly((9, 1), (87, 1), (79, 43), (1, 43)), INK); c.fill(poly((13, 6), (81, 6), (75, 38), (7, 38)), "#3b3642"); return c
def barfill(): c = Canvas(72, 34, line=4, ss=4, seed=9, wob=.3); p = poly((7, 0), (72, 0), (65, 34), (0, 34)); c.fill(p, "#c4c4c4"); c.fill(poly((7, 0), (72, 0), (67, 21), (2.5, 21)), WH); return c
def tabbar():
    c = Canvas(64, 220, line=4, ss=2, wob=0); c.fill(poly((-2, 8), (66, 8), (66, 222), (-2, 222)), "#221e29"); c.fill(poly((-2, 0), (66, 0), (66, 10), (-2, 10)), INK); c.fill(poly((-2, 14), (66, 14), (66, 17), (-2, 17)), "#57505f"); return c
def tabon():
    c = Canvas(200, 220, line=9, ss=3, seed=11, wob=.7); p = poly((22, 8), (192, 8), (188, 230), (10, 230), step=3); c.edge(p, 13, thin=.9); c.fill(p, "#4a4354"); c.fill(poly((22, 8), (192, 8), (191, 26), (21, 26), step=3), OCH); c.fill(poly((21, 26), (191, 26), (191, 31), (21, 31), step=3), INK); return c
def shadow(): c = Canvas(168, 168, line=4, ss=3, wob=.8); c.fill(cutrect(49, 44, 137, 135, 26, 8), "#000000"); return c
def outline(): c = Canvas(96, 96, line=5, ss=4, wob=.6); c.edge(cutrect(5, 5, 90, 90, 20, 6), 6, WH, thin=1); return c
def rounded(): c = Canvas(96, 96, line=5, ss=4, wob=.6); c.fill(cutrect(1, 1, 95, 95, 20, 6), WH); return c
def rays():
    """만화 집중선"""
    c = Canvas(768, 768, line=4, ss=2, seed=12, wob=0); R = random.Random(12); a = 0
    while a < 360:
        w = R.uniform(.7, 4.4); r0 = R.uniform(120, 230); A = [math.radians(a-w/2), math.radians(a+w/2), math.radians(a)]; c.fill(np.array([(384+384*math.cos(A[0]), 384+384*math.sin(A[0])), (384+384*math.cos(A[1]), 384+384*math.sin(A[1])), (384+r0*math.cos(A[2]), 384+r0*math.sin(A[2]))]), WH); a += w*.5+R.uniform(1.4, 6)
    y, x = np.mgrid[0:1536, 0:1536]/2; d = np.hypot(x-384, y-384); c.a *= np.clip((384-d)/110, 0, 1)[..., None].astype(np.float32); return c
def rune():
    """손으로 그은 마법진: 원 셋 + 원소 셋을 뜻하는 삼각형 + 눈금"""
    c = Canvas(512, 512, line=6, ss=2, seed=13, wob=1.8); [c.edge(ell(256, 256, r), w, WH, thin=.7) for r, w in ((246, 9), (208, 5), (92, 5))]
    p = [(256+206*math.cos(math.radians(a-90)), 256+206*math.sin(math.radians(a-90))) for a in (0, 120, 240)]; c.edge(poly(*p, step=4), 6, WH, thin=.8); [c.edge(ell(256+r*math.cos(math.radians(a-90)), 256+r*math.sin(math.radians(a-90)), q), 4, WH, thin=.8) for a, r, q in ((60, 138, 40), (180, 138, 40), (300, 138, 40))]
    for i in range(24): a = math.radians(i*15); r = 224 if i % 2 else 214; c.stroke([(256+r*math.cos(a), 256+r*math.sin(a)), (256+240*math.cos(a), 256+240*math.sin(a))], 7, WH, a=1, b=1)
    for i in range(3): a = math.radians(i*120-90); c.fill(ell(256+206*math.cos(a), 256+206*math.sin(a), 13), WH)
    return c
def joybase():
    c = Canvas(280, 280, line=6, ss=2, seed=14, wob=1.2); c.fill(ell(140, 140, 132), INK, .34); c.edge(ell(140, 140, 126), 7, BONE, thin=.7)
    for a in range(0, 360, 90): c.part(tf(poly((0, -114), (17, -92), (-17, -92), step=3), 140, 140, a), BONE, None, w=6, grain=0)
    return c
def joyknob(): c = Canvas(140, 140, line=9, ss=3, seed=15, wob=1.2); c.part(ell(70, 68, 56), BONE, "#a89c80", (7, 9), lambda q: q.edge(ell(68, 64, 30), 5, "#a89c80", thin=.8), w=12, grain=0); return c
def logo():
    c = Canvas(900, 376, line=8, ss=2, seed=16, wob=2)
    # 먹으로 크게 쓸고 간 자국
    for q, w in (([(84, 262), (440, 230), (872, 196)], 232), ([(30, 330), (420, 316), (800, 288)], 84), ([(150, 128), (500, 112), (884, 104)], 70)): c.stroke(q, w, INK, a=.55, b=.25, peak=.35)
    for q, w in (([(700, 330), (800, 318), (884, 302)], 12), ([(10, 176), (60, 168), (150, 160)], 10), ([(560, 352), (700, 344), (850, 330)], 8)): c.stroke(q, w, INK, a=.3)
    a, f = c.text("마법사", 452, 238, 268, "#f3ead4", shear=.12, track=6, ink="#120e16"); old = c.clip; c.clip = a; c.dots_tone(300, 210, 300, 390, 11, .2, 6.4, OCH, op=1); c.clip = old
    p = poly((92, 18), (404, 8), (388, 106), (76, 116), step=3); c.edge(tf(p, 4, 7), 14); c.edge(p, 12); c.fill(p, OCH); c.fill(poly((92, 18), (404, 8), (402, 20), (90, 30), step=3), "#f2c468"); c.text("원소", 240, 63, 96, INK, shear=.12, track=8, rough=.8)
    for n, x, y, s in (("emblem_fire", 492, 58, 92), ("emblem_water", 594, 50, 92), ("emblem_grass", 696, 58, 92)): c.paste(n, x, y, s, 0, 3)
    return c
def appbg(w=1024):
    c = Canvas(1024, 1024, line=8, ss=2, seed=17, wob=2); c.fill(poly((-5, -5), (1030, -5), (1030, 1030), (-5, 1030)), "#a8321f"); R = random.Random(3); a = 0
    while a < 360:
        q = R.uniform(4, 11); r0 = R.uniform(150, 260); A = [math.radians(a), math.radians(a+q), math.radians(a+q/2)]; c.fill(np.array([(512+900*math.cos(A[0]), 520+900*math.sin(A[0])), (512+900*math.cos(A[1]), 520+900*math.sin(A[1])), (512+r0*math.cos(A[2]), 520+r0*math.sin(A[2]))]), "#e2792a"); a += q+R.uniform(4, 10)
    c.dots_tone(512, 420, 512, 1100, 26, 1, 13, INK, op=.75); return c
_wiz = lambda: chars.wizard(0, 5).image(4)            # 1920x2240
def app_icon(k=1.0):
    im = _wiz(); c = Canvas(1024, 1024, line=8, ss=2, seed=18); c.paste(im, 512+22*k, 512+300*k, 1720*k, 0, 14*k); return c
def appfull(): b = appbg(); f = app_icon(1.0); a = f.a; b.a = b.a*(1-a[..., 3:])+a; return b
IT = {"ui_panel": lambda: plate(128, 128, "#322d3a", 26, 9, BONE, .3), "ui_card": lambda: plate(128, 128, "#3f3949", 26, 10, BONE, .42, seed=2), "ui_card_gold": lambda: plate(128, 128, "#4a2a63", 26, 10, "#ffc64a", 1, seed=3), "ui_inset": lambda: plate(96, 96, "#1d1922", 16, 6, None, seed=4, m=3),
 "ui_button": lambda: button(OCH, OCH2, "#f6cf78"), "ui_button_blue": lambda: button("#4f7391", "#2b4359", "#8fb2c8"), "ui_button_red": lambda: button("#a83a34", "#64201f", "#d87a68"), "ui_button_off": lambda: button("#6a6470", "#3f3a45", "#8f8894"),
 "ui_pill": pill, "ui_band": band, "ui_bar_back": barback, "ui_bar_fill": barfill, "ui_disc": disc, "ui_disc_line": disc_line, "ui_round_line": lambda: W(lambda c: c.edge(poly((6, 5), (90, 4), (91, 91), (4, 92)), 7, WH, thin=.9), 2), "ui_tabbar": tabbar, "ui_tab_on": tabon, "ui_shadow": shadow, "ui_outline": outline, "ui_rounded": rounded,
 "ui_rays": rays, "ui_rune": rune, "ui_joy_base": joybase, "ui_joy_knob": joyknob, "ui_heart": heart96, "logo": logo, "app_icon": appfull, "app_icon_bg": lambda: appbg().image(432/1024), "app_icon_fg": lambda: app_icon(.66).image(432/1024),
 **{"ui_"+k: (lambda f=f, i=i: W(f, i+30)) for i, (k, f) in enumerate({"pause": g_pause, "gear": g_gear, "sound": g_sound, "music": g_music, "vibrate": g_vib, "close": g_close, "check": g_check, "chevron": g_chev, "plus": g_plus, "swap": g_swap, "clock": g_clock, "star": g_star, "skull": g_skull}.items())}}
def job(n): r = IT[n](); (r if isinstance(r, Image.Image) else r.image()).save(f"{OUT}/{n}.png")
if __name__ == "__main__":
    import time; from multiprocessing import Pool
    t = time.time(); names = [n for n in IT if len(sys.argv) < 2 or n in sys.argv[1:]]
    with Pool(4) as p: p.map(job, names, chunksize=1)
    print(len(names), round(time.time()-t, 1)); sheet(list(IT), OUT+"/s_ui.png", 230, 9, "#5d6473")
