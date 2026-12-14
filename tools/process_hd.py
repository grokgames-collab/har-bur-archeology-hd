#!/usr/bin/env python3
"""HD assets: walk-cycle frames (appended to hero strips), jeeps (+separate wheels), hats, shop items, shop stalls."""
import numpy as np, json, os, sys
from PIL import Image, ImageFilter, ImageDraw
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G=lambda f: os.path.join(R,'gen',f)
SPR=os.path.join(R,'assets','spr')
sys.path.insert(0,os.path.join(R,'tools'))
def key(im):
    a=np.asarray(im.convert('RGB')).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]
    bg=(g<0.5*r)&(b>0.30*r)&(b>g+40)&(r>90)
    m=np.clip(((np.minimum(r,b)-g)-25)/60,0,1)*((b>0.28*r)&(r>70))
    alpha=1-np.maximum(bg.astype(np.float32),m)
    al=Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6))
    alpha=np.asarray(al).astype(np.float32)/255
    band=np.asarray(Image.fromarray(((alpha<.99)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)))>0
    mn=np.minimum(r,b); sp=np.clip(mn-g,0,None)*band
    out=np.dstack([r-sp*.9,g,b-sp*.9,alpha*255]).clip(0,255).astype(np.uint8)
    return Image.fromarray(out,'RGBA')
def cells(im,cols,rows):
    W,H=im.size; cw,ch=W/cols,H/rows
    return [im.crop((int(c*cw),int(r*ch),int((c+1)*cw),int((r+1)*ch))) for r in range(rows) for c in range(cols)]
def bbox(im,th=40):
    a=np.asarray(im)[...,3]; ys,xs=np.where(a>th)
    if not len(ys): return None
    return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def trim(im,pad=2):
    b=bbox(im); x0,y0,x1,y1=b
    return im.crop((max(0,x0-pad),max(0,y0-pad),min(im.width,x1+pad),min(im.height,y1+pad)))
def biggest(im):
    """keep only the largest connected opaque blob (+anything overlapping its bbox) to drop stray specks"""
    from scipy import ndimage
    a=np.asarray(im).copy(); m=a[...,3]>40
    lab,n=ndimage.label(m)
    if n<=1: return im
    sizes=ndimage.sum(m,lab,range(1,n+1)); keep=np.zeros_like(m)
    big=sizes.max()
    objs=ndimage.find_objects(lab)
    for i,s in enumerate(sizes):
        sl=objs[i]; edge=sl[0].start<=1 or sl[1].start<=1 or sl[0].stop>=m.shape[0]-1 or sl[1].stop>=m.shape[1]-1
        if s>=big*0.04 and not (edge and s<big): keep|=lab==(i+1)
    keep=ndimage.binary_dilation(keep,iterations=2)
    a[...,3]=np.where(keep,a[...,3],0)
    return Image.fromarray(a,'RGBA')
LV=['meso','egypt','india','china','greece']
meta={'jeep':{},'hat':{},'shop':{},'item':{}}
step=sys.argv[1] if len(sys.argv)>1 else 'all'

# ---------- walk cycle: frames 12..15 appended to each hero strip ----------
if step in('all','walk'):
    sm=json.load(open(os.path.join(R,'src','sprmeta.json')))
    heroes=['amara','kenji','sofia','liam','priya','zaid','elena','malik','meilin','kai']
    CS=200
    for h in heroes:
        strip=Image.open(os.path.join(SPR,f'hero_{h}.webp')).convert('RGBA')
        strip=strip.crop((0,0,CS*12,CS))
        m0=sm[h][0]; bot0,top0,hx0=m0
        im=Image.open(G(f'walk_{h}.jpg')).convert('RGB')
        fr=[biggest(key(c)) for c in cells(im,4,2)][:4]
        out=Image.new('RGBA',(CS*16,CS),(0,0,0,0)); out.paste(strip,(0,0))
        info=sm[h][:12]
        for i,f in enumerate(fr):
            a=np.asarray(f)[...,3]; ys,xs=np.where(a>40)
            top=ys.min(); bot=np.percentile(ys,99.7)
            sel=ys<top+(bot-top)*.22; hx=xs[sel].mean()
            s=(bot0-top0)/(bot-top)
            f2=f.resize((max(1,round(f.width*s)),max(1,round(f.height*s))),Image.LANCZOS)
            dx=round(hx0-hx*s); dy=round(bot0-bot*s)
            cell=Image.new('RGBA',(CS,CS),(0,0,0,0)); cell.alpha_composite(f2,(max(-f2.width,dx),max(-f2.height,dy))) if dx>=0 and dy>=0 else cell.paste(f2,(dx,dy),f2)
            out.paste(cell,((12+i)*CS,0))
            a2=np.asarray(cell)[...,3]; ys2,xs2=np.where(a2>40)
            t2=ys2.min(); b2=np.percentile(ys2,99.7); sel2=ys2<t2+(b2-t2)*.22
            info.append([round(float(b2),1),round(float(t2),1),round(float(xs2[sel2].mean()),1)])
        out.save(os.path.join(SPR,f'hero_{h}.webp'),quality=86,method=6)
        sm[h]=info
    json.dump(sm,open(os.path.join(R,'src','sprmeta.json'),'w'))
    print('walk ok')

if os.path.exists(os.path.join(R,'src','hdmeta.json')):
    meta.update(json.load(open(os.path.join(R,'src','hdmeta.json'))))

# ---------- jeeps: body (wheels removed) + wheel sprite ----------
if step in('all','jeep'):
    im=Image.open(G('jeeps.jpg')).convert('RGB')
    im=im.resize((im.width*2,im.height*2),Image.LANCZOS)
    cs=cells(im,3,2)
    for li,lv in enumerate(LV):
        j=trim(biggest(key(cs[li])),1); a=np.asarray(j).copy(); H,W=a.shape[:2]; al=a[...,3]>60
        # wheel columns: opaque within the bottom 6% of the image
        low=al[int(H*.94):,:].any(0); xs=np.where(low)[0]
        groups=[];start=xs[0];prev=xs[0]
        for x in xs[1:]:
            if x-prev>3: groups.append((start,prev));start=x
            prev=x
        groups.append((start,prev)); groups=sorted(groups,key=lambda g:-(g[1]-g[0]))[:2]; groups.sort()
        wheels=[]
        bot=H-1
        while not al[bot].any(): bot-=1
        for g0,g1 in groups:
            cx=(g0+g1)/2; rs=[]
            for dfrac in (.05,.09,.13):
                d=H*dfrac; row=al[int(bot-d)]; x=int(cx)
                l=x
                while l>0 and row[l-1]: l-=1
                rr=x
                while rr<W-1 and row[rr+1]: rr+=1
                c=(rr-l+1)/2; rs.append((c*c+d*d)/(2*d)); cx=(l+rr)/2
            r=float(np.median(rs)); cy=bot-r+1
            wheels.append([float(cx),float(cy),float(r)])
        r=min(w[2] for w in wheels)
        # wheel sprite: rear wheel disc
        cx,cy,_=wheels[0]; R2=int(np.ceil(r))+1
        wimg=j.crop((int(cx-R2),int(cy-R2),int(cx+R2),int(cy+R2)))
        mask=Image.new('L',wimg.size,0);ImageDraw.Draw(mask).ellipse((R2-r,R2-r,R2+r,R2+r),fill=255)
        wa=np.asarray(wimg).copy(); wa[...,3]=np.minimum(wa[...,3],np.asarray(mask)); Image.fromarray(wa).save(os.path.join(SPR,f'jeepwheel_{lv}.webp'),quality=88)
        # body: erase both discs; upper half of each disc becomes a dark wheel well
        yy,xx=np.mgrid[0:H,0:W]
        for cx,cy,rr in wheels:
            d=np.hypot(xx-cx,yy-cy); disc=d<=rr+1.5
            well=disc&(yy<cy-rr*.02)&(a[...,3]>60)
            a[disc,3]=0
            a[well,0]=34;a[well,1]=26;a[well,2]=22;a[well,3]=255
        Image.fromarray(a).save(os.path.join(SPR,f'jeep_{lv}.webp'),quality=88)
        # seat: highest opaque point in the rear-third region (seat back) and door line (body top) mid-cabin
        colTop=[np.where(al[:,x])[0].min() if al[:,x].any() else H for x in range(W)]
        meta['jeep'][lv]={'w':W,'h':H,'wheels':wheels,'r':r}
        print(lv,W,H,wheels)

# ---------- hats ----------
if step in('all','hat'):
    im=Image.open(G('hats.jpg')).convert('RGB'); im=im.resize((im.width*2,im.height*2),Image.LANCZOS)
    cs=cells(im,3,5)
    for li,lv in enumerate(LV):
        for k in range(3):
            h=trim(biggest(key(cs[li*3+k])),2); h=h.resize((max(1,h.width//2),max(1,h.height//2)),Image.LANCZOS)
            h.save(os.path.join(SPR,f'hat_{lv}_{k}.webp'),quality=88); meta['hat'][f'{lv}_{k}']=[h.width,h.height]
    print('hats ok')

# ---------- items ----------
if step in('all','item'):
    im=Image.open(G('items.jpg')).convert('RGB'); cs=cells(im,3,3)
    names=['epic','legendary','mythic','brush2','dynamite','stick','cash','jeepkey','rocket']
    for n,c in zip(names,cs):
        t=trim(biggest(key(c)),3); t.save(os.path.join(SPR,f'item_{n}.webp'),quality=88); meta['item'][n]=[t.width,t.height]
    print('items ok')

# ---------- shop stalls ----------
if step in('all','shop'):
    im=Image.open(G('shops.jpg')).convert('RGB'); im=im.resize((im.width*2,im.height*2),Image.LANCZOS)
    cs=cells(im,2,3)
    order={'meso':0,'india':1,'china':2,'greece':3,'egypt':5}
    for lv in LV:
        s=trim(biggest(key(cs[order[lv]])),1); a=np.asarray(s)[...,3]>60; H,W=a.shape
        bots=np.array([np.where(a[:,x])[0].max() if a[:,x].any() else -1 for x in range(W)])
        deep=int(bots.max()); cand=bots[bots>H*.85]
        foot=int(np.percentile(cand,15)) if len(cand) else deep
        s.save(os.path.join(SPR,f'prop_shop_{lv}.webp'),quality=86,method=6)
        BOARD={'meso':[.35,.33,.6,.5],'egypt':[.34,.29,.66,.47],'india':[.34,.35,.65,.51],'china':[.36,.32,.67,.48],'greece':[.33,.29,.645,.48]}
        meta['shop'][lv]={'w':W,'h':H,'foot':foot,'deep':deep,'board':BOARD[lv]}
        print('shop',lv,W,H,foot,deep)
json.dump(meta,open(os.path.join(R,'src','hdmeta.json'),'w'))

# ---------- head width per frame (for hats): appended as 4th meta value ----------
if step in('all','walk','head'):
    sm=json.load(open(os.path.join(R,'src','sprmeta.json')))
    for h,frames in sm.items():
        s=np.asarray(Image.open(os.path.join(SPR,f'hero_{h}.webp')).convert('RGBA'))[...,3]
        for i,fm in enumerate(frames):
            a=s[:,i*200:(i+1)*200]>60; bot,top,hx=fm[:3]
            row=int(top+(bot-top)*.13); xs=np.where(a[row])[0]
            hw=float(xs.max()-xs.min()+1) if len(xs) else 50.0
            frames[i]=[bot,top,hx,round(hw,1)]
    json.dump(sm,open(os.path.join(R,'src','sprmeta.json'),'w'))
    print('head ok',sm['amara'][0],sm['amara'][12])
