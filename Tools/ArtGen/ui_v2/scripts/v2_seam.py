"""Check that every tile fits next to every other: compare border rows/columns across variants."""
import numpy as np; from PIL import Image; D="C:/AI/out/v2/ground/"
for n in("forest","swamp","frost"):
    T=[np.asarray(Image.open(f"{D}ground_{n}_{v}.png").convert("RGB")).astype(int) for v in(1,2,3,4)]; w=0
    for a in T:
        for b in T: w=max(w,np.abs(a[:,-1]-b[:,-1]).max(),np.abs(a[-1]-b[-1]).max(),np.abs(a[:40]-b[:40]).max(),np.abs(a[:,:40]-b[:,:40]).max())
    inner=np.abs(T[0][300:700,300:700]-T[1][300:700,300:700]).mean(); wrap=max(np.abs(T[0][:,0]-T[0][:,-1]).mean(),np.abs(T[0][0]-T[0][-1]).mean()); print(n,"max border difference",w,"inside difference %.1f"%inner,"wrap step %.1f"%wrap)
