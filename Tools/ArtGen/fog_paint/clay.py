"""입체로 빚어 붓으로 칠하는 도구. AI 그림은 쓰지 않는다.
  1) 거리 함수로 모양을 빚고  2) 빛·그늘·모서리를 구해  3) 재질마다 정한 다섯 색으로 칠하고  4) 붓결 필터로 마무리한다
  빛은 왼쪽 위의 따뜻한 빛, 오른쪽 뒤의 안개빛 두 개뿐이다 (타이틀 화면과 같은 규칙)"""
import torch, math, numpy as np, os
from PIL import Image
D = "cuda" if torch.cuda.is_available() else "cpu"; OUT = "C:/AI/out/p3d"
_C = {}
def T(*a):                                              # 같은 상수를 매번 그래픽카드로 보내지 않는다
    k = tuple(float(x) for x in a); v = _C.get(k)
    if v is None: v = _C[k] = torch.tensor(k, device=D, dtype=torch.float32)
    return v
def rgb(h): h = h.lstrip("#"); return [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
lin = lambda c: c**2.2
# ---------- 모양 ----------
def ln(v): return torch.sqrt((v*v).sum(-1)+1e-12)
def sub(p, *c): return p-T(*c)
def rot(p, ax, deg):                                    # 물체를 ax 축으로 deg도 돌린다 (점은 거꾸로 돌린다)
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); x, y, z = p.unbind(-1)
    return torch.stack({"x": (x, c*y+s*z, -s*y+c*z), "y": (c*x-s*z, y, s*x+c*z), "z": (c*x+s*y, -s*x+c*y, z)}[ax], -1)
def box(p, b, r=0.0): q = p.abs()-T(*b)+r; return ln(q.clamp(min=0))+q.amax(-1).clamp(max=0)-r
def sph(p, r): return ln(p)-r
def ell(p, r): r = T(*r); k0 = ln(p/r); k1 = ln(p/(r*r)); return k0*(k0-1)/k1
def cap(p, a, b, ra, rb=None):                          # 끝마다 굵기가 다른 둥근 막대
    a, b = T(*a), T(*b); rb = ra if rb is None else rb; ba = b-a; t = (((p-a)*ba).sum(-1)/(ba*ba).sum()).clamp(0, 1); return ln(p-a-t[..., None]*ba)-(ra+(rb-ra)*t)
def cyl(p, r, h, e=0.0, ax="y"):                        # 모서리를 e만큼 굴린 원기둥
    i = "xyz".index(ax); o = [j for j in range(3) if j != i]; d = torch.stack([torch.sqrt(p[..., o[0]]**2+p[..., o[1]]**2+1e-12)-r+e, p[..., i].abs()-h+e], -1); return d.amax(-1).clamp(max=0)+ln(d.clamp(min=0))-e
def torus(p, R, r, ax="y"): i = "xyz".index(ax); o = [j for j in range(3) if j != i]; q = torch.sqrt(p[..., o[0]]**2+p[..., o[1]]**2+1e-12)-R; return torch.sqrt(q*q+p[..., i]**2+1e-12)-r
def smin(a, b, k): h = (k-(a-b).abs()).clamp(min=0)/k; return torch.minimum(a, b)-h*h*k*.25
def smax(a, b, k): return -smin(-a, -b, k)
def u(*d): return torch.stack(d).amin(0)
def su(k, *d):
    r = d[0]
    for x in d[1:]: r = smin(r, x, k)
    return r
def tube(p, pts, r0, r1=None, k=.02, n=None, rf=None):  # 점을 지나는 굽은 막대
    q = spline(pts, n or max(6, len(pts)*4)); m = len(q)-1; r1 = r0 if r1 is None else r1; rf = rf or (lambda t: r0+(r1-r0)*t); d = None
    for i in range(m): e = cap(p, q[i], q[i+1], rf(i/m), rf((i+1)/m)); d = e if d is None else smin(d, e, k)
    return d
def spline(P, n):                                       # 캣멀롬 곡선
    P = np.array(P, float); P = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); m = len(P)-3; o = []
    for t in np.linspace(0, m-1e-6, n+1): i = int(t); f = t-i; a, b, c, d = P[i:i+4]; o.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return [tuple(x) for x in o]
def near(p, bd, f, m=.14):                                # 가까운 점에서만 비싼 모양을 계산한다
    d = bd+m*.8; i = torch.nonzero(bd < m)[:, 0]
    if len(i): d = d.clone(); d[i] = f(p[i])
    return d
# ---------- 얼룩 ----------
def h3(i): i = i.long(); n = (i[..., 0]*374761393+i[..., 1]*668265263+i[..., 2]*1440662683) & 0x7fffffff; n = ((n ^ (n >> 13))*1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff).float()/65535
def vn(p):                                              # 부드러운 잡음 -1~1
    i = torch.floor(p); f = p-i; f = f*f*(3-2*f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): w = (f[..., 0] if a else 1-f[..., 0])*(f[..., 1] if b else 1-f[..., 1])*(f[..., 2] if c else 1-f[..., 2]); o = o+w*h3(i+T(a, b, c))
    return o*2-1
def fbm(p, n=3): return sum(vn(p*2**i+i*17.3)*.5**i for i in range(n))/1.6
# ---------- 재질: 가장 짙은 그늘 - 그늘 - 본색 - 밝은 곳 - 빛 ----------
REG = []; STYLE = dict(flat=.8)
class M:
    def __init__(s, *c, metal=0.0, gloss=0.0, edge=.5, noise=.05, tex=None, glow=0.0, sharp=.55): s.c = torch.tensor([rgb(x) for x in c], device=D); s.metal, s.gloss, s.edge, s.noise, s.tex, s.glow, s.sharp = metal, gloss, edge, noise, tex, glow, sharp; s.id = len(REG); REG.append(s)
def ramp(c, v, sharp):
    k = STYLE["flat"]
    if k > 0:                                            # 색면: 네 경계에서만 짧게 섞인다
        x = v.clamp(0, 1)*4; i = (x-.0).floor().clamp(max=3); f = x-i; w = .5-.42*k; f = ss(.5-w, .5+w, f)[..., None]; i = i.long(); return c[i]*(1-f)+c[i+1]*f
    # v 0~1 → 다섯 색. sharp가 클수록 색 경계가 붓자국처럼 또렷하다
    x = v.clamp(0, 1)*4; i = x.floor().clamp(max=3); f = x-i; g = f*f*(3-2*f); g = g*g*(3-2*g); f = (f*(1-sharp)+g*sharp)[..., None]; i = i.long(); return c[i]*(1-f)+c[i+1]*f
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(((x-a)/(b-a)).clamp(0, 1))
KEY = T(-.50, .66, .80); KEY = KEY/KEY.norm(); RIM = T(.80, .34, -.55); RIM = RIM/RIM.norm()
def render(parts, mats=None, yaw=-28, pitch=20, size=(1152, 1056), scale=3.0, at=(0, .6, 0), fov=.16, bev=.016, key=None, rimc="#d8f0e2", rim=.55, cur=.03, ao_r=.5, chunk=260000, sh=.55):
    """parts(p) → [(거리, 재질 번호), …]. 반환: 색(선형 아님)·알파·깊이"""
    mats = REG if mats is None else mats; W, H = size; K = KEY if key is None else key/key.norm(); a, b = math.radians(yaw), math.radians(pitch)
    f = T(-math.sin(a)*math.cos(b), -math.sin(b), -math.cos(a)*math.cos(b)); r = T(math.cos(a), 0, -math.sin(a)); up = torch.linalg.cross(r, f)
    # 빛은 화면을 기준으로 둔다: 물체를 어느 쪽으로 돌려도 왼쪽 위에서 비춘다
    tw = lambda v: r*v[0]+up*v[1]-f*v[2]
    Lk, Lr = tw(K), tw(RIM); ys, xs = torch.meshgrid(torch.arange(H, device=D), torch.arange(W, device=D), indexing="ij"); sx = ((xs+.5)/W-.5).flatten()*scale*W/H; sy = -(((ys+.5)/H-.5).flatten())*scale; at = T(*at)
    img = torch.zeros(W*H, 3, device=D); al = torch.zeros(W*H, device=D); dep = torch.full((W*H,), 99., device=D); mid = torch.full((W*H,), -1, device=D, dtype=torch.long); nrm = torch.zeros(W*H, 3, device=D)
    def dist(p): return torch.stack([d for d, _ in parts(p)]).amin(0)
    for s in range(0, W*H, chunk):
        x, y = sx[s:s+chunk], sy[s:s+chunk]; o = at+r*x[:, None]+up*y[:, None]-f*6; d = f[None]+(r*x[:, None]+up*y[:, None])*fov/2; d = d/ln(d)[:, None]; o = o-(r*x[:, None]+up*y[:, None])*fov/2*6
        t = torch.full_like(x, 2.5); live = torch.arange(len(x), device=D); hit = torch.zeros(len(x), dtype=torch.bool, device=D)
        for k in range(150):
            q = dist(o[live]+d[live]*t[live][:, None]); t[live] += q*.82; h = q < 6e-4; hit[live[h]] = True; live = live[~h & (t[live] < 9.5)]
            if len(live) == 0: break
        g = torch.nonzero(hit)[:, 0]
        if len(g) == 0: continue
        for g in g.split(90000):
            p = o[g]+d[g]*t[g][:, None]; c, n, m = shade(p, d[g], parts, mats, dist, Lk, Lr, bev, rimc, rim, cur, ao_r, sh); img[s+g] = c; al[s+g] = 1; dep[s+g] = t[g]; mid[s+g] = m; nrm[s+g] = torch.stack([(n*r).sum(-1), (n*up).sum(-1), -(n*f).sum(-1)], -1)
    return dict(rgb=img.reshape(H, W, 3), a=al.reshape(H, W), z=dep.reshape(H, W), m=mid.reshape(H, W), n=nrm.reshape(H, W, 3))
def grad(dist, p, e):
    k = T(1, -1, -1), T(-1, -1, 1), T(-1, 1, -1), T(1, 1, 1); n = sum(v*dist(p+v*e)[:, None] for v in k); return n/ln(n)[:, None]
def shade(p, v, parts, mats, dist, Lk, Lr, bev, rimc, rim, cur, ao_r, sh):
    ps = parts(p); S = torch.stack([d for d, _ in ps]); m = torch.tensor([i.id if isinstance(i, M) else i for _, i in ps], device=D)[S.argmin(0)]
    n = grad(dist, p, bev); n0 = grad(dist, p, .002); n = n*.75+n0*.25; n = n/ln(n)[:, None]
    # 모서리(볼록)와 틈(오목)
    E = cur; c = sum(dist(p+T(*w)*E) for w in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))-6*dist(p); c = c/E
    # 구석 그늘
    ao = 0
    for i, (st, w) in enumerate(((.06, .9), (.14, .7), (.28, .5), (.5, .32))): st = st*ao_r/.5; ao = ao+((st-dist(p+n*st)).clamp(min=0)/st)*w
    ao = (1-ao*.62).clamp(.12, 1)
    # 부드러운 그림자
    t = torch.full((len(p),), .05, device=D); s = torch.ones(len(p), device=D)
    for _ in range(26): q = dist(p+n*.01+Lk*t[:, None]); s = torch.minimum(s, (7*q/t).clamp(min=0)); t = t+q.clamp(.03, .2)
    s = s.clamp(0, 1); s = s*s*(3-2*s)
    nl = (n*Lk).sum(-1); hv = Lk-v; hv = hv/ln(hv)[:, None]; nh = (n*hv).sum(-1).clamp(min=0); R = v-2*(v*n).sum(-1)[:, None]*n; fr = (1+(v*n).sum(-1)).clamp(0, 1); rl = (n*Lr).sum(-1).clamp(min=0); sky = n[:, 1]*.5+.5
    br = fbm(p*3.1, 3); fine = fbm(p*T(9., 9., 9.), 2); out = torch.zeros_like(p)
    for i in m.unique().tolist():
        M_ = mats[i]; g = torch.nonzero(m == i)[:, 0]
        if len(g) == 0: continue
        lit = (nl[g]*.5+.5)**1.15; val = lit*(1-sh+sh*s[g])*(.30+.70*ao[g])*1.02+(sky[g]-.5)*.10
        if M_.metal > 0:                                 # 금속: 하늘·땅이 비친 띠
            rr = (R[g]*Lk).sum(-1); up_ = R[g][:, 1]; band = .30+.42*ss(-.15, .55, up_)-.22*ss(-.75, -.1, -up_-.2)+.55*ss(.72, .97, rr); band = band+.16*ss(.1, .5, -up_)*ss(.2, .9, fr[g]); val = val*(1-M_.metal)+(band*(.35+.65*ao[g])*(1-sh*.6+sh*.6*s[g]))*M_.metal
        col = M_.c; extra = 0
        if M_.tex is not None: extra, tint = M_.tex(p[g], n[g])
        else: tint = None
        val = val+br[g]*M_.noise+fine[g]*M_.noise*.6+extra
        e = ss(.10, .55, c[g])*(.55+.45*ss(-.3, .5, fine[g]+br[g]*.5)); val = val+e*M_.edge*(.25+.75*ss(-.35, .5, nl[g]))*(.4+.6*s[g]); val = val-ss(.08, .6, -c[g])*.30
        k = ramp(col, val, M_.sharp)
        if tint is not None: k = k*tint
        if M_.gloss > 0: sp = ss(.90-.10*M_.gloss, .985, nh[g])*M_.gloss*s[g]; k = k+(T(1., .97, .86)-k)*sp[:, None]*.85
        if rim > 0: q = (rl[g]*ss(.35, .95, fr[g])*rim*(.4+.6*ao[g]))[:, None]; k = k+(T(*rgb(rimc))-k)*q
        if M_.glow > 0: k = k*(1-M_.glow)+M_.c[4]*M_.glow
        out[g] = k.clamp(0, 1)
    return out, n, m
def poly(p, N, h): return torch.stack([(p*T(*v)).sum(-1)/math.sqrt(sum(x*x for x in v))-d for v, d in zip(N, h)]).amax(0)
def crystal(p, r, l, n=6, tip=.75): A = [i*2*math.pi/n for i in range(n)]; return smax(poly(p, [(math.cos(a), 0, math.sin(a)) for a in A], [r]*n), poly(p, [(math.cos(a), tip*q, math.sin(a)) for a in A for q in (1, -1)], [l*tip/math.sqrt(1+tip*tip)]*(2*n)), .006)
def brill(p, r): N = [(math.cos(i*math.pi/4), .95, math.sin(i*math.pi/4)) for i in range(8)]+[(math.cos((i+.5)*math.pi/4), -1.05, math.sin((i+.5)*math.pi/4)) for i in range(8)]; return smax(poly(p, N, [r*.70]*16), p[..., 1]-r*.46, .004)
def leaf3(p, l, w, th=.03, bend=.25):                    # 잎: 뿌리 (0,0,0)에서 +y로 뻗는다
    x, y, z = p.unbind(-1); z = z+bend*(y/l)**2*l*.5-.10*x.abs(); t = (y/l).clamp(0, 1); ww = w*torch.sin(math.pi*t**.75).clamp(min=0)**.8; q = torch.stack([(x.abs()-ww).clamp(min=0), (y-l).clamp(min=0)+(-y).clamp(min=0), z], -1); return (ln(q)-th*(1-.4*t))*.8
# ---------- 마무리 ----------
import torch.nn.functional as F
def gauss(x, s):
    if s <= 0: return x
    r = max(1, int(s*3)); k = torch.exp(-(torch.arange(-r, r+1, device=D).float()**2)/(2*s*s)); k = k/k.sum(); C = x.shape[1]; x = F.conv2d(F.pad(x, (r, r, 0, 0), mode="replicate"), k.view(1, 1, 1, -1).expand(C, 1, 1, -1), groups=C); return F.conv2d(F.pad(x, (0, 0, r, r), mode="replicate"), k.view(1, 1, -1, 1).expand(C, 1, -1, 1), groups=C)
def kuwa(x, rad=5, q=8., N=8, aniso=1.0):
    """비등방 구와하라: 색 덩어리는 결을 따라 뭉개고 경계는 남긴다 (붓으로 민 느낌)"""
    g = (x[:, :3]*T(.3, .6, .1).view(1, 3, 1, 1)).sum(1, keepdim=True); g = F.pad(g, (1, 1, 1, 1), mode="replicate"); kx = T(-1, 0, 1, -2, 0, 2, -1, 0, 1).view(1, 1, 3, 3)/4; gx, gy = F.conv2d(g, kx), F.conv2d(g, kx.transpose(2, 3)); J = gauss(torch.cat([gx*gx, gy*gy, gx*gy], 1), 3.0); E, G_, F_ = J[:, 0], J[:, 1], J[:, 2]
    l = torch.sqrt((E-G_)**2+4*F_*F_+1e-12); l1, l2 = (E+G_+l)/2, (E+G_-l)/2; A = ((l1-l2)/(l1+l2+1e-6))*aniso; ph = torch.atan2(l1-E, F_+1e-9)+0; ph = torch.where(F_.abs() < 1e-9, torch.where(E >= G_, torch.full_like(E, math.pi/2), torch.zeros_like(E)), torch.atan2(-F_, l1-G_)+0) if False else .5*torch.atan2(2*F_, E-G_)+math.pi/2
    a = rad*(1+A).clamp(max=2.0); b = rad/(1+A); c, s = torch.cos(ph), torch.sin(ph); _, _, H, W = x.shape; yy, xx = torch.meshgrid(torch.arange(H, device=D).float(), torch.arange(W, device=D).float(), indexing="ij"); m = torch.zeros(N, x.shape[1], H, W, device=D); v = torch.zeros(N, 3, H, W, device=D); w = torch.zeros(N, 1, H, W, device=D); st = []
    for rr in (.25, .5, .75, 1.0):
        for k in range(int(16)): st.append((rr*math.cos((k+.5*(rr in (.5, 1.0)))*math.pi/8), rr*math.sin((k+.5*(rr in (.5, 1.0)))*math.pi/8), rr))
    st.append((0, 0, 0))
    for (dx, dy, rr) in st:
        ox, oy = c*dx*a-s*dy*b, s*dx*a+c*dy*b; gr = torch.stack([(xx+ox[0]+.5)/W*2-1, (yy+oy[0]+.5)/H*2-1], -1)[None]; z = F.grid_sample(x, gr, mode="bilinear", padding_mode="border", align_corners=False)[0]; th = math.atan2(dy, dx)
        for i in range(N):
            d = abs((th-i*2*math.pi/N+math.pi) % (2*math.pi)-math.pi); ww = 1/N if rr == 0 else math.exp(-(d/(math.pi/N))**2*.9)*math.exp(-rr*rr*1.2)
            if ww < .02: continue
            m[i] += z*ww; v[i] += z[:3]**2*ww; w[i] += ww
    m = m/w; v = (v/w-m[:, :3]**2).clamp(min=0).sum(1, keepdim=True); k = 1/(1+(255*torch.sqrt(v)/3)**(q*.5)); return (m*k).sum(0, keepdim=True)/k.sum(0, keepdim=True)
def finish(R, out=None, px=None, rad=5, line=0.0, linec="#2b1c20", grain=.03, glow=None, seed=1, sat=1.0, over=None):
    """붓결 필터 → 짙은 테두리(원하면) → 축소 → 종이 결"""
    a = R["a"][None, None]; x = R["rgb"].permute(2, 0, 1)[None]
    # 배경으로 번지지 않게 물체 색을 바깥으로 늘려 둔다
    y, w = x*a, a
    for s in (2, 4, 8, 16): b, bw = gauss(x*a, s), gauss(a, s); y = torch.where(w > .02, y, b/bw.clamp(min=1e-4)); w = torch.maximum(w, (bw > .002).float())
    y = torch.where(a > .5, x, y)
    if rad > 0: y = kuwa(y, rad)
    a = gauss(a, 1.0)
    if line > 0:
        o = (gauss(R["a"][None, None], line*.6) > .10).float(); o = gauss(o, 1.0); lc = T(*rgb(linec)).view(1, 3, 1, 1); y = y*a+lc*(1-a); a = torch.maximum(a, o)
    if over is not None: y, a = over(y, a)
    if sat != 1: g = (y*T(.3, .59, .11).view(1, 3, 1, 1)).sum(1, keepdim=True); y = (g+(y-g)*sat).clamp(0, 1)
    z = torch.cat([y*a, a], 1)
    if px: z = F.interpolate(z, size=(px[1], px[0]), mode="area") if z.shape[-1] % px[0] == 0 else F.interpolate(gauss(z, z.shape[-1]/px[0]*.35), size=(px[1], px[0]), mode="bicubic", align_corners=False).clamp(0, 1)
    z = z[0].permute(1, 2, 0).cpu().numpy(); al = z[..., 3:]; c = np.where(al > 1e-3, z[..., :3]/np.maximum(al, 1e-3), 0)
    if grain: r = np.random.RandomState(seed); h, w = al.shape[:2]; g = r.randn(h, w); g2 = np.asarray(Image.fromarray(r.randn(h//3+1, w//3+1).astype(np.float32)).resize((w, h), Image.BICUBIC)); c = c*(1+(g*.5+g2)[..., None]*grain*.5)
    im = Image.fromarray((np.concatenate([np.clip(c, 0, 1), np.clip(al, 0, 1)], 2)*255+.5).astype(np.uint8))
    if out: im.save(f"{OUT}/{out}.png")
    return im
