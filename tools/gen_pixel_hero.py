"""새 주인공을 옷·헤어별 겹 그림으로 만든다. gen_pixel_places.py 가 끝에서 부른다.

hero_dots.py 의 글자 그림을 머리(hair_·suit_)와 나머지(wear_)로 갈라, 머리 모양과 옷만 바꿔 칠한다.
시트는 가로 3칸, 세로 7줄: 앞·뒤·옆 걷기, 그다음 줄부터 동작.
"""
import math
from PIL import Image
import gen_pixel as g
from hero_dots import DOTS, INFO
hx, spr, OL, OUT = g.hx, g.spr, g.OL, g.OUT
FW, FH, AX, AY = 56, 48, 25, 45
GRID = [['idle','down1','down2'], ['up0','up1','up2'], ['side0','side1','side2'], ['stand','joy0','joy1'], ['think','oops','cry'], ['yawn','doze','proud'], ['reach','pet']]
BASE = {'k':OL, 's':'#ffd0a6', 'S':'#eeb084', 'b':'#fa9e8a', 't':'#fea5b8', 'T':'#de708e', 'D':'#bc4268', 'w':'#faf6f6', 'g':'#bec0ce', 'G':'#70707e', 'r':'#ba3a42', 'c':'#96cee2'}
BUN = {'h':'#9c5e30', 'H':'#703c26', 'l':'#bc7a42', 'a':'#ffd866', 'A':'#e59a38', 'w':'#fff9ea', 'y':'#ffd23e'}
N4 = ((1,0), (-1,0), (0,1), (0,-1))
class Pose:
    def __init__(s, k):
        s.k = k; s.kind, s.fx, s.fy, s.chin, s.waist, s.cx, s.pad, s.arms, s.span, s.bun = INFO[k]
        s.dx, s.dy = AX - s.fx, AY - s.fy; s.c = {(x, y): c for y, r in enumerate(DOTS[k]) for x, c in enumerate(r) if c != '.'}
        for (x, y), c in list(s.c.items()):                          # 테두리가 빠진 칸 메우기
            if c != 'k':
                for i, j in N4: s.c.setdefault((x+i, y+j), 'k')
        s.head = {p for p in s.c if s.inhead(*p)}
        s.skull = {p: s.c[p] for p in s.head if not s.isbun(*p)}
        hair = [p for p, c in s.skull.items() if c in 'hHl' and p[1] < s.chin-3]; s.x0, s.x1, s.y0 = min(p[0] for p in hair), max(p[0] for p in hair), min(p[1] for p in hair)
        s.top = s.chin + 2                                            # 몸 첫 줄
    def inhead(s, x, y): lo, hi = s.span.get(y, s.span['*']); return y <= s.chin and lo-1 <= x <= hi+1 and (y not in s.span or lo <= x <= hi) and not (s.k in ('joy0','joy1') and (x <= 10 or x <= 13 and y <= 8))     # 치켜든 밀대 머리의 테두리는 머리카락이 아니다
    def isbun(s, x, y): return y <= s.bun if isinstance(s.bun, int) else x < s.bun.get(y, 99 if y < min(s.bun) else 0)
    def put(s, im, x, y, c):
        if 0 <= x+s.dx < FW and 0 <= y+s.dy < FH: im.putpixel((x+s.dx, y+s.dy), hx(c))
    def stamp(s, im, sp, x, y):                                       # 외곽선이 붙은 조각을 글자 좌표에 얹는다
        t = Image.new('RGBA', im.size); t.paste(sp, (x-1+s.dx, y-1+s.dy)); im.alpha_composite(t)
POSE = {k: Pose(k) for r in GRID for k in r}

# ─────────────── 옷 ───────────────
def wear(s, of, k='', belly=None, tail=None, pal=None):
    im = Image.new('RGBA', (FW, FH)); arm, torso, leg, shoe, pat = of; doll = k in ('bear','bunny','frog','dino')
    sleeve = lambda x, y: any(a <= x <= c and b <= y <= d for a, b, c, d in s.arms)
    if tail and s.kind in ('side', 'crouch'): x = min(p[0] for p, c in s.c.items() if c in 'tT' and s.waist-2 <= p[1] <= s.waist); s.stamp(im, tail, x - tail.width + 5, s.waist - tail.height + 4)
    for (x, y), c in s.c.items():
        if (x, y) in s.head: continue
        if y <= s.chin+1 and c in 'hHl': c = 'k'
        col = BASE['k'] if c in 'hHl' else BASE[c]; inpad = s.pad and s.pad[0] <= x <= s.pad[1] and y >= s.fy-7
        handle = s.k in POLE and any(a <= x <= c2 and b <= y <= d for a, b, c2, d in POLE[s.k])
        if c == 'T' and k != 'pink' and s.k in ('up0','up1','up2','think','yawn') and s.top < y < s.waist-1 and abs(x-s.cx) < 5: c = 't'   # 가슴·등의 하트는 분홍 트레이닝복에만
        if c in 'tTD' and not inpad and not handle:
            low = y > s.waist; sl = not low and sleeve(x, y); ra = leg if low else arm if sl else torso; col = ra[{'t':'p','T':'P','D':'D'}[c]]; X = x - s.cx
            if c == 't' or pat in ('bib', 'uniform', 'apron'):
                if not low:
                    if pat == 'check' and (x//2 + y//2) % 2: col = arm['q']
                    if pat == 'stripe' and (y - s.top) % 3 == 1: col = arm['q']
                    if pat == 'dot' and (x + 2*y) % 5 == 0: col = '#e0604e'
                    if pat == 'seed' and (x + 2*y) % 5 == 0: col = '#fff0b8'
                    if pat == 'bib' and not sl: col = g.CREAM['p'] if y < s.top+2 and not (s.kind != 'side' and abs(X) == 3) else g.DENIM['P' if c != 't' and y == s.waist else 'p']
                    if pat == 'uniform' and y == s.waist-3: col = '#fff6dc'
                    if pat == 'uniform' and y == s.waist-2: col = '#f0b840'
        elif c in 'wgG' and not inpad and y >= s.fy-4:
            if k and k != 'pink': col = shoe[{'w':'p','g':'P','G':'P'}[c]] if 'p' in shoe else shoe['P'] if c == 'w' else shoe['D']
        s.put(im, x, y, col)
    front = s.kind in ('front', 'q34'); T = lambda x, y: s.c.get((x, y)) in ('t','T','D') and (x, y) not in s.head and not sleeve(x, y)
    def dot(x, y, c):
        if T(s.cx+x, s.top+y): s.put(im, s.cx+x, s.top+y, c)
    if belly and front:
        for y, w in ((1,2),(2,3),(3,3),(4,3),(5,3),(6,2)): [dot(x, y, belly) for x in range(-w, w+1)]
    if pat == 'seed' and s.kind != 'side': [dot(x, 0, '#6fae5a') for x in range(-4, 5)]; [dot(x, 1, '#6fae5a') for x in (-3, 0, 3)]
    if pat == 'sailor' and s.kind == 'back': [dot(x, y, '#ffffff' if y == 2 else '#4c649c') for y in (0, 1, 2) for x in range(-4, 5)]
    if pat == 'sailor' and front: [dot(x, 0, '#4c649c') for x in (-4,-3,-2,2,3,4)]; [dot(x, 1, '#4c649c') for x in (-3,-2,2,3)]; [dot(x, y, '#e0465a') for x, y in ((-2,2),(-1,2),(0,2),(1,2),(2,2),(-1,3),(1,3))]
    if pat == 'star' and s.kind != 'side' and s.cx: [dot(x, y, '#ffd866') for x, y in ((0,2),(-1,3),(0,3),(1,3),(0,4))]
    if pat == 'bib' and front: [dot(x, 2, '#ffd866') for x in (-3, 3)]
    if pat == 'scarf' and s.kind != 'side':
        [dot(x, 0, '#e0604e') for x in range(-5, 6)]; [dot(x, 1, '#e0604e') for x in range(-3, 4)]
        if front: [dot(0, y, '#c84a44') for y in (2, 3)]; [dot(2, y, '#b9c4d0') for y in (3, 5)]
    if pat == 'apron' and front: [dot(x, 0, '#fffaf0') for x in (-4,-3,-1,0,1,3,4)]; [dot(x, 4, '#c98f5c') for x in (-2,-1,0,1,2)]
    if pat == 'panel' and front: [dot(x, y, c) for x, y, c in ((-3,3,'#e8695a'),(-2,3,'#f0b840'),(-1,3,'#5fb8a0'),(-3,4,'#77838f'),(-2,4,'#77838f'),(-1,4,'#77838f'),(2,2,'#4470b4'),(3,2,'#4470b4'))]
    if tail and s.kind == 'back': s.stamp(im, tail, s.cx - tail.width//2 + 1, s.waist - tail.height + 4)
    return im
# 분홍 손잡이 자리(옷과 헷갈리지 않게)
POLE = {'idle':[(19,18,24,24)], 'down1':[(4,21,6,24),(19,35,24,38)], 'down2':[(22,20,28,24),(8,35,12,38)], 'up0':[(21,21,25,24)], 'up1':[(21,21,25,24)], 'up2':[(21,21,25,24)], 'side0':[(23,18,27,23)], 'joy0':[(5,5,10,17)], 'joy1':[(5,5,10,17)], 'think':[(28,16,32,20)], 'yawn':[(25,17,29,22)]}

# ─────────────── 머리 ───────────────
def rim(s, cells, block):
    """새 머리 칸 둘레의 빈자리에 외곽선"""
    out = dict(cells)
    for (x, y), c in cells.items():
        if c != 'k':
            for i, j in N4:
                if (x+i, y+j) not in out and (x+i, y+j) not in block: out[x+i, y+j] = 'k'
    return out
def head(s, style):
    """머리 모양별 (앞 칸, 뒤에 깔리는 조각들)"""
    if style == 'bun': return {p: s.c[p] for p in s.head}, []
    body = {p for p in s.c if p not in s.head and s.c[p] != 'k'}
    q = {p: c for p, c in s.skull.items() if c != 'k' or not any((p[0]+i, p[1]+j) not in s.skull for i in (-1,0,1) for j in (-1,0,1)) or p[1] > s.y0+2}
    if s.kind == 'back': q = {p: 'h' if c in 'tTD' or (c == 'H' and p[1] < s.y0+4) else c for p, c in q.items()}
    else: q = {p: 'h' if c in 'tTD' and p[1] < s.y0+5 and s.kind != 'side' and p[0] < s.x0+7 else c for p, c in q.items()}
    if s.kind != 'front' and s.kind != 'back': q = {p: 'h' if c in 'tTD' and p[1] < s.y0+4 else c for p, c in q.items()}
    q = {p: 'h' if c == 'k' and p[1] < s.y0+4 and all(s.skull.get((p[0]+i, p[1]+j), '.') != '.' for i, j in N4) else c for p, c in q.items()}
    for y in range(s.y0, s.y0+4):                                     # 똥머리를 뗀 자리의 틈
        xs = [p[0] for p, c in q.items() if p[1] == y and c in 'hHl']
        for x in range(min(xs, default=0), max(xs, default=-1)+1): q.setdefault((x, y), 'h')
    back = []; L, R, B = s.x0, s.x1, s.chin
    if style in ('bob', 'long', 'rose'):
        if s.kind == 'back':
            for y in range(B-6, B+1):
                for x in range(L-1, R+2): q[x, y] = 'H' if y == B or x in (L-1, R+1) else 'h'
        else:
            left = 2 if s.kind == 'front' else 4
            for y in range(B-6, B+1):
                for x in range(L-1, L+left): q[x, y] = 'H' if x == L+left-1 or y == B else 'h'
                if s.kind in ('front', 'q34'):
                    for x in ((R-1, R, R+1) if s.kind == 'front' else (R, R+1)):
                        if (x, y) not in body: q[x, y] = 'H' if x == R-1 or y == B else 'h'
        q = {p: c for p, c in q.items() if p not in body or s.kind in ('back',) }
    if style == 'long':
        if s.kind == 'back':
            for y in range(B+1, B+9):
                for x in range(L+1, R): 
                    if y < B+8 or (x-L) % 4: q[x, y] = 'l' if y == B+3 and (x-L) % 6 in (2, 3) else 'H' if y > B+6 or x in (L+1, R-1) else 'h'
        else:
            lock = ['hhhh','hhhh','hhhh','hlhh','hlhh','hhhh','hhhH','hhhH','HhHH','.HH.']
            back.append((lock, L-2, B-1)); 
            if s.kind == 'front': back.append(([r[::-1] for r in lock], R-1, B-1))
            else: back.append((['hhhhh']*4 + ['hhhhH','HhhH.','.HH..'], L-1, B-1))
    if style in ('twin', 'mint'):
        t = ['..aa.','.hhhh','hhlhh','hlhhh','hhhhh','hhhhH','hhhH.','HhhH.','.HH..']; y = B-8
        back.append((t, L-5, y))
        if s.kind != 'side': back.append(([r[::-1] for r in t], R+1, y))
    if style == 'puff':                                               # 양쪽 만두머리
        t = ['.hhh.','hlhhh','hlhhH','hhhHH','.aaa.']
        for x0, f in (((L+3, 0),) if s.kind in ('side', 'crouch') else ((L, 0), (R-4, 1))):
            for y, r in enumerate(t):
                for x, c in enumerate(r[::-1] if f else r):
                    if c != '.': q[x0+x, s.y0-4+y] = c
    if style == 'bald':                                               # 빡빡이: 가발 윤곽을 버리고 머리통을 매끈한 동그라미로 새로 뜬다
        y0 = min(s.y0, B-13); prof = s.kind in ('side', 'crouch', 'q34'); bk = s.kind == 'back'; mid = (L+R)//2; old, q = q, {}
        def inset(y): t, b = y-y0, B-y; return max([5,3,2,1,1][t] if t < 5 else 0, [4,2,1][b] if b < 3 else 0)
        for y in range(y0, B+1):
            n = inset(y)
            for x in range(L+n, R-n+1):
                c = old.get((x, y)); edge = x-L-n < 2 or R-n-x < 2
                if (x, y) in body: continue
                if prof and y > y0+7 and x > mid:                     # 옆얼굴의 코와 턱선은 그대로
                    if c is not None: q[x, y] = 's' if c in 'hHl' or (c == 'S' and y < B-4) else c
                    continue
                q[x, y] = 's' if c is None or c in 'hHl' or (c == 'k' and edge) or (c == 'S' and (y < B-4 or edge)) or bk or y < y0+5 else c
        for x, y in list(q):                                          # 오른쪽 가장자리를 따라 한 줄 그늘
            if q[x, y] == 's' and x == R-inset(y) and y0+1 < y < B-1 or bk and y == B-1 and q[x, y] == 's': q[x, y] = 'S'
        if prof:                                                      # 귀는 안쪽에만. 밖으로 내밀면 동그라미가 깨진다
            for x, y in ((L+5, B-5), (L+6, B-6), (L+5, B-4)):
                if q.get((x, y)) == 's': q[x, y] = 'S'
        for x, y in ((5, 2), (6, 2), (4, 3), (5, 3), (4, 4)):
            if q.get((L+x, y0+y)) == 's': q[L+x, y0+y] = 'w'
    if style == 'cap':
        C = {'front': ['.....aaaaaaaa.....','...aaawwwwwaaaa...','..aaawwwwwwwaaaa..','.aaaawwyywwwaaaaa.','.aaaawwyywwwaaaaa.','aaaaaawwwwwaaaaaaa','AAaaaaaaaaaaaaaaaa','.AAAAAAAAAAAAAAAA.'],
             'back': ['.....aaaaaaaa.....','...aaaaaaaaaaaa...','..aaaaaaaaaaaaaa..','.aaaaaaaaaaaaaaaa.','.aaaaaaaaaaaaaaaa.','aaaaaAAAAAAAAaaaaa','AAAAAhhhhhhhhAAAAA']}
        C['q34'] = C['crouch'] = C['front']; C['side'] = ['.....aaaaaa.......','...aaaaaaaaa......','..aaaaaaawwwaa....','.aaaaaaawwwwwa....','.aaaaaaawwyywaa...','aaaaaaaaawwwaaa...','aaaaaaaaaaaaaaaaaa','AAAAAAAAAAAAAAAAAA']
        rows = C[s.kind]; ox = round((L+R)/2 - 8.5); 
        for p in [p for p in q if p[1] < s.y0+6]: del q[p]
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != '.': q[ox+x, s.y0-2+y] = c
        if s.kind == 'back': 
            for y, r in enumerate(['hhhhH','hlhhH','hhhhH','.hhH.']):
                for x, c in enumerate(r):
                    if c != '.': q[s.cx-2+x, B-1+y] = c
        else: back.append((['hhh.','hlhh','hhhh','hhhH','.HH.'], L-3, B-7))
    return rim(s, q, body), back
def paint(s, cells, pal):
    im = Image.new('RGBA', (FW, FH)); P = {**BASE, **pal}; back = s.kind == 'back'
    for (x, y), c in cells.items():
        s.put(im, x, y, P[c] if c in pal or c not in 'tTD' or y > s.y0+5 else P[c])
    return im
def hood(s, k, a, look, extra):
    """인형옷: 머리카락 바깥쪽을 옷 색으로 바꾸고 귀를 단다"""
    q, _ = head(s, 'bob'); P = {**look, '1':a['p'], '2':a['P'], '3':a['q']}; out = {}
    for (x, y), c in q.items():
        xs = [p[0] for p in q if p[1] == y and q[p] != 'k']; up = y - s.y0; side = 0 if not xs else min(x-min(xs), max(xs)-x) if s.kind == 'front' else x-min(xs)
        if c in 'hHlsSb' and (c in 'hHl' or s.kind == 'back' or (c in 'sS' and side < 2 and s.kind == 'front')) and (s.kind == 'back' or up < 4 or side < (2 if s.kind == 'front' else 6)): c = {'h':'1','H':'2','l':'3','s':'2','S':'2','b':'2'}[c]
        out[x, y] = c
    im = paint(s, out, P); E, both = extra; w = s.x1 - s.x0 + 1
    if k == 'chick':                                                   # 정수리 깃털과 부리
        s.stamp(im, E, s.x0+w//2-2, s.y0-3)
        if s.kind in ('front', 'q34'): s.stamp(im, spr(["ooo",".o."], pal={'o':'#f0963c'}), s.x0+w//2-1, s.y0+3)
        return im
    if k == 'dino':
        for x, y in {'back': [(w//2-2, -3), (w//2-2, 3), (w//2-2, 9)], 'side': [(6, -3), (1, 0), (-3, 6)]}.get(s.kind, [(w//2-2, -3)]): s.stamp(im, E, s.x0+x, s.y0+y)
        return im
    y = s.y0 + 3 - (E.height-2)
    if s.kind == 'side': s.stamp(im, E, s.x0 + (5 if k != 'frog' else 9), y)
    else: d = 0 if k == 'frog' else 1; s.stamp(im, E, s.x0+d, y); s.stamp(im, E.transpose(Image.FLIP_LEFT_RIGHT), s.x1-d-(E.width-3), y)
    return im
def helmet(s, look):
    q, _ = head(s, 'twin'); im = Image.new('RGBA', (FW, FH)); cx, cy = (s.x0+s.x1)/2 + .5, (s.y0+s.chin)/2 + .8; inner = paint(s, q, look)
    for y in range(-6, 40):
        for x in range(-12, 48):
            e = math.hypot((x+.5-cx)/1.06, y+.5-cy)
            if e <= 12.3:
                c = OL if e > 11.2 else ('#ffffff' if x < cx else '#c8d2dc') if e > 9.9 else ('#eef2f6' if x < cx+4 else '#c8d2dc') if s.kind == 'back' else '#a9d4e6'; s.put(im, x, y, c)
    m = Image.new('L', (FW, FH)); [m.putpixel((x+s.dx, y+s.dy), 255) for x in range(-12, 48) for y in range(-6, 40) if math.hypot((x+.5-cx)/1.06, y+.5-cy) <= 9.9 and 0 <= x+s.dx < FW and 0 <= y+s.dy < FH and s.kind != 'back']
    t = Image.new('RGBA', (FW, FH)); t.paste(inner, (0, 0), m); im.alpha_composite(t)
    for (x, y), c in s.c.items():                                     # 얼굴에 댄 손은 유리 밖으로
        if (x, y) not in s.head and y <= s.chin+1 and s.k in ('joy0','joy1','oops'): im.putpixel((x+s.dx, y+s.dy), (0,0,0,0))
    if s.kind != 'back': [s.put(im, int(cx)-7+i, int(cy)-4-i, '#ffffff') for i in range(4)]
    return im
def hat(s, rows, dy, pal, look):
    q, _ = head(s, 'twin'); im = paint(s, q, look); sp = spr(rows, pal=pal); s.stamp(im, sp, round((s.x0+s.x1)/2 - (sp.width-2)/2 + .5), s.y0 + dy); return im

def sheet(fn, name):
    o = Image.new('RGBA', (FW*3, FH*len(GRID)))
    for r, row in enumerate(GRID):
        for f, k in enumerate(row): o.alpha_composite(fn(POSE[k]), (f*FW, r*FH))
    o.save(OUT + name)
def build(suits, tails, hats, hp):
    look = {k: v for k, v in BUN.items()}
    for nm, of in [('pink', (dict(q='#ffd0dc', p='#fea5b8', P='#de708e', D='#bc4268'),)*3 + (g.WHITE, '')), *g.OUTFITS]: sheet(lambda s: wear(s, of, 'pink' if nm == 'pink' else ''), f'wear_{nm}.png')
    hairs = [(n, n, p) for n, p in g.HAIRS if n != 'bun'] + [('mint', 'twin', {'h':'#7cc8bc','H':'#4c968e','l':'#b8ece0','a':'#ffd866','A':'#e59a38'}), ('rose', 'bob', {'h':'#e88fa0','H':'#b85c74','l':'#ffc4cc'}), ('bald', 'bald', {}), ('puff', 'puff', {'h':'#a488d0','H':'#7258a0','l':'#d0bcf0','a':'#ffd866','A':'#e59a38'})]
    sheet(lambda s: paint(s, head(s, 'bun')[0], BUN), 'hair_bun.png'); Image.new('RGBA', (FW*3, FH*len(GRID))).save(OUT + 'hairb_bun.png')
    for nm, st, pal in hairs:
        if nm == 'cap': pal = {**pal, **{k: BUN[k] for k in 'hHl'}}
        def behind(s):
            im = Image.new('RGBA', (FW, FH)); [s.stamp(im, spr(r, pal={**BASE, **pal}), x, y) for r, x, y in head(s, st)[1]]; return im
        sheet(lambda s: paint(s, head(s, st)[0], pal), f'hair_{nm}.png'); sheet(behind, f'hairb_{nm}.png')
    EARS = {'bear': [".uu.","uppu","uppu",".uu."], 'bunny': [".uu.","uppu","uppu","uppu","uppu","uppu","uuuu"], 'tux': ["uu...","uuu..","uppu.","uppuu"], 'frog': [".uuuu.","uwwwwu","uwkkwu","uwkkwu",".uwwu."], 'dino': ["..o..",".ooo.","ooooo"], 'chick': [".uu..","..uu.",".uuu."]}
    for k, (of, belly, kind) in suits.items():
        a = of[0]; T = spr(tails[k], pal={'u':of[1]['p'], 'w':'#ffffff'}) if k in tails else None
        if T and k == 'dino': T = T.transpose(Image.FLIP_LEFT_RIGHT)
        sheet(lambda s: wear(s, of, k, belly, T), f'wear_{k}.png')
        if kind == 'hood': E = spr(EARS[k], pal={'u':a['p'], 'p':'#f0d2a4' if k == 'bear' else '#f2b8b4', 'w':'#ffffff', 'k':OL, 'o':'#f0a04c'}); sheet(lambda s: hood(s, k, a, look, (E, 1)), f'suit_{k}.png')
        elif k == 'astro': sheet(lambda s: helmet(s, look), 'suit_astro.png')
        else: sheet(lambda s: hat(s, hats[k][0], {'baker':-8,'barista':-2,'fire':-3,'wizard':-10,'jjim':-3,'gamer':-3,'police':-3,'farmer':-3,'dream':-4,'onigiri':-4,'parfait':-5,'cake':-5,'duckie':-4,'hero':-3,'florist':-3,'washer':-4,'post':-4,'tulip':-5,'bubble':-5,'king':-5,'artist':-4,'doctor':-4,'sleuth':-4,'pencil':-5,'panda':-5,'comet':-5}[k], hp[k], look), f'suit_{k}.png')
