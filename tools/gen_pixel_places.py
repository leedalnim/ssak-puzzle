#!/usr/bin/env python3
"""도트 버전의 새 장소(편의점·카페·빵집·목욕탕·PC방·꽃집·세탁소·문구점·동물병원)와 코스튬. gen_pixel.py 까지 함께 다시 만든다.

    python3 tools/gen_pixel_places.py          # → pixel/assets/*, pixel/stages.json(180판)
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
def bath(p, title=False):
    for y in range(118, 390, 10):
        for x in range(0, W, 10): c = ['#cfe6ea','#c4dfe6','#d8ecee','#cfe6ea'][(x//10*3 + y//10*5) % 4]; p.r(x, y, 10, 10, c); p.r(x, y, 9, 1, '#e8f5f6'); p.r(x+9, y, 1, 10, '#a9cbd6'); p.r(x, y+9, 10, 1, '#a9cbd6')
    p.r(0, -TOP, W, 228, '#e4f1f2')
    for y in range(-TOP, 116, 12):
        for x in range(0, W, 12): p.r(x, y, 11, 11, '#edf7f7' if (x*5+y*3) % 7 else '#d9ecf0'); p.r(x+11, y, 1, 12, '#cbe0e6'); p.r(x, y+11, 12, 1, '#cbe0e6')
    p.r(0, 83, W, 9, '#5f9fc4'); p.r(0, 83, W, 1, '#8cc4e0'); p.r(0, 91, W, 1, '#3f7ba4'); [(p.r(x+3, 86, 3, 3, '#e4f1f2'), p.r(x+8, 87, 1, 1, '#ffd866')) for x in range(0, W, 12)]; p.r(0, 114, W, 4, '#8fb8c8'); p.shade(0, 118, W, 3)
    # 벽화: 소나무 있는 산과 호수
    p.b(5, 24, 106, 56, '#3f7ba4', '#8cc4e0', '#2f6088'); p.r(8, 27, 100, 50, '#bfe3ee'); p.r(8, 27, 100, 12, '#a8d6e8'); p.e(84, 30, 13, 13, '#fff0b8'); p.e(86, 32, 9, 9, '#ffe08a')
    for cx, top, k, c, hi in ((30, 38, 1.15, '#7fa8c8', '#a8c8dc'), (76, 42, 1.3, '#86b0cc', '#b0cede'), (52, 31, 1.0, '#5f8fb8', '#86b0d0')):
        for y in range(top, 65):
            w = int((y-top)*k)+1; a, b = max(8, cx-w), min(107, cx+w); p.r(a, y, b-a+1, 1, c); p.r(a, y, max(0, min(cx, b)-a-(y-top)//3), 1, hi)
            if y < top+7: p.r(cx-w, y, w*2+1 - (y % 2), 1, '#fbfeff')
    p.r(8, 63, 100, 14, '#6fb8d0'); p.r(8, 63, 100, 1, '#4f98b8'); [p.r(12+i*17 % 90, 66+i*3 % 10, 7+i % 3*2, 1, '#b8e4ee') for i in range(9)]; [(p.r(x+3, y-3, 2, 7, '#7a5040'), [p.r(x-j+3, y-11+j*2+q, 2+j*2, 1, '#4a8a5c' if q else '#6aac70') for j in range(4) for q in (0, 1)]) for x, y in ((11, 67), (20, 71), (96, 68))]
    # 거울과 샤워기
    for x in (124, 143, 162): p.b(x, 50, 15, 25, '#7fa8bc', '#a9cbd6'); p.r(x+2, 52, 11, 20, '#d0ebf2'); [p.r(x+3+i, 64-i, 3, 1, '#f6fdfe') for i in range(8)]; p.r(x+6, 77, 3, 12, '#9ab0bc'); p.r(x+6, 77, 1, 12, '#e4eef2'); p.b(x+4, 88, 7, 5, '#c4d2da', 'w', '#8a9eac'); p.r(x+5, 94, 2, 2, 'r'); p.r(x+8, 94, 2, 2, '#4a88c0')
    p.b(120, 38, 58, 5, '#c98f5c', '#eab277', '#9a6440')
    for x, c, d in ((123, '#f4f0e4', '#d8cfc0'), (134, '#f4b0b8', '#d88894'), (145, '#a8d4e4', '#80b0c8'), (156, '#f4f0e4', '#d8cfc0'), (167, '#ffe0a0', '#e0b870')): p.b(x, 29, 10, 10, c, 'w', d); p.r(x+1, 33, 8, 1, d)
    p.b(120, 100, 62, 8, '#d8e6ea', 'w', '#9ab8c4'); [(p.r(x+1, 92, 3, 2, OL), p.b(x, 93, 5, 8, c, 'w')) for x, c in ((121, '#8cc474'), (139, '#f4a0ac'), (158, '#f0b84c'))]
    # 목욕 의자와 대야
    drop(p, 124, 126, 24); p.b(126, 117, 17, 5, '#f4a0ac', '#ffd0d6', '#cc7484'); p.b(127, 121, 4, 6, '#e48898'); p.b(138, 121, 4, 6, '#e48898'); drop(p, 154, 124, 24); p.b(154, 113, 23, 4, '#ffd866', '#fff0b0'); [p.r(155+k//2, 117+k, 21-k//2*2, 1, '#e8b440' if k > 4 else '#f4c850') for k in range(7)]; p.r(158, 124, 15, 1, OL); [(p.r(154+k//2, 117+k, 1, 1, OL), p.r(176-k//2, 117+k, 1, 1, OL)) for k in range(7)]
    # 큰 탕
    drop(p, 0, 167, 120); p.b(-2, 100, 120, 44, '#8cb8cc', '#d4eaf0'); p.r(-1, 101, 118, 6, '#d4eaf0'); p.r(-1, 106, 118, 1, '#8cb0c0'); p.r(-1, 107, 113, 31, '#6cc0d0'); p.r(-1, 107, 113, 4, '#4fa4b8'); p.r(112, 101, 5, 40, '#c4dfe8'); p.r(111, 107, 1, 31, '#4f98b0')
    for i in range(16): x, y, w = (i*37+5) % 98, 113+(i*11) % 23, 6+i % 3*4; p.r(x, y, w, 1, '#a8e2ea'); p.r(x+2, y+1, w-3, 1, '#8cd4de')
    p.b(-2, 137, 122, 9, '#e4f1f4', 'w', '#a9cbd6'); p.b(-2, 145, 120, 22, '#6fa8c8', '#9accdf', '#4a82a8')
    for x in range(1, 116, 10): p.r(x+7, 147, 1, 18, '#5a92b4'); p.r(x+2, 153, 3, 3, '#d4eaf0')
    p.r(-1, 160, 118, 1, '#5a92b4')
    p.b(48, 90, 20, 15, '#c8b49c', '#e8d8c0', '#9c8870'); p.r(53, 95, 3, 3, OL); p.r(60, 95, 3, 3, OL); p.r(55, 100, 6, 4, OL); p.r(55, 102, 6, 17, '#d8f4f8'); p.r(57, 102, 1, 17, '#a8e2ea'); p.r(51, 118, 14, 3, '#e8fbfc'); p.r(49, 120, 18, 1, '#e8fbfc')
    p.put(spr(["..yyy...", ".yykyy..", "ooyyyy..", "..yyy..y", ".yyyyyyy", ".yyYyyyy", "..yyyyy."], pal={'y':'#ffd23e','Y':'#e8a830','o':'#f08040','k':'#3b2430'}), 80, 116); p.r(79, 125, 12, 1, '#b8ecf0')
    p.b(12, 133, 20, 9, '#fffaf0', 'w', '#d8cfc0'); p.r(15, 134, 2, 7, '#f09090'); p.r(27, 134, 2, 7, '#f09090'); p.b(94, 128, 14, 10, '#d89c64', '#f0c08c', '#a86c40'); p.r(95, 132, 12, 1, '#8a5838')
def pcbang(p, title=False):
    for y in range(118, 390, 16):
        for x in range(0, W, 16): c = ((x+y-118)//16) % 2; p.r(x, y, 16, 16, '#a294c8' if c else '#9486bc'); p.r(x, y, 16, 1, '#b2a6d6' if c else '#a294c8'); p.r(x+15, y, 1, 16, '#8274aa'); [p.r(x+a, y+b, 2, 1, '#b8acd8' if c else '#a89cce') for a, b in ((4, 5), (10, 11))]
    p.r(0, -TOP, W, 230, '#e2d8f2'); [p.r(x, -TOP, 1, 230, '#d0c4e6') for x in range(0, W, 30)]; [p.r(x+1, -TOP, 1, 230, '#eee6f8') for x in range(0, W, 30)]
    p.r(0, 80, W, 38, '#7464a4'); p.r(0, 78, W, 3, OL); p.r(0, 79, W, 1, '#a898d0'); [p.b(x, 84, 28, 28, '#7f6fb0', '#9888c4', '#5c4e8a') for x in range(-6, W, 30)]; p.r(0, 114, W, 4, '#544880'); p.shade(0, 118, W, 3)
    # 조명 줄
    p.r(0, 25, W, 9, '#ecdcf6'); p.r(0, 27, W, 5, OL); p.r(0, 28, W, 3, '#f47cb4'); p.r(0, 29, W, 1, '#ffd0e4'); p.r(90, 28, 90, 3, '#58c8dc'); p.r(90, 29, 90, 1, '#ccf6fa')
    # 네온 간판
    p.b(6, 40, 56, 32, '#3c3260', '#5a4c88', '#2c2448'); neon = {'a':'#ff8cc0', 'b':'#7ce4f0'}
    p.put(spr(["aaaaa...bbbbb", "aaaaaa.bbbbbb", "aa..aa.bb....", "aa..aa.bb....", "aaaaaa.bb....", "aaaaa..bb....", "aa.....bb....", "aa.....bbbbbb", "aa......bbbbb"], outline=False, pal=neon), 11, 45); p.put(spr([".bbbbbbbbbb.", "bbbbbbbbbbbb", "bb.bbbbbbabb", "b...bbbbabab", "bb.bbbbbbabb", "bbbbbbbbbbbb", "bbbb....bbbb", "bbb......bbb"], outline=False, pal=neon), 38, 46); p.r(12, 62, 44, 2, '#ffd866'); p.r(16, 66, 30, 1, '#ff8cc0')
    # 포스터
    p.b(70, 40, 24, 34, '#f8e8c8', 'w'); p.r(72, 42, 20, 20, '#5cb0c8'); p.r(72, 55, 20, 7, '#6fb060'); p.put(spr(["..rr..", ".rrrr.", ".cccc.", "aaaaaa", ".aaaa.", ".k..k."], pal={'r':'#e8695a','c':'#ffd9b0','a':'#4470b4','k':'#3b2430'}), 78, 47); p.r(74, 65, 16, 2, '#e0604e'); p.r(76, 69, 12, 1, '#a08870')
    p.b(98, 40, 24, 34, '#4a3c74', '#6c5a9c'); p.r(100, 42, 20, 22, '#2e2650'); p.put(spr(["y.yy.y", "yyyyyy", ".yyyy.", ".yyyy.", "..yy..", ".oooo."], pal={'y':'#ffd23e','o':'#c4823c'}), 106, 48); p.r(102, 67, 16, 2, '#7ce4f0'); p.r(105, 70, 10, 1, '#c8b8e8')
    # 간식 선반과 라면 조리대
    p.b(128, 38, 50, 37, '#6c4a78', '#8c6898', '#50345c')
    for k in range(2):
        y = 41+k*17; p.r(131, y, 44, 12, '#4c3258'); p.r(129, y+12, 48, 3, '#e8b878'); p.r(129, y+14, 48, 1, '#b07c4c')
        for i in range(5):
            if k: p.b(132+i*9, y+3, 7, 10, ['#e8695a','#f0b840','#e8695a','#6fb060','#f0b840'][i], 'w'); p.r(133+i*9, y+7, 5, 2, 'w')
            else: bag(p, 132+i*9, y+4, ['o','g','r','y','a'][i])
    drop(p, 130, 134, 50); p.b(130, 102, 52, 32, '#a07cb0', '#c4a4d0', '#74548a'); [p.b(x, 109, 22, 21, '#ac8abc', '#ccaed6', '#7c5c92') for x in (133, 156)]; p.b(128, 97, 54, 7, '#f0e4f4', 'w', '#b8a4c4')
    p.b(133, 91, 22, 7, '#4a4658', '#6c6880'); p.r(136, 94, 3, 2, 'r'); p.b(135, 82, 18, 10, '#f0c040', '#ffe48c', '#c08c28'); p.r(137, 82, 14, 3, '#f08848'); [p.r(138+i*4, 83, 2, 1, '#fff0c0') for i in range(3)]; p.r(132, 85, 3, 2, OL); p.r(153, 85, 3, 2, OL); p.r(140, 76, 1, 4, 'w'); p.r(146, 74, 1, 5, 'w'); p.b(162, 80, 15, 18, '#d8e0ea', 'w', '#98a4b8'); p.r(165, 84, 9, 6, '#7ce4f0'); p.r(165, 93, 4, 2, 'r'); p.r(171, 93, 3, 2, 'g')
    # 컴퓨터 자리 세 개
    drop(p, 0, 136, 122); p.b(-2, 109, 124, 9, '#5c5080', '#8474b0', '#40366a'); p.b(-2, 117, 124, 20, '#4a3f70', '#5c5080', '#362c58')
    for n, x in enumerate((3, 43, 83)):
        p.b(x+14, 104, 8, 6, '#38304c'); p.b(x, 82, 36, 24, '#2c2640', '#58507c')
        if n == 0: p.r(x+2, 84, 32, 19, '#8cd0ec'); p.r(x+2, 97, 32, 6, '#7cb85c'); p.r(x+2, 100, 32, 3, '#a87048'); p.r(x+6, 87, 8, 3, 'w'); p.r(x+20, 92, 9, 3, '#d88c4c'); p.r(x+10, 93, 4, 4, '#e8695a'); p.r(x+23, 87, 3, 3, '#ffd23e')
        elif n == 1: p.r(x+2, 84, 32, 19, '#33285c'); [p.r(x+5+i*4, 86+j*4, 3, 3, ['#ff8cc0','#7ce4f0','#ffd866','#8cd884'][(i*3+j*2) % 4]) for i in range(5) for j in range(4) if (i+j*2) % 5]; p.r(x+27, 87, 5, 2, 'w'); p.r(x+27, 91, 5, 2, '#ffd866')
        else: p.r(x+2, 84, 32, 19, '#f6c4b4'); p.e(x+13, 86, 11, 11, '#ff9c7c'); p.r(x+2, 96, 32, 7, '#7c5c9c'); [p.r(x+17-k, 96+k, 3+k*2, 1, '#584078') for k in range(7)]; p.r(x+15, 98, 6, 4, '#e8695a'); p.r(x+4, 86, 7, 1, 'w')
        p.b(x+5, 110, 18, 5, '#38304c'); [p.r(x+7+i*2, 112, 1, 1, ['#ff8cc0','#ffd866','#7ce4f0'][i % 3]) for i in range(7)]; p.b(x+26, 110, 5, 5, 'w')
        c, hi, lo = (('#e8709c','#ffa4c4','#b84c78'), ('#4cb4cc','#8ce0ec','#3488a0'), ('#f0a848','#ffd48c','#c07c2c'))[n]; X = x+5
        drop(p, X+1, 165, 26); p.r(X+12, 156, 2, 7, OL); p.b(X+3, 161, 20, 4, '#4a4260', '#6c6488'); p.b(X+1, 146, 24, 11, '#3c3450', '#5c5478'); p.b(X-2, 138, 5, 13, '#4a4260', '#6c6488'); p.b(X+23, 138, 5, 13, '#4a4260', '#6c6488')
        p.b(X+3, 119, 20, 31, '#3c3450', '#5c5478'); p.r(X+4, 121, 4, 27, c); p.r(X+18, 121, 4, 27, c); p.r(X+4, 121, 1, 27, hi); p.r(X+21, 121, 1, 27, lo); p.b(X+7, 123, 12, 6, c, hi, lo); p.r(X+9, 134, 8, 1, '#5c5478'); p.r(X+9, 139, 8, 1, '#5c5478')
# ── 꽃 뭉치: 잎을 깔고 그 위에 송이를 얹는다
def bunch(p, x, y, w, kind, n=0):
    G1, G2, G3 = '#4f8a50', '#74b060', '#a0d080'
    for i in range(w):
        h = 5 + (i*7+n*3) % 4; p.r(x+i, y+11-h, 1, h, [G1, G2, G2, G1][(i+n) % 4])
        if (i+n) % 5 == 2: p.r(x+i, y+11-h, 1, 2, G3)
    P = {'tulip': (["a.a.a","aaaaa","baaac","bbacc",".ccc."], 5), 'rose': ([".aab.","abbac","abcbc","bacac",".ccc."], 5), 'sun': [["..a.a..",".aaaaa.","aakkkaa",".akkka.","aakkkaa",".aaaaa.","..a.a.."], 6], 'daisy': (["..a..",".aaa.","aakaa",".aaa.","..a.."], 5), 'lav': (["a.","ab","ba","ab","b."], 3), 'hyd': ([".aba.","abaab","baaba","aabac",".cac."], 5)}
    rows, step = P[kind.split('-')[0]]; tone = {'tulip-r': ('#f4707c','#d84c60','#b03850'), 'tulip-y': ('#ffd95c','#f0b43c','#c88828'), 'tulip-p': ('#f8a8c8','#e880a8','#c05c88'), 'rose-r': ('#f07884','#d04a5c','#a03448'), 'rose-w': ('#ffffff','#f4e4dc','#d8c0b8'), 'rose-p': ('#ffc4d4','#f094ac','#c86884'), 'sun': ('#ffcc40','#e8a030','#c07820'), 'daisy': ('#ffffff','#e8e4f0','#ffd050'), 'lav': ('#b498e4','#8c6cc4','#7050a8'), 'hyd': ('#a4c8f4','#7ca0e0','#5878b8')}[kind]
    pal = {'a': tone[0], 'b': tone[1], 'c': tone[2], 'k': '#6b4226' if kind == 'sun' else '#ffc840'}
    q = {}; big = kind == 'sun'
    for r in ((1,) if big else (0, 1)):
        for i in range((w-1)//step + (r == 0) + big):
            X = i*step + (0 if big else (r*step//2) - (r == 0)); Y = (1 if big else -2 + r*4) + (i*5+n+r) % 2 - big*(i % 2)*3
            if X < -2 or X+len(rows[0]) > w+2: continue
            for j, row in enumerate(rows):
                for k, c in enumerate(row):
                    if c != '.': q[X+k, Y+j] = pal[c]
    [p.r(x+a+u, y+b+v, 1, 1, OL) for a, b in q for u, v in ((1,0),(-1,0),(0,-1)) if (a+u, b+v) not in q]
    [p.r(x+a, y+b, 1, 1, c) for (a, b), c in q.items()]
def bucket(p, x, y, kind, n=0, w=17, c=None):
    bunch(p, x+1, y, w-2, kind, n); c = c or ('#c4d0d8','#eef4f6','#8ea0ae')
    p.r(x, y+9, w, 3, OL); p.r(x+1, y+10, w-2, 1, c[1])
    for k in range(9): q = k//4; p.r(x+1+q, y+12+k, w-2-q*2, 1, OL); p.r(x+2+q, y+12+k, w-4-q*2, 1, c[0] if k < 8 else OL); p.r(x+w-4-q, y+12+k, 2, 1, c[2] if k < 8 else OL); p.r(x+3+q, y+12+k, 1, 1, c[1] if k < 8 else OL)
def flower(p, title=False):
    r = random.Random(8)
    for k, y in enumerate(range(118, 390, 10)):
        for x in range(-(k % 2)*10, W, 20): c = r.choice(['#ece2cc','#e4d8be','#f0e8d6','#e8dcc4']); p.r(x, y, 20, 10, c); p.r(x+1, y, 18, 1, '#f8f2e4'); p.r(x+19, y, 1, 10, '#cdbd9c'); p.r(x, y+9, 20, 1, '#cdbd9c'); p.r(x+4+k*3 % 9, y+5, 3, 1, '#d8caac')
    for _ in range(46): x, y = r.randrange(4, 176), r.randrange(172, 386); c = r.choice(['#f8b4c8','#f494b0','#ffd8e2']); p.r(x, y, 2, 1, c); p.r(x+1, y+1, 1, 1, c)
    p.r(0, -TOP, W, 228, '#e6f2dc'); [p.r(x, -TOP, 5, 228, '#dbebcf') for x in range(0, W, 10)]
    p.r(0, 84, W, 34, '#fdfaf0'); [(p.r(x, 87, 1, 27, '#dfe2cc'), p.r(x+1, 87, 1, 27, '#ffffff')) for x in range(6, W, 12)]; p.r(0, 82, W, 5, '#f2a0b8'); p.r(0, 82, W, 1, '#ffd0dc'); p.r(0, 86, W, 1, '#c86884'); p.r(0, 113, W, 5, '#dfe2cc'); p.shade(0, 118, W, 3)
    # 창과 줄무늬 차양
    p.b(6, 30, 62, 50, '#fffaf0', '#ffffff', '#d8d0bc'); p.r(9, 33, 56, 43, '#b8e4f2'); p.r(9, 33, 56, 14, '#a4d8ec'); p.r(17, 48, 15, 3, 'w'); p.r(20, 46, 9, 2, 'w'); p.r(46, 52, 13, 3, 'w'); p.r(49, 50, 7, 2, 'w')
    for x in range(56): h = 11+round(3*math.sin(x*.16+1)); p.r(9+x, 76-h, 1, h, '#8cc878'); h = 6+round(2*math.sin(x*.27)); p.r(9+x, 76-h, 1, h, '#6cae60')
    for x, c in ((14,'#f8b4c8'),(22,'#fff9ea'),(29,'#ffd95c'),(43,'#f8b4c8'),(52,'#fff9ea'),(59,'#ffd95c')): p.r(x, 72-(x % 3), 2, 2, c)
    p.r(36, 33, 2, 43, '#fffaf0'); p.r(38, 33, 1, 43, '#8cc0d4'); p.r(9, 56, 56, 2, '#fffaf0')
    p.r(1, 24, 72, 1, OL)
    for i in range(72):
        c = i//8 % 2; b = 13 - (i % 8 in (0, 7)); p.r(1+i, 25, 1, b, '#f07c9c' if c == 0 else '#fffaf0'); p.r(1+i, 25+b-3, 1, 3, '#d45c80' if c == 0 else '#e8dcc8'); p.r(1+i, 25+b, 1, 1, OL)
    p.r(0, 24, 1, 13, OL); p.r(73, 24, 1, 13, OL)
    # 간판
    p.r(84, 25, 1, 12, OL); p.r(105, 25, 1, 12, OL); p.b(77, 36, 36, 24, '#b98250', '#dcac78', '#8a5a34'); p.b(80, 39, 30, 18, '#fff6e4')
    p.put(spr(["r.r.r","rrrrr","rrrrr",".rrr.","..g..","g.g.g","ggggg",".ggg."], outline=False, pal={'r':'#f07c9c','g':'#5c9a54'}), 81, 42); p.r(92, 44, 14, 2, '#7a4a2a'); p.r(92, 48, 10, 1, '#c89868'); p.r(92, 51, 13, 1, '#c89868')
    # 벽 선반과 화분
    for y in (50, 74): p.b(120, y, 60, 5, '#c98f5c', '#eab277', '#9a6440')
    def pot(x, y, c, hi, h=8): p.b(x, y-h, 11, h, c, hi); p.b(x-1, y-h-1, 13, 4, c, hi)
    pot(124, 50, '#d87c58', '#f0a480'); p.put(spr(["..g...g..",".ggL.gLg.","gLgggggLg",".gLgLgLg.","..ggggg.."], pal={'g':'#5c9a54','L':'#98cc78'}), 124, 36)
    pot(143, 50, '#8cc4dc', '#c8e8f4'); p.put(spr(["..g..","..gL.","g.gL.","gLgLg","gLgLg",".ggg."], pal={'g':'#4f8a50','L':'#7cb868'}), 145, 34); p.r(148, 34, 2, 2, '#f494b0')
    pot(162, 50, '#f4d468', '#fff0a8'); p.put(spr([".p.p.p.","ppppppp",".pwpwp.","g.gpg.g",".ggggg."], pal={'g':'#5c9a54','p':'#e880a8','w':'#ffd8e4'}), 163, 35)
    for i, (x, c, d, f) in enumerate(((124,'#f8b4c8','#d87c98','tulip-y'),(137,'#b4dce8','#80b0c4','rose-w'),(150,'#d4c0f0','#a48ccc','lav'),(163,'#c8e4b0','#94bc7c','tulip-r'))): bunch(p, x+1, 57, 9, f, i); p.b(x+1, 65, 9, 9, c, 'w', d)
    # 매달린 덩굴
    for x in (() if title else (90, 104)): pass
    p.r(116, -TOP, 1, TOP+6, '#a08868'); p.b(110, 5, 13, 7, '#d8b080', '#f0d0a0', '#a87c50'); p.put(spr(["..g.gLg.g..",".gLggggLgg.","gLgLggLggLg","g.gg.gg.g.g","g..g..g...g","...g..g...."], outline=False, pal={'g':'#5c9a54','L':'#98cc78'}), 110, 0); [p.r(x, 12, 1, h, '#6cae60') for x, h in ((111,9),(114,5),(118,11),(121,6))]; [p.r(x, y, 2, 2, '#8cc878') for x, y in ((110,14),(112,19),(117,16),(119,21),(121,15))]
    # 계산대: 포장지와 리본
    drop(p, 124, 136, 56); p.b(124, 104, 60, 33, '#f4b4c4', '#ffd8e2', '#cc7c94'); [p.b(x, 110, 25, 22, '#fad0da', '#ffe8ee', '#d890a4') for x in (127, 154)]; p.b(121, 98, 62, 7, '#fffaf0', '#ffffff', '#d8d0bc')
    p.b(125, 90, 24, 9, '#d8a870', '#f0cc9c', '#a87c4c'); p.r(126, 93, 22, 1, '#c08c58'); p.b(146, 91, 6, 7, '#f0dcb8', 'w')
    for x, c, d in ((155,'#f07c9c','#c8547c'),(165,'#7cc4dc','#4c98b4')): p.b(x, 90, 9, 9, c, 'w', d); p.r(x+3, 93, 3, 3, 'w'); p.r(x+4, 94, 1, 1, OL)
    p.r(158, 99, 2, 4, '#f07c9c'); p.r(160, 102, 2, 2, '#f07c9c'); p.r(177, 91, 3, 8, '#c8e8ec'); p.r(176, 91, 1, 8, OL); p.r(176, 90, 4, 1, OL)
    # 꽃 양동이 세 줄
    drop(p, 0, 167, 120)
    for k, (y, row) in enumerate(((93, ['sun','rose-w','tulip-p','lav','rose-r','daisy']), (114, ['tulip-r','hyd','sun','rose-p','tulip-y','lav']), (139, ['rose-p','tulip-y','daisy','tulip-r','hyd','rose-r']))):
        Y = y+17; hh = (14, 18, 11)[k]; p.b(-2, Y, 120, hh, '#c98f5c', '#eab277', '#9a6440'); [p.r(x, Y+3, 1, hh-5, '#a86f44') for x in range(17, 118, 20)]
        for i, f in enumerate(row): bucket(p, 1+i*19 + (k == 1)*0, y-2, f, i+k*2, 18, (None, ('#f8d0a8','#fff0d4','#d09c6c'), ('#a8dcd8','#dcf4f0','#6cb0ac'))[(i+k) % 3])
def machine(p, x, y, c, hi, lo, inside, n):
    p.b(x, y, 29, 35, '#f4f8fa', '#ffffff', '#b4c4cc'); p.r(x+1, y+1, 27, 7, c); p.r(x+1, y+1, 27, 1, hi); p.r(x+1, y+7, 27, 1, lo); p.r(x+3, y+3, 9, 3, 'w'); p.r(x+4, y+4, 5, 1, lo); p.e(x+17, y+2, 5, 5, 'w'); p.r(x+19, y+3, 1, 2, OL); p.r(x+24, y+3, 2, 2, '#ffe08a' if n % 2 else '#8cf0a0')
    p.e(x+4, y+10, 21, 21, OL); p.e(x+5, y+11, 19, 19, '#c8d4dc'); p.e(x+6, y+12, 17, 17, '#eef4f6'); p.e(x+7, y+13, 15, 15, OL); p.e(x+8, y+14, 13, 13, '#7cc4dc')
    for j in range(13):
        for i in range(13):
            if (i-6)**2+(j-6)**2 <= 39:
                if j > 6+math.sin(i*.8+n)*1.3: p.r(x+8+i, y+14+j, 1, 1, inside[(i//4+j//3+n) % len(inside)])
                elif j > 4+math.sin(i*.8+n)*1.3: p.r(x+8+i, y+14+j, 1, 1, '#f4fcfe')
    p.r(x+10, y+16, 3, 1, 'w'); p.r(x+9, y+17, 1, 2, 'w'); p.r(x+23, y+19, 3, 4, OL); p.r(x+24, y+20, 1, 2, 'w')
def laundry(p, title=False):
    for y in range(118, 390, 15):
        for x in range(0, W, 15): c = ((x+y-118)//15) % 2; p.r(x, y, 15, 15, '#f2f6ee' if c else '#a4d8d0'); p.r(x, y, 15, 1, '#ffffff' if c else '#bce6e0'); p.r(x+14, y, 1, 15, '#d4dfd6' if c else '#88c0b8'); p.r(x, y+14, 15, 1, '#d4dfd6' if c else '#88c0b8')
    p.r(0, -TOP, W, 228, '#fdf0c0'); [(p.r(x+(y//10 % 2)*6, y, 2, 2, '#f8e2a0')) for y in range(-TOP, 84, 10) for x in range(3, W, 12)]
    p.r(0, 86, W, 32, '#f6fbf8')
    for y in range(86, 116, 10): [(p.r(x, y, 11, 9, '#ffffff'), p.r(x+11, y, 1, 10, '#d4e6e2')) for x in range(0, W, 12)]; p.r(0, y+9, W, 1, '#d4e6e2')
    p.r(0, 82, W, 5, '#3fa79b'); p.r(0, 82, W, 1, '#8cdcd0'); p.r(0, 86, W, 1, '#2c7c74'); p.r(0, 113, W, 5, '#b8d4d0'); p.shade(0, 118, W, 3)
    # 빨랫줄
    line = lambda x: 27 + round(4*math.sin(min(max(x, 0), W)/W*math.pi)); [p.r(x, line(x), 1, 1, '#8a6a5a') for x in range(W)]
    def hang(rows, x, pal, pegs):
        s = spr(rows, pal=pal); y = line(x+s.width//2); p.put(s, x, y); [(p.r(x+q, y-2, 2, 5, OL), p.r(x+q, y-1, 1, 3, '#ffc85c')) for q in pegs]
    SH = ["aaa.aaa.aaa","aaaabbbaaaa","aaaaaaaaaaa","aaaaaaaaaac","aa.aaaaa.ac","...aaaaa...","...awwwa...","...awwwa...","...aaaaa...","...aaaaa...","...ccccc..."]
    hang(SH, 5, {'a':'#f48c80','b':'#c85c58','c':'#c85c58','w':'#fff4e0'}, (3, 9)); hang([".aaa","waaw",".aaa",".www",".aaa",".aaa","waaa","aaaw","aaww"][0:1]+["aaaa","wwww","aaaa","wwww","aaaa",".aaaa","..aaww","...www"], 25, {'a':'#5cb0d8','w':'#ffffff'}, (2,))
    hang(["aaaaaaaaaaaaaa","abaabaabaabaab","aaaaaaaaaaaaaa","baabaabaabaaba","aaaaaaaaaaaaaa","abaabaabaabaab","aaaaaaaaaaaaaa","baabaabaabaaba","aaaaaaaaaaaaaa","cwcwcwcwcwcwcw"], 38, {'a':'#fff6d8','b':'#ffc85c','c':'#ffc85c','w':'#ffffff'}, (2, 12))
    hang(["...a..a...","...aaaa...","...aaaa...","...bbbb...","..aaaaaa..","..aaaaaa..",".aaaaaaaa.",".awaawaaw.","aaaaaaaaaa","aawaawaawa","aaaaaaaaaa","cccccccccc"], 61, {'a':'#8cc878','b':'#fff4e0','c':'#5c9a54','w':'#fff4e0'}, (3, 7)); hang(["aaaa","aaaa","wwww","aaaa","aaaa",".aaaa","..aaww","...www"], 80, {'a':'#f494b0','w':'#ffffff'}, (2,))
    hang(SH, 94, {'a':'#8c9ce4','b':'#5c6cb8','c':'#5c6cb8','w':'#e4e8ff'}, (3, 9)); hang(["aaaaaaaaa","aaaaaaaaa","aaaa.aaaa","aaaa.aaaa","aaaa.aaaa","aaaa.aaaa","aaac.aaac","aaac.aaac","bbbb.bbbb"], 115, {'a':'#6890b8','c':'#4c7098','b':'#a4c4e0'}, (2, 8)); hang(["aaaaaaaaaaaa","aaaaaaaaaaaa","bbbbbbbbbbbb","aaaaaaaaaaaa","aaaaaaaaaaaa","bbbbbbbbbbbb","aaaaaaaaaaaa","aaaaaaaaaaaa","bbbbbbbbbbbb"], 133, {'a':'#ffffff','b':'#7cd0c4'}, (2, 10)); hang([".a..a.","aaaaaa","aaaaaa",".aaaa.",".aaaa.",".abba.",".aaaa.",".aaaa."], 154, {'a':'#ffc0a0','b':'#f08868'}, (2, 5)); hang(["aaaa","wwww","aaaa","wwww","aaaa",".aaaa","..aaaa","...aaa"], 169, {'a':'#b498e4','w':'#ffffff'}, (2,))
    # 세탁기 두 층
    drop(p, 0, 136, 122); C4 = [('#3fa79b','#8cdcd0','#2c7c74'), ('#f0887c','#ffb8ac','#c0605c'), ('#f4bc4c','#ffe098','#c48c2c'), ('#7c94dc','#b0c0f4','#5468ac')]
    for k, y in enumerate((66, 101)):
        for i in range(4): machine(p, 1+i*28, y, *C4[(i+k*2) % 4], [['#f494b0','#fff4e0','#f07884'],['#8cc878','#ffe08a','#5c9a54'],['#8c9ce4','#c8d0fc','#5c6cb8'],['#ffc85c','#f48c80','#fff4e0']][(i+k) % 4], i+k*3)
    # 세제 선반
    p.b(124, 76, 56, 5, '#c98f5c', '#eab277', '#9a6440'); p.r(128, 81, 2, 4, OL); p.r(172, 81, 2, 4, OL)
    p.b(127, 60, 14, 16, '#5cb0d8', '#a4dcf4', '#3c84ac'); p.r(129, 64, 10, 7, 'w'); p.r(132, 65, 4, 4, '#ffc85c'); p.r(131, 58, 6, 3, OL); p.r(132, 58, 4, 2, '#f07884')
    p.b(144, 63, 10, 13, '#f494b0', '#ffc8d8', '#c0648c'); p.b(146, 59, 6, 5, '#fff4e0', 'w'); p.r(146, 67, 6, 4, 'w'); p.b(157, 65, 9, 11, '#8cd0a0', '#c4f0cc', '#5ca074'); p.b(159, 61, 5, 5, '#fff4e0', 'w'); p.r(159, 69, 5, 3, 'w'); [p.b(168, 72-i*4, 10, 4, c, 'w') for i, c in enumerate(('#ffc85c','#8c9ce4','#f48c80'))]
    # 다림판과 다리미
    drop(p, 126, 139, 50); [p.r(134+i, 113+i, 3, 1, OL) for i in range(26)]; [p.r(160-i, 113+i, 3, 1, OL) for i in range(26)]; [p.r(135+i, 113+i, 1, 1, '#d8e0e4') for i in range(26)]; [p.r(161-i, 113+i, 1, 1, '#d8e0e4') for i in range(26)]
    p.r(125, 106, 55, 8, OL); p.r(123, 108, 3, 4, OL); p.r(124, 107, 56, 6, '#7cd0c4'); p.r(125, 107, 55, 2, '#b4ece2'); [p.r(x, 110, 2, 2, '#fff4e0') for x in range(129, 178, 8)]
    p.put(spr(["....rrrrr...","...rr...rr..","..rr.....rr.",".rrrrrrrrrr.","rrrrrwrrrrrr","ssssssssssss","SSSSSSSSSSSS"], pal={'r':'#f07884','w':'#ffe08a','s':'#eef4f6','S':'#a8b8c4'}), 128, 99); [p.r(x, y, 2, 1, 'w') for x, y in ((143, 97), (146, 94), (142, 92))]
    p.b(152, 98, 22, 9, '#fff4e0', 'w', '#d8c8a8'); p.r(153, 101, 20, 1, '#8c9ce4'); p.b(154, 91, 18, 8, '#f494b0', '#ffc8d8', '#c0648c'); p.r(162, 92, 2, 6, '#fff4e0')
    # 빨래 바구니와 접는 탁자
    drop(p, 0, 167, 122); p.b(-2, 143, 124, 7, '#dcaa70', '#f8d4a0', '#a87844'); p.b(0, 149, 120, 18, '#c08850', '#dcaa70', '#8c5c34'); [p.b(x, 152, 26, 12, '#cc9860', '#e4b880', '#9c6c3c') for x in (4, 33, 62, 91)]
    for x, cs in ((5, ('#f48c80','#fff4e0','#5cb0d8')), (30, ('#8cc878','#ffc85c')), (100, ('#b498e4','#ffffff','#7cd0c4','#f494b0'))):
        for i, c in enumerate(cs): p.b(x+i % 2, 138-i*5, 20, 6, c, 'w'); p.r(x+13+i % 2, 139-i*5, 1, 4, OL)
    for k in range(13): q = k//5; p.r(57+q, 131+k, 36-q*2, 1, OL); p.r(58+q, 131+k, 34-q*2, 1, '#e0b478' if k % 4 < 2 else '#c89458'); [p.r(58+q+i, 131+k, 1, 1, '#a87444') for i in range(2 if k % 4 < 2 else 4, 34-q*2, 5)]
    p.put(spr(["....aaaa....ccccc.....bbbb....","..aaaaaaaa.ccccccc..bbbbbbbb..",".aaaaaAaaaaccccCcccbbbbbBbbbb.","aaaaaaAaaaacccCccccbbbbBbbbbbb"], pal={'a':'#8c9ce4','A':'#5c6cb8','c':'#ffffff','C':'#d0d8dc','b':'#f48c80','B':'#c85c58'}), 59, 125); p.r(56, 130, 38, 3, OL); p.r(57, 130, 36, 1, '#f0cc94')
    # 비눗방울
    for x, y, q in ((122, 50, 9), (109, 56, 6), (60, 54, 7), (20, 57, 5), (152, 48, 5), (174, 96, 6), (118, 92, 7)): p.e(x, y, q, q, '#8cd0e4'); p.e(x+1, y+1, q-2, q-2, '#dff6fa'); p.r(x+2, y+2, 2 if q > 6 else 1, 1, 'w'); p.r(x+q-3, y+q-3, 1, 1, '#f8c8e0')
def paw(p, x, y, c): p.r(x+1, y+3, 5, 3, c); p.r(x+2, y+2, 3, 1, c); p.r(x, y+1, 1, 2, c); p.r(x+2, y, 1, 1, c); p.r(x+4, y, 1, 1, c); p.r(x+6, y+1, 1, 2, c)
def gacha(p, x, y, c, hi, lo, n=0):          # 뽑기 기계 25×62
    p.b(x+2, y, 21, 5, c, hi, lo); p.b(x, y+4, 25, 25, '#d4eef6', '#ffffff', '#a0ccdc')
    cs = ['#f07c9c', '#ffd050', '#6cc0dc', '#8cc868', '#b498e4', '#f49454']
    for j in range(3):
        for i in range(4 - j % 2):
            X, Y = x+1+i*6+(j % 2)*3, y+10+j*6; k = cs[(i*2+j*3+n) % 6]
            p.r(X+1, Y, 3, 5, k); p.r(X, Y+1, 5, 3, k); p.r(X, Y+3, 5, 1, '#fffaf0'); p.r(X+1, Y+4, 3, 1, '#fffaf0'); p.r(X+1, Y+1, 1, 1, 'w')
    p.r(x+3, y+7, 1, 6, 'w'); p.r(x+5, y+7, 1, 3, 'w')
    p.b(x-1, y+28, 27, 30, c, hi, lo); p.b(x+3, y+32, 19, 9, '#fff6e4', 'w'); p.e(x+9, y+32, 8, 8, OL); p.e(x+10, y+33, 6, 6, '#c4d0d8'); p.r(x+12, y+33, 2, 6, '#7c8898')
    p.b(x+6, y+44, 13, 10, '#4b4660', '#6a6484'); p.r(x+9, y+49, 6, 3, cs[n % 6]); p.r(x+10, y+48, 4, 1, 'w'); p.r(x+1, y+57, 4, 3, OL); p.r(x+20, y+57, 4, 3, OL)
def pens(p, x, y, c, hi, lo, n=0):            # 연필꽂이 13×20
    for i, k in enumerate(('#f4c040', '#f07c9c', '#5cb0d8', '#8cc868')):
        h = (4, 1, 3, 0)[(i+n) % 4]; X = x+1+i*3; p.r(X-1, y+h, 4, 11, OL); p.r(X, y+h+1, 2, 11, k); p.r(X, y+h, 2, 2, '#f8dcb4'); p.r(X, y+h, 1, 1, OL)
    p.b(x-1, y+9, 15, 11, c, hi, lo); p.r(x+1, y+13, 11, 2, 'w')
def stationery(p, title=False):
    p.r(0, 118, W, 272, '#f8e0c8')
    for y in range(118, 390, 20): p.r(0, y, W, 1, '#fff0e0'); p.r(0, y+19, W, 1, '#e4bc9c')
    for x in range(0, W, 20): p.r(x+19, 118, 1, 272, '#e4bc9c')
    for y in range(137, 400, 20):
        for x in range(-1, W+1, 20): [p.r(x-3+abs(j), y+j, 7-2*abs(j), 1, '#e88870' if j < 1 else '#d47460') for j in range(-3, 4)]
    p.r(0, -TOP, W, 228, '#fffcf2'); [p.r(x, -TOP, 1, 228, '#d6e6f4') for x in range(3, W, 8)]; [p.r(0, y, W, 1, '#d6e6f4') for y in range(-TOP+2, 84, 8)]
    p.r(0, 86, W, 32, '#ffe8a8'); [(p.r(x, 87, 1, 27, '#ecc870'), p.r(x+1, 87, 1, 27, '#fff4cc')) for x in range(6, W, 12)]; p.r(0, 82, W, 5, '#f0b040'); p.r(0, 82, W, 1, '#ffdc88'); p.r(0, 86, W, 1, '#b87c24'); p.r(0, 113, W, 5, '#d8a850'); p.shade(0, 118, W, 3)
    # 깃발 줄
    for x in range(W): p.r(x, 14+round(4*math.sin(x/W*math.pi)), 1, 1, '#8a6a5a')
    for i, x in enumerate(range(5, 174, 14)):
        y = 15+round(4*math.sin((x+4)/W*math.pi)); c = ('#f07c9c', '#ffd050', '#6cc0dc', '#8cc868', '#b498e4')[i % 5]
        for j in range(8): q = j//2; p.r(x+q-1, y+j, 11-q*2, 1, OL); p.r(x+q, y+j, 9-q*2, 1, c)
        p.r(x+3, y+8, 3, 1, OL); p.r(x+3, y+2, 2, 2, 'w')
    # 큰 진열장
    drop(p, 0, 136, 122); p.b(0, 34, 119, 103, '#c98f5c', '#eab277', '#9a6440')
    for y in (37, 62, 87, 112): p.b(3, y, 113, 23, '#8f6242', '#7c5236', '#a87650')
    cs = ['#f07c9c', '#5cb0d8', '#ffd050', '#8cc868', '#b498e4', '#f49454', '#fff6e4', '#4c9c94']
    for i in range(9): h = 14+(i*5) % 5; c = cs[i*3 % 8]; p.b(6+i*5, 59-h, 6, h, c, 'w'); p.r(8+i*5, 59-h+4, 2, 3, '#fffaf0')
    p.b(54, 52, 17, 7, '#5cb0d8', '#a4dcf4'); p.b(56, 46, 14, 7, '#f07c9c', '#ffc4d4'); p.r(60, 48, 6, 2, 'w')                # 눕힌 공책
    p.e(76, 40, 15, 15, OL); p.e(77, 41, 13, 13, '#7cc4e8'); p.r(80, 43, 5, 4, '#8cc868'); p.r(84, 47, 4, 4, '#8cc868'); p.r(79, 49, 3, 2, '#8cc868'); p.r(79, 43, 2, 1, 'w'); p.r(82, 54, 3, 3, OL); p.r(79, 57, 9, 2, '#f0b040')
    for i in range(4): h = 17-(i % 2)*3; p.b(94+i*5, 59-h, 6, h, cs[(i*2+1) % 8], 'w')
    for i, (c, a, b) in enumerate((('#f4a8bc', '#ffd8e2', '#cc7890'), ('#8cc8e0', '#c8ecf8', '#5c98b4'), ('#a8d490', '#d4f0c0', '#78a464'))): pens(p, 7+i*18, 65, c, a, b, i)
    for i, c in enumerate(('#f07c9c', '#6cc0dc', '#ffd050')): p.e(62+i*10, 73, 11, 11, OL); p.e(63+i*10, 74, 9, 9, c); p.e(65+i*10, 76, 5, 5, '#fff6e4'); p.r(66+i*10, 78, 3, 2, OL)
    p.b(95, 72, 19, 12, '#fff6e4', 'w', '#d8c4a4'); [p.r(97+i*4, 74, 3, 7, c) for i, c in enumerate(('#e8605c', '#ffd050', '#8cc868', '#5cb0d8'))]
    p.put(spr([".tt.....tt.","tuut...tuut","tutttttttut",".ttttttttt.",".ttkttkttt.",".ttuukuutt.","..tuuuuut..",".rrrrrrrrr.","tttrrrrrttt","tttuuuuuttt",".ttuuuuutt.",".ttt...ttt."], pal={'t':'#c98a58','u':'#f4d4a4','k':OL,'r':'#e8605c'}), 6, 94)
    p.put(spr([".ww....ww.",".wpw..wpw.",".wpw..wpw.",".wwwwwwww.","wwwwwwwwww","wwkwwwwkww","wpwwppwwpw",".wwwwwwww.","..bbbbbb..",".wwwwwwww.",".wwwwwwww.",".www..www."], pal={'w':'#fffaf4','p':'#f8b0c4','k':OL,'b':'#6cc0dc'}), 22, 94)
    p.put(spr(["...aaaa...",".aaaaaaaa.","aakaaaakaa","aaaayyaaaa","aaaaaaaaaa","waaaaaaaaw",".aaaaaaaa.","..yy..yy.."], pal={'a':'#ffd85c','y':'#f0903c','k':OL,'w':'#ffe89c'}), 37, 98)
    p.b(54, 93, 25, 16, '#fff6e4', 'w', '#d8c4a4'); [p.e(56+(i % 4)*5, 95+(i//4)*6, 5, 5, c) for i, c in enumerate(('#e8605c', '#f49454', '#ffd050', '#8cc868', '#5cb0d8', '#7c80d8', '#b498e4', '#6b4a3c'))]
    for i, c in enumerate(('#f07c9c', '#ffd050', '#6cc0dc')): p.b(83+i*10, 95, 11, 14, c, 'w'); p.r(85+i*10, 98, 7, 4, '#fffaf0')
    for i in range(6): [p.b(6+i*18, 130-j*4, 17, 5, cs[(i*3+j*2) % 8], 'w') for j in range(3+(i % 2))]
    # 시계와 포스터
    p.e(124, 30, 21, 21, OL); p.e(125, 31, 19, 19, '#e8605c'); p.e(127, 33, 15, 15, '#fffaf0'); p.r(134, 35, 1, 6, OL); p.r(134, 40, 5, 1, OL); [p.r(x, y, 1, 1, '#b89c8c') for x, y in ((134,34),(140,40),(134,46),(128,40))]
    p.b(150, 28, 25, 31, '#fff6e4', 'w', '#d8c4a4'); p.b(153, 31, 19, 14, '#6cc0dc', '#a8e0f0'); p.put(spr(["..y..",".yyy.","yyyyy",".yyy.","y...y"], pal={'y':'#ffd850'}, outline=False), 159, 34); p.r(155, 48, 15, 2, '#f07c9c'); p.r(155, 52, 11, 1, '#c8a888'); p.r(160, 26, 5, 4, '#f07c9c')
    p.b(124, 56, 21, 21, '#fff0a0', '#fffad0', '#e0c050'); p.r(127, 61, 14, 1, '#d0a840'); p.r(127, 65, 14, 1, '#d0a840'); p.r(127, 69, 9, 1, '#d0a840'); p.r(132, 54, 5, 4, '#e8605c')
    # 뽑기 기계 둘
    drop(p, 122, 137, 57); gacha(p, 125, 79, '#e8605c', '#ff9c90', '#b03c44', 0); gacha(p, 154, 79, '#4c9cd4', '#94d0f4', '#30689c', 3)
    # 앞 계산대: 사탕 병, 바람개비, 연필
    drop(p, 0, 167, 122); p.b(-2, 143, 124, 7, '#f0b84c', '#ffe09c', '#b88428'); p.b(0, 149, 120, 18, '#e8a03c', '#f8c468', '#b07420'); [p.b(x, 152, 26, 12, '#f4b858', '#ffd890', '#c48830') for x in (4, 33, 62, 91)]
    for i, (c, d) in enumerate((('#f07c9c', '#ffd050'), ('#8cc868', '#6cc0dc'), ('#b498e4', '#f49454'))):
        x = 4+i*19; p.b(x, 126, 16, 18, '#dcf2f8', 'w', '#a8ccd8'); p.b(x+1, 122, 14, 5, '#e8605c', '#ff9c90')
        for j in range(3):
            for q in range(4): p.r(x+2+q*3, 131+j*4, 2, 3, (c, d, '#fffaf0')[(q+j) % 3])
        p.r(x+2, 128, 1, 5, 'w')
    p.r(72, 128, 2, 16, OL); p.r(73, 128, 1, 15, '#fff6e4'); p.put(spr(["aa...bb","aaa.bbb",".aaabb.","...o...",".ddccc.","ddd.ccc","dd...cc"], pal={'a':'#f07c9c','b':'#ffd050','c':'#6cc0dc','d':'#8cc868','o':OL}), 68, 120)
    p.b(82, 135, 17, 9, '#fff6e4', 'w', '#d8c4a4'); [p.b(83+i*5, 133, 5, 6, c, 'w') for i, c in enumerate(('#f8a8c0', '#8cd0e8', '#a8d890'))]; pens(p, 103, 124, '#b498e4', '#dcd0fc', '#8468b4', 2)
PUP = ["..tt.......tt..",".tttuuuuuuuttt.","tttuuuuuuuuuttt","tttuuuuuuuttttt","tttukkuuukktttt",".ttukwuuukwtt..","..uuuuuuuuuuu..","..pwwwkkkwwwp..","..wwwwwkwwwww..","...wwwwwwwww...","..rrrrryrrrrr..","..uuuwwwwwuuu..",".uuuuwwwwwuuuu.",".uuuuwwwwwuuuu."]
KIT = ["..t.......t....",".tpt.....tpt...",".tttTtTtTttt...","ttttTtTtTtttt..","ttykttttyktttt.","ttykttttykttt..","TtttttpttttTt..",".ttwwwwwwwtt...","..twwwwwwwt....","..bbbbybbbb....",".ttttwwwtttt...",".tTttwwwttTt.t.",".tTttwwwttTttt."]
BUN = ["..www...www....","..wpw...wpw....","..wpw...wpw....","..wpw...wpw....","..wwwwwwwww....",".wwwwwwwwwww...",".wkkwwwwwkkw...",".wkkwwpwwkkw...",".pwwwwwwwwwp...","..wwwwwwwww....",".wwwwwwwwwww...",".wwwwwwwwwwww..",".wwwwwwwwwwww.."]
HAM = [".uu......uu..",".upuuuuuupu..","..uuwuuwuuu..",".uukwuuwkuuu.",".uuwwppwwuuu.",".pwwwwwwwwpu.",".uwwwwwwwwuu.",".uuwwwwwwuuu.","..uuuwwuuuu.."]
APAL = {'t':'#c08050','T':'#8c5434','u':'#f0c890','w':'#fffaf0','k':OL,'p':'#f8a8b8','r':'#e8605c','y':'#ffd050','b':'#5cb0d8'}
def vet(p, title=False):
    for j, y in enumerate(range(118, 390, 18)):
        for i, x in enumerate(range(0, W, 18)):
            c = (i+j) % 2; p.r(x, y, 18, 18, '#fbf6ea' if c else '#fbd8b0'); p.r(x, y, 18, 1, '#ffffff' if c else '#ffe8cc'); p.r(x+17, y, 1, 18, '#e4d8c0' if c else '#e8b888'); p.r(x, y+17, 18, 1, '#e4d8c0' if c else '#e8b888')
            if not c and (i*3+j*5) % 4 == 0: paw(p, x+5, y+6, '#f4c090')
    p.r(0, -TOP, W, 228, '#d4eaf8'); [paw(p, x+(j % 2)*14, y, '#e8f6fe') for j, y in enumerate(range(-TOP+3, 80, 15)) for x in range(2, W, 28)]
    p.r(0, 86, W, 32, '#fbfeff')
    for y in range(86, 116, 10): [(p.r(x, y, 11, 9, '#ffffff'), p.r(x+11, y, 1, 10, '#d4e2ec')) for x in range(0, W, 12)]; p.r(0, y+9, W, 1, '#d4e2ec')
    p.r(0, 82, W, 5, '#f08c74'); p.r(0, 82, W, 1, '#ffc0a8'); p.r(0, 86, W, 1, '#b85c4c'); p.r(0, 113, W, 5, '#b8ccd8'); p.shade(0, 118, W, 3)
    # 벽: 고양이 그림표, 발바닥 시력표, 십자 간판
    p.b(5, 22, 28, 34, '#fffaf0', 'w', '#d4c8b4'); p.r(5, 21, 28, 3, OL); p.r(6, 22, 26, 1, '#f08c74'); p.put(spr(["b...b....","bbbbb...b","bkbkb...b","bbbbbbbbb",".bbbbbbb.",".b.b.b.b.",".b.b.b.b."], outline=False, pal={'b':'#5c94d0','k':'#fffaf0'}), 14, 29); [p.r(9+i*7, 42, 5, 2, c) for i, c in enumerate(('#f08c74', '#ffd050', '#8cc868'))]; p.r(9, 47, 19, 1, '#c8b8a4'); p.r(9, 50, 14, 1, '#c8b8a4')
    p.b(38, 24, 21, 30, '#fffaf0', 'w', '#d4c8b4'); paw(p, 45, 27, OL); [paw_s(p, x, 36, '#6b4a5c') for x in (43, 50)]; [paw_s(p, x, 43, '#6b4a5c') for x in (41, 46, 51)]; p.r(42, 49, 13, 1, '#8cc868')
    p.e(65, 24, 29, 29, OL); p.e(66, 25, 27, 27, '#58b48c'); p.e(68, 27, 23, 23, '#fffaf0'); p.r(76, 30, 7, 17, '#58b48c'); p.r(71, 35, 17, 7, '#58b48c'); p.r(77, 31, 5, 1, '#94dcb8'); paw(p, 76, 35, '#fffaf0')
    p.b(98, 28, 19, 23, '#c98f5c', '#eab277', '#9a6440'); p.r(101, 31, 13, 17, '#ffe8b8'); p.put(spr(["u..u","uuuu","kuku","wwww"], outline=False, pal=APAL), 105, 36); p.r(103, 44, 9, 4, '#8cc868')
    # 쉬는 칸 여덟
    drop(p, 0, 137, 121); p.b(0, 57, 119, 81, '#f6fafc', '#ffffff', '#b4c8d4')
    cc = [('#ffd8a0', '#f0b060'), ('#f8c0d0', '#e088a4'), ('#c4e4b4', '#8cc078'), ('#c4d4f8', '#8ca4dc')]
    for k in range(2):
        for i in range(4):
            x, y = 2+i*29, 60+k*39; a, b = cc[(i+k*2) % 4]; p.b(x, y, 28, 37, a, '#fff8ec', b); p.r(x+2, y+2, 24, 4, b); p.r(x+2, y+29, 24, 6, b); p.r(x+2, y+29, 24, 1, 'w'); p.b(x+8, y+31, 12, 5, '#fffaf0', 'w'); p.r(x+11, y+33, 6, 1, '#b89c8c')
            who = ((PUP, 0), (KIT, 1), (BUN, 0), (HAM, 0), (KIT, 0), (HAM, 1), (PUP, 1), (BUN, 1))[k*4+i]; pal = dict(APAL)
            if who[1]: pal.update({id(PUP): {'t':'#4b4458','T':'#2f2a3a','u':'#fffaf0'}, id(KIT): {'t':'#8c90a8','T':'#646880','b':'#e8605c'}, id(BUN): {'w':'#d8a878','p':'#fbd8c0'}, id(HAM): {'u':'#d8d4e4'}}[id(who[0])])
            if who[0] is KIT and not who[1]: pal.update({'t':'#f0a050','T':'#c87830'})
            p.put(spr(who[0], pal=pal), x+5, y+28-len(who[0]))
    # 약 선반
    p.b(124, 50, 56, 5, '#c98f5c', '#eab277', '#9a6440'); p.b(124, 74, 56, 5, '#c98f5c', '#eab277', '#9a6440')
    for i, (c, d, h) in enumerate((('#f08c74', '#b85c4c', 13), ('#8cc868', '#5c9848', 10), ('#b498e4', '#8468b4', 15), ('#5cb0d8', '#3880a8', 11))): x = 127+i*13; p.b(x, 50-h, 11, h, c, 'w', d); p.b(x+2, 47-h, 7, 4, '#fffaf0', 'w'); p.r(x+2, 50-h+4, 7, 4, '#fffaf0'); p.r(x+5, 50-h+4, 1, 4, c); p.r(x+3, 50-h+5, 5, 1, c)
    p.b(126, 61, 19, 13, '#fffaf0', 'w', '#d8ccc0'); p.r(134, 63, 3, 9, '#e8605c'); p.r(131, 66, 9, 3, '#e8605c'); p.r(132, 59, 7, 3, OL)
    for i, c in enumerate(('#f8b4c4', '#fffaf0', '#a8dcec')): p.e(148+i*10, 63, 11, 11, OL); p.e(149+i*10, 64, 9, 9, c); p.e(152+i*10, 67, 3, 3, OL)
    # 진찰대: 청진기와 저울
    drop(p, 126, 139, 50); [p.b(x, 110, 5, 29, '#c4d0dc', '#f0f6fa', '#8c9cac') for x in (129, 171)]; p.b(131, 125, 42, 4, '#c4d0dc', '#f0f6fa', '#8c9cac'); p.b(124, 103, 58, 8, '#58b48c', '#a0e4c4', '#388460'); p.r(126, 105, 54, 1, '#c8f4dc')
    p.b(153, 97, 24, 7, '#e4ecf2', 'w', '#a4b4c4'); p.e(159, 87, 12, 12, OL); p.e(160, 88, 10, 10, '#fffaf0'); p.r(165, 90, 1, 4, '#e8605c'); p.r(162, 93, 1, 1, OL); p.r(168, 93, 1, 1, OL)
    p.put(spr(["b.....b......","b.....b..sss.","b.....b.sqqs.","bb...bb.sqqs.",".bbbbb...sss.","...b......b..","...b......b..","...bbbbbbbb.."], pal={'b':'#5c94d0','s':'#a4b4c4','q':'#f4fafc'}), 130, 93)
    # 앞 접수대: 종, 간식 병, 깔때기 쓴 강아지, 이동 가방
    drop(p, 0, 167, 122); p.b(-2, 143, 124, 7, '#fffaf0', '#ffffff', '#d4c8b4'); p.b(0, 149, 120, 18, '#f4a088', '#ffc8b4', '#c06c58'); [p.b(x, 152, 26, 12, '#f8b49c', '#ffd8c8', '#d08470') for x in (4, 33, 62, 91)]; [paw(p, x, 155, '#fffaf0') for x in (13, 42, 71, 100)]
    p.b(4, 126, 15, 18, '#dcf2f8', 'w', '#a8ccd8'); p.b(5, 122, 13, 5, '#f0b040', '#ffdc88'); [p.put(spr(["b.b","bbb","b.b"], outline=False, pal={'b':'#c98a58'}), 5+a, 128+b) for a, b in ((1,1),(6,3),(2,6),(7,8),(1,10))]
    p.b(24, 137, 13, 3, '#ffd050', '#fff0a0'); p.e(25, 130, 11, 11, OL); p.e(26, 131, 9, 9, '#ffd050'); p.r(28, 132, 2, 2, 'w'); p.r(29, 128, 3, 3, OL); p.b(22, 139, 17, 5, '#8c6048', '#b08060')
    p.b(80, 121, 36, 23, '#8cb8e8', '#c4e0fc', '#5c84bc'); p.b(91, 116, 14, 6, '#5c84bc', '#8cb8e8'); p.b(86, 126, 24, 15, '#4b4660', '#38344c'); [p.r(x, 133, 2, 3, '#ffd84c') for x in (92, 101)]; p.r(93, 134, 1, 2, OL); p.r(102, 134, 1, 2, OL); [p.r(x, 127, 1, 13, '#dce8f4') for x in (89, 98, 107)]
    for j in range(20): a = j*7//20; p.r(43+a, 113+j, 31-a*2, 1, OL); p.r(44+a, 113+j, 29-a*2, 1, '#e8f6fc'); p.r(44+a, 113+j, 2, 1, '#ffffff'); p.r(71-a, 113+j, 2, 1, '#b4d4e4')
    p.r(44, 112, 29, 1, OL); p.r(44, 113, 29, 1, '#ffffff'); p.put(spr(PUP[:10], outline=False, pal=APAL), 50, 117); p.put(spr(PUP[10:], pal=APAL), 50, 132); p.r(49, 131, 19, 2, OL); p.r(50, 131, 17, 1, '#e8605c'); p.r(57, 131, 3, 2, '#ffd050')
def paw_s(p, x, y, c): p.r(x, y+1, 4, 2, c); p.r(x, y-1, 1, 1, c); p.r(x+2, y-1, 1, 1, c)
SCENES = {'store': store, 'cafe': cafe, 'bakery': bakery, 'bath': bath, 'pc': pcbang, 'flower': flower, 'laundry': laundry, 'stationery': stationery, 'vet': vet}
RUG = {'store': ('#5fae7c','#fff4d8','#7cc49c'), 'cafe': ('#a4503f','#f3dcb4','#c06a52'), 'bakery': ('#e8899a','#fff1e4','#f4aab4'), 'bath': ('#5f9fc4','#f4fbfc','#9accdf'), 'pc': ('#5c4e8a','#f4c4dc','#8c7cc0'), 'flower': ('#d8688c','#fff4e4','#8cc07c'), 'laundry': ('#3fa79b','#fff8e0','#f8d070'), 'stationery': ('#e8605c','#fff6e0','#7cc0e4'), 'vet': ('#f08c74','#fffaf0','#a4d4b4')}
FRAME = {'store': ('#5c9f82','#8fcaae','#3d7560','#2f5f4e'), 'cafe': ('#7a4a30','#a86f48','#54301f','#432619'), 'bakery': ('#d98a70','#f2b498','#a85c48','#8a4638'), 'bath': ('#5f9fc4','#9accdf','#3f7ba4','#2f6088'), 'pc': ('#7464a4','#a898d0','#544880','#40366a'), 'flower': ('#d8688c','#f4a0b8','#a84468','#843454'), 'laundry': ('#3fa79b','#84d4c8','#2c7c74','#205f59'), 'stationery': ('#f0b040','#ffdc88','#b87c24','#8c5a18'), 'vet': ('#f08c74','#ffc0a8','#b85c4c','#8c4038')}
def board(p, k):
    c, hi, lo, edge = FRAME[k]; n = T*5; x, y = 17, 176; p.shade(x-5, y+4, n+12, n+9)
    p.b(x-6, y-6, n+12, n+12, c, hi, lo); p.r(x-6, y+n+5, n+12, 4, OL); p.r(x-5, y+n+5, n+10, 3, edge); p.r(x-1, y-1, n+2, n+2, edge)
for k, fn in SCENES.items():
    p = Pen(); fn(p); t = Pen(); fn(t, True); g.rug(*RUG[k], RUG[k][1]).save(OUT + f'rug_{k}.png')
    t.im.save(OUT + f'bg_title_{k}.png'); board(p, k); p.im.save(OUT + f'bg_{k}.png')

# ═══════════════════════ 타일(장소마다 바닥색만 다르게) ═══════════════════════
PALET = {'store': {'#f6dcae':'#efeadc','#fff2d0':'#fffdf4','#dcb080':'#cfc6b2','#e6c090':'#dcd4c2','#7a4632':'#5f7f70','#fff3d4':'#ffffff','#b98c62':'#9aa79c','#cda27a':'#b4c0b4','#8f6446':'#748478','#a57850':'#87958a'},
         'cafe': {'#f6dcae':'#f0d3a6','#fff2d0':'#fff0d0','#dcb080':'#bb8a58','#e6c090':'#cda070','#7a4632':'#54301f','#fff3d4':'#fffaf0','#e3be8c':'#cb9d6a'},
         'bakery': {'#f6dcae':'#fbe6d6','#fff2d0':'#fff8ee','#dcb080':'#e2b49c','#e6c090':'#eccab6','#7a4632':'#a85c48','#fff3d4':'#ffffff','#b98c62':'#d09a80','#cda27a':'#e0b29a','#8f6446':'#aa705a','#a57850':'#bd866c'},
         'bath': {'#f6dcae':'#e2f1f4','#fff2d0':'#fafeff','#dcb080':'#a9cbd6','#e6c090':'#c4dfe6','#7a4632':'#3f7088','#fff3d4':'#ffffff','#e3be8c':'#c0dce4','#b98c62':'#94aeb4','#cda27a':'#b0c8cc','#8f6446':'#6c8a94','#a57850':'#809ca4'},
         'pc': {'#f6dcae':'#e4daf4','#fff2d0':'#f8f2ff','#dcb080':'#b0a0d0','#e6c090':'#c8bae0','#7a4632':'#544880','#fff3d4':'#ffffff','#e3be8c':'#c4b4de','#b98c62':'#a08cac','#cda27a':'#b8a4c0','#8f6446':'#7c6690','#a57850':'#8e789c'},
         'flower': {'#f6dcae':'#f0f5e0','#fff2d0':'#fcfff2','#dcb080':'#bccca0','#e6c090':'#d2dfba','#7a4632':'#a84468','#fff3d4':'#ffffff','#e3be8c':'#ccdab2','#b98c62':'#b08c68','#cda27a':'#c6a680','#8f6446':'#86624a','#a57850':'#9c765a'},
         'laundry': {'#f6dcae':'#fbf6de','#fff2d0':'#fffef4','#dcb080':'#b4d0c8','#e6c090':'#d0e4dc','#7a4632':'#2c7c74','#fff3d4':'#ffffff','#e3be8c':'#c8ded6','#b98c62':'#9caaa4','#cda27a':'#b6c4bc','#8f6446':'#70827e','#a57850':'#86968f'},
         'stationery': {'#f6dcae':'#f6f8fc','#fff2d0':'#ffffff','#dcb080':'#c0cee4','#e6c090':'#d4deee','#7a4632':'#b87c24','#fff3d4':'#ffffff','#e3be8c':'#ccd8ea','#b98c62':'#989cb4','#cda27a':'#b4b8cc','#8f6446':'#6c7090','#a57850':'#8488a4'},
         'vet': {'#f6dcae':'#eef6fa','#fff2d0':'#fcffff','#dcb080':'#b4ccd8','#e6c090':'#f4d4bc','#7a4632':'#b85c4c','#fff3d4':'#ffffff','#e3be8c':'#f0ccb0','#b98c62':'#b08c74','#cda27a':'#c8a88c','#8f6446':'#86624a','#a57850':'#9c765a'}}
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
def basins():
    p = ob(36)
    for y, c, hi, lo in ((22, '#6fb4d8','#a8dcf0','#4a88b0'), (13, '#f4a0ac','#ffd0d6','#cc7484'), (4, '#ffd866','#fff0b0','#d8a43c')):
        for k in range(10): p.r(1+k//3, y+3+k, 27-k//3*2, 1, OL); p.r(2+k//3, y+3+k, 25-k//3*2, 1, lo if k > 6 else c); p.r(4+k//3, y+3+k, 2, 1, hi)
        p.r(4, y+13, 21, 1, OL); p.b(0, y, 29, 4, c, hi)
    p.r(3, 5, 23, 1, '#c8902c'); return p.im
def towels():
    p = ob(37); p.b(1, 29, 27, 4, '#c98f5c', '#eab277', '#9a6440'); [p.b(x, 32, 4, 5, '#a86c40') for x in (3, 22)]
    for y, c, d in ((21, '#a8d4e4','#80b0c8'), (13, '#fffaf0','#d8cfc0'), (5, '#f4b0b8','#d88894')): p.b(2+(y//8) % 2, y, 25, 9, c, 'w', d); p.r(4, y+4, 21, 1, d); p.r(22, y+2, 2, 5, d)
    p.put(spr(["..yy..", "ooyyy.", "..yyyy", ".yyyyy"], pal={'y':'#ffd23e','o':'#f08040'}), 10, 0); return p.im
def tub():
    p = ob(34); p.e(0, 2, 29, 12, OL); p.e(1, 3, 27, 10, '#e0b078'); p.e(3, 5, 23, 7, OL); p.e(4, 6, 21, 6, '#7ccad8'); p.r(8, 8, 7, 1, '#d0f2f6')
    for y in range(9, 34): w = 29-(y-9)//8*2; x = (29-w)//2; p.r(x, y, w, 1, OL); p.r(x+1, y, w-2, 1, '#c98f5c' if y < 33 else OL)
    p.e(1, 3, 27, 10, '#e0b078'); p.e(3, 5, 23, 7, OL); p.e(4, 6, 21, 6, '#7ccad8'); p.r(8, 8, 7, 1, '#d0f2f6'); [p.r(x, 14, 1, 18, '#a06c40') for x in (5, 10, 15, 20, 24)]; [(p.r(1+q, y, 27-q*2, 3, '#8a9eac'), p.r(1+q, y, 27-q*2, 1, '#c4d2da')) for y, q in ((17, 1), (26, 2))]; return p.im
def gchair():
    p = ob(38); p.b(3, 32, 23, 5, '#4a4260', '#6c6488'); p.r(13, 26, 3, 7, OL); p.b(1, 20, 27, 9, '#3c3450', '#5c5478'); p.b(5, 0, 19, 24, '#3c3450', '#5c5478'); p.r(6, 2, 4, 20, '#e8709c'); p.r(19, 2, 4, 20, '#e8709c'); p.r(6, 2, 1, 20, '#ffa4c4'); p.b(9, 4, 11, 6, '#e8709c', '#ffa4c4'); p.r(11, 14, 7, 1, '#5c5478'); p.b(0, 13, 5, 11, '#4a4260', '#6c6488'); p.b(24, 13, 5, 11, '#4a4260', '#6c6488'); return p.im
def tower():
    p = ob(37); p.b(3, 0, 23, 37, '#4a4260', '#7c7498', '#322a48'); p.b(6, 3, 17, 5, '#2c2640'); p.r(8, 5, 6, 1, '#7ce4f0'); p.r(19, 5, 2, 1, '#8cd884')
    for y, c, hi in ((9, '#ff8cc0','#ffd0e4'), (22, '#7ce4f0','#d8fafc')): p.b(7, y, 15, 13, '#2c2640'); p.e(9, y+1, 11, 11, c); p.e(11, y+3, 7, 7, '#2c2640'); p.r(14, y+2, 1, 9, hi); p.r(10, y+6, 9, 1, hi); p.r(13, y+5, 3, 3, c)
    return p.im
def ramen():
    p = ob(36); p.b(1, 17, 27, 19, '#e8695a', '#ff9c8c', '#b44a44'); p.r(2, 22, 25, 6, '#fff0c8'); p.r(6, 24, 9, 2, '#e8695a'); p.r(18, 23, 5, 4, '#f0b840'); p.b(3, 13, 23, 5, '#f8e0b0', 'w')
    for x, c, d in ((3, '#f0b840', '#c08c28'), (15, '#6fb060', '#4c8848')): p.b(x, 2, 12, 12, c, 'w', d); p.r(x+2, 6, 8, 4, 'w'); p.r(x+4, 7, 4, 2, 'r'); p.b(x-1, 0, 14, 4, '#f4f0e8', 'w')
    return p.im
def tulips():
    p = ob(38); q = {}; T3 = [".a.a.a.","aaaaaaa","aaaaaab","aaaaabb",".abbbb.","..bbb.."]
    for i in range(27): h = 9 + (i*7) % 6; p.r(1+i, 24-h, 1, h, ['#4f8a50','#74b060','#74b060','#5c9a54'][i % 4])
    for x, y, c, d in ((0,6,'#ffd95c','#e8a030'), (11,4,'#f8a8c8','#dc6c98'), (21,6,'#f4707c','#c84458'), (5,0,'#f4707c','#c84458'), (16,0,'#ffd95c','#e8a030'), (6,10,'#fffaf0','#e0ccc4'), (16,10,'#b498e4','#8460b8')):
        for j, r in enumerate(T3): [p.r(x+i+u, y+j+1+v, 1, 1, OL) for i, k in enumerate(r) if k != '.' for u, v in ((1,0),(-1,0),(0,1),(0,-1))]
        for j, r in enumerate(T3): [p.r(x+i, y+j+1, 1, 1, c if k == 'a' else d) for i, k in enumerate(r) if k != '.']
    p.r(0, 20, 29, 4, OL); p.r(1, 21, 27, 2, '#eef4f6')
    for k in range(14): w = 27-k//4*2; x = 1+k//4; p.r(x, 24+k, w, 1, OL); p.r(x+1, 24+k, w-2, 1, '#c4d0d8' if k < 13 else OL); p.r(x+w-5, 24+k, 4, 1, '#8ea0ae' if k < 13 else OL); p.r(x+3, 24+k, 2, 1, '#eef4f6' if k < 13 else OL)
    p.r(3, 28, 23, 1, '#8ea0ae'); return p.im
def planter():
    p = ob(33); bunch(p, 1, 3, 26, 'hyd', 1); bunch(p, 1, 9, 26, 'rose-p', 2); p.b(0, 17, 29, 15, '#c98f5c', '#eab277', '#9a6440'); p.r(1, 24, 27, 1, '#9a6440'); [p.r(x, 18, 1, 13, '#a86f44') for x in (9, 19)]; p.b(8, 20, 13, 8, '#fff6e4', 'w'); p.r(11, 23, 7, 1, '#7a4a2a'); p.r(11, 25, 5, 1, '#c89868'); [p.r(x, 31, 4, 2, OL) for x in (2, 23)]; return p.im
def topiary():
    p = ob(38); m = {(x, y) for x in range(29) for y in range(24) if (x-14)**2+(y-11.5)**2 <= 128 + 14*math.sin(math.atan2(y-11.5, x-14)*9)}
    for x, y in m: t = ((x-14)*.5+(y-11.5))/11 + ((x*7+y*5) % 5-2)*.12; p.r(x, y, 1, 1, OL if any((x+a, y+b) not in m for a, b in ((1,0),(-1,0),(0,1),(0,-1))) else '#a0d080' if t < -.6 else '#7cb868' if t < .1 else '#5c9a54' if t < .7 else '#4a8048')
    for x, y, c in ((8,6,'#ffc4d4'),(17,4,'#ffffff'),(21,11,'#ffc4d4'),(12,12,'#ffffff'),(6,14,'#f494b0'),(17,18,'#f494b0')): p.r(x-1, y, 3, 1, c); p.r(x, y-1, 1, 3, c); p.r(x, y, 1, 1, '#ffc840')
    p.r(12, 22, 5, 5, OL); p.r(13, 22, 3, 5, '#a86f44'); p.b(4, 25, 21, 5, '#d87c58', '#f0a480', '#b05c40'); p.b(6, 29, 17, 9, '#c86c4c', '#e08c68', '#9c4c38'); return p.im
def washer():
    p = ob(37); machine(p, 0, 0, '#f0887c', '#ffb8ac', '#c0605c', ['#8c9ce4','#fff4e0','#5c6cb8'], 2); p.r(2, 35, 5, 2, OL); p.r(22, 35, 5, 2, OL); return p.im
def basket():
    p = ob(36); p.put(spr(["......aaaa..................","....aaaaaaaa....bbbbb.......","...aaaaaaaaaa.bbbbbbbbb.....","..aaaAaaaaaaabbbbbbbbbbbb...","..aaaAAaaaaabbbbbBbbbbbbbb..",".caaaaAaaaaabbbbBBbbbbddddd.","ccccccaaaaaabbbbBbbbbddddddd","cCcccccccaaabbbbbbbbdddDdddd","cCCcccccccccbbbbbbbddddDDddd","cccccccccccccbbbbddddddddddd"], pal={'a':'#fff6e4','A':'#dcccb8','b':'#f494b0','B':'#c8688c','c':'#5cb0d8','C':'#3c84ac','d':'#ffc85c','D':'#d89838'}), -1, 0)
    p.b(0, 9, 29, 5, '#ecc48c', '#fce0b0', '#b88850')
    for k in range(22): q = k//8; p.r(1+q, 14+k, 27-q*2, 1, OL); p.r(2+q, 14+k, 25-q*2, 1, OL if k == 21 else '#e0b478' if k % 6 < 3 else '#c89458'); [p.r(2+q+i, 14+k, 1, 1, '#a07040') for i in range(2 if k % 6 < 3 else 5, 25-q*2, 6) if k < 21]
    p.r(9, 17, 11, 4, OL); p.r(10, 18, 9, 2, '#7c5434'); return p.im
def rackdry():
    p = ob(38); [p.b(x, 2, 3, 36, '#d8e0e4', '#ffffff', '#98a8b4') for x in (0, 26)]; p.b(0, 0, 29, 4, '#d8e0e4', '#ffffff', '#98a8b4'); p.b(1, 33, 27, 3, '#d8e0e4', '#ffffff')
    p.b(4, 3, 11, 24, '#ffffff', '#ffffff', '#c8d4d8'); [p.r(5, y, 9, 2, '#7cd0c4') for y in (8, 13, 18, 23)]; p.b(14, 3, 11, 19, '#f8b0c4', '#ffd8e2', '#d07c98'); [p.r(x, y, 2, 2, '#fff6e4') for x, y in ((16,7),(21,10),(17,13),(21,16))]
    for x in (6, 11, 16, 21): p.r(x, 0, 3, 6, OL); p.r(x+1, 1, 1, 4, '#ffc85c')
    return p.im
def pencup():
    p = ob(38)
    for x, y, c, d, hi in ((3, 4, '#f0b840', '#c88c28', '#ffe08c'), (9, 0, '#e8605c', '#b43c44', '#ff9c94'), (15, 3, '#5cb0d8', '#3880a8', '#a4dcf4'), (21, 1, '#8cc868', '#5c9848', '#c0ec9c')):
        p.r(x-1, y+4, 7, 26, OL); p.r(x, y+6, 5, 24, c); p.r(x, y+6, 1, 24, hi); p.r(x+4, y+6, 1, 24, d)
        for j, w in enumerate((1, 1, 3, 3, 5, 5)): p.r(x+2-w//2-1, y+j, w+2, 1, OL); p.r(x+2-w//2, y+j, w, 1, c if j < 2 else '#f8dcb4')
        p.r(x+2, y-1 if y else 0, 1, 1, OL)
    p.b(0, 17, 29, 21, '#f8a8bc', '#ffd8e2', '#cc7890'); p.r(1, 21, 27, 2, '#fffaf0'); p.r(1, 33, 27, 2, '#fffaf0'); p.r(24, 18, 3, 19, '#e48ca4'); p.r(3, 19, 2, 16, '#ffe8ee'); p.put(spr(["..y..",".yyy.","yyyyy",".yyy.",".y.y."], pal={'y':'#ffd850'}), 11, 24); return p.im
def booktower():
    p = ob(36)
    for y, x, w, h, c, hi, lo in ((26, 0, 29, 10, '#5c94d0', '#a4ccf4', '#3c6ca4'), (17, 2, 26, 10, '#f0b040', '#ffdc88', '#b87c24'), (9, 0, 27, 9, '#e8605c', '#ff9c94', '#b03c44'), (1, 3, 24, 9, '#8cc868', '#c4eca4', '#5c9848')):
        p.b(x, y, w, h, c, hi, lo); p.r(x+w-7, y+2, 6, h-4, '#fffaf0'); p.r(x+w-7, y+h//2, 6, 1, '#d8c8b4'); p.r(x+w-8, y+1, 1, h-2, lo); p.r(x+4, y+3, 8, 2, '#fffaf0')
    return p.im
def capsule():
    p = ob(38); q = Pen(29, 64, 0); gacha(q, 2, 0, '#e8605c', '#ff9c90', '#b03c44', 1)
    p.im.alpha_composite(q.im.crop((0, 0, 29, 27)), (0, 0)); p.b(1, 25, 27, 12, '#e8605c', '#ff9c90', '#b03c44'); p.b(4, 27, 10, 8, '#fff6e4', 'w'); p.r(6, 30, 6, 2, '#8c9cac'); p.r(8, 28, 2, 6, '#8c9cac'); p.b(16, 27, 10, 8, '#4b4660', '#6a6484'); p.r(18, 31, 6, 3, '#ffd050'); p.r(19, 30, 4, 1, 'w'); p.r(3, 36, 4, 2, OL); p.r(22, 36, 4, 2, OL); return p.im
def carrier():
    p = ob(34); p.r(8, 0, 13, 6, OL); p.r(9, 1, 11, 2, '#5c84bc'); p.im.paste((0, 0, 0, 0), (11, 3, 18, 5)); p.b(0, 5, 29, 29, '#8cb8e8', '#c4e0fc', '#5c84bc'); p.r(1, 14, 27, 1, '#5c84bc'); p.r(1, 15, 27, 1, '#c4e0fc'); p.b(4, 10, 21, 20, '#4b4660', '#38344c')
    p.put(spr(["t.......t","tt.....tt","ttttttttt","tyktttykt","tyktttykt","tttwpwttt","ttwwwwwtt",".twwwwwt."], pal={'t':'#f0a050','y':'#ffe870','k':OL,'w':'#fffaf0','p':'#f8a8b8'}), 9, 18)
    [p.r(x, 11, 1, 18, '#dce8f4') for x in (8, 14, 20)]; p.r(5, 20, 19, 1, '#dce8f4'); return p.im
def scratcher():
    p = ob(38); p.b(1, 31, 27, 7, '#f8c0d0', '#ffe4ec', '#cc88a0'); p.b(9, 7, 11, 25, '#e8c890', '#fce8bc', '#b89058'); [p.r(10, y, 9, 1, '#b89058') for y in range(11, 31, 3)]; p.b(2, 2, 25, 7, '#f8c0d0', '#ffe4ec', '#cc88a0'); p.r(24, 9, 1, 7, OL); p.e(21, 15, 7, 7, OL); p.e(22, 16, 5, 5, '#6cc0dc'); p.r(23, 17, 2, 1, 'w'); p.put(spr(["m...m","mm.mm",".mmm."], pal={'m':'#cc88a0'}, outline=False), 5, 33); return p.im
def feedbag():
    p = ob(36); p.b(2, 4, 25, 32, '#f0b04c', '#ffdc94', '#b87c28'); p.r(2, 1, 25, 5, OL); [p.r(3+i*4, 2, 3, 3, '#ffdc94') for i in range(6)]; p.r(23, 6, 3, 29, '#d89438'); p.r(4, 6, 2, 28, '#ffdc94'); p.e(6, 10, 17, 17, OL); p.e(7, 11, 15, 15, '#fffaf0'); paw(p, 11, 15, '#e88050'); p.b(7, 28, 15, 6, '#e8605c', '#ff9c94'); p.r(10, 30, 9, 1, '#fffaf0'); return p.im
OBST = {'store': [crate, pallet, sign], 'cafe': [chair, lambda: sack('#a87a50','#cfa274','#7a5434','bean'), g.obplant], 'bakery': [lambda: sack('#e9dcc4','#fffaf0','#bfa988','wheat'), rack, cakestand], 'bath': [basins, towels, tub], 'pc': [gchair, tower, ramen], 'flower': [tulips, planter, topiary], 'laundry': [washer, basket, rackdry], 'stationery': [pencup, booktower, capsule], 'vet': [carrier, scratcher, feedbag]}
for k, fs in OBST.items(): g.strip([f() for f in fs], 29, 38, f'obs_{k}.png')

# ═══════════════════════ 줍는 물건 72개 ═══════════════════════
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
 # 목욕탕: 때수건, 고무 오리, 바가지, 삶은 달걀, 식혜, 양머리 수건, 목욕 의자, 샴푸
 [".jgjgjgj..",".gjgjgjgj.",".jgjgjgjg.",".gjgjgjgj.",".jgjgjgjg.",".gjgjgjgj.",".jgjgjgjg.",".wwwwwwww.",".jjjjjjjj."],
 ["...yyy....","..ykyyy...","oooyyyy...","..oyyyy...","...yyy...y",".yyyyyyyyy","yyyooyyyyy","yyyyooyyyo",".yyyyyyyo.","..oooooo.."],
 [".........T","........Tt",".uuuuuuTt.","uttttttut.","uaaaaaatu.","uuuuuuuut.",".uuuuuut..",".ttttttt..","..TTTTT..."],
 ["...www....","..wwwww...",".wwyyyww..",".wyyoyyw..","wwyooyyww.","wwyyyyyww.","wwwyyywww.",".wwwwwwW..","..wwwWW..."],
 [".......r..","......r...",".wwwwrwww.","wccccrcccw","wcwccccwcW","wccwcwcccW",".ucccccct.",".utttttt..","..uuuut..."],
 [".ww....ww.","wWWwwwwWWw","WwwWwwWwwW","WwWWwwWWwW","wWwwwwwwWw",".wwWWWWww.",".ww....ww."],
 ["pppppppppp","pwwwppppnn","pppnnnpppn","nnnnnnnnnn",".pp....pn.",".pp....pn.",".pp....pn.",".nn....nn."],
 ["...WWWW...","...W......","...ww.....","..jjjjj...",".jLjjjjg..",".jwwwwwg..",".jwggwwg..",".jwwwwwg..",".jjjjjjg..",".ggggggg.."],
 # PC방: 게임 패드, 콜라, 핫도그, 감자튀김, 마우스, 키보드, 회원 카드, 트로피
 [".aa....aa.","aaaaaaaaaa","awaaaaaraa","wwwaaaayag","awaakkaaaa","aaaaaaaaaA","aaaAAAAaaA","aaA....AaA",".A......A."],
 ["......r...",".....rr...",".....r....","..wwwwwww.","..rrrrrrR.","..rwwrrrR.","..rrwwwrR.","..rrrrwrR.","...rrrrR..","...wwwwW.."],
 [".......uu.",".....uurru","....urryru","...urryru.","..uryrru..",".uryrru...","urryru....","urrru.....",".uuu......"],
 ["..y.y..y..",".yy.yy.yy.",".yyyyoyyy.",".yoyyoyoy.","ryyyyyyyyr","rrryyyyrrr","rrrrrrrrrR",".rrwwwrrR.",".rrrrrrrR.","..rrrrRR.."],
 ["....dd....",".....d....","..wwwwww..",".wwwaawww.",".wwwaawwW.",".wwwwwwwW.",".aawwwwaA.",".aaawwaaA.","..aaaaaA..","...AAAA..."],
 ["kkkkkkkkkk","kpkakykgkk","kkkkkkkkkk","kwkwkwkpkk","kkkkkkkkkk","kakwwwwkyk","kkkkkkkkkk"],
 ["aaaaaaaaaa","aAAAAAAAAa","aaaaaaaaaa","awwwaaaaaa","awkwayyyya","awwwaaaaaa","aaaaayyaya","AAAAAAAAAA"],
 ["yyyyyyyyyy","y.ywyyyo.o","y.ywyyyo.o",".yywyyyoo.","...yyyo...","....yo....","....yo....","...yyyo...","..TTTTTT..","..TTTTTT.."],
 # 꽃집: 튤립, 씨앗 봉투, 해바라기, 꼬마 선인장, 모종삽, 리본, 꽃다발, 꿀단지
 ["..1.11.1..","..111111..","..131112..","..131122..","...1122...","....gg....",".j..gg..j.",".jj.gg.jj.","..jjggjj..","...jggj..."],
 [".cccccccc.",".CCCCCCCC.",".jjj11jjg.",".jj1331jg.",".j13yy31g.",".jj1331jg.",".jjj11jjg.",".jjjggjjg.",".cwwwwwcg.",".CCCCCCCC."],
 ["..y.yy.y..",".yyyyyyyy.","yyTTTTTTyy",".yTtTTtTy.","yyTTtTTTyy","yyTtTTtTyy",".yTTTTTTy.","yyyyyyyyyy",".y.yggy.y.","....gg...."],
 ["....11....","...1331...","....jg....",".j.jLjg.j.",".jgjjLg.g.","..jjLjggg.","...jjLg...",".rrrrrrrR.","..rrrrrR..","..rrrrRR.."],
 [".......11.","......1112",".....11122","....kk122.","...wWk....","..wwwWW...",".wqwwWW...",".wqwWWA...",".wwWWA....","..AAA....."],
 [".11....11.","1331..1331","1132112311","1122332211","1132112311","1331..1331",".11.11.11.","...12.12..","..12...12.",".12.....2."],
 ["..11.yy...",".1331yyyww","11311yyoww",".y11gg1331","yyyjgg1131",".wwjjgg11.",".wwwwwwwW.","..wwwwwW..","...1111...","...wwwW..."],
 ["..tttttt..",".tttttttT.","..uuuuuT..",".yyyyyyyo.","yywyyyyyoo","ywyccccyyo","ywycTTcyyo","yyyccccyoo",".yyyyyyoo.","..oooooo.."],
 # 세탁소: 짝 잃은 양말, 빨래집게, 세제, 옷걸이, 다리미, 빨래 바구니, 실과 바늘, 동전 지갑
 ["..wwwwww..","..444444..","..wwwwww..","..444444..","..wwwwww..","..4444444.","..wwwwwwww","...4444411","....444411",".....44411"],
 ["..uu..tt..","..uu..tt..","..uu..tt..",".AWWWWWWA.",".AWuuttWA.",".AWWWWWWA.","..uuuttt..","..uu..tt..","..uu..tt..","..u....t.."],
 ["....11....","...1111...",".44444444.",".4wwwwww5.",".4wwyyww5.",".4wyyyyw5.",".4wwyyww5.",".4wwwwww5.",".44444445.",".55555555."],
 ["....66....","...6..6...","......6...",".....6....","....66....","..661166..",".66111166.","6611111166","6666666666"],
 ["...1111...","..11..11..",".11....11.",".111111111","1111ww1111","1111111111","WWWWWWWWWW","AAAAAAAAAA"],
 ["...ww.44..","..www4444.",".1111w4444","1111wwww44","uuuuuuuuuu","utuTutuTut","tuTutuTutu",".tutuTutu.",".utuTutuT.","..tttttt.."],
 [".uuuuuu..W",".tttttt..W","..1331..W.","..1122..W.","..1331.W..","..1122.W..","..1331W1..",".uuuuuu1..",".tttttt.1.",".......1.."],
 ["....yy....","...y..y...","..yyyyyy..",".44444444.","4444yy4445","44w4yy4445","4w44444445","4444444455",".44444455.","..555555.."],
 # 문구점: 연필, 지우개, 색종이, 스티커, 딱풀, 가위, 크레파스, 일기장
 [".......33.","......3112",".....qq12.","....yyqq..","...yyooq..","..yyoot...",".xyoot....",".xxot.....","KKx.......","K........."],
 ["..........","...3333...","..333332..",".33333222.","3333322244","3w33224445",".wwww4445.","..www445..","...ww45...","....w5...."],
 ["1111111...","1wwwww1...","1wjjjjjjj.","1wjwwwwwj.","1wjw444444","1wjw4wwww4","11jw4wyyw4","..jw4wyyw4","..jj4wwww4","....444444"],
 ["wwwwwwwwww","w11w11wyyw","w1111wyyyy","ww11wwwyyw","wwwwwwwwww","wjjww44www","wjjjw444ww","wwjjww44ww","wwwwwwwwxx","wwwwwwwxx."],
 ["...wwww...","..wwwwww..","..WWWWWW..",".yyyyyyyo.",".ywwwwwyo.",".yw11wwyo.",".yw11wwyo.",".ywwwwwyo.",".yyyyyyyo.",".oooooooo."],
 ["q........q","qq......qq",".qq....qq.","..qq..qq..","...qqqq...","....KK....","..11..11..",".1..11..1.",".1..11..1.","..11..11.."],
 ["r..4..j..y","r..4..j..y","rr.44jj.yy","rr.44jj.yy","6666666666","6wwwwwwww6","6wr4jy1ww6","6wwwwwwww6","6666666666","6666666666"],
 [".11111111.","1111111112","x1w1w11112","1111yy1112","x11yyyy112","1111yy1yy2","x111111yy2","1111111112","x111111112",".22222222."],
 # 동물병원: 뼈다귀, 털 뭉치, 밥그릇, 털빗, 청진기, 반창고, 참치 캔, 넥카라
 [".......ww.","......wwww",".......www","......wwWw",".....wwW..","....wwW...","wwwwwW....","wwwwW.....","Wwww......",".WwW......"],
 ["..uu.uuu..",".uuuuuuut.","uuutuuuutu","uutuuutuuu","uuuuttuuut","utuuuuuutt","uuutuutuut",".uuuttuut.","..tuuutt..","....tt...."],
 ["..........","..t.tt.t..",".tTttTttt.","tttTttTttt","4444444444","4444444445",".44w4w445.",".444w4445.","4444444445","5555555555"],
 ["......yy..",".....yyyo.",".....yyo..","....yyo...","6666666666","6666666666","q.q.q.q.q.","q.q.q.q.q.","q.q.q.q.q.",".........."],
 ["4......4..","4......4..","4......4..","44....44..",".444444...","...44.....","...44.qqq.","...44qwwqq","....4qwwqq",".....qqqq."],
 ["......uu..",".....uuuu.","....uuuuuu","...uwwuuu.","..uwwwwu..",".uuwwwwu..","uuuuwwu...",".uuuuu....","..uuu.....","...u......"],
 ["....qqq...","...q...q..",".qqqqqqqq.","qqWWWWWWqq",".qqqqqqqq.","4444444445","44w44w4445","4wwwww4k45","44w44w4445",".55555555."],
 ["wqqqqqqqqW",".wqqqqqqW.",".wqqqqqqW.",".wqqqqqqW.","..wqqqqW..","..wqqqqW..","..wqqqqW..","..444444..","..44yy44..","....yy...."],
]
ALL = g.TH + [spr(r, pal={**IP, 'K':'#8a8494', '1':'#f07c9c', '2':'#c4547c', '3':'#ffb8cc', '4':'#5cb8d0', '5':'#3a88a4', '6':'#8c7cc0'}) for r in PLACE_THINGS]
g.strip([g.halo(s) for s in ALL], 16, 16, 'items.png'); g.strip([g.gray(s) for s in ALL], 16, 16, 'items_off.png')

# ═══════════════════════ 코스튬(모자·후드까지 한 벌) ═══════════════════════
ramp = g.ramp
BEAR = ramp('#c98f5c','#b67a48','#96602f','#6b4226'); BUNNY = ramp('#fff6f4','#f6dfe2','#e2b8c0','#a87884'); FROG = ramp('#9ad468','#7dbd50','#5c9a3e','#3d6e30'); DINO = ramp('#7fd0b8','#5fb8a0','#43947f','#2c6a5c'); TUX = ramp('#5c5666','#4a4452','#3a3542','#262230')
WHT = ramp('#ffffff','#f1ece4','#d5cdc6','#94887f'); RED = ramp('#e8695a','#d2524a','#a83c3c','#74282e'); BRW = ramp('#a8704a','#8f5a3a','#734630','#4e2e22'); PUR = ramp('#ab8edb','#8a6ac0','#6f52a6','#4c3878'); SIL = ramp('#f4f7fa','#dde4ea','#b4bfca','#77838f'); INK = g.COAL
TANG = ramp('#ffd09c','#f4ae6c','#dc8a4c','#a45c34'); CYAN = ramp('#a4ecf4','#5cc4d8','#3c98b0','#286c84')
MINT = ramp('#d8f8e8','#a0dcc0','#68b494','#3c7c64'); TAN = ramp('#f0cc98','#cc9c68','#9c7044','#64442c'); LEAF = ramp('#b4dc94','#84bc6c','#5f9a54','#3c6c40'); TEAL = ramp('#a4e8dc','#5cbcb0','#3c948c','#245f5a'); GOLD = ramp('#fff0a0','#ffd450','#e0a030','#94641c'); PINK = ramp('#ffd8e4','#f8a0bc','#d8688c','#98405f')
CHK = ramp('#fff0a0','#ffdc62','#ecb43c','#b07c28')
NIGHT = ramp('#a4a0e0','#7c78c8','#5c58a4','#38366c'); ROSE = ramp('#ffdce4','#ffb3c4','#ee7f9a','#a84c68'); SKYB = ramp('#c4ecfa','#8cd0f0','#5ca4d0','#34688c')
SUITS = {  # 별 60개 선물 옷
 'dream': ((NIGHT,NIGHT,NIGHT,g.WHITE,'star'), None, 'hat'), 'onigiri': ((WHT,WHT,WHT,g.WHITE,''), '#3c4a48', 'hat'), 'parfait': ((g.CREAM,ROSE,ROSE,g.WHITE,'apron'), None, 'hat'), 'cake': ((WHT,WHT,RED,g.WHITE,'dot'), None, 'hat'), 'duckie': ((CHK,CHK,SKYB,TANG,''), None, 'hat'), 'hero': ((SIL,g.NAVY,SIL,BRW,'star'), None, 'hat'),
 # (소매, 몸통, 바지, 신발, 무늬), 배 색, 머리 모양
 'bear': ((BEAR,)*4 + ('',), '#f0d2a4', 'hood'), 'bunny': ((BUNNY,)*4 + ('',), '#ffffff', 'hood'), 'frog': ((FROG,)*4 + ('',), '#f3f6c8', 'hood'), 'dino': ((DINO,)*4 + ('',), '#fff0c0', 'hood'), 'tux': ((TUX,TUX,TUX,g.WHITE,''), '#fff9ec', 'hood'),
 'baker': ((WHT,WHT,g.DENIM,g.WHITE,'scarf'), None, 'hat'), 'barista': ((g.CREAM,BRW,INK,BRW,'apron'), None, 'hat'), 'fire': ((RED,RED,INK,INK,'uniform'), None, 'hat'), 'astro': ((SIL,SIL,SIL,SIL,'panel'), None, 'hat'), 'wizard': ((PUR,PUR,PUR,INK,'star'), None, 'hat'),
 'chick': ((CHK,)*4 + ('',), '#fff8dc', 'hood'), 'police': ((g.NAVY,g.NAVY,INK,INK,'uniform'), None, 'hat'), 'farmer': ((RED,g.DENIM,g.DENIM,BRW,'bib'), None, 'hat'),
 'jjim': ((TANG,TANG,TANG,g.CREAM,''), None, 'hat'), 'gamer': ((CYAN,INK,INK,CYAN,'star'), None, 'hat'),
 'florist': ((PINK,LEAF,g.DENIM,BRW,'apron'), None, 'hat'), 'washer': ((WHT,TEAL,g.DENIM,g.WHITE,'apron'), None, 'hat'), 'post': ((SKYB,g.NAVY,g.NAVY,INK,'uniform'), None, 'hat'), 'tulip': ((LEAF,LEAF,LEAF,BRW,''), None, 'hat'), 'bubble': ((WHT,SKYB,WHT,g.WHITE,'star'), None, 'hat'), 'king': ((RED,RED,WHT,GOLD,'star'), None, 'hat'), 'artist': ((RED,WHT,g.DENIM,BRW,'apron'), None, 'hat'), 'doctor': ((WHT,MINT,MINT,g.WHITE,'panel'), None, 'hat'), 'sleuth': ((TAN,TAN,BRW,INK,'scarf'), None, 'hat'), 'pencil': ((GOLD,GOLD,GOLD,PINK,''), None, 'hat'), 'panda': ((INK,WHT,INK,INK,''), None, 'hat'), 'comet': ((g.NAVY,g.NAVY,g.NAVY,GOLD,'star'), None, 'hat')}
TAILS = {'chick': ["uu.","uuu",".uu"], 'bear': ["uu","uu"], 'bunny': [".www.","wwwww","wwwww",".www."], 'dino': ["uu...","uuuu.",".uuuu","..uuu"], 'tux': ["..u","..u",".uu","uu."]}
HATS = {
 'artist': ([".........kk.......","......rrrkrrr.....","....rrrrrrrrrrr...","..rrvvrrrrrrrrrrr.",".rrvrrrrrrrrrrrrrR",".rrrrrrrrrrrrrrrRR",".rrrrrrrrrrrrrRRRR","..RrrrrrrrrrRRRRR.","....RRRRRRRRRRR..."], 0),
 'doctor': (["......uuuuuu......","....uuuuuuuuuu....","...uuvuuuuuuuuuU..","..uuvuuwuwuuuuuU..","..uuuuwuuuwuuuuuU.",".uuuuuuwwwuuuuuUU.",".uuuuuwwwwwuuuuUU.",".uuuuuuwuwuuuuuUU.",".UUUUUUUUUUUUUUUU."], 0),
 'sleuth': ([".....uuuUUuuu.....","....uvuuuUUuuuu...","....uvuuuuuuuuU...","...uuvuuuuuuuuUU..","...uuuuuuuuuuuUU..","...nnnnnnnnnnnnn..","...nnnnnnnnnnnnn..","uuuuuuuuuuuuuuuuuU",".UUUUUUUUUUUUUUUU."], 0),
 'pencil': (["........kk........",".......kkkk.......","......sskkss......",".....sssssssS.....","....ssssssssSS....","...sssssssssSSS...","..ysyysyyysyySyY..","..yyvyyyYyyyyYYY..","..yyvyyyYyyyyYYY..","..yyvyyyYyyyyYYY.."], 0),
 'panda': ([".kkk..........kkk.","kkkkk........kkkkk","kkKkkwwwwwwwwkkKkk","kkkwwwwwwwwwwwwkkk",".kwwvwwwwwwwwwwwk.","..wvwwwwwwwwwwwW..",".wwwwwwwwwwwwwwWW.",".wwwwwwwwwwwwwwWW.",".wwwwwwwwwwwwwwWW.",".WWWWWWWWWWWWWWWW."], 0),
 'comet': (["........yy........",".......yyyy....c..",".......yvyy..cc...",".yyyyyyvyyyyyyyy..","..yyyyvyyyyyyyY.c.","....yyykyykyYYcc..",".....yyyyyyyYc....","....yyyyyyyyYY....","...uuuuuuuuuuuuu..",".UuUuUuUuUuUuUuUu."], 0),
 'florist': (["......wwwwww......","....wwwwwwwwWW....","...wwwwwwwwwwWW...","...wwwwwwwwwwWW...","...gpggggggygGG...","..gpyppggpgyoyGG..",".wwwpwwwpypwywwWW.","wwwwwwwwwpwwwwwwWW",".WWWWWWWWWWWWWWWW."], 0),
 'washer': ([".............yy...","......uuuuuu.oy...","....uuuuuuuuuyy...","...uuwuuuuwuuyo...","..uuuuuuuuuuuyy...","..uuuuwuuuuwuuuU..",".uuwuuuuuuuuuuuUU.",".wwwwwwwwwwwwwwww.",".UUUUUUUUUUUUUUUU."], 0),
 'post': (["....uuuuuuuuuu....","..uuvuuuuuuuuuuu..",".uuvuuwwwwwwuuuuu.",".uuuuuwrwwrwuuuuU.",".uuuuuwwrrwwuuuuU.","..uuuuwwwwwwuuuU..","..UUUUUUUUUUUUUU..","..kkkkkkkkkkkkkk..",".kkkkkkkkkkkkkkkk."], 0),
 'tulip': (["........pp........","...p...pppp...p...","..ppp.pppppp.ppp..","..pvpPppvpppPpppP.",".ppvpPpvppppPppPP.",".pvppPpvppppPppPP.",".ppppPpppppPPppPP.",".pppppPpppPpppPPP.","..PPPPPPPPPPPPPP..",".gg.gGggggggGg.gg."], 0),
 'bubble': ([".........bbb......","..bb....bwbbB.....",".bwbB...bbbbB.bb..",".bbbB.bbbBBB.bwbB.","..BBbbwwbbbbBbbbB.","..bbbbwbbbbbBbBB..",".bwwbbbbbbbbbwwbb.",".bwbbbBbbbBbbwbbB.",".bbbbBBbbBBbbbbBB.","..BBBB.BBB.BBBBB.."], 0),
 'king': (["........yy........","..y....yyyy....y..","..yy..yyrryy..yy..","..yyyryyrryyryyY..","..yvyyyyyyyyyyyY..","..yvyybbyyyrryyY..","..yyyybbyyyrryyY..","..YYYYYYYYYYYYYY..",".wwwwwwwwwwwwwwww.",".wkwwwkwwwwkwwwkw."], 0),
 'dream': (['......uuuuu.......', '....uuuuuuuuu.....', '...uuuyuuuuuuuu...', '..uuuuuuuuyuuuuu..', '..uuuuuuuuuuuUUuU.', '.uuuyuuuuuuuuuU.yy', '.uuuuuuuuyuuuuU.yy', '.wwwwwwwwwwwwwwww.', '.wwWwwwWwwwWwwwWw.'], 0),
 'onigiri': (['........ww........', '.......wwww.......', '......wwwwww......', '.....wwwwwwwW.....', '....wwwwwwwwwW....', '...wwwwwwwwwwwW...', '..wwwwwkkkkwwwwW..', '.wwwwwwkkkkwwwwwW.', '.WWWWWWkkkkWWWWWW.'], 0),
 'parfait': (['..........G.......', '.........G........', '.......rrr........', '.......rvr........', '......wwwww.......', '....wwwwwwwwWw....', '...wwwWwwwwwwWw...', '..pppppppppppppp..', '.ppPppppPppppPppp.', '.wwwwwwwwwwwwwwww.'], 0),
 'cake': (['........gg........', '.......rrrr.......', '......rryrrr......', '.......rrrr.......', '..wwwwwwwwwwwwww..', '..wwwwwwwwwwwwww..', '..yyrryyyrryyrry..', '..wwwwwwwwwwwwww..', '..yyyyyyyyyyyyyy..', '.WWWWWWWWWWWWWWWW.'], 0),
 'duckie': (['........yy........', '.....yyyyyyyy.....', '...yyvyyyyyyyyy...', '..yyvyyyyyyyyyyy..', '..yyykyyyyyykyyy..', '.yyyykyyyyyykyyyy.', '.yyyyyyooooyyyyyy.', '.YYYYYooooooYYYYY.', '......OOOOOO......'], 0),
 'hero': (['.........rr.......', '.......rrrrrr.....', '......rrRrrRr.....', '....ssssssssss....', '...svvssssssssS...', '..svvssssssssssS..', '..ssssssssssssSS..', '.yyyyyyybbyyyyyyy.', '.sS............Ss.', '.sS............Ss.'], 0),
 'police': (["....uuuuuuuuuu....","..uuvuuuuuuuuuuu..",".uuvuuuyyuuuuuuuu.",".uuuuuyyyyuuuuuuu.","..uuuuuyyuuuuuuu..","..UUUUUUUUUUUUUU..","..kkkkkkkkkkkkkk..",".kkkkkkkkkkkkkkkk."], 0),
 'farmer': (["......yyyyyy......","....yyyyYyyyyy....","....yYyyyyyYyy....","....rrrrrrrrrr....","....RRRRRRRRRR....",".yyyyYyyyyyyYyyyy.","yyYyyyyyyyyyyyyYyy",".YYYYYYYYYYYYYYYY."], 0),
 'jjim': (["..www..........www..",".wWWWw.wwwwww.wWWWw.","wWwwwWwwwwwwwwWwwwWw","wWwWwWwwwwwwwwWwWwWw","wWwwWWwwwwwwwwWWwwWw",".wWwwwwwwwwwwwwwwWw.","..wwwWWWWWWWWWWwww.."], -3),
 'gamer': ([".....kkkkkkkk.....","...kkkddddddkkk...","..kkk........kkk..",".kk............kk.",".kk............kk.",".kk............kk.","ckk............kkc","cck............kcc","cck............kcc","cck............kcc",".kk............kk."], -2),
 'baker': (["...wwwwwwwwww...",".wwwwWwwwwWwwww.","wwwwwWwwwwWwwwww","wwwwwwwwwwwwwwwW","wwwwwwwwwwwwwwwW",".wwwwwwwwwwwwwW.","..wwwWwwwwWwwW..","..wwwWwwwwWwwW..","..WWWWWWWWWWWW.."], -4),
 'barista': (["........uu......","....uuuuuuuuu...","..uuvuuuuuuuuuu.",".uuvuuuuuuuuuuuU",".uuuuuuuuuuuuUUU","..UUUUUUUUUUUU.."], 3),
 'fire': (["......rrrrrr......","....rrvrrrrrrr....","...rrvrryyrrrrr...","..rrvrryyyyrrrrr..","..rrrrryyyyrrrrr..","..rrrrrryyrrrrrr..","rrrrrrrrrrrrrrrrrr","RRRRRRRRRRRRRRRRRR"], 2),
 'wizard': (["..........vvv...","........vvvvVV..",".......vlvv..V..","......vlvvv.....","......vlvvvv....",".....vlvvgvv....",".....vlvgsgv....","....vlvvvgvvV...","....vlvvvvvvV...","...GggggggggGG..",".vlvvvvvvvvvvvV.","VVVVVVVVVVVVVVVV"], -4)}
HP = {'artist': {'r':'#c84858','v':'#f08c90','R':'#943448','k':'#4b3440'}, 'doctor': {'u':'#8cd4b4','v':'#d0f4e0','U':'#5ca488','w':'#fffdf6'}, 'sleuth': {'u':'#d4a874','v':'#f0cc9c','U':'#a47848','n':'#7c3c34'}, 'pencil': {'k':'#4b4660','s':'#f8dcb4','S':'#dcb484','y':'#ffd050','v':'#fff0a8','Y':'#d89a30'}, 'panda': {'w':'#fffdf6','v':'#ffffff','W':'#d8d0d8','k':'#4b4660','K':'#8c88a8'}, 'comet': {'y':'#ffd84c','v':'#fffac8','Y':'#e0a030','c':'#8cd8f4','k':'#4b3440','u':'#5c78c8','U':'#40549c'}, 'florist': {'w':'#fff0cc','W':'#e4c890','g':'#7cb868','G':'#558c4c','p':'#ff8cac','y':'#ffd84c','o':'#e08a30'}, 'washer': {'u':'#4cb4a8','U':'#34887f','w':'#fffdf6','y':'#ffc85c','o':'#c88a30'}, 'post': {'u':'#e0565e','v':'#ff9c98','U':'#b03a48','w':'#fffdf6','r':'#e0565e','k':'#3b3344'}, 'tulip': {'p':'#f884a4','v':'#ffc0d0','P':'#d0587c','g':'#7cb868','G':'#4f8a50'}, 'bubble': {'b':'#b4e6f6','w':'#ffffff','B':'#74bcdc'}, 'king': {'y':'#ffd84c','v':'#fffac8','Y':'#d89a30','r':'#e0565e','b':'#5cb0f0','w':'#fffdf6','k':'#4b4758'}, 'dream': {'u': '#6a68b8', 'U': '#4c4a90', 'y': '#ffe07a', 'w': '#fffaf0', 'W': '#ddd3e6'}, 'onigiri': {'w': '#fffdf6', 'W': '#dcd6d4', 'k': '#3c4a48'}, 'parfait': {'G': '#5c9a4a', 'r': '#e0465a', 'v': '#ff9ca4', 'w': '#fffdf6', 'W': '#ecdcd8', 'p': '#ffb3c4', 'P': '#ee7f9a'}, 'cake': {'g': '#6fae5a', 'r': '#e0465a', 'y': '#fbdc94', 'w': '#fffdf6', 'W': '#d8c8c8'}, 'duckie': {'y': '#ffdc62', 'v': '#fff6c0', 'Y': '#ecb43c', 'o': '#f79a3c', 'O': '#d0702c', 'k': '#3b2430'}, 'hero': {'r': '#e0565e', 'R': '#a83444', 's': '#c4d0e0', 'v': '#ffffff', 'S': '#8c9cb8', 'y': '#ffd04a', 'b': '#5cb0f0'}, 'police': {'u':'#4c649c','v':'#8098d0','U':'#c8d0e0','k':'#2b2840','y':'#ffd23e'}, 'farmer': {'y':'#f8dc8c','Y':'#d8a850','r':'#e8695a','R':'#b23c3c'}, 'jjim': {'w':'#fffdf6','W':'#dccfc4'}, 'gamer': {'k':'#4b4758','d':'#8c86a4','c':'#ff8cc0'}, 'baker': {'w':'#fffdf6','W':'#d8cfc4'}, 'barista': {'u':'#8f5a3a','v':'#b8805a','U':'#5f3a28'}, 'fire': {'r':'#d2524a','v':'#f09080','R':'#8a2f34','y':'#ffd23e'}, 'wizard': {'v':'#8a6ac0','V':'#614a94','l':'#ab8edb','g':'#ffd866','G':'#d9953a','s':'#fff6cc'}}
import gen_pixel_hero as hero
hero.build(SUITS, TAILS, HATS, HP)
import gen_pixel_acc; gen_pixel_acc.build()                      # 악세서리
import gen_pixel_mop; gen_pixel_mop.build()                      # 손에 든 청소 도구
import gen_pixel_room; gen_pixel_room.build()                    # 내 방 꾸미기
import gen_pixel_town; gen_pixel_town.build()                    # 동네 지도

g.save(spr([".....xx.....",".x..xxxx..x.","xxxxxxxxxxxx",".xxxx..xxxx.",".xxx....xxx.","xxx......xxx","xxx......xxx",".xxx....xxx.",".xxxx..xxxx.","xxxxxxxxxxxx",".x..xxxx..x.",".....xx....."], outline=False, pal={**IP, 'x':'#6a3f30'}), 'ic_set.png')   # 설정 톱니

# ═══════════════════════ 스테이지 180판 ═══════════════════════
# (판 범위) → 가장 진한 얼룩, 장애물 수, 제한 시간, 걸음 수 상한
PLAN = {'store': [(4,2,2,0,36),(9,3,2,0,42),(14,4,3,170,46),(20,5,3,160,52)], 'cafe': [(4,3,3,160,42),(9,4,3,150,46),(14,4,4,140,48),(20,5,4,135,54)], 'bakery': [(4,3,4,140,44),(9,4,4,130,48),(14,5,4,120,52),(20,5,5,120,56)],
        'bath': [(4,4,3,140,46),(9,4,4,125,50),(14,5,5,120,54),(20,5,5,115,58)], 'pc': [(4,4,4,130,48),(9,5,4,120,52),(14,5,5,115,56),(20,6,5,115,58)],
        'flower': [(4,4,4,125,48),(9,5,5,115,52),(14,6,5,115,56),(20,6,5,110,58)], 'laundry': [(4,5,4,120,50),(9,5,5,115,54),(14,6,5,110,56),(20,6,6,110,58)],
        'stationery': [(4,5,5,115,52),(9,6,5,110,54),(14,6,5,105,56),(20,6,6,105,58)], 'vet': [(4,5,5,115,52),(9,6,5,110,56),(14,6,6,105,56),(20,6,6,100,58)]}
def make_stages():
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'classic', 'tools'))   # 판 만들기는 이전 버전 것을 같이 쓴다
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
