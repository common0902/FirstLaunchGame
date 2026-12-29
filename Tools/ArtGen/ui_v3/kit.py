"""원소 마법사 v3 벡터 화풍 도구.
모든 그림은 이 파일의 색·선 규칙만 쓴다. AI 이미지는 쓰지 않는다.
  외곽선 : 짙은 자주 INK 한 색, 바깥선은 굵게 안쪽선은 가늘게
  명암   : 기본색 + 그림자색 2톤. 빛은 항상 왼쪽 위
렌더    : Edge 헤드리스로 SVG를 한 장에 모아 그린 뒤 잘라낸다."""
import os, subprocess, shutil, html
from PIL import Image
INK = "#2b1a3f"
OUT = "C:/AI/out/v3"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
_n = [0]
def uid():
    _n[0] += 1; return f"i{_n[0]}"

def ell(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return f"M{cx-rx},{cy}a{rx},{ry} 0 1,0 {2*rx},0a{rx},{ry} 0 1,0 {-2*rx},0Z"
def rrect(x, y, w, h, r):
    return f"M{x+r},{y}h{w-2*r}a{r},{r} 0 0 1 {r},{r}v{h-2*r}a{r},{r} 0 0 1 {-r},{r}h{-(w-2*r)}a{r},{r} 0 0 1 {-r},{-r}v{-(h-2*r)}a{r},{r} 0 0 1 {r},{-r}Z"
def poly(*p):
    return "M" + "L".join(f"{x},{y}" for x, y in p) + "Z"
def P(d, fill, op=None, tf=""):
    return f'<path d="{d}" fill="{fill}"' + (f' opacity="{op}"' if op is not None else "") + (f' transform="{tf}"' if tf else "") + "/>"
def L(d, col=INK, w=6, tf="", op=None):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' + (f' transform="{tf}"' if tf else "") + (f' opacity="{op}"' if op is not None else "") + "/>"

class Fig:
    """부품을 쌓는 그림. 뒤에 굵은 외곽선을 한 번에 깔고 그 위에 부품을 얹는다."""
    def __init__(s, outer=13, inner=6, ink=INK):
        s.parts, s.outer, s.inner, s.ink = [], outer, inner, ink
    def add(s, d, base, shade=None, off=(12, 12), extra="", line=None, tf="", back=True):
        s.parts.append(("p", d, base, shade, off, extra, s.inner if line is None else line, tf, back)); return s
    def raw(s, svg):
        s.parts.append(("r", svg)); return s
    def svg(s):
        a, b = [], []
        for p in s.parts:
            if p[0] == "r": b.append(p[1]); continue
            _, d, base, shade, off, extra, line, tf, back = p
            t = f' transform="{tf}"' if tf else ""
            if back and s.outer: a.append(f'<path d="{d}"{t} fill="{s.ink}" stroke="{s.ink}" stroke-width="{s.outer*2}" stroke-linejoin="round" stroke-linecap="round"/>')
            c = uid(); g = f'<g{t}><clipPath id="{c}"><path d="{d}"/></clipPath><g clip-path="url(#{c})">'
            if shade:
                g += f'<path d="{d}" fill="{shade}" stroke="{shade}" stroke-width="2"/><path d="{d}" fill="{base}" transform="translate({-off[0]},{-off[1]})"/>'
            else: g += f'<path d="{d}" fill="{base}" stroke="{base}" stroke-width="2"/>'
            g += extra + "</g>"
            if line: g += f'<path d="{d}" fill="none" stroke="{s.ink}" stroke-width="{line}" stroke-linejoin="round" stroke-linecap="round"/>'
            b.append(g + "</g>")
        return "".join(a) + "".join(b)

def sticker(svg, r=5, col=INK):
    """그림 전체 둘레에 둥근 외곽선을 두른다"""
    f = uid()
    return (f'<filter id="{f}" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feMorphology in="SourceAlpha" operator="dilate" radius="{r*.55}"/><feGaussianBlur stdDeviation="{r*.55}"/>'
            f'<feComponentTransfer><feFuncA type="linear" slope="9" intercept="-1.6"/></feComponentTransfer><feComposite in2="SourceGraphic" operator="over" result="a"/><feFlood flood-color="{col}"/><feComposite in2="a" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter><g filter="url(#{f})">{svg}</g>')

def eye(cx, cy, rx, ry, col=INK, hl=True, look=0):
    s = P(ell(cx, cy, rx, ry), col)
    if hl: s += P(ell(cx - rx*0.28 + look, cy - ry*0.42, rx*0.42, ry*0.3), "#fff")
    return s
def group(svg, tf): return f'<g transform="{tf}">{svg}</g>'
def star(cx, cy, r, k=0.48, n=5, rot=-90):
    import math
    pts = []
    for i in range(n*2):
        q = math.radians(rot + 180/n*i); rr = r if i % 2 == 0 else r*k
        pts.append((round(cx + rr*math.cos(q), 2), round(cy + rr*math.sin(q), 2)))
    return poly(*pts)

def render(items, tag, ss=2, W=3600):
    """items: {이름: (가로, 세로, svg본문[, viewBox])} → OUT/이름.png"""
    os.makedirs(OUT, exist_ok=True)
    x = y = row = 0; pos = {}; body = []
    for n, it in sorted(items.items(), key=lambda k: -k[1][1]):
        w, h, s = it[:3]; vb = it[3] if len(it) > 3 else f"0 0 {w} {h}"
        if x + w + 8 > W: x = 0; y += row + 8; row = 0
        pos[n] = (x, y, w, h); row = max(row, h)
        body.append(f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{w}" height="{h}" viewBox="{vb}" preserveAspectRatio="none" overflow="hidden">{s}</svg>')
        x += w + 8
    H = y + row
    p = f"{OUT}/_{tag}.html"; png = f"{OUT}/_{tag}.png"
    open(p, "w", encoding="utf-8").write('<!doctype html><meta charset="utf-8"><style>@font-face{font-family:Jua;src:url("file:///C:/UnityProjects/FirstLaunchGame/Assets/_Project/Fonts/Jua-Regular.ttf")}html,body{margin:0;background:transparent;overflow:hidden}</style>' + "".join(body))
    if os.path.exists(png): os.remove(png)
    prof = f"C:/AI/out/v3/_prof_{tag}"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", f"--user-data-dir={prof}", "--allow-file-access-from-files",
        f"--force-device-scale-factor={ss}", "--default-background-color=00000000", "--virtual-time-budget=2000", f"--window-size={W},{H}", f"--screenshot={png}", "file:///" + p], capture_output=True, timeout=170)
    big = Image.open(png).convert("RGBA")
    for n, (x, y, w, h) in pos.items():
        c = big.crop((x*ss, y*ss, (x+w)*ss, (y+h)*ss))
        c = c.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA") if ss > 1 else c
        c.save(f"{OUT}/{n}.png")
    shutil.rmtree(prof, ignore_errors=True)
    return pos

def sheet(names, path, cell=300, cols=6, bg=(112, 170, 92)):
    rows = (len(names)+cols-1)//cols; s = Image.new("RGB", (cols*cell, rows*cell), bg)
    for k, n in enumerate(names):
        i = Image.open(f"{OUT}/{n}.png").convert("RGBA"); i.thumbnail((cell-10, cell-10), Image.LANCZOS)
        s.paste(i, (k % cols*cell+(cell-i.width)//2, k//cols*cell+(cell-i.height)//2), i)
    s.save(path)
