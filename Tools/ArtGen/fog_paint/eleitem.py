"""원소 '물건' 그림: 원판 없이 투명하게. 주인공 머리와 같은 불꽃·물방울·새싹"""
import sys, os; sys.path.insert(0, "C:/AI/p3d"); from emblem2 import *; ink.OUT = fog.OUT = "C:/AI/out/pack"
def make(n, f): c = D_(256, 256, seed=3, wob=1.2); f(c); c.save(n)
make("item_fire", lambda c: flame_(c, 128, 150, 1.12)); make("item_water", lambda c: drop_(c, 128, 134, 1.60)); make("item_grass", lambda c: bud(c, 128, 134, 1.42))
from PIL import Image
for n in ("fire", "water", "grass"): im = Image.open(f"C:/AI/out/pack/item_{n}.png"); print(n, im.size, im.getbbox())
