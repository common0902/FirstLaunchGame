"""광고 보기 기호: 크림색 화면 속의 재생 세모 (ui_* 기호와 같은 붓)"""
import sys; sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog"); import os; from fog import *
os.makedirs("C:/AI/out/firecol", exist_ok=True); k = Fog(96, 96, seed=6, ss=6, wob=.6); C0 = "#f8f4e2"
k.fill([(10, 26, 1), (18, 18), (78, 18), (86, 26, 1), (88, 48), (86, 70, 1), (78, 78), (18, 78), (10, 70, 1), (8, 48)], C0); k.cut([(36, 32, 1), (68, 48, 1), (36, 64, 1)]) if hasattr(k, "cut") else None
k.image(1).save("C:/AI/out/firecol/ui_ad.png")
