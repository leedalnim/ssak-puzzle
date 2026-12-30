"""주인공이 손에 든 청소 도구. 옷 그림(wear_)에 붙어 있는 분홍 밀대 위에 같은 자리로 덮어 그린다 → acc_mop*.png"""
from PIL import Image
from gen_pixel_hero import POSE, POLE, sheet, hx, OL, FW, FH
def parts(s):
    """(자루 칸, 손잡이 칸, 걸레 받침 네모, 자루가 꽂힌 x, 거꾸로 들었나)"""
    up = s.k in ('joy0', 'joy1')
    if not up and not s.pad: return None
    inx = (lambda x: x <= 12) if up else (lambda x: s.pad[0] <= x <= s.pad[1])
    pad = [p for p, c in s.c.items() if c in 'wg' and inx(p[0]) and (p[1] <= 7 if up else p[1] >= s.fy-3)]
    x0, x1, y0, y1 = min(p[0] for p in pad), max(p[0] for p in pad), min(p[1] for p in pad), max(p[1] for p in pad)
    rod = [p for p, c in s.c.items() if c in 'gG' and p not in pad and p not in s.head and p[1] < s.fy-3] if not up else [p for p, c in s.c.items() if c in 'gG' and p[0] <= 10 and p[1] > 9]
    grip = [p for p, c in s.c.items() if c in 'tTD' and s.k in POLE and any(a <= p[0] <= b and u <= p[1] <= v for a, u, b, v in POLE[s.k]) and p not in s.head and (not up or 9 < p[1] < 17) and p[1] < s.fy-6]
    neck = [p for p, c in s.c.items() if c in 'tTDG' and inx(p[0]) and (p[1] in (y1+1, y1+2) if up else y0-3 <= p[1] < y0)]
    near = [p[0] for p in neck if p[1] == (y1+1 if up else y0-1)] or [(x0+x1)//2]
    return rod, grip, neck, (x0, x1, y0, y1), round(sum(near)/len(near)), up
def recolor(rod, grip, pad):                                # 모양은 그대로, 색만
    def f(s):
        im = Image.new('RGBA', (FW, FH)); q = parts(s)
        if not q: return im
        for p in q[0]: s.put(im, *p, rod[0 if s.c[p] == 'g' else 1])
        for p in q[1] + q[2]: s.put(im, *p, grip['tTD'.index(s.c[p])] if s.c[p] in 'tTD' else rod[1])
        x0, x1, y0, y1 = q[3]
        for y in range(y0, y1+1):
            for x in range(x0, x1+1):
                if s.c.get((x, y)) in ('w', 'g'): s.put(im, x, y, pad[0 if s.c[x, y] == 'w' else 1])
        return im
    return f
def newhead(rod, tall, shape, color):
    """자루 색을 바꾸고 받침 위에 새 머리를 얹는다. shape(j, 전체 너비): 위에서 j째 줄의 너비, color(x, j, 너비, 높이): 칸 색"""
    def f(s):
        im = Image.new('RGBA', (FW, FH)); q = parts(s)
        if not q: return im
        for p in q[0] + q[1] + q[2]: s.put(im, *p, rod[0 if s.c[p] in 'gtT' else 1])
        x0, x1, y0, y1 = q[3]; cx, up = q[4], q[5]; full = x1-x0+1; n = y1-y0+1+tall; cells = {}; mid = (x0+x1)/2
        for j in range(n):
            w = full if j >= tall else min(full, shape(j, full)); t = min(1, j/max(1, tall)); c = cx*(1-t) + mid*t; a = max(x0, min(x1-w+1, round(c-(w-1)/2)))
            for i in range(w): cells[a+i, (y1+tall-j) if up else (y0-tall+j)] = color(i, j, w, n)
        edge = {(x+i, y+j) for x, y in cells for i, j in ((1,0),(-1,0),(0,1),(0,-1))} - set(cells)
        for p in edge:
            if p not in q[0]: s.put(im, *p, OL)
        for p, c in cells.items(): s.put(im, *p, c)
        return im
    return f
def straw(band, y='#f5cf6a', Y='#d9a03c'): return lambda i, j, w, n: band if j == 1 else Y if i % 3 == 2 or j == 0 else y
def strands(i, j, w, n): return '#7f9cc0' if j == 0 else '#c3cde0' if (i + (j//2)) % 3 == 2 else '#ffffff'
def vacuum(i, j, w, n): return '#4a4660' if j == n-1 else '#ff6f7c' if j == n-2 and i == w//2 else '#ffffff' if j < 2 and i == 0 else '#7cc4d8' if j < n-3 else '#e4eaf2'
def rubber(i, j, w, n): return '#ffffff' if j == 0 and i < w-2 else '#5b8fe0' if i < w*.4 else '#8fb6f2' if i < w*.4+1 else '#f0808e' if j == n-1 or i == w-1 else '#ffb3bd'
MOPS = {
 'eraser': newhead(('#e4ecf4', '#7f93ac'), 4, lambda j, w: w, rubber),   # 한붓 지우개 판에서만 든다
 'mopsky': recolor(('#e4ecf4', '#7f93ac'), ('#9cd4f4', '#4c9cd8', '#2f6fa8'), ('#ffffff', '#bcd8ec')),
 'broom': newhead(('#c98a50', '#8f5c34'), 4, lambda j, w: [3, 5, 7, 9][j], straw('#d8504e')),
 'mopstr': newhead(('#d9a066', '#9a6a40'), 4, lambda j, w: [5, 7, 9, 10][j], strands),
 'vacuum': newhead(('#e4eaf2', '#8a94ac'), 3, lambda j, w: [4, 5, 6][j], vacuum),
 'witch': newhead(('#a884dc', '#6a4ca4'), 5, lambda j, w: [3, 4, 6, 8, 9][j], straw('#ffd866', '#e8b0e0', '#b478c4')),
 'mopberry': recolor(('#e4f0c8', '#7fae5a'), ('#a4d47e', '#6fae5a', '#4c8444'), ('#ff9ca4', '#d84c5c')),
 'duster': newhead(('#fff0f4', '#c89cb0'), 5, lambda j, w: [4, 7, 9, 10, 9][j], lambda i, j, w, n: ['#f4808c','#ffb070','#ffe07a','#8cd08c','#7fb0f0','#b48ce0','#f4a8d0'][min(6, j)] if (i+j) % 4 else '#fff6f0'),
 'mopgold': recolor(('#ffe48a', '#d99a30'), ('#ffd24a', '#f0b030', '#b87420'), ('#fff6c8', '#f5cc50'))}
def build(): [sheet(f, f'acc_{k}.png') for k, f in MOPS.items()]
