#!/usr/bin/env python3
"""도트 버전(/pixel) 그림을 전부 코드로 찍는다 — 가로 180px 원본 해상도, 확대는 브라우저가 한다.

    python3 tools/gen_pixel.py     # → pixel/assets/*.png
"""
import math, os, random
from PIL import Image, ImageDraw

OUT = 'pixel/assets/'
os.makedirs(OUT, exist_ok=True)
random.seed(5)
W, H, TOP = 180, 500, 110     # 배경은 390 기준 화면 위로 110줄 더 그려 둔다(긴 폰에서 벽이 이어지게)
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
        "...hhHhhhHhhHHssssH.","...hHHhhHHhHHsssssH.","...HHHhHHssHHssskks.","...HHHHHHssSHssskks.","....HHHHHsSHsssskks.",".....HHHHHHHsssbbss.","......HHHHHsssssbsm.",".........sssssssss..","..........SSSSS.....",".....pqqqqqppp......",
        ".....pqqDqqqpP......","....pqqqDqqqqpP.....","....pqqqDqqqqpP.....","....ppqqDDDqqpP.....","....pppqqqpDDDsss...",".....pppppppppssS...",".....DDDDDDDDDD....."]
SLEG = [[".....qqpppppPP......",".....qpppppPPP......",".....ppppppPPP......",".....DDDDDDDDD......",".....PPPPPPPPPP.....",".....DDDDDDDDDD....."],
        [".....qqpppqppPP.....","....qqpppPDqppPP....","...qpppP...DpppPP...","...DDDDD....DDDDD...","...PPPPPP...PPPPPP..","...DDDDDD...DDDDDD.."],
        [".....qqpppppPP......","......qppppPPP......",".....DDDDDpppP......",".....PPPPPDDDDD.....","......DDD.PPPPPP....","..........DDDDDD...."]]
# ─────────────── 고양이 · 물건 ───────────────
# ─────────────── 고양이 · 고양이 마법사 ───────────────
# 턱시도 고양이: 납작하고 동글한 식빵 몸, 까만 얼굴에 콕 찍은 노란 눈, 코 밑에서 볼로 퍼졌다 가슴으로 모이는 하얀 두건 무늬. 감정은 눈 모양과 머리 위 기호로 말한다
CATP = {'k':'#454050','h':'#5f586a','y':'#ffd457','p':'#eba49c','w':'#fff9ec','e':'#2b1c28','n':'#e88a84','b':'#f4a9a6','r':'#ee7f86','R':'#e0566a','t':'#8cc4e0','T':'#6fa3bb'}
CAT = ["..kk...",".kkkk..",".kpkkhh","kkkkkkk","kkkkkkk","kkkkkkk","kkkkkkk","kkkkkkk","kkkkkkw","kkkkwww",".wwwwww","..wwwww",".kkwwww","kkkkwww","kkkkkkw","kkkkkkk","kkkwwwk"]   # 왼쪽 절반(폭 14)
CAT_TAIL = [[".kk","kkk","kkk","kk."], ["kk.","kkk",".kk","kk."]]
CW, CH, CX, CY = 30, 28, 5, 10                          # 한 칸 크기와 몸이 놓이는 자리(위 10줄은 기호 자리)
DOT = [(3,6),(3,7)]; LINE = [(2,7),(3,7)]; BLUSH = [(1,9,'b'),(2,9,'b')]
def both(ps, c='y'): return [(q, y, c) for x, y in ps for q in (x, 13-x)]
def twin(ps): return [(q, y, c) for x, y, c in ps for q in (x, 13-x)]
MOODS = {  # 이름: (얼굴에 찍는 점, 머리 위 기호, 기호 자리)
 'basic': (both(DOT), None, None), 'blink': (both(LINE), None, None),
 'happy': (both([(2,6),(3,7),(2,8)]) + twin(BLUSH), None, None),
 'love': (both(DOT) + twin(BLUSH), [".rr.rr.","rrrrrrr","rrrrrrr",".rrrrr.","..rrr..","...r..."], (13, 2)),
 'shock': (both(LINE), ["T.T.T","T.T.T","T.T.T","..T.T","....T"], (22, 6)),
 'cry': (both([(2,6),(3,6)]) + twin([(x, y, 't') for x in (2, 3) for y in range(7, 12)]), None, None),
 'angry': (both([(2,6),(3,7)]), [".R.R.","RR.RR",".....","RR.RR",".R.R."], (22, 7)),
 'sing': (both(LINE) + twin(BLUSH), [".eeee",".e..e",".e..e","ee.ee","ee.ee"], (16, 3))}
# 줄무늬 고양이들: 몸 모양은 같아서(모자·안경이 그대로 맞는다) 무늬와 색만 다르다. s 줄무늬, c 목줄, i 눈동자 색
TABBY = ["..kk...",".kkkk..",".kpksks","kkkksks","kkkkkks","kkkkkkk","skkkkkk","kkkkkkk","sskkkww","kkkkwww",".kkkkkk","..ccccc",".kkkwww","skkkkww","sskkkkk","kkkkkkk","kkkwwwk"]
OCHRE = ["..ss...",".skks..",".kpkssk","kkkskks","kkskkks","kkkkkkk","ssskkkk","kkkkkkk","sskkkww","kkkkwww",".kkkkkk","..ccccc",".skkwww","kskkkww","sskkkkk","ksskkkk","kkkwwwk"]   # 이마 M자, 옆구리 겹줄
PLAIN = [r.replace('s', 'k') for r in TABBY]
CAL_L = ["..oo...",".oooo..",".opooow","ooooook","ooooook","oooookk","oooookk","koookkk","kkkkkww","kkkkwww",".kkkkkk","..ccccc",".kkkwww","kkkkkww","ookkkkk","oookkkk","kkkwwwk"]      # 삼색이 왼쪽: 주황
CAL_R = ["..bb...",".bbbb..",".bpbbbk","bbbbbkk","bbbbkkk","kbbkkkk","kkkkkkk","kkkkkkk","kkkkkww","kkkkwww",".kkkkkk","..ccccc",".bbkwww","bbbkkww","bbbkkkk","kbbkkkk","kkkwwwk"]      # 오른쪽: 까망(눈은 피한다)
CALICO = [a + b[::-1] for a, b in zip(CAL_L, CAL_R)]
EYE = [(3,6,'i'),(4,6,'i'),(3,7,'i'),(4,7,'e'),(9,6,'i'),(10,6,'i'),(9,7,'i'),(10,7,'e')]
FURS = {  # 이름: (몸 그림, 색)
 'cream': (TABBY, {'k':'#f6d6b2','s':'#e2aa78','w':'#fffaf0','p':'#f5aca2','i':'#4f8f6e','c':'#5fa868','y':'#5a3a30'}),
 'mack': (TABBY, {'k':'#b28a56','s':'#64462f','w':'#ecd0a2','p':'#d8958a','i':'#d2d85c','c':'#4a7cc0','y':'#2b1c28'}),
 'ochre': (OCHRE, {'k':'#9a6a30','s':'#4c311d','w':'#e4bd7e','p':'#cf8574','i':'#f0c84a','c':'#d0524a','y':'#24161c'}),
 'calico': (CALICO, {'k':'#fffaf0','s':'#5a4c58','o':'#f2a558','b':'#5a4c58','w':'#ffffff','p':'#f5aca2','i':'#6fa04c','c':'#e0566a','y':'#3a2832'}),
 'gray': (PLAIN, {'k':'#8c9cb4','s':'#6c7c96','w':'#e6edf5','p':'#eea6ae','i':'#f4c84e','c':'#f0b84c','y':'#2c2634'})}
def draw_cat(mood='basic', tail=0, fur=None):
    face, sym, at = MOODS[mood]; o = Image.new('RGBA', (CW, CH)); body, pal = FURS[fur] if fur else (CAT, {}); pal = {**CATP, **pal}; tl = CAT_TAIL[tail]
    if fur:
        tl = [r.replace('k', 's') if j % 2 == 0 else r for j, r in enumerate(tl)]
        if (3,6,'y') in face and (3,7,'y') in face: face = EYE + [q for q in face if q[2] != 'y']       # 뜬 눈은 색 눈동자 + 까만 동공
    o.alpha_composite(spr(tl, pal=pal), (CX+13, CY+12)); o.alpha_composite(spr(body, body is not CALICO, extra=[(6,8,'n'),(7,8,'n')] + face, pal=pal), (CX-1, CY-1)); q = o.load()
    for y in (7, 9):
        for x in (-2, 15): q[CX+x, CY+y] = hx(OL)                     # 수염
    if mood == 'shock':                                              # 이마에 드리운 그늘
        for y in range(CY, CY+6):
            for x in range(CX, CX+14):
                if q[x, y][3] and q[x, y] != hx(OL): q[x, y] = tuple(round(a*.45 + b*.55) for a, b in zip(q[x, y][:3], (150, 190, 215))) + (255,)
    if sym: o.alpha_composite(spr(sym, outline=False, pal=CATP), (at[0]-1, at[1]-1))
    return o
def cat_sheet(name, fur=None):                          # 가로: 감정, 세로: 꼬리 두 장
    o = Image.new('RGBA', (CW*len(MOODS), CH*2))
    for k, m in enumerate(MOODS): [o.alpha_composite(draw_cat(m, t, fur), (k*CW, t*CH)) for t in (0, 1)]
    o.save(OUT + name)
cat_sheet('cat.png'); [cat_sheet(f'acc_fur_{k}.png', k) for k in FURS]
def wizard():
    """모자는 귀 사이로 눌러 쓰고, 망토를 두른다."""
    P = {**CATP, 'v':'#8a6ac0','V':'#614a94','l':'#ab8edb','g':'#ffd866','G':'#d9953a','s':'#fff6cc'}
    o = Image.new('RGBA', (34, 28)); ox = 1; o.alpha_composite(draw_cat(), (ox, 0)); x0 = ox + CX
    o.alpha_composite(spr(["..vvvvv",".vvlvv.","vvlvv..","vvvvV..","vvvV...","VVV...."], True, pal=P), (x0-1, CY+10)); o.alpha_composite(spr([".gg.","gssg",".GG."], pal=P), (x0+4, CY+10))
    hat = spr(["..........vvv...","........vvvvVV..",".......vlvv..V..","......vlvvv.....",".....vlvvgvv....",".....vlvgsgv....","....vlvvvgvvV...","...vlvvvvvvvVV..","...GggggggggGG..",".vlvvvvvvvvvvvV.","VVVVVVVVVVVVVVVV"], pal=P)
    o.alpha_composite(hat, (x0-2, CY-8)); ear = spr(["..kk",".kkkk",".kpkk"], pal=P)     # 귀는 챙 앞으로 쏙 나온다
    o.alpha_composite(ear, (x0-2, CY-1)); o.alpha_composite(ear.transpose(Image.FLIP_LEFT_RIGHT), (x0+10, CY-1)); q = o.load()
    for x, y, r in ((28, 7, 1), (3, 4, 1), (31, 15, 0)):
        for a in range(-r, r+1): 
            if 0 <= x+a < 34: q[x+a, y] = hx('#fff3b8'); q[x, y+a] = hx('#fff3b8')
    return o
WIZ = wizard(); WIZ.save(OUT + 'wizard.png')

# ─────────────── 공용 그리기 ───────────────
base = Image.new('RGBA', (W, H)); im = Image.new('RGBA', (W, 390), hx('#f0d6a8')); d = ImageDraw.Draw(im)
def R(x,y,w,h,c): d.rectangle([x,y,x+w-1,y+h-1], fill=hx(c) if c[0]=='#' else hx(C[c]))
def B(x,y,w,h,c,hi=None,lo=None):
    R(x,y,w,h,OL); R(x+1,y+1,w-2,h-2,c)
    if hi: R(x+1,y+1,w-2,1,hi)
    if lo: R(x+1,y+h-2,w-2,1,lo)

# ─────────────── 헤어 × 옷을 따로 찍어 게임에서 겹친다(상점에서 갈아입기) ───────────────
SKIN = {'s':'#ffdcb4','S':'#eda57c','b':'#f59a86','m':'#c9604e','k':'#2b1c28','w':'#fdfaf2','W':'#cdc3bd','g':'#93898c','t':'#e3a75e','T':'#a86a3c'}
def ramp(q, p, P, D): return {'q':q, 'p':p, 'P':P, 'D':D}
GREEN = ramp('#e6f0cf','#b3cf94','#86ae6e','#48704e'); SKY = ramp('#e4f0f8','#a9cbe6','#7aa6d0','#41648f'); LILAC = ramp('#ece2f6','#c6b0e2','#a085c8','#634b8c')
CORAL = ramp('#fff0dc','#f6c9a0','#e58a62','#a84c40'); CREAM = ramp('#fffaf0','#f4e4c8','#d8bf9c','#8d6a54'); DENIM = ramp('#7f9fc8','#6686b4','#4d6b9c','#304468')
JADE = ramp('#58ae7c','#409468','#2f7a56','#1f5040'); COAL = ramp('#5e5a6c','#4b4758','#3b3746','#262331'); WHITE = {'P':'#f4eee6','D':'#a89a98'}
BERRY = ramp('#ffb8b0','#f07a74','#cc4a54','#8c2c3c'); SAIL = ramp('#ffffff','#f6f4f8','#d4d4e2','#8a8aa4'); NAVY = ramp('#7088c0','#4c649c','#384c80','#26345c')
# (소매, 몸통, 바지, 신발, 무늬)
OUTFITS = [('check',(GREEN,GREEN,GREEN,GREEN,'check')), ('stripe',(SKY,SKY,SKY,SKY,'stripe')), ('star',(LILAC,LILAC,LILAC,LILAC,'star')), ('dot',(CORAL,CORAL,CORAL,CORAL,'dot')),
           ('overall',(CREAM,DENIM,DENIM,WHITE,'bib')), ('uniform',(JADE,JADE,COAL,WHITE,'uniform')),
           ('seed',(BERRY,BERRY,BERRY,WHITE,'seed')), ('sailor',(SAIL,SAIL,NAVY,WHITE,'sailor'))]
BROWN = {'h':'#7a4836','H':'#52302c','l':'#ad7452'}
HAIRS = [('bun',{**BROWN,'a':'#ffd866','A':'#e59a38'}), ('bob',{'h':'#4f4048','H':'#352a36','l':'#80686c'}), ('twin',{'h':'#c4703c','H':'#8a4630','l':'#eaa463','a':'#8fd0b0','A':'#4f9a80'}),
         ('long',{'h':'#e2b04e','H':'#a8743a','l':'#fbdc88','a':'#ef8f9c','A':'#b8566c'}), ('cap',{**BROWN,'a':'#4fae6c','A':'#2c7450','w':'#fff9ea','y':'#ffd23e'})]
NB = 19                                                # 이 줄부터 몸
def paint(rows, dr, outfit, y0):
    """몸 줄을 부위별 색으로 칠한다."""
    arm, torso, leg, shoe, pat = outfit; w = max(map(len, rows)); im = Image.new('RGBA', (w+2, len(rows)+2)); n = len(rows)
    for j, r in enumerate(rows):
        y = j + y0
        for x, c in enumerate(r):
            if c == '.': continue
            legs = j >= n-6; feet = j >= n-2 or (legs and j >= n-4 and c in 'PD' and pat != 'x' and r.count('D') >= 5 and False)
            if dr == 'side': sl = y <= 24
            elif dr == 'down': sl = x < 5 or x > 13
            else: sl = x < 4 or x > 15
            src = shoe if feet and c in 'PD' else leg if legs or (dr == 'side' and y >= 26) else arm if sl else torso
            col = src.get(c) or SKIN.get(c) or GREEN.get(c)
            if c == 'q' and not legs:
                if pat == 'check' and (x//2 + y//2) % 2: col = arm['p']
                if pat == 'stripe' and y % 3 == 1: col = arm['p']
                if pat == 'dot' and y % 3 == 0 and (x+y) % 4 == 1: col = '#e0604e'
            if pat == 'bib' and not legs and c in 'qpP' and y <= (22 if dr != 'side' else 21) and not sl: col = DENIM['p'] if x in ((7, 12) if dr == 'down' else (6, 13)) else CREAM['q' if c == 'q' else 'p']
            if pat == 'bib' and dr == 'side' and c in 'qpP' and 21 <= y <= 25 and x > 10: col = DENIM['q' if c == 'q' else 'p']
            if pat == 'uniform' and not legs and c in 'qpP':
                if y == 24 and not (dr == 'side' and x < 5): col = '#fff6dc'
                if y == 25 and dr != 'side': col = '#f0b840'
                if y == 21 and dr == 'down' and x in (8, 9, 10): col = '#fff6dc'
            im.putpixel((x+1, j+1), hx(col))
    if pat == 'star':
        for x, y in {'down':[(9,24),(8,25),(9,25),(10,25),(9,26)], 'up':[(9,24),(10,24),(8,25),(9,25),(10,25),(11,25),(9,26),(10,26)], 'side':[]}[dr]: im.putpixel((x+1, y-y0+1), hx('#ffd866'))
    if pat == 'bib' and dr == 'down':
        for x in (7, 12): im.putpixel((x+1, 23-y0+1), hx('#ffd866'))
    return ring(im)
def ring(im):
    a = im.copy(); P = a.load()
    for y in range(im.height):
        for x in range(im.width):
            if not P[x, y][3] and any(0 <= x+i < im.width and 0 <= y+j < im.height and P[x+i, y+j][3] for i, j in ((1,0),(-1,0),(0,1),(0,-1))): im.putpixel((x, y), hx(OL))
    return im
def sub(r, x, s): return r[:x] + s + r[x+len(s):]
def head(dr, style):
    """머리 모양별 (앞 그림 줄, 몸 뒤에 깔리는 그림 [(줄, x, y)])"""
    r = [q for q in {'down':DOWN,'up':UP,'side':SIDE}[dr][:NB+1]]
    cut = {'down':5, 'up':6, 'side':0}[dr]
    if dr == 'side': r[NB] = '.'*20                   # 옷깃은 몸 그림에 있다
    for y in range(6):
        r[y] = ''.join('aA'['pP'.index(c)] if c in 'pP' else c for c in r[y])
    if style == 'bun': return r, []
    # 똥머리를 지운다
    if dr == 'side': 
        for y in range(6): r[y] = '.'*8 + r[y][8:] if y >= 3 else '.'*20
    else:
        for y in range(cut): r[y] = '.'*len(r[y])
    if dr == 'up': r[6] = '......hhhhhhhh......'
    if style in ('bob', 'long'):
        if dr == 'down':
            for y, s in ((14,'HHHHHH'),(15,'hhHHH'),(16,'hhHHH'),(17,'hhHHH'),(18,'hhHH')): r[y] = sub(r[y], 1, s[:5] if y > 13 else s)
            for y in (15,16,17,18): r[y] = sub(r[y], 15, 'Hhh')
            r[19] = sub(sub(r[19], 1, 'HHH'), 15, 'HH')
        elif dr == 'up':
            for y in range(12, 18): r[y] = '.' + 'h'*18 + '.'
            r[18] = '.HHHHHhhhhhhhhHHHHH.'; r[19] = '..HHHHHHHHHHHHHHHH..'
        else:
            for y in range(11, 16): r[y] = sub(r[y], 3, 'hhhhhHhH'[:8])
            r[16] = '...hhhhHHHHssssbsm..'; r[17] = '...HhhhHHHssssssss..'; r[18] = '...HHHHHHHSSSSS.....'
    if style == 'long':
        if dr == 'up': return r + ['...hhhhhhhhhhhhhh...']*3 + ['...hhlhhhhhhhlhhh...', '...hhhhhhhhhhhhhh...', '....hhhhhhhhhhhH....', '....HhhHhhhHhhHH....'], []
        if dr == 'down': return r, [(['hhh','hhh','hhh','hlh','hhh','hhH','hhH','HhH','.HH'], 0, 18), (['hhh','hhh','hhh','hlh','hhh','Hhh','Hhh','HhH','HH.'], 15, 18)]
        return r, [(['.hhhhh','.hhhhh','hhlhhh','hhlhhh','hhhhhH','hhhhH.','HhhhH.','.HHH..'], 2, 18)]
    if style == 'twin':
        t = ['..aa.','.hhhh','hhlhh','hlhhh','hhhhh','hhhhH','hhhH.','HhhH.','.HH..']; m = [q[::-1] for q in t]
        if dr == 'side': return r, [(t, 0, 12)]
        return r, [(t, -3 if dr == 'down' else -3, 12), (m, 16 if dr == 'down' else 18, 12)]
    if style == 'cap':
        if dr == 'down':
            for y, s in ((5,'......aaaaaaaa....'),(6,'....aaawwwwwaaa...'),(7,'...aaawwwwwwwaaa..'),(8,'..aaaawwyywwwaaaa.'),(9,'..aaaawwyywwwaaaa.'),(10,'.aaaaaawwwwwaaaaa.'),(11,'.AAaaaaaaaaaaaaaaa'),(12,'.hhAAAAAAAAAAAAAAA')): r[y] = s
            return r, [(['hhh.','hlhh','hhhh','hhhH','.HH.'], -2, 13)]
        if dr == 'up':
            for y, s in ((6,'......aaaaaaaa......'),(7,'....aaaaaaaaaaaa....'),(8,'...aaaaaaaaaaaaaa...'),(9,'..aaaaaaaaaaaaaaaa..'),(10,'..aaaaaaaaaaaaaaaa..'),(11,'.aaaaaAAAAAAAAaaaaa.'),(12,'.AAAAAhhhhhhhhAAAAA.')): r[y] = s
            return r + ['.......hhhhhH.......', '.......hlhhhH.......', '........hhhH........'], []
        for y, s in ((3,'.........aaaaaa.....'),(4,'.......aaaaaaaaa....'),(5,'......aaaaaawwwaa...'),(6,'.....aaaaaawwwwwa...'),(7,'....aaaaaaawwyywa...'),(8,'....aaaaaaaawwwwaa..'),(9,'....aaaaaaaaaaaaaaaa'),(10,'...hAAAAAAAAAAAAAAAA')): r[y] = s
        return r, [(['.hhh','hlhh','hhhh','hhhH','.HH.'], 0, 11)]
    return r, []
PAD = ["..wwwwwwwwwwww..",".wwwWwwwwWwwwww.","wwWwwwwWwwwwWwWw","WWWWgWWWWWgWWWWW"]
FW, FH, AX, AY = 50, 46, 23, 43
def pole(im, x0, y0, x1, y1):
    n = max(abs(x1-x0), abs(y1-y0)); L = [(round(x0+(x1-x0)*k/n), round(y0+(y1-y0)*k/n)) for k in range(n+1)]; q = im.load()
    for x, y in L:
        for i in (-1, 2): q[x+i, y] = hx(OL)
    for k, (x, y) in enumerate(L): a, b = ('t', 'T') if k < 5 else ('W', 'g'); q[x, y] = hx(SKIN[a]); q[x+1, y] = hx(SKIN[b])
    q[L[0][0], L[0][1]-1] = q[L[0][0]+1, L[0][1]-1] = hx(OL)
DIRS3 = ('down', 'up', 'side'); BASE = {'down':DOWN,'up':UP,'side':SIDE}; LEGS = {'down':DLEG,'up':ULEG,'side':SLEG}
def place(dr): 
    h = len(BASE[dr]) + 6 + 2; w = len(BASE[dr][0]) + 2; return AX - w//2, AY - h + 1
def sheet(fn, name, top=False):                         # top: 머리 그림. 옆모습은 머리를 뒤로 2, 아래로 1 옮겨 목이 앞으로 빠지지 않게 한다
    o = Image.new('RGBA', (FW*3, FH*3))
    for r, dr in enumerate(DIRS3):
        for f in range(3):
            im = Image.new('RGBA', (FW, FH)); x, y = place(dr); fn(im, dr, f, *((x-2, y+1) if top and dr == 'side' else (x, y))); o.alpha_composite(im, (f*FW, r*FH))
    o.save(OUT + name)

# ─────────────── 수집품 11종 — 작게, 흰 스티커 테두리(= 줍는 것) ───────────────
THINGS = [
 ('pajama', ["..jjjwwjjj..",".jjxjwwjxjj.","jxjjxjjxjjxj","jjxjjojjxjjj","jjGjxjjxjGjj","..Gjjojjxg..","...xjjxjj...","...jxojjx...","...gggggg..."]),
 ('mug', ["...cc.....",".ccccccc..",".CCCCCCC..",".gLggggLL.",".gLgggg.L.",".gLgggg.L.",".gLggggL..",".ggggGG...","..CCCC...."]),
 ('tissue', ["....ww....","...wwWw...","..wwwwWw..",".aaaaaaaa.","aavvaavvaA","aavvaavvaA","aaaaaaaaaA","AAAAAAAAAA"]),
 ('gloves', ["y.y.y.....","yyyyy.o.o.","yyyyyoooo.","yyyyyoooo.",".yyyyoooo.",".yyyooooo.","..yyyooo..",".oooottt..",".yyyyooo.."]),
 ('spray', ["..rrrrr...",".rrrrrr...",".r..RR....","....ww....","...gggg...","..gLgggg..","..gLgggG..","..gwwwgG..","..gwwwgG..","..ggggGG.."]),
 ('cushion', ["o........o",".oooooooo.",".oyoooooo.",".ooooroot."[:10],".oooorooo.",".ooorrrot."[:10],".oooorott.","oottttttto"]),
 ('lamp', ["...yyyy...","..yccccy..",".yccccccy.",".yccccccy.","yyyyyyyyyo","....tt....","....tt....","...tttt...","..tTTTTt.."]),
 ('plant', ["..g..g....",".gLggLg.g.","gLLgLLggLg","ggLgLggLg.","..gGgGgg..","...GGG....",".uuuuuuu..","..rrrrR...","..rrrrR...","...rrR...."]),
 ('can', ["......aaa.","a....a...a","aa.aaaaa.a",".aavaaaaa.","..avaaaA..","..avaaaA..","..aaaaaA..","..AAAAAA.."]),
 ('basket', ["...tttt...","..t....t..",".t......t.","uuuuuuuuuu","XtXtXtXtXt","tXtXtXtXtX",".XtXtXtXt.",".tXtXtXtX.","..TTTTTT.."]),
 ('sneakers', ["ww........","wrw.......","wwwrww....","wwwwwwww..","uuuuuuuu..","...ww.....","...wrw....","...wwwrww.","...wwwwwww","...uuuuuuu"]),
]
IP = {**C, 'x':'#e6f0cf', 'j':'#9ccb68'}
def halo(s, col='#fffdf2'):
    o = Image.new('RGBA', (s.width+2, s.height+2)); q = s.load()
    for y in range(s.height):
        for x in range(s.width):
            if q[x, y][3]:
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1): o.putpixel((x+1+i, y+1+j), hx(col))
    o.alpha_composite(s, (1, 1)); return o
def gray(s):
    t = s.copy(); q = t.load()
    for y in range(t.height):
        for x in range(t.width):
            if q[x, y][3]: v = sum(q[x, y][:3])/3*.42 + 104; q[x, y] = (int(v*1.03), int(v*.95), int(v*.86), 255)
    return t
def strip(ims, w, h, name):
    o = Image.new('RGBA', (w*len(ims), h))
    for i, s in enumerate(ims): o.alpha_composite(s, (i*w + (w-s.width)//2, h-s.height))
    o.save(OUT + name)
TH = [spr(r, pal=IP) for _, r in THINGS]
strip([halo(s) for s in TH], 16, 16, 'items.png'); strip([gray(s) for s in TH], 16, 16, 'items_off.png')
g1 = [halo(spr(r, pal={**IP, "1":"#5fb0dc", "2":"#a4dcf4", "3":"#3f86b8"})) for r in (["...2......","..22......",".222222...","111111111.",".11111111.","..11...11.","...1...11.",".....1111.",".....333.."], ["..yyyy..",".yyyyyy.","yywyyyyy","yywyyyyy",".yyyyyy.","..yyyy..","..aaaa..","..AAAA.."], ["o...o...","oo..oo..","ooo.ooo.","oooooooo","ooo.ooo.","oo..oo..","o...o..."])]
def middle(s): q = s.crop(s.getbbox()); o = Image.new('RGBA', (14, 14)); o.paste(q, ((14-q.width)//2, (14-q.height)//2)); return o      # 글씨와 나란히 놓이니 칸 한가운데로
strip([middle(s.crop((1,1,s.width-1,s.height-1))) for s in g1], 14, 14, 'tools.png')

# ─────────────── 장애물 — 칸을 꽉 채우는 크기, 짙은 색, 바닥에 붙은 그림자(= 못 가는 곳) ───────────────
def canvas(w, h):
    global im, d
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
def oblaundry():
    canvas(29, 31)
    for x, y, w, h, c, hi in ((3,3,12,10,'g','L'),(12,1,12,11,'#5d8f9c','#8fc0c4'),(7,6,14,8,'#e8dcc8','#fffaf0'),(18,6,8,8,'r','#e89a7c')): B(x,y,w,h,c,hi)
    B(1,12,27,18,'#a8703c','#cf9558','#7a4a2c')
    for j in range(5):
        for i in range(12): R(3+i*2+(j%2), 16+j*2+j//2, 1, 2, '#c98a4c' if (i+j)%3 else '#7a4a2c')
    B(0,11,29,5,'#c08448','#e5b070'); R(9,20,11,3,OL); R(10,21,9,1,'#5f3530'); return im
def obbooks():
    canvas(29, 31); y = 30
    for x, w, h, c, hi, lo in ((1,27,7,'#8a4a46','#b56a5e','#5f3236'),(3,24,6,'#4f7a5c','#7aa87c','#35543f'),(0,26,7,'#a87434','#d3a05a','#74502a'),(4,23,6,'#4d6a8c','#7a9ab8','#344a66')):
        y -= h-1; B(x,y,w,h,c,hi,lo); R(x+w-5,y+2,4,h-4,'#f0e2c4'); R(x+4,y+2,2,h-4,hi)
    B(7,2,15,6,'#7a4f7c','#a878a4','#54345a'); R(17,4,4,2,'#f0e2c4'); return im
def obplant():
    canvas(29, 38); lf = spr(["......GG......GG...","..GGG.GgG....GgG...",".GgggGGggG..GggG.GG","GggLgggGggGGgggGGgg".replace('G','G'),".GggLLggGgGggLgGggG","..GGggLLggggLggggG.","GG..GGggLgGgLgggG..","GggGGGgggGGGggGGGGG","GgLLgggGgGGgGGgggLg",".GggLLggGGGGgggLLgG","..GGgggGGgGGGgggGG.","....GGGGGgGGGGGG...","........GgG........"], pal={**C,'g':'#4f7f4c','G':'#345a3c','L':'#79a864'})
    k = lf.resize((lf.width, lf.height), 0); im.alpha_composite(k, (4, 0)); im.alpha_composite(k.transpose(Image.FLIP_LEFT_RIGHT), (4, 6))
    B(5,20,19,6,'#b06440','#d58a5e','#7c4230'); B(7,25,15,12,'#a05838','#c47850','#70392a'); R(9,27,2,7,'#d58a5e'); return im
OB = [obbooks(), oblaundry(), obplant()]; strip(OB, 29, 38, 'obs.png')

# ─────────────── 자취방 배경 ───────────────
im = Image.new('RGBA', (W, 390), hx('#f0d6a8')); d = ImageDraw.Draw(im)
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
room = im.copy()
def bare(x0, y0, w, h):                               # 메인에서는 로고 뒤가 깔끔하게 — 벽지만 다시 바른다
    keep = im.copy(); R(x0,y0,w,h,'#f6e2ba')
    for x in range(4,W,12): R(x,y0,4,h,'#f1d8aa')
    for y in range(38,120,18):
        for x in range(6+(y//18%2)*12,W,24):
            if y0 <= y-1 and y+2 < y0+h: R(x,y,1,1,'#dcae84'); R(x-1,y+1,3,1,'#dcae84'); R(x,y+2,1,1,'#dcae84')
    p = im.crop((x0,y0,x0+w,y0+h)); im.paste(keep, (0,0)); im.paste(p, (x0,y0))
bare(12, 36, 30, 40); bare(126, 36, 52, 36)
def rug(edge, trim, mid, fringe):                      # 메인의 양탄자(128×64) — 자리는 main.js 가 화면에 맞춰 정한다
    p = Image.new('RGBA', (128, 64)); d = ImageDraw.Draw(p); r = lambda x, y, w, h, c: d.rectangle([x, y, x+w-1, y+h-1], fill=hx(c) if isinstance(c, str) else c)
    for x in range(0, 128, 4): r(x, 0, 2, 5, trim); r(x, 59, 2, 5, fringe)
    r(0, 5, 128, 54, OL); r(1, 6, 126, 52, edge); r(4, 9, 120, 46, trim); r(6, 11, 116, 42, mid)
    for y in range(16, 48, 12):
        for x in range(12+(y//12%2)*6, 116, 12): r(x, y, 2, 2, trim); r(x-1, y+2, 4, 1, edge)
    return p
rug('#8fb07c', '#f3e4c0', '#a9c592', '#d8c49a').save(OUT+'rug.png')
_t = Image.new('RGBA',(W,H)); [_t.paste(im.crop((0,0,W,1)),(0,y)) for y in range(TOP)]; _t.paste(im,(0,TOP)); _t.save(OUT+'bg_title.png')
im = room; d = ImageDraw.Draw(im)
X0,Y0,T=17,176,29
R(X0-5,Y0+4,T*5+12,T*5+9,'#a86f48')
B(X0-6,Y0-6,T*5+12,T*5+12,'#c98650','#f0ba7c','#8f5636');R(X0-6,Y0+T*5+5,T*5+12,4,OL);R(X0-5,Y0+T*5+5,T*5+10,3,'#9a5c3a');R(X0-1,Y0-1,T*5+2,T*5+2,'#7a4632')

for y in range(TOP): base.paste(im.crop((0, 0, W, 1)), (0, y))
base.paste(im, (0, TOP)); base.save(OUT + 'bg.png')

# ─────────────── 타일 6단계(0=완료 … 5) ───────────────
im = Image.new('RGBA', (T*7, T)); d = ImageDraw.Draw(im)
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
x = 6*T; R(x,0,T,T,'#7a4632'); R(x,0,T-1,T-1,'#b98c62'); R(x,0,T-1,1,'#cda27a'); R(x,T-3,T-1,2,'#8f6446')   # 7번째: 장애물이 놓인 칸(어두운 발판)
for j in range(3, T-4, 3):
    for i in range(3, T-4, 4): R(x+i+(j//3%2)*2, j, 2, 1, '#a57850')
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

# ─────────────── 화면용 그림 ───────────────
def save(im, name): im.save(OUT + name)
save(spr(["...yyyy...","..ywwyyo..",".ywyyyyoo.",".yyyooyyo.",".yyyoyyyo.",".yyyooyyo.",".yyyyyyoo.","..yyyyoo..","...oooo..."], pal={'y':'#f7d060','o':'#d9953a','w':'#fff6cc'}), 'coin.png')
STAR = ["......yy......","......yy......",".....ywyy.....",".....ywyy.....","yyyyywyyyyyyyo",".yywwwyyyyyyo.","..ywyyyyyyyo..","...yyyyyyyo...","...yyyyyyyo...","..yyyyyyyyyo..","..yyyooooyyo..",".yyoo....ooyo.",".oo........oo."]
save(spr(STAR, pal={'y':'#f9cf55','o':'#dc9436','w':'#fff4c4'}), 'star.png'); save(spr(STAR, pal={'y':'#c9b08c','o':'#ab8f6c','w':'#d8c4a4'}), 'star_off.png')
s9 = ["...yy...","...yy...","yyywyyyo",".ywyyyo.","..yyyy..",".yyooyo.",".o....o."]
save(spr(s9, pal={'y':'#f9cf55','o':'#dc9436','w':'#fff4c4'}), 'star_s.png'); save(spr(s9, pal={'y':'#d0b48c','o':'#b0926c','w':'#dcc8a8'}), 'star_s_off.png')
save(spr(["..xxxx..",".xx..xx.",".x....x.","oooooooo","ooowwooo","ooowwooo","oooowooo","oooooooo"], pal={'x':'#9a8574','o':'#c4a988','w':'#6f5545'}), 'lock.png')
ICO = {'ic_shop': ["........vv....","......vvvVV...",".....vlvv.V...",".....vlvvv....","....vlvyvv....","....vlyyyvV...","...vlvvyvvV...","...vlvvvvvVV..","...yyyyyyyoo..",".vlvvvvvvvvvV.","VVVVVVVVVVVVVV"],
 'ic_bag': [".....tttt.....","....t....t....","...t......t...","..t........t..","uuuuuuuuuuuuuu","XtXtXtXtXtXtXt","tXtXtXtXtXtXtX",".XtXtXtXtXtXt.",".tXtXtXtXtXtX.",".XtXtXtXtXtXt.","..TTTTTTTTTT.."],
 'ic_room': ["......tt......",".....tuut.....","....tuuuut....","...tuuuuuut...","..tuuuuuuuut..",".tuuuuuuuuuut.","ttcccccccccctt","..cccccccccc..","..caaccTTccc..","..caaccTTccc..","..cccccTTccc..","..cccccTTccc.."],
 'ic_cup': ["..yyyyyyyyyo..","yyyywyyyyyoyyo","y..ywyyyyyo..o","y..ywyyyyyo..o",".y.yyyyyyyo.o.","..yyyyyyyooo..","....yyyyoo....",".....yyoo.....","......yo......",".....tttT.....","....tttttT....","...TTTTTTTT..."],
 'ic_snd': ["......xx..x...",".....xxx...x..","....xxxx.x..x.","xxxxxxxx..x.x.","xxxxxxxx..x.x.","xxxxxxxx..x.x.","....xxxx.x..x.",".....xxx...x..","......xx..x..."], 'ic_mute': ["......xx......",".....xxx......","....xxxx.x..x.","xxxxxxxx..xx..","xxxxxxxx..xx..","xxxxxxxx.x..x.","....xxxx......",".....xxx......","......xx......"],
 'ic_back': ["....xx","...xx.","..xx..",".xx...","xx....",".xx...","..xx..","...xx.","....xx"]}
for n, rows in ICO.items(): save(spr(rows, outline=n not in ('ic_snd','ic_mute','ic_back'), pal={**C, 'v':'#8a6ac0', 'V':'#614a94', **({'l':'#ab8edb'} if n == 'ic_shop' else {}), 'o':'#dc9436', **({'x':'#6a3f30'} if n in ('ic_snd','ic_mute','ic_back') else {})}), n+'.png')
# 버튼·칸
def cell(w, h, bg, hi, lo, name):
    canvas(w, h); B(0,0,w,h,bg,hi); R(1,h-3,w-2,2,lo)
    for q in ((0,0),(w-1,0),(0,h-1),(w-1,h-1)): im.putpixel(q, (0,0,0,0))
    save(im, name)
cell(12,12,'#fff2d0','#fffdf0','#e0a862','c_cream.png'); cell(12,12,'#a9cc86','#cfe6ae','#6f9a5c','c_green.png'); cell(12,12,'#d8c2a0','#e6d4b8','#b89c78','c_gray.png'); cell(12,12,'#ffd873','#fff0b4','#dc9a40','c_gold.png'); cell(12,12,'#f3d9a8','#fff2d0','#c9955c','c_slot.png')
TI = ["....x....","...xxx...","..xxxxx..",".xxxxxxx."]
pill(46, 26); save(im, 'btn_item.png'); pill(62, 26); save(im, 'btn_wide.png')                   # 아이콘과 숫자는 게임이 한 묶음으로 가운데에 놓는다
for nm, k in (('in_undo', 0), ('in_hint', 1)): save(g1[k].crop(g1[k].getbbox()), nm+'.png')
pill(46, 26); q = ic(["...xxx.x",".xxxxxxx","xx..xxxx","xx....xx","xx......","xx....xx",".xxxxxx.","..xxxx.."]); im.alpha_composite(q, (19, 8)); save(im, 'btn_redo.png')
# 로고 — 갈무리14(OFL) 글자꼴을 바탕으로 2배로 키우고 획을 두껍게 해 나무 글자로 칠한다
LOGO = [['...#.....#...', '...#.....#...', '..#.#...#.#..', '.#...#.#...#.', '#.....#.....#', '.............', '#############', '.............', '.............', '.###########.', '...........#.', '...........#.', '...........#.', '...........#.'],
        ['..#...#....#..', '..#...#....#..', '..#...#....#..', '..#...#....###', '.#.#.#.#...#..', '.#.#.#.#...#..', '#...#...#..#..', '#...#...#..#..', '..............', '.###########..', '...........#..', '...........#..', '...........#..', '...........#..'],
        ['#########..#', '..#...#....#', '..#...#....#', '..#...#....#', '..#...#....#', '..#...#.####', '..#...#....#', '..#...#....#', '..#...#....#', '..#...#....#', '..#...#....#', '#########..#', '...........#', '...........#'],
        ['.###########.', '......#......', '.....#.#.....', '...##...##...', '.##.......##.', '.............', '#############', '.............', '.............', '.###########.', '...........#.', '.###########.', '.#...........', '.###########.']]
lg = Image.new('RGBA', (170, 50))
for i, g in enumerate(LOGO):
    w, h = len(g[0]), len(g); ox, oy = 4 + i*41 + (15-w), 3 + [0, 3, 0, 3][i] + (14-h); on = set()
    for y in range(h):
        for x in range(w):
            if g[y][x] == '#':
                for a in range(3):
                    for b in range(3): on.add((ox + x*5//2 + a, oy + y*5//2 + b))
    put = lambda x, y, c: 0 <= x < 170 and 0 <= y < 50 and lg.putpixel((x, y), hx(c))
    for x, y in on:
        for a in range(-2, 3):
            for b in range(-2, 5):
                if abs(a) + abs(b) < 6 and (x+a, y+b) not in on: put(x+a, y+b, OL)
    for x, y in on:
        for b in (1, 2):
            if (x, y+b) not in on: put(x, y+b, '#a8602f')
    for x, y in on: put(x, y, '#fff0b8' if (x, y-1) not in on else '#e9a24c' if (x, y+1) not in on else '#f8c86e')
save(lg.crop(lg.getbbox()), 'logo.png')

# ─────────────── 스테이지 타일에 얹는 작은 별 ───────────────
for nm, a, b in (('star_m', '#ffd24a', '#fff0a8'), ('star_m_off', '#cdb793', '#dccaa8')):
    spr(["...a...","..aba..","aabbaaa",".aaaaa.",".aa.aa."], pal={'a': a, 'b': b}).save(OUT + nm + '.png')

# ─────────────── 버튼 아이콘(11칸 정사각, 한 색) — 순서는 main.js 의 MARK 와 같다 ───────────────
UI = {
 'play': ["...........","..xx.......","..xxxx.....","..xxxxxx...","..xxxxxxxx.","..xxxxxxxxx","..xxxxxxxx.","..xxxxxx...","..xxxx.....","..xx.......","..........."],
 'next': ["...........",".....xx....",".....xxx...",".....xxxx..","xxxxxxxxxx.","xxxxxxxxxxx","xxxxxxxxxx.",".....xxxx..",".....xxx...",".....xx....","..........."],
 'redo': ["....xxxx..x","..xxxxxxxxx",".xxx...xxxx",".xx...xxxxx","xx.........","xx.........","xx.......xx",".xx.....xx.",".xxx...xxx.","..xxxxxxx..","....xxx...."],
 'fork': ["xxxx...xxxx","xxx.....xxx","xxxx...xxxx","x.xxx.xxx.x","...xxxxx...","....xxx....","....xxx....","....xxx....","....xxx....","....xxx....","....xxx...."],
 'home': [".....x.....","....xxx....","...xxxxx...","..xxxxxxx..",".xxxxxxxxx.","xxxxxxxxxxx",".xxxxxxxxx.",".xxx...xxx.",".xxx...xxx.",".xxx...xxx.",".xxx...xxx."],
 'shop': ["...xxxxx...","..xx...xx..","..x.....x..","xxxxxxxxxxx","xxxxxxxxxxx","xx.xxxxx.xx","xxx.....xxx","xxxxxxxxxxx","xxxxxxxxxxx","xxxxxxxxxxx",".xxxxxxxxx."],
 'note': ["....xxxxxxx","....xxxxxxx","....xx...xx","....xx...xx","....xx...xx","....xx...xx",".xxxxx.xxxx","xxxxxxxxxxx","xxxxx.xxxxx",".xxx...xxx.","..........."],
 'snd': ["....xx..x..","...xxx...x.","..xxxx.x..x","xxxxxx..x.x","xxxxxx..x.x","xxxxxx..x.x","xxxxxx..x.x","xxxxxx..x.x","..xxxx.x..x","...xxx...x.","....xx..x.."],
 'help': ["..xxxxxxx..",".xxxxxxxxx.","xxx.....xxx","xxx.....xxx",".......xxx.",".....xxxx..","....xxx....","....xxx....","...........","....xxx....","....xxx...."],
 'down': ["....xxx....","....xxx....","....xxx....",".xxxxxxxxx.","..xxxxxxx..","...xxxxx...","....xxx....","xx...x...xx","xx.......xx","xxxxxxxxxxx","xxxxxxxxxxx"],
 'up': [".....x.....","....xxx....","...xxxxx...","..xxxxxxx..",".xxxxxxxxx.","....xxx....","....xxx....","xx..xxx..xx","xx.......xx","xxxxxxxxxxx","xxxxxxxxxxx"],
 'copy': ["xxxxxxx....","xxxxxxx....","xx...xx....","xx.xxxxxxxx","xx.xxxxxxxx","xx.xx....xx","xx.xx....xx","xxxxx....xx","xxxxx....xx","...xxxxxxxx","...xxxxxxxx"],
 'paste': ["...xxxxx...","xxxxxxxxxxx","xxxxxxxxxxx","xx.......xx","xx.xxxxx.xx","xx.......xx","xx.xxxxx.xx","xx.......xx","xx.xxx...xx","xxxxxxxxxxx","xxxxxxxxxxx"],
 'close': ["xx.......xx","xxx.....xxx",".xxx...xxx.","..xxx.xxx..","...xxxxx...","....xxx....","...xxxxx...","..xxx.xxx..",".xxx...xxx.","xxx.....xxx","xx.......xx"],
 'ok': ["...........",".........xx","........xxx",".......xxx.","......xxx..","xx...xxx...","xxx.xxx....",".xxxxx.....","..xxx......","...x.......","..........."],
 'grid': ["xxxxx.xxxxx","xxxxx.xxxxx","xxxxx.xxxxx","xxxxx.xxxxx","xxxxx.xxxxx","...........","xxxxx.xxxxx","xxxxx.xxxxx","xxxxx.xxxxx","xxxxx.xxxxx","xxxxx.xxxxx"],
 'skip': ["...........","xx...xx..xx","xxx..xxx.xx","xxxx.xxxxxx","xxxxxxxxxxx","xxxxxxxxxxx","xxxxxxxxxxx","xxxx.xxxxxx","xxx..xxx.xx","xx...xx..xx","..........."],
 'time': ["...xxxxx...","..xxxxxxx..",".xx..x..xx.","xx...x...xx","xx...x...xx","xx...xxx.xx","xx.......xx","xx.......xx",".xx.....xx.","..xxxxxxx..","...xxxxx..."],
 'back': ["...........","....xx.....","...xxx.....","..xxxx.....",".xxxxxxxxxx","xxxxxxxxxxx",".xxxxxxxxxx","..xxxx.....","...xxx.....","....xx.....","..........."],
 'pin': [".....x.....","....xxx....","...xxxxx...","..xxxxxxx..",".xxxx.xxxx.","xxxxx.xxxxx",".xx.....xx.",".xxxx.xxxx.",".xxxx.xxxx.",".xxxxxxxxx.",".xxxxxxxxx."],
 'share': [".....x.....","....xxx....","...x.x.x...",".....x.....","xxxx.x.xxxx","x....x....x","x....x....x","x.........x","x.........x","x.........x","xxxxxxxxxxx"],
 'save': ["xxxxxxxxxx.","xx.....xxxx","xx.....x.xx","xx.....x.xx","xx.....xxxx","xxxxxxxxxxx","xxxxxxxxxxx","xx.......xx","xx.xxxxx.xx","xx.......xx","xxxxxxxxxxx"]}
_u = Image.new('RGBA', (11*len(UI), 11))
for i, (n, rows) in enumerate(UI.items()):
    assert len(rows) == 11 and all(len(r) == 11 for r in rows), n
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == 'x': _u.putpixel((i*11+x, y), hx('#5b3428'))
_u.save(OUT + 'ui.png')
