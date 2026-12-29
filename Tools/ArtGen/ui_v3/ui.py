"""UI 부품·로고·앱 아이콘. 9-slice 경계는 v2와 같은 값이라 배치 코드를 그대로 쓴다."""
from kit import *
import math, chars, icons
def framed(w, h, r, fill, lip=None, lh=0, ow=6, hi=None, shade=None):
    """굵은 외곽선 + 아래 두께(lip) + 윗면"""
    s = P(rrect(0, 0, w, h, r), INK)
    if lip: s += P(rrect(ow, ow, w-2*ow, h-2*ow, r-ow), lip)
    fh = h-2*ow-lh; s += P(rrect(ow, ow, w-2*ow, fh, r-ow), fill)
    if hi: s += L(rrect(ow+2.5, ow+2.5, w-2*ow-5, fh-5, r-ow-2.5), hi, 5)
    return s
def button(top, face, lip, W=220, H=168, r=58):
    c = uid(); d = rrect(7, 7, W-14, H-14-16, r-7)
    return P(rrect(0, 0, W, H, r), INK) + P(rrect(7, 7, W-14, H-14, r-7), lip) + f'<clipPath id="{c}"><path d="{d}"/></clipPath><g clip-path="url(#{c})">' + P(d, face) + P(rrect(7, 7, W-14, 62, r-7), top) + "</g>" + P(rrect(34, 18, W-90, 11, 5.5), "#fff", .75) + P(ell(W-42, 24, 7, 5.5), "#fff", .75)
WH = "#ffffff"
def glyph(d, w=0): return P(d, WH) if not w else L(d, WH, w)
def arrow_ring():
    return L("M22,44A28,28 0 0 1 70,30", WH, 11) + P(poly((60, 14), (86, 36), (56, 46)), WH) + L("M74,52A28,28 0 0 1 26,66", WH, 11) + P(poly((36, 82), (10, 60), (40, 50)), WH)
def gear():
    d = ""; n = 8
    for i in range(n):
        for a, r in ((-14, 31), (-9, 43), (9, 43), (14, 31)):
            q = math.radians(i*45+a); d += f"{'M' if not d else 'L'}{48+r*math.cos(q):.1f},{48+r*math.sin(q):.1f}"
    return f'<path d="{d}Z{ell(48, 48, 13)}" fill="#fff" fill-rule="evenodd" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>'
def speaker(on=True):
    s = P("M12,38H28L48,20V76L28,58H12Z", WH) + L("M12,38H28L48,20V76L28,58H12Z", WH, 5)
    return s + (L("M60,34Q70,48 60,62M71,24Q87,48 71,72", WH, 7) if on else L("M62,38L82,58M82,38L62,58", WH, 7))
def note(): return P(ell(28, 70, 14, 11), WH) + P(ell(70, 62, 14, 11), WH) + L("M39,68V24L81,16V60", WH, 7) + P("M36,20L84,11V28L36,37Z", WH)
def phonev(): return L(rrect(32, 14, 32, 68, 8), WH, 7) + L("M18,34V62M8,42V54M78,34V62M88,42V54", WH, 6)
def bell(): return speaker()
def rune():
    """마법진: 원 셋 + 겹친 네모 두 개 + 네 갈래 별 (특정 종교·단체 문양을 피한다)"""
    s = L(ell(256, 256, 246), WH, 7) + L(ell(256, 256, 210), WH, 4) + L(ell(256, 256, 104), WH, 4)
    for k in (0, 45): s += L(poly(*[(round(256+210*math.cos(math.radians(a+k))), round(256+210*math.sin(math.radians(a+k)))) for a in (0, 90, 180, 270)]), WH, 4)
    for i in range(16): a = math.radians(i*22.5+11.25); x, y = 256+228*math.cos(a), 256+228*math.sin(a); s += P(star(x, y, 11, .42, 4), WH) if i % 2 else P(ell(x, y, 5), WH)
    return s
def rays():
    s = ""; n = 14; g = uid()
    s += f'<radialGradient id="{g}"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".55" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    d = ""
    for i in range(n):
        a = 2*math.pi*i/n; w = math.pi/n*.92; d += f"M384,384L{384+384*math.cos(a-w/2):.1f},{384+384*math.sin(a-w/2):.1f}A384,384 0 0 1 {384+384*math.cos(a+w/2):.1f},{384+384*math.sin(a+w/2):.1f}Z"
    return s + P(d, f"url(#{g})")
def joy_base():
    s = P(ell(140, 140, 136), INK, .32) + L(ell(140, 140, 131), WH, 8, op=.75)
    for a in range(4): s += f'<g transform="translate(140,140) rotate({a*90})" opacity=".85">' + P("M0,-112L18,-90H-18Z", WH) + L("M0,-112L18,-90H-18Z", WH, 6) + "</g>"
    return s
def joy_knob(): return P(ell(70, 70, 66), INK) + P(ell(70, 70, 58), "#cfc6f2") + P(ell(70, 64, 58, 52), WH) + P(ell(70, 66, 30), "#e4defa")
def logo(W=900, H=360):
    chs = [("원", 118, 250, -7, 1), ("소", 268, 234, -3, 1), ("마", 452, 226, 1, 1), ("법", 606, 232, 4, 1), ("사", 752, 248, 8, 1)]
    def t(ch, x, y, r, extra): return f'<text x="0" y="0" font-family="Jua" font-size="190" text-anchor="middle" transform="translate({x},{y}) rotate({r})" {extra}>{ch}</text>'
    st = lambda c, w: f'fill="{c}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"'
    hat = group(hat_only(), "translate(24,-6) rotate(-13) scale(.5)")
    s = "".join(t(c, x, y+4, r, st("#ffffff", 54)) for c, x, y, r, k in chs) + "".join(t(c, x, y+16, r, st(INK, 38)) for c, x, y, r, k in chs) + "".join(t(c, x, y, r, st(INK, 38)) for c, x, y, r, k in chs)
    s += "".join(t(c, x, y+13, r, st("#d9691c", 11)) for c, x, y, r, k in chs) + "".join(t(c, x, y, r, st("#ffd23f", 11)) for c, x, y, r, k in chs)
    g = uid(); s += f'<linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset=".48" stop-color="#fff3a8"/><stop offset=".5" stop-color="#ffd23f"/></linearGradient>'
    s += "".join(t(c, x, y-3, r, f'fill="url(#{g})" stroke="none"') for c, x, y, r, k in chs)
    for x, y, c, d, w, k in ((372, 54, "#ff5a3c", "#c9302c", "#ffb49c", 1), (430, 34, "#36b8ff", "#1f7fd6", "#c4ecff", 1.15), (488, 54, "#58d05a", "#2f9a48", "#ccf7b8", 1)):
        f = Fig(outer=8, inner=5); f.add(poly((0, -26), (22, 0), (0, 26), (-22, 0)), c, d, (7, 7), P(poly((-3, -16), (5, -5), (-5, 3), (-15, -2)), w)); s += f'<g transform="translate({x},{y}) scale({k})">{f.svg()}</g>'
    return s + hat
def hat_only():
    f = Fig(outer=22, inner=10); HAT, HAT2, HATL = chars.HAT, chars.HAT2, chars.HATL
    f.add("M38,204C24,188 42,168 88,156C148,140 240,136 294,148C334,158 350,176 334,192C322,202 290,192 252,189C200,184 140,188 100,198C72,206 48,214 38,204Z", HAT, HAT2, (4, 14))
    f.add("M100,168C104,140 110,118 118,100C106,96 92,98 78,106C66,112 54,104 58,92C66,68 90,46 122,32C160,16 206,20 232,48C258,78 268,126 274,160C220,150 154,152 100,168Z", HAT, HAT2, (18, 4), P("M82,84C96,62 118,48 144,42C126,56 112,70 104,86C96,86 88,88 82,96Z", HATL))
    f.add("M94,174C97,157 100,144 104,131C154,117 216,115 266,124C271,138 274,151 276,163C218,151 148,155 94,174Z", chars.GOLD, chars.GOLD2, (0, 9), back=False); f.add(star(66, 116, 25), chars.GOLD, chars.GOLD2, (6, 5)); return f.svg()
def sunburst(cx, cy, R, n, c1, c2):
    s = P(f"M{cx-R},{cy-R}h{2*R}v{2*R}h{-2*R}Z", c1); d = ""
    for i in range(n): a = 2*math.pi*i/n; w = math.pi/n; d += f"M{cx},{cy}L{cx+R*1.5*math.cos(a-w/2):.0f},{cy+R*1.5*math.sin(a-w/2):.0f}L{cx+R*1.5*math.cos(a+w/2):.0f},{cy+R*1.5*math.sin(a+w/2):.0f}Z"
    return s + P(d, c2)
def app_bg(): return sunburst(512, 560, 1024, 14, "#ffb52e", "#ffcb52") + P(ell(512, 1040, 700, 250), "#ff8a3c", .55)
def app_hero(k=3.1, dy=0): return f'<g transform="translate({512-186*k:.0f},{560-168*k+dy:.0f}) scale({k})">{chars.player()}</g>'
WHT = {"ui_check": L("M20,50L40,70L78,28", WH, 17), "ui_chevron": L("M36,18L66,48L36,78", WH, 17), "ui_plus": L("M48,18V78M18,48H78", WH, 17), "ui_swap": arrow_ring(), "ui_skull": f'<g transform="translate(4,2) scale(.92)">{icons.skullw()}</g>',
       "ui_clock": P(ell(48, 48, 39), WH) + P(ell(48, 48, 28), INK) + L("M48,32V48L60,56", WH, 8), "ui_star": P(star(48, 50, 42), WH) + L(star(48, 50, 42), WH, 6),
       "ui_pause": P(rrect(22, 16, 19, 64, 8), WH) + P(rrect(55, 16, 19, 64, 8), WH), "ui_play": P("M28,18L78,48L28,78Z", WH) + L("M28,18L78,48L28,78Z", WH, 9), "ui_gear": gear(), "ui_sound": speaker(), "ui_music": note(), "ui_vibrate": phonev(),
       "ui_home": P("M48,14L86,48H74V80H56V58H40V80H22V48H10Z", WH) + L("M48,14L86,48H74V80H56V58H40V80H22V48H10Z", WH, 5), "ui_close": L("M24,24L72,72M72,24L24,72", WH, 17)}
ITEMS = {k: (96, 96, v) for k, v in WHT.items()}
ITEMS.update({
    "ui_panel": (128, 128, framed(128, 128, 46, "#493a9a", "#2f2468", 8, 6, "#6656c2")), "ui_inset": (96, 96, P(rrect(0, 0, 96, 96, 30), "#2c2162") + P(rrect(0, 5, 96, 91, 28), "#372a78")),
    "ui_card": (128, 128, framed(128, 128, 44, "#fff8ea", "#dcc3a0", 9, 6, "#ffffff")), "ui_card_gold": (128, 128, framed(128, 128, 44, "#ffe690", "#e8932a", 9, 6, "#fff6c8")),
    "ui_button": (220, 168, button("#ffdc55", "#ffc22e", "#e07a1c")), "ui_button_off": (220, 168, button("#b9b3cf", "#a39cbd", "#776f96")), "ui_button_blue": (220, 168, button("#74ccff", "#45aef8", "#2468c8")), "ui_button_red": (220, 168, button("#ff8a8a", "#f7606c", "#b8324e")),
    "ui_pill": (96, 64, P(rrect(0, 0, 96, 64, 32), WH)), "ui_bar_back": (88, 44, P(rrect(0, 0, 88, 44, 22), INK) + P(rrect(5, 5, 78, 34, 17), "#4a3a72")), "ui_bar_fill": (72, 34, P(rrect(0, 0, 72, 34, 17), "#d2d2da") + P(rrect(0, 0, 72, 26, 13), WH)),
    "ui_round_line": (96, 96, L(rrect(4, 4, 88, 88, 27), WH, 8)), "ui_disc": (192, 192, P(ell(96, 96, 95), WH)), "ui_disc_line": (192, 192, L(ell(96, 96, 89), WH, 11)),
    "ui_tabbar": (64, 220, P("M0,0H64V220H0Z", "#3b2e84") + P("M0,0H64V8H0Z", INK) + P("M0,8H64V14H0Z", "#5e4fb8")), "ui_tab_on": (200, 220, P("M0,220V46A46,46 0 0 1 46,0H154A46,46 0 0 1 200,46V220Z", INK) + P("M8,220V46A38,38 0 0 1 46,8H154A38,38 0 0 1 192,46V220Z", "#7a5cf0") + P("M8,70V46A38,38 0 0 1 46,8H154A38,38 0 0 1 192,46V70Z", "#977cff")),
    "ui_heart": (96, 96, icons.heart(.62, 48, 48)), "ui_joy_base": (280, 280, joy_base()), "ui_joy_knob": (140, 140, joy_knob()), "ui_rune": (512, 512, rune()), "ui_rays": (768, 768, rays()),
    "logo": (900, 376, logo(), "0 -44 900 376"), "hero": (640, 640, chars.player(), "0 0 400 400"),
    "app_icon": (1024, 1024, app_bg() + app_hero()), "app_icon_bg": (432, 432, app_bg(), "0 0 1024 1024"), "app_icon_fg": (432, 432, app_hero(1.72, 40), "0 0 1024 1024")})
if __name__ == "__main__":
    render(ITEMS, "ui"); sheet(list(ITEMS), OUT + "/s_ui.png", 220, 9, (120, 130, 170))
