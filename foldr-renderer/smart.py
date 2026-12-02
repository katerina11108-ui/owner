import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import fur, cover
S=1024; K=4
def collage(photos, W=900, H=720, gut=14):
    c=Image.new('RGB',(W,H),(250,248,244)); w=(W-gut*3)//2; h=(H-gut*3)//2
    for i,p in enumerate(photos[:4]): c.paste(cover.cover_fit(p,w,h),(gut+(i%2)*(w+gut), gut+(i//2)*(h+gut)))
    return c
def album(W=900,H=720):
    im=Image.new('RGB',(W,H),(236,226,206)); dr=ImageDraw.Draw(im)
    dr.ellipse([W*.5-170,H*.42-170,W*.5+170,H*.42+170],fill=(196,88,56))
    dr.rectangle([0,H*.68,W,H],fill=(38,52,64))
    for i in range(3): dr.rectangle([W*.5-170,H*.76+i*34,W*.5-170+(320 if i==0 else 200),H*.76+i*34+14],fill=(236,226,206) if i==0 else (150,160,168))
    a=np.asarray(im).astype(float)+np.random.default_rng(2).normal(0,5,(H,W,1))
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5))
def solid(rgb,W=900,H=720):
    yy=np.mgrid[0:H,0:W][0]; base=np.array(rgb,float)
    img=base[None,None,:]*(1.05-0.12*yy[...,None]/H)+np.random.default_rng(4).normal(0,3,(H,W,1))
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8))
def doc_peek(out, rgb=(132,104,190)):
    # taller paper with a real first page drawn on it
    orig=fur.masks
    def masks():
        b,p,f=orig(); pm=Image.new('L',(S,S),0); d=ImageDraw.Draw(pm); d.rounded_rectangle([30*K,46*K,186*K,120*K],radius=5*K,fill=255)
        return b,np.asarray(pm)>0,f
    fur.masks=masks
    old=fur.paper_layer
    def paper(img,paper):
        old(img,paper); l=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(l)
        x0,y0=40*K,54*K
        d.rectangle([x0,y0,x0+70*K,y0+6*K],fill=(40,40,48,230))          # title
        d.rectangle([x0+100*K,y0,x0+136*K,y0+6*K],fill=(132,104,190,220)) # tag
        for i in range(5): d.rectangle([x0,y0+(12+i*7)*K,x0+(136 if i%3 else 110)*K,y0+(14+i*7)*K],fill=(120,120,130,170))
        img.alpha_composite(l)
    fur.paper_layer=paper
    cover.render(solid(rgb),out,'front'); fur.masks=orig; fur.paper_layer=old
if __name__=='__main__':
    ps=[cover.photo(k) for k in ['sunset','bokeh','clouds']]+[cover.photo('sunset').transpose(Image.FLIP_LEFT_RIGHT)]
    cover.render(collage(ps),'smart-collage.png','front')
    cover.render(album(),'smart-album.png','whole')
    doc_peek('smart-docpeek.png')
