"""악세서리 겹 그림. gen_pixel_places.py 가 끝에서 부른다.

주인공 것은 acc_이름.png (주인공 시트와 같은 3칸 × 7줄)로 맨 위에, 날개처럼 몸 뒤로 가는 것은 accb_이름.png 로 맨 아래에 겹친다.
고양이 것은 acc_이름.png 한 칸(30×28). 동작마다 놓을 자리는 AT 표에 글자 그림(hero_dots) 좌표로 적는다.
"""
import math
from PIL import Image
from gen_pixel_hero import POSE, FW, FH, GRID, OUT, hx, sheet
P = {'k':'#3b2430','r':'#e0565e','R':'#b23a4c','p':'#ffb3c4','P':'#ee7f9a','w':'#fffaf0','W':'#ddd3d6','y':'#ffd04a','Y':'#d9942c','b':'#6fa3dc','B':'#4a74b4','N':'#84492c','d':'#40394f','D':'#6c6484','e':'#8c3f34'}
N4 = ((1,0), (-1,0), (0,1), (0,-1))
# eye 안경알 두 개(왼x, 오른x)와 윗줄 / bow 리본 왼쪽 위 / ph 헤드폰(가운데 x, y, 반지름) / neck 목도리(가운데 x, y, 늘어진 자락 x) / bag 끈 시작·끝과 가방 / wing 날개(가운데 x, y)
AT = {
 'idle': dict(eye=[(6,10),(12,16),16], bow=(14,9), ph=(11,17,7.6), neck=(11,23,12), bag=((7,24),(14,31),(13,31)), wing=(11,21)),
 'stand': dict(eye=[(8,12),(14,18),16], bow=(16,9), ph=(13,17,7.6), neck=(13,23,14), bag=((9,24),(16,31),(15,31)), wing=(13,21)),
 'down1': dict(eye=[(8,12),(14,18),16], bow=(16,8), ph=(13,16,7.6), neck=(13,23,14), bag=((10,24),(18,31),(17,31)), wing=(14,22)),
 'down2': dict(eye=[(12,16),(18,22),16], bow=(20,8), ph=(17,16,7.6), neck=(17,23,13), bag=((13,24),(21,31),(20,31)), wing=(17,22)),
 'joy0': dict(eye=[(13,17),(20,24),16], bow=(22,10), ph=(18,18,7.8), neck=(19,24,20), bag=((15,25),(22,32),(21,32)), wing=(19,24)),
 'oops': dict(eye=[(11,15),(17,21),16], bow=(19,9), ph=(16,17,7.6), neck=(16,23,17), bag=((12,24),(19,31),(18,31)), wing=(16,22)),
 'cry': dict(eye=[(7,11),(13,17),15], bow=(15,9), ph=(12,17,7.6), neck=(12,23,13), bag=((8,24),(14,31),(12,31)), wing=(12,22)),
 'think': dict(eye=[(14,18),(18,23),14], bow=(18,6), ph=(17,15,8.4), neck=(18,21,20), bag=((14,23),(21,30),(20,30)), wing=(18,21)),
 'yawn': dict(eye=[(12,16),(17,21),14], bow=(17,7), ph=(15,16,8.4), neck=(16,22,18), bag=((12,25),(19,32),(18,31)), wing=(16,23)),
 'doze': dict(eye=[(10,14),(15,19),17], bow=(16,10), ph=(14,18,8.4), neck=(12,24,8), bag=((6,25),(13,31),(9,31)), wing=(10,24)),
 'proud': dict(eye=[(12,17),(17,22),14], bow=(18,8), ph=(16,16,8.4), neck=(18,23,19), bag=((13,24),(20,31),(19,31)), wing=(17,22)),
 'reach': dict(eye=[(13,17),(17,22),17], bow=(18,9), ph=(16,17,8.4), neck=(15,24,10), bag=((16,25),(9,30),(5,30)), wing=(3,23)),
 'pet': dict(eye=[(12,17),(17,22),15], bow=(18,8), ph=(16,16,8.4), neck=(15,23,10), bag=((16,24),(9,29),(5,29)), wing=(3,22)),
}
AT['joy1'] = {**AT['joy0'], 'bag': ((15,25),(22,32),(23,30))}
SIDE = {'side0': 0, 'side1': -1, 'side2': 0}
BOW = ["rr...rr","rRr.rRr","rrRRRrr","rRr.rRr","rr...rr"]
FLOWER = [".w.w.","wwyww",".yYy.","wwyww",".w.w."]
WING = ["....wwww","..wwwwww",".wwwwwwW","wwwwwwWw","wwwwWWww",".wwWwwww","..wwwwWw","...wwWw.","....ww.."]
PURSE = ["PPPPPP","PppppP","ppyypp","pppppp",".pppp."]
CUP = [".PPP.","PpppP","PpwpP","PpppP",".PPP."]
class Pen:
    def __init__(s, pose): s.s = pose; s.k = pose.k; s.at = AT.get(pose.k); s.im = Image.new('RGBA', (FW, FH)); s.keep = False
    def px(s, x, y, c):
        if s.keep and y > s.s.chin - 3 and s.s.c.get((x, y)) in ('s', 'S') and s.k in ('think', 'yawn'): return     # 턱을 괸 손은 가리지 않는다
        s.s.put(s.im, x, y, P[c])
    def art(s, rows, x, y, ol=True, flip=False):
        if flip: rows = [r[::-1] for r in rows]
        q = {(x+i, y+j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c != '.'}
        if ol: [s.px(a+i, b+j, 'k') for a, b in q for i, j in N4 if (a+i, b+j) not in q]
        for (a, b), c in q.items(): s.px(a, b, c)
    def strap(s, a, b):                                             # 끈은 옷 위에만 — 팔·대걸레 앞으로는 지나가지 않는다
        n = max(abs(b[0]-a[0]), abs(b[1]-a[1]))
        for i in range(n+1):
            x, y = round(a[0] + (b[0]-a[0])*i/n), round(a[1] + (b[1]-a[1])*i/n)
            if s.s.c.get((x, y)) in ('t', 'T', 'D', 'k'): s.px(x, y, 'N')
def eyes(s, side, lens):
    if s.s.kind == 'back': return
    if s.k in SIDE:
        d = SIDE[s.k]; lens(s, 18+d, 22+d, 15); return side(s, d)
    a, b, y = s.at['eye']; lens(s, *a, y); lens(s, *b, y); [s.px(x, y+1, side.c) for x in range(a[1]+1, b[0])]; s.px(a[0]-1, y+1, side.c)
    if s.s.kind == 'front': s.px(b[1]+1, y+1, side.c)
def arm(c):
    def f(s, d): [s.px(x+d, 16, c) for x in (15, 16, 17)]
    f.c = c; return f
def ring(s, a, b, y): [s.px(x, q, 'e') for x in range(a+1, b) for q in (y, y+4)]; [s.px(x, q, 'e') for x in (a, b) for q in (y+1, y+2, y+3)]
def dark(s, a, b, y):
    for x in range(a, b+1):
        for q in range(y+1, y+5):
            if q < y+4 or a < x < b: s.px(x, q, 'D' if (x-a, q-y) in ((1,2),(2,2),(1,3)) else 'd')
def glasses(s): eyes(s, arm('e'), ring)
def shades(s): eyes(s, arm('d'), dark)
def pin(rows, side, back, off):
    def f(s):
        if s.k in SIDE: return s.art(rows, side[0] + SIDE[s.k], side[1])
        if s.s.kind == 'back': return s.art(rows, *back)
        s.art(rows, s.at['bow'][0] + off[0], s.at['bow'][1] + off[1])
    return f
starpin = pin(["...y...","..yyy..","yywyyyy",".yyyyY.",".yyYyY.",".Y...Y."], (12,10), (3,10), (0,0))
bow, flower = pin(BOW, (10,10), (3,9), (0,0)), pin(FLOWER, (14,11), (4,12), (1,2))
def scarf(s):
    s.keep = True
    if s.k in SIDE: d = SIDE[s.k]; s.art(["bbwbbbw..",".bwbbbwbb"], 11+d, 22); return s.art(["bbb","www","bbb","bbb","www","b.b"], 9+d, 24)
    if s.s.kind == 'back': return s.art(["bwbbwbbwbbw","bwbbwbbwbbw"], 8, 21)
    c, y, t = s.at['neck']; s.art(["bwbbwbbwbbw",".bwbbwbbwb."], c-5, y); s.art(["bbb","bbb","www","bbb","www","b.b"], t, y+2)
def phones(s):
    if s.k in SIDE:
        d = SIDE[s.k]
        for y in range(9, 16): [s.px(x+d, y, c) for x, c in ((14,'k'),(15,'P'),(16,'p'),(17,'k'))]
        return s.art(CUP, 13+d, 15)
    c, m, r = (13, 17, 7.6) if s.s.kind == 'back' else s.at['ph']; q34 = s.s.kind in ('q34', 'crouch')
    arc = list(dict.fromkeys((round(c + r*math.cos(math.radians(t))), round(m - 7.6*math.sin(math.radians(t)))) for t in range(181)))
    [s.px(x+i, y+j, 'k') for x, y in arc for i, j in N4 if (x+i, y+j) not in arc]; [s.px(x, y, 'p') for x, y in arc]
    if q34: s.art(CUP, c-8, m-2)
    else: s.art([".P","Pp","Pp","Pp",".P"], c-9, m-2)
    s.art(["P.","pP","pP","pP","P."], round(c + r + .4), m-2)
def bag(s):
    if s.k in SIDE: d = SIDE[s.k]; s.strap((18+d,23), (12+d,30)); return s.art(PURSE, 10+d, 30)
    if s.s.kind == 'back': s.strap((17,23), (10,30)); return s.art(PURSE, 6, 30)
    a, b, p = s.at['bag']; s.strap(a, b); s.art(PURSE, *p)
def wings(s):                                                       # 앞모습은 몸 뒤(wings_back), 옆·뒤·쪼그림은 등 위
    if s.k in SIDE: s.art(WING, 2 + SIDE[s.k], 22)
    elif s.s.kind == 'back': s.art(WING, 3, 22); s.art(WING, 15, 22, flip=True)
    elif s.s.kind == 'crouch': s.art(WING, *s.at['wing'])
def wings_back(s):
    if s.s.kind in ('front', 'q34'): c, y = s.at['wing']; s.art(WING, c-14, y); s.art(WING, c+7, y, flip=True)
def cat_acc(name):
    im = Image.new('RGBA', (30, 28)); p = lambda x, y, c: im.putpixel((x, y), hx(P[c]))
    if name == 'bell':
        [p(x, 20, 'r') for x in range(7, 17)]; [p(x, 21, 'R') for x in range(8, 16)]
        for x, y, c in ((11,21,'y'),(12,21,'y'),(10,22,'y'),(11,22,'w'),(12,22,'y'),(13,22,'Y'),(11,23,'k'),(12,23,'Y'),(10,21,'k'),(13,21,'k'),(9,22,'k'),(14,22,'k'),(10,23,'k'),(13,23,'k'),(11,24,'k'),(12,24,'k')): p(x, y, c)
    else:
        q = {(8+i, 21+j): c for j, r in enumerate(["bb....bb","bbbBBbbb","bb....bb"]) for i, c in enumerate(r) if c != '.'}
        [p(a+i, b+j, 'k') for a, b in q for i, j in N4 if (a+i, b+j) not in q]; [p(a, b, c) for (a, b), c in q.items()]
    im.save(OUT + f'acc_{name}.png')
def build():
    def draw(fn):
        def f(pose): s = Pen(pose); fn(s); return s.im
        return f
    for n, fn in (('glasses', glasses), ('shades', shades), ('bow', bow), ('flower', flower), ('starpin', starpin), ('scarf', scarf), ('phones', phones), ('bag', bag), ('wings', wings)): sheet(draw(fn), f'acc_{n}.png')
    sheet(draw(wings_back), 'accb_wings.png'); cat_acc('bell'); cat_acc('tie'); import gen_pixel_cat; gen_pixel_cat.build()
