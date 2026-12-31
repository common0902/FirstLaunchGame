"""파도 앞면(wave_crest): 칼로 자른 듯한 양 끝을 뒤로 살짝 말리며 가늘어지게 한다. 나머지 모양·색은 그대로"""
import numpy as np, sys; from PIL import Image
A = "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/growth_before/_Project/Art/Sprites/wave_crest.png"; B = "C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/Sprites/wave_crest.png"
import os; src = Image.open(A if os.path.exists(A) else B).convert("RGBA"); W, H = src.size; K = 4
a = np.asarray(src, np.float32)/255; a = a.copy(); a[..., :3] *= a[..., 3:]                       # 색 번짐 없게 미리 곱한다
big = np.stack([np.asarray(Image.fromarray(a[..., c]).resize((W*K, H*K), Image.BICUBIC)) for c in range(4)], 2).clip(0, 1); w, h = W*K, H*K
u = np.abs((np.arange(h)+.5)/h*2-1); e = np.clip((u-.70)/.30, 0, 1)                                  # 끝 13%씩만 달라진다
T = np.sqrt(np.clip(1-e**2.4, 0, 1)); back = 26*K*e**1.6+6*K*u**2                                     # 두께, 뒤로 밀리는 거리
FR = w*.56; out = np.zeros_like(big); X = np.arange(w, dtype=np.float32)
for y in range(h):
    if T[y] < .02: continue
    sx = FR-(FR-back[y]-X)/T[y]; i = np.floor(sx).astype(int); f = (sx-i)[:, None]; ok = (i >= 0) & (i < w-1); r = np.zeros((w, 4), np.float32); r[ok] = big[y, i[ok]]*(1-f[ok])+big[y, i[ok]+1]*f[ok]; out[y] = r
o = np.stack([np.asarray(Image.fromarray(out[..., c]).resize((W, H), Image.LANCZOS)) for c in range(4)], 2).clip(0, 1); al = o[..., 3:]; rgb = np.where(al > 1e-3, o[..., :3]/np.maximum(al, 1e-3), 0)
Image.fromarray((np.concatenate([rgb.clip(0, 1), al], 2)*255+.5).astype(np.uint8)).save("C:/AI/out/pack/wave_crest.png")
if __name__ == "__main__":
    S = Image.new("RGB", (1000, 700), "#bcd2bd"); z = Image.open("C:/AI/out/pack/wave_crest.png"); S.paste(src, (60, 30), src); S.paste(z, (380, 30), z); g = z.resize((90, 360), Image.LANCZOS).rotate(-30, expand=True, resample=Image.BICUBIC); S.paste(g, (680, 150), g); S.save("C:/AI/out/p3d/s_wave.png")
