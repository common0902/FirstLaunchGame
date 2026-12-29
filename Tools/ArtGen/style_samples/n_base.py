"""인디풍 샘플 9~12 공용: 손글씨 제목, 몰려드는 적의 자리, 거친 글자"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
_c = lambda x, y, a, b: [(x+math.cos(k/14*6.283-1.4)*a, y+math.sin(k/14*6.283-1.4)*b) for k in range(16)]
LT = {"원": [_c(34, 22, 17, 15), [(6, 49), (62, 45)], [(35, 48), (33, 66)], [(60, 58), (82, 56)], [(82, 4), (83, 70)], [(24, 72), (25, 93, 1), (88, 90)]],
      "소": [[(50, 10), (46, 30), (16, 54)], [(48, 28), (84, 52)], [(50, 56), (50, 80)], [(4, 82), (96, 78)]],
      "마": [[(12, 20), (15, 76, 1), (54, 73, 1), (53, 19, 1), (9, 21)], [(75, 4), (76, 95)], [(76, 46), (97, 44)]],
      "법": [[(13, 8), (15, 46)], [(50, 6), (50, 47)], [(15, 27), (50, 25)], [(14, 46), (51, 45)], [(59, 28), (80, 26)], [(80, 2), (81, 52)], [(24, 60), (26, 95)], [(80, 58), (80, 95)], [(25, 77), (80, 75)], [(25, 95), (81, 93)]],
      "사": [[(35, 12), (30, 44), (4, 80)], [(31, 40), (60, 76)], [(76, 4), (77, 95)], [(77, 46), (98, 44)]]}
def letters(txt, x, y, z, draw, gap=1.12, tilt=None):
    for k, ch in enumerate(txt):
        if ch == " ": x += z*.45; continue
        r = math.radians(tilt[k % len(tilt)]) if tilt else 0; c, s = math.cos(r), math.sin(r)
        for st in LT[ch]: draw([(x+((p[0]-50)*c-(p[1]-50)*s+50)*z/100, y+((p[0]-50)*s+(p[1]-50)*c+50)*z/100)+tuple(p[2:]) for p in st])
        x += z*gap
def horde(n, seed, hero=(540, 1040), r0=190, d=92, box=(10, 340, 1070, 1960), avoid=()):
    R = random.Random(seed); P = []; t = 0
    while len(P) < n and t < 40000:
        t += 1; x, y = R.uniform(box[0], box[2]), R.uniform(box[1], box[3]); q = math.hypot(x-hero[0], y-hero[1])
        if q < r0 or R.random() > min(1, (q-r0)/420+.10): continue
        if all(math.hypot(x-a, (y-b)*1.25) > d for a, b in P) and all(math.hypot(x-a, y-b) > r for a, b, r in avoid): P.append((x, y))
    return P
def RT(im, t, x, y, z, col, f="D", rot=0, rough=.5, a="mm", seed=0):    # 가장자리가 닳은 글자
    F = font(f, z*2); b = F.getbbox(t); L = Image.new("L", (b[2]+40, int(z*3))); ImageDraw.Draw(L).text((20, L.height/2), t, font=F, fill=255, anchor="lm"); m = np.asarray(L, np.float32)/255
    if rough: yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]; m = np.clip((G(m, z*.022)+rough*(noise(xx/z*9+seed, yy/z*9)*.22+noise(xx/z*24, yy/z*24+seed)*.16)-.5)*4+.5, 0, 1)
    s = Image.new("RGBA", L.size, rgb(col)+(0,)); s.putalpha(Image.fromarray((m*255).astype(np.uint8))); s = s.resize((s.width//2, s.height//2), Image.LANCZOS); w = s.width
    if rot: s = s.rotate(rot, Image.BICUBIC, True)
    if a == "lm": x += w/2-10
    im.paste(s, (round(x-s.width/2), round(y-s.height/2)), s)
def pair(n):
    W = Image.new("RGB", (1440, 1440)); [W.paste(Image.open(f"{S}/{n}_{q}.png").convert("RGB").resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, q in enumerate(("lobby", "battle"))]; W.save(f"{S}/s_{n}2.png")
def main(n, lobby, battle): [f() for q, f in (("lobby", lobby), ("battle", battle)) if q in sys.argv[1:] or not {"lobby", "battle"} & set(sys.argv)]; pair(n)
