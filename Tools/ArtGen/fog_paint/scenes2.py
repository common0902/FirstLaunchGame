"""로비 풍경의 보스를 맵의 속성에 맞춘다: 황혼 늪은 물 모습, 서리 폐허는 눈 모습의 이끼뿔. 풍경 자체는 ui_fog/scenes.py 그대로다"""
import sys, os; sys.path.insert(0, "C:/AI/p3d")
import importlib.util, ground7; from elem import *
_s = importlib.util.spec_from_file_location("scenes", "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog/scenes.py"); scenes = importlib.util.module_from_spec(_s); _s.loader.exec_module(scenes)
OUT = "C:/AI/out/ember"
def with_boss(kind):
    b = boss(kind, 0)
    def beast(im, col, k, w, y, x=None):
        a = np.asarray(b, np.float32).copy(); h, n = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:n]/1.5; eye_ = np.zeros((h, n), bool)
        for s in (-1, 1): eye_ |= (((xx-(320+s*45))/24)**2+((yy-320)/27)**2 < 1)                     # 눈만 안개에 묻히지 않는다
        e = (eye_ & (a[..., :3].min(-1) > 150))[..., None]; m = a[..., :3]; q = k*(1-.35*np.clip((m.max(-1, keepdims=True)-m.min(-1, keepdims=True)-60)/80, 0, 1))
        a[..., :3] = np.where(e, m, m*(1-q)+np.array(rgb(col))*q); a = np.concatenate([a[..., :3]*a[..., 3:]/255, a[..., 3:]], -1).astype(np.uint8)
        z = Image.fromarray(a, "RGBa").resize((w, round(w*b.height/b.width)), Image.LANCZOS).convert("RGBA"); x = x or scenes.W; im.paste(z, (round(x-w/2), round(y-z.height)), z); return [(x+s*45/640*w, y-z.height+z.height*320/724) for s in (-1, 1)]
    return beast
if __name__ == "__main__":
    import chars; chars.boss_raw().save(OUT+"/beast_big.png"); scenes.OUT = OUT; keep = scenes.beast; R = "C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/Stage/"; S = Image.new("RGB", (2080, 1040), "#222")
    for i, (n, kind, f) in enumerate((("scene_swamp", "water", scenes.swamp), ("scene_frost", "frost", scenes.frost))):
        scenes.beast = keep; o = f().convert("RGB"); p = Image.open(R+n+".png").convert("RGB"); d = np.abs(np.asarray(o, np.int16)-np.asarray(p, np.int16)); print(n, "원본과 차이 최대", d.max(), "평균 %.3f" % d.mean())
        scenes.beast = with_boss(kind); z = f().convert("RGB"); z.save(f"{OUT}/{n}.png"); S.paste(p.resize((515, 1030), Image.LANCZOS), (i*1040, 0)); S.paste(z.resize((515, 1030), Image.LANCZOS), (i*1040+520, 0))
    S.save(OUT+"/_scenes2.png")
