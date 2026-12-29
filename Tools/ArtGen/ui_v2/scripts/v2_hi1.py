"""Detail pass for one extended scene after a manual fix. v2_hi1.py swamp fb_2"""
import sys; k,src=sys.argv[1:3]; sys.argv=["x","none"]; sys.path.insert(0,r"C:\AI\tools"); import p1_ui_gen as G; from v2_scenes import SC; from PIL import Image
G.OUT=r"C:\AI\out\v2"; Image.open(f"{G.OUT}\\{src}.png").convert("RGB").resize((1152,2304),Image.LANCZOS).save(f"{G.INPUT}\\em_exh_{k}.png"); G.NEG=SC[k][1]+", broom"; G.run({G.node(SC[k][0],0,0,7,.3,f"em_exh_{k}.png"):f"hi_{k}"})
