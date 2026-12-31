import sys; sys.path.insert(0, "C:/AI/p3d"); from gear import *; import gear, chest as C
def core(cx, cy, r, k): return lambda p, n: (k*torch.exp(-(((p[..., 0]-cx)/r)**2+((p[..., 1]-cy)/r)**2)), None)   # 가운데가 밝은 재질
FIRE = M("#b02c14", "#e65a1e", "#ff9630", "#ffcd52", "#fff6cc", edge=.10, noise=.015, tex=core(.02, -.34, .52, .52)); WATER = M("#14406e", "#1f77ae", "#3fb2dc", "#94e4f2", "#f6ffff", edge=.20, noise=.012, gloss=.9, tex=core(.14, -.40, .42, .26)); GRN = M("#17503e", "#2c8a4c", "#62bd48", "#b4e25a", "#f7ffc0", edge=.35, noise=.015, gloss=.35)
SAND = M("#7a3a16", "#c46a22", "#f2a63a", "#ffd876", "#fff4c8", edge=.2, noise=.05); GLASS = M("#4f7f86", "#86b4b6", "#bfe0da", "#e8f8ee", "#ffffff", gloss=1.0, edge=.3, noise=.01); IRON = M("#10171d", "#1f2d35", "#3a4e58", "#688089", "#b4c8c8", metal=.35, gloss=.6, edge=.45, noise=.03)
T1 = M("#0a4f56", "#0f8f8c", "#22cdb4", "#8cf7da", "#ffffff", gloss=.7, edge=.18, noise=.01); T2 = M("#162f7a", "#2558c4", "#3f8cf4", "#9ad0ff", "#ffffff", gloss=.7, edge=.18, noise=.01); T3 = M("#4a1370", "#8428b4", "#c04be8", "#eba2ff", "#ffffff", gloss=.7, edge=.18, noise=.01); HEART = M("#5c0f22", "#a81f30", "#e2403e", "#ff8066", "#ffe8d8", gloss=1.0, edge=.2, noise=.015)
def e_fire(p):                                           # 불꽃: 큰 혀 하나와 작은 혀 둘
    y = p[..., 1]; q = torch.stack([p[..., 0]-.13*torch.sin(y*2.3+.3), y, p[..., 2]*1.25], -1); a = cap(q, (0, -.46, 0), (.05, .86, 0), .60, .02); b = cap(rot(sub(q, -.18, -.44, 0), "z", 24), (0, 0, 0), (0, .86, 0), .42, .02); c = cap(rot(sub(q, .20, -.46, 0), "z", -26), (0, 0, 0), (0, .74, 0), .40, .02); return [(su(.07, a, b, c)*.72, FIRE)]
def e_water(p): return [(cap(p, (0, -.36, 0), (.0, .92, 0), .64, .015)*.9, WATER)]
def e_grass(p):
    q = rot(rot(p, "z", -38), "y", 14); x, y, z = q.unbind(-1); d = leaf3(sub(q, 0, -.98, 0), 2.05, .70, .075, .30); v = smax(d-.012, x.abs()-.045*(1-((y+.98)/2.05).clamp(0, 1)*.7), .02)
    for k in (-.45, -.05, .35): v = torch.minimum(v, smax(d-.006, (y-k-x.abs()*.75).abs()-.022, .015)+torch.where(x.abs() < .42-.16*(k+.45), 0., .2))
    st = tube(q, [(0, -.90, .02), (.02, -1.15, .06), (.10, -1.34, .10)], .075, .06, .02, 8); return [(d, GRN), (su(.02, v, st), CREAMG)]
CREAMG = M("#4f8f3c", "#8cc850", "#cdee78", "#eefcb0", "#fffff0", edge=.2, noise=.01)
def coin(p):
    r = torch.sqrt(p[..., 0]**2+p[..., 1]**2+1e-9); b = cyl(p, 1.0, .15, .05, "z"); b = smax(b, -cyl(sub(p, 0, 0, .15), .76, .055, .02, "z"), .03); f = torch.stack([p[..., 0]/.80, (p[..., 1]+.12)/.80, (p[..., 2]-.05)/.20], -1); fl = e_fire(f)[0][0]*.20; e = torch.cos(torch.atan2(p[..., 1], p[..., 0])*26); b2 = smax(cyl(p, 1.02, .10, .03, "z"), -(e*.02+.01)-0*r, .02); return [(su(.02, b, fl), C.C1), (b2, GOLD)]
def magnet(p):
    p = rot(p, "z", -18); x, y, z = p.unbind(-1); R = .56; r = torch.where(y < 0, (torch.sqrt(x*x+y*y+1e-9)-R).abs(), (x.abs()-R).abs()); q = torch.stack([r-.235, z.abs()-.215], -1)+.07; d = q.amax(-1).clamp(max=0)+ln(q.clamp(min=0))-.07; d = smax(d, y-.86, .05); t = (y-.42)*1.0; return [(smax(d, t, .01), HEART), (smax(d, -t, .01), STEEL), (smax(d-.012, (y-.42).abs()-.035, .01), IRON)]
def heart(p): x, y, z = p.unbind(-1); q = torch.stack([x.abs(), y, z*1.25], -1); return [(su(.12, sph(sub(q, .40, .26, 0), .50), cap(q, (.30, .16, 0), (0, -.80, 0), .46, .07))*.8, HEART)]
def hourglass(p):
    p = rot(p, "z", -10); x, y, z = p.unbind(-1); r = torch.sqrt(x*x+z*z+1e-9); ay = y.abs(); g = (r-(.085+.47*ss(.02, .55, ay)-.10*ss(.55, .95, ay)))*.75; g = smax(g, ay-.88, .04); sand = torch.where(y < 0, y+.34+.10*r, torch.where(y < .46, torch.full_like(y, -.5), y-.46)); o = [(smax(g+.0, -sand*.6, .01), GLASS), (smax(g-.004, sand*.6, .01), SAND)]; c = torch.stack([x, ay-1.0, z], -1); o.append((cyl(c, .72, .13, .05), WOOD)); o.append((su(.02, cyl(sub(c, 0, -.10, 0), .75, .045, .03), cyl(sub(c, 0, .12, 0), .60, .06, .04)), GOLD)); a = None
    for k in range(4): q = rot(p, "y", k*90+38); e = cap(q, (.60, -.95, 0), (.60, .95, 0), .062); e = smin(e, ell(sub(q, .60, 0, 0), (.095, .15, .095)), .05); a = e if a is None else torch.minimum(a, e)
    o.append((a, GOLD)); return o
def damage(p):
    o = [(crystal(rot(p, "z", -8), .36, 1.18, 6, .8), RUBY)]; o.append((torch.minimum(crystal(rot(sub(p, -.52, -.36, .10), "z", 24), .235, .70, 6, .8), torch.minimum(crystal(rot(sub(p, .50, -.42, .06), "z", -30), .215, .62, 6, .8), crystal(rot(sub(p, .16, -.62, .34), "z", -10), .18, .46, 6, .8))), HEART)); return o
def area(p):
    r = torch.sqrt(p[..., 0]**2+p[..., 1]**2+1e-9); a = None; ring = torch.sqrt((r-.62)**2+(p[..., 2]*1.1)**2+1e-9)-.095
    for k in range(4): q = rot(p, "z", k*90+45); y = q[..., 1]-.80; w = .27*(1-((y+.12)/.52).clamp(0, 1)); h = smax(torch.stack([(q[..., 0].abs()-w)*.8, -(y+.12), q[..., 2].abs()-.12+.10*(q[..., 0].abs()/.27)], -1).amax(-1), y-.40, .02); a = h if a is None else torch.minimum(a, h)
    return [(ring, STEEL), (a*.8-.015, GOLD), (cyl(p, .27, .10, .05, "z"), GOLD), (ell(sub(p, 0, 0, .06), (.20, .20, .15)), HEART)]
def speed(p):
    o = boot(rot(sub(p, .16, -.02, 0), "y", 0)); q = rot(sub(p, .34, .02, -.34), "y", 0); w = None
    for i, (a, l, r) in enumerate(((58, 1.10, .145), (38, .98, .140), (18, .82, .130), (-4, .62, .120))): b = math.radians(a); e = cap(q, (.02, .20-.13*i, -.05), (.02+.05*i, .20-.13*i+math.sin(b)*l, -.05-math.cos(b)*l), r*.95, r*.50); e = smax(e, (q[..., 0]-.05*i-.02).abs()-.085, .06); w = e if w is None else smin(w, e, .025)
    return o+[(w, CREAM), (ell(sub(q, .10, .12, -.02), (.10, .17, .17)), GOLD)]
def lock(p):
    x, y, z = p.unbind(-1); b = box(sub(p, 0, -.36, 0), (.74, .56, .30), .16); s = torch.where(y < .34, (x.abs()-.42).abs(), (torch.sqrt(x*x+(y-.34)**2+1e-9)-.42).abs()); s = torch.sqrt(s*s+z*z+1e-9)-.125; s = smax(s, -(y+.1), .02); k = su(.02, sph(sub(p, 0, -.26, .34), .135), cap(p, (0, -.30, .34), (0, -.56, .34), .06, .085)); pl = smax(cyl(sub(p, 0, -.36, .28), .36, .06, .03, "z"), -k, .02); return [(b, IRON), (s, STEEL), (pl, GOLD), (smax(cyl(sub(p, 0, -.36, .27), .34, .04, .01, "z"), -9+x*0, .01), INNER), (smax(box(sub(p, 0, -.36, 0), (.76, .58, .32), .16), (((y+.36).abs()-.50).abs()-.045), .02), GOLD)]
def gem1(p): return [(crystal(p, .46, .98, 4, .80), T1)]
def gem2(p): return [(crystal(p, .50, 1.02, 6, .72), T2)]
def gem3(p): return [(brill(p, 1.0), T3)]
# ---------- 상점 상자 ----------
OAK = M("#2c1a1c", "#553026", "#875034", "#ba7c4a", "#ecc08a", edge=.40, noise=.022, tex=C.planks(.27)); BLUEW = M("#10142e", "#1e2c5a", "#30508e", "#5486c0", "#a8d4ec", edge=.40, noise=.022, tex=C.planks(.27)); STL = M("#1f2c36", "#4a6470", "#88a6ac", "#cfe2de", "#fcfff8", metal=.5, gloss=.7, edge=.5, noise=.02); VB = M("#0a1026", "#16224a", "#24407a", "#4a86c8", "#b8ecff", edge=.2, noise=.05); VS = M("#1c1014", "#3a2420", "#6a4430", "#c08a4c", "#ffe0a0", edge=.2, noise=.05)
from chest import lit
EQM = [OAK, STL, C.K1, RUBY, C.V1, C.C1, C.R1, C.P1, C.C0]; ELM = [BLUEW, C.G1, C.K1, C.E1, C.V1, C.C1, C.R1, C.P1, C.C0]; EQO = [lit(OAK, k=.22, r=.6), lit(STL, k=.14, r=.6), C.K1, RUBY, lit(VS, r=.95, k=.85), C.C1, C.R1, C.P1, C.C0]; ELO = [lit(BLUEW, k=.22, r=.6), lit(C.G1, k=.20, r=.6), C.K1, C.E1, lit(VB, r=.95, k=.85), C.C1, C.R1, C.P1, C.C0]
GF, GG = M("#7a1c14", "#c43c20", "#ff7a36", "#ffc070", "#fff4dc", gloss=1.0, edge=.3, noise=.01), M("#14503a", "#24904e", "#58c84e", "#b0f07c", "#faffe0", gloss=1.0, edge=.3, noise=.01)
def mp(o, m): return [(d, m[i] if isinstance(i, int) else i) for d, i in o]
def studs(p): q = sub(p, 0, C.HY-.075, C.HD+.075); return [(torch.minimum(ell(sub(q, -C.ST, 0, 0), (.135, .135, .05)), ell(sub(q, C.ST, 0, 0), (.135, .135, .05))), C.G1), (ell(sub(q, -C.ST, 0, .035), (.095, .095, .07)), GF), (ell(sub(q, C.ST, 0, .035), (.095, .095, .07)), GG)]
def box_equip(p): return mp(C.closed(p), EQM)
def box_element(p): return mp(C.closed(p), ELM)+studs(p)
def shell(p): o = C.body(p, True); h = sub(p, 0, C.HY+.02, -C.HD-.02); L = sub(rot(h, "x", -112), 0, 0, C.HD+.02); return o+C.lid(L, True)+[(C.lock_half(sub(p, 0, C.HY-.14, C.HD+.10))[0], C.GOLD)]
GLOW = M("#ffcf6a", "#ffdf90", "#ffeab0", "#fff4d0", "#fffdf0", edge=0, noise=.02, glow=.4); GLOB = M("#5fd8ee", "#8ce8f4", "#b4f2f8", "#dcfbfc", "#ffffff", edge=0, noise=.02, glow=.4)
def sword(p):                                            # 손잡이가 위로 온 검
    x, y, z = p.unbind(-1); bl = smax(box(sub(p, 0, -.72, 0), (.155, .62, .05), .02), (x.abs()*.35+z.abs())-.075, .01); g = su(.03, box(sub(p, 0, 0, 0), (.40, .075, .10), .06), sph(sub(p, .40, .03, 0), .105), sph(sub(p, -.40, .03, 0), .105), sph(sub(p, 0, .70, 0), .135)); h = torch.sqrt(x*x+z*z+1e-9)-.078-.014*torch.cos(y*46+torch.atan2(x, z)); return [(bl, STEEL), (g, GOLD), (smax(h, (y-.32).abs()-.28, .02)*.7, RED), (ell(sub(p, 0, .0, .10), (.075, .075, .05)), TEAL)]
def shieldp(p): r = torch.sqrt(p[..., 0]**2+p[..., 1]**2+1e-9); d = smax(sph(sub(p, 0, 0, -.95), 1.08), r-.44, .03); return [(d, RED), (smax(sph(sub(p, 0, 0, -.95), 1.115), (r-.42).abs()-.062, .03), STEEL), (ell(sub(p, 0, 0, .13), (.13, .13, .08)), GOLD)]
def box_equip_open(p): return mp(shell(p), EQO)+[(smax(p[..., 1]-.66, box(sub(p, 0, .5, 0), (C.HW-.1, .4, C.HD-.1), .02), .02), GLOW)]+sword(rot(rot(sub(p, .34, 1.16, .04), "z", -24), "x", 10))+shieldp(rot(rot(sub(p, -.32, 1.02, .22), "x", -16), "z", 14))
def box_element_open(p): S = lambda f, q, k: [(d*k, m) for d, m in f(q/k)]; return mp(shell(p), ELO)+studs(p)+[(smax(p[..., 1]-.66, box(sub(p, 0, .5, 0), (C.HW-.1, .4, C.HD-.1), .02), .02), GLOB)]+S(e_fire, rot(sub(p, -.44, 1.10, .16), "z", 10), .37)+S(e_water, rot(sub(p, .04, 1.14, .02), "z", 0), .36)+S(e_grass, rot(sub(p, .46, 1.10, .16), "z", -6), .35)
V0 = dict(C.VIEW); CL = dict(V0, scale=2.35, at=(0, .70, 0)); OP = dict(V0, scale=2.95, at=(0, .98, 0)); BX = (1056, 968)
gear.ITEMS.update({"el_fire": (e_fire, dict(yaw=-10, pitch=4, scale=2.55, at=(.02, -.06, 0))), "el_water": (e_water, dict(yaw=-10, pitch=4, scale=2.35, at=(0, -.05, 0))), "el_grass": (e_grass, dict(yaw=-6, pitch=6, scale=2.62, at=(.02, .0, 0))), "coin": (coin, dict(yaw=-24, pitch=10, scale=2.45, at=(0, 0, 0))), "magnet": (magnet, dict(yaw=-24, pitch=14, scale=2.45, at=(0, .02, 0))), "icon_heal": (heart, dict(yaw=-14, pitch=6, scale=2.35, at=(0, -.05, 0))), "icon_cooldown": (hourglass, dict(yaw=-12, pitch=14, scale=2.75, at=(0, 0, 0))),
 "icon_damage": (damage, dict(yaw=-14, pitch=10, scale=2.75, at=(0, -.04, 0))), "icon_area": (area, dict(yaw=-18, pitch=16, scale=2.75, at=(0, 0, 0))), "icon_speed": (speed, dict(yaw=62, pitch=12, scale=2.70, at=(.1, .02, -.06))), "icon_lock": (lock, dict(yaw=-16, pitch=10, scale=2.45, at=(0, -.04, 0))), "xp_orb": (gem1, dict(yaw=22, pitch=10, scale=2.30, at=(0, 0, 0))), "xp_orb_mid": (gem2, dict(yaw=12, pitch=14, scale=2.35, at=(0, 0, 0))), "xp_orb_large": (gem3, dict(yaw=10, pitch=22, scale=2.10, at=(0, -.10, 0))),
 "box_equip": (box_equip, dict(CL)), "box_element": (box_element, dict(CL)), "box_equip_open": (box_equip_open, dict(OP, scale=3.05, at=(0, 1.02, 0))), "box_element_open": (box_element_open, dict(OP))})
if __name__ == "__main__":
    N = sys.argv[1].split(","); px = int(sys.argv[2]); draw(N, px)
