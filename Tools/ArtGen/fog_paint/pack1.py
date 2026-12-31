"""게임에 들어갈 크기로 묶기: 장비(투명, 256), 패시브(어두운 원판 + 그림, 192), 금화·자석·자물쇠, 보석(은은한 빛무리)"""
import sys, os; sys.path.insert(0, "C:/AI/p3d"); from PIL import Image, ImageDraw, ImageFilter; import numpy as np
Q_ = "C:/AI/out/p3d/q"; O = "C:/AI/out/pack"; os.makedirs(O, exist_ok=True); A = "C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/"
L = lambda n, d=Q_: Image.open(f"{d}/{n}.png").convert("RGBA")
def pre(im): a = np.asarray(im, np.float32)/255; a = a.copy(); a[..., :3] *= a[..., 3:]; return Image.fromarray((a*255+.5).astype(np.uint8), "RGBa")
def rs(im, w, h): return pre(im).resize((w, h), Image.LANCZOS).convert("RGBA")
def fit(im, box, size, dy=0):                            # 그림이 있는 부분만 잘라 size 정사각 안 box 크기로 맞춘다
    b = Image.eval(im.getchannel("A"), lambda v: 255 if v > 40 else 0).getbbox(); im = im.crop(b); k = box/max(im.size); im = rs(im, max(1, round(im.width*k)), max(1, round(im.height*k))); S = Image.new("RGBA", (size, size), (0, 0, 0, 0)); S.alpha_composite(im, ((size-im.width)//2, (size-im.height)//2+dy)); return S
def fitg(im, box, size, edge=26):                        # 빛나는 물건: 몸체(진한 부분)로 크기를 맞추고 빛무리는 자르지 않고 가장자리에서 스러지게 한다
    b = Image.eval(im.getchannel("A"), lambda v: 255 if v > 150 else 0).getbbox(); k = box/max(b[2]-b[0], b[3]-b[1]); z = rs(im, round(im.width*k), round(im.height*k)); x, y = round(size/2-(b[0]+b[2])/2*k), round(size/2-(b[1]+b[3])/2*k)
    S = Image.new("RGBA", (size, size), (0, 0, 0, 0)); S.paste(z, (x, y)); a = np.asarray(S).copy(); q = np.minimum(np.arange(size), size-1-np.arange(size)); f = np.clip(np.minimum(q[None], q[:, None])/edge, 0, 1); f = f*f*(3-2*f); A_ = a[..., 3].astype(np.float32); solid = np.clip((A_-150)/60, 0, 1); a[..., 3] = (A_*(f+(1-f)*solid)).astype(np.uint8); return Image.fromarray(a)
if __name__ == "__main__":
    for n in "staff wand necklace gloves robe cloak belt boots".split(): im = L("eq_"+n); (fitg(im, 222, 256) if n == "wand" else fit(im, 244, 256)).save(f"{O}/eq_{n}.png")
    for n, b in (("damage", 144), ("cooldown", 146), ("area", 140), ("speed", 138), ("heal", 122)):
        d = L("disc_heal" if n == "heal" else "disc_pass"); d.alpha_composite(fit(L("icon_"+n), b, 192, 4 if n == "heal" else 0)); d.save(f"{O}/icon_{n}.png")
    fit(L("coin"), 184, 192).save(f"{O}/coin.png"); fit(L("icon_lock"), 172, 192).save(f"{O}/icon_lock.png"); [L("emblem_"+k).save(f"{O}/emblem_{k}.png") for k in ("fire", "water", "grass")]
    old = Image.open(A+"Sprites/magnet.png").convert("RGBA"); print("magnet", old.size, old.getbbox())
    # 보석: 크림색 등불빛이 둘레를 받쳐 초록·모래·얼음 바닥 어디서나 떠 보인다
    for n, h, c, b in (("xp_orb", 64, "#0f9c96", .92), ("xp_orb_mid", 96, "#3a7be0", .88), ("xp_orb_large", 128, "#a44bd0", .80)):
        yy, xx = np.mgrid[0:h, 0:h]; r = np.hypot(xx-h/2+.5, yy-h/2+.5)/(h/2); a = np.clip(1-r, 0, 1); hal = np.zeros((h, h, 4), np.float32); w = np.clip(1-r/.72, 0, 1)**.8; C = np.array([int(c[i:i+2], 16) for i in (1, 3, 5)]); hal[..., :3] = C*(1-w[..., None])+np.array([255, 250, 226])*w[..., None]; hal[..., 3] = 255*np.clip(.62*np.clip(1-r/.98, 0, 1)**.75, 0, .58); im = Image.fromarray(hal.astype(np.uint8), "RGBA"); im.alpha_composite(fit(L(n), round(h*b), h)); im.save(f"{O}/{n}.png")
    fit(L("icon_heal"), 176, 192).save(f"{O}/ui_heart.png")
    h = 128; yy, xx = np.mgrid[0:h, 0:h]; r = np.hypot(xx-h/2+.5, yy-h/2+.5)/(h/2); hal = np.zeros((h, h, 4), np.float32); hal[..., :3] = (255, 246, 214); hal[..., 3] = 255*np.clip(.70*np.clip(1-r, 0, 1)**.8, 0, .60); im = Image.fromarray(hal.astype(np.uint8), "RGBA"); im.alpha_composite(fit(L("magnet"), 102, 128)); im.save(f"{O}/magnet.png")
    N = sorted(os.listdir(O)); W = 170; S = Image.new("RGB", (9*W, ((len(N)+8)//9)*W), "#f4efdb")
    for i, n in enumerate(N): z = Image.open(f"{O}/{n}").convert("RGBA"); z.thumbnail((160, 160)); S.paste(z, (i % 9*W+5, i//9*W+5), z)
    S.save("C:/AI/out/p3d/s_pack.png")
