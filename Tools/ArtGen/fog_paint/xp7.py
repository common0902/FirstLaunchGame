"""경험치 보석 7차: 단순한 마름모 꼴은 그대로, 그림은 주인공의 불꽃처럼 붓 자국과 번지는 빛으로 칠한다"""
import sys, math, numpy as np; from PIL import Image, ImageDraw, ImageFilter
hx = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255; Q = 6
#       테(먹색에 물든)  바닥        몸통       밝은 면     속빛
COL = {"s": ("#173a3c", "#1f7f78", "#3fbfa4", "#a4ecca", "#fbfff0"), "m": ("#1b2f52", "#2a5fb0", "#4f9be8", "#aedcff", "#fbffff"), "l": ("#35234f", "#6a3da8", "#aa70e4", "#e2c0ff", "#fffaff")}
NM = {"s": ("xp_orb", 64), "m": ("xp_orb_mid", 96), "l": ("xp_orb_large", 128)}
def noise(n, c, seed): r = np.random.default_rng(seed).random((c, c)); return np.asarray(Image.fromarray((r*255).astype("uint8")).resize((n, n), Image.BICUBIC), float)/255-.5
def mask(n, pts, blur): m = Image.new("L", (n, n), 0); ImageDraw.Draw(m).polygon([(x*n, y*n) for x, y in pts], fill=255); return np.clip((np.asarray(m.filter(ImageFilter.GaussianBlur(blur*n)), float)/255-.42)*6, 0, 1)
def soft(n, pts, blur): m = Image.new("L", (n, n), 0); ImageDraw.Draw(m).polygon([(x*n, y*n) for x, y in pts], fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(blur*n)), float)/255
def gem(k, seed=3):
    N = NM[k][1]; n = N*Q; o, d, b, l, w = [hx(c) for c in COL[k]]; W, H = {"s": (.29, .41), "m": (.31, .42), "l": (.37, .42)}[k]; cx, cy = .5, .5
    dia = lambda s, dx=0, dy=0: [(cx+dx, cy+dy-H*s), (cx+dx+W*s*1.02, cy+dy-H*s*.10), (cx+dx+W*s*.06, cy+dy+H*s), (cx+dx-W*s, cy+dy-H*s*.04)]
    y, x = np.mgrid[0:n, 0:n]/(n-1.); wob = noise(n, 9, seed)*.020; gr = noise(n, 40, seed+1)*.10+noise(n, 15, seed+2)*.10
    out = mask(n, dia(1), .016); inn = mask(n, dia(.855), .014)
    sh = lambda a, s: np.roll(a, int(s*n), 1)
    idx = (np.clip((y+wob)*(n-1), 0, n-1).astype(int), np.clip((x+noise(n, 9, seed+5)*.020)*(n-1), 0, n-1).astype(int)); out, inn = out[idx], inn[idx]
    t = np.clip((y-(cy-H))/(2*H)+gr*.9, 0, 1)[..., None]; col = b*(1-t)+d*t                                       # 위가 밝고 아래로 깊어지는 몸통
    lf = soft(n, [(cx-.005, cy-H*.80), (cx+W*.05, cy+H*.80), (cx-W*.82, cy-H*.03)], .010)[idx]; lf = np.clip(lf*(1-.55*np.clip((y-cy)/H, 0, 1))+gr*.3*lf, 0, 1)[..., None]; col = col*(1-lf*.80)+l*lf*.80   # 빛 받는 왼쪽 면
    core = np.exp(-(((x-cx+W*.22)/(W*.34))**2+((y-cy+H*.20)/(H*.30))**2))[..., None]; col = col*(1-core*.85)+w*core*.85      # 속에서 번지는 빛
    bc = np.exp(-(((x-cx-W*.20)/(W*.30))**2+((y-cy-H*.46)/(H*.20))**2))[..., None]*.35; col = col*(1-bc)+l*bc               # 아래에서 되비치는 빛
    rgb = o*(1-inn[..., None])+col*inn[..., None]; a = out
    if k != "s": r = np.hypot((x-.5), (y-.5))/.5; g = np.clip(1-r, 0, 1)**1.7*.42; na = a+g*(1-a); rgb = (rgb*a[..., None]+b*(g*(1-a))[..., None])/np.maximum(na, 1e-4)[..., None]; a = na
    im = np.dstack([rgb*a[..., None], a]); im = np.asarray([np.asarray(Image.fromarray(im[..., i].astype("float32")).resize((N, N), Image.LANCZOS)) for i in range(4)]).transpose(1, 2, 0); A = np.clip(im[..., 3:], 0, 1); C = np.where(A > .003, im[..., :3]/np.maximum(A, .003), b)
    return Image.fromarray((np.dstack([np.clip(C, 0, 1), A])*255+.5).astype("uint8"), "RGBA")
if __name__ == "__main__":
    for k in NM: gem(k).save(f"{sys.argv[1]}/{NM[k][0]}.png")
    if len(sys.argv) > 2:
        b = Image.open(sys.argv[2]).convert("RGB").crop((60, 380, 660, 880)).resize((1200, 1000), Image.LANCZOS); px = {"s": .38*1.4*61, "m": .52*1.4*61, "l": .72*1.4*61}
        for k, x, y in [("s", 190, 250), ("s", 230, 290), ("s", 170, 310), ("s", 400, 120), ("s", 440, 150), ("m", 400, 300), ("m", 130, 130), ("l", 330, 430), ("s", 290, 120), ("s", 260, 400), ("l", 90, 400), ("m", 500, 260)]: im = gem(k); q = round(px[k]*2*9/10.5); im = im.resize((q, q), Image.LANCZOS); b.paste(im, (x*2-q//2, y*2-q//2), im)
        o = Image.new("RGB", (1200, 1300), "#a9c4b2"); o.paste(b, (0, 0)); [o.paste(z, (60+i*330, 1010), z) for i, z in enumerate([gem(k).resize((280, 280), Image.LANCZOS) for k in "sml"])]; o.save(sys.argv[3])
