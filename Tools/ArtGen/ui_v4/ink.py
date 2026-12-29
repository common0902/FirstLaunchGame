"""원소 마법사 v4 「먹선」 화풍 도구. AI 이미지는 쓰지 않는다. 모든 그림은 점 좌표를 직접 찍어 그린다.
  먹선   : 붓처럼 굵기가 변한다. 빛(왼쪽 위) 쪽은 가늘고 그림자(오른쪽 아래) 쪽은 굵다. 손떨림이 있다
  그림자 : 회색 명암 대신 통검정 덩어리와 빗금
  색     : 한 그림에 죽인 색 2~3개. 채도 높은 색은 마법에만"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
INK = "#120e16"; OUT = "C:/AI/out/v4"; os.makedirs(OUT, exist_ok=True)
def rgb(c):
    if isinstance(c, str): c = c.lstrip("#"); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
    return tuple(c)
def mix(a, b, t): a, b = rgb(a), rgb(b); return tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))

# ---- 매끄러운 잡음 (손떨림·종이결)
_g = np.random.default_rng(7).random((64, 64))*2-1
def noise(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); i = np.floor(x).astype(int); j = np.floor(y).astype(int); u = x-i; v = y-j; u = u*u*(3-2*u); v = v*v*(3-2*v)
    f = lambda a, b: _g[b % 64, a % 64]
    return (f(i, j)*(1-u)+f(i+1, j)*u)*(1-v)+(f(i, j+1)*(1-u)+f(i+1, j+1)*u)*v

# ---- 곡선: 점을 지나는 부드러운 선. (x, y, 1)은 각진 모서리
def curve(pts, closed=False, step=3.0):
    n = len(pts); P = [np.array(p[:2], float) for p in pts]; C = [len(p) > 2 and bool(p[2]) for p in pts]; out = []
    for k in range(n if closed else n-1):
        p1, p2 = P[k], P[(k+1) % n]; p0 = P[k-1] if (closed or k > 0) else p1; p3 = P[(k+2) % n] if (closed or k+2 < n) else p2
        d = np.linalg.norm(p2-p1); m1 = np.zeros(2) if C[k] else (p2-p0)*.5; m2 = np.zeros(2) if C[(k+1) % n] else (p3-p1)*.5
        for m in (m1, m2):
            l = np.linalg.norm(m)
            if l > d*1.1 > 0: m *= d*1.1/l
        if C[k]: m1 = (p2-p1)*1.0
        if C[(k+1) % n]: m2 = (p2-p1)*1.0
        c = max(2, int(d/step)); t = np.linspace(0, 1, c, endpoint=False)[:, None]
        out.append((2*t**3-3*t**2+1)*p1+(t**3-2*t**2+t)*m1+(-2*t**3+3*t**2)*p2+(t**3-t**2)*m2)
    if not closed: out.append(P[-1][None])
    return np.concatenate(out)
def ell(cx, cy, rx, ry=None, rot=0, n=None):
    ry = ry or rx; n = n or max(16, int(rx+ry)); a = np.linspace(0, 2*math.pi, n, endpoint=False); r = math.radians(rot)
    x, y = np.cos(a)*rx, np.sin(a)*ry; return np.stack([cx+x*math.cos(r)-y*math.sin(r), cy+x*math.sin(r)+y*math.cos(r)], 1)
def poly(*p, step=4.0):                      # 직선 다각형 (손떨림을 위해 촘촘히 나눈다)
    out = []
    for k in range(len(p)):
        a, b = np.array(p[k], float), np.array(p[(k+1) % len(p)], float); c = max(1, int(np.linalg.norm(b-a)/step)); t = np.linspace(0, 1, c, endpoint=False)[:, None]; out.append(a+(b-a)*t)
    return np.concatenate(out)
def shape(s): return s if isinstance(s, np.ndarray) else curve(s, True)
def tf(p, dx=0, dy=0, rot=0, k=1, o=(0, 0), flip=False):
    p = shape(p).copy()-o; r = math.radians(rot)
    if flip: p[:, 0] *= -1
    return np.stack([(p[:, 0]*math.cos(r)-p[:, 1]*math.sin(r))*k, (p[:, 0]*math.sin(r)+p[:, 1]*math.cos(r))*k], 1)+o+(dx, dy)

class Canvas:
    def __init__(s, w, h, line=16, ss=3, seed=1, wob=1.6, light=(-.62, -.78), ink=INK):
        s.w, s.h, s.ss, s.line, s.wob, s.ink = w, h, ss, line, wob, ink; s.a = np.zeros((h*ss, w*ss, 4), np.float32); s.sd = seed*13.7; s.light = np.array(light); s.R = random.Random(seed); s.clip = None; s.ox = s.oy = 0
    # -- 기본 동작
    def _wob(s, p, amp=None):
        amp = s.wob if amp is None else amp
        if not amp: return p
        q = p/26.0+s.sd; e = p/9.0+s.sd*2; return p+np.stack([noise(q[:, 0], q[:, 1])*amp+noise(e[:, 0], e[:, 1])*amp*.35, noise(q[:, 0]+31, q[:, 1]+17)*amp+noise(e[:, 0]+5, e[:, 1]+9)*amp*.35], 1)
    def _pos(s, sh): return shape(sh)+(s.ox, s.oy)
    def _box(s, pts, pad):                                   # 픽셀 범위 (화면 밖은 자른다)
        k = s.ss; x0, y0 = np.floor((pts.min(0)-pad)*k).astype(int); x1, y1 = np.ceil((pts.max(0)+pad)*k).astype(int)+1
        return max(0, x0), max(0, y0), min(s.w*k, max(x1, 0)), min(s.h*k, max(y1, 0))
    def mask(s, *polys):
        ps = [p for p in polys if len(p) > 2]; x0, y0, x1, y1 = s._box(np.concatenate(ps), 1) if ps else (0, 0, 0, 0)
        if x1 <= x0 or y1 <= y0: return None
        im = Image.new("L", (x1-x0, y1-y0), 0); d = ImageDraw.Draw(im)
        for p in ps: d.polygon([(float(x), float(y)) for x, y in p*s.ss-(x0, y0)], fill=255)
        return np.asarray(im, np.float32)/255, slice(y0, y1), slice(x0, x1)
    def dots(s, p, r):
        x0, y0, x1, y1 = s._box(p, r.max()+1)
        if x1 <= x0 or y1 <= y0: return None
        im = Image.new("L", (x1-x0, y1-y0), 0); d = ImageDraw.Draw(im)
        for (x, y), q in zip(p*s.ss-(x0, y0), r*s.ss):
            if q > .15: d.ellipse((x-q, y-q, x+q, y+q), fill=255)
        return np.asarray(im, np.float32)/255, slice(y0, y1), slice(x0, x1)
    def put(s, M, col, op=1.0):
        if M is None: return
        m, sy, sx = M
        if s.clip is not None: m = m*s.clip[sy, sx]
        m = (m*op)[..., None]; c = np.array(rgb(col), np.float32)/255; a = s.a[sy, sx]; a[..., :3] = a[..., :3]*(1-m)+c*m; a[..., 3:] = a[..., 3:]*(1-m)+m
    # -- 채우기: 색만
    def fill(s, sh, col, op=1.0, wob=None): s.put(s.mask(s._wob(s._pos(sh), wob)), col, op)
    # -- 닫힌 도형의 먹 테두리: 그림자 쪽이 굵다
    def edge(s, sh, w=None, col=None, thin=.55, wob=None): s._edge(s._wob(s._pos(sh), wob), w, col, thin)
    def _edge(s, p, w=None, col=None, thin=.55):
        w = s.line if w is None else w; n = np.roll(p, -1, 0)-np.roll(p, 1, 0); l = np.linalg.norm(n, axis=1, keepdims=True)+1e-6; n = np.stack([n[:, 1], -n[:, 0]], 1)/l
        area = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])
        if area < 0: n = -n
        k = np.clip(-(n@s.light), -1, 1)*.5+.5; r = w*.5*(thin+(1.5-thin)*k**1.3)*(1+.16*noise(p[:, 0]/21+s.sd, p[:, 1]/21))
        q = np.concatenate([p, (p+np.roll(p, -1, 0))/2]); s.put(s.dots(q, np.concatenate([r, (r+np.roll(r, -1))/2])), col or s.ink)
    # -- 붓선: 양끝이 가늘어지는 선
    def stroke(s, pts, w, col=None, a=.15, b=.0, peak=.45, op=1.0, wob=None):
        p = s._wob((pts if isinstance(pts, np.ndarray) else curve(pts, step=1.5))+(s.ox, s.oy), wob); t = np.linspace(0, 1, len(p)); r = np.where(t < peak, a+(1-a)*np.sin(np.clip(t/max(peak, 1e-3), 0, 1)*math.pi/2), b+(1-b)*np.cos(np.clip((t-peak)/max(1-peak, 1e-3), 0, 1)*math.pi/2))*w/2
        s.put(s.dots(p, r), col or s.ink, op)
    # -- 부품: 테두리 + 색 + 그림자. inside(캔버스)에서 그린 것은 부품 안으로만 들어간다
    def part(s, sh, col, shade=None, off=(10, 8), inside=None, w=None, wob=None, grain=.05):
        p = s._wob(s._pos(sh), wob); s._edge(p, w); M = s.mask(p)
        if M is None: return
        m, sy, sx = M; s.put(M, col); old = s.clip; full = np.zeros((s.h*s.ss, s.w*s.ss), np.float32); full[sy, sx] = m if old is None else m*old[sy, sx]; s.clip = full
        if shade:
            q = Image.new("L", (m.shape[1], m.shape[0]), 0); ImageDraw.Draw(q).polygon([(float(x), float(y)) for x, y in s._wob(p-np.array(off), 1.2)*s.ss-(sx.start, sy.start)], fill=255); s.put((1-np.asarray(q, np.float32)/255, sy, sx), shade)
        if grain:
            g = s._grain(); a = s.a[sy, sx]; a[..., :3] = np.clip(a[..., :3]*(1+(g[sy, sx]*full[sy, sx]*grain)[..., None]), 0, 1)
        if inside: inside(s)
        s.clip = old
    def _grain(s):
        if not hasattr(s, "_gr"):
            y, x = np.mgrid[0:s.h, 0:s.w]; n = noise(x/3.1+s.sd, y/3.1)*.6+noise(x/11+s.sd, y/17)*.7; s._gr = np.asarray(Image.fromarray(n.astype(np.float32)).resize((s.w*s.ss, s.h*s.ss), Image.BILINEAR))
        return s._gr
    # -- 빗금: 경계선에서 한쪽으로 뻗는 가시 모양 획
    def hatch(s, pts, dx, dy, w=5, gap=9, col=None, jit=.35, op=1.0):
        p = curve(pts, step=1.0) if not isinstance(pts, np.ndarray) else pts; n = max(1, int(len(p)/gap))
        for k in range(n+1):
            q = p[min(len(p)-1, int(k*gap))]; j = 1+(s.R.random()-.5)*2*jit; e = q+np.array([dx, dy])*j; s.stroke([q, (q+e)/2+(s.R.random()-.5)*2, e], w*(.8+.4*s.R.random()), col, a=1, peak=.02, wob=.4, op=op)
    def cut(s, sh, k=1.0, wob=None):                         # 도려내기
        M = s.mask(s._wob(s._pos(sh), wob))
        if M is not None: s.a[M[1], M[2]] *= (1-M[0]*k)[..., None]
    def cutstroke(s, pts, w, k=1.0, a=.1, b=0, peak=.5):       # 마른 붓 자국: 획 모양으로 지운다
        p = s._wob(curve(pts, step=1.5)+(s.ox, s.oy)); t = np.linspace(0, 1, len(p)); r = np.where(t < peak, a+(1-a)*np.sin(np.clip(t/peak, 0, 1)*math.pi/2), b+(1-b)*np.cos(np.clip((t-peak)/(1-peak), 0, 1)*math.pi/2))*w/2; M = s.dots(p, r)
        if M is not None: s.a[M[1], M[2]] *= (1-M[0]*k)[..., None]
    def paste(s, im, cx, cy, size, rot=0, out=0, shadow=None):   # 이미 그린 그림을 붙인다. out=먹 테두리 굵기
        im = Image.open(f"{OUT}/{im}.png") if isinstance(im, str) else im; k = s.ss; a = np.asarray(im.convert("RGBA"), np.float32)/255; a[..., :3] *= a[..., 3:]; im = Image.fromarray((a*255+.5).astype(np.uint8), "RGBa")
        n = size*k/max(im.size); im = im.resize((max(1, round(im.width*n)), max(1, round(im.height*n))), Image.LANCZOS)
        if rot: im = im.rotate(rot, Image.BICUBIC, True)
        x, y = round((cx+s.ox)*k-im.width/2), round((cy+s.oy)*k-im.height/2); F = Image.new("RGBa", (s.w*k, s.h*k)); F.paste(im, (x, y)); a = np.asarray(F, np.float32)/255; al = a[..., 3]
        c = 1 if s.clip is None else s.clip; full = (slice(0, s.h*k), slice(0, s.w*k))
        if out:
            from scipy.ndimage import distance_transform_edt as D
            q = np.clip(out*k+.5-D(al < .5), 0, 1)
            if shadow: q = np.maximum(q, np.roll(q, (round(shadow[1]*k), round(shadow[0]*k)), (0, 1)))
            s.put((q,)+full, s.ink)
        m = (al*c)[..., None]; s.a[..., :3] = s.a[..., :3]*(1-m)+a[..., :3]*np.asarray(c)[..., None]; s.a[..., 3:] = s.a[..., 3:]*(1-m)+m
    def text(s, txt, x, y, size, col, font="BlackHanSans-Regular", out=0, shear=0.0, rough=1.0, drop=(0, 0), ink=None, track=0, shade=None):   # 가운데 (x, y). 가장자리를 거칠게 깎은 글자
        from PIL import ImageFont; from scipy.ndimage import gaussian_filter as G, distance_transform_edt as D
        k = s.ss; f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", font+".ttf"), int(size*k)); im = Image.new("L", (s.w*k, s.h*k), 0); d = ImageDraw.Draw(im); W = [f.getlength(c)+track*k for c in txt]; px = x*k-(sum(W)-track*k)/2
        b = f.getbbox(txt); py = y*k-(b[1]+b[3])/2
        for c, q in zip(txt, W): d.text((px, py), c, font=f, fill=255); px += q
        if shear: im = im.transform(im.size, Image.AFFINE, (1, shear, -shear*y*k, 0, 1, 0), Image.BICUBIC)
        a = np.asarray(im, np.float32)/255
        if rough: yy, xx = np.mgrid[0:s.h*k, 0:s.w*k]/k; a = np.clip((G(a, size*k*.008)+rough*(noise(xx/size*18+s.sd, yy/size*18)*.16+noise(xx/size*50, yy/size*50+s.sd)*.12)-.5)*size*k*.02+.5, 0, 1)
        full = (slice(0, s.h*k), slice(0, s.w*k))
        if out:
            q = D(a < .5); yy, xx = np.mgrid[0:s.h*k, 0:s.w*k]/k; o = np.clip(out*k*(1+.18*noise(xx/40+s.sd, yy/40))+.5-q, 0, 1)
            if any(drop):
                n = max(2, int(max(map(abs, drop)))); o = np.max([np.roll(o, (round(drop[1]*k*i/n), round(drop[0]*k*i/n)), (0, 1)) for i in range(n+1)], 0)
            s.put((o,)+full, ink or s.ink)
        s.put((a,)+full, col); return a, full
    def dots_tone(s, x0, y0, x1, y1, step=9, r0=0.5, r1=3.4, col=None, ang=35, op=1.0):   # 만화 망점: (x0,y0)->(x1,y1)로 갈수록 커진다
        d = np.array([x1-x0, y1-y0], float); L = np.hypot(*d); d /= L; c, q = math.cos(math.radians(ang)), math.sin(math.radians(ang)); R = int((s.w+s.h)/step)+2; P, A = [], []
        for i in range(-R, R):
            for j in range(-R, R):
                x, y = s.w/2+(i*c-j*q)*step, s.h/2+(i*q+j*c)*step
                if -step < x < s.w+step and -step < y < s.h+step:
                    t = ((x-x0)*d[0]+(y-y0)*d[1])/L
                    if t > 0: P.append((x, y)); A.append(r0+(r1-r0)*min(t, 1))
        if P: s.put(s.dots(np.array(P)+(s.ox, s.oy), np.array(A)), col or s.ink, op)
    def glow(s, cx, cy, r, col, k=1.0):                     # 빛 번짐 (그림 안에만, 가산)
        yy, xx = np.mgrid[0:s.h*s.ss, 0:s.w*s.ss]/s.ss; g = np.clip(1-np.hypot(xx-cx, yy-cy)/r, 0, 1)**2*k; c = np.array(rgb(col), np.float32)/255; s.a[..., :3] = np.clip(s.a[..., :3]+c*g[..., None]*s.a[..., 3:], 0, 1)
    def image(s, scale=1):
        a = s.a.copy(); al = np.clip(a[..., 3:], 0, 1); r = np.clip(a[..., :3], 0, 1)
        im = Image.fromarray((np.concatenate([r*0+r, al], -1)*255+.5).astype(np.uint8), "RGBa"); return im.resize((round(s.w*scale), round(s.h*scale)), Image.LANCZOS).convert("RGBA")
    def save(s, name): im = s.image(); im.save(f"{OUT}/{name}.png"); return im

def sheet(ims, path, cell=420, cols=4, bg="#4d5744", scale=None):
    ims = [Image.open(f"{OUT}/{i}.png") if isinstance(i, str) else i for i in ims]; rows = (len(ims)+cols-1)//cols; S = Image.new("RGB", (cols*cell, rows*cell), rgb(bg))
    for k, i in enumerate(ims):
        i = i.convert("RGBA")
        if scale: i = i.resize((max(1, int(i.width*scale)), max(1, int(i.height*scale))), Image.LANCZOS)
        else: i.thumbnail((cell-8, cell-8), Image.LANCZOS)
        S.paste(i, (k % cols*cell+(cell-i.width)//2, k//cols*cell+(cell-i.height)//2), i)
    S.save(path)
