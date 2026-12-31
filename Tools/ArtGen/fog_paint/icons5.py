"""풀 스킬 아이콘 5개: 새 풀 그림을 그대로 담는다"""
import sys, os; sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog"); import icons, fog; from icons import *; from PIL import Image
G5 = "C:/AI/out/grass5"; ink.OUT = fog.OUT = G5; fx = lambda n, size=150, rot=0, x=96, y=96: (lambda c: c.paste(n, x, y, size, rot))
def vine(c): im = Image.open(G5+"/vine.png"); c.paste(im.crop((60, 0, 360, 128)), 96, 96, 214, -40)
def shield(c): c.paste("thorn_shield", 96, 96, 170); c.paste("sprout", 97, 92, 76)
IT = {"icon_vine_chain": T("grass", vine), "icon_bramble": T("grass", fx("thorn_patch", 172)), "icon_flytrap": T("grass", fx("flytrap_head", 160, 0, 92, 96)), "icon_thorn_shield": T("grass", shield), "icon_world_tree": T("ult_grass", fx("world_tree", 162, 0, 96, 98))}
if __name__ == "__main__":
    for n, f in IT.items(): ink.OUT = fog.OUT = G5; c = f(); ink.OUT = fog.OUT = "C:/AI/out/pack"; c.save(n)
    A = "C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/Icons/"; N = ["icon_fireball", "icon_flame_ring", "icon_fire_pillar", "icon_meteor", "icon_abyss_vortex", "icon_water_jet", "icon_torrent"]+list(IT); S = Image.new("RGB", (12*130, 130), "#f4efdb")
    for i, n in enumerate(N): p = f"C:/AI/out/pack/{n}.png"; z = Image.open(p if os.path.exists(p) else A+n+".png").convert("RGBA").resize((122, 122), Image.LANCZOS); S.paste(z, (i*130+4, 4), z)
    S.save("C:/AI/out/p3d/s_icons5.png")
