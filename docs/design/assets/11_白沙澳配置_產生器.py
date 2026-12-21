import sys
W,H=64,34
g=[['"']*W for _ in range(H)]
def put(x,y,c):
    if 0<=x<W and 0<=y<H: g[y][x]=c
def rect(x0,y0,x1,y1,c):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): put(x,y,c)
def get(x,y): return g[y][x]
# hill: north band with irregular lower edge
edge=[4,4,5,5,5,4,4,3,3,4,5,6,6,5,4,4,3,3,3,3,4,4,5,5,6,6,5,4,3,3,3,4,5,6,6,6,7,7,6,6,5,5,5,6,7,8,8,8]
for x in range(W):
    e=edge[x] if x<len(edge) else 9
    for y in range(0,e): put(x,y,'^')
# sea: shoreline curving (bay)
def shore_x(y):
    if y<9: return 51
    if y<17: return 52
    if y<23: return 49
    return min(56,49+(y-22))
for y in range(H):
    s=shore_x(y)
    for x in range(s,W): put(x,y,'~')
    band=4 if y<17 else (6 if y<23 else 6+(y-22))
    for x in range(s-band,s):
        if get(x,y)!='^': put(x,y,',')
# 望潮石 headland
rect(52,1,59,8,'%'); rect(55,2,57,3,'.')   # platform
for y in range(4,10): put(54,y,'.')        # stairs down the west face
rect(48,6,54,9,',')
put(54,3,'.'); put(56,2,'@')   # 小六
put(57,3,'o')   # 看海點
# 官道 from west, curving up into plaza
for x in range(0,16):
    y0=20 if x<8 else (19 if x<12 else 18)
    rect(x,y0,x,y0+2,'.')
# plaza: irregular stone area
for y in range(15,22):
    for x in range(16,37):
        if (x-27)**2/64+(y-18)**2/8<=1: put(x,y,'=')   # '=' here = stone paving
# north path up the hill (winding)
pts=[(28,15),(28,13),(29,11),(30,9),(30,7),(29,5),(28,3)]
for (x,y) in pts:
    rect(x,y-1,x+1,y,'.')
rect(28,10,29,14,'.'); rect(29,8,30,10,'.'); rect(29,4,30,8,'.'); rect(28,2,29,4,'.')
put(28,1,'E'); put(29,1,'E')
# shore road plaza -> net shed yard -> pier root
for x in range(36,50):
    yy=18 if x<44 else 17
    rect(x,yy,x,yy+2,'.')
# south lane from plaza down to cross street
rect(29,21,30,27,'.')
# cross street (y 28-29) from shrine (west) to south pier/beach (east)
for x in range(10,46):
    yy=28 if x<40 else 27
    rect(x,yy,x,yy+1,'.')
# buildings  (footprint '#', door '+', facades face south)
B={}
def bld(k,x0,y0,x1,y1,doors):
    rect(x0,y0,x1,y1,'#'); B[k]=(x0,y0,x1,y1)
    for d in doors: put(d,y1,'+')
bld('shop',12,11,20,14,[15,16])     # 何四娘雜貨鋪 9 wide, stall in front
rect(13,15,21,16,'.')               # shop front yard -> plaza
bld('chen',34,11,40,14,[37])        # 陳老漢家 7 wide (thatch), dog hole at 40
put(40,14,'C')
rect(37,15,37,17,'.')               # steps down to shore road
bld('net',42,10,49,13,[45,46])       # 網寮, open front to yard
for x in range(41,50): put(x,9,'#') # back-yard fence (yard is north, rows 6-8)
put(49,9,'C')
bld('zheng',20,23,26,26,[23])       # 鄭家
rect(20,27,26,27,'.')               # front yard strip -> cross street
bld('zhou',32,23,36,25,[34])        # 周嫂家
bld('shrine',9,22,15,26,[12])       # 祠堂 on platform
rect(11,27,13,27,'.')               # steps
bld('wang',3,14,7,17,[5])           # 王婆家
rect(5,18,5,19,'.')
# piers
rect(49,18,60,19,'=')               # 石碼頭 (also '=')
put(61,18,'o')                      # 燈柱
rect(55,27,60,28,'=')               # 小棧橋
put(58,29,'o')                      # 舢板
# 牌樓
put(3,19,'o'); put(3,23,'o')
# trees (trunks)
for (x,y) in [(28,14)]: put(x,y,'T')   # banyan trunk
for (x,y) in [(10,8),(13,6),(2,11),(1,26),(6,31),(14,32),(24,31),(36,32),(2,30),(41,7),(33,6),(19,7)]: put(x,y,'T')
# rocks south beach
rect(57,31,59,33,'%'); rect(46,31,48,32,'%')
# NPC / object markers (filled later in table)
for (x,y,c) in [(25,14,'o'),(31,18,'o'),(18,16,'o'),(43,15,'o'),(45,15,'o'),(47,15,'o'),(44,16,'@'),
                (47,19,'@'),(22,28,'o'),(27,28,'@'),(37,26,'o'),(38,26,'o'),(50,21,'o'),(35,27,'@'),(6,19,'@'),(7,20,'o'),
                (24,19,'@'),(12,28,'o'),(14,28,'o'),(50,20,'o'),(55,30,'o'),(59,17,'o'),(30,14,'o')]:
    put(x,y,c)
for (x,y) in [(27,15),(60,20),(53,30),(1,22),(40,5)]: put(x,y,'!')
rect(16,31,22,32,'v'); rect(26,31,32,32,'v'); rect(8,30,13,31,'v')
put(0,20,'E');put(0,21,'E');put(0,22,'E')
put(50,25,'B')
if len(sys.argv)>1 and sys.argv[1]=='png':
    from PIL import Image
    col={'^':(90,110,70),'"':(120,150,80),'~':(60,90,120),',':(220,210,170),'.':(170,140,100),'=':(150,150,150),
         '#':(80,60,50),'+':(200,120,60),'%':(70,70,70),'T':(30,80,30),'o':(250,220,60),'@':(220,40,40),'!':(200,60,200),
         'C':(255,140,200),'v':(100,120,40),'E':(255,255,255),'B':(0,0,0)}
    im=Image.new('RGB',(W*8,H*8))
    px=im.load()
    for y in range(H):
        for x in range(W):
            c=col[g[y][x]]
            for dy in range(8):
                for dx in range(8): px[x*8+dx,y*8+dy]=c
    im.save('/tmp/gen3/map.png')
else:
    print('    '+''.join(str(x//10) for x in range(W)))
    print('    '+''.join(str(x%10) for x in range(W)))
    for y,row in enumerate(g): print(f'{y:2d}  '+''.join(row))
