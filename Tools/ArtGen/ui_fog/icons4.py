"""스킬 아이콘 4차: 새 이펙트 그림(풀·불·물 공통 재질)을 그대로 담는다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icons, fog, unify4 as U, grass4 as G; from icons import *; from grass4 import blade, orb, L_
OUT = "C:/AI/out/fog4"; ink.OUT = fog.OUT = OUT; W_ = U.W_
def vine(c): im = Image.open(OUT+"/vine.png").crop((40, 0, 380, 96)); c.paste(im, 96, 96, 232, -40)
def jet(c): c.paste(Image.open(OUT+"/jet.png").resize((420, 118)), 88, 104, 196, 38)
def swarm(c): [c.paste("water_blade", x, y, 116, 28) for x, y in ((76, 52), (120, 98), (72, 144))]
def shield(c): c.paste("thorn_shield", 96, 96, 172); c.paste("sprout", 97, 94, 74)
def rain(c):
    for x, y, l in ((54, 142, 60), (88, 156, 66), (122, 142, 60), (150, 150, 50)): c.paste("rain_streak", x, y, l, 14)
    for m, q in ((1, "#3f5a66"), (.86, "#5f8290"), (.62, "#8fb4bd"), (.34, "#d5e9ea")): [c.fill(ell(96+(x-96)*(.55+.45*m)-(1-m)*12, 74+(y-74)*(.6+.4*m)-(1-m)*16, r*m, r*m*.86), q) for x, y, r in ((52, 84, 30), (84, 60, 36), (122, 66, 32), (146, 88, 25), (98, 88, 36))]
def torrent(c):
    """앞으로 말리는 물마루 하나"""
    b = [(4, 178, 1), (22, 122), (54, 70), (104, 40), (150, 50), (170, 84), (160, 112, 1), (146, 90), (118, 92), (112, 122), (136, 152), (190, 168, 1), (190, 200, 1), (4, 200, 1)]; o = np.array([70, 178])
    for m, q in ((1, 0), (.93, 1), (.83, 2)): c.fill(tf(b, 0, 0, 0, m, o), W_[q])
    for z, w, q in (([(22, 186), (46, 122), (92, 74), (140, 62)], 13, 3), ([(48, 190), (66, 138), (98, 102)], 11, 3), ([(76, 190), (88, 154), (104, 134)], 9, 4)): c.stroke(z, w, W_[q], a=.15, b=.4, peak=.6)
    c.stroke([(48, 84), (100, 42), (150, 48), (173, 88), (161, 116)], 15, W_[4], a=.1, b=.25, peak=.6); [c.fill(ell(x, y, r), W_[4]) for x, y, r in ((178, 118, 5), (160, 134, 4), (182, 74, 4))]
def sword(c): c.paste("fireball", 90, 92, 176, 48); I.sword(c, 100, 98, 42, .98, "#d5d2c8", "#8d8a90", "#fffbf0")
S = icons.ITEMS; fx = lambda n, size=150, rot=0, x=96, y=96: (lambda c: c.paste(n, x, y, size, rot))
ITEMS = {"icon_fireball": T("fire", fx("fireball", 158, 35, 94, 98)), "icon_flame_ring": T("fire", fx("flame_ring", 160)), "icon_flame_sword": T("fire", sword), "icon_fire_pillar": T("fire", fx("pillar", 156)), "icon_great_pillar": T("ult_fire", fx("pillar_blue", 160)), "icon_meteor": T("ult_fire", fx("meteor", 170, -28, 100, 90)),
 "icon_abyss_vortex": T("ult_water", fx("vortex", 156)), "icon_rain": T("water", rain), "icon_torrent": T("water", torrent), "icon_water_jet": T("water", jet), "icon_water_swarm": T("water", swarm), "icon_vine_chain": T("grass", vine), "icon_bramble": T("grass", fx("thorn_patch", 164)), "icon_flytrap": T("grass", fx("flytrap_head", 166, 0, 98, 96)),
 "icon_thorn_shield": T("grass", shield), "icon_world_tree": T("ult_grass", fx("world_tree", 166, 0, 96, 98))}
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__": fog.run(ITEMS, "icons4", 200, 8, "#f4efdb", n=6)
