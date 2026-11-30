# Cuts the stickers out of the four sticker sheets (keeps the white die-cut border).
from PIL import Image, ImageFilter
import numpy as np
from scipy import ndimage
import sys, os
src=sys.argv[1]; LAB=sys.argv[2]; out='cut'
os.makedirs(out,exist_ok=True)
NAMES={
 '1':['sack_gifts',None,'boot_carrot','pn2a','stack3','stack_tall','star_sack','pn3a','pn1a','pn2b','pn1b','red_sack','gifts2','gift_orange'],
 '2':['boat',None,'horse_head','sint_gift','pn1c','choc_s','book','sint_staff','pn2c','horse','mijter'],
 '3':['piet_gift',None,'piet_read','piet_run','pn1d','pn2d','piet_sack','piet_wave','pn3b'],
 '4':['houses3',None,'hat_purple','sint_letters','pn1e','hat_orange','pn1f','book2','blue_shoe','pn3c','house_brown','red_boot','pn2e','pn2f'],
}
for n,names in NAMES.items():
    im=Image.open(f'{src}/{n}.jpg').convert('RGB')
    l2=np.load(f'{LAB}/lab{n}.npy')
    ids=[i+1 for i,s in enumerate(ndimage.find_objects(l2)) if (l2[s]==i+1).sum()>=1500]
    assert len(ids)==len(names),(n,len(ids))
    for i,name in zip(ids,names):
        if not name: continue
        m=(l2==i)
        m=ndimage.binary_fill_holes(m)
        ys,xs=np.where(m); x0,x1,y0,y1=xs.min()-2,xs.max()+3,ys.min()-2,ys.max()+3
        a=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7))
        rgba=im.copy(); rgba.putalpha(a)
        rgba.crop((x0,y0,x1,y1)).save(f'{out}/{name}.png')
print('ok')
