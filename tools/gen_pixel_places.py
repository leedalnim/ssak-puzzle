#!/usr/bin/env python3
"""도트 버전의 새 장소(편의점·카페·빵집·목욕탕·PC방)와 코스튬. gen_pixel.py 까지 함께 다시 만든다.

    python3 tools/gen_pixel_places.py          # → pixel/assets/*, pixel/stages.json(100판)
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
SCENES = {'store': store, 'cafe': cafe, 'bakery': bakery, 'bath': bath, 'pc': pcbang}
RUG = {'store': ('#5fae7c','#fff4d8','#7cc49c'), 'cafe': ('#a4503f','#f3dcb4','#c06a52'), 'bakery': ('#e8899a','#fff1e4','#f4aab4'), 'bath': ('#5f9fc4','#f4fbfc','#9accdf'), 'pc': ('#5c4e8a','#f4c4dc','#8c7cc0')}
FRAME = {'store': ('#5c9f82','#8fcaae','#3d7560','#2f5f4e'), 'cafe': ('#7a4a30','#a86f48','#54301f','#432619'), 'bakery': ('#d98a70','#f2b498','#a85c48','#8a4638'), 'bath': ('#5f9fc4','#9accdf','#3f7ba4','#2f6088'), 'pc': ('#7464a4','#a898d0','#544880','#40366a')}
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
         'pc': {'#f6dcae':'#e4daf4','#fff2d0':'#f8f2ff','#dcb080':'#b0a0d0','#e6c090':'#c8bae0','#7a4632':'#544880','#fff3d4':'#ffffff','#e3be8c':'#c4b4de','#b98c62':'#a08cac','#cda27a':'#b8a4c0','#8f6446':'#7c6690','#a57850':'#8e789c'}}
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
OBST = {'store': [crate, pallet, sign], 'cafe': [chair, lambda: sack('#a87a50','#cfa274','#7a5434','bean'), g.obplant], 'bakery': [lambda: sack('#e9dcc4','#fffaf0','#bfa988','wheat'), rack, cakestand], 'bath': [basins, towels, tub], 'pc': [gchair, tower, ramen]}
for k, fs in OBST.items(): g.strip([f() for f in fs], 29, 38, f'obs_{k}.png')

# ═══════════════════════ 줍는 물건 40개 ═══════════════════════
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
]
ALL = g.TH + [spr(r, pal={**IP, 'K':'#8a8494'}) for r in PLACE_THINGS]
g.strip([g.halo(s) for s in ALL], 16, 16, 'items.png'); g.strip([g.gray(s) for s in ALL], 16, 16, 'items_off.png')

# ═══════════════════════ 코스튬(모자·후드까지 한 벌) ═══════════════════════
ramp = g.ramp
BEAR = ramp('#c98f5c','#b67a48','#96602f','#6b4226'); BUNNY = ramp('#fff6f4','#f6dfe2','#e2b8c0','#a87884'); FROG = ramp('#9ad468','#7dbd50','#5c9a3e','#3d6e30'); DINO = ramp('#7fd0b8','#5fb8a0','#43947f','#2c6a5c'); TUX = ramp('#5c5666','#4a4452','#3a3542','#262230')
WHT = ramp('#ffffff','#f1ece4','#d5cdc6','#94887f'); RED = ramp('#e8695a','#d2524a','#a83c3c','#74282e'); BRW = ramp('#a8704a','#8f5a3a','#734630','#4e2e22'); PUR = ramp('#ab8edb','#8a6ac0','#6f52a6','#4c3878'); SIL = ramp('#f4f7fa','#dde4ea','#b4bfca','#77838f'); INK = g.COAL
TANG = ramp('#ffd09c','#f4ae6c','#dc8a4c','#a45c34'); CYAN = ramp('#a4ecf4','#5cc4d8','#3c98b0','#286c84')
CHK = ramp('#fff0a0','#ffdc62','#ecb43c','#b07c28')
NIGHT = ramp('#a4a0e0','#7c78c8','#5c58a4','#38366c'); ROSE = ramp('#ffdce4','#ffb3c4','#ee7f9a','#a84c68'); SKYB = ramp('#c4ecfa','#8cd0f0','#5ca4d0','#34688c')
SUITS = {  # 별 60개 선물 옷
 'dream': ((NIGHT,NIGHT,NIGHT,g.WHITE,'star'), None, 'hat'), 'onigiri': ((WHT,WHT,WHT,g.WHITE,''), '#3c4a48', 'hat'), 'parfait': ((g.CREAM,ROSE,ROSE,g.WHITE,'apron'), None, 'hat'), 'cake': ((WHT,WHT,RED,g.WHITE,'dot'), None, 'hat'), 'duckie': ((CHK,CHK,SKYB,TANG,''), None, 'hat'), 'hero': ((SIL,g.NAVY,SIL,BRW,'star'), None, 'hat'),
 # (소매, 몸통, 바지, 신발, 무늬), 배 색, 머리 모양
 'bear': ((BEAR,)*4 + ('',), '#f0d2a4', 'hood'), 'bunny': ((BUNNY,)*4 + ('',), '#ffffff', 'hood'), 'frog': ((FROG,)*4 + ('',), '#f3f6c8', 'hood'), 'dino': ((DINO,)*4 + ('',), '#fff0c0', 'hood'), 'tux': ((TUX,TUX,TUX,g.WHITE,''), '#fff9ec', 'hood'),
 'baker': ((WHT,WHT,g.DENIM,g.WHITE,'scarf'), None, 'hat'), 'barista': ((g.CREAM,BRW,INK,BRW,'apron'), None, 'hat'), 'fire': ((RED,RED,INK,INK,'uniform'), None, 'hat'), 'astro': ((SIL,SIL,SIL,SIL,'panel'), None, 'hat'), 'wizard': ((PUR,PUR,PUR,INK,'star'), None, 'hat'),
 'chick': ((CHK,)*4 + ('',), '#fff8dc', 'hood'), 'police': ((g.NAVY,g.NAVY,INK,INK,'uniform'), None, 'hat'), 'farmer': ((RED,g.DENIM,g.DENIM,BRW,'bib'), None, 'hat'),
 'jjim': ((TANG,TANG,TANG,g.CREAM,''), None, 'hat'), 'gamer': ((CYAN,INK,INK,CYAN,'star'), None, 'hat')}
TAILS = {'chick': ["uu.","uuu",".uu"], 'bear': ["uu","uu"], 'bunny': [".www.","wwwww","wwwww",".www."], 'dino': ["uu...","uuuu.",".uuuu","..uuu"], 'tux': ["..u","..u",".uu","uu."]}
HATS = {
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
HP = {'dream': {'u': '#6a68b8', 'U': '#4c4a90', 'y': '#ffe07a', 'w': '#fffaf0', 'W': '#ddd3e6'}, 'onigiri': {'w': '#fffdf6', 'W': '#dcd6d4', 'k': '#3c4a48'}, 'parfait': {'G': '#5c9a4a', 'r': '#e0465a', 'v': '#ff9ca4', 'w': '#fffdf6', 'W': '#ecdcd8', 'p': '#ffb3c4', 'P': '#ee7f9a'}, 'cake': {'g': '#6fae5a', 'r': '#e0465a', 'y': '#fbdc94', 'w': '#fffdf6', 'W': '#d8c8c8'}, 'duckie': {'y': '#ffdc62', 'v': '#fff6c0', 'Y': '#ecb43c', 'o': '#f79a3c', 'O': '#d0702c', 'k': '#3b2430'}, 'hero': {'r': '#e0565e', 'R': '#a83444', 's': '#c4d0e0', 'v': '#ffffff', 'S': '#8c9cb8', 'y': '#ffd04a', 'b': '#5cb0f0'}, 'police': {'u':'#4c649c','v':'#8098d0','U':'#c8d0e0','k':'#2b2840','y':'#ffd23e'}, 'farmer': {'y':'#f8dc8c','Y':'#d8a850','r':'#e8695a','R':'#b23c3c'}, 'jjim': {'w':'#fffdf6','W':'#dccfc4'}, 'gamer': {'k':'#4b4758','d':'#8c86a4','c':'#ff8cc0'}, 'baker': {'w':'#fffdf6','W':'#d8cfc4'}, 'barista': {'u':'#8f5a3a','v':'#b8805a','U':'#5f3a28'}, 'fire': {'r':'#d2524a','v':'#f09080','R':'#8a2f34','y':'#ffd23e'}, 'wizard': {'v':'#8a6ac0','V':'#614a94','l':'#ab8edb','g':'#ffd866','G':'#d9953a','s':'#fff6cc'}}
import gen_pixel_hero as hero
hero.build(SUITS, TAILS, HATS, HP)
import gen_pixel_acc; gen_pixel_acc.build()                      # 악세서리
import gen_pixel_mop; gen_pixel_mop.build()                      # 손에 든 청소 도구
import gen_pixel_room; gen_pixel_room.build()                    # 내 방 꾸미기
import gen_pixel_town; gen_pixel_town.build()                    # 동네 지도

g.save(spr([".....xx.....",".x..xxxx..x.","xxxxxxxxxxxx",".xxxx..xxxx.",".xxx....xxx.","xxx......xxx","xxx......xxx",".xxx....xxx.",".xxxx..xxxx.","xxxxxxxxxxxx",".x..xxxx..x.",".....xx....."], outline=False, pal={**IP, 'x':'#6a3f30'}), 'ic_set.png')   # 설정 톱니

# ═══════════════════════ 스테이지 100판 ═══════════════════════
# (판 범위) → 가장 진한 얼룩, 장애물 수, 제한 시간, 걸음 수 상한
PLAN = {'store': [(4,2,2,0,36),(9,3,2,0,42),(14,4,3,170,46),(20,5,3,160,52)], 'cafe': [(4,3,3,160,42),(9,4,3,150,46),(14,4,4,140,48),(20,5,4,135,54)], 'bakery': [(4,3,4,140,44),(9,4,4,130,48),(14,5,4,120,52),(20,5,5,120,56)],
        'bath': [(4,4,3,140,46),(9,4,4,125,50),(14,5,5,120,54),(20,5,5,115,58)], 'pc': [(4,4,4,130,48),(9,5,4,120,52),(14,5,5,115,56),(20,6,5,115,58)]}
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
