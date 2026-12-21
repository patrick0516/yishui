# sheetpv.py cols out ids...: contact sheet of preview.png files
import sys
from PIL import Image
c=int(sys.argv[1]); L=sys.argv[3:]; w=2000//c; h=w*3//4; W=Image.new('RGB',(c*w,-(-len(L)//c)*h))
for i,n in enumerate(L): W.paste(Image.open(f'out/models/{n}/preview.png').convert('RGB').resize((w,h)),(i%c*w,i//c*h))
W.save(sys.argv[2])
