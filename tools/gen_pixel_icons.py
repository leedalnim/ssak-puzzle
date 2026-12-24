#!/usr/bin/env python3
"""도트 버전 홈 화면 아이콘 시안 — pixel/assets 의 그림을 조합한다(먼저 gen_pixel.py 를 돌릴 것).

    python3 tools/gen_pixel_icons.py [시안폴더]          # 시안 전부 저장
    python3 tools/gen_pixel_icons.py --use girl          # 고른 시안을 앱 아이콘으로 등록
"""
import math, os, sys
from PIL import Image, ImageDraw
A = 'pixel/assets/'; OL = (59, 36, 48, 255)
def hx(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) + (255,)
def op(n): return Image.open(A + n + '.png').convert('RGBA')
def bg(n, a, b=None, k=4):
    im = Image.new('RGBA', (n, n), hx(a)); d = ImageDraw.Draw(im)
    if b:
        for y in range(0, n, k):
            for x in range(0, n, k):
                if (x//k + y//k) % 2: d.rectangle([x, y, x+k-1, y+k-1], fill=hx(b))
    return im
def girl(hair='bun', wear='check'):
    o = Image.new('RGBA', (50, 46))
    for l in (f'hairb_{hair}', f'wear_{wear}', f'hair_{hair}'): o.alpha_composite(op(l).crop((2, 146, 52, 192)))
    return o
def star(im, x, y, r=2, c='#fffbe0'):
    for i in range(-r, r+1):
        for a, b in ((x+i, y), (x, y+i)):
            if 0 <= a < im.width and 0 <= b < im.height: im.putpixel((a, b), hx(c))
    if r > 1:
        for i, j in ((1,1),(1,-1),(-1,1),(-1,-1)): im.putpixel((x+i, y+j), hx(c))
def glow(im, cx, cy, r, c):
    for y in range(im.height):
        for x in range(im.width):
            if math.hypot(x-cx+.5, y-cy+.5) < r: im.putpixel((x, y), hx(c))
def i_girl():
    im = bg(30, '#f8cf6a', '#f5c456', 5); glow(im, 15, 16, 12.5, '#ffe8a6'); g = girl(); im.alpha_composite(g.crop((8, 5, 38, 35)), (1, 2)); star(im, 26, 5); star(im, 3, 20, 1); return im
def i_cat():
    im = bg(28, '#9cc67c', '#8dba6e', 4); im.alpha_composite(op('cat').crop((0, 0, 23, 28)), (3, 4)); star(im, 24, 4); return im
def i_wizard():
    im = bg(38, '#7f63b8', '#765aae', 4); w = op('wizard').crop((1, 6, 31, 44)); im.alpha_composite(w, (5, 4)); return im
def i_mop():
    # 테두리 없이 화면을 가득 채운 바닥 한 칸: 왼쪽 위는 닦인 자리, 오른쪽 아래는 찌든 때
    import random; r = random.Random(4); im = Image.new('RGBA', (32, 32), hx('#fbe6bb'))
    for y in range(32):
        for x in range(32):
            e = x + y*.62 - 23 + 1.6*math.sin(y*.9) + 1.1*math.sin(y*2.3+1)
            if e > 0:
                c = '#c08e5e' if e < 2.2 else '#a06c46' if e < 7 + 1.5*math.sin(x*.8) else '#845238'
                if e > 2.2 and r.random() < .10: c = r.choice(['#b47e52', '#6f4230'])
                im.putpixel((x, y), hx(c))
            elif e > -2 and (x+y) % 2 == 0: im.putpixel((x, y), hx('#dfba86'))
    for k in range(15):                                    # 닦인 자리의 비스듬한 광택
        for q in range(3): im.putpixel((max(0, 14-k+q), k+1), hx('#fff8e4'))
        if k < 9: im.putpixel((19-k, k+2) if k < 6 else (12-k+6, k+2), hx('#fff8e4'))
    pts = [(29-k*2//3, -1+k) for k in range(20)]
    for x, y in pts:
        for i in range(-1, 4):
            if 0 <= x+i < 32 and y >= 0: im.putpixel((x+i, y), OL)
    for k, (x, y) in enumerate(pts):
        for i in range(3):
            if 0 <= x+i < 32 and y >= 0: im.putpixel((x+i, y), hx(['#f0c078','#d9954c','#a86a3c'][i]))
    rows = ["......tttt......","....wwwwwwww....","..wwwwwwwwwwWw..",".wwWwwwWwwwwwWw.","wwwWwwwWwwWwwwWw","wwWwwwWwwwWwwWww","wWwwWwwwWwwwWwwW",".Ww.WwwWw.WwW.W."]; C = {'t':'#d9954c','w':'#fffaf0','W':'#d3c4b8'}; m = Image.new('RGBA', (18, 10))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in C: m.putpixel((x+1, y+1), hx(C[c]))
    s = m.copy()
    for y in range(10):
        for x in range(18):
            if not s.getpixel((x, y))[3] and any(0 <= x+i < 18 and 0 <= y+j < 10 and s.getpixel((x+i, y+j))[3] for i, j in ((1,0),(-1,0),(0,1),(0,-1))): m.putpixel((x, y), OL)
    im.alpha_composite(m, (9, 18)); star(im, 6, 21, 2, '#ffffff'); star(im, 18, 4, 1, '#ffffff'); star(im, 3, 28, 1, '#ffffff'); return im
def i_duo():
    im = bg(38, '#a9d3d8', '#9dc9cf', 4); g = girl(); im.alpha_composite(g.crop((9, 5, 36, 38)), (-0, 5)); c = op('cat').crop((0, 0, 23, 28)); im.alpha_composite(c, (15, 17)); star(im, 31, 7); star(im, 26, 11, 1); return im
def i_logo():
    im = bg(48, '#8a4f34', '#7f4830', 6); l = op('logo'); im.alpha_composite(l.crop((0, 0, 38, 50)), (5, 4)); star(im, 42, 6); star(im, 40, 41, 1); return im
def hero(pose=0, hair='bun', wear='check'):
    """주인공 한 자세(56×48). 0 대걸레 들고 서기, 10 만세, 17 뿌듯"""
    x, y = pose % 3 * 56, pose // 3 * 48; o = Image.new('RGBA', (56, 48))
    for l in (f'hairb_{hair}', f'wear_{wear}', f'hair_{hair}'): o.alpha_composite(op(l).crop((x, y, x+56, y+48)))
    return o
def rays(n, cx, cy, a, b, k=12):
    im = Image.new('RGBA', (n, n))
    for y in range(n):
        for x in range(n): im.putpixel((x, y), hx(a if int((math.atan2(y-cy+.5, x-cx+.5)/math.pi+1)*k) % 2 else b))
    return im
def halo(im, s, x, y, c='#fffdf2'):
    """그림 둘레에 한 칸 밝은 테를 둘러 작은 크기에서도 또렷하게"""
    m = Image.new('RGBA', s.size, hx(c)); m.putalpha(s.getchannel('A').point(lambda v: 255 if v else 0))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): im.paste(m, (x+i, y+j), m)
    im.paste(s, (x, y), s)
def floor(im, y0, cut):
    """바닥: cut 보다 왼쪽은 반짝이는 타일, 오른쪽은 찌든 때"""
    import random; r = random.Random(7)
    for y in range(y0, im.height):
        for x in range(im.width):
            e = x - cut - (y-y0)*.5 + 1.4*math.sin(y*1.1); seam = (y-y0) % 9 == 8 or (x + (y-y0)//9*5) % 11 == 10
            c = ('#e6c08a' if seam else '#fdeecb') if e < 0 else '#c89660' if e < 2 else '#7c4c34' if seam else '#6f4230' if r.random() < .10 else '#a4704a' if r.random() < .12 else '#8c5a3c'
            im.putpixel((x, y), hx(c))
    for x in range(im.width): im.putpixel((x, y0), hx('#5b3428'))
def i_joy(pad=0, cat=True):
    """지금 쓰는 아이콘. pad 는 안드로이드가 둥글게 잘라낼 여백"""
    n = 42 + pad*2; im = rays(n, pad+18, pad+24, '#ffd566', '#ffc548'); halo(im, hero(10).crop((8, 0, 44, 48)), pad-1, pad+1)
    if cat: c = op('cat').crop((90, 0, 120, 28)); b = c.getbbox(); c = c.crop(b); halo(im, c, pad+21, pad+47-c.height)
    star(im, pad+35, pad+7); star(im, pad+27, pad+4, 1); return im
def i_face():
    im = rays(34, 17, 18, '#a8d07c', '#9ac66e'); h = hero(0); halo(im, h.crop(h.getbbox()), 5, 3); star(im, 29, 6); star(im, 3, 9, 1); return im
def i_pair():
    im = rays(44, 24, 20, '#a9d9e4', '#9acfdd'); floor(im, 31, 29); h = hero(0); h = h.crop(h.getbbox()); halo(im, h, 43-h.width, 3); c = op('cat').crop((0, 0, 30, 28)); c = c.crop(c.getbbox()); halo(im, c, 1, 17); star(im, 6, 8); star(im, 12, 13, 1); return im
def i_clean():
    # 가까이서 본 얼굴 둘: 주인공과 고양이
    im = rays(36, 18, 17, '#ffd566', '#ffc548'); h = hero(17); h = h.crop(h.getbbox()); halo(im, h, 10, 3); c = op('cat').crop((0, 0, 30, 28)); c = c.crop(c.getbbox()); halo(im, c, 0, 14); star(im, 31, 6); star(im, 4, 7, 1); return im
ICONS = {'joy': i_joy, 'face': i_face, 'pair': i_pair, 'clean': i_clean, 'girl': i_girl, 'cat': i_cat, 'duo': i_duo, 'wizard': i_wizard, 'mop': i_mop, 'logo': i_logo}
def big(im, size):
    """정수배로 키운 뒤 맞춰 줄여 픽셀 모서리를 살린다."""
    k = max(1, -(-size // im.width)) * 2; return im.resize((im.width*k, im.height*k), Image.NEAREST).resize((size, size), Image.BOX if size > 100 else Image.LANCZOS).convert('RGB')
if __name__ == '__main__':
    if sys.argv[1:2] == ['--use']:
        im = ICONS[sys.argv[2]](); os.makedirs('pixel/icons', exist_ok=True)
        for s in (180, 192, 512): big(im, s).save(f'pixel/icons/icon-{s}.png', optimize=True)
        big(i_joy(6), 512).save('pixel/icons/maskable-512.png', optimize=True)     # 안드로이드가 둥글게 잘라도 안전한 여백판
        f = i_joy(0, False).crop((5, 10, 29, 34)); big(f, 32).save('pixel/icons/favicon-32.png'); big(f, 48).save('favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])   # 브라우저 탭은 얼굴만
    else:
        out = sys.argv[1] if len(sys.argv) > 1 else '.'
        for n, f in ICONS.items(): big(f(), 512).save(f'{out}/icon_{n}.png')
