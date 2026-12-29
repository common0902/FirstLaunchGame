"""네 화풍을 번호를 붙여 한 장으로 묶는다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
D = os.path.join(H, "..", "style_compare", "samples"); os.makedirs(D, exist_ok=True)
ALL = (("a", "1  길드 의뢰소", "얇은 선, 두 단계 채색"), ("b", "2  모험 일지", "펜 선과 수채, 손그림 지도"), ("c", "3  픽셀 모험단", "한 점씩 찍은 도트"), ("d", "4  대낮의 만화", "굵은 먹선, 강한 그림자"),
       ("e", "5  원소술사", "어른스러운 비율, 얇은 선"), ("f", "6  금박 연대기", "중세 필사본, 금박과 덩굴"), ("g", "7  석양 포스터", "외곽선 없는 면, 노을빛"), ("h", "8  고전 RPG", "90년대 게임기풍 도트"),
       ("i", "9  불씨", "네 가지 색만 쓰는 도트"), ("j", "10  이상한 숲", "펜으로 긁은 선과 빗금"), ("k", "11  판화책", "잉크 세 판을 겹친 인쇄"), ("l", "12  안개 숲", "밝은 안개와 그림자 생물"))
O = int(sys.argv[1]) if len(sys.argv) > 1 else 0; N = ALL[O:O+4]
w, h, g = 480, 960, 36; B = Image.new("RGB", (g+4*(w+g), 170+2*(h+g)), rgb("#f4efe4"))
for k, (n, t, s) in enumerate(N):
    x = g+k*(w+g); T(B, t, x, 62, 50, "#2a2426", "B", "lm"); T(B, s, x, 118, 32, "#7a6e68", "D", "lm"); a, b = (Image.open(f"{S}/{n}_{q}.png").convert("RGB") for q in ("lobby", "battle"))
    for j, i in enumerate((a, b)): B.paste(i.resize((w, h), Image.LANCZOS), (x, 160+j*(h+g)))
    F = Image.new("RGB", (2160+90, 2160+60), rgb("#f4efe4")); F.paste(a, (30, 30)); F.paste(b, (1140, 30)); F.save(os.path.join(D, f"style_{O+k+1}.png"))
B.save(os.path.join(D, "style_board.png" if O == 0 else f"style_board_{O//4+1}.png")); print(B.size)
