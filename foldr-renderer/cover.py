import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import fur
S=1024
def lowres(cells,seed,w,h):
    r=np.random.default_rng(seed); a=(r.random((cells,cells))*255).astype(np.uint8)
    return np.asarray(Image.fromarray(a).resize((w,h),Image.BICUBIC)).astype(float)/255
def photo(kind,W=900,H=720):
    yy,xx=np.mgrid[0:H,0:W]; r=np.random.default_rng(3)
    if kind=='sunset':
        t=yy/H; sky=np.stack([np.interp(t,[0,.45,.62],[40,236,255]),np.interp(t,[0,.45,.62],[52,120,170]),np.interp(t,[0,.45,.62],[110,140,110])],-1)
        hz=int(H*.62); sea=np.stack([np.interp(t,[.62,1],[70,25]),np.interp(t,[.62,1],[60,30]),np.interp(t,[.62,1],[110,60])],-1)
        img=np.where((yy<hz)[...,None],sky,sea)
        d=np.sqrt((xx-W*.6)**2+(yy-H*.55)**2); img+= (np.exp(-(d/38)**2)*120+np.exp(-(d/160)**2)*60)[...,None]*np.array([1,.7,.35])
        cl=lowres(6,4,W,H)*0.6+lowres(20,5,W,H)*0.4; cl=np.clip((cl-.55)*3,0,1)*(yy<hz*0.9)
        img=img*(1-cl[...,None]*.5)+np.array([255,170,160])*cl[...,None]*.5
        refl=np.exp(-((xx-W*.6)/30)**2)*(yy>hz)*(0.5+0.5*np.sin(yy*0.9))*0.7
        img+=refl[...,None]*np.array([255,190,120])
    elif kind=='bokeh':
        img=np.zeros((H,W,3))+np.array([18,14,30]); g=np.zeros((H,W,3))
        for _ in range(70):
            cx,cy=r.random()*W,r.random()*H; rad=r.uniform(18,60); c=np.array([[255,190,120],[255,120,160],[140,170,255],[255,230,180]][r.integers(4)])*r.uniform(.4,1)
            d=np.sqrt((xx-cx)**2+(yy-cy)**2); m=np.clip((rad-d)/3,0,1)*(0.45+0.25*(d/rad)); g+=m[...,None]*c*0.7
        img=img+g; img+=np.stack([yy*0+0, yy/H*30, yy/H*40],-1)
    elif kind=='clouds':
        t=yy/H; img=np.stack([np.interp(t,[0,1],[196,250]),np.interp(t,[0,1],[180,214]),np.interp(t,[0,1],[240,226])],-1)
        cl=lowres(5,11,W,H)*0.55+lowres(14,12,W,H)*0.3+lowres(40,13,W,H)*0.15; cl=np.clip((cl-.5)*2.6,0,1)
        sh=np.clip((lowres(5,11,W,H)-.6)*3,0,1)
        img=img*(1-cl[...,None])+np.array([255,246,250])*cl[...,None]-sh[...,None]*np.array([30,24,8])
    n=np.random.default_rng(9).normal(0,5,(H,W,1)); img=np.clip(img+n,0,255)
    return Image.fromarray(img.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
def cover_fit(im,w,h,zoom=1.0,ox=0,oy=0):
    s=max(w/im.width,h/im.height)*zoom; im2=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    x=(im2.width-w)//2+ox; y=(im2.height-h)//2+oy; return im2.crop((x,y,x+w,y+h))
def render(ph, out, mode='whole'):
    back,paper,front=fur.masks(); K=4
    bx0,by0,bx1,by1=16*K-8,40*K-8,240*K+8,216*K+8
    if mode=='front': bx0,by0,bx1,by1=16*K-4,90*K-4,240*K+4,216*K+4
    P=np.asarray(cover_fit(ph,bx1-bx0,by1-by0).convert('RGB')).astype(float)
    full=np.zeros((S,S,3)); full[by0:by1,bx0:bx1]=P
    img=Image.new('RGBA',(S,S),(0,0,0,0))
    def layer(mask,rgb,shade=None):
        a=np.zeros((S,S,4)); c=rgb.copy()
        if shade is not None: c=c*shade
        a[...,:3]=np.clip(c,0,255); m=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(float); a[...,3]=m
        img.alpha_composite(Image.fromarray(a.astype(np.uint8),'RGBA'))
    # back: same photo (continuous wrap), darker + slight parallax, or solid avg tint in front-only mode
    if mode=='whole': bk=np.roll(full,(-10,-6),(0,1))*0.66
    else: avg=P.reshape(-1,3).mean(0); bk=np.zeros((S,S,3))+avg*0.62
    layer(back,bk,fur.shade_map(back))
    # back inner edge line (fold)
    fur.paper_layer(img,paper); fur.contact_shadow(img,front)
    sm=fur.shade_map(front); sm=0.55+0.45*(sm-sm.min())/(sm.max()-sm.min()+1e-6)
    layer(front,full,(0.72+0.38*sm))
    # bevel: darken outer 10px of front, light rim top
    m=Image.fromarray((front*255).astype(np.uint8)); er=m.filter(ImageFilter.MinFilter(17)).filter(ImageFilter.GaussianBlur(6))
    edge=(np.asarray(m).astype(float)-np.asarray(er).astype(float)).clip(0,255)
    l=np.zeros((S,S,4)); l[...,3]=edge*0.35; img.alpha_composite(Image.fromarray(l.astype(np.uint8),'RGBA'))
    top=np.asarray(m).astype(float)-np.asarray(ImageChops.offset(m,0,7)).astype(float)
    rim=np.asarray(Image.fromarray(np.clip(top,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(float)
    l=np.zeros((S,S,4)); l[...,:3]=255; l[...,3]=rim*0.45; img.alpha_composite(Image.fromarray(l.astype(np.uint8),'RGBA'))
    # laminated gloss band
    yy,xx=np.mgrid[0:S,0:S]; band=np.exp(-(((xx*0.55+yy)-760)/70)**2)*front*0.12
    l=np.zeros((S,S,4)); l[...,:3]=255; l[...,3]=band*255; img.alpha_composite(Image.fromarray(l.astype(np.uint8),'RGBA'))
    img=fur.drop_shadow(img); img.resize((512,512),Image.LANCZOS).save(out)
if __name__=='__main__':
    for k in ['sunset','bokeh','clouds']:
        ph=photo(k); ph.save(f'photo-{k}.jpg',quality=90)
        render(ph,f'cover-{k}.png','whole')
    render(photo('sunset'),'cover-sunset-front.png','front')
