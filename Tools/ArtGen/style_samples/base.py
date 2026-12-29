"""화풍 샘플 공용 도구. AI 이미지는 쓰지 않고 모든 그림을 좌표로 직접 그린다."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "ui_v4"))
from ink import *
from PIL import ImageFont, ImageFilter, ImageChops
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as EDT
S = "C:/AI/out/samples"; os.makedirs(S, exist_ok=True); FD = os.path.join(H, "..", "ui_v4", "fonts")
_f = {}
def font(n, z):
    k = (n, int(z))
    if k not in _f: _f[k] = ImageFont.truetype(os.path.join(FD, {"B": "BlackHanSans-Regular", "D": "DoHyeon-Regular"}[n]+".ttf"), int(z))
    return _f[k]
def T(im, t, x, y, z, col, f="D", a="mm", out=0, oc="#000000"): ImageDraw.Draw(im).text((x, y), t, font=font(f, z), fill=rgb(col), anchor=a, stroke_width=int(out), stroke_fill=rgb(oc))
def put(im, sp, x, y, w=None, h=None, foot=False, op=1.0, rot=0, flip=False):     # (x, y) 가운데 또는 발 위치
    if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    k = w/sp.width if w else h/sp.height if h else 1; sp = sp.resize((max(1, round(sp.width*k)), max(1, round(sp.height*k))), Image.LANCZOS)
    if rot: sp = sp.rotate(rot, Image.BICUBIC, True)
    if op < 1: sp.putalpha(sp.getchannel("A").point(lambda v: int(v*op)))
    im.alpha_composite(sp, (0, 0)) if False else im.paste(sp, (round(x-sp.width/2), round(y-(sp.height if foot else sp.height/2))), sp)
def trim(im, p=0): b = im.getbbox(); return im.crop((max(0, b[0]-p), max(0, b[1]-p), min(im.width, b[2]+p), min(im.height, b[3]+p)))
def sticker(im, w, col, sh=0):                        # 그림 바깥에 두르는 테두리
    P = int(w+sh+4); F = Image.new("RGBA", (im.width+2*P, im.height+2*P)); F.paste(im, (P, P)); a = np.asarray(F.getchannel("A"), np.float32)/255; o = np.clip(w+.5-EDT(a < .5), 0, 1)
    B = Image.new("RGBA", F.size, rgb(col)+(0,)); B.putalpha(Image.fromarray((np.maximum(o, a)*255).astype(np.uint8))); B.alpha_composite(F); return B
def drop(im, dx, dy, blur, op, col="#000000"):        # 뒤에 깔 그림자
    P = int(blur*3+max(abs(dx), abs(dy))+2); F = Image.new("RGBA", (im.width+2*P, im.height+2*P)); a = Image.new("L", F.size); a.paste(im.getchannel("A").point(lambda v: int(v*op)), (P+dx, P+dy)); a = a.filter(ImageFilter.GaussianBlur(blur)) if blur else a
    B = Image.new("RGBA", F.size, rgb(col)+(0,)); B.putalpha(a); B.alpha_composite(im, (P, P)); return B
def show(name, ims, cell=500, cols=4, bg="#8a9a6a"): sheet(ims, f"{S}/{name}.png", cell, cols, bg)
