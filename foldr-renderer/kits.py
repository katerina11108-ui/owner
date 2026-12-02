import numpy as np
from PIL import Image, ImageFilter
import cover, smart
W,H=900,720; yy,xx=np.mgrid[0:H,0:W]; R=np.random.default_rng(5)
def im(a,blur=0.6): return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
def chrome():
    n=cover.lowres(4,7,W,H)*60; v=np.sin((yy+n)/38)*0.5+0.5; v=v**3
    base=110+140*v; a=np.stack([base*0.95,base*0.98,base*1.05],-1)
    a+=np.exp(-((yy-H*0.35+n*0.5)/18)**2)[...,None]*90; return im(a,1.2)
def holo():
    t=(xx*0.6+yy*0.8)/W; n=cover.lowres(5,8,W,H)
    r=200+40*np.sin(6.28*(t+n*0.3)); g=205+40*np.sin(6.28*(t+n*0.3)+2.1); b=225+30*np.sin(6.28*(t+n*0.3)+4.2)
    a=np.stack([r,g,b],-1); sp=(R.random((H,W))>0.997)*120; a+=sp[...,None]; return im(a,0.8)
def tartan():
    def bands(c,p): return ((c%p)<p*0.28).astype(float)
    h=bands(yy,120); v=bands(xx,120); h2=bands(yy+40,120)*0.5; v2=bands(xx+40,120)*0.5
    base=np.array([110,28,36],float); a=base[None,None]*np.ones((H,W,1))
    a=a*(1-0.45*h[...,None])+np.array([20,50,40])*0.45*h[...,None]; a=a*(1-0.45*v[...,None])+np.array([20,50,40])*0.45*v[...,None]
    thin=((yy%120)<4)|((xx%120)<4); a[thin]=a[thin]*0.4+np.array([200,170,90])*0.6
    a=a*(1-0.15*h2[...,None])*(1-0.15*v2[...,None]); return im(a+R.normal(0,4,(H,W,1)),0.7)
def gingham():
    p=54; h=((yy//p)%2).astype(float); v=((xx//p)%2).astype(float); k=(h+v)/2
    a=np.array([255,250,250])[None,None]*(1-k[...,None])+np.array([232,150,170])[None,None]*k[...,None]
    return im(a+R.normal(0,3,(H,W,1)),0.6)
def snow():
    t=yy/H; a=np.stack([30+t*40,60+t*60,120+t*80],-1); s=np.zeros((H,W))
    for _ in range(260):
        x,y=R.random()*W,R.random()*H; r=R.uniform(2,6); d=np.hypot(xx-x,yy-y); s=np.maximum(s,np.clip((r-d)/1.5,0,1)*R.uniform(.5,1))
    s=np.asarray(Image.fromarray((s*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))).astype(float)/255
    return im(a*(1-s[...,None])+255*s[...,None],0.4)
def pumpkin():
    rib=0.75+0.25*np.cos(xx/W*6.28*5)**2; a=np.stack([235*rib,120*rib,30*rib],-1); return im(a+R.normal(0,4,(H,W,1)),1)
def wallpaper():
    WW,HH=1600,1000; Y,X=np.mgrid[0:HH,0:WW]
    a=np.stack([210+30*np.sin(X/500+Y/700),190+30*np.sin(X/600+1),225+20*np.cos(Y/500)],-1)
    a+=np.exp(-((X-1150)**2+(Y-350)**2)/180000)[...,None]*np.array([40,10,30])
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
if __name__=='__main__':
    for n,f,m in [('chrome',chrome,'whole'),('holo',holo,'whole'),('tartan',tartan,'whole'),('gingham',gingham,'front'),('snow',snow,'whole'),('pumpkin',pumpkin,'front')]:
        cover.render(f(),f'kit-{n}.png',m)
    wallpaper().save('wallpaper.jpg',quality=88)
