"""스킬·장비·패시브 아이콘 (192x192). 바탕 칸 + 굵은 선 그림. 이펙트와 같은 그림을 써서 화면과 아이콘이 일치한다."""
from kit import *
import fx, chars
T = {"fire": ("#ff8a3c", "#d8402e", "#ffc06a"), "water": ("#4fb4ff", "#2468d8", "#9fdcff"), "grass": ("#7ccf4e", "#2f9450", "#c2f07a"), "pass": ("#9a86f0", "#5f48c0", "#cdc2ff"),
     "ult_fire": ("#ff7a34", "#b92436", "#ffd84a"), "ult_water": ("#3a9cf8", "#2446b4", "#ffd84a"), "ult_grass": ("#66c04c", "#1f7a4a", "#ffd84a"), "hidden": ("#6a5af0", "#33208c", "#ffd84a"), "heal": ("#5fdca0", "#1f9a78", "#b8ffd8"), "equip": ("#8f78ea", "#5a42b8", "#8f78ea")}
def tile(kind, art, frame=True):
    a, b, ln = T[kind]; c = uid(); d = rrect(9, 9, 174, 174, 40)
    s = P(rrect(3, 3, 186, 186, 46), INK) + f'<clipPath id="{c}"><path d="{d}"/></clipPath><g clip-path="url(#{c})">' + P(d, b) + P(ell(96, 66, 118, 92), a) + P(ell(70, 36, 62, 30), "#fff", .14) + "</g>"
    if frame: s += L(rrect(13, 13, 166, 166, 36), ln, 8)
    return s + art
def fit(svg, w, h, cx=96, cy=96, size=140, rot=0):
    k = size/max(w, h); return f'<g transform="translate({cx},{cy}) rotate({rot}) scale({k}) translate({-w/2},{-h/2})">{svg}</g>'
F, W, G = fx.FIRE, fx.WATER, fx.GRASS

def flame(x, y, k, c=F):
    o = "M0,58C-38,58 -54,30 -46,2C-42,-14 -34,-20 -32,-36C-20,-30 -16,-22 -14,-12C-10,-34 0,-52 20,-64C18,-44 28,-34 38,-18C52,4 54,58 0,58Z"
    m = "M0,54C-24,54 -34,36 -28,16C-24,4 -18,0 -14,-10C-8,-4 -6,2 -4,8C0,-8 8,-18 14,-24C16,-8 34,6 32,26C30,44 18,54 0,54Z"; h = "M0,52C-14,52 -20,42 -16,28C-12,20 -4,18 2,4C10,14 20,22 18,34C16,46 10,52 0,52Z"
    return f'<g transform="translate({x},{y}) scale({k})">' + edge(o, INK, 14) + P(o, c[1]) + P(m, c[2]) + P(h, c[3]) + "</g>"
def drop(x, y, k):
    f = Fig(outer=7, inner=4); f.add("M0,-60C16,-34 44,-4 44,22C44,46 24,62 0,62C-24,62 -44,46 -44,22C-44,-4 -16,-34 0,-60Z", W[2], W[1], (9, 7), P("M-30,18C-30,2 -18,-16 -8,-28C-12,-8 -18,8 -16,26C-18,38 -30,34 -30,18Z", W[4]))
    return f'<g transform="translate({x},{y}) scale({k})">{f.svg()}</g>'
def bigleaf(x, y, k):
    f = Fig(outer=7, inner=4); f.add("M-44,50C-60,4 -34,-48 46,-56C54,14 16,58 -30,42L-46,60Z", G[2], G[1], (8, 8), L("M-36,46C-14,14 8,-12 30,-36M-12,18L-16,-14M-12,18L20,14M8,-8L6,-30M8,-8L28,-10", G[3], 6))
    return f'<g transform="translate({x},{y}) scale({k})">{f.svg()}</g>'
from fx import edge
def disc(kind, art):
    a, b, ln = T[kind]
    return P(ell(96, 96, 93), INK) + P(ell(96, 96, 86), ln) + P(ell(96, 96, 77), b) + P(ell(96, 86, 72, 64), a) + art

def sword(c1="#f0f4ff", c2="#b4bfe0", grip="#7d4630", guard=GOLD if False else "#ffc83d"):
    f = Fig(outer=7, inner=5)
    f.add("M-13,30V-58L0,-82L13,-58V30Z", c1, None, (0, 0), P("M0,-90H20V40H0Z", c2)); f.add(rrect(-32, 28, 64, 17, 8), guard, "#e8932a", (0, 6)); f.add(rrect(-9, 45, 18, 30, 5), grip, "#56302a", (5, 0)); f.add(ell(0, 80, 11), guard, "#e8932a", (3, 3))
    return f.svg()
def book():
    f = Fig(outer=8, inner=6)
    f.add("M22,52C50,38 78,42 96,56C114,42 142,38 170,52V148C142,136 114,140 96,152C78,140 50,136 22,148Z", "#7c4be0", "#5a2fb4", (0, 10))
    f.add("M34,48C56,36 80,40 96,54V140C80,128 56,126 34,134Z", "#fff6e0", "#e6d3b4", (8, 0), L("M48,66Q64,60 82,68M48,86Q64,80 82,88M48,106Q64,100 82,108", "#c9b08c", 6)); f.add("M158,48C136,36 112,40 96,54V140C112,128 136,126 158,134Z", "#fff6e0", "#e6d3b4", (-6, 0), L("M144,66Q128,60 110,68M144,86Q128,80 110,88M144,106Q128,100 110,108", "#c9b08c", 6))
    return f.svg()
def shield(c1="#7c4be0", c2="#5a2fb4"):
    f = Fig(outer=8, inner=6); d = "M96,20C118,34 144,38 164,36C168,92 150,140 96,172C42,140 24,92 28,36C48,38 74,34 96,20Z"
    f.add(d, "#dfe4fa", "#a8b0d8", (8, 8)); f.add("M96,40C114,50 130,54 146,54C146,96 132,130 96,152C60,130 46,96 46,54C62,54 78,50 96,40Z", c1, c2, (9, 8), back=False); f.add(star(96, 96, 34), "#ffc83d", "#e8932a", (6, 5), back=False)
    return f.svg()
def lock():
    f = Fig(outer=8, inner=6); f.add("M52,92V64C52,8 140,8 140,64V92H118V66C118,38 74,38 74,66V92Z", "#dfe4fa", "#a8b0d8", (8, 0)); f.add(rrect(32, 84, 128, 90, 22), "#ffc83d", "#e8932a", (9, 10), P(rrect(42, 92, 60, 12, 6), "#ffe79a")); f.raw(P(ell(96, 122, 14), INK) + P("M90,126h12l5,28h-22Z", INK)); return f.svg()

def boot(c1="#b8713f", c2="#7d4630"):
    f = Fig(outer=8, inner=6)
    f.add("M56,46H112V108C122,118 154,116 160,138C162,150 158,156 148,156H60C52,156 50,150 52,142C58,120 56,90 56,46Z", c1, c2, (9, 9)); f.add(rrect(46, 34, 76, 26, 12), "#ffe2b8", "#e0b07c", (0, 9)); f.add("M50,146H161C162,160 156,166 146,166H62C52,166 49,158 50,146Z", "#56302a"); f.add(rrect(58, 92, 56, 15, 5), "#56302a"); f.add(rrect(76, 87, 22, 25, 5), "#ffc83d", "#e8932a", (4, 4), P(rrect(83, 94, 8, 11, 2), INK), back=False)
    return f.svg()
def wing():
    f = Fig(outer=8, inner=5); f.add("M84,96C60,98 24,88 14,50C30,60 40,60 50,58C38,50 32,40 30,28C48,42 66,46 82,56C92,64 96,84 84,96Z", "#ffffff", "#c4d4f8", (4, 8), L("M50,58C62,66 72,70 82,72M36,74C52,82 68,84 80,84", "#9fb4e8", 5)); return f.svg()
def glove():
    f = Fig(outer=8, inner=6)
    f.add("M34,86C24,74 40,60 54,72L66,86V44C66,28 86,28 86,44V38C86,20 108,20 108,38V44C108,28 130,28 130,46V60C130,48 150,48 150,64V112C150,130 144,136 142,142H72C70,128 48,104 34,86Z", "#b8713f", "#7d4630", (9, 9), L("M86,44V82M108,42V82M130,58V86", INK, 5)); f.add(rrect(62, 134, 92, 34, 12), "#ffe2b8", "#e0b07c", (0, 10)); f.add(poly((106, 96), (120, 110), (106, 124), (92, 110)), "#36b8ff", "#1f7fd6", (4, 4), back=False); return f.svg()
def belt():
    f = Fig(outer=8, inner=6); f.add("M14,82C60,70 132,70 178,82V122C132,110 60,110 14,122Z", "#b8713f", "#7d4630", (0, 12), "".join(P(ell(x, 98, 5), INK) for x in (32, 50, 142, 160))); f.add(rrect(64, 56, 64, 80, 16), "#ffc83d", "#e8932a", (8, 8), P(rrect(70, 62, 34, 10, 5), "#ffe79a")); f.add(ell(96, 96, 18), "#ff5a3c", "#c9302c", (6, 6), P(ell(89, 88, 6, 5), "#ffc0a8"), back=False); return f.svg()
def necklace():
    s = L("M36,22C36,84 66,104 96,108C126,104 156,84 156,22", INK, 22) + L("M36,22C36,84 66,104 96,108C126,104 156,84 156,22", "#ffc83d", 10) + L("M36,22C36,84 66,104 96,108C126,104 156,84 156,22", "#e8932a", 10).replace('stroke-width="10"', 'stroke-width="10" stroke-dasharray="1 17"')
    f = Fig(outer=8, inner=6); f.add(poly((96, 84), (132, 116), (96, 172), (60, 116)), "#53e0d8", "#1f9ec0", (0, 0), P(poly((96, 84), (132, 116), (96, 172), (108, 116)), "#1f9ec0") + P(poly((96, 84), (108, 116), (60, 116)), "#d6fffa")); f.add(ell(96, 88, 14), "#ffc83d", "#e8932a", (4, 4)); return s + f.svg()
def robe(c1="#7c4be0", c2="#5a2fb4", tr="#ffc83d", tr2="#e8932a"):
    f = Fig(outer=8, inner=6)
    f.add("M66,34L30,64L14,112L46,124L62,92Z", c1, c2, (6, 8), P("M8,100l44,16l-8,20l-44,-14Z", tr)); f.add("M126,34L162,64L178,112L146,124L130,92Z", c1, c2, (6, 8), P("M184,100l-44,16l8,20l44,-14Z", tr))
    f.add("M62,32C84,44 108,44 130,32L140,96L156,162C116,174 76,174 36,162L52,96Z", c1, c2, (10, 4), P("M28,148C76,160 116,160 164,148V180H28Z", tr) + P("M96,40V176", c2) + L("M96,60V150", c2, 7)); f.add("M58,32C70,20 122,20 134,32L118,66L96,78L74,66Z", "#fff0cf", "#d9b48c", (0, 8)); f.add(rrect(50, 98, 92, 17, 6), "#7d4630"); f.add(rrect(82, 92, 28, 29, 7), tr, tr2, (5, 5), back=False); return f.svg()
def cloak():
    f = Fig(outer=8, inner=6); f.add("M64,38C44,82 30,128 24,162C40,170 50,154 66,164C80,172 90,158 104,166C118,172 130,156 144,164C156,170 162,166 168,162C162,128 148,82 128,38Z", "#2fc4b4", "#16879a", (12, 4), L("M74,70C66,104 60,130 58,150M118,70C126,104 132,130 134,150M96,72V152", "#16879a", 7)); f.add("M54,38C66,18 126,18 138,38C134,60 116,66 96,66C76,66 58,60 54,38Z", "#fff0cf", "#d9b48c", (0, 9)); f.add(ell(96, 58, 15), "#ffc83d", "#e8932a", (5, 5)); return f.svg()
def staff():
    f = Fig(outer=8, inner=6); f.add("M-9,-20H9L7,96C6,104 -6,104 -7,96Z", "#a5673f", "#7d4630", (6, 0)); f.add("M0,-14C-34,-18 -44,-50 -28,-76C-26,-54 -16,-42 0,-42C16,-42 26,-54 28,-76C44,-50 34,-18 0,-14Z", "#a5673f", "#7d4630", (6, 6)); f.add(ell(0, -74, 25), "#53d6ff", "#2a8fe6", (8, 8), P(ell(-9, -84, 8, 7), "#e8fbff")); return f'<g transform="translate(92,104) rotate(38) scale(.92)">{f.svg()}</g>'
def wand():
    f = Fig(outer=8, inner=6); f.add("M-9,-16H9L6,92C5,100 -5,100 -6,92Z", "#7d4630", "#56302a", (6, 0)); f.add(rrect(-16, -24, 32, 18, 7), "#ffc83d", "#e8932a", (0, 6)); f.add(ell(0, 92, 12), "#ffc83d", "#e8932a", (4, 4)); return f'<g transform="translate(88,108) rotate(38) scale(.92)">{f.svg()}{flame(0, -72, .86)}</g>'
def clock():
    f = Fig(outer=8, inner=6); f.add(rrect(84, 18, 24, 24, 7), "#ffc83d", "#e8932a", (4, 4)); f.add(ell(96, 106, 64), "#ffc83d", "#e8932a", (9, 9)); f.add(ell(96, 106, 48), "#fff6e0", "#e6d3b4", (-6, -6), "".join(P(ell(96+38*__import__('math').cos(i*1.5708), 106+38*__import__('math').sin(i*1.5708), 4.5), INK) for i in range(4)), back=False); f.raw(L("M96,106V76M96,106L118,118", INK, 9)); f.raw(P(ell(96, 106, 7), "#ff5a3c")); return f.svg()
def crystal():
    f = Fig(outer=8, inner=6)
    for p, m in (([(40, 82), (62, 104), (66, 160), (34, 160), (22, 116)], 44), ([(152, 82), (170, 116), (158, 160), (126, 160), (130, 104)], 146)): f.add(poly(*p), "#b98cff", "#7a45dc", (9, 0))
    f.add(poly((96, 18), (128, 58), (122, 164), (70, 164), (64, 58)), "#c9a4ff", None, (0, 0), P(poly((96, 18), (128, 58), (122, 164), (98, 164), (104, 66)), "#8650e6") + P(poly((96, 18), (104, 66), (64, 58)), "#f0e4ff")); return f.svg()
def aim():
    s = ""
    for r, c in ((66, "#fff"), (42, "#ffc83d"), (18, "#ff5a3c")): s += P(ell(96, 96, r+8), INK) + P(ell(96, 96, r), c) + (P(ell(96, 96, r-12), T["pass"][1]) if r == 66 else "")
    f = Fig(outer=7, inner=4)
    for a in range(4): f.add(poly((-14, -58), (14, -58), (0, -84)), "#fff", None, tf=f"translate(96,96) rotate({a*90})")
    return s + f.svg()
def cloud():
    f = Fig(outer=8, inner=6); f.add("M52,104C20,104 20,62 50,62C50,30 98,22 112,46C140,34 164,56 156,80C172,88 164,104 148,104Z", "#ffffff", "#bcd8fa", (6, 12)); s = f.svg()
    for x, y in ((54, 138), (96, 150), (138, 138)): s += drop(x, y, .3)
    return s
def wavei():
    f = Fig(outer=8, inner=6); f.add("M18,162C20,110 34,56 88,34C130,18 168,44 168,82C160,66 138,62 128,76C118,92 130,112 152,110C150,134 164,150 178,162C130,170 60,170 18,162Z", W[2], W[1], (12, 12), P("M36,150C40,110 54,74 88,56C80,84 84,116 104,140C80,152 56,154 36,150Z", W[3], .75))
    s = f.svg()
    fo = ((96, 38, 15), (120, 34, 14), (144, 42, 15), (162, 60, 13), (166, 80, 9)); s += "".join(P(ell(x, y, r+6), INK) for x, y, r in fo) + "".join(P(ell(x, y, r), "#fff") for x, y, r in fo); return s
def heart(k=1, cx=96, cy=96, cross=False):
    f = Fig(outer=8, inner=6); f.add("M0,62C-40,34 -66,8 -62,-22C-58,-54 -18,-58 0,-28C18,-58 58,-54 62,-22C66,8 40,34 0,62Z", "#ff5470", "#c92c58", (10, 9), P(ell(-32, -24, 13, 9), "#ffc2cf", None, "rotate(-30 -32 -24)"))
    if cross: f.raw(P("M-11,-30H11V-13H28V9H11V26H-11V9H-28V-13H-11Z", INK) + P("M-6,-25H6V-8H23V4H6V21H-6V4H-23V-8H-6Z", "#fff"))
    return f'<g transform="translate({cx},{cy}) scale({k})">{f.svg()}</g>'
def skullw():
    return P("M48,8C22,8 8,24 8,44C8,56 14,64 22,68V82Q22,88 28,88H68Q74,88 74,82V68C82,64 88,56 88,44C88,24 74,8 48,8Z", "#fff") + P(ell(32, 46, 10, 11), INK) + P(ell(64, 46, 10, 11), INK) + P(poly((48, 56), (54, 66), (42, 66)), INK) + L("M40,76V88M56,76V88", INK, 5)

I = {}
I["emblem_fire"] = disc("fire", flame(96, 98, .98)); I["emblem_water"] = disc("water", drop(96, 94, .92)); I["emblem_grass"] = disc("grass", bigleaf(98, 96, .94))
for n, a in (("belt", belt()), ("boots", boot()), ("cloak", cloak()), ("gloves", glove()), ("necklace", necklace()), ("robe", robe()), ("staff", staff()), ("wand", wand())): I["eq_"+n] = tile("equip", f'<g transform="translate(96,96) scale(.84) translate(-96,-96)">{a}</g>', False)
fxi = lambda n, size=134, rot=0, cx=96, cy=96: sticker(fit(fx.ITEMS[n][2], fx.ITEMS[n][0], fx.ITEMS[n][1], cx, cy, size*.96, rot), 5)
I["icon_fireball"] = tile("fire", fxi("fireball", 150, -35)); I["icon_flame_ring"] = tile("fire", fxi("flame_ring", 144)); I["icon_fire_pillar"] = tile("ult_fire", fxi("pillar", 146)); I["icon_great_pillar"] = tile("hidden", fxi("pillar_blue", 142) + f'<g transform="translate(150,42)">{(lambda f: (f.add(star(0,0,26),"#ffc83d","#e8932a",(6,5)), f.svg())[1])(Fig(outer=6,inner=4))}</g>')
I["icon_flame_sword"] = tile("fire", flame(96, 92, 1.12) + f'<g transform="translate(96,98) rotate(40) scale(.88)">{sword()}</g>'); I["icon_meteor"] = tile("fire", fxi("meteor", 176, 32, 100, 92))
I["icon_abyss_vortex"] = tile("ult_water", fxi("vortex", 142)); I["icon_rain"] = tile("water", f'<g transform="translate(96,94) scale(.9) translate(-96,-96)">{cloud()}</g>'); I["icon_torrent"] = tile("water", f'<g transform="translate(96,94) scale(.86) translate(-96,-96)">{wavei()}</g>')
I["icon_water_jet"] = tile("water", sticker(f'<g transform="translate(96,96) rotate(-38) scale(.2,.42) translate(-384,-63)">{fx.jet()}</g>', 5)); I["icon_water_swarm"] = tile("water", fxi("water_blade", 98, -24, 76, 54) + fxi("water_blade", 98, -24, 116, 94) + fxi("water_blade", 98, -24, 78, 136))
I["icon_bramble"] = tile("grass", fxi("thorn_patch", 158)); I["icon_flytrap"] = tile("grass", fxi("flytrap_head", 148)); I["icon_thorn_shield"] = tile("grass", fxi("thorn_shield", 150) + bigleaf(98, 97, .5)); I["icon_world_tree"] = tile("ult_grass", fxi("world_tree", 146, 0, 96, 97))
I["icon_vine_chain"] = tile("grass", sticker(f'<g transform="translate(96,96) rotate(-40) scale(.82) translate(-128,-48)"><clipPath id="vc"><path d="M30,-20H226V120H30Z"/></clipPath><g clip-path="url(#vc)">{fx.vine()}</g></g>', 5))
I["icon_area"] = tile("pass", f'<g transform="translate(96,96) scale(.82) translate(-96,-96)">{aim()}</g>'); I["icon_cooldown"] = tile("pass", f'<g transform="translate(96,94) scale(.86) translate(-96,-96)">{clock()}</g>'); I["icon_damage"] = tile("pass", f'<g transform="translate(96,96) scale(.86) translate(-96,-92)">{crystal()}</g>')
I["icon_speed"] = tile("pass", f'<g transform="translate(98,94) scale(.84) translate(-96,-96)">{boot()}{wing()}</g>'); I["icon_heal"] = tile("heal", heart(.98, 96, 96, True)); I["icon_lock"] = lock()
I["tab_battle"] = f'<g transform="translate(96,94) rotate(45) scale(.98)">{sword()}</g><g transform="translate(96,94) rotate(-45) scale(.98)">{sword()}</g>'; I["tab_equip"] = shield(); I["tab_codex"] = book()
ITEMS = {k: ((128, 128, v, "0 0 192 192") if k == "tab_codex" else (192, 192, v)) for k, v in I.items()}
if __name__ == "__main__":
    render(ITEMS, "icons"); sheet(list(ITEMS), OUT + "/s_icons.png", 200, 9, (70, 60, 110))
