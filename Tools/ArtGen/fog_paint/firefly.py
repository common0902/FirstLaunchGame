"""초롱꽃 유물의 반딧불이: 검은 몸에 크림색 눈, 꽁무니에만 불빛. 규칙은 beasts.py와 같다"""
import sys; sys.path.insert(0, "C:/AI/p3d")
from newbies import *
def firefly(f=0):
    c = Fog(300, 260, seed=61); G = ("#d9701d", "#fbb445", "#fff3c4"); u = (0, 1)[f]
    c.glow(86, 150, 104, G[1], .55)
    for x, a, l in ((172, 62-u*40, 50), (148, 116-u*44, 56)): r = math.radians(a); X, Y = x+math.cos(r)*l, 122-math.sin(r)*l; c.fill(ell(X, Y, l*1.08, 23, -a, n=80), "#eef5ee", .88); c.stroke([(x, 120), (X, Y), (X+math.cos(r)*l*.6, Y-math.sin(r)*l*.6)], 3.5, "#b3c9c0", a=.6, b=.2)      # 날개
    c.fill(ell(84, 150, 56, 42, -8, n=90), G[0]); c.fill(ell(82, 149, 46, 34, -8, n=80), G[1]); c.fill(ell(74, 145, 28, 20, -8, n=60), G[2])      # 불빛
    [c.stroke([(x, 112+abs(x-84)*.12), (x-8, 150), (x, 188-abs(x-84)*.12)], 5, G[0], a=.4, b=.4) for x in (70, 102)]
    c.part([(112, 122), (150, 104), (188, 116), (196, 152), (176, 184), (136, 190), (110, 172)], DK)
    for x in (134, 158, 180): c.stroke([(x, 182), (x+6, 204), (x+2, 216)], 6, DK3, a=.8, b=.5)
    c.part(ell(214, 142, 44, 42, n=90), DK); [c.br([(x, 106), (x+12, 76), (x+d, 62)], 6, 3, DK3) for x, d in ((212, 30), (230, 42))]
    eyes(c, ((206, 140, 13), (236, 140, 15))); return c.image(2)
if __name__ == "__main__":
    for f in (0, 1): square(firefly(f), 128, 300, 600, .2).save(f"{OUT}/firefly_{f}.png")
    b = Image.new("RGBA", (1000, 500), "#a9c6b4"); [b.paste(m, (f*500, 0), m) for f in (0, 1) for m in [Image.open(f"{OUT}/firefly_{f}.png").resize((500, 500), Image.LANCZOS)]]; [b.paste(m, (440+f*60, 20), m) for f in (0, 1) for m in [Image.open(f"{OUT}/firefly_{f}.png").resize((54, 54), Image.LANCZOS)]]; b.save(f"{OUT}/firefly_sheet.png")
