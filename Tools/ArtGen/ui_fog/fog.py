"""「안개 숲」 화풍 도구. AI 이미지는 쓰지 않는다. 모든 그림은 점 좌표로 직접 그린다.
  외곽선 없음 / 생물은 통째로 어둡게 / 바탕은 밝은 안개색 / 선명한 색은 마법에만"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.append(os.path.join(H, "..", "ui_v4"))
import ink; from ink import *
from PIL import ImageFilter, ImageFont, ImageChops
OUT = "C:/AI/out/fog"; ink.OUT = OUT; os.makedirs(OUT, exist_ok=True)
DK, DK2, DK3, EYE = "#243036", "#3b4c50", "#1b2429", "#fffbe8"
CREAM, FOG, MIST = "#f6f2dc", "#dfe8d6", "#eef2df"
RED, RED2 = "#c9604a", "#a83f33"; STEM = "#dfe6cf"; MOSS = ("#4e7350", "#6c8f52", "#86a860")
FIRE = ("#c94f22", "#ee7a34", "#ffbf55", "#fff3c8"); BLUE = ("#2f55b8", "#4b8bee", "#93d0ff", "#eefaff")
WATER = ("#24708f", "#3c9dbd", "#86d4e4", "#ecfcff"); GRASS = ("#3f6f42", "#69a04c", "#a9cf68", "#f4f8d4")
class Fog(Canvas):
    def __init__(s, w, h, line=3, **k): super().__init__(w, h, line=line, wob=k.pop("wob", .9), ink=k.pop("ink", DK), **k)
    def _edge(s, *a, **k): pass                        # 이 화풍에는 외곽선이 없다
    def rim(s, sh, w, col, thin=1.0): Canvas._edge(s, s._wob(s._pos(sh)), w, col, thin)    # 고리·테두리가 꼭 필요할 때만
    def part(s, sh, col, shade=None, off=(10, 8), inside=None, w=None, wob=None, grain=.10): super().part(sh, col, shade, off, inside, 0, None, grain)
    def br(s, pts, w0, w1, col=None):                  # 뿌리 쪽이 굵고 끝이 가는 가지
        p = s._wob(curve(pts, step=1.0)+(s.ox, s.oy)); s.put(s.dots(p, np.linspace(w0, w1, len(p))/2), col or s.ink)
def fade(im, y0, col, k=.55):                          # 발치가 안개에 잠긴다
    a = np.asarray(im, np.float32).copy(); h = a.shape[0]; t = np.clip((np.arange(h)/h-y0)/(1-y0), 0, 1)[:, None, None]*k; a[..., :3] = a[..., :3]*(1-t)+np.array(rgb(col))*t; return Image.fromarray(a.astype(np.uint8))
def leaf(c, x, y, l, w, rot, col, vein=None):
    c.fill(tf([(0, 0, 1), (l*.35, -w), (l, 0, 1), (l*.35, w)], x, y, rot), col)
    if vein: a = math.radians(rot); c.stroke([(x, y), (x+math.cos(a)*l*.84, y+math.sin(a)*l*.84)], max(1.4, w*.16), vein, a=1, b=.2, wob=0)
def shroom(c, x, y, k, col=RED): c.br([(x, y), (x+2, y-26*k)], 7*k, 6*k, STEM); c.part(tf([(-19, 4, 1), (-12, -14), (0, -20), (13, -13), (20, 4, 1)], x+2, y-26*k, 0, k), col)
def blades(c, x, y, k, R, cols=MOSS, n=5, w=5):
    for u in range(n): t = u-(n-1)/2; c.br([(x+t*3*k, y+4), (x+t*5*k, y-10*k), (x+t*9*k+R.uniform(-2, 2), y-(26-abs(t)*4+R.uniform(0, 8))*k)], w*k, 1.2, cols[u % len(cols)])
def square(im, px, cx, foot, k, fy=.9):                # 발 위치를 정사각 그림의 아래 10%에 맞춘다
    a = np.asarray(im.convert("RGBA"), np.float32)/255; a[..., :3] *= a[..., 3:]; r = Image.fromarray((a*255+.5).astype(np.uint8), "RGBa").resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS); S = Image.new("RGBa", (px, px)); S.paste(r, (round(px/2-cx*k), round(px*fy-foot*k))); return S.convert("RGBA")
def run(items, sheetname, cell=300, cols=6, bg="#c3d6c2", n=4):
    import time; from multiprocessing import Pool
    t = time.time(); names = [q for q in items if len(sys.argv) < 2 or any(q.startswith(a) for a in sys.argv[1:])]
    with Pool(n) as p: p.map(sys.modules["__main__"].job, names, chunksize=1)
    print(sheetname, len(names), round(time.time()-t, 1)); sheet([i for i in items if os.path.exists(f"{OUT}/{i}.png")], f"{OUT}/s_{sheetname}.png", cell, cols, bg)
