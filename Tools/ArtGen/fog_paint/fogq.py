"""「안개 숲」 칠 2차. 주인공을 확대해 잰 규칙 그대로:
  색마다 본색 + 또렷한 그늘 한 겹(+ 좁은 밝은 면) / 색 경계는 칼로 자른 듯 / 종이 결은 넓은 얼룩 / 외곽선·광택·번짐 없음"""
import sys; sys.path.insert(0, "C:/AI/p3d"); sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_v4"); import clay; from clay import *; import ink
KEYF = T(-.46, .74, .56); KEYF = KEYF/KEYF.norm(); FREG = []; SHP = dict(shade=(.44, .47), lit=(.86, .885), ao=.62)
class Q:                                                 # 그늘, 본색, 밝은 면(없으면 두 색). glow=1이면 스스로 빛난다. sh·li로 그늘·밝은 면의 문턱을 옮긴다
    def __init__(s, d, b, l=None, glow=0.0, tex=None, sh=0.0, li=0.0, ao=1.0): s.c = torch.tensor([rgb(d), rgb(b), rgb(l or b)], device=D); s.glow, s.tex, s.sh, s.li, s.ao = glow, tex, sh, li, ao; s.id = len(FREG); FREG.append(s)
def cel(p, v, parts, mats, dist, Lk, Lr, bev, rimc, rim, cur, ao_r, sh):
    ps = parts(p); S = torch.stack([d for d, _ in ps]); m = torch.tensor([i.id for _, i in ps], device=D)[S.argmin(0)]; n = grad(dist, p, .026); ao = 0
    for st, w in ((.07, .8), (.17, .6), (.36, .4)): ao = ao+((st-dist(p+n*st)).clamp(min=0)/st)*w
    out = torch.zeros_like(p); s = (n*Lk).sum(-1)*.5+.5; w_ = fbm(p*4.2, 2)*.030                  # 그늘 가장자리는 붓으로 그은 듯 조금 흔들린다
    for i in m.unique().tolist():
        M_ = FREG[i]; g = torch.nonzero(m == i)[:, 0]; c = M_.c
        if M_.glow >= 1: out[g] = M_.tex(p[g], c) if M_.tex else c[1].expand(len(g), 3); continue
        q = s[g]*(1-(ao[g]*SHP["ao"]*M_.ao).clamp(max=.72))+w_[g]; a = ss(SHP["shade"][0]+M_.sh, SHP["shade"][1]+M_.sh, q)[:, None]; k = c[0]*(1-a)+c[1]*a; b = ss(SHP["lit"][0]+M_.li, SHP["lit"][1]+M_.li, q)[:, None]; k = k*(1-b)+c[2]*b
        if M_.tex is not None: k = M_.tex(p[g], k)
        out[g] = k
    return out, n, m
import inspect as _i
_src = _i.getsource(clay.render).replace("def render(", "def render2(").replace("torch.full_like(x, 2.5)", "torch.full_like(x, NEAR)").replace("(t[live] < 9.5)", "(t[live] < FAR)").replace("range(150)", "range(110)")   # 물체가 있는 구간만 걷는다
assert "NEAR" in _src and "FAR" in _src; _ns = dict(clay.__dict__); _ns.update(NEAR=4.2, FAR=7.9, shade=cel); exec(_src, _ns)
def rend(parts, near=4.2, far=7.9, **k): _ns["shade"] = cel; _ns["NEAR"], _ns["FAR"] = near, far; return _ns["render2"](parts, FREG, key=KEYF, **k)
def remap(parts, mp):                                    # 예전에 빚은 모양의 재질을 새 색으로 바꾼다
    def f(p): return [(d, m if isinstance(m, Q) else mp.get(m, mp[None])) for d, m in parts(p)]
    return f
def paint(R, px, name=None, fog=.10, y0=.55, fogc="#8fae9f", grain=.085, wob=.8, seed=3, bleed=0.0, br=(.018, .055), bc=("#ffe6a4", "#ffb14a"), out=.5, od=None):
    H, W = R["a"].shape; k = W/px[0]; a = R["a"][None, None]; x = R["rgb"].permute(2, 0, 1)[None]; y, w = x*a, a
    for s in (2, 5, 12): b, bw = gauss(x*a, s), gauss(a, s); y = torch.where(w > .02, y, b/bw.clamp(min=1e-4)); w = torch.maximum(w, (bw > .002).float())
    y = torch.where(a > .5, x, y); z = torch.cat([y, a], 1); xs, ys = np.meshgrid(np.arange(0, W, 4)/k, np.arange(0, H, 4)/k); f = lambda o, l: ink.noise((xs/l+o).ravel(), (ys/l+o*1.7).ravel()).reshape(xs.shape)
    dx, dy = (f(seed*3.1, 30)+.22*f(seed*5.3, 11))*wob*k, (f(seed*7.7+31, 30)+.22*f(seed*2.9+5, 11))*wob*k; d = F.interpolate(torch.tensor(np.stack([dx, dy])[None], device=D, dtype=torch.float32), size=(H, W), mode="bilinear"); yy, xx = torch.meshgrid(torch.arange(H, device=D).float(), torch.arange(W, device=D).float(), indexing="ij")
    if bleed > 0:                                        # 스스로 빛나는 곳에서 둘레로 번지는 빛 (주인공 불꽃 둘레의 등불빛과 같다)
        E = torch.isin(R["m"], torch.tensor([m.id for m in FREG if m.glow >= 1], device=D)).float()[None, None]*a; c1, c2 = (T(*rgb(q)).view(1, 3, 1, 1) for q in bc); b1, b2 = (gauss(E, W*q)*q2 for q, q2 in zip(br, (1.2, 2.2))); q = (b1.clamp(max=1)*.70*bleed)*(1-E); z[:, :3] = z[:, :3]+(c1-z[:, :3])*q; q = (b2.clamp(max=1)*.45*bleed)*(1-E); z[:, :3] = 1-(1-z[:, :3])*(1-c2*q*.8); o = (b2*out*bleed).clamp(max=.75)*(1-z[:, 3:]); al0 = z[:, 3:]; z = torch.cat([(z[:, :3]*al0+c2*o)/(al0+o).clamp(min=1e-4), al0+o], 1)
    z = F.grid_sample(z, torch.stack([(xx+d[0, 0]+.5)/W*2-1, (yy+d[0, 1]+.5)/H*2-1], -1)[None], mode="bilinear", padding_mode="zeros", align_corners=False); al = z[:, 3:]; z = torch.cat([z[:, :3]*al, al], 1); z = F.interpolate(z, size=(px[1], px[0]), mode="area")[0].permute(1, 2, 0).cpu().numpy(); al = z[..., 3:]; c = np.where(al > 1e-3, z[..., :3]/np.maximum(al, 1e-3), 0)
    h, w = al.shape[:2]; rows = np.nonzero(al[..., 0].max(1) > .8)[0]; t = np.clip(((np.arange(h)-rows[0])/(rows[-1]-rows[0])-y0)/(1-y0), 0, 1)[:, None, None]*fog; c = c*(1-t)+np.array(rgb(fogc))*t
    r = np.random.RandomState(seed); up = lambda n: np.asarray(Image.fromarray(r.randn(max(2, round(h/n)), max(2, round(w/n))).astype(np.float32)).resize((w, h), Image.BICUBIC)); g = up(1.5)*.16+up(6)*.42+up(18)*.42; c = np.clip(c*(1+g[..., None]*grain*.55), 0, 1)
    im = Image.fromarray((np.concatenate([c, np.clip(al, 0, 1)], 2)*255+.5).astype(np.uint8))
    if name: im.save(f"{od or OUT}/{name}.png")
    return im
# ---------- 주인공 둘레에서 뽑은 색 ----------
NAVY = Q("#1a2429", "#25323a", "#32434b"); GOLD = Q("#a86a2a", "#e2a848", "#ffd98a"); RED = Q("#7f2e2c", "#bd4632", "#d9644a"); WOOD = Q("#552d28", "#87463a", "#a55c4a"); CREAM = Q("#cdb994", "#f4e9c8", "#fff8e2"); MOSS = Q("#4c7046", "#7ba058", "#a5c472")
