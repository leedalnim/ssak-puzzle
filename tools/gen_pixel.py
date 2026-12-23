#!/usr/bin/env python3
"""도트 버전(/pixel) 그림을 전부 코드로 찍는다 — 가로 180px 원본 해상도, 확대는 브라우저가 한다.

    python3 tools/gen_pixel.py     # → pixel/assets/*.png, pixel/stages.json
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from gen_studio20 import build, replay_ok, item_spots

OUT = 'pixel/assets/'
os.makedirs(OUT, exist_ok=True)
random.seed(5)
W, H, TOP = 180, 450, 60      # 배경은 390 기준 화면 위로 60줄 더 그려 둔다(긴 폰에서 벽이 이어지게)
# 스프라이트 글자 → 색
C={'h':'#8a5238','H':'#5f3530','l':'#b67748','s':'#ffd9b0','S':'#eaa983','e':'#3a2230','w':'#fff8e6','W':'#d9c5b4','b':'#f59a80','g':'#6f9a5c','G':'#4a7050','L':'#93ba70','c':'#fff0d2','C':'#dfc09c','m':'#c4524c','o':'#f0a840','k':'#45404e','K':'#2f2a3a','d':'#605a68','p':'#e8958a','y':'#f5cb4e','n':'#dd7a74','t':'#b8783f','T':'#8a5430','u':'#e0a862','a':'#7fb0b0','A':'#54838c','r':'#d5785a','R':'#a44f4a','v':'#c9e3df','x':'#6a4632','X':'#c9955c'}
OL = '#3b2430'                # 외곽선(검정 대신 짙은 자주)
def hx(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) + (255,)
def spr(rows,mir=False,outline=True,extra=None,pal=None):
    C=pal or globals()["C"]
    if mir: rows=[r+r[::-1] for r in rows]
    w=max(map(len,rows));im=Image.new('RGBA',(w+2,len(rows)+2))
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch in C: im.putpixel((x+1,y+1),hx(C[ch]))
    for (x,y,ch) in extra or []: im.putpixel((x+1,y+1),hx(C[ch]) if ch else (0,0,0,0))
    if outline:
        a=im.copy();P=a.load()
        for y in range(im.height):
            for x in range(im.width):
                if not P[x,y][3] and any(0<=x+i<im.width and 0<=y+j<im.height and P[x+i,y+j][3] for i,j in((1,0),(-1,0),(0,1),(0,-1))): im.putpixel((x,y),hx(OL))
    return im

# ─────────────── 주인공: 정면·뒤·옆 × (서기·걷기2) ───────────────
# 기획 노션의 잠옷 캐릭터 시트를 밑그림으로, 7.5px 격자에 맞춰 다시 찍었다.
# 옷·머리·소품 색 묶음. q p P D = 옷(밝음→윤곽), a A = 머리끈, t T = 자루 손잡이, x = 가슴 무늬
SKIN = {'s':'#ffdcb4','S':'#eda57c','b':'#f59a86','m':'#c9604e','k':'#2b1c28','w':'#fdfaf2','W':'#cdc3bd','g':'#93898c'}
LOOKS = {
 'sage':  ({'h':'#7a4836','H':'#52302c','l':'#ad7452','q':'#e6f0cf','p':'#b3cf94','P':'#86ae6e','D':'#48704e','a':'#ffd866','A':'#e59a38','t':'#e3a75e','T':'#a86a3c','x':'#86ae6e'}, 'check'),
 'sky':   ({'h':'#5a4240','H':'#3c2b34','l':'#8a6a5e','q':'#e4f0f8','p':'#a9cbe6','P':'#7aa6d0','D':'#41648f','a':'#ff9f7a','A':'#d9614f','t':'#f3c65a','T':'#c48a35','x':'#7aa6d0'}, 'stripe'),
 'lilac': ({'h':'#8a4a34','H':'#5c2f2c','l':'#c27a4e','q':'#ece2f6','p':'#c6b0e2','P':'#a085c8','D':'#634b8c','a':'#a8dcc0','A':'#5fa58a','t':'#a8dcc0','T':'#5fa58a','x':'#ffd866'}, 'star'),
 'coral': ({'h':'#4c3c48','H':'#33283a','l':'#7c6470','q':'#fff0dc','p':'#f6c9a0','P':'#e58a62','D':'#a84c40','a':'#7fc0b8','A':'#437f86','t':'#7fc0b8','T':'#437f86','x':'#e0604e'}, 'dot'),
}
LOOK = os.environ.get('LOOK', 'sage')
GP = {**SKIN, **LOOKS[LOOK][0]}
def dress(rows):
    """머리끈 색을 나누고, 옷의 가장 밝은 면에 무늬를 넣는다."""
    kind, out = LOOKS[LOOK][1], []
    for y, r in enumerate(rows):
        r = list(r)
        for x, c in enumerate(r):
            if y < 6 and c in 'pP': r[x] = 'aA'['pP'.index(c)]
            elif y >= 19 and c == 'q':
                if kind == 'check' and (x//2 + y//2) % 2: r[x] = 'p'
                if kind == 'stripe' and y % 3 == 1: r[x] = 'p'
                if kind == 'dot' and y % 3 == 0 and (x + y) % 4 == 1: r[x] = 'x'
        out.append(''.join(r))
    return out
DOWN = ["......hhhh........",".....hllhhH.......",".....hhhhhH.......",".....HHHppP.......","......pppP........","......hhhhhhhh....","....hhhhhhhhhhh...","...hhhhhhhhhhhhh..","..hhhllhhhllhhhh..",
        "..hhlllhhlllhhlhh.",".hhhhhhHhhhhhhhhh.",".hhhHhhHhhhHhshhh.",".hhHhhHHhhHssssHh.",".hhHHhHHssssssssH.",".HHHHHsssssssssHH.",".ssHHsskksssskksH.",".sSsHsskksssskksH.",".sSsHsskksssskks..",
        "..ssssbbssmmssbb..","....sssssssssss...","......SSSSSSSS....","...pqqqppppqqpp...","..pqqDqqqqqqqpDp..","..pqqDqqqqqqqpDpp.","..pppDqqqqqqppDpp.","..pppDqqqqqqppDpp.","..ppPDqqqqqqppDpP.","..ssSDpqqqqpppDsS.",
        "...sSDDDDDDDDDD..."]
DLEG = [[".....qpppkqppP....",".....qpppkqppP....",".....pppPkpppP....",".....DDDDkDDDD....","....PPPPDkPPPPD...","....DDDDDkDDDDD..."],
        [".....qpppkqppP....",".....pppPkqppP....","....DDDDDkpppP....","....PPPPDkDDDD....","....DDDDDkPPPPD...","..........DDDDD..."],
        [".....qpppkqppP....",".....qpppkpppP....",".....pppPkDDDDD...",".....DDDDkPPPPD...","....PPPPDkDDDDD...","....DDDDD........."]]
_up = ["......hhhh",".....hllhh",".....hhhhh",".....HHhhh",".....ppppp","......PPPP","......hhHH","....hhhhhh","...hhhhhhh","..hhhhhhhh","..hhhhhhhh",".hllhhhhhh",".hhhhllhhh","shhhhhhhhh","sSHhhhhhhh","sSHhhhhhhh",".SHHhhhhhh","..HHHHhhhh","...HHHHHHH","......SSSS",
       "....PPPPPP","..pqqqqqqq",".pqqDqqqqq",".pqqDqqqqq",".ppqDqqqqq",".pppDqqqqq",".ppPDqqqqq",".sSPDpqqqq","...sDDDDDD"]
UP = [r + r[::-1] for r in _up]
ULEG = [["....qqppPkkPppqq....","....qqppPkkPppqq....","....ppppPkkPpppp....","....DDDDDkkDDDDD....","...PPPPPDkkDPPPPP...","...DDDDDDkkDDDDDD..."],
        ["....qqppPkkPppqq....","....ppppPkkPppqq....","...DDDDDDkkPpppp....","...PPPPPDkkDDDDD....","...DDDDDDkkDPPPPP...","...........DDDDDD..."],
        ["....qqppPkkPppqq....","....qqppPkkPpppp....","....ppppPkkDDDDDD...","....DDDDDkkDPPPPP...","...PPPPPDkkDDDDDD...","...DDDDDD..........."]]
SIDE = ["..hhhh..............",".hllhhH.............","hhhhhHpP............","hhhHHppP.hhhhhh.....",".HHHppP.hhhhhhhhh...","..HpP..hhhhhhhhhhh..","......hhllhhhllhhh..",".....hhlllhhlllhhhh.","....hhhhhhhhhhhhhhH.","....hhhhhHhhhHhhssH.",
        "...hhHhhhHhhHHssssH.","...hHHhhHHhHHsssssH.","...HHHhHHssHHssskks.","...HHHHHHssSHssskks.","....HHHHHsSHsssskks.",".....HHHHHHHsssbbss.","......HHHHHsssssbmm.",".........sssssssss..","..........SSSSS.....",".....pqqqqqppp......",
        "....pqqDqqqqppP.....","....pqqDqqqqqpP.....","....pqqDqqqqppP.....","....ppqqDDDqqpP.....","....pppqqqpDDDsss...",".....pppppppppssS...",".....DDDDDDDDDD....."]
SLEG = [[".....qqpppppPP......",".....qpppppPPP......",".....ppppppPPP......",".....DDDDDDDDD......",".....PPPPPPPPPP.....",".....DDDDDDDDDD....."],
        [".....qqpppqppPP.....","....qqpppPDqppPP....","...qpppP...DpppPP...","...DDDDD....DDDDD...","...PPPPPP...PPPPPP..","...DDDDDD...DDDDDD.."],
        [".....qqpppppPP......","......qppppPPP......",".....DDDDDpppP......",".....PPPPPDDDDD.....","......DDD.PPPPPP....","..........DDDDDD...."]]
PAD = ["..wwwwwwwwwwww..",".wwwWwwwwWwwwww.","wwWwwwwWwwwwWwWw","WWWWgWWWWWgWWWWW"]
FW, FH, AX, AY = 50, 46, 23, 43
def pole(im, x0, y0, x1, y1):
    """은색 자루 + 색 손잡이(위쪽 5칸)."""
    n = max(abs(x1-x0), abs(y1-y0)); L = [(round(x0+(x1-x0)*k/n), round(y0+(y1-y0)*k/n)) for k in range(n+1)]; q = im.load()
    for x, y in L:
        for i in (-1, 2): q[x+i, y] = hx(OL)
    for k, (x, y) in enumerate(L): a, b = ('t', 'T') if k < 5 else ('W', 'g'); q[x, y] = hx(GP[a]); q[x+1, y] = hx(GP[b])
    q[L[0][0], L[0][1]-1] = q[L[0][0]+1, L[0][1]-1] = hx(OL)
def girl(dr, f):
    im = Image.new('RGBA', (FW, FH)); pad = spr(PAD, pal=GP); py = AY - 5
    rows = {'down': DOWN, 'up': UP, 'side': SIDE}[dr] + {'down': DLEG, 'up': ULEG, 'side': SLEG}[dr][f]
    rows = dress(rows); star = [(9,24),(8,25),(9,25),(10,25),(9,26)] if LOOKS[LOOK][1] == 'star' and dr == 'down' else []
    b = spr(rows, pal=GP, extra=[(x, y, 'x') for x, y in star]); ox, top = AX - b.width//2, AY - b.height + 1; hand = lambda x, y: im.alpha_composite(spr(["sss", "ssS"], pal=GP), (x, y))
    if dr == 'up':                                     # 걸레가 몸 앞(=화면 뒤쪽)이라 먼저 그린다
        px = ox + (13, 16, 9)[f]; im.alpha_composite(pad, (px, py)); pole(im, ox+21, top+22, px+9, py); im.alpha_composite(b, (ox, top)); return im
    if dr == 'down':
        im.alpha_composite(b, (ox, top)); px = ox + (9, 13, 2)[f]; im.alpha_composite(pad, (px, py)); pole(im, ox+20, top+16, px+8, py); hand(ox+15, top+26); return im
    im.alpha_composite(b, (ox, top)); px = ox + (14, 17, 12)[f]; im.alpha_composite(pad, (min(FW-18, px), py)); pole(im, ox+21, top+18, min(FW-18, px)+7, py); hand(ox+16, top+24); return im
sheet = Image.new('RGBA', (FW*3, FH*3))
for r, dr in enumerate(('down', 'up', 'side')):
    for f in range(3): sheet.alpha_composite(girl(dr, f), (f*FW, r*FH))
sheet.save(OUT + 'girl.png')

# ─────────────── 고양이 · 물건 ───────────────
cat=["..k......",".kkk.....",".kpkk....",".kppkkkkk",".kkkkkkkw","kkkkkkkkw","kkkyykkww","kkkykkkww","kkkykkwww","kkkkkwwwn",".kkkwwwww","..kkwwwww","...kkwwww","..kkkkwww",".kkkkkwww",".kkkkkkww",".kkkkkkkw",".kkkkkkkk",".kkwwwkkk","..kwwwkkk"]
cx=[(4,6,'w'),(13,6,'w'),(4,7,'K'),(13,7,'K'),(4,8,'K'),(13,8,'K'),(3,7,'y'),(14,7,'y'),(3,8,'y'),(14,8,'y'),(6,10,'e'),(11,10,'e'),(7,11,'e'),(10,11,'e'),(8,10,'e'),(9,10,'e')]
for y in range(13,18): cx+=[(1,y,'K')]
cat_b=spr(cat,True,extra=cx)
cat_s=Image.new('RGBA',(28,24));tl=spr(["...ww","...kk","...kk","..kkk","kkkk.","kkk.."]);cat_s.alpha_composite(tl,(16,12));cat_s.alpha_composite(cat_b,(0,1))
blink = Image.new('RGBA', (28, 24)); blink.alpha_composite(tl, (16, 12))
_bx = [e for e in cx if e[1] >= 10] + [(x, y, 'k') for x in (3,4,13,14) for y in (6,8)] + [(x, 7, 'e') for x in (3,4,13,14)]
blink.alpha_composite(spr(cat, True, extra=_bx), (0, 1))
o = Image.new('RGBA', (56, 24)); o.alpha_composite(cat_s, (0, 0)); o.alpha_composite(blink, (28, 0)); o.save(OUT + 'cat.png')
mug=spr(["..cc....","ccccccc.","CCCCCCC.","ggggggLL","gLggggG.G"[:8],"gLggggGG","gLggggG.",".ggggG..",".CCCCC.."])
shoe=spr(["..xx..........","..xxww........","..wwwoww......","..wwwwowwww...","..wwwwwwwwww..","..uxxuuuuuuu..".replace("x","u"),"......xx......","......xxww....","......wwwoww..","......wwwwowww","......wwwwwwww","......uuuuuuuu"])
bask=spr(["...tttt...","..t....t..",".t......t.","uuuuuuuuuu","XtXtXtXtXt","tXtXtXtXtX",".XtXtXtXt.",".tXtXtXtX.","..TTTTTT.."])
books=spr([".rrrrrrrrrrr.","rrrrrrrrrrrrR","RcccccccccccR","ggggggggggggG","GcccccccccccG",".aaaaaaaaaaaA",".AccccccccccA","ooooooooooot.","tcccccccccct.","tttttttttttt."])
laun=spr(["....gggLg.....","..cgLggggaa...",".ccccgggaaaaa.","uuuuuuuuuuuuuu","XtXtXtXtXtXtXt","tXtXtXtXtXtXtX","XtXtXtXtXtXtXt",".XtXtXtXtXtXt.",".tXtXtXtXtXtX.",".XtXtXtXtXtXt.","..TTTTTTTTTT.."])
plant=spr(["......gg......","..gg.gLLg.gg..",".gLLggLgggLLg.",".gLgggLggLLgg.","..ggLgGgGLgg..","gg.ggLGGggg.gg","gLLggGGGgggLLg",".gggLgGGgLggg.","...gg.GG.gg...","..uuuuuuuuuu..","..cccccccccC..","...ccccccCC...","...ccccccCC...","....ccccCC...."])
def strip(ims, w, h, name):
    o = Image.new('RGBA', (w*len(ims), h))
    for i, s in enumerate(ims): o.alpha_composite(s, (i*w + (w-s.width)//2, h-s.height))
    o.save(OUT + name)
strip([books, laun, plant], 24, 24, 'obs.png'); strip([mug, shoe, bask], 18, 16, 'items.png')
# 아직 못 주운 물건은 회색 — iOS 사파리는 canvas filter 를 지원하지 않아 그림으로 넣어 둔다
def gray(s):
    t = s.copy(); q = t.load()
    for y in range(t.height):
        for x in range(t.width):
            if q[x, y][3]: v = sum(q[x, y][:3])/3*.5 + 96; q[x, y] = (int(v*1.03), int(v*.95), int(v*.86), 255)
    return t
strip([gray(mug), gray(shoe), gray(bask)], 18, 16, 'items_off.png')

# ─────────────── 자취방 배경 ───────────────
base = Image.new('RGBA', (W, H)); im = Image.new('RGBA', (W, 390), hx('#f0d6a8')); d = ImageDraw.Draw(im)
def R(x,y,w,h,c): d.rectangle([x,y,x+w-1,y+h-1], fill=hx(c) if c[0]=='#' else hx(C[c]))
def B(x,y,w,h,c,hi=None,lo=None):
    R(x,y,w,h,OL); R(x+1,y+1,w-2,h-2,c)
    if hi: R(x+1,y+1,w-2,1,hi)
    if lo: R(x+1,y+h-2,w-2,1,lo)
# wall: striped paper + wainscot
R(0,0,W,132,'#f6e2ba')
for x in range(4,W,12):R(x,0,4,132,'#f1d8aa')
for y in range(38,120,18):
    for x in range(6+(y//18%2)*12,W,24):R(x,y,1,1,'#dcae84');R(x-1,y+1,3,1,'#dcae84');R(x,y+2,1,1,'#dcae84')
R(0,122,W,10,'#fff2d6');R(0,122,W,1,'#d9b184');R(0,131,W,1,'#9c6844')
# plank floor
R(0,132,W,390,'#d99f65')
for r,y in enumerate(range(132,390,10)):
    R(0,y,W,1,'#e8b478');R(0,y+9,W,1,'#bd8050')
    for x in range((r*37)%52,W,52):R(x,y,1,10,'#bd8050')
    for _ in range(4):x=random.randrange(W-10);R(x,y+3+random.randrange(4),random.randrange(3,9),1,'#cc915a')
for y in range(132,137):R(0,y,W,1,['#a86f48','#b87c50','#c78a58','#cf945e','#d59a62'][y-132])
# sunlight
for y in range(136,166):
    for x in range(W):
        if 74-(y-136)//3<x<112-(y-136)//4 and x!=93-(y-136)//3:
            q=im.getpixel((x,y));im.putpixel((x,y),(min(255,q[0]+22),min(255,q[1]+24),min(255,q[2]+14),255))
# window
B(67,40,48,54,'#fff6e0');R(71,44,40,46,'#a9d8dc');R(71,44,40,12,'#c8ebe6')
for x,y,w in((75,50,9),(77,48,5),(95,57,11),(98,55,6)):R(x,y,w,2,'#fffdf0')
for i,x in enumerate(range(71,111)):
    t=[0,1,2,3,3,4,4,4,3,3,2,2,1,1,2,3,4,5,6,6,7,7,6,6,5,4,3,3,2,2,3,3,4,4,3,3,2,2,1,1][i];R(x,78-t,1,12+t,'#8dbb72')
    if i%3:R(x,84-(i%5),1,6+i%5,'#639659')
R(90,44,2,46,'#fff6e0');R(71,66,40,2,'#fff6e0');R(71,44,40,1,'#6f98a0')
B(63,94,56,5,'#d99a5e','#f0ba7c')
R(58,36,66,2,'#8a5430');R(56,35,3,4,'#f0a840');R(123,35,3,4,'#f0a840')
for sx,f in((60,1),(107,-1)):
    for i in range(14):
        c=['#fffaf0','#f5e4cc','#e2c6aa','#fff4e0'][i%4];h=58-(i if f>0 else 13-i)//2*1
        R(sx+i,38,1,h,c)
    R(sx,72,14,2,'#f0a840')
# shelf
B(130,58,42,5,'#d99a5e','#f0ba7c');x=133
for w,h,c in((4,12,'r'),(3,15,'g'),(5,11,'o'),(4,14,'a')):B(x,58-h,w+1,h+1,c);x+=w+1
sm=spr(["..g..g.",".gLggL.","gLgLggg",".ggGgg.","..GGg..",".uuuuu.",".ccccC.","..ccC.."]);im.alpha_composite(sm,(157,48))
# picture
B(14,52,24,20,'#d99a5e');R(17,55,18,14,'#fff2d6');im.alpha_composite(spr(["k...k","kkkkk","kykyk",".kwk."],outline=False),(22,58))
# bed
B(4,92,54,26,'#c98650','#eab277','#9a5c3a');R(10,97,42,2,'#b0703f')
B(4,112,54,52,'#fff3dc');B(12,110,18,12,'#ffffff',None,'W');B(31,110,19,12,'#ffffff',None,'W');B(20,114,20,9,'g','L','G')
for y in range(126,160):
    for x in range(5,57):
        a,b=(x-5)//5%2,(y-126)//5%2;im.putpixel((x,y),hx('#fff0d2' if a==0==b else ('#7da868' if a and b else '#b5cf94')))
R(5,124,52,3,'#fffaf0');R(5,127,52,1,'#8a9a6a');B(4,158,54,8,'#c98650','#eab277','#9a5c3a')
# nightstand + lamp
B(60,112,17,22,'#d99a5e','#f0ba7c','#a86a40');B(63,118,11,7,'#eab277');R(68,121,2,1,'#8a5430')
im.alpha_composite(spr(["...yyyy...","..yccccy..",".yccccccy.",".yccccccy.","yyyyyyyyyy","....gg....","...gLgG...","...ggGG...","....GG...."]),(62,101))
# desk
B(122,108,54,8,'#d99a5e','#f0ba7c','#a86a40')
for x in(125,169):B(x,115,5,28,'#b8783f')
B(152,115,18,17,'#c98650','#eab277');R(160,122,3,1,'#5f3530')
B(134,94,24,15,'#605a68');R(136,96,20,10,'#bfe0dc');R(138,98,9,1,'#ffffff');R(138,100,13,1,'#7fb0b0');R(138,102,6,1,'#7fb0b0');B(132,107,28,3,'#8a8494')
im.alpha_composite(spr(["r.g.y","r.g.y","aaaaa","aaaaA",".aaA."]),(163,99))
im.alpha_composite(mug,(122,98)) if False else None
B(131,122,19,14,'g','L','G');B(129,133,23,7,'g','L','G');R(133,140,2,8,OL);R(146,140,2,8,OL)
X0,Y0,T=17,176,29
R(X0-5,Y0+4,T*5+12,T*5+9,'#a86f48')
B(X0-6,Y0-6,T*5+12,T*5+12,'#c98650','#f0ba7c','#8f5636');R(X0-6,Y0+T*5+5,T*5+12,4,OL);R(X0-5,Y0+T*5+5,T*5+10,3,'#9a5c3a');R(X0-1,Y0-1,T*5+2,T*5+2,'#7a4632')

for y in range(TOP): base.paste(im.crop((0, 0, W, 1)), (0, y))
base.paste(im, (0, TOP)); base.save(OUT + 'bg.png')

# ─────────────── 타일 6단계(0=완료 … 5) ───────────────
im = Image.new('RGBA', (T*6, T)); d = ImageDraw.Draw(im)
BL = [None, (['#e3be8c'], [9]), (['#c99a6a','#b5824f'], [10.5, 6.6]), (['#c08e60','#a87048','#8d5a40'], [11.2, 7.6, 3.6]), (['#84533c','#663e34','#4d2e30'], [12.5, 9.4, 5]), (['#6d4236','#472a30','#33202a'], [13.3, 11, 7])]
for lv in range(6):
    x = lv*T; R(x,0,T-1,T-1,'#f6dcae'); R(x,0,T-1,1,'#fff2d0'); R(x,0,1,T-1,'#fff2d0'); R(x,T-3,T-1,2,'#dcb080'); R(x+T-2,1,1,T-2,'#e6c090'); R(x+T-1,0,1,T,'#7a4632'); R(x,T-1,T,1,'#7a4632')
    for q in ((x,0),(x+T-2,0),(x,T-2),(x+T-2,T-2)): im.putpixel(q, hx('#7a4632'))
    if not lv:                                         # 다 닦인 칸 — 비스듬한 광택
        for k in range(12): R(x+3, 3+k, 12-k, 1, '#fff3d4')
        for k in range(8): R(x+19-k, 4+k, 2, 1, '#fff3d4')
        continue
    rnd = random.Random(lv*5+1)
    for c, r in zip(*BL[lv]):
        ph = [rnd.uniform(-1.5, 1.5) for _ in range(12)]
        for j in range(2, T-3):
            for i in range(2, T-3):
                u, v = i-13.5, j-13; a = (math.atan2(v, u)/math.tau*12) % 12; k = int(a); s = math.hypot(u, v) - r - ph[k]*(1-a+k) - ph[(k+1) % 12]*(a-k)
                if s < 0 or (s < 1.6 and (i+j) % 2 == 0): im.putpixel((x+i, j), hx(c))
    for _ in range((lv-1)*3): R(x+rnd.randrange(5, 23), rnd.randrange(5, 22), 1 + rnd.randrange(2), 1, rnd.choice(['#6d4236', '#d9ae7c']) if lv < 5 else '#6d4236')
im.save(OUT + 'tiles.png')

# ─────────────── UI ───────────────
def pill(w, h):
    global im, d
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); B(1,0,w-2,h,'#fff2d0'); R(0,1,1,h-2,OL); R(w-1,1,1,h-2,OL); R(1,1,w-2,h-2,'#fff2d0'); R(2,1,w-4,1,'#fffdf0'); R(1,h-3,w-2,2,'#e0a862')
def ic(rows): return spr(rows, outline=False)
pill(54,19); im.alpha_composite(spr([".www.","wwxww","wwxxw","wwwww",".www."]), (6,5)); im.save(OUT+'hud_time.png')
pill(42,19); B(5,4,10,10,'#e0a862','#fff2d0'); im.save(OUT+'hud_tiles.png')
pill(19,19); R(6,5,2,8,'#6a3f30'); R(11,5,2,8,'#6a3f30'); im.save(OUT+'btn_pause.png')
im = Image.new('RGBA',(19,19)); d = ImageDraw.Draw(im); B(0,0,19,19,'#f3d9a8','#fff2d0','#c9955c'); im.save(OUT+'slot.png')
for nm, w, rows in (('btn_help', 28, [".xxxx.","xx..xx","....xx","...xx.","..xx..","......","..xx..","..xx.."]), ('btn_undo', 56, ["...x........","..xx........",".xxxxxxxx...","xxxxxxxxxx..",".xxxxxxxxxx.","..xx.....xx.","...x.....xx.","........xxx.",".....xxxxx..",".....xxxx..."]), ('btn_redo', 28, ["...xxx.x",".xxxxxxx","xx..xxxx","xx....xx"[:8],"xx......","xx....xx",".xxxxxx.","..xxxx.."])):
    pill(w,26); q = ic(rows); im.alpha_composite(q, ((w-q.width)//2, (24-q.height)//2)); im.save(OUT+nm+'.png')
im = Image.new('RGBA',(24,24)); d = ImageDraw.Draw(im); B(0,0,24,24,'#c98650','#f0ba7c','#8f5636'); B(3,3,18,18,'#fff2d0','#fffdf0','#e0c090')
for q in ((0,0),(23,0),(0,23),(23,23)): im.putpixel(q, (0,0,0,0))
im.save(OUT+'frame.png')                               # 팝업 9-slice
D={'0':["111","101","101","101","111"],'1':["010","110","010","010","111"],'2':["111","001","111","100","111"],'3':["111","001","111","001","111"],'4':["101","101","111","001","001"],'5':["111","100","111","001","111"],'8':["111","101","111","101","111"],':':["0","1","0","1","0"]}
D.update({'6':["111","100","111","101","111"],'7':["111","001","001","010","010"],'9':["111","101","111","001","111"]})
im = Image.new('RGBA',(66,10)); d = ImageDraw.Draw(im)
for i, ch in enumerate('0123456789:'):
    for j, r in enumerate(D[ch]):
        for k, b in enumerate(r):
            if b == '1': R(i*6+k*2+(2 if ch == ':' else 0), j*2, 2, 2, '#6a3f30')
im.save(OUT+'digits.png')

# ─────────────── 스테이지 3판(정답 경로로 만들어 반드시 풀린다) ───────────────
stages = []
for i, (dur, obs, seed, cap, items) in enumerate(((2, [(2,2,'plant')], 21, 36, [0]), (3, [(1,1,'books'),(3,3,'laundry')], 34, 44, [1,2]), (5, [(2,0,'books'),(1,3,'laundry'),(4,2,'plant')], 58, 58, [0,1])), 1):
    ob = [{'x':x,'y':y,'type':t} for x, y, t in obs]; ban = {(x, y) for x, y, _ in obs}
    for k in range(4000):                              # 가장 진한 얼룩이 실제로 나오면서 너무 길지 않은 판
        g, path = build(5, ob, dur, seed+k); v = [g[y][x] for y in range(5) for x in range(5) if (x, y) not in ban]
        if max(v) == dur and len(path) <= cap and sum(q > 1 for q in v) >= 7 + i: break
    ok, msg = replay_ok(g, ob, {'x':0,'y':0}, path); assert ok, msg
    it = [{**s, 'k': kk} for s, kk in zip(item_spots(5, ob, path, i, len(items)), items)]
    stages.append({'id': i, 'grid': g, 'start': {'x':0,'y':0}, 'obstacles': ob, 'items': it, 'time': 120, 'solution': path}); print(i, '판: 최대', max(v), '·', len(path)-1, '수')
json.dump(stages, open('pixel/stages.json', 'w'))
