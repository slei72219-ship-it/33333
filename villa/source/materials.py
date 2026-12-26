"""Locally authored seamless material maps, no external files required."""
import numpy as np
from PIL import Image
from pathlib import Path
p=Path(__file__).parent/'assets'
p.mkdir(exist_ok=True)
rng=np.random.default_rng(165)
def field(h,w,k):
    from scipy.ndimage import map_coordinates
    return map_coordinates(rng.normal(size=(round(h/k),round(w/k))),np.mgrid[0:h,0:w]/k,order=1,mode='grid-wrap')
def surf(name,base,H,W,kind):
    pix=rng.normal(size=(H,W))
    u,v=np.meshgrid(np.arange(W),np.arange(H))
    D=(field(H,W,32)*2.7+field(H,W,8)*1.9+field(H,W,2)*1.7+pix*1.6)
    color=np.zeros((H,W,3))+base
    if kind in (0,1):
        stone=kind==0
        dy,dx=(64,256) if stone else (256,256)
        row=v//dy
        V=v%dy
        U=(u+row%2*dx//2*stone)
        col=U//dx%(W//dx)
        U=U%dx
        dist=np.minimum(np.minimum(V,dy-1-V),np.minimum(U,dx-1-U))+.14*pix
        a=rng.normal(size=(H//dy,W//dx))[row,col]
        interior=(np.array(base)+(D+a*(8.7 if stone else 3.5))[...,None])+rng.normal(0,2.2 if stone else 1.1,(H//dy,W//dx,3))[row,col]
        interior+=(np.where((V>dy-4)|(U>dx-4),-21,13)*(dist<3.1))[...,None]
        color=np.where((dist<1.5)[...,None],np.array(base)-53+pix[...,None]*5,interior)
    elif kind==2:color+=(D*.4)[...,None]
    elif kind==3:color+=(D+pix*6+(pix>1.58)*26)[...,None]
    elif kind==4:color+=(D+pix*3.4+field(H,W,128)*2.5)[...,None]
    else:color+=(D*2+pix*9)[...,None]*[.8,1,.56]
    Image.fromarray(np.clip(color,0,255).astype('uint8')).save(p/(name+'.png'))
surf('clay',[197,173,148],512,1024,0)
surf('walk',[199,201,196],768,768,1)
surf('lime',[249,248,241],256,256,2)
surf('asphalt',[98,105,110],512,512,3)
surf('cast',[173,174,168],512,512,4)
surf('grass',[115,137,76],256,256,5)
