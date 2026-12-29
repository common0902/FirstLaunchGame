"""Repaint the broom bristles in the extended swamp scene as plain water, so the wizard carries a staff; then redo the detail pass."""
import sys; sys.argv=["x","none"]; sys.path.insert(0,r"C:\AI\tools"); import json,urllib.request,numpy as np,p1_ui_gen as G; from v2_scenes import SC; from PIL import Image,ImageFilter,ImageDraw
G.OUT=r"C:\AI\out\v2"; im=Image.open(G.OUT+r"\ex_swamp.png").convert("RGB"); im.save(G.INPUT+r"\em_fb.png"); m=Image.new("L",im.size,0); ImageDraw.Draw(m).ellipse((522,925,604,1010),fill=255); m=m.filter(ImageFilter.GaussianBlur(5)); Image.merge("RGB",(m,m,m)).save(G.INPUT+r"\em_fbm.png")
def job(sd):
    wf={"1":{"class_type":"CheckpointLoaderSimple","inputs":{"ckpt_name":"animagine-xl-4.0-opt.safetensors"}},"2":{"class_type":"CLIPTextEncode","inputs":{"text":f"scenery, no humans, calm water surface, soft golden sunset reflection, ripples, {G.STY}, {G.Q}","clip":["1",1]}},"3":{"class_type":"CLIPTextEncode","inputs":{"text":SC["study"][1]+", broom, stick, boat, fish, leaf, flower, orb","clip":["1",1]}},
     "8":{"class_type":"LoadImage","inputs":{"image":"em_fb.png"}},"9":{"class_type":"LoadImageMask","inputs":{"image":"em_fbm.png","channel":"red"}},"4":{"class_type":"VAEEncode","inputs":{"pixels":["8",0],"vae":["1",2]}},"10":{"class_type":"SetLatentNoiseMask","inputs":{"samples":["4",0],"mask":["9",0]}},
     "5":{"class_type":"KSampler","inputs":{"seed":sd,"steps":26,"cfg":5.5,"sampler_name":"euler_ancestral","scheduler":"normal","denoise":.95,"model":["1",0],"positive":["2",0],"negative":["3",0],"latent_image":["10",0]}},"6":{"class_type":"VAEDecodeTiled","inputs":{"samples":["5",0],"vae":["1",2],"tile_size":512,"overlap":64,"temporal_size":64,"temporal_overlap":8}},"7":{"class_type":"SaveImage","inputs":{"filename_prefix":"em_fb","images":["6",0]}}}
    r=urllib.request.Request(G.API+"/prompt",json.dumps({"prompt":wf}).encode(),{"Content-Type":"application/json"}); return json.load(urllib.request.urlopen(r))["prompt_id"]
G.run({job(s):f"fb_{s}" for s in (1,2,3)}); o=Image.new("RGB",(4*404,404))
for i,n in enumerate((None,1,2,3)):
    r=im if n is None else Image.composite(Image.open(f"{G.OUT}\\fb_{n}.png").convert("RGB"),im,m)
    if n: r.save(f"{G.OUT}\\fb_{n}.png")
    o.paste(r.crop((370,750,640,1020)).resize((400,400),Image.LANCZOS),(i*404,2))
o.save(G.OUT+r"\sheet_fb.png")
