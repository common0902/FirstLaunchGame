"""Collect every v2 asset into an overlay of Assets/_Project: sprites, .meta files, font, and patched data assets. v2_final.py <overlay> [forest=path swamp=path frost=path]"""
import sys,os,hashlib,re,json,shutil; sys.path.insert(0,r"C:\AI\tools"); O=sys.argv[1].replace("\\","/"); SRC=dict(a.split("=",1) for a in sys.argv[2:])
from v2lib import *; from PIL import ImageFilter
PR="C:/UnityProjects/FirstLaunchGame/Assets/_Project"; TA="C:/UnityProjects/FirstLaunchGame/Tools/ArtGen"; V="C:/AI/out/v2"; UI,ST,IC=O+"/Art/UI",O+"/Art/Stage",O+"/Art/Icons"; [os.makedirs(d,exist_ok=True) for d in (UI,ST,IC,O+"/Fonts",O+"/Data/Stages",O+"/Art/Sprites")]
V1=TA+"/ui_v1/_Project" if os.path.exists(TA+"/ui_v1/_Project") else PR          # untouched v1 files, once they are backed up
gid=lambda s:hashlib.md5(("elementmage-ui/"+s).encode()).hexdigest(); T=open(V1+"/Art/UI/ui_panel.png.meta",encoding="utf-8").read()
def meta(p,key,border=(0,0,0,0),ppu=100,mip=0,comp=0,size=1024):
    m=re.sub(r"guid: \w+",f"guid: {gid(key)}",T,count=1); l,b,r,t=border; m=re.sub(r"spriteBorder: \{.*?\}",f"spriteBorder: {{x: {l}, y: {b}, z: {r}, w: {t}}}",m); m=re.sub(r"spriteID: \w+",f"spriteID: {gid('id/'+key.split('/')[-1])}",m)
    m=m.replace("spritePixelsToUnits: 100",f"spritePixelsToUnits: {ppu}").replace("enableMipMap: 0",f"enableMipMap: {mip}"); a,b_=m.split("buildTarget: DefaultTexturePlatform"); b_=b_.replace("maxTextureSize: 1024",f"maxTextureSize: {size}",1).replace("textureCompression: 0",f"textureCompression: {comp}",1); open(p+".meta","w",encoding="utf-8",newline="\n").write(a+"buildTarget: DefaultTexturePlatform"+b_)
# ---- kit
B={k:v for k,v in json.load(open(V+"/kit/borders.json")).items()}; USE="ui_panel ui_card ui_card_gold ui_inset ui_shadow ui_button ui_button_off ui_pill ui_round_line ui_bar_back ui_bar_fill ui_tabbar ui_tab_on ui_disc ui_disc_line ui_fade ui_band ui_rays ui_vignette ui_chevron ui_plus ui_check ui_swap ui_skull ui_clock ui_star ui_heart ui_joy_base ui_joy_knob".split()
for n in USE: shutil.copy(f"{V}/kit/{n}.png",f"{UI}/{n}.png"); meta(f"{UI}/{n}.png","UI/"+n,B.get(n,(0,0,0,0)),mip=0 if n in B or n in ("ui_fade","ui_band","ui_tabbar","ui_vignette") else 1)
shutil.copy(V1+"/Art/UI/ui_rune.png",UI+"/ui_rune.png"); meta(UI+"/ui_rune.png","UI/ui_rune",mip=1)
C.bleed(Image.open(V+"/logo.png").convert("RGBA")).save(UI+"/logo.png"); meta(UI+"/logo.png","UI/logo",mip=1)
h=Image.open(V+"/hero.png").convert("RGBA"); C.bleed(h).save(UI+"/hero.png"); meta(UI+"/hero.png","UI/hero",mip=1)
r=np.asarray(Image.open(V+"/study_2.png").convert("RGB").resize((576,1008),Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.4))).astype(float); l=(r@[.3,.59,.11])[...,None]; r=(r*.75+l*.25)*[.92,.78,1.20]+[4,2,20]; Image.fromarray(np.clip(r,0,255).astype("uint8")).save(UI+"/lobby_back.png")   # the study, softened and shifted to the violet of the panels; meta(UI+"/lobby_back.png","UI/lobby_back",comp=2)
# ---- stages
cover=lambda p:Image.open(p).convert("RGB").resize((1024,2048),Image.LANCZOS)      # 1:2 paintings from v2_extend.py
D={n:f"{V}/hi_{n}.png" for n in ("forest","swamp","frost")}
for n in ("forest","swamp","frost"):
    cover(SRC.get(n,D[n])).save(f"{ST}/scene_{n}.png"); meta(f"{ST}/scene_{n}.png","Stage/scene_"+n,comp=2,size=2048)
    for k in range(1,5): shutil.copy(f"{V}/ground/ground_{n}_{k}.png",f"{ST}/ground_{n}_{k}.png"); meta(f"{ST}/ground_{n}_{k}.png",f"Stage/ground_{n}_{k}",comp=2)
shutil.copy(f"{V}/ground/ground_forest_1.png",O+"/Art/Sprites/ground.png")
G={"tuft":1.32,"flowers":1.30,"shroom":1.30,"stones":1.32,"stump":1.32,"reeds":1.38,"deadbranch":1.45,"snowrock":1.25,"frosttuft":1.25}
for n,g in G.items():
    a=np.asarray(Image.open(V1+f"/Art/Stage/prop_{n}.png").convert("RGBA")).astype(float).copy(); l=(a[...,:3]@[.3,.59,.11])[...,None]; a[...,:3]=np.clip((l+(a[...,:3]-l)*1.22)*g,0,255); C.bleed(Image.fromarray(a.astype("uint8"))).save(f"{ST}/prop_{n}.png"); meta(f"{ST}/prop_{n}.png","Stage/prop_"+n,ppu=160)
# ---- icons keep their own .meta (guid); small on the battle screen, so give them mipmaps
for f in sorted(os.listdir(V+"/icons")):
    shutil.copy(f"{V}/icons/{f}",f"{IC}/{f}"); m=open(f"{PR}/Art/Icons/{f}.meta",encoding="utf-8").read(); open(f"{IC}/{f}.meta","w",encoding="utf-8",newline="\n").write(m.replace("enableMipMap: 0","enableMipMap: 1",1))
for f in ("tab_equip.png","tab_battle.png","tab_codex.png","icon_lock.png"):
    m=open(f"{PR}/Art/Icons/{f}.meta",encoding="utf-8").read(); open(f"{IC}/{f}.meta","w",encoding="utf-8",newline="\n").write(m.replace("enableMipMap: 0","enableMipMap: 1",1))
# ---- font
F_=gid("Fonts/Jua-Regular"); [shutil.copy("C:/AI/out/font_jua/"+f,O+"/Fonts/"+f) for f in ("Jua-Regular.ttf","OFL.txt")]
open(O+"/Fonts.meta","w",newline="\n").write(f"fileFormatVersion: 2\nguid: {gid('Fonts')}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
open(O+"/Fonts/OFL.txt.meta","w",newline="\n").write(f"fileFormatVersion: 2\nguid: {gid('Fonts/OFL')}\nTextScriptImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
open(O+"/Fonts/Jua-Regular.ttf.meta","w",newline="\n").write(f"fileFormatVersion: 2\nguid: {F_}\nTrueTypeFontImporter:\n  externalObjects: {{}}\n  serializedVersion: 4\n  fontSize: 32\n  forceTextureCase: -2\n  characterSpacing: 0\n  characterPadding: 1\n  includeFontData: 1\n  fontNames:\n  - Jua\n  fallbackFontReferences: []\n  customCharacters: \n  fontRenderingMode: 0\n  ascentCalculationMode: 1\n  useLegacyBoundsCalculation: 0\n  shouldRoundAdvanceValue: 1\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
# ---- data assets (only the picture fields change; every number stays)
ref=lambda k:f"{{fileID: 21300000, guid: {gid(k)}, type: 3}}"; U=lambda n:ref("UI/"+n)
FL=[("logo","logo"),("lobbyBack","lobby_back"),("hero","hero"),("rune","ui_rune"),("panel","ui_panel"),("card","ui_card"),("cardGold","ui_card_gold"),("inset","ui_inset"),("shadow","ui_shadow"),("button","ui_button"),("buttonOff","ui_button_off"),("pill","ui_pill"),("roundLine","ui_round_line"),("barBack","ui_bar_back"),("barFill","ui_bar_fill"),("tabBar","ui_tabbar"),("tabOn","ui_tab_on"),("disc","ui_disc"),("discLine","ui_disc_line"),("fade","ui_fade"),("band","ui_band"),("rays","ui_rays"),("vignette","ui_vignette"),("chevron","ui_chevron"),("plus","ui_plus"),("check","ui_check"),("swap","ui_swap"),("skull","ui_skull"),("clock","ui_clock"),("star","ui_star"),("heart","ui_heart"),("joyBase","ui_joy_base"),("joyKnob","ui_joy_knob")]
s=open(V1+"/Data/GameDatabase.asset",encoding="utf-8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; s=s.replace("\r\n","\n"); i=s.index("  ui:\n"); j=s.index("  spriteMaterial:",i); s=s[:i]+f"  font: {{fileID: 12800000, guid: {F_}, type: 3}}\n  ui:\n"+"".join(f"    {a}: {U(b)}\n" for a,b in FL)+s[j:]; open(O+"/Data/GameDatabase.asset","w",encoding="utf-8",newline="").write(s.replace("\n",nl))
for k,n,props,mc,ms in ((1,"forest","tuft flowers shroom stones stump",(1,.95,.6),1),(2,"swamp","reeds deadbranch stones shroom",(1,.72,.4),.8),(3,"frost","snowrock frosttuft",(.95,.98,1),-1.6)):
    s=open(V1+f"/Data/Stages/Stage_{k}.asset",encoding="utf-8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; s=s.replace("\r\n","\n"); q=lambda x:f"{{fileID: 21300000, guid: {gid('Stage/'+x)}, type: 3}}"
    s,c1=re.subn(r"  ground: \{.*?\}\n","  grounds:\n"+"".join(f"  - {q(f'ground_{n}_{v}')}\n" for v in range(1,5)),s); s,c2=re.subn(r"  preview: \{.*?\}\n",f"  preview: {q('scene_'+n)}\n  moteColor: {{r: {mc[0]}, g: {mc[1]}, b: {mc[2]}, a: 1}}\n  moteSpeed: {ms}\n",s); s,c3=re.subn(r"  props:\n(?:  - \{.*?\}\n)+","  props:\n"+"".join(f"  - {q('prop_'+p)}\n" for p in props.split()),s); assert (c1,c2,c3)==(1,1,1),(k,c1,c2,c3); open(O+f"/Data/Stages/Stage_{k}.asset","w",encoding="utf-8",newline="").write(s.replace("\n",nl))
print("ui",len([f for f in os.listdir(UI) if f.endswith(".png")]),"stage",len([f for f in os.listdir(ST) if f.endswith(".png")]),"icons",len([f for f in os.listdir(IC) if f.endswith(".png")]))
