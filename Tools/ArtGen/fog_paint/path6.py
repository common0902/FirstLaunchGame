"""길 그림을 또렷하게: 몸통 색을 바닥과 벌리고, 가장자리에 짙은 테와 바깥 그늘을 준다. 세로로는 이어져야 하므로 위아래를 감아서 흐린다"""
import sys, numpy as np; from PIL import Image; from scipy import ndimage as N
SRC, OUT = sys.argv[1], sys.argv[2]
hx = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255
gb = lambda a, s: N.gaussian_filter(a, s, mode=("wrap", "constant"))
# 이름: (몸통 색을 이쪽으로 당긴다, 세기, 대비, 테 색, 안쪽 그늘 색, 가장자리 띠를 이쪽으로)
V = {"forest": ("#e6d09f", .66, 1.5, "#7d8f5e", "#c4a566", "#b9c98c"), "swamp": ("#6fa39c", .62, 1.35, "#86683f", "#4b7f7e", "#c39a62"),
     "frost": ("#9dc0db", .48, 1.55, "#6f93b3", "#7ea4c2", "#f4fafd"), "ember": ("#a8837a", .42, 1.5, "#85564a", "#8a6158", "#edcdb8")}
for n, (body, k, con, rim, deep, bank) in V.items():
    im = np.asarray(Image.open(f"{SRC}/path_{n}.png").convert("RGBA"), float)/255; c, a = im[..., :3], im[..., 3]; H, W = a.shape; L = c@[.3, .59, .11]
    solid = a > .5; dist = N.distance_transform_edt(np.vstack([solid]*3))[H:2*H]; mid = np.clip((dist-38)/26, 0, 1); mid = gb(mid, 5)         # 가운데 = 걷는 곳, 바깥 = 둔덕
    if n == "swamp": mid = gb(((c[..., 1]-c[..., 0]) > .03).astype(float), 2.5)                                                            # 물과 흙둑은 색으로 갈린다
    m = (c*solid[..., None]).sum((0, 1))/solid.sum(); t = np.clip(m+(c-m)*con, 0, 1); ml = m@[.3, .59, .11]; lift = (L-ml)[..., None]*con     # 색을 당겨도 밝고 어두운 무늬는 남긴다
    to = lambda h, kk: t*(1-kk)+np.clip(hx(h)+lift*.9, 0, 1)*kk
    o = to(bank, .55)*(1-mid[..., None])+to(body, k)*mid[..., None]
    d = np.clip(1-np.abs(mid-.35)/.35, 0, 1)*.34*(0.6 if n == "frost" else 1); o = o*(1-d[..., None])+hx(deep)*d[..., None]                    # 둔덕 안쪽으로 떨어지는 그늘
    r = np.clip(1-(dist-1)/8, 0, 1)*solid*.62; o = o*(1-r[..., None])+hx(rim)*r[..., None]                                                     # 바깥 테
    sh = np.clip(gb(solid.astype(float), 11)*1.5, 0, 1)*.42*(1-a); A = a+sh*(1-a); col = (o*a[..., None]+hx(rim)*.72*(sh*(1-a))[..., None])/np.maximum(A, 1e-4)[..., None]
    Image.fromarray((np.clip(np.dstack([col, A]), 0, 1)*255+.5).astype("uint8")).save(f"{OUT}/path_{n}.png")
