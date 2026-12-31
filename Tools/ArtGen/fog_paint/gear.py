import sys, time; sys.path.insert(0, "C:/AI/p3d"); from clay import *
def grain_(ax=1, k=20, a=.09): 
    def f(p, n): q = [p[..., i]*(1.6 if i == ax else k*.45) for i in range(3)]; return fbm(torch.stack(q, -1), 3)*a, None
    return f
WOOD = M("#33181c", "#633526", "#9a5c36", "#cf9156", "#f6cf96", edge=.45, noise=.05, tex=grain_()); GOLD = M("#54281a", "#b1641c", "#f0a92c", "#ffdc6c", "#fffce4", metal=.50, gloss=.8, edge=.5, noise=.025); STEEL = M("#1d2b35", "#46616c", "#86a5aa", "#c9dfdc", "#fbfff8", metal=.5, gloss=.7, edge=.5, noise=.02)
TEAL = M("#0f5a58", "#12918a", "#2cc9b0", "#8ff2d6", "#f4fff6", gloss=1.0, edge=.4, noise=.02, glow=.10); VIO = M("#2c1456", "#5526a0", "#8a48da", "#bd86ff", "#f0e0ff", gloss=.7, edge=.25, noise=.02); RUBY = M("#5a0f24", "#a01c34", "#dc3a44", "#ff8272", "#ffe6dc", gloss=.9, edge=.35, noise=.02); LEAF = M("#1c4a3c", "#2f8250", "#5fb84f", "#a8dd5c", "#eefaa8", edge=.4, noise=.04)
LEA = M("#2f1720", "#5c2f28", "#91513a", "#c5804f", "#efb981", edge=.42, noise=.06); LEA2 = M("#241420", "#432430", "#6d3b3a", "#9c5d4a", "#cf9068", edge=.4, noise=.05); RED = M("#3c1220", "#7d2430", "#c0433c", "#e8745a", "#ffb898", edge=.35, noise=.05); NAVY = M("#141c30", "#26365c", "#3f5b8e", "#6d8fbc", "#b4d0e2", edge=.32, noise=.05); CLOTH = M("#10302f", "#1f5a50", "#3a8d74", "#74bf98", "#c8ebc4", edge=.32, noise=.05); INNER = M("#0b1218", "#131e26", "#1c2b34", "#2a3e47", "#3f5860", edge=.1, noise=.03); CREAM = M("#5e5146", "#a3927a", "#dccda8", "#f7ecce", "#fffdf2", edge=.3, noise=.04)
FLAME = M("#a82c14", "#e2561e", "#ff8a2c", "#ffc24a", "#fff2b8", edge=.2, noise=.05, glow=.0); HOT = M("#ff9a30", "#ffb63e", "#ffd45e", "#ffeb9c", "#fffbe0", edge=.1, noise=.03, glow=.35)
rough = lambda p, a=.012, k=4.: a*fbm(p*k, 2)
# ---------- 지팡이: 주인공이 든 갈고리 지팡이 ----------
def staff(p):
    p = rot(p, "z", -34); p = sub(p, -.16, -.10, 0); S = [(0, -1.55, 0), (.03, -1.0, 0), (-.03, -.45, .02), (.03, .10, 0), (-.05, .52, 0), (-.06, .86, 0), (.10, 1.18, .02), (.42, 1.34, .02), (.76, 1.20, 0), (.88, .88, -.02), (.72, .62, -.02), (.52, .60, 0)]
    w = tube(p, S, .115, None, .03, 40, lambda t: .135+.045*math.sin(min(1, t/.62)*math.pi*.5)-(.075*((t-.62)/.38)**1.2 if t > .62 else 0))-rough(p, .016, 5.); o = [(w*.9, WOOD)]
    o.append((su(.02, cyl(sub(p, -.045, .46, 0), .215, .060, .035), cyl(sub(p, -.02, .27, 0), .205, .040, .03)), GOLD)); o.append((cyl(sub(p, .0, -1.50, 0), .180, .13, .06), GOLD))
    y = p[..., 1]; cx = -.03+.05*ss(-.45, .1, y); h = torch.sqrt((p[..., 0]-cx)**2+(p[..., 2]-.015)**2+1e-9)-.205-.011*torch.cos((y*38+torch.atan2(p[..., 0], p[..., 2]))); o.append((smax(h, (y+.32).abs()-.27, .03)*.7, RED))
    o.append((brill(rot(rot(sub(p, .40, .93, .06), "x", 18), "z", 10), .30), TEAL)); o += [(leaf3(rot(rot(sub(p, .10, 1.30, .06), "z", 42), "x", 12), .46, .15), LEAF), (leaf3(rot(rot(sub(p, .16, 1.34, .02), "z", -6), "x", -8), .36, .12), LEAF)]; return o
# ---------- 완드: 불씨를 문 짧은 막대 ----------
def flame3(p, k=1.0):                                    # 아래가 둥글고 위로 휘는 불꽃
    y = p[..., 1]; q = torch.stack([p[..., 0]-.10*torch.sin(y*2.6)*k, y, p[..., 2]], -1); a = cap(q, (0, 0, 0), (0, .62*k, 0), .30*k, .02); b = cap(rot(q, "z", 26), (0, .0, 0), (0, .50*k, 0), .22*k, .015); c = cap(rot(q, "z", -30), (0, -.02, 0), (0, .40*k, 0), .22*k, .015); d = cap(rot(q, "x", 26), (0, 0, 0), (0, .42*k, 0), .22*k, .015); return su(.05, a, b, c, d)*.85
def wand(p):
    p = rot(p, "z", -36); p = sub(p, -.02, -.28, 0); w = tube(p, [(0, -1.10, 0), (.02, -.5, 0), (0, .2, 0), (0, .60, 0)], .10, None, .03, 16, lambda t: .115+.04*t)-rough(p, .010, 5.); o = [(w*.9, WOOD)]; o += [(su(.03, cyl(sub(p, 0, .60, 0), .235, .07, .04), cyl(sub(p, 0, .46, 0), .19, .05, .03)), GOLD), (su(.03, sph(sub(p, 0, -1.18, 0), .165), cyl(sub(p, 0, -1.02, 0), .165, .045, .03)), GOLD)]
    y = p[..., 1]; h = torch.sqrt(p[..., 0]**2+p[..., 2]**2+1e-9)-.155-.010*torch.cos(y*40+torch.atan2(p[..., 0], p[..., 2])); o.append((smax(h, (y+.62).abs()-.28, .03)*.7, RED)); g = None
    for i in range(4): a = i*90+45; q = rot(p, "y", a); e = tube(q, [(.18, .62, 0), (.36, .80, 0), (.38, 1.02, 0), (.25, 1.18, 0)], .066, .028, .05, 14); g = e if g is None else torch.minimum(g, e)
    f = sub(p, 0, 1.00, 0); o += [(g, GOLD), (flame3(f, 1.36), FLAME), (flame3(sub(f, .02, -.03, .17), .86), HOT)]; return o
# ---------- 목걸이 ----------
def links(p, C, R, r):                                   # 고리마다 방향을 엇갈려 꿴 사슬
    d = None
    for i in range(0, len(C), 12):
        c = torch.tensor([x[0] for x in C[i:i+12]], device=D, dtype=torch.float32); t = torch.tensor([x[1] for x in C[i:i+12]], device=D, dtype=torch.float32); b = torch.tensor([x[2] for x in C[i:i+12]], device=D, dtype=torch.float32); s = torch.linalg.cross(t, b); q = p[:, None]-c[None]; x, y, z = (q*t[None]).sum(-1), (q*b[None]).sum(-1), (q*s[None]).sum(-1); x = (x.abs()-R*.38).clamp(min=0); e = (torch.sqrt((torch.sqrt(x*x+y*y+1e-12)-R)**2+z*z+1e-12)-r).amin(1); d = e if d is None else torch.minimum(d, e)
    return d
def chain(pts, n):
    P = np.array(spline(pts, 200)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o = []
    for i in range(n): s = (i+.5)/n*L[-1]; c = np.array([np.interp(s, L, P[:, k]) for k in range(3)]); e = np.array([np.interp(min(L[-1], s+.02), L, P[:, k]) for k in range(3)])-np.array([np.interp(max(0, s-.02), L, P[:, k]) for k in range(3)]); t = e/np.linalg.norm(e); v = np.cross(t, [0, 0, 1.]); v /= np.linalg.norm(v); b = v if i % 2 else np.cross(t, v); b = b*.94+(np.cross(t, v) if i % 2 else v)*.34; b -= t*(b@t); o.append((c, t, b/np.linalg.norm(b)))
    return o
CH = chain([(-.10, -.20, .20), (-.52, -.04, .16), (-.86, .42, .02), (-.80, .94, -.12), (-.42, 1.26, -.20), (0, 1.34, -.22), (.42, 1.26, -.20), (.80, .94, -.12), (.86, .42, .02), (.52, -.04, .16), (.10, -.20, .20)], 26)
def necklace(p):
    q = sub(p, 0, -.72, .22)/1.16; g = crystal(q, .325, .66, 6, .70)*1.16; r = crystal(q, .375, .74, 6, .70)*1.16; o = [(links(p, CH, .118, .052), GOLD), (g, VIO)]; band = smax(r, ((q[..., 1]-.20).abs()-.085)*1.16, .02); cag = smax(r, (.0-(q[..., 1]-.30)), .02); star = torch.minimum(torch.minimum((rot(q, "y", 30)[..., 0]).abs(), (rot(q, "y", 90)[..., 0]).abs()), rot(q, "y", -30)[..., 0].abs())-.05; o += [(su(.02, band, smax(cag, star, .02)), GOLD), (su(.03, sph(sub(q, 0, .72, 0), .115), torus(sub(q, 0, .86, 0), .10, .040, "x")), GOLD)]; return o
# ---------- 장갑 ----------
def gloves(p):                                           # 곧게 편 두툼한 장갑: 손가락 마디와 끝동의 색이 달라 맨손으로 보이지 않는다
    p = rot(p, "z", -9); x, y, z = p.unbind(-1); fs = [(-.36, .10, .62, .150, 7), (-.115, .16, .84, .158, 2), (.135, .15, .78, .154, -3), (.365, .06, .54, .140, -9)]; d = box(sub(p, 0, -.10, 0), (.50, .33, .24), .20); tips = rings = None
    for a, b, c, r, t in fs:
        q = rot(sub(p, a, b, 0), "z", t); f = cap(q, (0, -.18, 0), (0, c-b, .02), r*1.03, r); d = smin(d, f, .015); h = c-b; e = smax(cap(q, (0, -.18, 0), (0, h, .02), r*1.03+.020, r+.022), -(q[..., 1]-h+.10), .02); g_ = smax(cap(q, (0, -.18, 0), (0, h, .02), r*1.03+.012, r+.014), (q[..., 1]-h*.36).abs()-.020, .008); tips = e if tips is None else torch.minimum(tips, e); rings = g_ if rings is None else torch.minimum(rings, g_)
    th = su(.05, cap(p, (.34, -.30, .04), (.70, -.06, .10), .19, .172), cap(p, (.70, -.06, .10), (.82, .22, .14), .172, .148)); d = smin(d, th, .06); q = sub(p, .82, .22, .14); tips = torch.minimum(tips, smax(sph(q, .172), -(q[..., 1]+.02), .02)); d = smin(d, cap(p, (0, -.25, 0), (0, -.55, 0), .34, .35), .08); o = [(torch.minimum(d, tips+.012), LEA), (rings, LEA2)]
    pl = smax(d-.045, box(torch.stack([x, y+.10, z-.2], -1), (.33, .215, .3), .09), .02); o.append((pl, STEEL)); kb = smax(d-.055, (y-.155-.04*torch.cos(x*3)).abs()-.045, .02); o.append((torch.where((z > -.1) & (x < .54), kb, torch.full_like(kb, .5)), GOLD)); o += [(ell(sub(p, 0, -.10, .275), (.150, .150, .07)), GOLD), (ell(sub(p, 0, -.10, .305), (.102, .102, .080)), TEAL)]
    rr = torch.sqrt(x**2+(z*1.14)**2+1e-9); t = ss(-.42, -1.10, y); R = .40+.20*t; cf = smax((rr-R)*.8, (y+.80).abs()-.32, .06); hole = smax((rr-R+.10)*.8, y+.95, .02); cf = smax(cf, -hole, .03); o.append((cf, CREAM)); o.append((smax((rr-R-.02+.13)*.8, (y+1.04).abs()-.05, .02), INNER)); o.append((smax((rr-R-.045)*.8, (y+1.06).abs()-.070, .04), GOLD)); o.append((smax((rr-R-.05)*.8, (y+.56).abs()-.075, .03), RED)); o.append((box(sub(p, -.02, -.56, .43), (.135, .125, .05), .035), GOLD)); return o
# ---------- 로브 ----------
def cloth(p, top, bot, R, sq=1.25, n=7, dep=.10, ph=0., f0=.25):
    x, y, z = p.unbind(-1); t = ((top-y)/(top-bot)).clamp(0, 1); a = torch.atan2(x, z*sq); w = ss(f0, 1., t); r = R(t)*(1+dep*w*torch.cos(a*n+ph+1.1*torch.sin(a*2+ph)+t*.6)); return (torch.sqrt(x*x+(z*sq)**2+1e-9)-r)*.62, t
def lerp(t, *k):                                          # (위치, 값) 사이를 부드럽게 잇는다
    o = torch.full_like(t, k[0][1])
    for (a, va), (b, vb) in zip(k, k[1:]): o = torch.where(t >= a, va+(vb-va)*ss(a, b, t), o)
    return o
def robe(p):
    x, y, z = p.unbind(-1); d, t = cloth(p, .86, -1.20, lambda t: lerp(t, (0, .28), (.13, .50), (.42, .41), (1., .80)), 1.35, 9, .085); d = smax(d, y-.84, .06); d = smax(d, -1.18-y, .05); o = []
    ax = torch.stack([x.abs(), y, z], -1); sl = cap(ax, (.36, .60, 0), (.82, -.30, .20), .205, .30)-rough(p, .02, 3.); A, B = np.array([.36, .60, 0]), np.array([.82, -.30, .20]); u_ = (B-A)/np.linalg.norm(B-A); L = ((ax-T(*A))*T(*u_)).sum(-1); e = np.linalg.norm(B-A); sl = smax(sl, L-e-.10, .03); op = smax(cap(ax, tuple(A), tuple(B+u_*.2), .15, .235), -(L-e-.0), .02); sl = smax(sl, -op, .02); body = smin(d, sl, .07); o.append((body, NAVY)); o.append((smax(smax(cap(ax, tuple(A), tuple(B), .235, .335), (L-e-.02).abs()-.085, .03), -op, .02), GOLD)); o.append((smax(op+.02, L-e+.10, .02), INNER))
    fr = smax(d-.030, x.abs()-.085-.05*t, .02); fr = torch.where(z > 0, fr, torch.full_like(fr, 9.)); o.append((su(.03, smax(d-.032, y+1.05, .03), fr), GOLD)); sa = smax(d-.055, (y-.0).abs()-.105, .04); o.append((sa, RED)); o.append((su(.04, ell(sub(p, .10, -.0, .40), (.13, .12, .10)), cap(p, (.12, -.05, .42), (.19, -.42, .52), .055, .085), cap(p, (.06, -.05, .42), (.02, -.34, .50), .05, .075)), RED))
    col = su(.05, torus(sub(rot(sub(p, 0, .84, 0), "x", 16), 0, 0, 0), .235, .085)); o.append((col, GOLD)); o.append((smax(cyl(sub(p, 0, .82, 0), .20, .05, .02), -9+x*0, .01), INNER)); hd = ell(sub(p, 0, .84, -.24), (.40, .30, .26)); o.append((smax(hd, -ell(sub(p, 0, .98, -.10), (.27, .30, .24)), .04), NAVY)); return o
# ---------- 망토: 두건을 쓰고 바람에 날린다 ----------
def cloak(p):
    x, y, z = p.unbind(-1); k = ss(.35, -1.25, y); p2 = torch.stack([x-.34*k*k-.06*torch.sin(y*3.2)*k, y, z+.10*k], -1); d, t = cloth(p2, .50, -1.22, lambda t: lerp(t, (0, .30), (.16, .50), (1., .92)), 1.30, 8, .14, .6, .12); d = smax(smax(d, y-.52, .08), -1.20-y+.10*torch.sin(p2[..., 0]*5), .05); o = []
    gap = (p2[..., 0].abs()-(.05+.30*t))*.8; ins = smax(d+.075, torch.zeros_like(d)-9, .01); cut = torch.where(z > -.1, gap, torch.full_like(gap, 9.)); front = smax(d, -smax(cut, -(z*0+.0)-t*0, .01), .03); o.append((front, CLOTH)); o.append((d+.085, INNER))
    edge = smax(d-.024, (gap).abs()-.045, .02); edge = torch.where(z > 0, edge, torch.full_like(edge, 9.)); o.append((su(.02, edge, smax(smax(d-.024, y+1.04-.10*torch.sin(p2[..., 0]*5), .03), -torch.where(z > 0, gap, torch.full_like(gap, 9.)), .02)), GOLD))
    h = sub(p, -.02, .86, .02); q = rot(h, "x", -8); H = su(.08, ell(q, (.44, .46, .42)), cap(q, (0, .28, -.20), (.10, .52, -.46), .20, .05)); face = ell(sub(q, 0, -.06, .34), (.285, .34, .36)); H = smax(H, -face, .035); o.append((H, CLOTH)); o.append((ell(sub(q, 0, -.02, .0), (.36, .38, .32)), INNER)); rim_ = smax(H-.028, -(ell(sub(q, 0, -.06, .34), (.35, .405, .42)))*-1, .02); o.append((rim_, GOLD))
    o += [(su(.03, ell(sub(p, 0, .42, .44), (.155, .155, .085)), cap(p, (-.26, .44, .36), (.26, .44, .36), .05)), GOLD), (ell(sub(p, 0, .42, .50), (.095, .095, .07)), TEAL)]; return o
# ---------- 벨트 ----------
def belt(p):
    x, y, z = p.unbind(-1); a, b = 1.05, .84; r = torch.sqrt((x/a)**2+(z/b)**2+1e-9); e = (r-1)*.86; d = smax(e.abs()-.065, y.abs()-.265, .06); o = [(d, LEA)]; st = smax(e.abs()-.075, (y.abs()-.215).abs()-.022, .015); o.append((st, LEA2)); f = sub(p, 0, 0, b+.02); bk = box(f, (.46, .42, .085), .08); bk = smax(bk, -box(f, (.27, .235, .3), .06), .03); o.append((bk, GOLD)); o.append((su(.03, box(sub(f, .02, 0, .055), (.34, .055, .05), .04), cyl(sub(f, -.37, 0, .06), .085, .12, .04)), GOLD)); th = torch.atan2(x/a, z/b); hs = None
    for k in (.62, .84, 1.06, -.62, -.84, -1.06): q = sub(p, a*math.sin(k), 0, b*math.cos(k)); s = sph(q, .062); hs = s if hs is None else torch.minimum(hs, s)
    o.append((hs, GOLD)); q = rot(sub(p, .92, -.14, .56), "y", 50); o += [(box(sub(q, 0, -.06, .06), (.27, .30, .15), .11), LEA2), (box(sub(q, 0, .12, .10), (.295, .15, .15), .07), RED), (ell(sub(q, 0, .0, .26), (.075, .075, .05)), GOLD)]; return o
# ---------- 장화 ----------
def boot(p, m=LEA, m2=LEA2):
    x, y, z = p.unbind(-1); sh = cap(p, (0, -.45, -.08), (0, .55, -.14), .305, .345); hl = ell(sub(p, 0, -.68, -.12), (.32, .30, .36)); ft = ell(sub(p, 0, -.74, .34), (.325, .27, .46)); toe = ell(sub(p, 0, -.76, .62), (.29, .235, .28)); d = su(.22, sh, hl, ft, toe); d = smax(d, -.90-y, .04); d = smax(d, y-.70, .03)
    for yy, zz in ((-.30, .22), (-.16, .24), (-.42, .23)): d = smax(d, -(torch.sqrt((y-yy-.25*(z-zz))**2+(d+.0)**2+1e-9)-.016)*1.0, .02)
    o = [(d, m)]; s2 = torch.stack([x, z], -1); so = su(.10, ell(torch.stack([x, y*0, z+.14], -1), (.36, 1., .40)), ell(torch.stack([x, y*0, z-.42], -1), (.37, 1., .55))); o.append((smax(so*.9, (y+.95).abs()-.085, .035), m2)); o.append((smax(smax(so*.9+.02, (y+1.07).abs()-.07, .03), z-.02, .02), m2)); cu = cap(p, (0, .50, -.135), (0, .74, -.15), .40, .435); cu = smax(smax(cu, .44-y, .05), y-.80, .06); inn = cap(p, (0, .4, -.14), (0, 1.2, -.15), .30, .32); o.append((smax(cu, -inn, .03), CREAM)); o.append((smax(inn+.01, y-.62, .02), INNER)); o.append((smax(d-.045, (y+.30-.22*(z)).abs()-.075, .03), RED)); o.append((box(rot(sub(p, .0, -.24, .275), "x", -14), (.13, .115, .05), .035), GOLD)); return o
def boots(p): a = boot(rot(sub(p, .34, .04, .18), "y", 4)); return a+boot(rot(sub(p, -.40, .10, -.32), "y", -6))
ITEMS = {"eq_staff": (staff, dict(yaw=-14, pitch=12, scale=3.10, at=(.04, -.02, 0))), "eq_wand": (wand, dict(yaw=-14, pitch=10, scale=3.35, at=(.06, -.02, 0))), "eq_necklace": (necklace, dict(yaw=-8, pitch=6, scale=3.30, at=(0, -.03, 0))), "eq_gloves": (gloves, dict(yaw=-14, pitch=6, scale=2.50, at=(.08, -.10, 0))), "eq_robe": (robe, dict(yaw=-16, pitch=10, scale=2.75, at=(0, -.10, 0))), "eq_cloak": (cloak, dict(yaw=-18, pitch=8, scale=3.02, at=(.10, .03, 0))), "eq_belt": (belt, dict(yaw=-20, pitch=30, scale=2.62, at=(.06, -.04, .1))), "eq_boots": (boots, dict(yaw=42, pitch=16, scale=2.75, at=(0, -.16, 0)))}
def draw(names, px=360, line=3.5, save=True):
    im = []
    for n in names:
        t = time.time(); f, v = ITEMS[n]; R = render(f, None, size=(px, px), chunk=150000, **v); im.append((n, finish(R, n if save else None, None, rad=max(2, round(px/190)), line=line*px/640))); print(n, round(time.time()-t, 1), flush=True)
    return im
def sheet(im, out, cols=4, bg="#2b3a40"):
    w = im[0][1].width; S = Image.new("RGB", (cols*w, (len(im)+cols-1)//cols*w), bg)
    for i, (n, z) in enumerate(im): S.paste(z, (i % cols*w, i//cols*w), z)
    S.save(f"{OUT}/{out}.png")
if __name__ == "__main__": N = [n for n in ITEMS if len(sys.argv) < 2 or any(a in n for a in sys.argv[1].split(","))]; px = int(sys.argv[2]) if len(sys.argv) > 2 else 360; sheet(draw(N, px), "s_gear", min(4, len(N)))
