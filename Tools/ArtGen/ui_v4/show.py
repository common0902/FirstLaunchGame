"""show.py <출력이름> <칸 크기> <열> <이름들...>  확인용 모음 그림"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import *
sheet(sys.argv[4:], f"{OUT}/{sys.argv[1]}.png", int(sys.argv[2]), int(sys.argv[3]))
