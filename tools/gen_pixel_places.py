#!/usr/bin/env python3
"""도트 버전의 새 장소(편의점·카페·베이커리)와 코스튬. gen_pixel.py 까지 함께 다시 만든다.

    python3 tools/gen_pixel_places.py          # → pixel/assets/*, pixel/stages.json(60판)
    python3 tools/gen_pixel_places.py --art    # 그림만
새 장소를 더하려면 SCENES·OBST·PLACE_THINGS·PALET·PLAN 에 한 묶음씩 넣고 pixel/data.js 의 PLACE 에 이름을 적는다.
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_pixel as g
hx, spr, OL, OUT, C = g.hx, g.spr, g.OL, g.OUT, g.C
W, H, TOP, T = 180, 500, 110, 29
IP = {**C, 'j':'#9ccb68', 'q':'#e4ecf4', 'v':'#c9e3df', 'x':'#efe2cc'}

class Pen:
    def __init__(s, w=W, h=H, oy=TOP, bg=None): s.im = Image.new('RGBA', (w, h), hx(bg) if bg else (0,0,0,0)); s.d = ImageDraw.Draw(s.im); s.oy = oy
    def c(s, c): return hx(c if c[0] == '#' else IP[c])
    def r(s, x, y, w, h, c):
        if w > 0 and h > 0: s.d.rectangle([x, y+s.oy, x+w-1, y+s.oy+h-1], fill=s.c(c))
    def b(s, x, y, w, h, c, hi=None, lo=None):
        s.r(x, y, w, h, OL); s.r(x+1, y+1, w-2, h-2, c)
        if hi: s.r(x+1, y+1, w-2, 1, hi)
        if lo: s.r(x+1, y+h-2, w-2, 1, lo)
    def put(s, im, x, y): s.im.alpha_composite(im, (x, y+s.oy))
    def e(s, x, y, w, h, c): s.d.ellipse([x, y+s.oy, x+w-1, y+s.oy+h-1], fill=s.c(c))
    def shade(s, x, y, w, h, k=(.80,.76,.82)):
        for j in range(y+s.oy, min(y+s.oy+h, s.im.height)):
            for i in range(max(0, x), min(x+w, s.im.width)): q = s.im.getpixel((i, j)); s.im.putpixel((i, j), tuple(int(a*b) for a, b in zip(q, k)) + (255,))
DK = {'r':'R','g':'G','o':'#c46f28','y':'#cfa03a','n':'#b8544c','a':'A','j':'g','p':'n','t':'T','u':'t','w':'W','c':'C','k':'#17131c'}
def bottle(p, x, y, c, h=9): p.r(x+1, y, 1, 2, 'w'); p.r(x, y+2, 3, h-2, c); p.r(x, y+4, 3, 2, 'c'); p.r(x+2, y+2, 1, h-2, DK[c])
def can(p, x, y, c): p.r(x, y, 4, 7, c); p.r(x, y, 4, 1, 'q'); p.r(x, y+3, 4, 1, 'w'); p.r(x+3, y+1, 1, 6, DK[c])
def bag(p, x, y, c): p.r(x, y+1, 6, 7, c); p.r(x, y, 6, 1, 'w'); p.r(x+1, y+3, 4, 3, 'y' if c != 'y' else 'r'); p.r(x+5, y+1, 1, 7, DK[c])
def loaf(p, x, y, k):
    if k == 0: p.e(x, y, 9, 6, 't'); p.e(x, y, 9, 5, 'u'); [p.r(x+2+i*2, y+1, 1, 2, 'c') for i in range(3)]
    elif k == 1: p.b(x, y-1, 9, 8, 'u', '#f3cb8c', 't'); p.r(x+2, y+1, 5, 3, 'c')
    elif k == 2: p.e(x, y-1, 8, 7, 't'); p.e(x, y-1, 8, 5, 'u'); p.r(x+3, y, 2, 1, 'w')
    else: [p.r(x+i, y+2-i//4, 1, 4, 'u' if i % 3 else 't') for i in range(11)]
def drop(p, x, y, w): p.shade(x, y, w, 3)

# ═══════════════════════ 장소 배경 ═══════════════════════
def store(p, title=False):
    r = random.Random(11)
    for y in range(120, 390, 15):
        for x in range(0, W, 15): p.r(x, y, 15, 15, r.choice(['#ddd6c6','#dcd4c2','#d8cfbc','#e0d9ca'])); p.r(x, y, 15, 1, '#ece6d8'); p.r(x, y, 1, 15, '#ece6d8'); p.r(x+14, y, 1, 15, '#c2b6a6'); p.r(x, y+14, 15, 1, '#c2b6a6')
    p.r(0, -TOP, W, 230, '#eef0d8')
    for x in range(0, W, 18): p.r(x, -TOP, 1, 230, '#e2e5c8')
    p.r(0, 34, W, 4, '#5fae7c'); p.r(0, 38, W, 3, '#fff9ea'); p.r(0, 41, W, 4, '#f0a03c'); p.r(0, 116, W, 5, '#b9b39a'); p.shade(0, 121, W, 3)
    def fridge(x, w, body, hi, lo, doors, cols):
        p.b(x, 58, w, 64, body, hi, lo); p.r(x+2, 61, w-4, 5, hi); p.r(x+5, 62, w-12, 2, 'w'); dw = (w-3)//doors
        for q in range(doors):
            X = x+2+q*dw; p.b(X, 68, dw-1, 47, '#cfe8ec')
            for k in range(3):
                y = 70+k*14; p.r(X+1, y+12, dw-3, 2, '#9ab4c4'); a, b = cols[(q*2+k) % len(cols)], cols[(q*2+k+1) % len(cols)]
                if k == 1: [can(p, X+2+i*5, y+5, a if i % 2 else b) for i in range((dw-4)//5)]
                else: [bottle(p, X+2+i*4, y+3, a if i % 3 else b) for i in range((dw-4)//4)]
            for k in range(9): p.r(X+3+k, 82-k, 2, 1, '#f2fbfb')
            p.r(X+dw-4, 86, 1, 14, 'w')
        drop(p, x, 122, w)
    fridge(1, 46, '#8fb09a', '#bcd6c0', '#66876f', 2, ['g','o','r','j','y']); fridge(46, 42, '#8b9ad0', '#b7c2ea', '#5f6fa6', 2, ['a','n','y','j']); fridge(87, 22, '#cc5a52', '#ea9088', '#93383c', 1, ['r','o','k'])
    p.b(110, 96, 70, 27, '#a96c3e', '#d0945c', '#7a4a2a'); p.b(109, 92, 72, 6, '#dba05e', '#f3c486'); [p.b(x, 101, 21, 18, '#bd7d4a', '#dba05e') for x in (113, 135, 157)]; [p.r(x+9, 107, 3, 1, 'y') for x in (113, 135, 157)]
    p.b(113, 72, 19, 21, 'd', '#8a8494', 'k'); p.r(116, 75, 8, 4, 'a'); p.r(126, 75, 3, 2, 'r'); p.r(116, 82, 13, 9, 'k'); p.b(119, 85, 7, 6, 'w'); p.r(120, 86, 5, 2, 'T')
    p.b(134, 67, 24, 26, 'k', 'd'); p.r(137, 70, 11, 6, '#8fd8bc'); p.r(151, 70, 4, 3, 'o'); p.r(137, 80, 18, 10, '#17131c'); p.b(142, 84, 8, 7, 'w'); p.r(143, 85, 6, 2, 'T'); [p.b(162, 68+k*4, 8, 5 if k < 5 else 6, 'w', None, 'W') for k in range(6)]
    p.b(114, 48, 22, 13, '#fff9ea', None, 'W'); p.r(117, 51, 9, 2, 'r'); p.r(117, 55, 14, 1, 'W'); p.r(117, 57, 10, 1, 'W')
    drop(p, 0, 167, 74); p.b(-2, 142, 74, 26, '#4f9a78', '#7cc49c', '#37705a'); p.r(-1, 150, 72, 3, '#fff9ea'); p.r(-1, 153, 72, 2, '#f0a03c'); p.b(-2, 134, 78, 10, '#eef0f4', 'w', '#a9b2c4')
    p.b(40, 119, 21, 14, 'k', 'd'); p.r(42, 121, 17, 9, '#8fd8bc'); p.r(44, 123, 8, 1, 'w'); p.r(44, 126, 11, 1, 'w'); p.r(49, 132, 4, 3, 'k'); p.b(6, 122, 24, 13, '#dff2f4', 'w', '#9ab4c4'); [p.e(9+i*7, 126, 6, 6, 'uot'[i]) for i in range(3)]
    p.b(84, 126, 50, 42, '#d9e0ea', '#f4f7fb', '#8b98ac')
    for k in range(3):
        y = 129+k*12; p.r(86, y, 46, 9, '#6d7b92'); p.r(86, y+9, 46, 2, '#f4f7fb'); [bag(p, 88+i*7, y+1, ['r','y','g','o','n','a','j'][(i+k*2) % 7]) for i in range(6)]
    drop(p, 84, 168, 50)
def cafe(p, title=False):
    r = random.Random(5); p.r(0, 118, W, 272, '#8f5f42')
    for y in range(118, 390, 9):
        for k, x in enumerate(range(-((y//9) % 2)*18, W, 36)): c = r.choice(['#93633f','#8a5a3c','#9a6944','#85563a']); p.r(x, y, 36, 9, c); p.r(x, y, 36, 1, '#a97650'); p.r(x+35, y, 1, 9, '#6b4430'); p.r(x+5+k*4 % 20, y+4, 7, 1, '#7a4e36')
        p.r(0, y+8, W, 1, '#6b4430')
    p.r(0, -TOP, W, 190, '#f1e3cc'); [p.r(x, -TOP, 6, 190, '#ecdabf') for x in range(0, W, 12)]; p.r(0, 78, W, 40, '#4f7364'); p.r(0, 76, W, 3, '#d7a566'); [p.b(x, 84, 26, 28, '#587f6f', '#6f9a87', '#3d5b4f') for x in range(-4, W, 29)]; p.r(0, 114, W, 4, '#3d5b4f'); p.shade(0, 118, W, 3)
    # 창밖 거리
    p.b(4, 34, 46, 44, '#7a4a30', '#a86f48'); p.r(7, 37, 40, 38, '#f7d9a4'); p.e(30, 42, 11, 11, '#fff0c4'); p.r(7, 58, 40, 17, '#d79a78')
    for x, h, c in ((8,18,'#b97a68'),(17,25,'#a4685f'),(26,14,'#c88a70'),(35,21,'#b0705f')): p.r(x, 75-h, 9, h, c); [p.r(x+2+i*4, 78-h+j*6, 2, 3, '#ffe9a8') for i in range(2) for j in range(h//7)]
    p.r(26, 37, 2, 38, '#7a4a30'); p.r(7, 55, 40, 2, '#7a4a30')
    # 메뉴판
    p.b(60, 32, 62, 38, '#a86f48', '#d39a64', '#7a4a30'); p.r(63, 35, 56, 32, '#35443e'); p.r(80, 38, 22, 2, '#ffe9a8'); [(p.r(67, 45+k*6, 20+k % 2*4, 1, '#e8efe6'), p.r(108, 45+k*6, 7, 1, '#f2b56a')) for k in range(4)]; p.e(94, 45, 9, 7, '#e8efe6'); p.r(96, 47, 5, 2, '#35443e')
    # 선반 + 컵
    p.b(130, 56, 46, 5, '#c98650', '#eab277'); [(p.b(133+i*8, 49, 7, 7, ['w','#8fb8a4','#e8a070','w','#f0c860'][i])) for i in range(5)]; p.b(130, 36, 46, 5, '#c98650', '#eab277'); p.b(134, 26, 9, 10, '#7a4a30', '#a86f48'); p.b(146, 28, 8, 8, 'c'); p.put(spr(["..g.g..","gLgLgLg",".gGgGg.","..uuu..","..ttt.."]), 158, 28)
    for x in () if title else (30, 91, 152): p.r(x, -TOP, 1, TOP+8, '#5b3a30'); p.put(spr(["...kk...","..kddk..",".kdkkkk.","kdkkkkkk","yyyyyyyy"], pal={**IP,'y':'#ffe08a'}), x-4, 6)
    # 바
    drop(p, 0, 163, 122); p.b(-2, 124, 122, 40, '#a4683f', '#c98650', '#6f432c'); [p.b(x, 130, 26, 28, '#b67748', '#d3965e', '#85532f') for x in (3, 32, 61, 90)]; p.b(-2, 115, 126, 10, '#e9c79a', '#fbe4c0', '#b98a5c')
    p.b(6, 88, 42, 28, '#c9d2d6', '#f2f7f8', '#8494a0'); p.r(9, 91, 36, 5, '#8494a0'); p.e(12, 91, 5, 5, 'w'); p.e(20, 91, 5, 5, 'w'); p.r(36, 92, 6, 2, 'r'); p.r(9, 101, 36, 12, '#4a4654'); [(p.r(x, 100, 7, 3, '#8494a0'), p.r(x+3, 103, 1, 4, '#5f3a2a'), p.b(x, 106, 8, 7, 'w')) for x in (14, 31)]; [p.b(10+i*9, 83, 8, 6, 'w', None, 'W') for i in range(4)]
    p.b(53, 90, 13, 26, 'k', 'd'); p.put(spr(["vvvvvvvvv",".vTtTtTv.","..vTtTv..","...vvv..."], pal={**IP,'v':'#cfe0e4'}), 54, 86); p.r(56, 105, 7, 4, 'd')
    p.b(74, 88, 46, 28, '#e4f1f1', 'w', '#a5bcc0'); p.r(76, 100, 42, 2, '#a5bcc0')
    for i, (c, q) in enumerate((('w','r'),('#8a5638','w'),('p','r'))): p.b(78+i*13, 92, 11, 8, c, q); p.b(78+i*13, 105, 11, 8, ['y','#6f9a5c','w'][i], ['r','w','o'][i])
    # 손님 자리
    drop(p, 126, 138, 22); p.b(134, 122, 4, 17, '#6f432c'); p.b(126, 116, 21, 7, '#d3965e', '#f0bf84'); p.b(131, 107, 8, 8, 'w'); p.r(132, 108, 6, 2, 'T'); p.r(133, 103, 1, 3, 'W'); p.r(136, 102, 1, 3, 'W')
    drop(p, 154, 136, 20); p.b(156, 104, 18, 20, '#6b8f7d', '#8fb8a4', '#476456'); p.b(154, 121, 22, 8, '#7ba18f', '#a5cbb8', '#476456'); [p.b(x, 128, 3, 9, '#6f432c') for x in (156, 171)]
def bakery(p, title=False):
    for y in range(118, 390, 12):
        for x in range(0, W, 12): c = ((x+y-118)//12) % 2; p.r(x, y, 12, 12, '#f0dcc0' if c else '#dba58a'); p.r(x, y, 12, 1, '#faecd6' if c else '#e6b69c'); p.r(x, y+11, 12, 1, '#dcc4a4' if c else '#c68f76')
    p.r(0, -TOP, W, 228, '#fbe3cf')
    for k, y in enumerate(range(-TOP, 116, 8)):
        for x in range(-(k % 2)*10, W, 20): p.r(x, y, 19, 7, '#fbe3cf' if (x*3+y*7) % 5 else '#f6d8c0'); p.r(x+19, y, 1, 8, '#eccbb0')
        p.r(0, y+7, W, 1, '#eccbb0')
    p.r(0, 112, W, 6, '#c98a68'); p.r(0, 112, W, 1, '#e8b292'); p.shade(0, 118, W, 3)
    for i in range(12):                                    # 삼각 깃발
        x = i*16-4; y = 30 + round(3*math.sin(i*1.1)); c = ['r','y','a','p','g'][i % 5]; p.r(x, y-1, 16, 1, 'T')
        for k in range(8): p.r(x+3+k//2, y+k, 10-k//2*2, 1, c)
    # 빵 선반
    p.b(6, 44, 108, 64, '#a96c3e', '#d0945c', '#7a4a2a')
    for k in range(3):
        y = 47+k*20; p.r(9, y, 102, 15, '#7d4c30'); p.b(7, y+15, 106, 4, '#dba05e', '#f3c486')
        for i in range(8): loaf(p, 12+i*12, y+8, (k+i//2) % 4 if k != 1 else (i % 2)*2+1)
    p.b(40, 36, 40, 12, '#fff6e4', None, 'C'); p.r(45, 40, 14, 3, 'r'); p.r(62, 40, 12, 1, 't'); p.r(62, 43, 9, 1, 't')
    # 오븐
    drop(p, 122, 120, 54); p.b(122, 48, 54, 72, '#c4cad2', '#eef2f6', '#8a94a2'); p.b(133, 34, 12, 15, '#a4adb8', '#c4cad2'); p.r(125, 52, 48, 7, '#8a94a2'); [p.e(128+i*9, 53, 5, 5, 'w') for i in range(4)]; p.r(165, 54, 5, 3, 'r')
    for y in (63, 91): p.b(127, y, 44, 24, '#5a4a48', '#8a7670'); p.r(130, y+4, 38, 15, '#e8793a'); p.r(130, y+4, 38, 5, '#ffc65c'); p.r(130, y+16, 38, 1, '#5a4a48'); [loaf(p, 133+i*12, y+10, [0, 2][y > 70]) for i in range(3)]; p.r(131, y+2, 36, 1, 'w')
    # 진열장
    drop(p, 0, 166, 118); p.b(-2, 146, 118, 21, '#e8899a', '#f6b4bc', '#b85c70'); [p.r(x, 149, 5, 15, '#fff1ec') for x in range(3, 114, 13)]; p.b(-2, 116, 118, 31, '#e6f3f2', 'w', '#a5bcc0'); p.r(0, 131, 114, 2, '#a5bcc0'); p.b(-3, 112, 121, 5, '#dba05e', '#f3c486')
    for i in range(7):
        x = 4+i*16; c = ['w','p','y','#8a5638','w','#a8cc86','p'][i]; p.b(x, 121, 13, 10, c, 'w'); p.r(x+5, 118, 3, 3, 'r'); loaf(p, x+1, 138, i % 3)
    for k in range(14): p.r(8+k, 144-k, 2, 1, '#ffffff'); p.r(66+k, 144-k, 2, 1, '#ffffff')
    p.b(140, 126, 26, 5, '#c98650', '#eab277'); [p.b(x, 130, 3, 12, '#8a5630') for x in (142, 161)]; p.b(144, 114, 12, 13, '#f4ead8', 'w', 'C'); p.r(147, 119, 6, 4, 't')
SCENES = {'store': store, 'cafe': cafe, 'bakery': bakery}
RUG = {'store': ('#5fae7c','#fff4d8','#7cc49c'), 'cafe': ('#a4503f','#f3dcb4','#c06a52'), 'bakery': ('#e8899a','#fff1e4','#f4aab4')}
FRAME = {'store': ('#5c9f82','#8fcaae','#3d7560','#2f5f4e'), 'cafe': ('#7a4a30','#a86f48','#54301f','#432619'), 'bakery': ('#d98a70','#f2b498','#a85c48','#8a4638')}
def board(p, k):
    c, hi, lo, edge = FRAME[k]; n = T*5; x, y = 17, 176; p.shade(x-5, y+4, n+12, n+9)
    p.b(x-6, y-6, n+12, n+12, c, hi, lo); p.r(x-6, y+n+5, n+12, 4, OL); p.r(x-5, y+n+5, n+10, 3, edge); p.r(x-1, y-1, n+2, n+2, edge)
for k, fn in SCENES.items():
    p = Pen(); fn(p); t = Pen(); fn(t, True); g.rug(*RUG[k], RUG[k][1]).save(OUT + f'rug_{k}.png')
    t.im.save(OUT + f'bg_title_{k}.png'); board(p, k); p.im.save(OUT + f'bg_{k}.png')

# ═══════════════════════ 타일(장소마다 바닥색만 다르게) ═══════════════════════
PALET = {'store': {'#f6dcae':'#efeadc','#fff2d0':'#fffdf4','#dcb080':'#cfc6b2','#e6c090':'#dcd4c2','#7a4632':'#5f7f70','#fff3d4':'#ffffff','#b98c62':'#9aa79c','#cda27a':'#b4c0b4','#8f6446':'#748478','#a57850':'#87958a'},
         'cafe': {'#f6dcae':'#f0d3a6','#fff2d0':'#fff0d0','#dcb080':'#bb8a58','#e6c090':'#cda070','#7a4632':'#54301f','#fff3d4':'#fffaf0','#e3be8c':'#cb9d6a'},
         'bakery': {'#f6dcae':'#fbe6d6','#fff2d0':'#fff8ee','#dcb080':'#e2b49c','#e6c090':'#eccab6','#7a4632':'#a85c48','#fff3d4':'#ffffff','#b98c62':'#d09a80','#cda27a':'#e0b29a','#8f6446':'#aa705a','#a57850':'#bd866c'}}
for k, m in PALET.items():
    t = Image.open(OUT + 'tiles.png').convert('RGBA'); q = {hx(a): hx(b) for a, b in m.items()}; px = t.load(); [px.__setitem__((x, y), q.get(px[x, y], px[x, y])) for x in range(t.width) for y in range(t.height)]; t.save(OUT + f'tiles_{k}.png')

# ═══════════════════════ 장애물 ═══════════════════════
def ob(h=31): return Pen(29, h, 0)
def crate():
    p = ob(); 
    def bx(x, y, w, h): p.b(x, y, w, h, '#b98248', '#dcae74', '#8a5a30'); p.r(x+w//2-2, y+1, 4, h-2, '#e4c892'); p.r(x+2, y+h-5, 4, 2, '#7a4a2a')
    bx(0, 14, 15, 17); bx(14, 15, 15, 16); bx(6, 0, 17, 15); p.r(20, 23, 6, 4, 'w'); return p.im
def pallet():
    p = ob()
    for y, c in ((0,'#6f8fc0'),(10,'#5f7fb2'),(20,'#5273a6')):
        p.b(0, y, 29, 11, c, '#a5bfe4', '#3a5686'); [p.r(x, y+4, 5, 4, '#33486e') for x in (3, 9, 15, 21)]
    return p.im
def sign():
    p = ob(33)
    for y in range(3, 31): w = 9+(y-3)*18//28; p.r(14-w//2-1, y, w+3, 1, OL); p.r(14-w//2, y, w+1, 1, '#f2c23c' if y < 27 else '#c8922c')
    p.r(9, 2, 11, 1, OL); p.put(spr(["..kk..","..kk..",".kkkk.","k.kk.k","..kkk.",".kk.k.","kk..kk"], outline=False), 10, 8); p.r(7, 21, 16, 1, 'k'); p.r(6, 24, 18, 1, 'k'); p.r(9, 31, 3, 1, OL); return p.im
def chair():
    p = ob(33); p.b(4, 0, 21, 18, '#5f8a78', '#8fb8a4', '#406054'); [p.r(x, 4, 2, 11, '#406054') for x in (9, 14, 19)]; p.b(1, 16, 27, 8, '#79a390', '#a5cbb8', '#406054'); [p.b(x, 23, 5, 10, '#6f432c', '#a4683f') for x in (2, 22)]; return p.im
def sack(c, hi, lo, ic):
    p = ob(32); p.e(0, 6, 29, 26, OL); p.r(1, 14, 27, 17, OL); p.e(1, 7, 27, 24, c); p.r(2, 15, 25, 15, c); p.r(3, 28, 23, 2, lo); p.r(4, 12, 2, 14, hi); p.b(8, 0, 13, 8, c, hi, lo); p.r(9, 6, 11, 2, 'r' if ic == 'bean' else 'T')
    if ic == 'bean': p.e(9, 14, 11, 11, 'w'); p.e(11, 15, 7, 9, 'T'); p.r(14, 16, 1, 7, 'w')
    else: p.r(8, 15, 13, 10, 'w'); p.r(14, 16, 1, 8, 't'); [(p.r(11, 17+i*3, 2, 1, 'u'), p.r(16, 17+i*3, 2, 1, 'u')) for i in range(3)]
    return p.im
def rack():
    p = ob(38); [p.b(x, 0, 4, 38, '#8a94a2', '#c4cad2') for x in (0, 25)]
    for k in range(3): p.b(1, 9+k*12, 27, 5, '#a4adb8', '#dfe4ea'); [loaf(p, 4+i*11, 3+k*12, (i+k) % 3) for i in range(2)]
    return p.im
def cakestand():
    p = ob(33); p.b(11, 22, 7, 8, '#e8899a', '#f6b4bc'); p.b(5, 29, 19, 4, '#e8899a', '#f6b4bc', '#b85c70'); p.b(1, 18, 27, 5, '#f6b4bc', '#fff1ec', '#b85c70'); p.b(5, 8, 19, 11, 'w', 'w', 'W'); p.r(6, 13, 17, 2, 'p'); p.b(8, 1, 13, 8, 'p', 'w', 'n'); p.e(12, -2, 5, 5, 'r'); [p.r(6+i*4, 9, 2, 2, 'r') for i in range(5)]; return p.im
OBST = {'store': [crate, pallet, sign], 'cafe': [chair, lambda: sack('#a87a50','#cfa274','#7a5434','bean'), g.obplant], 'bakery': [lambda: sack('#e9dcc4','#fffaf0','#bfa988','wheat'), rack, cakestand]}
for k, fs in OBST.items(): g.strip([f() for f in fs], 29, 38, f'obs_{k}.png')

# ═══════════════════════ 줍는 물건 24개 ═══════════════════════
PLACE_THINGS = [
 ["....ww....","....ww....","...wwww...","...wwwW...","..wwrwwW..","..wwwwwW..",".wwkkkkwW.",".wwkkkkwW.","wwwkkkkwwW","wwwkkkkwwW"],
 ["...gggg...","...GGGG...","..yyyyyy..",".yywyyyyo.",".yywyyyyo.","..yyyyyo..",".yywyyyyo.",".yyggggyo.",".yyyyyyyo.","..yyyyoo.."],
 ["rrrrrrrrrr","RRRRRRRRRR",".wwwwwwwW.",".wrrrrrwW.",".wryyyrwW.",".wrrrrrwW.","..wwwwwW..","..wwwwwW..","..wwwwWW.."],
 ["..WWWWWW..",".WwwwwwWA.",".tttttttT.",".tccccctT.",".tcTTTctT.",".tccccctT.",".tttttttT.",".tttttttT.",".WWWWWWWA."],
 ["...pppp...","..pwpppn..","..pwpppn..","..ppppnn..","..cccccC..","..cwcccC..","..cccccC..","..ccccCC..","....uu....","....uu...."],
 ["rrrrrrrTTT","ryyyyyrtTt","rywwwyrTTT","rywwwyrtTt","ryyyyyrTTT","rrrrrrrTtT"],
 ["....aa....","..aaaaaa..",".avaaaaaA.","avaaaaaaaA","aa.aatA.aA",".....t....",".....t....",".....t....","...t.t....","...ttt...."],
 ["dddddddd..","dKKKKKKdd.","drrrKKKKdd","dKKKKKKdd.","ddddKKdd..","...dKKd...","...dKKd...","...dddd..."],
 ["...W..W...","....W..W..","wwwwwwww..","wTTTTTTwww","wwwwwwww.w","wwwwwwwwww",".wwwwwwW..","..wwwwW...","WWWWWWWWWW"],
 ["..TTT.....",".TtTTT....","TtTkTTTTT.","TTkTTTtTTT",".TkTTtTkTT","..TTTTkTTT","....TkTTT.","....TTTT.."],
 ["..uuuuuu..",".utuutuut.","uutuutuutu","tttttttttt","uutuutuutu","uutyytuutu","tttyyttttt",".utuutuut.","..uuuuuu.."],
 ["......rr..",".....rrrr.","....wwwwww","..wwwwwwww","wwwwwwwwww","yyyyyyyyyo","rrrrrrrrrR","yyyyyyyyyo","yyyyyyyyyo"],
 ["aaaaaaaaa.","avaaaaaaaA","avyyyyyaaA","avaaaaaaaA","avaaaaaaaA","avaaaaaaaA","AAAAAAAAAA","wwwwwwwwwA","AAAAAAAAAA"],
 ["...rrrr...","..r....r..",".r......r.",".r......r.","rrr....rrr","rRr....rRr","rRr....rRr","rrr....rrr"],
 ["...dddd...",".ddKddddd.","dKdddddddd","dddrrrrddd","dddrwwrddd","dddrwwrddd","dddrrrrddd","ddddddddKd",".dddddKdd.","...dddd..."],
 ["uuuuuuuuuu","uccccccccu","ucrcrcrccu","uccccccccu","ucrcrcgccu","uccccccccu","uuuuuuuuuu"],
 [".tttttttt.","tuuuuuuuut","tuccccccut",".tuccccut.",".tuccccut.",".tuccccut.",".tuuuuuut.",".tttttttt."],
 ["...tuuu...","..uutuuu..",".utuuutut.",".uutututtt","uutu..utut","uuu....uut","tu......ut"],
 ["...pppp...","..pwpypp..",".ppp..ppp.",".pyp..ppn.",".ppp..pyn.",".uppppppu.","..uuuuuu..","...tttt..."],
 [".......uu.","......uuut",".....ucuut","....uuuct.","...ucuut..","..uuuct...",".ucuut....","uuuct.....","uutt......",".tt......."],
 ["..r..r..r.",".rr.rr.rr.","wwwwwwwwww","wwwwwwwwwW","pwwpwwpwwW","yyyyyyyyyo","yyyyyyyyyo","WWWWWWWWWW"],
 ["........tt",".......tT.",".....uut..","....uuuu..","...uuuuX..","..uuuuX...","..uuuX....","..tuX.....",".tT.......","tt........"],
 ["..rrr.....",".rrwrr....",".rrrrr.rr.",".rwrrrrrr.",".rrrrrrr..",".rrwrrr...",".rrrrrr...",".wwwwww...",".wWwWww..."],
 ["...WWWW...","..W.WW.W..",".W..WW..W.",".W..WW..W.",".W..WW..W.","..W.WW.W..","...WWWW...","....tt....","....tt....","....tt...."],
]
ALL = g.TH + [spr(r, pal={**IP, 'K':'#8a8494'}) for r in PLACE_THINGS]
g.strip([g.halo(s) for s in ALL], 16, 16, 'items.png'); g.strip([g.gray(s) for s in ALL], 16, 16, 'items_off.png')

# ═══════════════════════ 코스튬(모자·후드까지 한 벌) ═══════════════════════
ramp = g.ramp
BEAR = ramp('#c98f5c','#b67a48','#96602f','#6b4226'); BUNNY = ramp('#fff6f4','#f6dfe2','#e2b8c0','#a87884'); FROG = ramp('#9ad468','#7dbd50','#5c9a3e','#3d6e30'); DINO = ramp('#7fd0b8','#5fb8a0','#43947f','#2c6a5c'); TUX = ramp('#5c5666','#4a4452','#3a3542','#262230')
WHT = ramp('#ffffff','#f1ece4','#d5cdc6','#94887f'); RED = ramp('#e8695a','#d2524a','#a83c3c','#74282e'); BRW = ramp('#a8704a','#8f5a3a','#734630','#4e2e22'); PUR = ramp('#ab8edb','#8a6ac0','#6f52a6','#4c3878'); SIL = ramp('#f4f7fa','#dde4ea','#b4bfca','#77838f'); INK = g.COAL
SUITS = {  # (소매, 몸통, 바지, 신발, 무늬), 배 색, 머리 모양
 'bear': ((BEAR,)*4 + ('',), '#f0d2a4', 'hood'), 'bunny': ((BUNNY,)*4 + ('',), '#ffffff', 'hood'), 'frog': ((FROG,)*4 + ('',), '#f3f6c8', 'hood'), 'dino': ((DINO,)*4 + ('',), '#fff0c0', 'hood'), 'tux': ((TUX,TUX,TUX,g.WHITE,''), '#fff9ec', 'hood'),
 'baker': ((WHT,WHT,g.DENIM,g.WHITE,'scarf'), None, 'hat'), 'barista': ((g.CREAM,BRW,INK,BRW,'apron'), None, 'hat'), 'fire': ((RED,RED,INK,INK,'uniform'), None, 'hat'), 'astro': ((SIL,SIL,SIL,SIL,'panel'), None, 'hat'), 'wizard': ((PUR,PUR,PUR,INK,'star'), None, 'hat')}
def body(dr, f, k, rows=None):
    of, belly, _ = SUITS[k]; im = g.paint(rows or g.BASE[dr][g.NB+1:] + g.LEGS[dr][f], dr, of, g.NB+1); y0 = g.NB+1; put = lambda x, y, c: im.putpixel((x+1, y-y0+1), hx(c))
    if belly and dr == 'down':
        for y, a, b in ((22,8,11),(23,7,12),(24,7,12),(25,7,12),(26,7,12),(27,8,11)): [put(x, y, belly) for x in range(a, b+1)]
    if belly and dr == 'side': [put(x, y, belly) for y in range(21, 24) for x in range(12, 14)]
    if of[4] == 'scarf' and dr != 'side': [put(x, 21, '#e0604e') for x in range(6, 14)]; [put(9, y, '#c84a44') for y in (22, 23)] if dr == 'down' else None; [put(x, y, '#b9c4d0') for x in (11,) for y in (24, 26)] if dr == 'down' else None
    if of[4] == 'apron' and dr == 'down': [put(x, y, '#fffaf0') for x, y in ((6,21),(13,21),(9,21),(10,21))]; [put(x, 25, '#c98f5c') for x in range(8, 12)]
    if of[4] == 'panel' and dr == 'down': [put(x, y, c) for x, y, c in ((7,24,'#e8695a'),(8,24,'#f0b840'),(9,24,'#5fb8a0'),(7,25,'#77838f'),(8,25,'#77838f'),(9,25,'#77838f'),(11,23,'#4470b4'),(12,23,'#4470b4'))]
    return im
TAILS = {'bear': ["uu","uu"], 'bunny': [".www.","wwwww","wwwww",".www."], 'dino': ["uu...","uuuu.",".uuuu","..uuu"], 'tux': ["..u","..u",".uu","uu."]}
def hood(dr, k):
    r = [list(q) for q in g.head(dr, 'bob')[0][:g.NB+1]]; n = len(r)
    for y in range(n):
        xs = [x for x, c in enumerate(r[y]) if c != '.']
        if not xs: continue
        for x in xs:
            c = r[y][x]; top = sum(1 for q in range(y) if r[q][x] != '.')
            if c in 'hHl' and (dr == 'up' or top < 5 or x-xs[0] < 3 or (dr == 'down' and xs[-1]-x < 3) or (dr == 'side' and x-xs[0] < 7)): r[y][x] = {'h':'1','H':'2','l':'3'}[c]
    return [''.join(q) for q in r]
def ears(im, dr, k, ox, top, P):
    E = {'bear': [".uu.","uppu","uppu",".uu."], 'bunny': [".uu.","uppu","uppu","uppu","uppu","uppu","uuuu"], 'tux': ["uu...","uuu..","uppu.","uppuu"], 'frog': [".uuuu.","uwwwwu","uwkkwu","uwkkwu",".uwwu."]}.get(k)
    if k == 'dino':
        s = spr(["..o..",".ooo.","ooooo"], pal=P)
        for x, y in ({'down': [(6, 2)], 'up': [(7, 2), (7, 8), (7, 14)], 'side': [(8, 1), (3, 4), (0, 10)]}[dr]): im.alpha_composite(s, (ox+x, top+y))
        return
    s = spr(E, pal=P); w = {'down': 18, 'up': 20, 'side': 20}[dr]; y = top + 8 - s.height
    if dr == 'side': im.alpha_composite(s, (ox + (7 if k != 'frog' else 11), y))
    else: a = 1 if k == 'frog' else 2; im.alpha_composite(s, (ox+a, y)); im.alpha_composite(s.transpose(Image.FLIP_LEFT_RIGHT), (ox+w+2-s.width-a, y))
HATS = {
 'baker': (["...wwwwwwwwww...",".wwwwWwwwwWwwww.","wwwwwWwwwwWwwwww","wwwwwwwwwwwwwwwW","wwwwwwwwwwwwwwwW",".wwwwwwwwwwwwwW.","..wwwWwwwwWwwW..","..wwwWwwwwWwwW..","..WWWWWWWWWWWW.."], -4),
 'barista': (["........uu......","....uuuuuuuuu...","..uuvuuuuuuuuuu.",".uuvuuuuuuuuuuuU",".uuuuuuuuuuuuUUU","..UUUUUUUUUUUU.."], 3),
 'fire': (["......rrrrrr......","....rrvrrrrrrr....","...rrvrryyrrrrr...","..rrvrryyyyrrrrr..","..rrrrryyyyrrrrr..","..rrrrrryyrrrrrr..","rrrrrrrrrrrrrrrrrr","RRRRRRRRRRRRRRRRRR"], 2),
 'wizard': (["..........vvv...","........vvvvVV..",".......vlvv..V..","......vlvvv.....","......vlvvvv....",".....vlvvgvv....",".....vlvgsgv....","....vlvvvgvvV...","....vlvvvvvvV...","...GggggggggGG..",".vlvvvvvvvvvvvV.","VVVVVVVVVVVVVVVV"], -4)}
HP = {'baker': {'w':'#fffdf6','W':'#d8cfc4'}, 'barista': {'u':'#8f5a3a','v':'#b8805a','U':'#5f3a28'}, 'fire': {'r':'#d2524a','v':'#f09080','R':'#8a2f34','y':'#ffd23e'}, 'wizard': {'v':'#8a6ac0','V':'#614a94','l':'#ab8edb','g':'#ffd866','G':'#d9953a','s':'#fff6cc'}}
def suit_head(im, dr, k, ox, top):
    a = SUITS[k][0][0]; P = {**g.SKIN, **g.BROWN, '1':a['p'], '2':a['P'], '3':a['q'], 'u':a['p'], 'p':'#f2b8b4' if k != 'bear' else '#f0d2a4', 'w':'#ffffff', 'k':OL, 'o':'#f0a04c'}
    if SUITS[k][2] == 'hood': im.alpha_composite(spr(hood(dr, k), pal=P), (ox, top)); ears(im, dr, k, ox, top, P); return
    im.alpha_composite(spr(g.head(dr, 'twin')[0], pal=P), (ox, top)); w = {'down': 18, 'up': 20, 'side': 22}[dr]
    if k == 'astro':
        cx, cy = ox + w/2 + 1, top + 12.5; q = im.load()
        for y in range(g.FH):
            for x in range(g.FW):
                e = math.hypot((x+.5-cx)/1.04, y+.5-cy)
                if 11.6 < e <= 12.7: q[x, y] = hx(OL)
                elif 10.2 < e <= 11.6: q[x, y] = hx('#ffffff' if x < cx else '#c8d2dc')
                elif e <= 10.2 and dr == 'up': q[x, y] = hx('#eef2f6' if x < cx+4 else '#c8d2dc')
                elif e <= 10.2 and not q[x, y][3]: q[x, y] = hx('#a9d4e6')
        if dr != 'up': [q.__setitem__((int(cx)-7+i, int(cy)-5-i), hx('#ffffff')) for i in range(4)]
        return
    rows, dy = HATS[k]; s = spr(rows, pal=HP[k]); im.alpha_composite(s, (int(ox + 1 + (w - s.width)/2) + 1, top + dy))
def dress(im, dr, f, ox, top, k):
    of, belly, _ = SUITS[k]; P = {'u': of[1]['p'], 'w': '#ffffff'}
    if k in TAILS and dr == 'side': t = spr(TAILS[k], pal=P); im.alpha_composite(t if k != 'dino' else t.transpose(Image.FLIP_LEFT_RIGHT), (ox + {'bear':2,'bunny':0,'dino':0,'tux':1}[k], top + 25))
    im.alpha_composite(body(dr, f, k), (ox, top + g.NB+1))
    if k in TAILS and dr == 'up': t = spr(TAILS[k], pal=P); im.alpha_composite(t, (ox + 11 - t.width//2, top + 26))
for k in SUITS:
    g.sheet(lambda im, dr, f, ox, top: dress(im, dr, f, ox, top, k), f'wear_{k}.png'); g.sheet(lambda im, dr, f, ox, top: suit_head(im, dr, k, ox, top), f'suit_{k}.png', True)
for nm, base, pal in (('mint', 'twin', {'h':'#7cc8bc','H':'#4c968e','l':'#b8ece0','a':'#ffd866','A':'#e59a38'}), ('rose', 'bob', {'h':'#e88fa0','H':'#b85c74','l':'#ffc4cc'})):
    q = {**g.SKIN, **pal}; g.sheet(lambda im, dr, f, ox, top: im.alpha_composite(spr(g.head(dr, base)[0], pal=q), (ox, top)), f'hair_{nm}.png', True); g.sheet(lambda im, dr, f, ox, top: [im.alpha_composite(spr(z, pal=q), (max(0, ox+x), top+y)) for z, x, y in g.head(dr, base)[1]], f'hairb_{nm}.png', True)

# ═══════════════════════ 만세! — 다 닦았을 때(두 장: 서서 / 폴짝) ═══════════════════════
# joy_옷.png: 윗줄 몸, 아랫줄 팔(머리카락 앞에 겹친다) · joy_face.png: 웃는 눈과 입 · joy_cat.png: 작은 고양이
JOY_BODY = ["......SSSSSSSS....","....pqqqppppqqp...","....pqqqqqqqqpP...",".....qqqqqqqqpP...",".....qqqqqqqqpP...",".....qqqqqqqppP...",".....pqqqqqpppP...",".....pqqqqppppP...",".....DDDDDDDDDD..."]
JOY_LEG = [g.DLEG[0], [".....qpppkqppP....","....qpppP.pqppP...","...qpppP...pqppP..","...DDDD.....DDDD..","..PPPPD.....DPPPP.","..DDDD.......DDDD."]]
JOY_ARM = [".ss.....","sss.....","ssS.....","DDD.....","qqpp....",".qqp....",".qqpp...","..qqpp..","..qqppp.","...qqppp","....qppp",".....ppP"]
def joy_arm(arm, pat):
    im = Image.new('RGBA', (10, 14))
    for y, q in enumerate(JOY_ARM):
        for x, c in enumerate(q):
            if c != '.': im.putpixel((x+1, y+1), hx(arm['p'] if c == 'q' and ((pat == 'check' and (x//2 + y//2) % 2) or (pat == 'stripe' and y % 3 == 1)) else '#e0604e' if c == 'q' and pat == 'dot' and (x + y) % 5 == 0 else {**g.SKIN, **arm}[c]))
    return g.ring(im)
JX, JY = g.place('down')
for k, of in [*g.OUTFITS, *((k, v[0]) for k, v in SUITS.items())]:
    o = Image.new('RGBA', (g.FW*2, g.FH*2)); a = joy_arm(of[0], of[4])
    for f in (0, 1):
        rows = JOY_BODY + JOY_LEG[f]; o.alpha_composite(body('down', 0, k, rows) if k in SUITS else g.paint(rows, 'down', of, g.NB+1), (f*g.FW + JX, JY+g.NB+1))
        o.alpha_composite(a, (f*g.FW + JX - 5, g.FH + JY + 10 - f)); o.alpha_composite(a.transpose(Image.FLIP_LEFT_RIGHT), (f*g.FW + JX + 15, g.FH + JY + 10 - f))
    g.save(o, f'joy_{k}.png')
o = Image.new('RGBA', (g.FW, g.FH)); put = lambda x, y, c: o.putpixel((JX+1+x, JY+1+y), hx(g.SKIN.get(c, c)))
for x in (7, 13): [put(x+i, y, 's') for i in (0, 1) for y in (15, 16, 17)]; [put(x+i, y, 'k') for i, y in ((-1,15),(0,14),(1,14),(2,15))]
for y, q in ((17, 'kkkk'), (18, 'kmmk'), (19, '.kk.')): [put(9+i, y, c) for i, c in enumerate(q) if c != '.']
g.save(o, 'joy_face.png')
JC_HEAD = ["..k.....",".kkk....",".kpkhhhh",".kpkkkkk","kkkkkkkw","kkyykkkw","kykkykww","kkkkkkwn",".kkkwwwe",".kkkwwee","..kkwwwn"]
JC_BODY = [["...kkwww","..kkkwww","..kkkwww","..kkkwww","..kkkkww","..kkkkkk","..kkkkdk","..wwwkdk"], ["...kkwww","..kkkwww","..kkkwww","..kkkwww","..kkkkww",".kkkkkkk",".kkk.kkk",".ww....."]]
JC_ARM = [".ww..","wwww.","wwwk.",".kkk.",".kkkk","..kkk","...kk"]; JC_TAIL = ["....ww","...kkw","kkkkk.","kkkk.."]
o = Image.new('RGBA', (56, 26))
for f in (0, 1):
    a = spr(JC_ARM, pal=g.CATP); t = spr(JC_TAIL, pal=g.CATP); c = Image.new('RGBA', (28, 26)); c.alpha_composite(t, (19, 20-f))
    c.alpha_composite(spr(JC_HEAD + JC_BODY[f], True, pal=g.CATP), (5, 4)); c.alpha_composite(a, (0, 12-f)); c.alpha_composite(a.transpose(Image.FLIP_LEFT_RIGHT), (21, 12-f)); o.alpha_composite(c, (28*f, 0))
g.save(o, 'joy_cat.png')

g.save(spr([".....xx.....",".x..xxxx..x.","xxxxxxxxxxxx",".xxxx..xxxx.",".xxx....xxx.","xxx......xxx","xxx......xxx",".xxx....xxx.",".xxxx..xxxx.","xxxxxxxxxxxx",".x..xxxx..x.",".....xx....."], outline=False, pal={**IP, 'x':'#6a3f30'}), 'ic_set.png')   # 설정 톱니

# ═══════════════════════ 스테이지 60판 ═══════════════════════
# (판 범위) → 가장 진한 얼룩, 장애물 수, 제한 시간, 걸음 수 상한
PLAN = {'store': [(4,2,2,0,36),(9,3,2,0,42),(14,4,3,170,46),(20,5,3,160,52)], 'cafe': [(4,3,3,160,42),(9,4,3,150,46),(14,4,4,140,48),(20,5,4,135,54)], 'bakery': [(4,3,4,140,44),(9,4,4,130,48),(14,5,4,120,52),(20,5,5,120,56)]}
def make_stages():
    from gen_studio20 import build, replay_ok, item_spots
    out, sid = [], 21
    for a, (k, plan) in enumerate(PLAN.items(), 1):
        for n in range(1, 21):
            dur, nob, sec, cap = next(q[1:] for q in plan if n <= q[0]); r = random.Random(sid*101)
            while True:
                cells = [(x, y) for x in range(5) for y in range(5) if x+y > 1]; r.shuffle(cells); ob = []
                for c in cells:
                    if len(ob) < nob and all(max(abs(c[0]-o[0]), abs(c[1]-o[1])) > 1 or r.random() < .15 for o in ob): ob.append(c)
                obs = [{'x':x, 'y':y, 'type':i % 3} for i, (x, y) in enumerate(ob)]
                try: grid, path = build(5, obs, dur, r.randrange(10**9))
                except RuntimeError: continue
                v = [grid[y][x] for y in range(5) for x in range(5) if (x, y) not in ob]
                if max(v) == dur and len(path) <= cap and sum(q > 1 for q in v) >= 6: break
            assert replay_ok(grid, obs, {'x':0,'y':0}, path)[0]; spots = item_spots(5, obs, path, n, 3)
            m, f = r.randrange(4), r.random() < .5             # 돌리고 뒤집어 시작 모서리를 바꾼다
            def tr(x, y):
                for _ in range(m): x, y = 4-y, x
                return (4-x, y) if f else (x, y)
            G = [[0]*5 for _ in range(5)]
            for y in range(5):
                for x in range(5): u, w = tr(x, y); G[w][u] = grid[y][x]
            mv = lambda o: {**o, **dict(zip('xy', tr(o['x'], o['y'])))}
            out.append({'id': sid, 'area': a, 'sub': n, 'grid': G, 'start': dict(zip('xy', tr(0, 0))), 'obstacles': [mv(o) for o in obs], 'spots': [mv(s) for s in spots], 'time': sec, 'solution': [list(tr(*c)) for c in path]}); sid += 1
    json.dump(out, open('pixel/stages.json', 'w'), separators=(',', ':')); print('스테이지', len(out), '판, 걸음', min(len(s['solution']) for s in out)-1, '~', max(len(s['solution']) for s in out)-1)
if __name__ == '__main__' and '--art' not in sys.argv: make_stages()
