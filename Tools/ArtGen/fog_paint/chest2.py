"""보물상자 2차 (닫힘·열림). 주인공과 같은 칠"""
import sys, time; sys.path.insert(0, "C:/AI/p3d"); from fogq import *
HW, HD, HY = .96, .60, .74
def light(p, c): t = ss(.25, .98, p[..., 0].abs())[:, None]; return c[2]*(1-t)+c[1]*t
LAMP = Q("#ee7a34", "#ffbf55", "#fff6d2", glow=1, tex=light)
def taper(p): t = (1-p[..., 1]/HY).clamp(0, 1); s = 1-.13*t*t-.02*t; return torch.stack([p[..., 0]/s, p[..., 1]-HY/2, p[..., 2]/s], -1)
def lid_d(p, rz, ry, half, e=.07, dome=.20): k = 1-dome*(p[..., 0]/HW)**2; k = k.clamp(min=.5); d = torch.sqrt((p[..., 2]/rz)**2+(p[..., 1].clamp(min=0)/(ry*k))**2+1e-9)-1; d = d*min(rz, ry)*.80; return smax(smax(d, p[..., 0].abs()-half, e), -p[..., 1], .02)
def closed(wood, band, lock, line, gap=.07, tilt=-6, st=.50, sw=.115):
    def f(p):
        q = taper(p); h = HY/2; bx = torch.minimum((q[..., 0]-st).abs(), (q[..., 0]+st).abs())-sw; big_ = box(q, (HW+.028, h+.012, HD+.030), .08); o = [(box(q, (HW, h, HD), .08), wood)]
        o.append((su(.015, smax(big_, bx, .015), smax(big_, .16-(q[..., 0].abs()-HW+.24), .015)+torch.where(q[..., 1] > -h+.26, .3, 0.)), band)); o.append((smax(smax(box(q, (HW+.004, h, HD+.006), .08), (p[..., 1]-.36).abs()-.012, .003), .07-bx, .01), line))
        o.append((box(sub(p, 0, HY+gap*.5+.02, -.02), (HW-.07, .07+gap, HD-.05), .03), LAMP)); L = sub(rot(sub(p, 0, HY+.015, -HD), "x", tilt), 0, 0, HD); lx = torch.minimum((L[..., 0]-st).abs(), (L[..., 0]+st).abs())
        o.append((lid_d(L, .625, .78, HW+.02), wood)); big = lid_d(L, .665, .82, HW+.055, .06); o.append((su(.015, smax(big, lx-sw, .015), smax(big, .93-L[..., 0].abs(), .015), smax(big, L[..., 1]-.115, .015)), band))
        a = torch.atan2(L[..., 1], L[..., 2]); rr = torch.sqrt(L[..., 1]**2+L[..., 2]**2+1e-9); o.append((smax(smax(lid_d(L, .632, .787, HW-.02), (rr*torch.sin(a-.86)).abs()-.012, .003), -(lx-sw-.07), .01), line))
        z = sub(L, 0, -.05, HD+.11); pl = su(.04, cyl(z, .245, .055, .035, "z"), box(sub(z, 0, .11, 0), (.19, .12, .055), .04)); hole = su(.02, sph(sub(z, 0, .045, .05), .080), cap(z, (0, .0, .05), (0, -.105, .05), .034, .054)); o.append((smax(pl, -hole, .008), lock)); o.append((cyl(sub(z, 0, 0, -.015), .17, .05, .01, "z"), LAMP)); return o
    return f
VW = dict(yaw=0, pitch=12, scale=2.45, at=(0, .72, 0), fov=.14)
if __name__ == "__main__":
    from PIL import ImageDraw, ImageFilter
    t = time.time(); im = []; dk = lambda c: Q(c, c, c); W2 = Q("#642f28", "#9c4a38", "#bb6148")
    V = {"red": (RED, GOLD, GOLD, dk("#7f2e2c")), "maho": (W2, GOLD, GOLD, dk("#642f28")), "wood": (WOOD, GOLD, GOLD, dk("#552d28")), "navy": (RED, NAVY, GOLD, dk("#7f2e2c"))}
    for n, m in V.items(): R = rend(closed(*m), size=(1152, 1056), **VW); im.append(paint(R, (384, 352), "q_"+n, bleed=.9)); print(n, round(time.time()-t, 1), flush=True)
    A = "C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/Sprites/"; S = Image.new("RGB", (1580, 780), "#bcd2bd"); [S.paste(z, (i*330+230, 10), z) for i, z in enumerate(im)]; h = Image.open(A+"player_fire_1.png").convert("RGBA").resize((400, 400), Image.LANCZOS); S.paste(h, (-90, -10), h)
    G = Image.open("C:/AI/out/ground5/ground_forest_1.png").convert("RGB"); G2 = Image.open("C:/AI/out/ground5/ground_swamp_1.png").convert("RGB"); G3 = Image.open("C:/AI/out/ground5/ground_frost_1.png").convert("RGB"); bg = Image.new("RGB", (1580, 390)); [bg.paste(g.resize((527, 527)).crop((0, 60, 527, 450)), (i*527, 0)) for i, g in enumerate((G, G2, G3))]
    def sp(n, x, y, w): z = (Image.open(A+n+".png").convert("RGBA") if isinstance(n, str) else n); z = z.resize((w, round(w*z.height/z.width)), Image.LANCZOS); bg.paste(z, (x-w//2, y-z.height//2), z)
    for i in range(3):
        sp("player_fire_1", i*527+80, 210, 150); sp("moth_1" if i != 1 else "slime", i*527+455, 90, 110); sp("xp_orb", i*527+400, 320, 26); sp("xp_orb_mid", i*527+440, 330, 34)
        for j, z in enumerate(im[:3]): sp(z, i*527+(200, 330, 265)[j], (110, 110, 270)[j], 130)
    S.paste(bg, (0, 390)); S.save(OUT+"/s_chest2.png"); print(round(time.time()-t, 1))
