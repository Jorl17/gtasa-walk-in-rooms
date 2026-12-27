"""One picture with the views of several places.   python sheet.py <out.jpg> <Place> ..."""
import os,sys
from PIL import Image
F='SCRATCHPAD/fleet/'; L=sys.argv[2:]; S=Image.new('RGB',(1800,282*len(L)))
for i,n in enumerate(L):
    d='%s%s/walk-in-rooms/out/%s/'%(F,n,n); have=[k for k in ('front','inside_1','inside_2','above') if os.path.exists(d+k+'.png')]
    for j,k in enumerate(have[:4]):
        im=Image.open(d+k+'.png').convert('RGB'); im.thumbnail((450,282)); S.paste(im,(450*j,282*i))
S.save(sys.argv[1],quality=90)
