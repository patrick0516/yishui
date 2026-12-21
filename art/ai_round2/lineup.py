import json,sys
from PIL import Image
from actor_specs import SPECS
names=sys.argv[2:] or list(SPECS); anim=sys.argv[1].split(',')
cols=len(anim); im=Image.new('RGBA',(64*cols*len(names)+8*len(names),96),(70,82,84,255))
x=0
for n in names:
    s=Image.open(f'out/sprites/actors/{n}.png'); j=json.load(open(f'out/sprites/actors/{n}.json',encoding='utf-8'))
    for a in anim:
        if a in j['animations']:
            c=j['animations'][a]['frames'][0]; im.alpha_composite(s.crop(((c%8)*64,(c//8)*96,(c%8+1)*64,(c//8+1)*96)),(x,0))
        x+=64
    x+=8
im.resize((im.width*3,im.height*3),Image.NEAREST).save('out/preview/lineup.png')
