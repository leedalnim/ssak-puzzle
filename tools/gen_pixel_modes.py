"""새 방식 세 가지의 그림: 거품, 고양이 발자국, 크레파스 낙서 → modes.png / 한붓 지우개 → acc_eraser.png
    python3 tools/gen_pixel_modes.py"""
import math, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, 'tools'); OUT = 'pixel/assets/'; T = 29; INK = '#3b2430'
def cell(): im = Image.new('RGBA', (T, T)); return im, ImageDraw.Draw(im)
def foam(seed):
    """동글동글한 방울이 겹쳐 쌓인 칸. 방울마다 테두리와 반짝임"""
    im, d = cell(); R = random.Random(seed); d.rectangle((1, 1, 27, 27), fill='#bfe2f5')
    spots = [(5, 5, 5), (15, 4, 5), (24, 6, 5), (4, 15, 5), (24, 16, 5), (14, 24, 5), (5, 24, 5), (24, 25, 4), (14, 14, 7)]; last = spots.pop(); R.shuffle(spots)
    for x, y, r in spots + [last]:
        x += R.randint(-1, 1); y += R.randint(-1, 1); r += R.choice([0, 0, 1]); tint = R.choice(['#ffffff', '#ffffff', '#ffeaf4', '#ecebff', '#e6faf4'])
        d.ellipse((x-r, y-r, x+r, y+r), fill='#dff2fc', outline='#74b4de'); d.ellipse((x-r+1, y-r+1, x+r-2, y+r-2), fill=tint)
        d.rectangle((x-r+3, y-r+2, x-r+4, y-r+3), fill='#ffffff'); d.point((x+r-2, y+1), '#a8d4ee'); d.point((x+1, y+r-2), '#a8d4ee')
    for i in range(T):
        for q in ((i, 0), (0, i), (i, 28), (28, i)): im.putpixel(q, (0,)*4)
    for q in ((1, 1), (27, 1), (1, 27), (27, 27)): im.putpixel(q, (0,)*4)
    return im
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
S = [foam(3), foam(8), foam(21), *[paws(t) for t in range(4)], *[scrawl(n) for n in range(5)], dust()]
sheet = Image.new('RGBA', (T*len(S), T)); [sheet.paste(im, (i*T, 0)) for i, im in enumerate(S)]; sheet.save(OUT+'modes.png')

if __name__ == '__main__':
    keep = {n: open(OUT+n, 'rb').read() for n in ('items.png', 'items_off.png')}   # 불러오기만 해도 다시 그려지는 그림은 그대로 둔다
    from gen_pixel_hero import sheet as body; import gen_pixel_mop; body(gen_pixel_mop.MOPS['eraser'], 'acc_eraser.png')
    for n, b in keep.items(): open(OUT+n, 'wb').write(b)
