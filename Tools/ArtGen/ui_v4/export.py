"""캐릭터와 동작 그림을 게임용 정사각 그림으로 내보낸다. 발은 위에서 90%."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import *
import chars, foes
def fit(c, side, dx, dy, px):
    im = c.image(); S = Image.new("RGBA", (side, side)); S.paste(im, (dx, dy)); a = np.asarray(S, np.float32)/255; a = a.copy(); a[..., :3] *= a[..., 3:]; r = Image.fromarray((a*255+.5).astype(np.uint8), "RGBa").resize((px, px), Image.LANCZOS); return r.convert("RGBA")
P = (580, 60, 14); SL = (300, 0, 22); BA = (430, 5, 50); GO = (460, 0, 2); BO = (890, 35, 0)
J = {"player": (lambda: chars.wizard(0), P, 384), "player_walk1": (lambda: chars.wizard(1), P, 384), "player_walk2": (lambda: chars.wizard(2), P, 384), "hero": (lambda: chars.wizard(0, 4), P, 640),
     "slime": (lambda: foes.slime(0), SL, 256), "slime_2": (lambda: foes.slime(1), SL, 256), "slime_3": (lambda: foes.slime(2), SL, 256), "bat": (lambda: foes.bat(0), BA, 256), "bat_2": (lambda: foes.bat(1), BA, 256), "bat_3": (lambda: foes.bat(2), BA, 256),
     "golem": (lambda: foes.golem(0), GO, 320), "golem_2": (lambda: foes.golem(1), GO, 320), "golem_3": (lambda: foes.golem(2), GO, 320), "boss": (lambda: foes.boss(0), BO, 640), "boss_2": (lambda: foes.boss(1), BO, 640), "boss_3": (lambda: foes.boss(2), BO, 640)}
def shadow():
    c = Canvas(256, 64, line=4, ss=4, seed=2, wob=1); c.fill(ell(128, 32, 118, 25), "#0b080f", .5); return c.image()
def circles():
    from shutil import copy
def job(n):
    if n == "shadow": return shadow().save(f"{OUT}/{n}.png")
    f, (side, dx, dy), px = J[n]; fit(f(), side, dx, dy, px).save(f"{OUT}/{n}.png")
if __name__ == "__main__":
    import time; from multiprocessing import Pool
    t = time.time(); names = [n for n in list(J)+["shadow"] if len(sys.argv) < 2 or n in sys.argv[1:]]
    with Pool(4) as p: p.map(job, names, chunksize=1)
    print(len(names), round(time.time()-t, 1)); sheet(list(J)+["shadow"], OUT+"/s_char.png", 300, 6)
