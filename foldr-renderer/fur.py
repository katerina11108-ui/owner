import numpy as np, sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
S=1024; K=4  # 256-grid * 4
def col(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],float)
def lowres_noise(cells, seed, size=S):
    r=np.random.default_rng(seed); a=(r.random((cells,cells))*255).astype(np.uint8)
    return np.asarray(Image.fromarray(a).resize((size,size),Image.BICUBIC)).astype(float)/255
def rrect(d,x0,y0,x1,y1,r,fill): d.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],radius=r*K,fill=fill)
def masks():
    back=Image.new('L',(S,S),0); d=ImageDraw.Draw(back)
    rrect(d,16,62,240,216,20,255); rrect(d,16,40,112,84,16,255)
    d.polygon([(96*K,40*K),(108*K,42*K),(126*K,64*K),(100*K,64*K)],fill=255)
    paper=Image.new('L',(S,S),0); d=ImageDraw.Draw(paper); rrect(d,24,68,150,118,5,255)
    front=Image.new('L',(S,S),0); d=ImageDraw.Draw(front); rrect(d,16,90,240,216,18,255)
    return [np.asarray(m)>0 for m in (back,paper,front)]
# ---------- pattern maps (return HxWx3 color) ----------
yy,xx=np.mgrid[0:S//2,0:S//2]; N2=S//2
def up(a): return np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((S,S),Image.BICUBIC)).astype(float)
def blobs(n,rmin,rmax,seed,ell=(0.6,1.6)):
    r=np.random.default_rng(seed); f=np.zeros((N2,N2))
    for _ in range(n):
        cx,cy=r.random(2)*N2; rad=r.uniform(rmin,rmax); e=r.uniform(*ell)
        f+=np.exp(-(((xx-cx)**2)/(rad**2*e)+((yy-cy)**2)/(rad**2)))
    return f
def blur(a,r): return np.asarray(Image.fromarray(np.clip(a*255,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
def mixc(m,a,b): return a[None,None]*(1-m[...,None])+b[None,None]*m[...,None]
def pat(name):
    if name=='leopard-pink':
        r=np.random.default_rng(5); ring=np.zeros((N2,N2)); cen=np.zeros((N2,N2))
        for _ in range(55):
            cx,cy=r.random(2)*N2; rad=r.uniform(14,21); ph=r.random()*6
            X=xx-cx; Y=yy-cy; d=np.sqrt((X/1.2)**2+Y**2)/rad; ang=np.arctan2(Y,X)
            ring+=np.exp(-((d-0.95)**2)/0.06)*(np.sin(ang*2.5+ph)>-0.45); cen+=np.exp(-(d**2)/0.4)
        ring=blur(np.clip(ring*1.8,0,1),1.4); cen=blur(np.clip(cen,0,1),2)
        c=mixc(cen*0.65,col('E7A1AA'),col('CE6F83')); c=c*(1-ring[...,None]*0.85)+col('9E3A55')*ring[...,None]*0.85
        return up(c)
    if name=='cow':
        m=blobs(14,30,52,3)+0.35*(lowres_noise(14,4,N2)-0.5); m=blur((m>0.55).astype(float),1.5)
        return up(mixc(m,col('F1ECE8'),col('2E2A2B')))
    if name=='brown-cow':
        m=blobs(11,32,56,13)+0.3*(lowres_noise(14,14,N2)-0.5); m=blur((m>0.6).astype(float),1.5)
        return up(mixc(m,col('F3EEE9'),col('4A2418')))
    if name=='zebra':
        w=lowres_noise(3,21,N2)*60+lowres_noise(8,22,N2)*14
        s=np.sin((xx*0.85+yy*0.5+w)/6.5); m=blur((s>0.0).astype(float),0.8)
        return up(mixc(m,col('F3F0EA'),col('151314')))
    if name=='giraffe':
        r=np.random.default_rng(31); pts=r.random((70,2))*N2; d1=np.full((N2,N2),1e9); d2=np.full((N2,N2),1e9)
        for p in pts:
            d=np.sqrt((xx-p[0])**2+(yy-p[1])**2); nd1=np.minimum(d1,d); d2=np.where(d<d1,d1,np.minimum(d2,d)); d1=nd1
        m=blur((((d2-d1)+(lowres_noise(12,33,N2)-0.5)*5)>5.5).astype(float),1.4)
        return up(mixc(m,col('F0E2C4'),col('8C4F24')))
    if name=='yellow':
        m=blobs(9,22,40,41)+0.4*(lowres_noise(10,42,N2)-0.5); m=blur((m>0.6).astype(float),3)
        return up(mixc(m,col('EBB431'),col('F7E6B8')))
    if name=='brown':
        n=lowres_noise(6,51,N2)*0.6+lowres_noise(20,52,N2)*0.4
        return up(mixc(n,col('7A3F1C'),col('B5703A')))
    if name=='marabou':
        n=lowres_noise(5,61,N2)
        return up(mixc(n,col('E98FA8'),col('F6C3D1')))
    raise ValueError(name)
# ---------- fur strands ----------
def flow(seed):  # angle field: mostly downward
    return math.pi/2 + (lowres_noise(5,seed)-0.5)*1.4 + (lowres_noise(18,seed+1)-0.5)*0.6
def shade_y(y, y0, y1): t=np.clip((y-y0)/(y1-y0),0,1); return 1.12-0.32*t

def shade_map(mask):
    ys,xs=np.nonzero(mask); y0,y1=ys.min(),ys.max()
    vy=np.clip((np.arange(S)-y0)/(y1-y0),0,1); vert=(1.10-0.30*vy)[:,None]*np.ones((1,S))
    m=Image.fromarray((mask*255).astype(np.uint8)); inner=np.asarray(m.filter(ImageFilter.GaussianBlur(34))).astype(float)/255
    pillow=0.62+0.45*np.clip(inner*1.6-0.3,0,1)
    return (vert*pillow)[...,None]
def draw_fur(img, mask, cmap, seed, density=1.0, length=(10,22), width=(1,2), curl=0.0, wispy=False, sheen=0.06):
    r=np.random.default_rng(seed); strands=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(strands)
    ys,xs=np.nonzero(mask)
    sm=shade_map(mask); cm=np.clip(cmap*sm,0,255)
    ang=flow(seed)
    m=Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    u=Image.fromarray(np.clip(np.concatenate([cm*(0.85 if wispy else 0.55),np.asarray(m)[...,None]],2),0,255).astype(np.uint8),'RGBA')
    img.alpha_composite(u)
    n=int(len(xs)/(12 if not wispy else 10)*density)
    idx=r.integers(0,len(xs),n); idx=idx[np.argsort(ys[idx]+r.normal(0,6,len(idx)))]
    for k in idx:
        x,y=float(xs[k]),float(ys[k]); a=ang[int(y),int(x)]+r.normal(0,0.22)
        L=r.uniform(*length); c=cm[int(y),int(x)]*r.uniform(0.86,1.12)
        segs=4 if curl>0 else 1; px,py=x,y; w=int(r.integers(width[0],width[1]+1))
        for sgi in range(segs):
            aa=a+(r.normal(0,curl) if curl>0 else 0)
            nx=px+math.cos(aa)*L/segs; ny=py+math.sin(aa)*L/segs
            t=(sgi+1)/segs; tip=np.clip(c*(1+sheen*t),0,255)
            alpha=int(255*(1-(0.7 if wispy else 0.35)*t))
            d.line([(px,py),(nx,ny)],fill=(int(tip[0]),int(tip[1]),int(tip[2]),alpha),width=w)
            px,py=nx,ny; a=aa
    img.alpha_composite(strands)
def contact_shadow(img, front):
    # dark band above front top edge (onto back/paper)
    m=Image.fromarray((front*255).astype(np.uint8)); sh=ImageChops.offset(m,0,-14).filter(ImageFilter.GaussianBlur(16))
    a=np.asarray(sh).astype(float)*0.7*(1-front)
    layer=np.zeros((S,S,4)); layer[...,3]=a
    img.alpha_composite(Image.fromarray(layer.astype(np.uint8),'RGBA'))
def drop_shadow(img):
    a=np.asarray(img)[...,3]; sh=Image.fromarray(a).filter(ImageFilter.GaussianBlur(18)); sh=ImageChops.offset(sh,0,16)
    s=np.zeros((S,S,4)); s[...,3]=np.asarray(sh).astype(float)*0.38
    out=Image.fromarray(s.astype(np.uint8),'RGBA'); out.alpha_composite(img); return out
def paper_layer(img,paper):
    p=np.zeros((S,S,4)); p[...,:3]=col('F4EEDF'); g=np.linspace(1.0,0.9,S)[:,None]; p[...,:3]*=g[...,None]; p[...,3]=paper*255
    img.alpha_composite(Image.fromarray(p.astype(np.uint8),'RGBA'))
def render_fur(name, out, seed=1, **kw):
    back,paper,front=masks(); cmap=pat(name)
    img=Image.new('RGBA',(S,S),(0,0,0,0))
    draw_fur(img,back,np.roll(cmap,(37,61),(0,1))*0.78,seed,**kw)
    paper_layer(img,paper)
    contact_shadow(img,front)
    draw_fur(img,front,cmap,seed+100,**kw)
    m=Image.fromarray((front*255).astype(np.uint8)); edge=np.asarray(m).astype(float)-np.asarray(ImageChops.offset(m,0,10)).astype(float)
    rim=np.asarray(Image.fromarray(np.clip(edge,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float)
    l=np.zeros((S,S,4)); l[...,:3]=255; l[...,3]=rim*0.22
    img.alpha_composite(Image.fromarray(l.astype(np.uint8),'RGBA'))
    if kw.get('wispy'):
        glow=img.filter(ImageFilter.GaussianBlur(6)); g=np.asarray(glow).astype(float); g[...,3]*=0.55; base=Image.fromarray(g.astype(np.uint8),'RGBA'); base.alpha_composite(img); img=base
    img=img.filter(ImageFilter.GaussianBlur(0.35))
    img=drop_shadow(img)
    img.resize((512,512),Image.LANCZOS).save(out)

PALS={'plumage-blush':(['F4E2DA','EBB9BC','D88D98'],'F7EAE3',0.0),'plumage-teal':(['2E8C8C','17667A','0D3F55'],'7FC6BE',0.4),'plumage-guinea':(['6E7280','4A4D58','2C2E36'],'8A8E99',0.0)}
def draw_feathers(mask, pal, seed, row=44, col_w=60, L=118, W=112, dots=False):
    r=np.random.default_rng(seed); layer=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(layer)
    cols,rach,irid=pal; cols=[np.array([int(c[i:i+2],16) for i in (0,2,4)],float) for c in cols]; rc=np.array([int(rach[i:i+2],16) for i in (0,2,4)],float)
    ys,xs=np.nonzero(mask); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    sm=shade_map(mask)
    base=np.clip(cols[1]*0.88*sm,0,255); mb=Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    baseL=Image.fromarray(np.clip(np.concatenate([base,np.asarray(mb)[...,None]],2),0,255).astype(np.uint8),'RGBA')
    for ri,yc in enumerate(range(int(y0)-int(L*0.35),int(y1)-int(L*0.3),row)):
        off=(col_w/2)*(ri%2)
        for xc in np.arange(x0+off-col_w*0.3,x1+col_w*0.3,col_w):
            yy_=int(min(max(yc+L*0.4,0),S-1)); xx_=int(min(max(xc,0),S-1))
            if not mask[yy_,xx_]: continue
            a=math.pi/2+r.normal(0,0.14); sc=r.uniform(0.88,1.12); Lf=L*sc; Wf=W*sc
            shade=sm[min(int(yc+Lf*0.7),S-1),xx_,0]; tone=r.uniform(0.9,1.08); hue=r.uniform(-1,1)
            ex,ey=math.cos(a),math.sin(a); nx_,ny_=-ey,ex
            d.ellipse([xc-Wf*0.5,yc+Lf*0.35,xc+Wf*0.5,yc+Lf*1.02],fill=(0,0,0,22))
            steps=int(Lf/1.4)
            for i in range(steps):
                t=i/steps
                if t<0.08: continue
                px=xc+ex*t*Lf; py=yc+ey*t*Lf
                u=(t-0.08)/0.92; hw=Wf/2*math.sqrt(max(0,1-(2*u-1)**2))*(0.55+0.45*u) if u<0.5 else Wf/2*math.sqrt(max(0,1-(2*u-1)**2))
                c=(cols[0]*(1-u)+cols[1]*u) if u<0.6 else (cols[1]*(1-(u-0.6)/0.4)+cols[2]*((u-0.6)/0.4))
                if irid: c=c+np.array([10,40,50])*irid*hue*math.sin(u*5+hue)
                c=np.clip(c*shade*tone,0,255)
                for side in (-1,1):
                    jit=r.normal(0,0.06)
                    mx=px+nx_*side*hw*0.6+ex*hw*(0.35+jit); my=py+ny_*side*hw*0.6+ey*hw*(0.35+jit)
                    bx=px+nx_*side*hw+ex*hw*(0.6+jit); by=py+ny_*side*hw+ey*hw*(0.6+jit)
                    cc=np.clip(c*1.06,0,255)
                    d.line([(px,py),(mx,my)],fill=(int(c[0]),int(c[1]),int(c[2]),235),width=2)
                    d.line([(mx,my),(bx,by)],fill=(int(cc[0]),int(cc[1]),int(cc[2]),130),width=1)
                if dots and 0.25<u<0.95 and r.random()<0.12:
                    s_=r.uniform(-1,1)*hw*0.65; dx,dy=px+nx_*s_,py+ny_*s_; d.ellipse([dx-3,dy-3,dx+3,dy+3],fill=(238,238,232,235))
            rr=np.clip(rc*1.0+np.array(cols[1])*0.0,0,255)
            d.line([(xc+ex*0.08*Lf,yc+ey*0.08*Lf),(xc+ex*0.92*Lf,yc+ey*0.92*Lf)],fill=(int(rr[0]),int(rr[1]),int(rr[2]),95),width=2)
    dil=Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(5))
    dil=np.asarray(dil).astype(float)/255
    top=np.zeros((S,S)); top[int(y0)-4:,:]=1; top=np.asarray(Image.fromarray((top*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(float)/255
    baseL.alpha_composite(layer); layer=baseL
    a=np.asarray(layer).astype(float); a[...,3]*=dil*top
    return Image.fromarray(a.astype(np.uint8),'RGBA')
def render_feather(name,out,seed=3):
    back,paper,front=masks(); pal=PALS[name]; dots=(name=='plumage-guinea')
    img=Image.new('RGBA',(S,S),(0,0,0,0))
    b=draw_feathers(back,pal,seed,dots=dots); bb=np.asarray(b).astype(float); bb[...,:3]*=0.8; img.alpha_composite(Image.fromarray(bb.astype(np.uint8),'RGBA'))
    paper_layer(img,paper); contact_shadow(img,front)
    img.alpha_composite(draw_feathers(front,pal,seed+7,dots=dots))
    img=img.filter(ImageFilter.GaussianBlur(0.35)); img=drop_shadow(img)
    img.resize((512,512),Image.LANCZOS).save(out)
if __name__=='__main__':
    if sys.argv[1].startswith('plumage'):
        render_feather(sys.argv[1], f'fur-{sys.argv[1]}.png'); sys.exit()

    name=sys.argv[1]; kw={}
    if name=='marabou': kw=dict(length=(26,52),width=(1,2),curl=0.45,wispy=True,density=1.2,sheen=0.12)
    render_fur(name, f'fur-{name}.png', seed=hash(name)%1000, **kw)
