"""화면 틀: 크림색 종이 판과 짙은 숲색. 손으로 오린 듯 가장자리가 살짝 흔들린다. 외곽선·광택 없음"""
import sys, os, importlib.util; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
import icons as IC
import chars as CH, scenes as SC
sys.modules["icons"] = IC; _s = importlib.util.spec_from_file_location("ui4", os.path.join(H, "..", "ui_v4", "ui.py")); U = importlib.util.module_from_spec(_s); _s.loader.exec_module(U); sys.path.insert(0, H)
W_ = "#ffffff"
def rr(x0, y0, x1, y1, r, n=10):                        # 둥근 네모
    p = []
    for cx, cy, a0 in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)): p += [(cx+r*math.cos(math.radians(a0+90*i/n)), cy+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return poly(*p, step=3)
def C(w, h, seed=1, wob=.9, ss=4): return Fog(w, h, seed=seed, ss=ss, wob=wob)
def paper(w, h, col, low, r, seed, lip=7, line=None):
    c = C(w, h, seed); c.fill(rr(1.5, 3, w-1.5, h-1.5, r), low); c.fill(rr(1.5, 1.5, w-1.5, h-1.5-lip, r), col)
    if line: c.rim(rr(8, 8, w-8, h-8-lip, r-6), 4, line, 1)
    return c
def button(col, low): c = C(220, 168, 3, 1.2); c.fill(rr(3, 12, 217, 165, 30), low); c.fill(rr(3, 3, 217, 151, 30), col); return c
def disc(): c = C(192, 192, 5, 1.6); c.fill(ell(96, 96, 92), W_); return c
def disc_line(): c = C(192, 192, 5, 1.6); c.rim(ell(96, 96, 89), 9, W_, 1); return c
def pill(): c = C(96, 64, 6, .5); c.fill(rr(1, 1, 95, 63, 30), W_); return c
def barback(): c = C(88, 44, 8, .4); c.fill(rr(0, 0, 88, 44, 21), W_); return c
def barfill(): c = C(72, 34, 9, .3); c.fill(rr(0, 0, 72, 34, 16), W_); return c
def band():
    c = C(512, 128, 7, 1.6, 2); c.stroke([(4, 66), (256, 62), (508, 66)], 112, W_, a=.35, b=.3, peak=.5); [c.stroke(p, 9, W_, a=.1) for p in ([(30, 8), (220, 5), (420, 10)], [(110, 122), (300, 124), (490, 118)])]; return c
def tabon(): c = C(240, 24, 11, .6); c.stroke([(4, 13), (120, 11), (236, 13)], 13, W_, a=.45, b=.35, peak=.5); return c
def tabbar(): c = C(64, 220, 4, 0, 2); c.fill(poly((-4, -4), (68, -4), (68, 224), (-4, 224)), DK, wob=0); return c
def shadow(): c = C(168, 168, 4, 0, 2); c.fill(rr(32, 32, 136, 136, 26), "#20413c"); im = c.image(); m = im.getchannel("A").filter(ImageFilter.GaussianBlur(9)); o = Image.new("RGBA", im.size, rgb("#20413c")+(0,)); o.putalpha(m); return o
def outline(): c = C(96, 96, 2, .5); c.rim(rr(5, 5, 91, 91, 24), 6, W_, 1); return c
def rounded(): c = C(96, 96, 2, .5); c.fill(rr(1, 1, 95, 95, 26), W_); return c
def fade_(): y = np.linspace(0, 1, 256)[:, None]; a = np.zeros((256, 16, 4), np.uint8); a[..., :3] = 255; a[..., 3] = (np.clip(y, 0, 1)**1.5*255+.5).astype(np.uint8); return Image.fromarray(a)
def vignette(): y, x = np.mgrid[0:128, 0:128]/63.5-1; d = np.clip((np.maximum(abs(x), abs(y))*.55+np.hypot(x, y)*.45-.52)/.62, 0, 1)**1.8; a = np.zeros((128, 128, 4), np.uint8); a[..., :3] = 255; a[..., 3] = (d*255+.5).astype(np.uint8); return Image.fromarray(a)
def rays():                                             # 숲으로 드는 햇살
    c = C(768, 768, 12, 0, 2); R = random.Random(5); a = 0
    while a < 360: w = R.uniform(7, 16); q = [math.radians(a), math.radians(a+w)]; c.fill(np.array([(384, 384), (384+390*math.cos(q[0]), 384+390*math.sin(q[0])), (384+390*math.cos(q[1]), 384+390*math.sin(q[1]))]), W_, R.uniform(.5, 1)); a += w+R.uniform(6, 14)
    y, x = np.mgrid[0:1536, 0:1536]/2; d = np.hypot(x-384, y-384); c.a *= (np.clip((378-d)/250, 0, 1)*np.clip(d/60, 0, 1))[..., None].astype(np.float32); return c
def rune():                                             # 풀잎과 가지로 엮은 고리
    c = C(512, 512, 13, 1.6, 2); c.rim(ell(256, 256, 236), 4, W_, 1); c.rim(ell(256, 256, 222), 2.5, W_, 1)
    for i in range(36): a = i*10; r = 236 if i % 2 else 222; leaf(c, 256+r*math.cos(math.radians(a)), 256+r*math.sin(math.radians(a)), 24, 6, a+(60 if i % 2 else 130), W_)
    return c
def joybase(): c = C(280, 280, 14, 1.4, 3); c.fill(ell(140, 140, 134), CREAM, .55); c.rim(ell(140, 140, 130), 6, DK, 1); [c.fill(tf([(0, -114, 1), (13, -96, 1), (-13, -96, 1)], 140, 140, a), DK) for a in (0, 90, 180, 270)]; return c
def joyknob(): c = C(140, 140, 15, 1.3); c.fill(ell(70, 70, 65), DK); c.fill(ell(70, 68, 44), "#33464b"); c.fill(ell(58, 54, 9, 7), "#5f7a78"); return c
LT = {"원": [(34, 22, 17, 15), [(6, 49), (62, 45)], [(35, 48), (33, 66)], [(60, 58), (82, 56)], [(82, 4), (83, 70)], [(24, 72), (25, 93, 1), (88, 90)]], "소": [[(50, 10), (46, 30), (16, 54)], [(48, 28), (84, 52)], [(50, 56), (50, 80)], [(4, 82), (96, 78)]],
      "마": [[(12, 20), (15, 76, 1), (54, 73, 1), (53, 19, 1), (9, 21)], [(75, 4), (76, 95)], [(76, 46), (97, 44)]], "법": [[(13, 8), (15, 46)], [(50, 6), (50, 47)], [(15, 27), (50, 25)], [(14, 46), (51, 45)], [(59, 28), (80, 26)], [(80, 2), (81, 52)], [(24, 60), (26, 95)], [(80, 58), (80, 95)], [(25, 77), (80, 75)], [(25, 95), (81, 93)]],
      "사": [[(35, 12), (30, 44), (4, 80)], [(31, 40), (60, 76)], [(76, 4), (77, 95)], [(77, 46), (98, 44)]]}
def letters(c, txt, x, y, z, w, col, gap, tilt):        # 붓펜으로 직접 쓴 제목 글자
    for k, ch in enumerate(txt):
        r = math.radians(tilt[k]); co, si = math.cos(r), math.sin(r); f = lambda p: (x+((p[0]-50)*co-(p[1]-50)*si+50)*z/100, y+((p[0]-50)*si+(p[1]-50)*co+50)*z/100)+tuple(p[2:])
        for st in LT[ch]:
            if isinstance(st, tuple): a = np.linspace(-1.8, 4.75, 24); st = [(st[0]+st[2]*math.cos(q), st[1]+st[3]*math.sin(q)) for q in a]
            c.stroke([f(p) for p in st], w, col, a=.62, b=.42, peak=.3)
        x += z*gap
def logo():
    c = C(900, 376, 16, 1.4, 3); letters(c, "원소마법사", 34, 128, 148, 19, DK, 1.165, (-2, 2, -1, 2, -2))
    for x, y, k in ((742, 128, .8),): pass
    [c.br([(x, y), (x+d, y-h)], 6, 1.5, MOSS[(x+d) % 3]) for x, y in ((102, 280), (398, 240), (700, 284)) for d, h in ((-9, 20), (0, 28), (9, 18))]; shroom(c, 846, 296, .95); shroom(c, 872, 300, .62); return c
def appbg():
    im = np.zeros((1024, 1024, 3), np.float32); y, x = np.mgrid[0:1024, 0:1024]; t = (y/1024)[..., None]; im[:] = np.array(rgb("#a9cbc3"))*(1-t)+np.array(rgb("#dfe6c8"))*t; g = (np.clip(1-np.hypot(x-512, y-470)/620, 0, 1)**1.3)[..., None]; im = im*(1-g)+np.array(rgb("#fff6d6"))*g; im = Image.fromarray(im.astype(np.uint8)); R = random.Random(4)
    for col, xs, w, bl in (("#b9d2c8", (60, 170, 300, 720, 850, 970), 44, 5), ("#8fb3a8", (20, 226, 806, 1000), 62, 2)):
        c = Fog(1024, 1024, seed=int(w), ss=1); [SC.tree(c, q, w, col, R, 3, 1060) for q in xs]; m = c.image().getchannel("A").filter(ImageFilter.GaussianBlur(bl)); im.paste(Image.new("RGB", im.size, rgb(col)), (0, 0), m)
    c = Fog(1024, 1024, seed=5, ss=1); c.fill([(-20, 900), (200, 866), (512, 892), (820, 860), (1044, 896), (1044, 1050, 1), (-20, 1050, 1)], DK); [c.br([(q, 896), (q+R.uniform(-20, 20), 890-R.uniform(30, 74))], 11, 2, DK) for q in range(0, 1030, 13)]; q = c.image(); im.paste(q, (0, 0), q); return im
def appfg(k=1.0):                                       # 불꽃 머리 마법사를 크게
    h = CH.hero("fire", 0, 6); w = round(1180*k); q = h.resize((w, round(w*h.height/h.width)), Image.LANCZOS); o = Image.new("RGBA", (1024, 1024)); o.alpha_composite(q.crop((0, 0, q.width, min(q.height, 1024))) if k == 1 else q.crop((0, 0, q.width, 1100)).crop((0, 0, q.width, 1024-150)), (round(512-w*.468), 40 if k == 1 else 150)); return o
def appfull(): b = appbg().convert("RGBA"); b.alpha_composite(appfg()); return b.convert("RGB")
P1, P2 = "#f6f2df", "#d9d9bd"
IT = {"ui_panel": lambda: paper(128, 128, P1, P2, 28, 1), "ui_card": lambda: paper(128, 128, "#faf6e6", "#d5d6ba", 28, 2, 9), "ui_card_gold": lambda: paper(128, 128, "#fff0c2", "#e0aa4c", 28, 3, 9, "#f0b04a"), "ui_inset": lambda: paper(96, 96, "#e2e7d1", "#e2e7d1", 24, 4, 0),
 "ui_button": lambda: button("#ee7a34", "#bf5524"), "ui_button_blue": lambda: button("#4f7f78", "#365c57"), "ui_button_red": lambda: button("#c9604a", "#994234"), "ui_button_off": lambda: button("#a3b2a6", "#83948a"),
 "ui_pill": pill, "ui_band": lambda: band().image(.5), "ui_bar_back": barback, "ui_bar_fill": barfill, "ui_disc": disc, "ui_disc_line": disc_line, "ui_round_line": outline, "ui_tabbar": tabbar, "ui_tab_on": tabon, "ui_shadow": shadow, "ui_outline": outline, "ui_rounded": rounded, "ui_fade": fade_, "ui_vignette": vignette,
 "ui_rays": rays, "ui_rune": rune, "ui_joy_base": joybase, "ui_joy_knob": joyknob, "ui_heart": lambda: (lambda c: (IC.I.heart(c, RED, "#9c4338", "#f0a48c", 1.12), c.image(.5))[1])(IC.D_(192, 192, seed=4)), "logo": logo, "app_icon": appfull, "app_icon_bg": lambda: appbg().resize((432, 432), Image.LANCZOS), "app_icon_fg": lambda: appfg(.62).resize((432, 432), Image.LANCZOS),
 **{"ui_"+k: (lambda f=f, i=i: (lambda c: (f(c), c)[1])(C(96, 96, i+30, .8))) for i, (k, f) in enumerate({"pause": U.g_pause, "gear": U.g_gear, "sound": U.g_sound, "music": U.g_music, "vibrate": U.g_vib, "close": U.g_close, "check": U.g_check, "chevron": U.g_chev, "plus": U.g_plus, "swap": U.g_swap, "clock": U.g_clock, "star": U.g_star, "skull": U.g_skull}.items())}}
def job(n): r = IT[n](); (r if isinstance(r, Image.Image) else r.image()).save(f"{OUT}/{n}.png")
if __name__ == "__main__": run(IT, "ui", 230, 9, "#8fb0a4")
