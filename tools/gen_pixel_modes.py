"""보너스 판 그림: 고양이 발자국, 크레파스 낙서 → modes.png / 한붓 지우개 → acc_eraser.png
    python3 tools/gen_pixel_modes.py"""
import math, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, 'tools'); OUT = 'pixel/assets/'; T = 29; INK = '#3b2430'
def cell(): im = Image.new('RGBA', (T, T)); return im, ImageDraw.Draw(im)
PAW = ["...oo.oo...", "...oo.oo...", "oo.oo.oo.oo", "oo.......oo", "...ooooo...", "..ooooooo..", ".ooooooooo.", ".ooooooooo.", "..ooo.ooo.."]
def paws(turn, c='#8a5a3c', hi='#a9744e'):
    """발자국 두 개가 가는 쪽으로 엇갈려 찍힌 칸. turn: 위 0, 오른쪽 1, 아래 2, 왼쪽 3"""
    im, _ = cell()
    for ox, oy in ((3, 16), (15, 4)):
        for j, r in enumerate(PAW):
            for i, q in enumerate(r):
                if q == 'o': im.putpixel((ox+i, oy+j), tuple(int((hi if j == 4 or j == 0 else c)[k:k+2], 16) for k in (1, 3, 5))+(255,))
    return im.rotate(-90*turn)
CRAY = [('#ee6f7c', '#4f9be0'), ('#f2a63c', '#6fbf6a'), ('#5aa6e8', '#f07fa8'), ('#8c78d8', '#f2b93c'), ('#58b88c', '#ef7d5a')]
def scrawl(n):
    """크레파스로 마구 문지른 칸: 굵은 지그재그 두 색"""
    im, d = cell(); R = random.Random(40+n); a, b = CRAY[n]
    def zig(c, flip, step, w):
        p = []; y = 3
        while y < 27: p.append((R.randint(2, 5) if len(p) % 2 else R.randint(23, 26), y)); y += step
        if flip: p = [(28-y, x) for x, y in p]
        for u, v in zip(p, p[1:]):
            n = max(abs(v[0]-u[0]), abs(v[1]-u[1]))
            for t in range(n+1):
                x, y = round(u[0]+(v[0]-u[0])*t/n), round(u[1]+(v[1]-u[1])*t/n)
                for i in range(w):
                    for j in range(w):
                        if 0 < x+i < 28 and 0 < y+j < 28 and R.random() > .05: im.putpixel((x+i, y+j), tuple(int(c[k:k+2], 16) for k in (1, 3, 5))+(255,))
    zig(a, n % 2, 4, 3); zig(b, not n % 2, 7, 2); return im
def dust():
    im, d = cell()
    for x, y, c in ((5, 22, '#f0a0ac'), (6, 23, '#d98a98'), (21, 6, '#a8b4c8'), (22, 24, '#f0a0ac'), (23, 24, '#d98a98'), (12, 25, '#a8b4c8'), (4, 8, '#f0a0ac')): d.rectangle((x, y, x+1, y), fill=c)
    return im
def tangle(n):
    """진한 낙서: 까만 크레파스로 빙글빙글 덧칠한 겹. 지우면 밑의 낙서가 나온다"""
    im, d = cell(); R = random.Random(7+n)
    for t in range(0, 1500, 2):
        a = math.radians(t)*(1 if n else -1); r = 11.2 - 3.2*abs(math.sin(a*.21+n)); x, y = 14+math.cos(a)*r*(.98-.05*n)+math.sin(a*.37)*1.6, 14+math.sin(a)*r*.86+math.cos(a*.29)*1.8
        for i in range(2):
            for j in range(2):
                p = (round(x)+i, round(y)+j)
                if 0 < p[0] < 28 and 0 < p[1] < 28 and R.random() > .06: im.putpixel(p, (74, 66, 104, 255) if R.random() > .16 else (112, 102, 148, 255))
    return im
S = [*[cell()[0] for _ in range(3)],   # 앞 세 칸은 비워 둔다(거품은 pixel/foam.js 가 그린다)
      *[paws(t) for t in range(4)], *[scrawl(n) for n in range(5)], dust(), *[tangle(n) for n in range(2)]]
sheet = Image.new('RGBA', (T*len(S), T)); [sheet.paste(im, (i*T, 0)) for i, im in enumerate(S)]; sheet.save(OUT+'modes.png')

if __name__ == '__main__':
    keep = {n: open(OUT+n, 'rb').read() for n in ('items.png', 'items_off.png')}   # 불러오기만 해도 다시 그려지는 그림은 그대로 둔다
    from gen_pixel_hero import sheet as body; import gen_pixel_mop; body(gen_pixel_mop.MOPS['eraser'], 'acc_eraser.png')
    for n, b in keep.items(): open(OUT+n, 'wb').write(b)
