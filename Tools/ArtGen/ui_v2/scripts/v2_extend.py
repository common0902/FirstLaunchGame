"""Turn a 768x1344 painting into a 1:2 lobby scene: slide it up so the wizard stands clear of the buttons, paint new foreground underneath, then a detail pass. v2_extend.py forest=2 swamp=2 frost=2 [shift=226] [seed=3]"""
import sys,os; A=dict(a.split("=",1) for a in sys.argv[1:]); sys.path.insert(0,r"C:\AI\tools"); sys.argv=["x","none"]
import json,urllib.request,numpy as np; import p1_ui_gen as G; from v2_scenes import SC; from PIL import Image,ImageFilter,ImageOps
G.OUT=r"C:\AI\out\v2"; W,H=768,1536; SH=int(A.pop("shift",226)); SD=int(A.pop("seed",3))
FG={"forest":"scenery, no humans, forest floor seen from above, short dark green grass, wild flowers, mushrooms, winding dirt path, simple foreground, soft shadow, fresh green palette",
 "swamp":"scenery, no humans, calm dark swamp water, lily pads, soft sunset reflections, reeds at the edge, simple dark foreground, crimson orange and deep olive palette",
 "frost":"scenery, no humans, snowfield, snowy stone path, dark rocks covered with snow, simple foreground, soft blue shadow, pale blue and lavender palette"}
def inpaint(k,sd):
    wf={"1":{"class_type":"CheckpointLoaderSimple","inputs":{"ckpt_name":"animagine-xl-4.0-opt.safetensors"}},"2":{"class_type":"CLIPTextEncode","inputs":{"text":f"{FG[k]}, {G.STY}, {G.Q}","clip":["1",1]}},
     "3":{"class_type":"CLIPTextEncode","inputs":{"text":SC["study"][1]+", hat, cape, orb, horizon, sky","clip":["1",1]}},"8":{"class_type":"LoadImage","inputs":{"image":f"em_ex_{k}.png"}},"9":{"class_type":"LoadImageMask","inputs":{"image":"em_ex_mask.png","channel":"red"}},
     "4":{"class_type":"VAEEncode","inputs":{"pixels":["8",0],"vae":["1",2]}},"10":{"class_type":"SetLatentNoiseMask","inputs":{"samples":["4",0],"mask":["9",0]}},
     "5":{"class_type":"KSampler","inputs":{"seed":sd,"steps":30,"cfg":5.5,"sampler_name":"euler_ancestral","scheduler":"normal","denoise":.82,"model":["1",0],"positive":["2",0],"negative":["3",0],"latent_image":["10",0]}},
     "6":{"class_type":"VAEDecodeTiled","inputs":{"samples":["5",0],"vae":["1",2],"tile_size":512,"overlap":64,"temporal_size":64,"temporal_overlap":8}},"7":{"class_type":"SaveImage","inputs":{"filename_prefix":"em_ex","images":["6",0]}}}
    r=urllib.request.Request(G.API+"/prompt",json.dumps({"prompt":wf}).encode(),{"Content-Type":"application/json"}); return json.load(urllib.request.urlopen(r))["prompt_id"]
edge=1344-SH; y=np.arange(H); m=np.clip((y-(edge-70))/90,0,1); M=np.repeat(np.repeat((m*255)[:,None],W,1)[...,None],3,2).astype("uint8"); Image.fromarray(M).save(f"{G.INPUT}\\em_ex_mask.png")
base={}
for k,s in A.items():
    p=Image.open(f"{G.OUT}\\{k}_{s}.png").convert("RGB"); c=Image.new("RGB",(W,H)); f=ImageOps.flip(p.crop((0,1344-(H-edge),W,1344))).filter(ImageFilter.GaussianBlur(9)); c.paste(f,(0,edge)); c.paste(p,(0,-SH)); base[k]=c; c.save(f"{G.INPUT}\\em_ex_{k}.png")
G.run({inpaint(k,SD):f"ex_{k}" for k in A}); jobs={}
for k in A:
    o=Image.composite(Image.open(f"{G.OUT}\\ex_{k}.png").convert("RGB"),base[k],Image.fromarray(M[...,0])); o.save(f"{G.OUT}\\ex_{k}.png"); o.resize((1152,2304),Image.LANCZOS).save(f"{G.INPUT}\\em_exh_{k}.png"); G.NEG=SC[k][1]; jobs[G.node(SC[k][0],0,0,7,.3,f"em_exh_{k}.png")]=f"hi_{k}"
G.run(jobs); G.sheet([x for k in A for x in (f"ex_{k}",f"hi_{k}")],"sheet_ext",2*len(A),330)
