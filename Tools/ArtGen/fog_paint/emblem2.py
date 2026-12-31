"""원소 문양 2차: 셋 다 주인공 머리와 같은 짜임 (겉색 - 속색 - 크림색 심지). 풀은 새싹 머리의 물방울 봉오리와 잎 두 장"""
import sys, os; sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog"); import icons as IC; from icons import *; sys.path.insert(0, "C:/AI/p3d"); from grass5 import lf, L_
OUT = "C:/AI/out/p3d/q"; ink.OUT = fog.OUT = OUT
def bud(c, x=96, y=100, k=1.0):
    for m, q in ((1, 0), (.84, 1)): [c.part(lf(x+dx*k, y+dy*k, a, l*k, w*k, b, m), L_[q]) for dx, dy, a, l, w, b in ((-12, 46, -164, 74, 21, 40), (12, 46, -16, 74, 21, -40), (-10, 40, -140, 92, 23, 30), (10, 40, -40, 92, 23, -30))]
    D = lambda m, dy: tf([(0, -74, 1), (18, -40), (40, -4), (47, 26), (30, 54), (0, 63), (-30, 54), (-47, 26), (-40, -4), (-18, -40)], x, y+dy*k, 0, m*k, np.array([0, 22]))
    [c.part(D(m, dy), q) for m, dy, q in ((1, 0, L_[0]), (.88, 0, L_[1]), (.64, 3, L_[2]))]; c.fill(D(.38, 7), L_[4])
IC.EMB["grass"] = lambda c: bud(c, 96, 98, .98)
def disc(kind): return tile(kind)
def job(n): (IC.emblem(n[7:]) if n.startswith("emblem_") else tile(n[5:], None, 4)).save(n)
if __name__ == "__main__": [job(n) for n in ("emblem_fire", "emblem_water", "emblem_grass", "disc_pass", "disc_heal", "disc_eq")]
