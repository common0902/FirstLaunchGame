"""로비의 의뢰 버튼: 붉은 봉인을 찍은 의뢰 두루마리. 방법과 칠은 relics8.py와 같다"""
import sys, time, os; sys.path.insert(0, "C:/AI/p3d"); from relics8 import *; import relics8 as B
PAPER = Q("#c9a978", "#f0dfb4", "#fdf6dc"); ROLLC = Q("#b38f5e", "#e4cd9c", "#fbf0cf"); WOOD = Q("#6b4129", "#a8703f", "#d09a62"); INK = Q("#3a4a4c", "#4f6264", "#6c8081"); TICK = Q("#c8491c", "#ee7a34", "#ffb473")
def scroll(p):
    p = rot(p, "z", 7); x, y, z = p.unbind(-1); bow = .10*torch.cos(y*1.7)-.06*(x/.66)**2
    edge = .018*torch.sin(y*13+1)+.012*torch.sin(y*29); q = S2(x+edge*torch.sign(x), y, z-bow); o = [(box(q, (.66, .86, .030), .02)*.8, PAPER)]
    for s, w in ((1, .74), (-1, .74)):
        c = sub(p, 0, s*.92, .04); o += [(cyl(c, .165, w, .05, "x"), ROLLC), (cyl(c, .070, w+.17, .03, "x"), WOOD)]
        for k in (-1, 1): o += [(sph(sub(c, k*(w+.20), 0, 0), .115), GOLD)]
    f = lambda a, b: .10*math.cos(b*1.7)-.06*(a/.66)**2+.035
    for i, yy in enumerate((.50, .14, -.22)):            # 글 세 줄과 마친 표시
        L = (.40, .30, .40)[i]; o.append((cap(p, (-.10, yy, f(-.10, yy)), (L, yy, f(L, yy)), .042, .042), INK))
        o.append((u(cap(p, (-.46, yy+.01, f(-.46, yy)), (-.38, yy-.085, f(-.38, yy)+.01), .040, .044), cap(p, (-.38, yy-.085, f(-.38, yy)+.01), (-.22, yy+.12, f(-.22, yy)), .044, .038)), TICK))
    g = sub(p, .33, -.60, .10)                           # 봉인과 끈
    for a in (-16, 14): t = rot(g, "z", a); o.append((box(sub(t, 0, -.34, -.01), (.085, .30, .022), .01), RED))
    an = torch.atan2(g[..., 0], g[..., 1]); rr = torch.sqrt(g[..., 0]**2+g[..., 1]**2+1e-9); o.append((smax((rr-.235-.018*torch.sin(an*7+1))*.8, g[..., 2].abs()-.075, .05), RED)); o.append((torus(sub(g, 0, 0, .07), .135, .026, "z"), Q("#7d1f16", "#b8402c", "#e77a5a") if not hasattr(scroll, "m") else scroll.m)); scroll.m = o[-1][1]
    return o
B.ITEMS.update({"quest_scroll": (scroll, dict(yaw=-14, pitch=6, scale=2.72, at=(.0, -.02, 0)), 0)})
if __name__ == "__main__":
    od = "C:/AI/out/quest"; os.makedirs(od, exist_ok=True); k = int(sys.argv[1]) if len(sys.argv) > 1 else 3; t = time.time(); job("quest_scroll", 256, k, od); print(round(time.time()-t, 1))
