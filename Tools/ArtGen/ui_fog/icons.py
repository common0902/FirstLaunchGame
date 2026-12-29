"""스킬·장비 아이콘: 어두운 동그라미 안에서 색 있는 물건 하나가 빛난다. 궁극기는 밝은 고리를 두른다."""
import sys, os, importlib.util; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
import magic; sys.modules["fx"] = magic.X
_s = importlib.util.spec_from_file_location("icons4", os.path.join(H, "..", "ui_v4", "icons.py")); I = importlib.util.module_from_spec(_s); _s.loader.exec_module(I); sys.path.insert(0, H); import chars
class D_(magic.P_):
    def __init__(s, w, h, line=3, **k): k["ink"] = DK; super().__init__(w, h, line=line, **k)
I.Canvas = D_; I.INK = "#40555a"; I.BONE, I.BONE2 = CREAM, "#cfc9a6"; I.OCH, I.OCH2 = "#f0b04a", "#c07f2c"; I.ST, I.ST2, I.STH = "#a9bfc0", "#6f8a8c", "#e8f1ee"; I.LEA, I.LEA2 = "#a87a55", "#7d583f"; I.WOOD, I.WOOD2 = "#9a7657", "#6f5340"
RIM = {"fire": "#8a3d24", "ult_fire": "#ffbf55", "water": "#2f6f8c", "ult_water": "#9fdfe8", "grass": "#4a7a48", "ult_grass": "#c4e07c", "pass": "#5f7a78", "heal": "#4a7a48", "hidden": "#c9a2ec", "eq": "#5f7a78"}
def tile(kind, draw=None, seed=1):
    c = D_(192, 192, seed=seed, wob=1.4); p = c._wob(ell(96, 96, 91)); M = c.mask(p); ult = kind.startswith("ult") or kind == "hidden"; col = RIM[kind]
    c.put(M, col); q = c.mask(c._wob(ell(96, 96, 83 if ult else 86))); c.put(q, DK); f = np.zeros((192*c.ss,)*2, np.float32); f[q[1], q[2]] = q[0]; yy, xx = np.mgrid[0:192*c.ss, 0:192*c.ss]/c.ss; g = np.clip(1-np.hypot(xx-96, yy-120)/104, 0, 1)**1.4*f; c.a[..., :3] = c.a[..., :3]*(1-g[..., None]*.55)+np.array(rgb(mix(col, DK, .25)))/255*g[..., None]*.55
    if draw: c.clip = f; c.ink = DK; draw(c); c.clip = None
    return c
I.tile = tile; T = lambda k, d, s=1: (lambda: tile(k, d, s))
fx = lambda n, size=150, rot=0, x=96, y=96: (lambda c: c.paste(n, x, y, size, rot))
def flame_(c, x=96, y=104, k=1.0): chars.flame(c, x, y, k)
def drop_(c, x=96, y=104, k=1.0): c.part(tf([(0, -72, 1), (32, -20), (46, 14), (30, 50), (0, 62), (-30, 50), (-46, 14), (-32, -20)], x, y, 0, k), WATER[1], WATER[0], (8, 8)); c.fill(tf([(0, -46), (22, -8), (30, 14), (18, 38), (-6, 44), (-28, 28), (-30, 8), (-18, -14)], x, y, 0, k), WATER[2]); c.fill(tf(ell(-13, 14, 9, 17, 18), x, y, 0, k), WATER[3])
def leaf_(c, x=96, y=96, k=1.0): c.part(tf([(-50, 52, 1), (-56, 4), (-30, -38), (14, -56), (58, -56, 1), (56, -10), (32, 30), (-10, 48)], x, y, 0, k), GRASS[1], GRASS[0], (9, 9)); c.fill(tf([(-46, 46, 1), (-44, 6), (-22, -30), (14, -46), (50, -50, 1), (10, -8)], x, y, 0, k), GRASS[2]); c.stroke(tf(curve([(-64, 66), (-20, 18), (44, -44)]), x, y, 0, k), 8*k, GRASS[3], a=1, b=.2)
EMB = {"fire": lambda c: flame_(c, 96, 112, .78), "water": lambda c: drop_(c, 96, 100, 1.0), "grass": lambda c: leaf_(c, 98, 96, .98)}
def emblem(kind): return tile("ult_"+kind, EMB[kind], {"fire": 1, "water": 2, "grass": 3}[kind])
def shield(c): c.paste("thorn_shield", 96, 96, 168); c.paste("sprout", 98, 92, 78)
def tree(c): c.paste("world_tree", 96, 98, 168)
def lock():
    c = D_(192, 192, seed=5, wob=1.2); c.rim([(56, 96), (56, 58), (72, 32), (96, 24), (120, 32), (136, 58), (136, 96), (96, 108)], 20, DK2, 1); c.part([(32, 84), (96, 78), (160, 84), (166, 130), (154, 174), (96, 180), (38, 174), (26, 130)], DK, DK3, (6, 10)); c.fill(ell(96, 118, 13), "#ffd98a"); c.fill([(90, 122, 1), (102, 122, 1), (106, 152, 1), (86, 152, 1)], "#ffd98a"); [c.br([(x, 86), (x-2, 74-h)], 6, 1.5, MOSS[k % 3]) for k, (x, h) in enumerate(((44, 6), (54, 14), (64, 4), (134, 10), (144, 4)))]; return c
def tab_battle(): c = D_(192, 192, seed=7); flame_(c, 96, 118, .92); return c
def tab_equip(): c = D_(192, 192, seed=8); I.d_cloak(c); return c
ITEMS = {"icon_fireball": T("fire", fx("fireball", 150, 35, 92, 100)), "icon_flame_ring": T("fire", fx("flame_ring", 156)), "icon_flame_sword": T("fire", I.d_sword), "icon_fire_pillar": T("fire", fx("pillar", 150)), "icon_great_pillar": T("ult_fire", fx("pillar_blue", 158)), "icon_meteor": T("ult_fire", fx("meteor", 166, -28, 100, 92)),
 "icon_abyss_vortex": T("ult_water", fx("vortex", 150)), "icon_rain": T("water", I.d_rain), "icon_torrent": T("water", I.d_torrent), "icon_water_jet": T("water", I.d_jet), "icon_water_swarm": T("water", I.d_swarm), "icon_vine_chain": T("grass", I.d_vine), "icon_bramble": T("grass", fx("thorn_patch", 160)), "icon_flytrap": T("grass", fx("flytrap_head", 138, 0, 96, 98)),
 "icon_thorn_shield": T("grass", shield), "icon_world_tree": T("ult_grass", tree), "icon_area": T("pass", I.d_area), "icon_cooldown": T("pass", I.d_cool), "icon_damage": T("pass", I.d_dmg), "icon_speed": T("pass", I.d_speed), "icon_heal": T("heal", lambda c: I.heart(c, RED, "#9c4338", "#f0a48c", .86)), "icon_lock": lock,
 **{"eq_"+n: T("eq", d, 20+k) for k, (n, d) in enumerate({"staff": I.d_staff, "wand": I.d_wand, "robe": I.d_robe, "cloak": I.d_cloak, "belt": I.d_belt, "gloves": I.d_glove, "boots": lambda c: I.boot(c, 0, 0, .86), "necklace": I.d_neck}.items())},
 **{"emblem_"+k: (lambda k=k: emblem(k)) for k in EMB}, "tab_battle": tab_battle, "tab_equip": tab_equip}
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__": run(ITEMS, "icons", 200, 9, "#f4efdb")
