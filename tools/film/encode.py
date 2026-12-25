"""renders -> site: pure black ground, webp. usage: encode.py [quick]"""
import os, glob, sys
import numpy as np
from PIL import Image
R="/home/claude/v13/"; A=R+"site/assets/"; os.makedirs(A+"pictures",exist_ok=True)
def black(im,b=7):
    a=np.asarray(im.convert("RGB")).astype(np.float32); lum=a.max(-1,keepdims=True); k=np.clip((lum-b)/(26.-b),0,1); k=k*k*(3-2*k); return Image.fromarray(np.clip(a*np.where(lum<26,k,1),0,255).astype(np.uint8))
def calm(im,cx,cy,rx,ry,f):   # take down a stray reflection on the floor
    a=np.asarray(im).astype(np.float32); h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]; d=np.hypot((x/w-cx)/rx,(y/h-cy)/ry); k=np.clip(1.25-d,0,1); k=k*k*(3-2*k); return Image.fromarray((a*(1-(1-f)*k)[...,None]).clip(0,255).astype(np.uint8))
def place(im,k,dx,dy):          # smaller and to one side on the same black, edges melted
    w,h=im.size; a=np.asarray(im).astype(np.float32); y,x=np.mgrid[0:h,0:w]; e=np.clip(np.minimum(np.minimum(x,w-1-x)/(w*.1),(h-1-y)/(h*.1)),0,1); e=e*e*(3-2*e)
    s=Image.fromarray((a*e[...,None]).astype(np.uint8)).resize((int(w*k),int(h*k)),Image.LANCZOS); o=Image.new("RGB",(w,h)); o.paste(s,(int(dx*w),int(dy*h))); return o
def put(src,dst,q=84,size=None,crop=None,fit=None,calmed=None,placed=None):
    if not os.path.exists(src): print("missing",src); return
    if os.path.exists(dst) and os.path.getmtime(dst)>os.path.getmtime(src): return
    im=black(Image.open(src))
    if calmed: im=calm(im,*calmed)
    if placed: im=place(im,*placed)
    if crop: im=im.crop(crop)
    if size: im=im.resize(size,Image.LANCZOS)
    os.makedirs(os.path.dirname(dst),exist_ok=True); im.save(dst,"WEBP",quality=q,method=5)
S=R+"fr/still/"; H=R+"shots/"
for a,b,kw in ((H+"hero.png","enclosure",{}),(H+"lampshot.png","lamps",{}),(H+"glandopen.png","gland-parts",{}),(H+"glandshot.png","gland",{}),(H+"headshot.png","head",{}),(S+"opened.png","opened",{}),(S+"xray.png","inside",{}),(S+"plug.png","plug",{"calmed":(.13,.95,.11,.3,0),"placed":(.93,-.17,.03)}),(S+"right.png","tile-enclosure",{}),(S+"right.png","sheet-enclosure",{"crop":(320,0,1760,990)}),(H+"headshot.png","sheet-head",{"crop":(290,0,1600,900)}),(S+"plug.png","sheet-plug",{"calmed":(.13,.95,.11,.3,0),"placed":(.93,.06,.03)}),(S+"plug.png","wide-plug",{"calmed":(.13,.95,.11,.3,0),"placed":(.72,.46,.1)}),(S+"right.png","wide-enclosure",{"placed":(.86,.297,.14)}),(H+"glandshot.png","wide-gland",{"calmed":(0,.74,.34,.42,.04),"placed":(.66,.483,.03)}),(H+"headshot.png","wide-head",{"placed":(.8,.245,.14)}),(H+"lampshot.png","wide-lamps",{"placed":(1.12,.40,-.04)}),(S+"plug_p.png","plug-tall",{"placed":(1.0,0,-.2)}),(S+"head_p.png","head-tall",{"placed":(1.0,0,-.2)})):
    put(a,A+f"pictures/{b}.webp",**kw)
for a,b,q in (("dive","dive",80),("gland","gland",80),("open","open",80),("cast","cast",82),("coat","coat",82),("machine","machine",82),("design","design",82),("test","test",82),("dive_p","dive-tall",80),("gland_p","gland-tall",80),("open_p","open-tall",80)):
    for f in sorted(glob.glob(R+f"fr/{a}/*.png")): put(f,A+f"film/{b}/"+os.path.basename(f).replace("png","webp"),q)
t=0
for d in sorted(glob.glob(A+"film/*"))+[A+"pictures"]: n=sum(os.path.getsize(x) for x in glob.glob(d+"/*")); t+=n; print(os.path.basename(d),len(os.listdir(d)),n//1024,"KB")
print("total",t//1024,"KB")
